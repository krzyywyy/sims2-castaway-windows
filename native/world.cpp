#include "world.hpp"
#include "hut_recipes.hpp"
#include "locale.hpp"
#include "pal_memory.hpp"
#include "ui.hpp"

#include "ps2/generated.hpp"
#include "ps2/os.hpp"
#include "ps2/probe_call.hpp"
#include "ps2/system.hpp"

#include <algorithm>
#include <array>
#include <bit>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <functional>
#include <initializer_list>
#include <limits>
#include <mutex>
#include <numbers>
#include <optional>
#include <queue>
#include <span>
#include <string_view>
#include <unordered_set>
#include <utility>
#include <vector>

namespace castaway::world {
using locale::tr;
namespace {

using pal::Address;
using pal::in_ram;
using pal::label;
using pal::load;
using pal::store;
using Clock = std::chrono::steady_clock;

// Game addresses below belong to the SLES-54903 ELF checked by castaway.py.
constexpr Address selected_sim = 0x00516a24;
constexpr Address household_for_person = 0x002511a0;
constexpr Address household_vtable = 0x004b89a0;
constexpr Address inventory_token_vtable = 0x004bcf70;
constexpr Address simulator = 0x0050c200;
constexpr Address simulation_objects = 0x0050c204;
constexpr Address lot = 0x0050c220;
constexpr Address loaded_house = 0x00516a28;
constexpr Address direct_vtable = 0x004b2f28;
constexpr Address direct_update = 0x0014a6c0;
constexpr Address before_direct_input = 0x0014a780;
constexpr Address passive_passage_trigger = 0x001a1b88;
constexpr Address direct_camera_target = 0x0014b708;
constexpr Address get_menu_name = 0x0034a8c8;
constexpr Address bstring_text = 0x00262008;
constexpr Address get_interactions = 0x0032bf10;
constexpr Address get_interaction_name = 0x0024d9e0;
constexpr Address clear_interactions = 0x001dae90;
constexpr Address pie_menu = 0x005167fc;
constexpr Address choose_action = 0x003266b8;
constexpr Address find_good_location = 0x00213d90;
constexpr Address get_ground_height = 0x0018c4e8;
constexpr Address find_roof_bounds = 0x0018d5a0;
constexpr Address object_variable = 0x00215c20;
constexpr Address motive_unlocked = 0x002e98f8;
constexpr Address localized_lot_name = 0x002fb5d0;
constexpr Address passage_vtable = 0x004b8de0;
constexpr Address run_object_entry_point = 0x00254390;
constexpr Address game_ui_update = 0x0027cc88;
constexpr Address set_thought_balloon = 0x00226668;
constexpr Address sleeping_mat_accessory_guid = 0x275ea10d;
constexpr Address sleeping_mat_ground_guid = 0x2ec1385e;
constexpr float interaction_search_radius = 18.0f;
constexpr float arrival_radius = 1.75f;
constexpr auto snapshot_lifetime = std::chrono::milliseconds(1000);

enum class Category { objects, buildings, attention, furniture, plants_and_food, resources, people, animals, passages, count };
constexpr std::array category_names{"Obiekty", "Budowle", "Wymagające uwagi", "Meble i stanowiska", "Rośliny i jedzenie",
                                    "Surowce", "Simowie", "Zwierzęta", "Przejścia"};
static_assert(category_names.size() == static_cast<std::size_t>(Category::count));

enum class ScanScope { location, interaction };

struct Point {
    float x, y, z;
};

struct Target {
    Address object = 0;
    Address selector = 0;
    std::int16_t id = 0;
    bool operator==(const Target &) const = default;
};

struct Tile {
    // Native FTilePt coordinates are in sixteenths of a tile, in row/column order.
    std::int32_t row, column;
    bool operator==(const Tile &) const = default;
};

struct LocationQuery {
    std::int32_t has_start = 1;
    Tile start;
    std::int32_t level;
    std::int32_t direction = -1;
    std::int32_t stay_in_room = 1;
    std::int32_t prefer_empty = 1;
    std::int32_t editable = 0;
    std::int32_t under_roof = 0;
};

struct Action {
    std::string name;
    int index = -1;
    Address target = 0;
    bool operator==(const Action &) const = default;
};

struct Item {
    Target target;
    Category category;
    std::string name;
    float distance;
    int hour;
    bool passive_passage = false;
    float reach = arrival_radius;
    bool held = false;
    std::optional<Tile> approach;
    Target building{};
    std::uint64_t attention_actions = 0;
    std::string task{};
};

struct Maintenance {
    std::uint64_t build = 0;
    std::uint64_t repair = 0;
};

struct ScanStep {
    int direction;
    bool category;
};

struct Request {
    Command command;
    std::optional<Item> item;
    Clock::time_point issued;
    std::optional<Action> action;
    std::uint64_t revision = 0;
};

struct Guidance {
    float right;
    float forward;
    bool arrived;
};

struct FishingAttempt {
    Item item;
    Action action;
    Address actor;
    Clock::time_point expires;
};

struct FishingState {
    Target target;
    int jump_ticks;
    int strike;
};

enum class RodPhase { casting, waiting, bite, missed, caught };

struct RodFishing {
    Target marker;
    RodPhase phase = RodPhase::casting;
    bool introduced = false;
};

struct RodReel {
    Target marker;
    Clock::time_point updated;
    bool armed = false;
};

struct Interaction {
    InteractionMenu menu;
    std::optional<Item> item;
    std::vector<Action> actions;
    std::optional<RodReel> rod;
};

struct Harvest {
    struct Deposit {
        Address inventory;
        std::uint16_t token;
        int quantity;
    };

    Target target;
    Address actor;
    unsigned house;
    int action_index;
    int last_supply;
    int collected;
    std::string name;
    std::uint64_t started;
    std::uint64_t last_active = 0;
    std::string_view interruption{};
    std::optional<Deposit> deposit;
};

struct Pickup {
    Target target;
    Address actor;
    Address grid;
    unsigned house;
    std::string name;
    std::uint64_t started;
};

struct ScannerState {
    std::mutex mutex;
    std::vector<Item> items;
    std::optional<Item> selection;
    std::optional<ScanStep> pending;
    Clock::time_point scan_requested;
    std::optional<Request> request;
    std::optional<Interaction> interaction;
    std::uint64_t interaction_revision = 0;
    std::optional<FishingAttempt> fishing_attempt;
    std::optional<RodReel> rod_reel;
    std::optional<Clock::time_point> needs_request;
    std::optional<Item> locked;
    std::optional<Guidance> guidance;
    std::optional<Guidance> autowalk;
    std::string announcement;
    Clock::time_point updated;
    Clock::time_point guidance_updated;
    Category category = Category::objects;
    bool active = false;
    bool stop_walking = false;
    bool clear_action_tracking = false;
    bool following = false;
};

struct Walking {
    Item item;
    Address grid;
    Address actor;
    std::uint64_t started;
    std::uint64_t last_progress;
    float shortest;
    std::vector<Point> path;
    unsigned replans = 0;
    std::vector<Tile> blocked_tiles{};
};

struct Relocation {
    Item item;
    Address grid;
    Address actor;
    Tile destination;
    Tile previous;
    std::uint64_t started;
};

ScannerState scanner;
bool diagnostic = false;
bool accessibility_enabled = false;
std::uint64_t last_scan_frame = 0;
Address last_grid = 0;
Address last_actor = 0;
Address announced_actor = 0;
unsigned last_house_number = 0;
std::optional<Walking> walking;
std::optional<Walking> guided_walk;
std::optional<Relocation> relocation;
std::optional<FishingState> previous_fishing;
std::optional<RodFishing> rod_fishing;
std::optional<Harvest> harvesting;
std::optional<Pickup> picking_up;

// An empty choice list means the game thread is gathering options.
void close_interaction_locked() {
    if (!scanner.interaction) return;
    scanner.interaction.reset();
    ++scanner.interaction_revision;
    if (scanner.request && scanner.request->command == Command::interact && !scanner.request->action)
        scanner.request.reset();
}

std::string focused_action(const InteractionMenu &menu) {
    if (menu.choices.empty()) return {};
    return menu.choices[menu.selected] + ". " + std::to_string(menu.selected + 1) + tr(" z ") +
           std::to_string(menu.choices.size()) + ".";
}

// Invoke a game service at a game-thread safe point using its ordinary calling convention.
// The caller's registers and active stack frame are preserved. The private call frame is
// below the scanner's scratch space.
std::optional<Address> game_call(ps2::Cpu &cpu, Address function, std::initializer_list<Address> args) {
    const Address stack = cpu.r[29].w[0];
    if (!in_ram(stack - 0x2000, 0x2000) || stack % 16) return {};
    auto result = ps2::call_from_probe(cpu, function, stack - 0x80, {args.begin(), args.size()});
    if (!result && diagnostic) std::fprintf(stderr, "[world] game call %08x did not return at %08x\n", function, cpu.pc);
    return result;
}

std::string sim_name(ps2::Cpu &cpu, Address actor) {
    auto name = label(game_call(cpu, get_menu_name, {actor}).value_or(0));
    if (name.empty()) return name;
    const auto selector = load<Address>(actor + 0xec);
    const auto surname = load<Address>(selector + 0xb8);  // ObjSelector's user surname.
    if (in_ram(surname, 4)) {
        const auto text = label(game_call(cpu, bstring_text, {surname}).value_or(0));
        if (!text.empty()) name += " " + text;
    }
    return name;
}

bool is_position(const Point &p, unsigned columns, unsigned rows) {
    return std::isfinite(p.x) && std::isfinite(p.y) && std::isfinite(p.z) &&
        p.x >= 0 && p.y >= 0 && p.x < static_cast<float>(columns) && p.y < static_cast<float>(rows);
}

Address current_grid() { return load<Address>(load<Address>(lot) + 0x28); }

Target target_of(Address object) {
    return {object, load<Address>(object + 0xec), load<std::int16_t>(object + 0xc0)};
}

std::pair<Address, Address> object_registry() {
    // The game resolves behavior-script object IDs through this one-based vector.
    const auto objects = load<Address>(simulation_objects);
    const auto begin = load<Address>(objects + 0x2088);
    const auto end = load<Address>(objects + 0x208c);
    if (end <= begin || (end - begin) % sizeof(Address) || !in_ram(begin, end - begin)) return {};
    return {begin, end};
}

Target target_by_id(std::int16_t id) {
    if (id <= 0) return {};
    const auto [begin, end] = object_registry();
    if (static_cast<unsigned>(id) > (end - begin) / sizeof(Address)) return {};
    const auto target = target_of(load<Address>(begin + (static_cast<Address>(id) - 1) * 4));
    return target.id == id ? target : Target{};
}

bool is_person(Address selector) { return load<std::int16_t>(load<Address>(selector + 0x38) + 0x12) == 2; }

bool is_animal(Address actor) {
    // The Neighbor record identifies animal species from chimpanzee (1) through boar (5).
    const auto neighbor = load<Address>(actor + 0x590);
    const auto species = load<std::int16_t>(neighbor + 0xc4);
    return neighbor && species >= 1 && species <= 5;
}

std::string source_name(Address selector) { return pal::symbol(load<Address>(selector + 0x14), 96); }

bool architecture_piece(std::string_view source) {
    return source.starts_with("roof_") || source.starts_with("wall_") || source.starts_with("door_") ||
           source.starts_with("window_") || source.starts_with("floor_");
}

constexpr std::uint64_t action_bit(int index) {
    return index >= 0 && index < 64 ? std::uint64_t{1} << index : 0;
}

Maintenance maintenance_for(std::string_view source) {
    // TTAB indices are local to the object's stock interaction table.
    if (architecture_piece(source) && !source.starts_with("floor_")) return {action_bit(0), action_bit(1)};
    if (source == "crafting_workbench_forge") return {0, action_bit(1)};
    if (source == "crafting_workbench_stone" || source == "crafting_workbench_bamboo" ||
        source == "crafting_workbench_wood") return {action_bit(1), 0};
    if (source == "electronics_radio_airplane") return {0, action_bit(3) | action_bit(7)};
    if (source.starts_with("resource_pile_") || source.starts_with("portal_hitchingpost_")) return {action_bit(0), 0};
    if (source.starts_with("firepit_") || source.starts_with("food_stove_")) return {action_bit(4) | action_bit(7), 0};
    if (source == "portal_ropebridge") return {action_bit(2), 0};
    if (source == "sand_buddy") return {action_bit(3), 0};
    if (source == "plumbing_hottub_hotspring") return {0, action_bit(1)};
    if (source.starts_with("plumbing_shower_") || source.starts_with("plumbing_sink_")) return {0, action_bit(2)};
    return {};
}

Category category_for(std::string_view source, bool person) {
    const auto starts_with = [&](std::initializer_list<std::string_view> prefixes) {
        return std::ranges::any_of(prefixes, [&](auto prefix) { return source.starts_with(prefix); });
    };
    if (source.starts_with("portal_")) return Category::passages;
    if (source == "source_marine_fish" || source == "resource_chicken" || source == "parrot") return Category::animals;
    if (person) return Category::people;
    if (architecture_piece(source) || source.starts_with("hut_") || source == "source_chicken_coop")
        return Category::buildings;
    if (starts_with({"bed_", "chair_", "sofa_", "table_", "lamp_", "rug_", "plumbing_", "stove_", "firepit_",
                     "crafting_workbench_"}) || source == "tools_sleep" || source == "accessory_sleeping_mat")
        return Category::furniture;
    if (starts_with({"source_plant_", "source_tree_", "source_bush_", "source_flower_", "plant_", "resource_food_",
                     "resource_fruit_"}) || source == "food_object" || source == "accessory_fish_food")
        return Category::plants_and_food;
    if (starts_with({"source_deposit_", "resource_"}) || source == "source_marine_clamrock") return Category::resources;
    return Category::objects;
}

Address object_guid(Address object) { return load<Address>(load<Address>(object + 0xe8) + 0x1c); }

bool uses_pickup_tile(std::string_view source) {
    return source == "heiroglyphic" || source == "llamacrown";
}

bool is_fishing_pole(std::string_view source) {
    return source == "tool_fishingpole" || source == "tool_fishingpole_wooden";
}

Address focused_tool() { return load<Address>(load<Address>(pie_menu) + 8); }

Address held_item(Address actor) {
    if (!actor || load<Address>(actor + 0x2e4) != actor) return 0;
    // The game uses this attachment for items picked up from the ground and items taken out of inventory.
    const auto carry_mode = load<int>(actor + 0x2f0);
    if (carry_mode != 2 && carry_mode != 3) return 0;
    const auto item = target_of(load<Address>(actor + 0x2e8));
    if (item.id <= 0 || item.object != load<Address>(actor + 0x2ec)) return 0;
    const auto source = source_name(item.selector);
    if (!source.starts_with("tools_") && !source.starts_with("tool_") && !source.starts_with("resource_fruit_") &&
        !source.starts_with("resource_food_") && source != "accessory_sleeping_mat") return 0;
    return item.object;
}

unsigned house_number() { return load<Address>(load<Address>(loaded_house) + 0x3c); }

int source_supply(Address object, int action_index) {
    if (action_index < 0 || action_index >= 3 || load<int>(object + 0x60) < 6) return -1;
    const auto attributes = load<Address>(object + 0x5c);
    if (!in_ram(attributes, 12) || load<std::int16_t>(attributes + action_index * 2) <= 0) return -1;
    // The source harvest behavior reads the resource ID and remaining quantity in paired slots.
    return load<std::int16_t>(attributes + (action_index + 3) * 2);
}

std::optional<int> inventory_quantity(Address inventory, std::uint16_t token) {
    const auto first = load<Address>(inventory + 4);
    const auto last = load<Address>(inventory + 8);
    if (first == last) return 0;
    if (last < first || last - first > 4096 || (last - first) % 4 || !in_ram(first, last - first)) return {};
    int quantity = 0;
    for (Address entry = first; entry < last; entry += 4) {
        const auto object = load<Address>(entry);
        if (load<Address>(object + 4) == inventory_token_vtable && load<std::uint16_t>(object + 8) == token)
            quantity += load<std::uint16_t>(object + 0xa);
    }
    return quantity;
}

std::string area_name(ps2::Cpu &cpu, unsigned house) {
    if (!house || house > load<Address>(0x004940bc)) return {};
    return label(game_call(cpu, localized_lot_name, {0, house - 1}).value_or(0));
}

bool simulation_paused() {
    const auto game = load<Address>(simulator);
    return !game || load<Address>(game + 0xd0) || load<Address>(game + 0xd4) ||
           load<Address>(game + 0xd8) || load<std::int16_t>(game + 0x5a);
}

bool in_lot(Point point, Address grid) {
    return grid && is_position(point, load<Address>(grid + 4), load<Address>(grid));
}

float distance_between(Point first, Point second) {
    return std::hypot(second.x - first.x, second.y - first.y);
}

Point center_of(Tile tile) { return {tile.column / 16.0f, tile.row / 16.0f, 0}; }

Tile tile_center(Point position) {
    return {static_cast<int>(position.y) * 16 + 8, static_cast<int>(position.x) * 16 + 8};
}

bool any_linked_part(Address object, const auto &predicate) {
    auto part = object;
    for (unsigned index = 0; index < 64; ++index) {
        const auto next = load<Address>(part + 0x13c);
        if (!next || next == object) break;
        const auto parent = load<Address>(next + 0x140);
        if (parent != object && parent != part) break;
        if (predicate(next)) return true;
        part = next;
    }
    return false;
}

bool completed_roof(Address object) {
    // The center tile records completion while some linked tiles keep their blueprint stage.
    const auto completed = [](Address part) {
        const auto attributes = load<Address>(part + 0x5c);
        const auto stage = load<std::int16_t>(attributes + 2);
        return attributes && stage != 1 && stage != 2;
    };
    return completed(object) || any_linked_part(object, completed);
}

bool any_placement_tile(Address object, Address grid, Point anchor, const auto &predicate) {
    if (predicate(anchor)) return true;
    const auto origin = center_of(load<Tile>(object + 0xc4));
    if (!in_lot(origin, grid)) return false;
    return any_linked_part(object, [&](Address part) {
        const auto point = center_of(load<Tile>(part + 0xc4));
        return in_lot(point, grid) && predicate({anchor.x + point.x - origin.x, anchor.y + point.y - origin.y, 0});
    });
}

struct Passage {
    Target target;
    Point position;
    unsigned house;
    float trigger;
    float notice;
};

struct DeferredPassage {
    Target portal;
    Address actor;
    Address grid;
    float radius;
};

std::vector<DeferredPassage> deferred_passages;

std::vector<Passage> registered_passages(Address grid, Address actor) {
    const auto system = load<Address>(load<Address>(simulator) + 0xa8);
    if (!system) return {};
    const auto head = system + 0x30;
    const auto level = load<Address>(actor + 0xe0);
    std::vector<Passage> passages;
    auto node = load<Address>(head);
    // The original passive-influence system stores a circular list of portals.
    for (unsigned i = 0; i < 512 && node != head && in_ram(node, 12); ++i) {
        const auto value = load<Address>(node + 8);
        node = load<Address>(node);
        if (load<Address>(value) != passage_vtable) continue;
        const auto target = target_of(load<Address>(value + 4));
        if (target.id <= 0 || load<Address>(target.object + 0xe0) != level) continue;
        const auto position = center_of(load<Tile>(target.object + 0xc4));
        const auto house = load<std::uint16_t>(value + 0x1c);
        // The trigger is stored as the squared radius in sixteenths of a tile.
        const auto radius_squared = load<int>(value + 0x18);
        const auto notice_squared = std::max(radius_squared, load<int>(value + 0x14));
        if (!in_lot(position, grid) || radius_squared <= 0) continue;
        passages.push_back({target, position, house, std::sqrt(static_cast<float>(radius_squared)) / 16,
                            std::sqrt(static_cast<float>(notice_squared)) / 16});
    }
    return passages;
}

bool inside_passage(Point point, const std::vector<Passage> &passages) {
    return std::any_of(passages.begin(), passages.end(), [&](const Passage &passage) {
        return distance_between(point, passage.position) <= passage.trigger + 0.1f;
    });
}

bool passage_is_deferred(Target portal, Address actor, Address grid) {
    return std::ranges::any_of(deferred_passages, [&](const DeferredPassage &passage) {
        return passage.portal == portal && passage.actor == actor && passage.grid == grid;
    });
}

void defer_passages_at_actor(Address actor, Address grid) {
    const auto position = center_of(load<Tile>(actor + 0xc4));
    for (const auto &passage : registered_passages(grid, actor)) {
        if (distance_between(position, passage.position) <= passage.trigger &&
            !passage_is_deferred(passage.target, actor, grid))
            deferred_passages.push_back({passage.target, actor, grid, passage.trigger});
    }
}

float camera_heading(Address direct) {
    // The native joystick transform uses the rendered camera's eye and focus.
    // Its camera track can keep turning while the rendered view is held in place.
    const auto view = load<Address>(direct + 4);
    if (view) {
        const auto eye = load<Point>(view + 0x660);
        const auto focus = load<Point>(view + 0x6fc);
        const auto dx = focus.x - eye.x;
        const auto dy = focus.y - eye.y;
        if (std::isfinite(dx) && std::isfinite(dy) && dx * dx + dy * dy > 0.000001f)
            return std::atan2(dy, -dx);
    }
    const auto camera = load<Address>(direct + 0x84);
    return load<float>(load<Address>(camera + 0x164) + 0x34);
}

Guidance bearing(Point player, Point target, float heading) {
    const auto dx = target.x - player.x;
    const auto dy = target.y - player.y;
    const auto sine = std::sin(heading);
    const auto cosine = std::cos(heading);
    const auto distance = distance_between(player, target);
    if (!std::isfinite(heading) || distance < 0.001f) return {0, 1, true};
    return {(sine * dx + cosine * dy) / distance, (-cosine * dx + sine * dy) / distance,
            distance <= arrival_radius};
}

int clock_direction(Point player, Point target, float heading) {
    const auto relative = bearing(player, target, heading);
    const auto angle = std::atan2(relative.right, relative.forward);
    const int hour = (static_cast<int>(std::lround(angle * 6 / std::numbers::pi_v<float>)) + 12) % 12;
    return hour ? hour : 12;
}

Address instance_of(Address object) {
    const Address vtable = load<Address>(object + 0x50);
    const Address method = load<Address>(vtable + 0xb4);
    if (method != 0x001e3840 && method != 0x001ffce0) return 0;
    const Address bridge = load<Address>(object + 0x10);
    const Address bridge_table = load<Address>(bridge);
    if (load<Address>(bridge_table + 0x2c) != 0x00344890) return 0;
    const Address instance = bridge + load<std::int16_t>(bridge_table + 0x28);
    return load<Address>(instance + 0x390) == object ? instance : 0;
}

std::optional<Point> sleeping_mat_position(Address root, Address grid) {
    // The two linked pieces of the placed mat use terrain coordinates for their interactions.
    auto part = root;
    for (int index = 0; index < 2; ++index) {
        const auto tile = load<Tile>(part + 0xc4);
        auto point = center_of(tile);
        point.z = load<float>(part + 0xcc) / 16.0f;
        if (tile.row >= 16 && tile.column >= 16 && in_lot(point, grid)) return point;
        part = load<Address>(part + 0x13c);
        if (!part || load<Address>(part + 0x140) != root) break;
    }
    return {};
}

std::optional<Point> object_position(Address object, Address grid, std::string_view source, bool passive = false) {
    if (source == "tools_sleep") return sleeping_mat_position(object, grid);
    if (source == "accessory_sleeping_mat") {
        const auto tile = load<Tile>(object + 0xc4);
        if (tile.row < 16 || tile.column < 16 || !in_lot(center_of(tile), grid)) return {};
    }
    const auto next_tile = load<Address>(object + 0x13c);
    const bool multi_tile = next_tile && load<Address>(next_tile + 0x140) == object;
    const bool rooted = source.starts_with("source_plant_") || source.starts_with("source_tree_");
    if (passive || source.starts_with("portal_") || multi_tile || rooted || architecture_piece(source) || uses_pickup_tile(source)) {
        // Some objects draw away from the terrain tile used by their interactions.
        auto position = center_of(load<Tile>(object + 0xc4));
        position.z = load<float>(object + 0xcc) / 16.0f;
        if (in_lot(position, grid)) return position;
    }
    const auto instance = instance_of(object);
    const auto position = load<Point>(instance + 0x54);
    return instance && in_lot(position, grid) ? std::optional{position} : std::nullopt;
}

std::optional<Point> target_position(const Item &item, Address grid, bool for_camera = false) {
    const auto &target = item.target;
    if (load<Address>(target.object + 0xec) != target.selector ||
        load<std::int16_t>(target.object + 0xc0) != target.id) return {};
    if (item.held) {
        const auto actor = load<Address>(selected_sim);
        const bool pole_in_use = focused_tool() == target.object && is_fishing_pole(source_name(target.selector));
        if (held_item(actor) != target.object && !pole_in_use) return {};
        const auto point = center_of(load<Tile>(actor + 0xc4));
        return in_lot(point, grid) ? std::optional{point} : std::nullopt;
    }
    if (item.approach && !for_camera) return center_of(*item.approach);
    return object_position(target.object, grid, source_name(target.selector), item.passive_passage);
}

std::optional<Tile> interaction_approach(ps2::Cpu &cpu, Address object, int slot_index, Address grid) {
    constexpr Address slot_size = 0x3c;
    const auto begin = load<Address>(object + 0x100);
    const auto end = load<Address>(object + 0x104);
    const auto slot = begin + slot_index * slot_size;
    if (!in_ram(begin, slot_size) || slot + slot_size > end || !in_ram(slot, slot_size)) return {};
    // These PAL interactions route to a fixed slot on the ground.
    // The route's offset uses row and column order and follows the object's facing.
    const auto facing = game_call(cpu, object_variable, {object + 0x84, 1}).value_or(0);
    if (!in_ram(facing, 2)) return {};
    const auto row = load<float>(slot + 4);
    const auto column = load<float>(slot + 8);
    const auto flags = load<Address>(slot + 0x1c);
    if (!std::isfinite(row) || !std::isfinite(column) || (flags & 0x100ff)) return {};
    const auto origin = load<Tile>(object + 0xc4);
    auto point = center_of(origin);
    switch (flags & 0x200 ? 0 : load<std::int16_t>(facing)) {
        case 0: point.x += column / 16; point.y += row / 16; break;
        case 2: point.x += row / 16; point.y -= column / 16; break;
        case 4: point.x -= column / 16; point.y -= row / 16; break;
        case 6: point.x -= row / 16; point.y += column / 16; break;
        default: return {};
    }
    if (!in_lot(point, grid)) return {};
    return tile_center(point);
}

std::string interaction_name(ps2::Cpu &cpu, Address action) {
    const auto bstring = game_call(cpu, get_interaction_name, {action}).value_or(0);
    auto name = label(load<Address>(load<Address>(bstring)));
    if (auto separator = name.find_last_of('/'); separator != std::string::npos && separator + 1 < name.size())
        name.erase(0, separator + 1);
    return name;
}

bool action_disabled(Address action) { return (load<Address>(action + 0x34) & 0x7000) == 0x4000; }

std::vector<Action> available_actions(ps2::Cpu &cpu, Address object, Address actor, bool log) {
    const Address list = cpu.r[29].w[0] - 0x40;
    if (!in_ram(list, 8)) return {};
    store(list, std::uint64_t{0});
    if (!game_call(cpu, get_interactions, {object, list, actor, 64, 0})) return {};
    std::vector<Action> actions;
    Address action = load<Address>(list);
    for (unsigned index = 0; index < 64 && in_ram(action, 0x40); ++index) {
        if (action_disabled(action)) {
            action = load<Address>(action + 4);
            continue;
        }
        Action candidate{interaction_name(cpu, action), load<int>(action + 0x14), load<Address>(action + 0xc)};
        if (log) std::fprintf(stderr, "[world] action %08x index %d %s\n", object, candidate.index, candidate.name.c_str());
        if (!candidate.name.empty() && std::find(actions.begin(), actions.end(), candidate) == actions.end())
            actions.push_back(std::move(candidate));
        const Address next = load<Address>(action + 4);
        if (next == action) break;
        action = next;
    }
    game_call(cpu, clear_interactions, {list});
    return actions;
}

struct ScanPosition {
    Address grid;
    Point player;
    float heading;
};

std::optional<Item> attention_item(const Item &object, const std::vector<Action> &actions, Maintenance maintenance,
                                   const ScanPosition &scan_position) {
    if (!(maintenance.build | maintenance.repair)) return {};
    const auto matches = [](const Action &action, std::uint64_t mask) { return (mask & action_bit(action.index)) != 0; };
    auto action = std::ranges::find_if(actions, [&](const Action &entry) { return matches(entry, maintenance.build); });
    const bool construction = action != actions.end();
    if (!construction)
        action = std::ranges::find_if(actions, [&](const Action &entry) { return matches(entry, maintenance.repair); });
    if (action == actions.end()) return {};
    auto item = object;
    item.category = Category::attention;
    item.attention_actions = construction ? maintenance.build : maintenance.repair;
    item.task = action->name;
    // The menu still belongs to the root, but some construction interactions take place at a linked tile.
    if (action->target && load<Address>(action->target + 0x140) == object.target.object) {
        const auto tile = load<Tile>(action->target + 0xc4);
        const auto position = center_of(tile);
        if (in_lot(position, scan_position.grid)) {
            item.approach = tile;
            item.distance = distance_between(scan_position.player, position);
            item.hour = clock_direction(scan_position.player, position, scan_position.heading);
        }
    }
    return item;
}

struct BuildingPart {
    Item item;
    std::string source;
    std::vector<PlacementCell> cells;  // The root cell is first.
    bool roof;
};

struct BuildingGroup {
    std::vector<std::size_t> parts;  // The first part identifies the group.
    bool sheltered;
};

std::vector<BuildingGroup> group_building_parts(const std::vector<BuildingPart> &parts) {
    std::vector<BuildingGroup> groups;
    std::vector<bool> assigned(parts.size());
    std::vector<std::vector<std::size_t>> matches;

    // The game saves each placed component separately. Match stock hut plans by selector and rotated
    // root tile so a plan with several roofs still represents one structure after loading a save.
    for (std::size_t index = 0; index < parts.size(); ++index) {
        const auto &anchor = parts[index];
        if (!anchor.roof) continue;
        const auto origin = anchor.cells.front();
        for (const auto &recipe : hut_recipes::recipes) {
            if (recipe.parts.size() < 2 || recipe.parts.front().source != anchor.source) continue;
            for (std::size_t rotation = 0; rotation < 4; ++rotation) {
                std::vector<std::size_t> match{index};
                for (const auto &expected : recipe.parts.subspan(1)) {
                    const int row = expected.row, column = expected.column;
                    const auto offset = std::array{PlacementCell{row, column}, PlacementCell{-column, row},
                                                   PlacementCell{-row, -column}, PlacementCell{column, -row}}[rotation];
                    const PlacementCell cell{origin.row + offset.row, origin.column + offset.column};
                    const auto found = std::ranges::find_if(parts, [&](const BuildingPart &part) {
                        const auto position = static_cast<std::size_t>(&part - parts.data());
                        return part.source == expected.source && part.cells.front() == cell &&
                               std::ranges::find(match, position) == match.end();
                    });
                    if (found != parts.end()) match.push_back(static_cast<std::size_t>(found - parts.begin()));
                    else if (expected.source.starts_with("roof_")) {
                        match.clear();
                        break;
                    }
                }
                // Native placement can omit an individual opening or wall.
                if (match.size() > 1 && match.size() + 1 >= recipe.parts.size()) matches.push_back(std::move(match));
            }
        }
    }
    std::stable_sort(matches.begin(), matches.end(), [](const auto &a, const auto &b) { return a.size() > b.size(); });
    for (auto &match : matches) {
        if (std::ranges::any_of(match, [&](std::size_t index) { return assigned[index]; })) continue;
        for (const auto index : match) assigned[index] = true;
        groups.push_back({std::move(match), true});
    }

    for (std::size_t index = 0; index < parts.size(); ++index) {
        if (!parts[index].roof || assigned[index]) continue;
        groups.push_back({{index}, true});
        assigned[index] = true;
    }

    // For structures built piece by piece, attach a component to its unique closest roof.
    // Shared boundaries remain independent. Two roof groups are never joined by a shared wall.
    for (std::size_t index = 0; index < parts.size(); ++index) {
        if (assigned[index]) continue;
        int best_score = 0;
        BuildingGroup *nearest = nullptr;
        for (auto &group : groups) {
            int overlap = 0;
            bool adjacent = false;
            for (const auto member : group.parts) {
                if (!parts[member].roof) continue;
                for (const auto cell : parts[index].cells) {
                    for (const auto roof_cell : parts[member].cells) {
                        const int distance = std::abs(cell.row - roof_cell.row) + std::abs(cell.column - roof_cell.column);
                        overlap += distance == 0;
                        adjacent |= distance == 1;
                    }
                }
            }
            const int score = overlap ? overlap + 1 : adjacent && !parts[index].source.starts_with("floor_") ? 1 : 0;
            if (score > best_score) {
                best_score = score;
                nearest = &group;
            } else if (score == best_score) {
                nearest = nullptr;
            }
        }
        if (nearest) {
            nearest->parts.push_back(index);
            assigned[index] = true;
        }
    }
    for (std::size_t index = 0; index < parts.size(); ++index) {
        if (!assigned[index]) groups.push_back({{index}, false});
    }
    return groups;
}

void add_building_groups(ps2::Cpu &cpu, Address actor, std::vector<Item> &items,
                         const std::vector<BuildingPart> &parts, const ScanPosition &scan_position, bool log) {
    for (const auto &group : group_building_parts(parts)) {
        const auto &anchor = parts[group.parts.front()];
        const auto name = group.sheltered && group.parts.size() > 1 ? std::string(tr("Szałas"))
            : label(game_call(cpu, get_menu_name, {anchor.item.target.object}).value_or(0));
        if (name.empty()) continue;
        std::optional<Item> attention;
        int priority = 0;
        bool complete = true;
        for (const auto index : group.parts) {
            const auto &part = parts[index];
            if (part.roof && !completed_roof(part.item.target.object)) complete = false;
            const bool grouped_door = group.parts.size() > 1 && part.source.starts_with("door_");
            if (!part.roof && !grouped_door && priority == 3) continue;
            const auto codes = maintenance_for(part.source);
            if (!(codes.build | codes.repair)) continue;
            const auto actions = available_actions(cpu, part.item.target.object, actor, log);
            if (grouped_door && std::ranges::any_of(actions, [&](const Action &action) {
                    return ((codes.build | codes.repair) & action_bit(action.index)) == 0;
                })) {
                auto door = part.item;
                door.category = Category::objects;
                door.name = label(game_call(cpu, get_menu_name, {door.target.object}).value_or(0));
                if (!door.name.empty()) items.push_back(std::move(door));
            }
            auto candidate = attention_item(part.item, actions, codes, scan_position);
            if (!candidate) continue;
            const bool construction = (candidate->attention_actions & codes.build) != 0;
            const int candidate_priority = construction ? (part.roof ? 3 : 2) : 1;
            if (candidate_priority > priority ||
                (candidate_priority == priority && candidate->distance < attention->distance)) {
                attention = std::move(candidate);
                priority = candidate_priority;
            }
        }
        if (group.sheltered ? complete : priority < 2) {
            auto building = anchor.item;
            building.building = anchor.item.target;
            building.name = name;
            items.push_back(std::move(building));
        }
        if (attention) {
            attention->building = anchor.item.target;
            attention->name = name;
            items.push_back(std::move(*attention));
        }
    }
}

std::vector<Item> scan(ps2::Cpu &cpu, Address actor, Address grid, Address direct, ScanScope scope, bool log) {
    const auto rows = load<Address>(grid);
    const auto columns = load<Address>(grid + 4);
    const auto first_cell = load<Address>(grid + 8);
    const auto player = load<Point>(direct + 8);
    const auto heading = camera_heading(direct);
    const ScanPosition scan_position{grid, player, heading};
    const auto carried = held_item(actor);
    const auto focused = focused_tool();
    if (rows > 512 || columns > 512 || !is_position(player, columns, rows) ||
        !in_ram(first_cell, rows * columns * 16)) return {};

    std::unordered_set<Address> visited;
    std::unordered_set<Address> routed_objects;
    std::vector<Item> items;
    std::vector<BuildingPart> building_parts;
    const auto level = load<Address>(actor + 0xe0);
    const auto add = [&](Address object) {
        if (ps2::halted() || !in_ram(object, 0xf0) || object == actor || !visited.insert(object).second) return;
        auto target = target_of(object);
        const auto selector = target.selector;
        const auto definition = load<Address>(object + 0xe8);
        if (!in_ram(selector, 0xb8) || !in_ram(definition, 0x20)) return;
        const auto source = source_name(selector);
        if (scope == ScanScope::location) {
            if (source.starts_with("hut_placement_")) return;
            if (architecture_piece(source)) {
                if (load<Address>(object + 0x140) || load<Address>(object + 0xe0) != level) return;
                const auto position = center_of(load<Tile>(object + 0xc4));
                if (!in_lot(position, grid)) return;
                BuildingPart part{{target, Category::buildings, {}, distance_between(player, position),
                                   clock_direction(player, position, heading)}, source, {}, source.starts_with("roof_")};
                const auto include_cell = [&](Point point) {
                    if (!in_lot(point, grid)) return;
                    const PlacementCell cell{static_cast<int>(point.y), static_cast<int>(point.x)};
                    if (std::ranges::find(part.cells, cell) == part.cells.end()) part.cells.push_back(cell);
                };
                include_cell(position);
                any_linked_part(object, [&](Address linked) {
                    include_cell(center_of(load<Tile>(linked + 0xc4)));
                    return false;
                });
                building_parts.push_back(std::move(part));
                return;
            }
        }
        const auto guid = load<Address>(definition + 0x1c);
        const bool ground_mat = guid == sleeping_mat_ground_guid;
        const bool portable_mat = guid == sleeping_mat_accessory_guid;
        if (source == "tools_sleep" && !ground_mat) return;
        // The quick-tool menu supplies the fishing pole before the cast attaches it to the Sim.
        const bool held = object == carried || (object == focused && is_fishing_pole(source));
        const bool passage = source.starts_with("portal_");
        const bool limited_range = scope == ScanScope::interaction && !passage;
        auto position = held ? std::optional{player} : object_position(object, grid, source);
        if (!position) return;
        if (limited_range && distance_between(player, *position) > interaction_search_radius) return;
        const bool person = is_person(selector);
        const bool has_interaction_table = load<std::int16_t>(definition + 0x14) != 0;
        const bool known_target = person || held || portable_mat || ground_mat || has_interaction_table;
        const bool forge = source == "crafting_workbench_forge";
        const auto maintenance = scope == ScanScope::location && !held ? maintenance_for(source) : Maintenance{};
        const auto actions = passage || forge || !known_target || (maintenance.build | maintenance.repair)
            ? available_actions(cpu, object, actor, log) : std::vector<Action>{};
        if (actions.empty() && (passage || !known_target)) return;
        std::optional<Tile> approach;
        const bool ancient_stairs = source == "portal_ancientstaircase_exterior" || source == "portal_ancientstaircase_interior";
        const bool has_forge_route = forge && std::any_of(actions.begin(), actions.end(),
            [](const Action &action) { return action.index == 2; });
        const int slot = source == "portal_steamvent" ? 4 : (ancient_stairs || has_forge_route) ? 0 : -1;
        if (slot >= 0 && !actions.empty()) {
            // Several parts of a large object can present the same interaction.
            const auto actual = target_of(actions.front().target);
            if (actual.id > 0 && source_name(actual.selector) == source)
                approach = interaction_approach(cpu, actual.object, slot, grid);
            if (approach) {
                if (!routed_objects.insert(actual.object).second) return;
                target = actual;
                position = center_of(*approach);
            }
        }
        const float distance = distance_between(player, *position);
        if (limited_range && distance > interaction_search_radius) return;
        if (log) std::fprintf(stderr, "[world] checked %08x instance %08x actions %zu %.2f\n",
                              object, instance_of(object), actions.size(), distance);
        auto name = person ? sim_name(cpu, object) : label(game_call(cpu, get_menu_name, {object}).value_or(0));
        if (name.empty()) return;
        const int hour = clock_direction(player, *position, heading);
        // The beds offer sleep when approached from a side of their interaction tile.
        const float reach = uses_pickup_tile(source) ? 1.25f : approach ? 0.75f : arrival_radius;
        const float object_reach = source.starts_with("bed_") ? 1.25f : reach;
        const auto category = person && is_animal(object) ? Category::animals : category_for(source, person);
        Item item{target, category, std::move(name), distance, hour, false, object_reach, held, approach};
        auto attention = attention_item(item, actions, maintenance, scan_position);
        const bool only_construction = attention && (attention->attention_actions & maintenance.build) &&
            category != Category::passages && std::ranges::all_of(actions, [&](const Action &action) {
                return ((maintenance.build | maintenance.repair) & action_bit(action.index)) != 0;
            });
        if (!only_construction && !(scope == ScanScope::location && source.starts_with("resource_pile_")))
            items.push_back(std::move(item));
        if (attention) items.push_back(std::move(*attention));
    };

    // The direct-control menu also carries a current tool target, such as a mat in the Sim's hand.
    add(carried);
    add(focused);
    // Sims in motion and both forms of the sleeping mat can be absent from the occupancy grid.
    const auto [first, last] = object_registry();
    for (auto entry = first; entry < last; entry += sizeof(Address)) {
        const auto target = target_of(load<Address>(entry));
        const auto id = (entry - first) / sizeof(Address) + 1;
        if (target.id <= 0 || static_cast<unsigned>(target.id) != id ||
            load<Address>(target.object + 0xe0) != level) continue;
        const auto guid = object_guid(target.object);
        if ((scope == ScanScope::location && architecture_piece(source_name(target.selector))) ||
            guid == sleeping_mat_ground_guid || guid == sleeping_mat_accessory_guid || (is_person(target.selector) &&
            in_lot(center_of(load<Tile>(target.object + 0xc4)), grid))) add(target.object);
    }
    for (Address cell = first_cell; cell < first_cell + rows * columns * 16; cell += 16) {
        const Address begin = load<Address>(cell);
        const Address end = load<Address>(cell + 4);
        if (end <= begin || end - begin > 4096 || (end - begin) % 4 || !in_ram(begin, end - begin)) continue;
        for (Address slot = begin; slot < end; slot += 4) add(load<Address>(slot));
    }
    if (scope == ScanScope::location) add_building_groups(cpu, actor, items, building_parts, scan_position, log);
    auto passages = registered_passages(grid, actor);
    std::stable_sort(passages.begin(), passages.end(), [&](const Passage &a, const Passage &b) {
        return distance_between(player, a.position) < distance_between(player, b.position);
    });
    std::unordered_set<unsigned> destinations;
    for (const auto &passage : passages) {
        if (passage.house == house_number() || !destinations.insert(passage.house).second) continue;
        auto name = area_name(cpu, passage.house);
        if (name.empty()) continue;
        items.push_back({passage.target, Category::passages, std::move(name),
                         distance_between(player, passage.position), clock_direction(player, passage.position, heading),
                         true, passage.notice});
    }
    std::stable_sort(items.begin(), items.end(), [](const Item &a, const Item &b) {
        return a.distance < b.distance;
    });
    return items;
}

bool same_item(const Item &a, const Item &b) {
    return a.category == b.category && (a.building.object ? a.building == b.building : a.target == b.target);
}

bool same_navigation_target(const Item &a, const Item &b) {
    return a.target == b.target && a.category == b.category && a.approach == b.approach;
}

std::string update_selection(ScanStep request) {
    const auto category_size = [](Category category) {
        return std::count_if(scanner.items.begin(), scanner.items.end(), [&](const Item &item) {
            return item.category == category;
        });
    };
    if (scanner.items.empty()) return tr("W tej lokacji nie ma celów skanera.");
    if (request.category || !category_size(scanner.category)) {
        int current = static_cast<int>(scanner.category);
        const int count = static_cast<int>(Category::count);
        for (int i = 0; i < count; ++i) {
            current = (current + request.direction + count) % count;
            const auto category = static_cast<Category>(current);
            if (!category_size(category)) continue;
            scanner.category = category;
            scanner.selection.reset();
            break;
        }
    }

    std::vector<const Item *> in_category;
    for (const auto &item : scanner.items) {
        if (item.category == scanner.category) in_category.push_back(&item);
    }
    const auto current = std::find_if(in_category.begin(), in_category.end(), [&](const Item *item) {
        return scanner.selection && same_item(*scanner.selection, *item);
    });
    const auto size = static_cast<int>(in_category.size());
    int index = current == in_category.end() ? (request.direction > 0 || request.category ? 0 : size - 1)
        : (static_cast<int>(current - in_category.begin()) + request.direction + size) % size;
    scanner.selection = *in_category[index];
    const auto &item = *scanner.selection;
    const auto distance = std::lround(item.distance * 10);
    std::string speech = tr(category_names[static_cast<int>(scanner.category)]);
    speech += ". ";
    speech += item.name + ". ";
    if (!item.task.empty()) speech += item.task + ". ";
    if (item.held) speech += tr("W ręku. ");
    else speech += locale::format("Godzina {0}", std::to_string(item.hour)) + tr(". Odległość ") +
        std::to_string(distance / 10) + (std::string_view(locale::language()) == "en" ? "." : ",") +
        std::to_string(distance % 10) + ". ";
    return speech + std::to_string(index + 1) + tr(" z ") + std::to_string(size) + ".";
}

std::optional<Tile> stand_near(ps2::Cpu &cpu, Address actor, Address grid, Point player, Point target, float reach,
                               std::optional<Tile> avoid = {}, bool change_side = false, std::optional<Tile> approach = {},
                               std::span<const Tile> blocked = {}, bool allow_passage_tile = false) {
    const Address scratch = cpu.r[29].w[0] - 0x60;
    const Address output = scratch + 0x30;
    if (!in_ram(scratch, 0x38)) return {};
    const auto table = load<Address>(actor + 0x50);
    const auto can_place = load<Address>(table + 0x134);
    const auto adjusted = actor + load<std::int16_t>(table + 0x130);
    const auto level = load<Address>(actor + 0xe0);
    if (!can_place || level == 0 || level > 16) return {};
    const auto passages = registered_passages(grid, actor);
    std::optional<Tile> exit_tile;
    const bool may_use_exit_tile = allow_passage_tile && inside_passage(target, passages);
    const auto unavailable = [&](Tile tile) { return tile == avoid || std::ranges::find(blocked, tile) != blocked.end(); };
    const auto can_stand = [&](Tile tile) {
        const auto point = center_of(tile);
        if (unavailable(tile) || !in_lot(point, grid)) return false;
        const bool at_exit = inside_passage(point, passages);
        if (at_exit && (!may_use_exit_tile || exit_tile)) return false;
        store(output, tile);
        if (!game_call(cpu, can_place, {adjusted, output, level, 0, 0}).value_or(0)) return false;
        if (at_exit) exit_tile = tile;
        return !at_exit;
    };
    if (approach && can_stand(*approach)) return approach;
    const float from = std::atan2(player.y - target.y, player.x - target.x) +
        (change_side ? std::numbers::pi_v<float> / 2 : 0);
    for (const float radius : {1.0f, std::min(1.5f, reach), reach - 0.25f}) {
        for (const float offset : {0.0f, 0.7854f, -0.7854f, 1.5708f, -1.5708f, 2.3562f, -2.3562f, 3.1416f}) {
            const Point adjacent{target.x + radius * std::cos(from + offset),
                                 target.y + radius * std::sin(from + offset), target.z};
            if (!in_lot(adjacent, grid)) continue;
            store(scratch, LocationQuery{1, tile_center(adjacent), static_cast<std::int32_t>(level)});
            if (!game_call(cpu, find_good_location, {actor, scratch, output}).value_or(0)) continue;
            const auto tile = load<Tile>(output);
            const float gap = distance_between(center_of(tile), target);
            if (gap >= 0.4f && gap <= reach - 0.12f && can_stand(tile)) return tile;
        }
    }
    return exit_tile;
}

bool relocate(ps2::Cpu &cpu, Address actor, Tile destination) {
    const Address output = cpu.r[29].w[0] - 0x30;
    const Address table = load<Address>(actor + 0x50);
    const Address place = load<Address>(table + 0x13c);
    const Address adjusted = actor + load<std::int16_t>(table + 0x138);
    const Address force_location = load<Address>(table + 0x17c);
    const Address force_this = actor + load<std::int16_t>(table + 0x178);
    if (!place || !force_location || !load<Address>(actor + 0x5f0) ||
        !in_ram(output, sizeof destination)) return false;
    store(output, destination);
    if (!game_call(cpu, place, {adjusted, output, load<Address>(actor + 0xe0), 0, 0})) return false;
    const auto actual = load<Tile>(actor + 0xc4);
    if (actual.row != destination.row || actual.column != destination.column) return false;
    return game_call(cpu, force_location, {force_this}).has_value();
}

std::optional<float> ground_height(ps2::Cpu &cpu, Point point) {
    const Address input = cpu.r[29].w[0] - 0x60;
    const Address output = input + 0x10;
    if (!in_ram(input, 0x14)) return {};
    store(input, point);
    // The game's ground query casts down from this height above the input.
    // A null cache leaves the actor and its terrain cache untouched.
    const auto previous_f12 = std::exchange(cpu.f[12], std::bit_cast<std::uint32_t>(1000.0f));
    const auto hit = game_call(cpu, get_ground_height, {input, output, 0});
    cpu.f[12] = previous_f12;
    const auto height = load<float>(output);
    return hit.value_or(0) && std::isfinite(height) ? std::optional{height} : std::nullopt;
}

bool steep_direct_path(ps2::Cpu &cpu, Point start, Point goal) {
    const auto length = distance_between(start, goal);
    const int segments = static_cast<int>(std::ceil(length));
    if (segments < 1) return false;
    const float max_rise = 0.6f * length / segments;
    auto previous = ground_height(cpu, start);
    for (int step = 1; step <= segments && !ps2::halted(); ++step) {
        const auto ratio = static_cast<float>(step) / segments;
        const auto height = ground_height(cpu, {std::lerp(start.x, goal.x, ratio), std::lerp(start.y, goal.y, ratio), 0});
        if (previous && height && std::abs(*height - *previous) > max_rise) return true;
        previous = height;
    }
    return false;
}

std::vector<Point> path_to(ps2::Cpu &cpu, Address actor, Address grid, Point start, Point goal,
                           std::span<const Tile> blocked, bool use_terrain) {
    const int start_x = static_cast<int>(start.x);
    const int start_y = static_cast<int>(start.y);
    const int goal_x = static_cast<int>(goal.x);
    const int goal_y = static_cast<int>(goal.y);
    const int margin = use_terrain ? 16 : 5;
    const int left = std::max(0, std::min(start_x, goal_x) - margin);
    const int top = std::max(0, std::min(start_y, goal_y) - margin);
    const int right = std::min(static_cast<int>(load<Address>(grid + 4)) - 1, std::max(start_x, goal_x) + margin);
    const int bottom = std::min(static_cast<int>(load<Address>(grid)) - 1, std::max(start_y, goal_y) + margin);
    const int width = right - left + 1;
    const int height = bottom - top + 1;
    if (!in_lot(start, grid) || !in_lot(goal, grid) || width < 1 || height < 1 || width * height > 16384)
        return {};
    const auto index = [&](int x, int y) { return (y - top) * width + (x - left); };
    const auto point = [&](int cell) { return Point{left + cell % width + 0.5f, top + cell / width + 0.5f, 0}; };
    const auto estimate = [&](int cell) { return distance_between(point(cell), goal); };
    const auto table = load<Address>(actor + 0x50);
    const auto can_place = load<Address>(table + 0x134);
    const auto adjusted = actor + load<std::int16_t>(table + 0x130);
    const auto level = load<Address>(actor + 0xe0);
    const Address scratch = cpu.r[29].w[0] - 0x30;
    if (!can_place || !level || !in_ram(scratch, sizeof(Tile))) return {};

    struct Node {
        float cost = std::numeric_limits<float>::infinity();
        int predecessor = -1;
        std::optional<bool> passable;
        float elevation = std::numeric_limits<float>::quiet_NaN();
    };
    struct Visit {
        float score;
        int cell;
        bool operator>(const Visit &other) const { return score > other.score; }
    };
    std::vector<Node> nodes(width * height);
    for (const auto tile : blocked) {
        const int x = tile.column / 16;
        const int y = tile.row / 16;
        if (x >= left && x <= right && y >= top && y <= bottom) nodes[index(x, y)].passable = false;
    }
    const auto passable = [&](int x, int y) {
        const auto cell = index(x, y);
        auto &node = nodes[cell];
        if (!node.passable.has_value()) {
            store(scratch, Tile{y * 16 + 8, x * 16 + 8});
            node.passable = game_call(cpu, can_place, {adjusted, scratch, level, 0, 0}).value_or(0) != 0;
            if (*node.passable && use_terrain)
                node.elevation = ground_height(cpu, point(cell)).value_or(node.elevation);
        }
        return *node.passable;
    };
    std::priority_queue<Visit, std::vector<Visit>, std::greater<Visit>> open;
    const auto initial = index(start_x, start_y);
    const auto destination = index(goal_x, goal_y);
    nodes[initial].cost = 0;
    nodes[initial].passable = true;
    if (use_terrain)
        nodes[initial].elevation = ground_height(cpu, point(initial)).value_or(nodes[initial].elevation);
    open.push({estimate(initial), initial});
    while (!open.empty() && !ps2::halted()) {
        const auto [score, cell] = open.top();
        open.pop();
        if (cell == destination) {
            std::vector<Point> path{goal};
            for (int at = nodes[cell].predecessor; at >= 0 && at != initial; at = nodes[at].predecessor)
                path.push_back(point(at));
            return path;
        }
        if (score > nodes[cell].cost + estimate(cell) + 0.001f) continue;
        const int x = left + cell % width;
        const int y = top + cell / width;
        for (int dy = -1; dy <= 1; ++dy) {
            for (int dx = -1; dx <= 1; ++dx) {
                const int nx = x + dx;
                const int ny = y + dy;
                if ((!dx && !dy) || nx < left || nx > right || ny < top || ny > bottom) continue;
                const auto next = index(nx, ny);
                const bool diagonal = dx && dy;
                const float length = diagonal ? 1.414214f : 1.0f;
                if (nodes[cell].cost + length >= nodes[next].cost || !passable(nx, ny)) continue;
                if (diagonal && (!passable(nx, y) || !passable(x, ny))) continue;
                const auto rise = nodes[next].elevation - nodes[cell].elevation;
                const float slope_cost = std::isfinite(rise) ? 20.0f * rise * rise / length : 0.0f;
                const auto cost = nodes[cell].cost + length + slope_cost;
                if (cost >= nodes[next].cost) continue;
                nodes[next].cost = cost;
                nodes[next].predecessor = cell;
                open.push({cost + estimate(next), next});
            }
        }
    }
    return {};
}

Walking begin_walk(ps2::Cpu &cpu, const Item &item, Address grid, Address actor, Point player,
                   Point goal, bool use_target_tile = false) {
    std::vector<Point> path;
    if (!item.passive_passage && steep_direct_path(cpu, player, goal)) {
        if (use_target_tile) {
            const auto adjacent = stand_near(cpu, actor, grid, player, goal, item.reach, {}, false, item.approach,
                                             {}, item.category != Category::passages);
            if (adjacent) goal = center_of(*adjacent);
        }
        path = path_to(cpu, actor, grid, player, goal, {}, true);
    }
    if (path.empty()) path.push_back(goal);
    const auto frame = ps2::frame_count();
    return {item, grid, actor, frame, frame, distance_between(player, path.back()), std::move(path)};
}

bool use_action(ps2::Cpu &cpu, Address actor, Address object, const Action &selection) {
    const auto menu = load<Address>(pie_menu);
    const Address list = cpu.r[29].w[0] - 0x40;
    if (!menu || !in_ram(list, 8)) return false;
    store(list, std::uint64_t{0});
    if (!game_call(cpu, get_interactions, {object, list, actor, 64, 0})) return false;
    bool queued = false;
    Address action = load<Address>(list);
    for (unsigned index = 0; index < 64 && in_ram(action, 0x40); ++index) {
        if (!action_disabled(action) && load<int>(action + 0x14) == selection.index &&
            load<Address>(action + 0xc) == selection.target &&
            interaction_name(cpu, action) == selection.name) {
            queued = game_call(cpu, choose_action, {menu, object, action, 0}).value_or(0) != 0;
            break;
        }
        action = load<Address>(action + 4);
    }
    game_call(cpu, clear_interactions, {list});
    return queued;
}

void announce(std::string message) {
    if (diagnostic) std::fprintf(stderr, "[world] %s\n", message.c_str());
    std::lock_guard lock(scanner.mutex);
    scanner.announcement = std::move(message);
}

std::optional<std::pair<Address, Address>> action_queue(Address actor) {
    const auto begin = load<Address>(actor + 0x528);
    const auto end = load<Address>(actor + 0x52c);
    if (end <= begin || end - begin > 384 || (end - begin) % 12 || !in_ram(begin, end - begin)) return {};
    return std::pair{begin, end};
}

bool has_queued_action(Address actor, Address object) {
    if (const auto queue = action_queue(actor)) {
        for (auto entry = queue->first; entry < queue->second; entry += 12) {
            if (load<Address>(entry) == object) return true;
        }
    }
    return false;
}

void keep_passage_for_interaction(ps2::Cpu &cpu) {
    const auto actor = cpu.r[22].w[0];
    if (actor != load<Address>(selected_sim) || !actor || cpu.r[2].w[0] ||
        load<Address>(cpu.r[17].w[0]) != passage_vtable) return;
    const auto grid = current_grid();
    const auto portal = target_of(cpu.r[19].w[0]);
    const auto position = center_of(load<Tile>(portal.object + 0xc4));
    if (portal.id <= 0 || !in_lot(position, grid)) return;
    if (passage_is_deferred(portal, actor, grid)) {
        cpu.r[2].d[0] = 1;
        return;
    }
    const auto radius = std::sqrt(static_cast<float>(cpu.r[20].w[0])) / 16.0f;
    const auto near_exit = [&](Target target, float reach) {
        if (target.id <= 0 || target == target_of(actor) || target_by_id(target.id) != target ||
            load<Address>(target.object + 0xe0) != load<Address>(actor + 0xe0)) return false;
        const auto point = center_of(load<Tile>(target.object + 0xc4));
        return in_lot(point, grid) && distance_between(point, position) <= radius + reach;
    };
    const auto selected_object = [&](const std::optional<Item> &item) {
        return item && item->category != Category::passages && !item->held && near_exit(item->target, item->reach);
    };
    bool using_object;
    {
        std::lock_guard lock(scanner.mutex);
        const auto approaching = [&](const auto &route) {
            return route && route->actor == actor && route->grid == grid && route->item.category != Category::passages &&
                   target_by_id(route->item.target.id) == route->item.target;
        };
        using_object = (!scanner.stop_walking && (approaching(walking) || (scanner.following && approaching(guided_walk)))) ||
                       (scanner.request && selected_object(scanner.request->item)) ||
                       (scanner.interaction && selected_object(scanner.interaction->item));
    }
    if (!using_object) {
        if (const auto queue = action_queue(actor)) {
            for (auto entry = queue->first; entry < queue->second; entry += 12) {
                const auto target = target_of(load<Address>(entry));
                if (!near_exit(target, arrival_radius) || source_name(target.selector).starts_with("portal_")) continue;
                using_object = true;
                break;
            }
        }
    }
    // Take the native outside-trigger branch. The Travel action calls the portal entry point directly.
    if (using_object) {
        deferred_passages.push_back({portal, actor, grid, radius});
        cpu.r[2].d[0] = 1;
    }
}

bool sim_is_busy(Address actor) {
    return load<int>(actor + 0x520) > load<int>(actor + 0x51c);
}

bool running_behavior(Address actor, std::uint16_t tree, std::int16_t target_id, Address resource = 0) {
    const auto begin = load<Address>(actor + 0x28);
    const auto end = load<Address>(actor + 0x2c);
    if (end <= begin || end - begin > 256 || (end - begin) % 4 || !in_ram(begin, end - begin)) return false;
    for (Address slot = begin; slot < end; slot += 4) {
        const auto frame = load<Address>(slot);
        if (load<std::uint16_t>(frame) == tree && (!target_id || load<std::int16_t>(frame + 4) == target_id) &&
            (!resource || load<Address>(frame + 0x10) == resource)) return true;
    }
    return false;
}

std::string_view unmet_skill_need(Address behavior, Address balloon) {
    // The shared Skill - Exit? behavior uses these thought balloons when a need interrupts an action.
    if (load<std::uint16_t>(behavior) != 0x019f || load<std::uint16_t>(balloon) != 0 ||
        load<std::int16_t>(balloon + 4) <= 0) return {};
    switch (load<std::uint16_t>(balloon + 2)) {
        case 0x0300: return tr("Sim potrzebuje jedzenia.");
        case 0x0301: return tr("Sim potrzebuje toalety.");
        case 0x0304: return tr("Sim potrzebuje odpoczynku.");
        case 0x0306: return tr("Sim potrzebuje zabawy.");
        default: return {};
    }
}

void announce_harvest_result(const Harvest &harvest, std::string_view result) {
    auto message = result.empty() ? std::string{} : std::string(result) + ". ";
    message += harvest.name + tr(". Zebrano ") + std::to_string(harvest.collected) + ".";
    if (harvest.last_supply >= 0) message += tr(" Pozostało ") + std::to_string(harvest.last_supply) + ".";
    if (!harvest.interruption.empty()) message.append(" ").append(harvest.interruption);
    announce(std::move(message));
}

void update_harvest(Address actor, unsigned house) {
    if (!harvesting) return;
    auto &harvest = *harvesting;
    const auto frame = ps2::frame_count();
    if (actor != harvest.actor || house != harvest.house || frame < harvest.started ||
        (!harvest.deposit && frame - harvest.started > 6000) || target_of(harvest.target.object) != harvest.target) {
        harvesting.reset();
        return;
    }
    ui::suppress_native_harvest_count();
    // The three original source interactions run the same harvest tree with different resource slots.
    if (running_behavior(actor, static_cast<std::uint16_t>(0x2009 + harvest.action_index), harvest.target.id)) {
        harvest.last_active = frame;
    } else if (!harvest.last_active) {
        if (frame - harvest.started > 30) {
            if (has_queued_action(actor, harvest.target.object)) return;
            announce_harvest_result(harvest, tr("Nie rozpoczęto zbierania"));
            harvesting.reset();
        }
        return;
    } else if (frame - harvest.last_active > 5) {
        announce_harvest_result(harvest, tr("Zakończono zbieranie"));
        harvesting.reset();
        return;
    }
    int taken = 0;
    if (harvest.deposit) {
        auto &deposit = *harvest.deposit;
        // The native digging actions refill their source. Track the actual items
        // added to the crew inventory while the gathering behavior is active.
        if (const auto quantity = inventory_quantity(deposit.inventory, deposit.token)) {
            taken = *quantity - deposit.quantity;
            deposit.quantity = *quantity;
        }
    } else {
        const auto left = source_supply(harvest.target.object, harvest.action_index);
        if (left < 0) {
            harvesting.reset();
            return;
        }
        taken = harvest.last_supply - left;
        harvest.last_supply = left;
    }
    // Sources can replenish while the Sim is still harvesting them.
    if (taken <= 0) return;
    harvest.collected += taken;
    announce_harvest_result(harvest, {});
    if (harvest.last_supply == 0) harvesting.reset();
}

bool on_ground(Target target, Address grid) {
    if (target_of(target.object) != target) return false;
    const auto position = center_of(load<Tile>(target.object + 0xc4));
    if (!in_lot(position, grid)) return false;
    const auto columns = load<Address>(grid + 4);
    const auto cell = load<Address>(grid + 8) +
        16 * (static_cast<Address>(position.y) * columns + static_cast<Address>(position.x));
    const auto begin = load<Address>(cell);
    const auto end = load<Address>(cell + 4);
    if (end <= begin || end - begin > 4096 || (end - begin) % 4 || !in_ram(begin, end - begin)) return false;
    for (auto entry = begin; entry < end; entry += 4) {
        if (load<Address>(entry) == target.object) return true;
    }
    return false;
}

void update_pickup(Address actor, unsigned house) {
    if (!picking_up) return;
    const auto &pickup = *picking_up;
    const auto frame = ps2::frame_count();
    if (actor != pickup.actor || house != pickup.house || current_grid() != pickup.grid || frame < pickup.started) {
        picking_up.reset();
        return;
    }
    if (frame - pickup.started < 30 || has_queued_action(actor, pickup.target.object)) return;
    if (on_ground(pickup.target, pickup.grid))
        announce(tr("Nie podniesiono. ") + pickup.name + tr(". Ctrl z klawiszem Delete wybiera inne pole."));
    else
        announce(tr("Podniesiono. ") + pickup.name + ".");
    picking_up.reset();
}

std::optional<FishingState> fishing_state(Address actor) {
    // The active interaction points to the fish school. The actor's behavior stack
    // distinguishes spear fishing from looking at the same object or walking to it.
    const auto queue = action_queue(actor);
    if (!queue) return {};
    for (auto entry = queue->first; entry < queue->second; entry += 12) {
        const auto target = target_of(load<Address>(entry));
        if (source_name(target.selector) != "source_marine_fish") continue;
        const auto resource = load<Address>(target.selector + 0xc);
        const auto attributes = load<Address>(target.object + 0x54);
        if (resource && load<int>(target.object + 0x58) >= 4 && in_ram(attributes, 8) &&
            running_behavior(actor, 0x1000, target.id, resource)) {
            // The original Stab Fish tree reads attribute 1 and writes the result in attribute 0.
            return FishingState{target, load<std::int16_t>(attributes + 2), load<std::int16_t>(attributes)};
        }
    }
    return {};
}

void update_fishing(ps2::Cpu &cpu, Address actor) {
    const auto state = fishing_state(actor);
    std::optional<FishingAttempt> attempt;
    bool canceled = false;
    {
        std::lock_guard lock(scanner.mutex);
        if (scanner.fishing_attempt) {
            const auto &pending = *scanner.fishing_attempt;
            if (!state || pending.actor != actor || pending.item.target != state->target || Clock::now() > pending.expires) {
                scanner.fishing_attempt.reset();
                canceled = true;
            } else if (state->jump_ticks > 2 && state->strike == 0) {
                attempt = std::exchange(scanner.fishing_attempt, {});
            }
        }
    }
    if (state) {
        const bool same_school = previous_fishing && state->target == previous_fishing->target;
        if (state->strike && (!same_school || previous_fishing->strike == 0)) {
            announce(state->strike == 1 ? tr("Trafiono rybę.") : tr("Ryba umknęła."));
        } else if (attempt) {
            if (diagnostic) std::fprintf(stderr, "[world] fish strike with %d ticks left\n", state->jump_ticks);
            if (!use_action(cpu, actor, attempt->item.target.object, attempt->action))
                announce(tr("Uderzenie jest teraz niedostępne."));
        } else if (state->jump_ticks > 0 && (!same_school || previous_fishing->jump_ticks <= 0)) {
            announce(tr("Ryba wyskoczyła."));
        }
    }
    if (canceled) announce(tr("Anulowano przygotowane uderzenie."));
    previous_fishing = state;
}

bool reel_in(ps2::Cpu &cpu, Address actor, Target marker) {
    const auto attributes = load<Address>(marker.object + 0x54);
    const auto pole = target_by_id(load<std::int16_t>(attributes));
    if (!is_fishing_pole(source_name(pole.selector))) return false;
    const auto actions = available_actions(cpu, pole.object, actor, diagnostic);
    const auto reel = std::find_if(actions.begin(), actions.end(), [](const Action &action) {
        return action.index == 2;
    });
    return reel != actions.end() && use_action(cpu, actor, pole.object, *reel);
}

void update_rod_fishing(ps2::Cpu &cpu, Address actor) {
    Target marker;
    Address resource = 0;
    if (const auto queue = action_queue(actor)) {
        for (auto entry = queue->first; entry < queue->second; entry += 12) {
            const auto target = target_of(load<Address>(entry));
            if (source_name(target.selector) != "source_marine_fishingpole_marker") continue;
            resource = load<Address>(target.selector + 0xc);
            if (resource && running_behavior(actor, 0x1003, target.id, resource)) {
                marker = target;
                break;
            }
        }
    }
    if (!marker.object) {
        if (rod_fishing) {
            rod_fishing.reset();
            std::lock_guard lock(scanner.mutex);
            scanner.rod_reel.reset();
        }
        return;
    }
    if (!rod_fishing || rod_fishing->marker != marker) rod_fishing = RodFishing{marker};
    auto &fishing = *rod_fishing;
    auto phase = RodPhase::casting;
    // The root interaction identifies the fishing spot. Its child trees can put
    // the pole or bobber on the stack while running the same script resource.
    if (running_behavior(actor, 0x100e, 0, resource)) {
        phase = RodPhase::missed;
    } else if (running_behavior(actor, 0x100f, 0, resource)) {
        phase = RodPhase::caught;
    } else if (running_behavior(actor, 0x1011, 0, resource)) {
        const auto attributes = load<Address>(marker.object + 0x54);
        // The original Reel In interaction checks attribute 3 of the fishing spot.
        phase = load<std::int16_t>(attributes + 6) > 0 ? RodPhase::bite : RodPhase::waiting;
    }
    bool armed = false;
    {
        std::lock_guard lock(scanner.mutex);
        const auto now = Clock::now();
        if (!scanner.rod_reel || scanner.rod_reel->marker != marker) scanner.rod_reel = RodReel{marker, now};
        scanner.rod_reel->updated = now;
        if (phase == RodPhase::bite) armed = std::exchange(scanner.rod_reel->armed, false);
    }
    const bool changed = std::exchange(fishing.phase, phase) != phase;
    if (diagnostic && changed && phase == RodPhase::bite)
        std::fprintf(stderr, "[world] rod bite at frame %llu\n", static_cast<unsigned long long>(ps2::frame_count()));
    if (armed) {
        announce(reel_in(cpu, actor, marker) ? tr("Branie. Zwijam żyłkę.") :
                 ui::format_keyboard_text(tr("Branie. Naciśnij <BUTTON_00>, aby zwinąć żyłkę.")));
        return;
    }
    if (!changed) return;
    if (phase == RodPhase::bite) {
        announce(ui::format_keyboard_text(tr("Branie. <BUTTON_00>.")));
    }
    if (phase == RodPhase::missed) announce(tr("Ryba umknęła."));
    if (phase == RodPhase::caught) announce(tr("Udane zwinięcie żyłki."));
    if (phase == RodPhase::waiting && !fishing.introduced) {
        fishing.introduced = true;
        announce(tr("Łowienie na wędkę. E otwiera menu zwijania. Możesz też potwierdzić w chwili brania."));
    }
}

void announce_needs(ps2::Cpu &cpu, Address actor) {
    // Motive IDs and their scale are the ones used by the game's Motives panel.
    constexpr std::array needs{
        std::pair{7u, "Pożywienie"}, std::pair{5u, "Energia"}, std::pair{9u, "Pęcherz"},
        std::pair{8u, "Higiena"}, std::pair{14u, "Towarzystwo"}, std::pair{15u, "Zabawa"},
        std::pair{6u, "Komfort"}, std::pair{13u, "Otoczenie"}};
    std::string message = tr("Potrzeby. ");
    auto name = sim_name(cpu, actor);
    if (!name.empty()) message += name + ". ";
    auto location = area_name(cpu, house_number());
    if (!location.empty()) message += location + ". ";
    // The HUD's clock reads twenty-four-hour time from the simulation calendar.
    const auto calendar = load<Address>(simulator);
    if (in_ram(calendar, 0x44)) {
        const auto hours = load<std::uint16_t>(calendar + 0x38);
        const auto minutes = load<std::uint16_t>(calendar + 0x42);
        if (hours < 24 && minutes < 60)
            message += tr("Godzina ") + std::to_string(hours) + ":" + (minutes < 10 ? "0" : "") + std::to_string(minutes) + ". ";
    }
    const auto weather = load<Address>(0x0050c224);
    if (in_ram(weather, 0x10c) && load<Address>(weather + 0x18)) {
        // Match the rain query used by the PAL game's weather behaviors, including indoor suppression.
        const bool rain_disabled = (load<unsigned>(weather + 0x4c) & (1u << 2)) ||
                                   (load<unsigned>(weather + 0x108) & (1u << 4));
        const auto rain = rain_disabled ? 0u : load<unsigned>(weather + 0x9c);
        constexpr std::array rain_levels{"Bez deszczu. ", "Słaby deszcz. ", "Umiarkowany deszcz. ",
                                         "Silny deszcz. ", "Ulewa. "};
        if (rain < rain_levels.size()) message += tr(rain_levels[rain]);
    }
    bool read = false;
    const auto gameplay = load<Address>(0x0050c22c);
    if (!load<Address>(load<Address>(gameplay + 0xc4) + 0xa4)) {
        announce(message + tr("Potrzeby Sima są chwilowo niedostępne."));
        return;
    }
    for (const auto &[id, description] : needs) {
        if (!game_call(cpu, motive_unlocked, {id}).value_or(0)) continue;
        const auto value = load<float>(actor + 0x180 + id * 4);
        if (!std::isfinite(value)) continue;
        read = true;
        message += std::string(tr(description)) + " " + std::to_string(std::lround((std::clamp(value, -100.0f, 100.0f) + 100) / 2)) + tr(" procent. ");
    }
    if (read)
        message += sim_is_busy(actor) ? tr("Sim ma czynność w kolejce.") : tr("Kolejka czynności jest pusta.");
    else
        message += tr("Potrzeby Sima nie są jeszcze widoczne.");
    announce(std::move(message));
}

void read_requested_needs(ps2::Cpu &cpu, Address actor, unsigned house) {
    if (!actor || !house || !current_grid() || (cpu.pc & ps2::kUnwind)) return;
    std::optional<Clock::time_point> request;
    {
        std::lock_guard lock(scanner.mutex);
        request = std::exchange(scanner.needs_request, {});
    }
    if (request && Clock::now() - *request <= snapshot_lifetime) announce_needs(cpu, actor);
}

int harvest_supply(const Item &item, const Action &action) {
    const auto source = source_name(item.target.selector);
    return source.starts_with("source_") && !source.starts_with("source_marine_") &&
           !source.starts_with("source_deposit_") ? source_supply(item.target.object, action.index) : -1;
}

void track_harvest(ps2::Cpu &cpu, Address actor, const Item &item, const Action &action) {
    const int supply = harvest_supply(item, action);
    std::optional<Harvest::Deposit> deposit;
    if (supply < 0) {
        if (!source_name(item.target.selector).starts_with("source_deposit_") ||
            action.index < 0 || action.index >= 3) return;
        const auto attributes = load<Address>(item.target.object + 0x5c);
        const auto token = load<std::uint16_t>(attributes + action.index * 2);
        const auto person = load<Address>(actor + 0x590);
        if (!token || !person) return;
        const auto household = game_call(cpu, household_for_person, {person}).value_or(0);
        if (load<Address>(household) != household_vtable) return;
        const auto inventory = household + 0x3c;
        if (const auto quantity = inventory_quantity(inventory, token)) deposit = Harvest::Deposit{inventory, token, *quantity};
    }
    if (supply < 0 && !deposit) return;
    harvesting = Harvest{.target = item.target, .actor = actor, .house = house_number(), .action_index = action.index,
                         .last_supply = supply, .collected = 0, .name = action.name + ". " + item.name,
                         .started = ps2::frame_count(), .deposit = deposit};
    ui::suppress_native_harvest_count();
}

bool can_reach(const Item &item, float gap) {
    return gap <= item.reach + (item.passive_passage ? 0 : 0.25f);
}

std::optional<Item> nearby_target(ps2::Cpu &cpu, Address actor, Address grid, Address direct,
                                  std::vector<Action> &actions) {
    auto items = scan(cpu, actor, grid, direct, ScanScope::interaction, false);
    const auto player_level = load<Address>(actor + 0xe0);
    const auto focus = load<Address>(load<Address>(direct + 0xb0));
    const auto available = [&](const Item &item) {
        if (!can_reach(item, item.distance) ||
            (!item.held && player_level != load<Address>(item.target.object + 0xe0))) return false;
        if (item.passive_passage) return true;
        actions = available_actions(cpu, item.target.object, actor, diagnostic);
        return !actions.empty();
    };
    auto found = std::ranges::find_if(items, [&](const Item &item) {
        return !item.passive_passage && item.target.object == focus && available(item);
    });
    if (found == items.end()) found = std::ranges::find_if(items, [&](const Item &item) {
        return !item.passive_passage && available(item);
    });
    if (found == items.end()) found = std::ranges::find_if(items, available);
    return found == items.end() ? std::nullopt : std::optional{std::move(*found)};
}

void finish_opening(Interaction candidate, std::uint64_t revision, std::string message) {
    std::lock_guard lock(scanner.mutex);
    if (!scanner.interaction || scanner.interaction_revision != revision) return;
    if (candidate.menu.choices.empty()) {
        close_interaction_locked();
    } else {
        message = candidate.menu.title + ". " + focused_action(candidate.menu);
        scanner.interaction = std::move(candidate);
        ++scanner.interaction_revision;
    }
    if (diagnostic) std::fprintf(stderr, "[world] %s\n", message.c_str());
    scanner.announcement = std::move(message);
}

void open_interaction(ps2::Cpu &cpu, Address actor, Address grid, Address direct, Request request) {
    Interaction candidate;
    {
        std::lock_guard lock(scanner.mutex);
        if (!scanner.interaction || scanner.interaction_revision != request.revision) return;
        if (scanner.rod_reel && Clock::now() - scanner.rod_reel->updated <= snapshot_lifetime)
            candidate.rod = scanner.rod_reel;
    }
    if (candidate.rod) {
        candidate.menu.title = tr("Łowienie na wędkę");
        candidate.menu.choices.push_back(candidate.rod->armed ? tr("Anuluj przygotowanie zwinięcia żyłki")
                                                            : tr("Przygotuj zwinięcie żyłki"));
        finish_opening(std::move(candidate), request.revision, {});
        return;
    }
    const bool picked_with_scanner = request.item.has_value();
    candidate.item = picked_with_scanner ? std::move(request.item) : nearby_target(cpu, actor, grid, direct, candidate.actions);
    if (!candidate.item) {
        finish_opening({}, request.revision, tr("Nie ma celu w zasięgu."));
        return;
    }
    const auto &item = *candidate.item;
    const auto position = target_position(item, grid);
    if (!position || (!item.held && load<Address>(actor + 0xe0) != load<Address>(item.target.object + 0xe0))) {
        finish_opening({}, request.revision, tr("Cel jest poza zasięgiem."));
        return;
    }
    if (!can_reach(item, distance_between(load<Point>(direct + 8), *position))) {
        finish_opening({}, request.revision, tr("Podejdź bliżej. Home rozpoczyna dojście."));
        return;
    }
    if (item.passive_passage) candidate.actions.push_back({tr("Przejdź")});
    else if (picked_with_scanner) candidate.actions = available_actions(cpu, item.target.object, actor, diagnostic);
    if (item.attention_actions) {
        std::erase_if(candidate.actions, [&](const Action &action) {
            return (item.attention_actions & action_bit(action.index)) == 0;
        });
    }
    candidate.menu.title = ui::format_keyboard_text(item.name);
    for (const auto &action : candidate.actions) {
        auto text = ui::format_keyboard_text(action.name);
        if (const int supply = harvest_supply(item, action); supply >= 0)
            text += ". " + std::string(tr("Pozostało ")) + std::to_string(supply);
        candidate.menu.choices.push_back(std::move(text));
    }
    finish_opening(std::move(candidate), request.revision, tr("Brak dostępnych czynności przy tym celu."));
}

void apply_request(ps2::Cpu &cpu, Address actor, Address grid, Address direct, Request request) {
    if (request.command == Command::interact && !request.action) {
        open_interaction(cpu, actor, grid, direct, std::move(request));
        return;
    }
    if (!request.item) return;
    const auto &item = *request.item;
    const auto player = load<Point>(direct + 8);
    const auto at = target_position(item, grid);
    if (!at || (!item.held && load<Address>(actor + 0xe0) != load<Address>(item.target.object + 0xe0))) {
        announce(tr("Cel jest poza zasięgiem."));
        return;
    }
    const auto gap = distance_between(player, *at);
    if (request.command == Command::interact) {
        const auto &action = *request.action;
        if (!can_reach(item, gap)) {
            announce(tr("Podejdź bliżej. Home rozpoczyna dojście."));
        } else if (item.passive_passage) {
            // At the distance where the game shows the exit label, invoke the portal's
            // usual passive-influence entry point. Its script queues the level change.
            const auto passages = registered_passages(grid, actor);
            const auto active = std::find_if(passages.begin(), passages.end(), [&](const Passage &passage) {
                return passage.target == item.target && gap <= passage.notice;
            });
            const auto actor_id = static_cast<Address>(load<std::int16_t>(actor + 0xc0));
            if (active != passages.end() && game_call(cpu, run_object_entry_point, {item.target.object, 13, actor_id, 0}).value_or(0) == 1)
                announce(tr("Wchodzę do przejścia. ") + item.name + ".");
            else announce(tr("To przejście jest teraz niedostępne."));
        }
        // Stab Fish is interaction 1 for this source. Match the table index across languages.
        else if (action.index == 1 && previous_fishing && previous_fishing->target == item.target) {
            const auto expires = Clock::now() + std::chrono::seconds(30);
            {
                std::lock_guard lock(scanner.mutex);
                scanner.fishing_attempt = FishingAttempt{item, action, actor, expires};
            }
            announce(tr("Czekam na wyskok ryby."));
        } else if (use_action(cpu, actor, item.target.object, action)) {
            track_harvest(cpu, actor, item, action);
            if (uses_pickup_tile(source_name(item.target.selector)))
                picking_up = Pickup{item.target, actor, grid, house_number(), item.name, ps2::frame_count()};
            announce(tr("Dodano czynność. ") + action.name + ". " + item.name + ".");
        }
        else announce(tr("Czynność jest teraz niedostępna."));
        return;
    }
    const bool change_side = request.command == Command::relocate_adjacent;
    if (item.held || (gap <= item.reach && !change_side)) {
        announce(tr("Cel w zasięgu. ") + item.name + ".");
        return;
    }
    const bool changing_location = request.command == Command::relocate || change_side;
    const auto previous = changing_location ? std::optional{load<Tile>(actor + 0xc4)} : std::nullopt;
    const bool allow_passage_tile = item.category != Category::passages && !changing_location;
    auto destination = stand_near(cpu, actor, grid, player, *at, item.reach, previous, change_side, item.approach,
                                  {}, allow_passage_tile);
    if (!destination && change_side && item.reach < arrival_radius)
        destination = stand_near(cpu, actor, grid, player, *at, arrival_radius, previous, true);
    if (!destination) {
        announce(tr("Gra nie znalazła wolnego miejsca przy celu. ") + item.name + ".");
        return;
    }
    if (previous) {
        if (relocate(cpu, actor, *destination))
            relocation = Relocation{item, grid, actor, *destination, *previous, ps2::frame_count()};
        else
            announce(tr("Gra odmówiła przeniesienia Sima."));
        return;
    }
    walking = begin_walk(cpu, item, grid, actor, player, center_of(*destination));
    announce(tr("Idę do celu. ") + item.name + ".");
}

void update_scanner(ps2::Cpu &cpu, Address direct) {
    const auto frame = ps2::frame_count();
    const auto actor = load<Address>(selected_sim);
    const auto grid = current_grid();
    if (load<Address>(direct + 0x68) != direct_vtable || !actor || !grid || simulation_paused()) return;
    const auto house = house_number();
    const bool changed_house = house != last_house_number;
    const bool changed_scene = changed_house || grid != last_grid || actor != last_actor || frame < last_scan_frame;
    if (changed_house) {
        if (last_house_number) ui::clear_interaction();
        last_house_number = house;
        announced_actor = actor;
        auto location = area_name(cpu, house);
        if (!location.empty()) announce(tr("Miejsce. ") + location + ".");
    } else if (actor != announced_actor) {
        announced_actor = actor;
        auto name = sim_name(cpu, actor);
        if (!name.empty()) announce(tr("Aktywny Sim. ") + name + ".");
    }
    update_fishing(cpu, actor);
    if (cpu.pc & ps2::kUnwind) return;
    std::optional<Request> request;
    {
        std::lock_guard lock(scanner.mutex);
        if (changed_scene) {
            scanner.items.clear();
            scanner.updated = {};
            scanner.selection.reset();
            scanner.locked.reset();
            scanner.guidance.reset();
            if (last_grid) {
                close_interaction_locked();
                scanner.request.reset();
            }
            last_grid = grid;
            last_actor = actor;
            last_scan_frame = 0;
        }
        if (!changed_scene && frame == last_scan_frame) return;
        if (scanner.request) {
            const auto &next = *scanner.request;
            const bool may_queue = next.command == Command::interact &&
                                   (!next.action || !next.item || !next.item->passive_passage);
            if (may_queue || !sim_is_busy(actor)) request = std::exchange(scanner.request, {});
        }
        if (!request && (!scanner.active || scanner.interaction)) return;
        constexpr unsigned refresh = 90;
        if (!changed_scene && !request && !scanner.pending && scanner.updated != Clock::time_point{} &&
            frame - last_scan_frame < refresh) return;
    }
    last_scan_frame = frame;
    if (request) {
        if (Clock::now() - request->issued <= snapshot_lifetime)
            apply_request(cpu, actor, grid, direct, std::move(*request));
        else if (request->command == Command::interact && !request->action)
            finish_opening({}, request->revision, tr("Sim jest zajęty albo trwa przejście. Spróbuj ponownie w rozgrywce."));
        else
            announce(tr("Sim jest zajęty albo trwa przejście. Spróbuj ponownie w rozgrywce."));
        return;
    }
    auto items = scan(cpu, actor, grid, direct, ScanScope::location, diagnostic && changed_scene);
    if (diagnostic && changed_scene) {
        for (const auto &item : items)
            std::fprintf(stderr, "[world] scan %07x %.2f %s\n", item.target.object, item.distance, item.name.c_str());
    }
    std::lock_guard lock(scanner.mutex);
    scanner.updated = Clock::now();
    scanner.items = std::move(items);
    if (scanner.selection && (scanner.selection->building.object || scanner.selection->attention_actions)) {
        const auto selection = std::ranges::find_if(scanner.items, [&](const Item &item) {
            return same_item(*scanner.selection, item);
        });
        if (selection == scanner.items.end()) scanner.selection.reset();
        else scanner.selection = *selection;
    }
    if (scanner.pending) {
        const auto selected = update_selection(*scanner.pending);
        if (!selected.empty()) {
            if (!scanner.announcement.empty()) scanner.announcement += ' ';
            scanner.announcement += selected;
        }
        scanner.pending.reset();
    }
}

std::optional<Guidance> follow_route(ps2::Cpu &cpu, Walking &route, Point player, Point target, float heading) {
    const auto frame = ps2::frame_count();
    constexpr std::uint64_t route_timeout = 3000;
    bool reached_waypoint = false;
    while (!route.path.empty() &&
           distance_between(player, route.path.back()) <= (route.path.size() > 1 && !route.item.passive_passage ? 0.25f : 0.45f)) {
        route.path.pop_back();
        reached_waypoint = true;
    }
    if (reached_waypoint && !route.path.empty()) {
        route.shortest = distance_between(player, route.path.back());
        route.last_progress = frame;
    }
    if ((route.path.empty() || route.item.passive_passage) && distance_between(player, target) <= route.item.reach)
        return Guidance{0, 0, true};
    const bool stalled = frame - route.last_progress > 45;
    if (route.path.empty() || stalled || frame - route.started >= route_timeout) {
        if (route.replans >= 6 || frame - route.started >= route_timeout) return {};
        if (stalled && !route.path.empty()) {
            // The placement test can accept a tile the walking controller could not enter.
            const auto next = route.path.back();
            const auto fraction = std::min(1.0f, 1.2f / distance_between(player, next));
            const auto blocked = tile_center({std::lerp(player.x, next.x, fraction), std::lerp(player.y, next.y, fraction), 0});
            if (blocked != tile_center(player)) route.blocked_tiles.push_back(blocked);
        }
        const auto new_destination = stand_near(cpu, route.actor, route.grid, player, target, route.item.reach,
                                                {}, false, route.item.approach, route.blocked_tiles,
                                                route.item.category != Category::passages);
        if (!new_destination) return {};
        auto new_path = path_to(cpu, route.actor, route.grid, player, center_of(*new_destination),
                                route.blocked_tiles, !route.item.passive_passage);
        route.replans++;
        if (new_path.empty()) return {};
        route.path = std::move(new_path);
        route.shortest = distance_between(player, route.path.back());
        route.last_progress = frame;
    }
    const float distance = distance_between(player, route.path.back());
    if (distance < route.shortest - 0.18f) {
        route.shortest = distance;
        route.last_progress = frame;
    }
    auto direction = bearing(player, route.path.back(), heading);
    direction.arrived = false;
    return direction;
}

std::optional<Guidance> walk_toward(ps2::Cpu &cpu, Address actor, Address grid, Point player, float heading) {
    if (!walking) return {};
    const auto &route = *walking;
    const auto target = target_position(route.item, grid);
    if (!target || route.grid != grid || route.actor != actor || ps2::frame_count() < route.started) {
        walking.reset();
        return {};
    }
    const auto result = follow_route(cpu, *walking, player, *target, heading);
    if (!result || result->arrived) {
        if (route.item.category != Category::passages) defer_passages_at_actor(actor, grid);
        announce((result ? tr("Cel w zasięgu. ") : tr("Nie udało się dojść do celu. ")) + route.item.name + ".");
        walking.reset();
        return {};
    }
    return result;
}

void check_relocation(ps2::Cpu &cpu, Address actor, Address grid, Point position) {
    if (!relocation) return;
    const auto frame = ps2::frame_count();
    const auto &move = *relocation;
    if (actor != move.actor || grid != move.grid || frame < move.started) {
        relocation.reset();
        return;
    }
    if (distance_between(position, center_of(move.destination)) <= 0.6f) {
        {
            std::lock_guard lock(scanner.mutex);
            scanner.updated = {};
        }
        announce(tr("Przeniesiono Sima. ") + move.item.name + ".");
        relocation.reset();
    } else if (frame - move.started > 40) {
        const auto tile = load<Tile>(actor + 0xc4);
        if (tile.row == move.destination.row && tile.column == move.destination.column)
            relocate(cpu, actor, move.previous);
        announce(tr("Gra nie mogła przenieść Sima."));
        relocation.reset();
    }
}

void update_guidance(ps2::Cpu &cpu, Address direct) {
    if (load<Address>(direct + 0x68) != direct_vtable) return;
    const auto actor = load<Address>(selected_sim);
    const auto grid = current_grid();
    const auto position = load<Point>(direct + 8);
    if (!actor || !in_lot(position, grid)) return;
    if (!deferred_passages.empty()) {
        const auto tile = center_of(load<Tile>(actor + 0xc4));
        std::erase_if(deferred_passages, [&](const DeferredPassage &passage) {
            return passage.actor != actor || passage.grid != grid || target_of(passage.portal.object) != passage.portal ||
                   distance_between(tile, center_of(load<Tile>(passage.portal.object + 0xc4))) > passage.radius;
        });
    }
    std::optional<Item> locked;
    bool following = false;
    {
        std::lock_guard lock(scanner.mutex);
        if (std::exchange(scanner.stop_walking, false)) {
            walking.reset();
            guided_walk.reset();
        }
        locked = scanner.locked;
        following = scanner.following;
    }
    check_relocation(cpu, actor, grid, position);
    const auto heading = camera_heading(direct);
    auto autowalk = walk_toward(cpu, actor, grid, position, heading);
    const auto target = locked && grid == last_grid && actor == last_actor
        ? target_position(*locked, grid) : std::nullopt;
    std::optional<Guidance> guidance;
    bool blocked = false;
    if (target) {
        guidance = bearing(position, *target, heading);
        guidance->arrived = distance_between(position, *target) <= locked->reach;
        if (guidance->arrived && guided_walk && locked->category != Category::passages &&
            same_navigation_target(guided_walk->item, *locked)) defer_passages_at_actor(actor, grid);
        if (following && !guidance->arrived && !autowalk) {
            const auto frame = ps2::frame_count();
            if (!guided_walk || !same_navigation_target(guided_walk->item, *locked) || guided_walk->grid != grid ||
                guided_walk->actor != actor || frame < guided_walk->started) {
                guided_walk = begin_walk(cpu, *locked, grid, actor, position, *target, true);
            }
            if (!guided_walk->path.empty()) {
                const auto routed = follow_route(cpu, *guided_walk, position, *target, heading);
                if (routed) guidance = routed;
                else {
                    guided_walk->path.clear();
                    blocked = true;
                }
            }
            if (guided_walk->path.empty() && !guidance->arrived) guidance = Guidance{0, 0, false};
        } else guided_walk.reset();
    } else guided_walk.reset();
    std::lock_guard lock(scanner.mutex);
    scanner.autowalk = autowalk;
    scanner.guidance_updated = Clock::now();
    if (!locked || !scanner.locked || !same_navigation_target(*locked, *scanner.locked)) return;
    const bool reaching = scanner.guidance && !scanner.guidance->arrived;
    scanner.guidance = guidance;
    if (target) {
        if (blocked) scanner.announcement = tr("Droga do celu jest zablokowana. ") + locked->name + ".";
        else if (reaching && guidance->arrived && !autowalk)
            scanner.announcement = tr("Cel w zasięgu. ") + scanner.locked->name + ".";
    } else {
        scanner.announcement = tr("Cel blokady zniknął.");
        scanner.locked.reset();
    }
}

void aim_camera(const ps2::Cpu &cpu) {
    const auto direct = cpu.r[17].w[0];
    if (load<Address>(direct + 0x68) != direct_vtable) return;
    std::lock_guard lock(scanner.mutex);
    if (!scanner.locked || !scanner.guidance) return;
    auto target = target_position(*scanner.locked, current_grid(), true);
    if (!target) return;
    target->z += 0.75f;
    store(cpu.r[29].w[0], *target);
}

void trace(ps2::Cpu &cpu, std::uint32_t pc) {
    static std::unordered_set<std::uint64_t> seen;
    const auto reg = [&](unsigned index) { return cpu.r[index].w[0]; };
    const auto a0 = reg(4);
    const auto a1 = reg(5);
    const auto s0 = reg(16);
    const auto s1 = reg(17);
    const auto s3 = reg(19);
    const auto v0 = reg(2);
    const auto ra = reg(31);
    const auto sp = reg(29);
    const auto frame = ps2::frame_count();
    switch (pc) {
        case 0x14a6c0:
        case 0x14a780:
        case 0x14b7a4: {
            if (frame % 30) return;
            const auto direct = pc == 0x14a6c0 ? a0 : s1;
            const auto focus = load<std::uint32_t>(load<std::uint32_t>(direct + 0xb0));
            std::fprintf(stderr, "[world] %llu %06x direct %08x actor %08x focus %08x pos %.3f %.3f %.3f stick %.2f %.2f camera %.2f %.2f\n",
                static_cast<unsigned long long>(frame), pc, direct, load<std::uint32_t>(direct + 0x7c), focus,
                load<float>(direct + 8), load<float>(direct + 12), load<float>(direct + 16),
                load<float>(direct + 0x34), load<float>(direct + 0x38),
                load<float>(direct + 0x3c), load<float>(direct + 0x40));
            return;
        }
        case 0x14bb88: {
            const auto data = load<std::uint32_t>(s1 + 0x90);
            const auto vt = load<std::uint32_t>(s1 + 0x50);
            const auto key = (static_cast<std::uint64_t>(s1) << 1) | (v0 != 0);
            if (!seen.insert(key).second) return;
            const auto vt_method = load<std::uint32_t>(vt + 0xb4);
            std::fprintf(stderr, "[world] %llu %06x object %08x vt %08x toInstance %08x def %08x ret %08x threshold %.3f\n",
                static_cast<unsigned long long>(frame), pc, s1, vt, vt_method, data, v0,
                std::bit_cast<float>(cpu.f[12]));
            return;
        }
        case 0x14c488: {
            const auto begin = load<std::uint32_t>(v0);
            const auto end = load<std::uint32_t>(v0 + 4);
            const auto key = (static_cast<std::uint64_t>(pc) << 32) | v0;
            if (!seen.insert(key).second) return;
            std::fprintf(stderr, "[world] %llu cell %08x direct %08x grid %08x %08x..%08x",
                static_cast<unsigned long long>(frame), v0, s3, a0, begin, end);
            for (auto p = begin; p && p < end && p - begin < 256; p += 4)
                std::fprintf(stderr, " %08x", load<std::uint32_t>(p));
            std::fputc('\n', stderr);
            return;
        }
        case 0x21ad4c: {
            const auto holder = reg(20);
            const auto catalog = load<std::uint32_t>(holder + 0x138);
            const auto object = load<std::uint32_t>(holder + 0xec);
            const auto key = (static_cast<std::uint64_t>(pc) << 32) | object;
            if (!seen.insert(key).second) return;
            std::fprintf(stderr, "[world] %llu catalog holder %08x object %08x def %08x type %04x catalog %08x vt %08x field %08x text %08x from %08x\n",
                static_cast<unsigned long long>(frame), holder, object, s3, reg(21), catalog,
                load<std::uint32_t>(catalog), load<std::uint32_t>(catalog + 4),
                load<std::uint32_t>(load<std::uint32_t>(catalog + 4)), ra);
            return;
        }
        default: {
            const auto key = (static_cast<std::uint64_t>(pc) << 32) | ra;
            if (!seen.insert(key).second) return;
            std::fprintf(stderr, "[world] %llu %06x from %08x a %08x %08x %08x %08x r %08x s %08x %08x sp %08x\n",
                static_cast<unsigned long long>(frame), pc, ra, a0, a1, reg(6), reg(7),
                v0, s0, s1, sp);
        }
    }
}

void observe(ps2::Cpu &cpu, Address pc) {
    if (diagnostic) trace(cpu, pc);
    ui::observe(cpu, pc);
    if (!accessibility_enabled) return;
    if (ps2::probe_call_pending()) return;
    switch (pc) {
        case passive_passage_trigger:
            keep_passage_for_interaction(cpu);
            break;
        case set_thought_balloon: {
            const auto actor = cpu.r[4].w[0];
            if (actor != load<Address>(selected_sim)) break;
            const auto need = unmet_skill_need(cpu.r[5].w[0], cpu.r[6].w[0]);
            if (need.empty()) break;
            if (harvesting && harvesting->actor == actor) harvesting->interruption = need;
            else announce(std::string(need));
            break;
        }
        case before_direct_input:
            update_scanner(cpu, cpu.r[17].w[0]);
            if (!(cpu.pc & ps2::kUnwind)) update_guidance(cpu, cpu.r[17].w[0]);
            read_requested_needs(cpu, load<Address>(selected_sim), house_number());
            break;
        case direct_camera_target:
            aim_camera(cpu);
            break;
        case game_ui_update: {
            // Follow the underlying actions even while direct movement is suspended.
            const auto actor = load<Address>(selected_sim);
            const auto house = house_number();
            {
                std::lock_guard lock(scanner.mutex);
                if (std::exchange(scanner.clear_action_tracking, false)) {
                    harvesting.reset();
                    picking_up.reset();
                    rod_fishing.reset();
                    deferred_passages.clear();
                    scanner.rod_reel.reset();
                }
            }
            if (!simulation_paused()) {
                update_rod_fishing(cpu, actor);
                if (harvesting || picking_up) {
                    update_harvest(actor, house);
                    update_pickup(actor, house);
                }
            }
            read_requested_needs(cpu, actor, house);
            break;
        }
    }
}

}  // namespace

std::vector<PlacementShelter> placement_shelters(ps2::Cpu &cpu, Address held) {
    const auto grid = current_grid();
    const auto flags = load<Address>(load<Address>(lot) + 0x20);
    const auto rows = load<int>(flags + 8);
    const auto columns = load<int>(flags + 4);
    const auto row_table = load<Address>(flags + 0xc);
    const auto actor = load<Address>(selected_sim);
    const auto level = load<Address>(actor + 0xe0);
    const Address scratch = cpu.r[29].w[0] - 0x60;
    if (!actor || rows <= 2 || rows > 512 || columns <= 2 || columns > 512 ||
        !in_ram(row_table, rows * 4) || !in_ram(scratch, 24)) return {};

    std::vector<PlacementShelter> shelters;
    const auto [first, last] = object_registry();
    for (auto entry = first; entry < last && !(cpu.pc & ps2::kUnwind); entry += sizeof(Address)) {
        const auto target = target_of(load<Address>(entry));
        const auto object = target.object;
        if (object == held || target.id <= 0 || static_cast<unsigned>(target.id) != (entry - first) / sizeof(Address) + 1 ||
            load<Address>(object + 0xe0) != level || load<Address>(object + 0x140)) continue;
        const auto definition = load<Address>(object + 0xe8);
        const auto position = center_of(load<Tile>(object + 0xc4));
        if (load<std::uint16_t>(definition + 0x12) != 14 || !in_lot(position, grid)) continue;
        if (!completed_roof(object)) continue;
        store(scratch, std::array<float, 6>{});
        if (!game_call(cpu, find_roof_bounds, {object, scratch})) continue;
        const auto bounds = load<std::array<float, 6>>(scratch);
        if (!std::isfinite(bounds[0]) || !std::isfinite(bounds[1]) ||
            !std::isfinite(bounds[3]) || !std::isfinite(bounds[4])) continue;
        const auto clipped = [](float edge, int limit) {
            return static_cast<int>(std::clamp(edge, 1.0f, static_cast<float>(limit - 1)));
        };
        PlacementShelter shelter{{static_cast<int>(position.y), static_cast<int>(position.x)}, {}};
        const auto right = clipped(bounds[3], columns);
        for (int row = clipped(bounds[1], rows); row < clipped(bounds[4], rows); ++row) {
            const auto row_flags = load<Address>(row_table + row * 4);
            for (int column = clipped(bounds[0], columns); column < right; ++column) {
                // UpdateRoomStyles marks the tiles covered by a usable roof, including open shelters.
                if (load<std::uint8_t>(row_flags + column) & 8) shelter.cells.push_back({row, column});
            }
        }
        if (!shelter.cells.empty()) shelters.push_back(std::move(shelter));
    }

    const auto player = center_of(load<Tile>(actor + 0xc4));
    const auto distance = [&](const PlacementShelter &shelter) {
        return distance_between(player, {shelter.anchor.column + 0.5f, shelter.anchor.row + 0.5f, 0});
    };
    std::stable_sort(shelters.begin(), shelters.end(), [&](const auto &a, const auto &b) { return distance(a) < distance(b); });
    return shelters;
}

bool placement_within_shelter(Address object, int row, int column, const PlacementShelter &shelter) {
    const auto grid = current_grid();
    const auto anchor = center_of({row, column});
    if (!object || !in_lot(anchor, grid)) return false;
    return !any_placement_tile(object, grid, anchor, [&](Point point) {
        const PlacementCell cell{static_cast<int>(std::floor(point.y)), static_cast<int>(std::floor(point.x))};
        return std::ranges::find(shelter.cells, cell) == shelter.cells.end();
    });
}

bool placement_overlaps_passage(Address object, int row, int column) {
    const auto actor = load<Address>(selected_sim);
    const auto grid = current_grid();
    const auto anchor = center_of({row, column});
    if (!object || !actor || !in_lot(anchor, grid)) return false;
    const auto passages = registered_passages(grid, actor);
    if (passages.empty()) return false;
    const auto overlaps = [&](Point center) {
        return std::ranges::any_of(passages, [&](const Passage &passage) {
            // A placed tile occupies a square around its center.
            const auto dx = std::max(0.0f, std::abs(center.x - passage.position.x) - 0.5f);
            const auto dy = std::max(0.0f, std::abs(center.y - passage.position.y) - 0.5f);
            const auto radius = passage.trigger + 0.1f;
            return dx * dx + dy * dy <= radius * radius;
        });
    };
    return any_placement_tile(object, grid, anchor, overlaps);
}

void initialize() {
    ui::initialize();
    diagnostic = ps2::os::env("CASTAWAY_WORLD_TRACE") == "1";
    accessibility_enabled = ps2::os::env("CASTAWAY_ACCESSIBILITY") == "1";
    scanner.active = diagnostic && accessibility_enabled;
    ps2::set_probe_observer(observe);
}

std::string step(int direction, bool change_category) {
    std::lock_guard lock(scanner.mutex);
    if (scanner.interaction) return {};
    scanner.active = true;
    if (Clock::now() - scanner.updated <= snapshot_lifetime) {
        scanner.announcement.clear();
        return update_selection({direction, change_category});
    }
    scanner.pending = ScanStep{direction, change_category};
    scanner.scan_requested = Clock::now();
    return tr("Skanuję całą lokację.");
}

std::string refresh() {
    std::lock_guard lock(scanner.mutex);
    if (scanner.interaction) return {};
    scanner.active = true;
    scanner.updated = {};
    scanner.announcement.clear();
    return tr("Skanuję całą lokację.");
}

std::string poll_announcement() {
    std::lock_guard lock(scanner.mutex);
    if (scanner.pending && Clock::now() - scanner.scan_requested > std::chrono::seconds(2)) {
        scanner.pending.reset();
        return tr("Skaner działa podczas sterowania Simem na wyspie.");
    }
    if (scanner.request && Clock::now() - scanner.request->issued > snapshot_lifetime) {
        if (scanner.request->command == Command::interact && !scanner.request->action)
            close_interaction_locked();
        scanner.request.reset();
        return tr("Sim jest zajęty albo trwa przejście. Spróbuj ponownie w rozgrywce.");
    }
    if (scanner.needs_request && Clock::now() - *scanner.needs_request > snapshot_lifetime) {
        scanner.needs_request.reset();
        return tr("Potrzeby można odczytać podczas rozgrywki na wyspie.");
    }
    return std::exchange(scanner.announcement, {});
}

void request_needs() {
    std::lock_guard lock(scanner.mutex);
    scanner.needs_request = Clock::now();
}

std::string command(Command command) {
    std::lock_guard lock(scanner.mutex);
    if (scanner.interaction || (scanner.request && scanner.request->action)) return {};
    if (command == Command::interact) {
        scanner.pending.reset();
        scanner.announcement.clear();
        scanner.autowalk.reset();
        scanner.stop_walking = true;
        scanner.following = false;
        scanner.interaction.emplace();
        scanner.request = Request{command, scanner.selection, Clock::now(), {}, ++scanner.interaction_revision};
        return {};
    }
    if (command == Command::lock && scanner.locked &&
        (!scanner.selection || scanner.selection->target == scanner.locked->target)) {
        scanner.guidance.reset();
        scanner.locked.reset();
        return tr("Zwolniono blokadę kamery.");
    }
    if (!scanner.selection)
        return tr("Wybierz cel skanerem. Page Up lub Page Down.");
    if (command == Command::lock) {
        if (Clock::now() - scanner.guidance_updated > snapshot_lifetime)
            return tr("Blokada kamery jest dostępna podczas sterowania Simem.");
        scanner.locked = scanner.selection;
        return tr("Kamera na celu. ") + scanner.selection->name + tr(". Idź naprzód, aby włączyć prowadzenie.");
    }
    scanner.request = Request{command, scanner.selection, Clock::now(), {}};
    return {};
}

bool interaction_active() {
    std::lock_guard lock(scanner.mutex);
    return scanner.interaction.has_value();
}

bool update_interaction_menu(InteractionMenu &menu, std::uint64_t &revision) {
    std::lock_guard lock(scanner.mutex);
    if (revision == scanner.interaction_revision) return false;
    revision = scanner.interaction_revision;
    menu = scanner.interaction ? scanner.interaction->menu : InteractionMenu{};
    return true;
}

std::string interaction_key(InteractionKey key) {
    std::lock_guard lock(scanner.mutex);
    if (!scanner.interaction) return {};
    if (key == InteractionKey::close) {
        close_interaction_locked();
        scanner.announcement.clear();
        return tr("Zamknięto menu czynności.");
    }
    auto &menu = scanner.interaction->menu;
    const auto count = menu.choices.size();
    if (!count) return {};
    if (key != InteractionKey::confirm) {
        menu.selected = (menu.selected + (key == InteractionKey::up ? count - 1 : 1)) % count;
        ++scanner.interaction_revision;
        scanner.announcement.clear();
        return focused_action(menu);
    }
    auto choice = std::move(*scanner.interaction);
    close_interaction_locked();
    scanner.announcement.clear();
    if (choice.rod) {
        if (!scanner.rod_reel || scanner.rod_reel->marker != choice.rod->marker ||
            Clock::now() - scanner.rod_reel->updated > snapshot_lifetime)
            return tr("Czynność jest teraz niedostępna.");
        scanner.rod_reel->armed = !choice.rod->armed;
        return scanner.rod_reel->armed ? tr("Czekam na branie.") : tr("Anulowano przygotowanie zwinięcia żyłki.");
    }
    scanner.request = Request{Command::interact, std::move(choice.item), Clock::now(),
                              std::move(choice.actions[choice.menu.selected])};
    return {};
}

std::string read_interaction() {
    std::lock_guard lock(scanner.mutex);
    if (!scanner.interaction || scanner.interaction->menu.choices.empty()) return {};
    const auto &menu = scanner.interaction->menu;
    std::string text = menu.title + ". " + focused_action(menu);
    for (std::size_t index = 0; index < menu.choices.size(); ++index) {
        if (index != menu.selected) text += " " + menu.choices[index] + ".";
    }
    return text;
}

const char *interaction_help() {
    return tr("Strzałki wybierają czynność. Enter zatwierdza. Escape zamyka.");
}

void close_interaction() {
    std::lock_guard lock(scanner.mutex);
    if (!scanner.interaction) return;
    close_interaction_locked();
    scanner.announcement.clear();
}

void steer_pad(std::uint8_t &x, std::uint8_t &y, bool menu_or_action_pressed) {
    std::lock_guard lock(scanner.mutex);
    if (Clock::now() - scanner.guidance_updated > snapshot_lifetime) return;
    const bool movement = std::abs(static_cast<int>(x) - 128) > 16 || std::abs(static_cast<int>(y) - 128) > 16;
    if (scanner.autowalk && (movement || menu_or_action_pressed)) {
        scanner.autowalk.reset();
        scanner.stop_walking = true;
    }
    scanner.following = y < 100 && std::abs(static_cast<int>(x) - 128) <= 16;
    const bool guided = scanner.guidance && scanner.following;
    const auto direction = guided ? scanner.guidance : scanner.autowalk;
    if (!direction) return;
    if (direction->arrived) {
        x = y = 128;
        return;
    }
    const auto force = guided ? 128 - static_cast<int>(y) : 110;
    const auto axis = [](float value) {
        return static_cast<std::uint8_t>(std::lround(std::clamp(128.0f + value, 0.0f, 255.0f)));
    };
    x = axis(force * direction->right);
    y = axis(-force * direction->forward);
}

void release_controls(bool clear_scan) {
    std::lock_guard lock(scanner.mutex);
    if (scanner.interaction) scanner.announcement.clear();
    close_interaction_locked();
    scanner.request.reset();
    scanner.fishing_attempt.reset();
    scanner.rod_reel.reset();
    scanner.needs_request.reset();
    scanner.guidance.reset();
    scanner.locked.reset();
    scanner.autowalk.reset();
    scanner.stop_walking = true;
    scanner.following = false;
    if (clear_scan) {
        scanner.clear_action_tracking = true;
        scanner.items.clear();
        scanner.selection.reset();
        scanner.pending.reset();
        scanner.updated = {};
        scanner.announcement.clear();
    }
}

}  // namespace castaway::world
