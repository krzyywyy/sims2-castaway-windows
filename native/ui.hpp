#pragma once

#include <array>
#include <cstdint>
#include <string>
#include <string_view>

namespace ps2 { struct Cpu; }

namespace castaway::ui {

void initialize();
enum class Edit { backspace, select_all, enter, cancel };
enum class EscapeAction { pause, back, close_credits };
enum class MenuKey { up, down, confirm, left, right };

struct KeyboardContext {
    EscapeAction escape;
    bool tabs;
    bool world;
    bool ingredients;
    bool navigation;
    bool main_menu;
};

struct KeyLabels {
    std::array<std::string, 35> buttons;
    std::string movement;
    std::string horizontal = "strzałka w lewo i strzałka w prawo";
    std::string vertical = "strzałka w górę i strzałka w dół";
    std::array<std::string, 35> keycaps;
};

void observe(ps2::Cpu &cpu, std::uint32_t pc);
void reset();
std::string read(bool focus_only);
std::string announcement(bool interaction_overlay);
std::string format_keyboard_text(std::string_view text);
void set_key_labels(KeyLabels labels);
KeyboardContext keyboard_context();
std::string keyboard_help();
bool keyboard_active();
bool confirm_ingredients();
bool menu_key(MenuKey key, bool repeat);
void sample_start_button(bool pressed);
bool step_map(int direction);
bool step_credits(int direction);
bool step_placement_shelter(int direction);
bool step_main_menu(int direction, bool repeat = false);
bool defer_main_menu_confirm(std::uint16_t pad_button);
void clear_menu_keys();
std::string find_placement();
bool reject_placement_confirmation();
void suppress_native_harvest_count();
void clear_interaction();
void input_text(std::string_view text);
void edit(Edit action);

}
