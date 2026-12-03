#pragma once

#include <cstddef>
#include <cstdint>
#include <string>
#include <vector>

namespace ps2 { struct Cpu; }

namespace castaway::world {

enum class Command { walk, lock, relocate, relocate_adjacent, interact };
enum class InteractionKey { up, down, confirm, close };

struct InteractionMenu {
    std::string title;
    std::vector<std::string> choices;
    std::size_t selected = 0;
};

struct PlacementCell {
    int row;
    int column;
    bool operator==(const PlacementCell &) const = default;
};

struct PlacementShelter {
    PlacementCell anchor;
    std::vector<PlacementCell> cells;
};

void initialize();
std::string step(int direction, bool change_category);
std::string refresh();
bool placement_overlaps_passage(std::uint32_t object, int row, int column);
bool placement_within_shelter(std::uint32_t object, int row, int column, const PlacementShelter &shelter);
std::vector<PlacementShelter> placement_shelters(ps2::Cpu &cpu, std::uint32_t held);
std::string command(Command command);
bool interaction_active();
bool update_interaction_menu(InteractionMenu &menu, std::uint64_t &revision);
std::string interaction_key(InteractionKey key);
std::string read_interaction();
const char *interaction_help();
void close_interaction();
void request_needs();
std::string poll_announcement();
void steer_pad(std::uint8_t &x, std::uint8_t &y, bool menu_or_action_pressed);
void release_controls(bool clear_scan = false);

}
