#include "ui.hpp"
#include "pal_memory.hpp"

#include <fstream>
#include <sstream>

namespace {

struct BackgroundStep {
    std::uint64_t frame;
    std::string command;
    std::string argument;
};

void background_log(std::string_view message) {
    if (message.empty()) return;
    std::fprintf(stderr, "[background] %llu %.*s\n", static_cast<unsigned long long>(ps2::frame_count()),
                 static_cast<int>(message.size()), message.data());
}

std::string active_behaviors() {
    using castaway::pal::Address;
    using castaway::pal::load;
    const auto actor = load<Address>(0x516a24);
    const auto first = load<Address>(actor + 0x28);
    const auto last = load<Address>(actor + 0x2c);
    if (last <= first || last - first > 256 || !castaway::pal::in_ram(first, last - first)) return {};
    std::string result = "Behaviors";
    for (auto slot = first; slot < last; slot += 4) {
        const auto frame = load<Address>(slot);
        char entry[24];
        std::snprintf(entry, sizeof entry, " %04x/%02x:%d", load<std::uint16_t>(frame),
                      load<std::uint16_t>(frame + 2), load<std::int16_t>(frame + 4));
        result += entry;
    }
    return result;
}

std::string watch_rod() {
    using castaway::pal::Address;
    using castaway::pal::load;
    const auto actor = load<Address>(0x516a24);
    const auto first = load<Address>(actor + 0x528);
    const auto last = load<Address>(actor + 0x52c);
    if (last <= first || last - first > 384 || !castaway::pal::in_ram(first, last - first)) return {};
    for (auto entry = first; entry < last; entry += 12) {
        const auto object = load<Address>(entry);
        const auto selector = load<Address>(object + 0xec);
        if (castaway::pal::symbol(load<Address>(selector + 0x14)) != "source_marine_fishingpole_marker") continue;
        const auto attributes = load<Address>(object + 0x54);
        const auto id = load<std::int16_t>(attributes + 2);
        const auto registry = load<Address>(load<Address>(0x50c204) + 0x2088);
        const auto bobber = id > 0 ? load<Address>(registry + 4 * (static_cast<Address>(id) - 1)) : 0;
        char detail[160];
        std::snprintf(detail, sizeof detail, "Rod marker attributes %d %d %d %d %d %d %d; bobber graphic %d",
                      load<std::int16_t>(attributes), id, load<std::int16_t>(attributes + 4),
                      load<std::int16_t>(attributes + 6), load<std::int16_t>(attributes + 8),
                      load<std::int16_t>(attributes + 10), load<std::int16_t>(attributes + 12),
                      load<std::int16_t>(bobber + 0xac));
        return detail;
    }
    return {};
}

void background_commands() {
    const auto path = ps2::os::env("CASTAWAY_BACKGROUND_PLAN");
    if (path.empty()) return;
    std::ifstream script(path);
    if (!script) throw std::runtime_error("Cannot load the background test script");
    std::vector<BackgroundStep> steps;
    for (std::string line; std::getline(script, line);) {
        BackgroundStep step;
        std::istringstream input(line);
        if (!(input >> step.frame >> step.command)) continue;
        std::getline(input >> std::ws, step.argument);
        steps.push_back(std::move(step));
    }
    auto present = std::move(ps2::g_options.on_vblank);
    ps2::g_options.on_vblank = [steps = std::move(steps), present = std::move(present), index = std::size_t{0},
                                 selection = std::string{}, spoken = std::string{}, map_selection = std::string{},
                                 pause_selection = std::string{}, pause_previous = std::string{},
                                 pause_direction = std::uint16_t{0x0020}, confirmation = std::string{},
                                 workshop_selection = std::string{}, recipe_selection = std::string{},
                                 workshop_after = std::uint64_t{0}, recipe_move = std::size_t{0},
                                 steer = false, guide = false,
                                 raw_until = std::uint64_t{0}, raw_x = std::uint8_t{128}, raw_y = std::uint8_t{128},
                                 position_trace = false,
                                 behavior_trace = false, behaviors = std::string{}, rod_trace = false,
                                 rod_status = std::string{}, accept_dialogs_until = std::uint64_t{0},
                                 next_press = std::uint64_t{0}, pad_release = std::uint64_t{0},
                                 buttons = std::uint16_t{0}]() mutable {
        namespace world = castaway::world;
        using world::Command;
        if (present) present();
        const auto frame = ps2::frame_count();
        const auto remember = [&](std::string message) {
            if (message.empty()) return;
            background_log(message);
            if (message.starts_with("Obiekty.") || message.starts_with("Simowie.") ||
                message.starts_with("Czynności.") || message.starts_with("Przejścia.")) spoken = std::move(message);
        };
        remember(world::poll_announcement());
        background_log(castaway::ui::announcement());
        while (index < steps.size() && frame >= steps[index].frame) {
            const auto &step = steps[index++];
            if (!selection.empty() && (step.command == "walk" || step.command == "lock" || step.command == "relocate" ||
                                       step.command == "alternate" || step.command == "interact")) {
                background_log("Unmatched target, skipped " + step.command);
                continue;
            }
            if (step.command == "range") remember(world::toggle_range());
            else if (step.command == "select") { selection = step.argument; spoken.clear(); }
            else if (step.command == "page-up") remember(world::step(-1, false));
            else if (step.command == "page-down") remember(world::step(1, false));
            else if (step.command == "category-up") remember(world::step(-1, true));
            else if (step.command == "category-down") remember(world::step(1, true));
            else if (step.command == "walk") { remember(world::command(Command::walk)); steer = true; }
            else if (step.command == "lock") remember(world::command(Command::lock));
            else if (step.command == "guide") { steer = true; guide = true; }
            else if (step.command == "raw") {
                std::istringstream parameters(step.argument);
                unsigned x = 128, y = 128, frames = 0;
                if (parameters >> x >> y >> frames) {
                    steer = true;
                    raw_x = static_cast<std::uint8_t>(x);
                    raw_y = static_cast<std::uint8_t>(y);
                    raw_until = frame + frames;
                }
            }
            else if (step.command == "relocate") remember(world::command(Command::relocate));
            else if (step.command == "alternate") remember(world::command(Command::relocate_adjacent));
            else if (step.command == "interact") remember(world::command(Command::interact));
            else if (step.command == "action-read") remember(world::read_interaction());
            else if (step.command == "action-up") remember(world::interaction_key(world::InteractionKey::up));
            else if (step.command == "action-down") remember(world::interaction_key(world::InteractionKey::down));
            else if (step.command == "action-confirm") remember(world::interaction_key(world::InteractionKey::confirm));
            else if (step.command == "action-cancel") remember(world::interaction_key(world::InteractionKey::close));
            else if (step.command == "choose-action") {
                world::InteractionMenu menu;
                std::uint64_t revision = 0;
                world::update_interaction_menu(menu, revision);
                const auto found = std::find_if(menu.choices.begin(), menu.choices.end(), [&](const std::string &choice) {
                    return choice.starts_with(step.argument);
                });
                if (found == menu.choices.end()) background_log("Action absent: " + step.argument);
                else {
                    const auto selected = static_cast<std::size_t>(found - menu.choices.begin());
                    for (auto i = menu.selected; i != selected; i = (i + 1) % menu.choices.size())
                        remember(world::interaction_key(world::InteractionKey::down));
                    remember(world::interaction_key(world::InteractionKey::confirm));
                }
            }
            else if (step.command == "needs") world::request_needs();
            else if (step.command == "read") background_log(castaway::ui::read(false));
            else if (step.command == "ui-mode") {
                const auto mode = castaway::pal::load<unsigned>(0x49420c);
                background_log("Native UI mode " + std::to_string(mode));
            }
            else if (step.command == "map-next") castaway::ui::step_map(1);
            else if (step.command == "map-previous") castaway::ui::step_map(-1);
            else if (step.command == "select-map") map_selection = step.argument;
            else if (step.command == "choose-pause") {
                pause_selection = step.argument;
                pause_previous.clear();
                pause_direction = 0x0020;
            }
            else if (step.command == "confirm-yes") confirmation = step.argument;
            else if (step.command == "choose-workshop") {
                workshop_selection = step.argument;
                workshop_after = 0;
            }
            else if (step.command == "craft-recipe") {
                recipe_selection = step.argument;
                recipe_move = 0;
            }
            else if (step.command == "ack-ok") accept_dialogs_until = frame + std::stoull(step.argument);
            else if (step.command == "trace-position") position_trace = !position_trace;
            else if (step.command == "trace-behavior") behavior_trace = !behavior_trace;
            else if (step.command == "trace-rod") rod_trace = !rod_trace;
            else background_log("Unknown test command: " + step.command);
        }
        if (position_trace && frame % 25 == 0) {
            const auto actor = castaway::pal::load<castaway::pal::Address>(0x516a24);
            const auto column = castaway::pal::load<int>(actor + 0xc8);
            const auto row = castaway::pal::load<int>(actor + 0xc4);
            const auto height = castaway::pal::load<float>(actor + 0xcc);
            char position[84];
            std::snprintf(position, sizeof position, "Native position %6.2f %6.2f height %6.2f",
                          column / 16.0, row / 16.0, height);
            background_log(position);
        }
        if (behavior_trace) {
            auto current = active_behaviors();
            if (current != behaviors) {
                background_log(current);
                behaviors = std::move(current);
            }
        }
        if (rod_trace) {
            auto current = watch_rod();
            if (current != rod_status) {
                background_log(current);
                rod_status = std::move(current);
            }
        }
        if (!selection.empty() && frame % 5 == 0) {
            const std::string_view query(selection);
            const auto category = query.substr(0, query.find('.') + 1);
            const auto divider = query.find('|');
            const auto content = divider == std::string_view::npos ? query : query.substr(divider + 1);
            if (spoken.starts_with(category) && spoken.find(content) != std::string::npos) {
                background_log("Selected " + selection);
                selection.clear();
            } else {
                remember(world::step(1, !spoken.starts_with(category)));
            }
        }
        if (!map_selection.empty() && frame % 24 == 0) {
            const auto current = castaway::ui::read(true);
            if (current.find(map_selection) != std::string::npos) {
                background_log("Selected on map " + map_selection);
                map_selection.clear();
            } else {
                castaway::ui::step_map(1);
            }
        }
        const auto press = [&](std::uint16_t mask) {
            buttons = mask;
            pad_release = frame + 8;
            next_press = frame + 45;
        };
        if (!pause_selection.empty() && frame >= next_press) {
            const auto current = castaway::ui::read(true);
            if (current.starts_with("Pauza.")) {
                if (current.find(pause_selection) == std::string::npos) {
                    if (current == pause_previous) pause_direction = pause_direction == 0x0020 ? 0x0080 : 0x0020;
                    pause_previous = current;
                    press(pause_direction);
                } else {
                    background_log("Opening the native pause tab " + pause_selection);
                    pause_selection.clear();
                    press(0x4000);
                }
            }
        }
        if (!confirmation.empty() && frame >= next_press) {
            const auto current = castaway::ui::read(false);
            if (current.find(confirmation) != std::string::npos && current.find("Wybrano.") != std::string::npos) {
                if (current.find("Wybrano. Tak") == std::string::npos) press(0x0040);
                else {
                    background_log("Confirming the native dialog " + confirmation);
                    confirmation.clear();
                    press(0x4000);
                }
            }
        }
        if (!workshop_selection.empty() && frame >= next_press) {
            const auto current = castaway::ui::read(false);
            if (current.starts_with("Plany i pomysły.")) {
                if (current.find(workshop_selection) == std::string::npos) {
                    workshop_after = 0;
                    press(0x0080);
                } else if (!workshop_after) {
                    workshop_after = frame + 80;
                } else if (frame >= workshop_after) {
                    background_log("Opening the native workshop category " + workshop_selection);
                    workshop_selection.clear();
                    press(0x4000);
                }
            }
        }
        if (!recipe_selection.empty() && frame >= next_press) {
            const auto current = castaway::ui::read(false);
            if (current.starts_with("Plany wytwórcze")) {
                if (current.find(recipe_selection) != std::string::npos) {
                    background_log(current);
                    if (current.find("Możesz zbudować") != std::string::npos) press(0x4000);
                    recipe_selection.clear();
                } else {
                    constexpr std::uint16_t moves[] = {0x20, 0x20, 0x20, 0x40, 0x80, 0x80, 0x80, 0x40};
                    press(moves[recipe_move++ % 8]);
                }
            }
        }
        if (frame < accept_dialogs_until && frame >= next_press &&
            castaway::ui::read(false).find("Wybrano. OK") != std::string::npos) {
            background_log("Accepting the native OK dialog");
            press(0x4000);
        }
        if (pad_release && frame <= pad_release) ps2::set_pad_buttons(frame < pad_release ? buttons : 0);
        if (steer) {
            std::uint8_t x = 128, y = guide ? 24 : 128;
            if (frame < raw_until) { x = raw_x; y = raw_y; }
            else world::steer_pad(x, y, false);
            ps2::set_pad_axis(2, x, 0);
            ps2::set_pad_axis(3, y, 0);
        }
    };
}

}  // namespace
