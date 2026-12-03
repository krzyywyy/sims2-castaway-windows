#include "ui.hpp"
#include "locale.hpp"
#include "pal_memory.hpp"
#include "world.hpp"

#include "ps2/os.hpp"
#include "ps2/probe_call.hpp"
#include "ps2/system.hpp"

#include <algorithm>
#include <array>
#include <bit>
#include <charconv>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <deque>
#include <map>
#include <mutex>
#include <optional>
#include <string>
#include <string_view>
#include <unordered_map>
#include <utility>
#include <vector>

namespace castaway::ui {
using locale::tr;
namespace {

using pal::Address;
using Clock = std::chrono::steady_clock;

// The common UI callbacks used by the PAL executable's Flash frontend.
constexpr pal::Address translated_variable = 0x0027c308;
constexpr pal::Address call_flash_handler = 0x0027a3e8;
constexpr pal::Address unregister_localizer = 0x0027c1b8;
constexpr pal::Address set_flash_number = 0x0027c448;
constexpr pal::Address set_flash_text = 0x0027c490;
constexpr pal::Address ui_update = 0x0027cc88;
constexpr Address crew_update = 0x00293648;
constexpr Address crew_vtable = 0x004c99e0;
constexpr Address crew_member_vtable = 0x004ae570;
constexpr Address crew_size_limit = 0x004940c4;
constexpr Address main_menu_focus = 0x002e2c94;
constexpr Address main_menu_vtable = 0x004d5310;
constexpr int main_menu_continue_row = 0;
constexpr int main_menu_new_row = 2;
constexpr int main_menu_credits_row = 1;
constexpr std::array main_menu_order{main_menu_continue_row, main_menu_new_row, main_menu_credits_row};
constexpr std::array main_menu_labels{"MMU_button_00", "MMU_button_02", "MMU_button_01"};
constexpr pal::Address editor_input = 0x00286f70;
constexpr Address editor_gender_changed = 0x00287c84;
constexpr pal::Address highlight_create_sim = 0x00288888;
constexpr Address morph_value_initial = 0x00288f88;
constexpr Address morph_value_changed = 0x002879d8;
constexpr pal::Address personality_input = 0x0028f920;
constexpr pal::Address personality_value = 0x0028fe28;
constexpr pal::Address character_grid_input = 0x00290fc8;
constexpr Address character_grid_vtable = 0x004c9788;
constexpr pal::Address personality_changed = 0x0028faf4;
constexpr pal::Address dialog_focus_previous = 0x0029cc14;
constexpr pal::Address dialog_focus_next = 0x0029cc80;
constexpr pal::Address dialog_hidden = 0x0029cde8;
constexpr pal::Address ingredients_input = 0x002a2c30;
constexpr pal::Address ingredients_plate_focus = 0x002a3504;
constexpr pal::Address options_update = 0x002a7d48;
constexpr pal::Address options_hidden = 0x002be248;
constexpr Address message_display_input = 0x002be5c0;
constexpr Address screen_unloaded = 0x00277f50;
constexpr Address screen_unloaded_key = 0x004c2220;
constexpr Address catalog_screen_key = 0x004c20c0;
constexpr Address catalog_placement_caller = 0x002e55a0;
constexpr Address screen_manager = 0x00516aa0;
constexpr Address requested_ui_mode = 0x00494208;
constexpr Address current_ui_mode = 0x0049420c;
constexpr Address previous_ui_mode = 0x00494210;
constexpr Address game_preferences = 0x00516aa8;
constexpr Address preferences_vtable = 0x004cfc28;
constexpr unsigned preferences_mode = 39;
constexpr Address flash_clip_vtable = 0x004e2498;
constexpr Address flash_object_vtable = 0x004f6018;
constexpr Address flash_integer_vtable = 0x004fb150;
constexpr Address flash_array_vtable = 0x004e3128;
constexpr Address flash_boolean_vtable = 0x004f9da0;
constexpr Address flash_string_vtable = 0x004f0e10;
constexpr Address flash_tile_vtable = 0x004e50a0;
constexpr Address current_collection = 0x0024e1f0;
constexpr Address hieroglyph_count = 0x001fa4a8;
constexpr Address treasure_map_count = 0x001fa3a0;
constexpr int collection_size = 9;
constexpr Address hud_target = 0x00516784;
constexpr Address hud_vtable = 0x004d0060;
constexpr Address hud_input = 0x0029f848;
constexpr Address hud_pause_key = 0x004cc870;
constexpr unsigned direct_control_mode = 10;
constexpr unsigned new_game_transition_mode = 33;
constexpr unsigned new_game_loading_mode = 7;
constexpr std::string_view shipwreck_intro =
    "Scena początkowa. Simowie bawią się na pokładzie żaglówki. Nad morzem robi się ciemno. "
    "Pokład przechyla się, a załoga traci równowagę. Po rozbiciu łodzi gra rozpocznie się na wyspie.";
constexpr pal::Address map_cursor_sample = 0x002f4a20;
constexpr pal::Address map_travel_time = 0x002f4d9c;
constexpr pal::Address map_lot_label = 0x002f4dc8;
constexpr Address plate_choice_key = 0x004ccde0;
constexpr Address plate_done_parameter = 0x004cd0e0;
constexpr pal::Address input_crafting = 0x002f12e0;
constexpr pal::Address crafting_availability = 0x002f1a68;
constexpr pal::Address crafting_visibility = 0x002fa7a0;
constexpr Address crafting_requirements_met = 0x002fa9a8;
constexpr Address crafting_vtable = 0x004d7e10;
constexpr pal::Address build_hud_input = 0x002b9ad8;
constexpr pal::Address build_hud_update = 0x002b9e80;
constexpr Address build_hud_vtable = 0x004cff70;
constexpr Address credits_input = 0x002ba4a0;
constexpr Address credits_first_block = 0x00299050;
constexpr Address credits_next_block = 0x0029968c;
constexpr Address credits_text_table = 0x005168b0;
constexpr Address find_localized_text = 0x0034bba8;
constexpr Address quick_data_locale = 0x00516a48;
constexpr int credit_block_count = 20;
constexpr pal::Address placement_cursor = 0x0015aca0;
constexpr pal::Address placement_checked = 0x0015ade8;
constexpr pal::Address placement_preview = 0x0015ae54;
constexpr pal::Address hut_placement_candidate = 0x0015e908;
constexpr pal::Address hut_placement_check = 0x0015e948;
constexpr pal::Address hut_placement_preview = 0x0015e988;
constexpr pal::Address hut_placement_adjusted = 0x0015eb68;
constexpr Address hut_in_bounds = 0x002efb08;
constexpr Address hut_location_valid = 0x002ef5b8;
constexpr pal::Address place_confirmation = 0x0015d734;
constexpr pal::Address grab_confirmation = 0x00179164;
constexpr pal::Address hut_confirmation = 0x0015f1a0;
constexpr pal::Address plans_input = 0x002ec4e0;
constexpr pal::Address bench_plans_input = 0x002f75a8;
constexpr Address plan_category_moved = 0x002f7600;
constexpr Address plan_category_opened = 0x002f7710;
constexpr Address plan_categories_vtable = 0x004d7dd0;
constexpr Address plan_category_table = 0x004d7718;
constexpr unsigned plan_category_count = 15;
constexpr unsigned first_plan_section_count = 10;
constexpr pal::Address interaction_input = 0x002c31b0;
constexpr pal::Address pack_item_counts = 0x002cff18;
constexpr pal::Address personal_tab = 0x002d15e8;
constexpr pal::Address motive_bar = 0x002ac510;
constexpr pal::Address formatted_text = 0x00301134;
constexpr pal::Address build_text_block = 0x00304d78;
constexpr pal::Address text_block_ready = 0x00304dd0;
constexpr pal::Address finish_text_block = 0x00306b28;
constexpr pal::Address title_prompt = 0x00271a30;
constexpr Address language_current = 0x00339640;
constexpr Address language_changed = 0x00339704;
constexpr Address language_chosen = 0x003397bc;
constexpr std::uint32_t language_up = 0x1000;
constexpr std::uint32_t language_down = 0x4000;
constexpr std::uint32_t language_confirm = 0x0040;
constexpr Address allocate_text = 0x003c1b10;
constexpr Address release_text = 0x003c1be0;
constexpr Address keyboard_vtable = 0x004cfef0;
constexpr Address keyboard_buffer = 0x0049b100;
constexpr Address keyboard_command = 0x002a5d38;
constexpr Address keyboard_enter = 0x004cd5e0;
constexpr Address keyboard_exit = 0x004cd5f0;
constexpr Address dialog_target = 0x00516a9c;
constexpr Address dialog_input = 0x0029ca08;
constexpr Address options_input = 0x002a7be8;
constexpr std::array<Address, 3> dialog_keys{0x004cc0f8, 0x004cc108, 0x004cc118};
constexpr std::array<Address, 3> options_keys{0x004cd8f0, 0x004cd900, 0x004cd910};
constexpr Address apt_send_input = 0x003646d8;
constexpr std::array<Address, 5> apt_menu_keys{14, 15, 0x78, 1, 2};
constexpr Address pause_tab_query = 0x002d4b78;
constexpr Address pause_vtable = 0x004d4f30;
constexpr unsigned pause_opening_frames = 40;
constexpr Address selected_sim = 0x00516a24;
constexpr Address loaded_lot = 0x0050c220;
constexpr Address dialog_vtable = 0x004d00a0;
constexpr Address options_vtable = 0x004cfe48;
constexpr Address goals_vtable = 0x004d7d10;
constexpr Address ingredients_vtable = 0x004cfc80;
constexpr Address map_vtable = 0x004d7c88;
constexpr Address map_lot_rectangles = 0x0049be20;
constexpr Address place_manipulator_vtable = 0x004b2950;
constexpr Address grab_manipulator_vtable = 0x004b2a60;
constexpr Address hut_manipulator_vtable = 0x004b2438;

enum class Screen {
    dialog, crew, editor, occupation, personality, keyboard, recipe, placement, catalog, plate, goals, pause, plans,
    map, options, interaction, relations, personal, progress, main_menu, preferences, collections, credits, appearance, count
};
enum class BuildMode : unsigned { place, place_hut, grab };
constexpr std::array<std::string_view, static_cast<unsigned>(Screen::credits)> prefixes{
    "G2D_", "CAF_", "CMU_", "CHT_", "CAS_", "K2Y_", "KFT_", "BBH_", "CAT_", "FCI_", "GOL_", "PAZ_", "BBS_", "LSM_",
    "M2M_", "IMU_", "R2L_", "CSP_", "PRG_", "MMU_", "O2T_", "COL_"};

struct Trait {
    std::string_view key;
    std::string_view label;
    Address offset;
};

constexpr std::array personality_traits{
    Trait{"CAS_cpr_neatVal", "Schludność", 0x93}, Trait{"CAS_cpr_outgoingVal", "Towarzyskość", 0x90},
    Trait{"CAS_cpr_activeVal", "Aktywność", 0x94}, Trait{"CAS_cpr_playfulVal", "Skłonność do zabawy", 0x92},
    Trait{"CAS_cpr_niceVal", "Życzliwość", 0x91}};

constexpr std::array appearance_descriptions{
    std::pair{0x48b9fd9cu, "Włosy do brody z grzywką"},
    std::pair{0x68f3d829u, "Krótkie włosy z dłuższą grzywką na bok"},
    std::pair{0x5155932cu, "Krótkie, falowane włosy"},
    std::pair{0xa1399a81u, "Bardzo krótkie włosy"},
    std::pair{0x927b18e0u, "Dwa sterczące kucyki"},
    std::pair{0x9a94746du, "Loczki do ramion"},
    std::pair{0xbf688cc7u, "Włosy do ramion z grzywką na bok"},
    std::pair{0x9aba3123u, "Włosy do ramion z prostą grzywką"},
    std::pair{0x76f33057u, "Asymetryczne włosy z dłuższym pasmem z przodu"},
    std::pair{0xb2d61cb7u, "Długie, proste włosy"},
    std::pair{0xae620faeu, "Włosy do ramion z przedziałkiem pośrodku"},
    std::pair{0x27a1341du, "Wysoki kok z luźnymi pasmami"},
    std::pair{0xef22b6dfu, "Krótkie włosy postawione do góry"},
    std::pair{0x699576d4u, "Krótkie włosy zaczesane na bok"},
    std::pair{0x4aa3a206u, "Równo przycięte, bardzo krótkie włosy"},
    std::pair{0x8dcaf9d4u, "Krótkie włosy z uniesionym pasmem z przodu"},
    std::pair{0x21b67157u, "Krótkie, lekko potargane włosy"},
    std::pair{0x939f5531u, "Wysoki irokez"},
    std::pair{0x90017cafu, "Włosy za uszy z grzywką na bok"},
    std::pair{0x79f07384u, "Krótkie loki"},
    std::pair{0x54567f7du, "Włosy do uszu z przedziałkiem pośrodku"},
    std::pair{0x09dd48c3u, "Włosy nastroszone w kilka grubych pasm"},
    std::pair{0x45fdc217u, "Półdługie włosy z grzywką opadającą na czoło"},
    std::pair{0x05ddc9bfu, "Półdługie, warstwowe włosy zaczesane na bok"},
    std::pair{0x8343cae8u, "Brak tego elementu"},
    std::pair{0x21733ff2u, "Jasnobeżowa koszulka z krótkim rękawem"},
    std::pair{0x43a8616du, "Pomarańczowy top na cienkich ramiączkach z jasnym wzorem"},
    std::pair{0x913b990du, "Jasnoszara dopasowana koszulka z krótkim rękawem"},
    std::pair{0xceea4a0du, "Biała dopasowana bluzka z długim rękawem"},
    std::pair{0xd02e0d6cu, "Czarny krótki top na szerokich ramiączkach"},
    std::pair{0xc0b47ecbu, "Granatowa koszulka polo w fioletowe i zielone paski"},
    std::pair{0xe12885f8u, "Szara koszula z guzikami i krótkim rękawem"},
    std::pair{0x40087296u, "Krótka pomarańczowa koszulka bez rękawów, postrzępiona przy brzegu"},
    std::pair{0x4d6973f6u, "Krótka postrzępiona kurtka w kolorze khaki"},
    std::pair{0x572f45e9u, "Koszula khaki z krótkim rękawem, zapinana z przodu"},
    std::pair{0x5a4e4489u, "Rdzawopomarańczowa koszulka ze wzorem"},
    std::pair{0x6b3b106eu, "Jasnoniebieska koszula z kołnierzykiem i krótkim rękawem"},
    std::pair{0x717d2671u, "Jasnoszara postrzępiona koszula bez rękawów"},
    std::pair{0x841ec341u, "Krótka postrzępiona koszulka w ciemnofioletowym kolorze"},
    std::pair{0x88ddbce9u, "Granatowa koszulka z czerwonym emblematem na piersi"},
    std::pair{0x8ec286f9u, "Czarny krótki top z jasnym nadrukiem"},
    std::pair{0x929b8af6u, "Ciemnogranatowa postrzępiona koszulka"},
    std::pair{0x9484b0e6u, "Ciemnogranatowa koszulka z jasnym nadrukiem i żółtą lamówką"},
    std::pair{0x9e58f55eu, "Różowa koszulka z krótkim rękawem"},
    std::pair{0xa2f00609u, "Jasnobrązowa podarta koszula z krótkim rękawem"},
    std::pair{0xb8b63016u, "Kremowa koszula z długim rękawem"},
    std::pair{0xde4b07cbu, "Brązowe spodnie z nogawkami do połowy łydki"},
    std::pair{0x5c0e1a03u, "Niebieskie dżinsy z krótszymi nogawkami"},
    std::pair{0xcb06e62bu, "Ciemne dżinsy z szarofioletową tkaniną owiniętą wokół bioder"},
    std::pair{0x6b45e60eu, "Jasnozielone szorty do kolan"},
    std::pair{0x2402a7feu, "Ciemnozielone długie spodnie"},
    std::pair{0x9bd166c2u, "Jasnobeżowe szorty z kieszeniami"},
    std::pair{0x49b6bbfeu, "Granatowa spódnica do kolan"},
    std::pair{0x5b1c4036u, "Brązowe sandały z niebieskimi paskami"},
    std::pair{0x41bd13b8u, "Brązowe sznurowane buty z jasnymi skarpetami"},
    std::pair{0xc3c83dbeu, "Czerwone trampki z białymi sznurówkami"},
    std::pair{0x23f34fb3u, "Jasnoszare wsuwane buty z grubą podeszwą"},
    std::pair{0x0959d4c0u, "Niebieskie klapki na czarnej podeszwie"},
    std::pair{0x1553fea4u, "Czarne płaskie buty z odkrytą piętą"},
    std::pair{0xf2f684e0u, "Beżowe klapki z zakrytymi palcami"},
    std::pair{0x2624e1eeu, "Słomkowy kapelusz z ciemną wstążką i wiązaniem"},
    std::pair{0x156d1ac2u, "Oliwkowy kapelusz kowbojski z ciemnym paskiem"},
    std::pair{0x0f37da4fu, "Kapelusz rybacki w czerwoną i jasną kratę"},
    std::pair{0x0aad207au, "Czarna czapka z daszkiem"},
    std::pair{0xbb10d08fu, "Czerwona wzorzysta bandana"},
    std::pair{0xac85c098u, "Szara fedora z czerwoną wstążką"},
    std::pair{0xeadeed73u, "Żółto-czarna czapka z motywem płomieni"},
    std::pair{0x0f333d19u, "Biała czapka kapitańska z czarnym daszkiem i złotym emblematem"},
    std::pair{0x6d1f7edcu, "Czarny cylinder"},
    std::pair{0x12c56c07u, "Wąskie okulary w jasnoniebieskich oprawkach"},
    std::pair{0xaa91d4b4u, "Okulary w zaokrąglonych jasnych oprawkach"},
    std::pair{0xc126280du, "Okulary przeciwsłoneczne w jasnych oprawkach"},
    std::pair{0xa8157968u, "Monokl w jasnej oprawce"},
    std::pair{0x3b02fea4u, "Pomarańczowa pomadka i brązowy cień do powiek"},
    std::pair{0xa8fa0a62u, "Przygaszona różowa pomadka i ciepły róż na policzkach"},
    std::pair{0x0136028au, "Brzoskwiniowa pomadka i delikatny makijaż oczu"},
    std::pair{0x280d1709u, "Czerwonopomarańczowa pomadka i rdzawy cień do powiek"},
    std::pair{0xb1ef7108u, "Ciemnoczerwona pomadka, różowe policzki i chłodny cień do powiek"},
    std::pair{0x31186c63u, "Brązowoczerwona pomadka i jasnoróżowe policzki"},
    std::pair{0x26c2b96cu, "Szeroka srebrna bransoleta z kwiatowym wzorem"},
    std::pair{0x2040bdb1u, "Szeroka niebieska bransoleta z klamrą"},
    std::pair{0x40bd4ad6u, "Srebrna bransoleta z okrągłymi ozdobami"},
    std::pair{0xb346f0dfu, "Bransoletka z niebieskich kamieni"},
    std::pair{0x86198d99u, "Trzy cienkie złote bransoletki"},
    std::pair{0x2d6b4fdbu, "Zegarek z owalną różową tarczą"},
    std::pair{0xa7bbed03u, "Szeroka ciemnobrązowa drewniana bransoleta"},
    std::pair{0xa34caa98u, "Pas ze złotych krążków z zielonymi ozdobami"},
    std::pair{0xbdc87167u, "Jasna wzorzysta chusta wiązana w pasie"},
    std::pair{0xe4a1f673u, "Ciemnoczerwony pas w romby"},
    std::pair{0x53ea7480u, "Czarny pasek ze srebrnymi ćwiekami"},
    std::pair{0x1cafe89au, "Czarny pas z klamrą w kształcie czaszki"},
    std::pair{0xe71659e9u, "Naszyjnik z dwóch rzędów niebieskoszarych koralików"},
    std::pair{0x8320c40au, "Krótki turkusowy naszyjnik z wiszącą ozdobą"},
    std::pair{0x7f15bd1cu, "Naszyjnik z jasnych i różowych krążków"},
    std::pair{0x1fa575ebu, "Naszyjnik z turkusową i pomarańczową ozdobą"},
    std::pair{0x0288384du, "Brązowe długie spodnie z czarnym paskiem"},
    std::pair{0xef777a7au, "Ciemnoniebieskie długie dżinsy"},
    std::pair{0x3f752823u, "Niebieskie dżinsowe szorty do kolan"},
    std::pair{0x35a96d9bu, "Jasnozielone szorty do kolan"},
    std::pair{0x3de4821au, "Ciemnoszare długie spodnie"},
    std::pair{0xed8d1cd9u, "Ciemnoszare szorty z podwiniętymi nogawkami"},
    std::pair{0x69a63a9eu, "Beżowe szorty do kolan"},
    std::pair{0xfc628072u, "Ciemne płócienne buty z jasną podeszwą"},
    std::pair{0x585b365cu, "Brązowe buty z jasnymi skarpetami"},
    std::pair{0xb2dec6f7u, "Czarne sznurowane buty"},
    std::pair{0x55af35a8u, "Brązowe wsuwane półbuty"},
    std::pair{0x7f05aedbu, "Jasnoszare buty z czarną podeszwą"},
    std::pair{0x644505edu, "Jasnoszare płócienne buty za kostkę"},
    std::pair{0xeb10a104u, "Ciemnobrązowe wsuwane półbuty"},
    std::pair{0x16d1ffabu, "Kapelusz rybacki w czerwoną i jasną kratę"},
    std::pair{0x0c8b3f26u, "Ciemnobrązowy kapelusz kowbojski z jasnym paskiem"},
    std::pair{0xa84dfd5du, "Biała czapka kapitańska z czarnym daszkiem i złotym emblematem"},
    std::pair{0x7bbbdb33u, "Czarna czapka z daszkiem"},
    std::pair{0x74f95b38u, "Czarny cylinder"},
    std::pair{0xb563e57cu, "Szara fedora z czerwoną wstążką"},
    std::pair{0xf338c897u, "Żółto-czarna czapka z motywem płomieni"},
    std::pair{0xac377478u, "Słomkowy kapelusz z ciemną wstążką"},
    std::pair{0x1c6e10cbu, "Czerwona wzorzysta bandana"},
    std::pair{0x9d03136fu, "Pomarańczowe okulary w nakrapianych brązowych oprawkach"},
    std::pair{0x809ae85fu, "Zaokrąglone okulary w jasnoniebieskich oprawkach"},
    std::pair{0xeef8d49au, "Wąskie okulary w cienkiej jasnej oprawce"},
    std::pair{0xe900228cu, "Prostokątne okulary z jasnymi soczewkami i metalową oprawką"},
    std::pair{0xa3c1d7a6u, "Monokl w jasnej oprawce"},
    std::pair{0xca8bad58u, "Grube podkręcone wąsy"},
    std::pair{0x08e18234u, "Wąsy i krótka bródka otaczająca usta"},
    std::pair{0x0d4b1aa2u, "Cienkie wąsy z podkręconymi końcami"},
    std::pair{0x7b90c16bu, "Cienkie wąsy i mały pęk zarostu pod ustami"},
    std::pair{0x199614b5u, "Spiczasta krótka broda bez wąsów"},
    std::pair{0x38cc364du, "Wąsy i zaokrąglona bródka"},
    std::pair{0x92b1c6bdu, "Szerokie baki połączone pod brodą"},
    std::pair{0x47ff6ce5u, "Szerokie baki i grube podkręcone wąsy"},
    std::pair{0x2566b77du, "Gęsta pełna broda i wąsy"},
    std::pair{0xfca9843du, "Cienkie wąsy i długa spiczasta bródka"},
    std::pair{0xf79095bdu, "Cienka broda spleciona w jeden warkoczyk i wąsy"},
    std::pair{0x1e923971u, "Szeroka broda zakończona kilkoma warkoczykami"},
    std::pair{0x1797327au, "Gęsta zaokrąglona bródka i wąsy"},
    std::pair{0x41d633d9u, "Szeroka czarna skórzana bransoleta z metalowymi nitami"},
    std::pair{0x12dd5f75u, "Bransoletka z brązowych i bursztynowych koralików"},
    std::pair{0xbe536b2bu, "Niebieska opaska na nadgarstek z jasnym paskiem"},
    std::pair{0xc9b2ad8au, "Czarny zegarek z prostokątną tarczą"},
    std::pair{0xc28fb95au, "Ciemny sportowy zegarek z niebieską i pomarańczową ozdobą"},
    std::pair{0xb390cb81u, "Czarny pasek ze srebrnymi ćwiekami i prostokątną klamrą"},
    std::pair{0xe10f4d1fu, "Ciemnozielony parciany pasek z jasną klamrą"},
    std::pair{0x9a45b760u, "Czarny pasek z dwoma rzędami złotych ćwieków"},
    std::pair{0xb1a4c9e2u, "Brązowy pleciony pasek z jasną klamrą"},
    std::pair{0x72166878u, "Naszyjnik z jasnoniebieskich koralików"},
    std::pair{0x7528c6cfu, "Srebrny nieśmiertelnik na łańcuszku"},
    std::pair{0x177b0ea6u, "Złoty łańcuszek"}};

struct Panel {
    Address owner = 0;
    std::map<std::string, std::string, std::less<>> fields;
    int focus = -1;
    int main_menu_left_row = main_menu_continue_row;
    int editor_mode = -1;
    int grid_count = 0;
    bool grid_active = false;
    bool awaiting_show = false;
    bool announce_details = false;
    std::optional<bool> available;
    std::array<bool, 3> missing_requirements{};
    std::array<int, 4> goal_progress{-1, -1, -1, -1};
    std::array<int, personality_traits.size()> trait_points{};
    std::array<std::array<std::optional<int>, 5>, 2> morph_values{};
    std::vector<int> item_counts;
    std::uint32_t appearance_asset = 0;
    std::array<std::string, 4> preference_values;
    Address preference_cursor = 0;
    bool preference_cursor_checked = false;
    std::optional<Address> plan_clip;
    Address plan_tile = 0;
    int collection_count = -1;
    unsigned counts_tab = 0;
    std::optional<unsigned> catalog_name_tab;
    std::optional<unsigned> catalog_item_tab;
    int item_quantity = -1;
};

struct Placement {
    bool stock_valid;
    int row;
    int column;
    bool at_passage;
    bool outside_shelter;
    Address manipulator;
    Address object;

    bool valid() const { return stock_valid && !at_passage && !outside_shelter; }
};

struct PlacementSearch {
    Address manipulator = 0;
    Address object = 0;
    std::array<float, 2> origin{};
    std::vector<std::array<int, 2>> tiles;
    std::size_t next = 0;
    unsigned attempts = 0;
    bool hut_candidate_applied = false;
};

struct LegacyText {
    std::string original;
    const char *replacement;
};

struct Notice {
    std::string title;
    std::string body;
    std::string continuation;
    std::string announced;
    bool changed = false;
};

struct MenuNavigation {
    Screen screen = Screen::count;
    Address owner = 0;
    std::deque<MenuKey> keys;
};

struct Frontend {
    std::mutex mutex;
    std::array<Panel, static_cast<unsigned>(Screen::count)> panels;
    std::vector<Screen> screens;
    std::string last_spoken;
    Clock::time_point ready;
    Clock::time_point suppress_harvest_count_until;
    std::uint64_t last_observed = 0;
    bool dialog_visible = false;
    bool intro_playing = false;
    bool intro_announcement = false;
    Notice message;
    Notice tutorial;
    Notice warning;
    std::deque<std::string> notices;
    std::vector<std::string> credits_blocks;
    bool queried_credits = false;
    std::array<std::string, personality_traits.size()> points;
    std::string placing_item;
    std::optional<Placement> placement;
    std::optional<PlacementSearch> placement_search;
    std::optional<std::vector<world::PlacementShelter>> placement_shelters;
    std::size_t placement_scope = 0;
    int placement_scope_step = 0;
    std::string placement_hint;
    std::wstring keyboard_input;
    Address keyboard_target = 0;
    int keyboard_field = -1;
    bool replace_text = true;
    bool submit_ingredients = false;
    std::optional<Clock::time_point> pause_request;
    Address pause_ready_owner = 0;
    std::uint64_t pause_shown_frame = 0;
    std::deque<int> main_menu_steps;
    std::optional<std::uint16_t> main_menu_confirm;
    bool main_menu_stepping = false;
    int map_step = 0;
    int map_keyboard_lot = -1;
    bool keyboard_overflow = false;
    std::optional<unsigned> language_focus;
    std::deque<MenuKey> language_keys;
    MenuNavigation menu_navigation;
    bool title_visible = false;
    bool startup_details = false;
    Address localization_table = 0;
    const char *localization_language = nullptr;
    std::vector<LegacyText> legacy_text;
    std::array<std::string, 2> ending_text;
    KeyLabels keys{
        {"Enter", "T", "W, A, S i D", "strzałek", "klawiszy U, J, K i L", "Escape", "Z", "I",
         "Backspace", "Q", "R", "[", "F", "Backspace", "Q"},
        "W, A, S i D", "strzałka w lewo i strzałka w prawo", "strzałka w górę i strzałka w dół",
        {"Enter", "T", "W/A/S/D", "↑/←/↓/→", "U/J/K/L", "Esc", "Z", "I", "Backspace", "Q", "R",
         "[", "F", "Backspace", "Q"},
    };
};

bool trace = false;
bool enabled = false;
std::unordered_map<std::string, std::string> recorded;
Frontend frontend;

Panel &panel(Screen screen) { return frontend.panels[static_cast<unsigned>(screen)]; }

void queue_speech(std::chrono::milliseconds settle = std::chrono::milliseconds(20)) {
    // Several native callbacks may populate one screen. Let them settle within a
    // frame, without postponing speech each time another field is refreshed.
    const auto ready = Clock::now() + settle;
    if (frontend.ready == Clock::time_point{} || ready < frontend.ready) frontend.ready = ready;
}

std::optional<Screen> active_screen() {
    if (frontend.screens.empty()) return {};
    if (std::find(frontend.screens.begin(), frontend.screens.end(), Screen::dialog) != frontend.screens.end())
        return Screen::dialog;
    if (frontend.keyboard_target) return Screen::keyboard;
    return frontend.screens.back();
}

void clear_keyboard() {
    frontend.keyboard_target = 0;
    frontend.keyboard_field = -1;
    frontend.keyboard_input.clear();
    frontend.replace_text = true;
    frontend.keyboard_overflow = false;
}

void clear_main_menu_input() {
    frontend.main_menu_steps.clear();
    frontend.main_menu_confirm.reset();
}

void clear_placement() {
    frontend.placing_item.clear();
    frontend.placement.reset();
    frontend.placement_search.reset();
    frontend.placement_shelters.reset();
    frontend.placement_scope = 0;
    frontend.placement_scope_step = 0;
    frontend.placement_hint.clear();
}

void close_panel(Screen screen) {
    const auto before = active_screen();
    std::erase(frontend.screens, screen);
    panel(screen) = {};
    if (screen == Screen::dialog) frontend.dialog_visible = false;
    if (screen == Screen::pause) frontend.pause_ready_owner = 0;
    if (frontend.menu_navigation.screen == screen) frontend.menu_navigation = {};
    if (screen == Screen::keyboard) clear_keyboard();
    if (screen == Screen::personality) frontend.points = {};
    if (screen == Screen::plate) frontend.submit_ingredients = false;
    if (screen == Screen::main_menu) clear_main_menu_input();
    if (screen == Screen::credits) {
        frontend.credits_blocks.clear();
        frontend.queried_credits = false;
    }
    if (screen == Screen::map) {
        frontend.map_step = 0;
        frontend.map_keyboard_lot = -1;
    }
    if (screen == Screen::placement) clear_placement();
    if (before == screen) {
        frontend.ready = {};
        frontend.last_spoken.clear();
        if (active_screen()) queue_speech();
    }
}

void clear_panels() {
    frontend.screens.clear();
    frontend.panels = {};
    frontend.submit_ingredients = false;
    clear_main_menu_input();
    frontend.map_step = 0;
    frontend.map_keyboard_lot = -1;
    frontend.ready = {};
    frontend.suppress_harvest_count_until = {};
    frontend.last_spoken.clear();
    frontend.dialog_visible = false;
    frontend.pause_ready_owner = 0;
    frontend.menu_navigation = {};
    frontend.intro_playing = false;
    frontend.intro_announcement = false;
    frontend.message = {};
    frontend.tutorial = {};
    frontend.warning = {};
    frontend.notices.clear();
    frontend.credits_blocks.clear();
    frontend.queried_credits = false;
    frontend.points = {};
    clear_placement();
    clear_keyboard();
}

std::optional<unsigned> button_number(std::string_view tag) {
    if (tag.size() != 9 || !tag.starts_with("BUTTON_")) return {};
    const auto id = tag.substr(7);
    unsigned index = 0;
    const auto parsed = std::from_chars(id.data(), id.data() + id.size(), index, 16);
    if (parsed.ec != std::errc{} || parsed.ptr != id.data() + id.size() || index >= frontend.keys.buttons.size()) return {};
    return index;
}

const char *menu_key(unsigned button) {
    const auto screen = active_screen();
    if (!screen || screen == Screen::interaction || screen == Screen::main_menu) return nullptr;
    if (button == 1) return "Escape";
    if (screen == Screen::catalog || screen == Screen::map || screen == Screen::collections) {
        if (button == 0xb) return "Shift+Tab";
        if (button == 0xc) return "Tab";
    }
    return nullptr;
}

std::string clean(std::string_view text, bool render_keys = false) {
    std::string result;
    const bool tagged = text.find("<COLOR_") != std::string_view::npos;
    for (std::size_t i = 0; i < text.size(); ++i) {
        if (text[i] == '<') {
            const auto close = text.find('>', i + 1);
            if (close != std::string_view::npos) {
                const auto tag = text.substr(i + 1, close - i - 1);
                if (tag.starts_with("COLOR_") || tag.starts_with("FONT_") || tag.starts_with("BLINK_")) {
                    i = close;
                    continue;
                }
                if (const auto index = button_number(tag)) {
                    if (render_keys) {
                        if (const auto key = menu_key(*index)) result += key;
                        else result += locale::tr(std::string_view(frontend.keys.buttons[*index]));
                    } else result += text.substr(i, close - i + 1);
                    i = close;
                    continue;
                }
                if (tag == "MOVE_KEYS") {
                    if (render_keys) result += frontend.keys.movement;
                    else result += text.substr(i, close - i + 1);
                    i = close;
                    continue;
                }
            }
        }
        const auto letter = text[i] == '|' || text[i] == '\r' || text[i] == '\n' || text[i] == '\t' ||
            (tagged && text[i] == '_') ? ' ' : text[i];
        if (letter != ' ' || (!result.empty() && result.back() != ' ')) result += letter;
    }
    if (!result.empty() && result.back() == ' ') result.pop_back();
    return result;
}

std::string replace_button_tags(std::string_view text) {
    std::string result;
    auto start = std::size_t{0};
    while (true) {
        const auto tag = text.find("<BUTTON_", start);
        if (tag == std::string_view::npos) break;
        result += text.substr(start, tag - start);
        const auto end = text.find('>', tag + 1);
        if (end == std::string_view::npos) return result + std::string(text.substr(tag));
        if (const auto button = button_number(text.substr(tag + 1, end - tag - 1))) {
            const auto &key = frontend.keys.keycaps[*button];
            result += '[';
            if (const auto alias = menu_key(*button)) result += alias;
            else result += key.empty() ? locale::tr("Brak klawisza") : locale::tr(key);
            result += ']';
        } else {
            result += text.substr(tag, end - tag + 1);
        }
        start = end + 1;
    }
    result += text.substr(start);
    return result;
}

Address quick_data_label(Address tables, std::string_view table, std::string_view key) {
    const auto count = pal::load<unsigned>(tables + 8);
    if (count == 0 || count > 64 || !pal::in_ram(tables, 0x18 + 20 * count)) return 0;
    for (unsigned index = 0; index < count; ++index) {
        const auto entry = tables + 0x18 + index * 20;
        if (pal::symbol(pal::load<Address>(entry)) != table) continue;
        const auto values = pal::load<Address>(entry + 4);
        const auto keys = pal::load<Address>(entry + 8);
        const auto size = pal::load<unsigned>(entry + 12);
        if (size > 4096 || pal::load<unsigned>(entry + 16) != 4 ||
            !pal::in_ram(keys, size * 4) || !pal::in_ram(values, size * 4)) return 0;
        unsigned lo = 0, hi = size;
        while (lo < hi) {
            const auto middle = lo + (hi - lo) / 2;
            const auto candidate = pal::symbol(pal::load<Address>(keys + middle * 4));
            if (candidate == key) return pal::load<Address>(pal::load<Address>(values + middle * 4));
            if (candidate < key) lo = middle + 1;
            else hi = middle;
        }
        break;
    }
    return 0;
}

void update_localized_resources() {
    const auto tables = pal::load<Address>(pal::load<Address>(quick_data_locale) + 0x14);
    const auto language = locale::language();
    if (tables == frontend.localization_table && language == frontend.localization_language) return;
    frontend.localization_table = tables;
    frontend.localization_language = language;
    frontend.legacy_text.clear();
    frontend.ending_text = {};
    if (!tables) return;

    constexpr std::array save_messages{
        std::pair{"ps2_boot_nocard_body", "Brak pliku zapisu."},
        std::pair{"ps2_boot_nomemcards_body", "Brak pliku zapisu. Czy rozpocząć grę?"},
        std::pair{"ps2_boot_nospace_body", "Brak miejsca na zapis gry."},
        std::pair{"ps2_boot_nospace_bothcards_body", "Brak miejsca na zapis gry."},
        std::pair{"ps2_info_cardselect_memcard1", "Plik zapisów 1"},
        std::pair{"ps2_info_cardselect_memcard2", "Plik zapisów 2"},
        std::pair{"ps2_info_checkingdata_body", "Sprawdzam plik zapisów."},
        std::pair{"ps2_info_checkingmemcards_body", "Sprawdzam plik zapisów."},
        std::pair{"ps2_info_formatting_body", "Przygotowuję plik zapisów."},
        std::pair{"ps2_info_loadingdata_body", "Wczytuję zapis gry."},
        std::pair{"ps2_info_savingdata_body", "Zapisuję grę."},
        std::pair{"ps2_loadgame_cardselect_body", "Wybierz plik, z którego chcesz wczytać grę."},
        std::pair{"ps2_savegame_cardselect_body", "Wybierz plik, w którym chcesz zapisać grę."},
        std::pair{"ps2_ok_badformat_body", "Nie udało się przygotować pliku zapisów. Spróbuj ponownie."},
        std::pair{"ps2_ok_corrupt_body", "Brak poprawnego zapisu gry w tym pliku."},
        std::pair{"ps2_ok_damaged_body", "Brak poprawnego zapisu gry w tym pliku."},
        std::pair{"ps2_ok_goodformat_body", "Plik zapisów jest gotowy."},
        std::pair{"ps2_ok_loadfailed_body", "Nie udało się wczytać zapisu gry. Sprawdź plik i spróbuj ponownie."},
        std::pair{"ps2_ok_loadgame_memcardremoved_body", "Plik zapisów stał się niedostępny w trakcie wczytywania."},
        std::pair{"ps2_ok_nosavedgame_body", "W tym pliku nie ma zapisu gry."},
        std::pair{"ps2_ok_nospace_body", "Brak miejsca na zapis gry."},
        std::pair{"ps2_ok_savefailed_body", "Nie udało się zapisać gry. Sprawdź plik i spróbuj ponownie."},
        std::pair{"ps2_ok_savegame_memcardremoved_body", "Plik zapisów stał się niedostępny w trakcie zapisywania."},
        std::pair{"ps2_ok_wrongsavedgame_body", "Zapis gry w tym pliku jest uszkodzony."},
        std::pair{"ps2_yesno_cancelformat_body", "Anulować przygotowywanie pliku zapisów?"},
        std::pair{"ps2_yesno_format_body", "Plik zapisów wymaga przygotowania. Czy go przygotować?"},
        std::pair{"ps2_yesno_formaterase_body", "Przygotowanie pliku usunie jego zapisy. Czy kontynuować?"},
        std::pair{"ps2_yesno_loadgame_confirm_memcard_body", "Wczytać grę z tego pliku?"},
        std::pair{"ps2_yesno_loadgame_continue_nomem_body", "Brak pliku zapisu. Czy spróbować ponownie?"},
        std::pair{"ps2_yesno_nospace_continue_body", "Brak miejsca na zapis gry. Czy kontynuować bez zapisywania?"},
        std::pair{"ps2_yesno_overwrite_body", "Zastąpić poprzedni zapis gry?"},
        std::pair{"ps2_yesno_savegame_confirm_memcard_body", "Zapisać grę w tym pliku?"},
    };
    const auto add = [&](std::string_view table, std::string_view key, const char *source) {
        const auto original = clean(pal::label(quick_data_label(tables, table, key), 4096));
        if (original.empty()) return;
        frontend.legacy_text.push_back({original, source});
        for (const char slot : {'1', '2'}) {
            auto filled = original;
            for (auto marker = filled.find("<#>"); marker != std::string::npos; marker = filled.find("<#>"))
                filled.replace(marker, 3, 1, slot);
            if (filled != original) frontend.legacy_text.push_back({std::move(filled), source});
        }
    };
    for (const auto &[key, replacement] : save_messages) add("MemCardStrings", key, replacement);
    add("NewUIStrings", "press_start_ps2", "Naciśnij Escape, aby rozpocząć.");
    add("NewUIStrings", "press_start", "Naciśnij Escape, aby rozpocząć.");
    frontend.ending_text[0] = clean(pal::label(quick_data_label(tables, "NewUIStrings", "the_end_boat"), 4096));
    frontend.ending_text[1] = clean(pal::label(quick_data_label(tables, "NewUIStrings", "the_end_radio"), 4096));
}

const char *legacy_replacement(std::string_view text) {
    const auto match = std::find_if(frontend.legacy_text.begin(), frontend.legacy_text.end(),
        [&](const auto &candidate) { return candidate.original == text; });
    return match == frontend.legacy_text.end() ? nullptr : locale::tr(match->replacement);
}

void prepare_text_block(ps2::Cpu &cpu) {
    // The PAL formatter's frame leaves these slots unused. Keep the borrowed
    // input's allocation in this frame so a quick save can resume the call.
    const auto stack = cpu.r[29].w[0];
    if (!pal::in_ram(stack - 0x2000, 0x2140) || stack % 16) return;
    pal::store(stack + 0x6c, Address{0});
    pal::store(stack + 0x78, std::uint64_t{0});
    const auto source = cpu.r[22].w[0];
    if (source % 2 || !pal::in_ram(source, 2)) return;
    constexpr unsigned limit = 4096;
    // Keep the original spacing, control codes and markup so the game's
    // formatter still handles wrapping and painting all of its own text.
    std::wstring raw;
    for (unsigned index = 0; index < limit; ++index) {
        const auto ch = pal::load<wchar_t>(source + index * 2);
        if (!ch) break;
        raw += ch;
    }
    if (raw.empty() || raw.size() == limit) return;
    const auto utf8_size = WideCharToMultiByte(CP_UTF8, WC_ERR_INVALID_CHARS, raw.data(), static_cast<int>(raw.size()),
                                                nullptr, 0, nullptr, nullptr);
    if (!utf8_size) return;
    std::string input(utf8_size, '\0');
    WideCharToMultiByte(CP_UTF8, WC_ERR_INVALID_CHARS, raw.data(), static_cast<int>(raw.size()), input.data(), utf8_size, nullptr, nullptr);
    std::string replacement;
    {
        std::lock_guard lock(frontend.mutex);
        update_localized_resources();
        if (const auto pc_text = legacy_replacement(clean(input))) replacement = pc_text;
        else if (input.find("<BUTTON_") != std::string::npos) replacement = replace_button_tags(input);
        else return;
    }
    const int length = MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, replacement.c_str(), -1, nullptr, 0);
    if (length <= 0 || length > limit || replacement == input) return;
    const auto size = static_cast<Address>(length * sizeof(wchar_t));
    const std::array arguments{size};
    const auto pointer = ps2::call_from_probe(cpu, allocate_text, stack - 0x80, arguments);
    if (!pointer || !pal::in_ram(*pointer, size)) return;
    MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, replacement.c_str(), -1,
                        reinterpret_cast<wchar_t *>(ps2::g_ram + *pointer), length);
    pal::store(stack + 0x6c, *pointer);
    pal::store(stack + 0x78, std::uint64_t{0x6373777465787431} ^ (*pointer * 65536ULL) ^ stack);
    cpu.r[22].w[0] = *pointer;
    if (trace) std::fprintf(stderr, "[pc-text] %s\n", replacement.c_str());
}

void complete_text_block(ps2::Cpu &cpu) {
    const auto stack = cpu.r[29].w[0];
    const auto pointer = pal::load<Address>(stack + 0x6c);
    if (!pal::in_ram(pointer, 2) ||
        pal::load<std::uint64_t>(stack + 0x78) != (std::uint64_t{0x6373777465787431} ^ (pointer * 65536ULL) ^ stack)) return;
    const std::array arguments{pointer};
    pal::store(stack + 0x6c, Address{0});
    pal::store(stack + 0x78, std::uint64_t{0});
    ps2::call_from_probe(cpu, release_text, stack - 0x80, arguments);
}

void show_title_prompt(ps2::Cpu &cpu) {
    // The title function draws the text now, then returns. Its previous local
    // variables are no longer live when it passes the prompt to the font.
    const auto buffer = cpu.r[29].w[0] + 0x18;
    constexpr unsigned capacity = 42;
    if (!pal::in_ram(buffer, capacity * sizeof(wchar_t))) return;
    auto *output = reinterpret_cast<wchar_t *>(ps2::g_ram + buffer);
    const auto message = tr("Naciśnij Escape, aby rozpocząć.");
    if (!MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, message, -1, output, capacity))
        std::memcpy(output, L"[Esc]", sizeof L"[Esc]");
    cpu.r[6].w[0] = buffer;
    std::lock_guard lock(frontend.mutex);
    if (!frontend.title_visible) {
        frontend.title_visible = true;
        queue_speech();
    }
}

std::string keyboard_text(std::string_view text) {
    if (const auto replacement = legacy_replacement(clean(text))) return replacement;
    auto result = clean(text, true);
    if (result.starts_with("Sprawdzanie memory_card")) return "Sprawdzam plik zapisów.";
    if (result.starts_with("Formatowanie memory_card")) return "Przygotowuję plik zapisów.";
    if (result.starts_with("WCZYTYWANIE Wczytywanie danych z memory_card")) return "Wczytuję zapis gry.";
    if (result.starts_with("ZAPISYWANIE Zapisywanie danych na memory_card")) return "Zapisuję grę.";
    const auto replace = [&](std::string_view original, std::string_view replacement) {
        std::size_t offset = 0;
        while ((offset = result.find(original, offset)) != std::string::npos) {
            result.replace(offset, original.size(), replacement);
            offset += replacement.size();
        }
    };
    for (const auto slot : {"1", "2"}) {
        const auto hardware_slot = std::string("memory_card_(PS2) w gnieździe_MEMORY_CARD_") + slot;
        replace(std::string("z ") + hardware_slot, std::string("z pliku zapisów ") + slot);
        replace(std::string("na ") + hardware_slot, std::string("w pliku zapisów ") + slot);
        replace(hardware_slot, std::string("plik zapisów ") + slot);
        replace(std::string("Gniazdo MEMORY CARD ") + slot, std::string("Plik zapisów ") + slot);
    }
    return result;
}

std::string read_startup(bool focus_only) {
    if (frontend.language_focus) {
        auto name = locale::language_name(*frontend.language_focus);
        if (focus_only) return std::string(name);
        return keyboard_text(locale::format("Wybór języka. {0} Użyj <BUTTON_03>, aby zmienić język. <BUTTON_00> zatwierdza.", name));
    }
    if (frontend.title_visible) return tr("Ekran tytułowy. Escape otwiera menu główne.");
    return {};
}

const std::string &value(const Panel &state, std::string_view key) {
    static const std::string empty;
    const auto found = state.fields.find(key);
    return found == state.fields.end() ? empty : found->second;
}

std::optional<BuildMode> current_build_mode(const Panel &state) {
    if (state.owner < 0x48) return {};
    const auto target = state.owner - 0x48;
    if (pal::load<Address>(target + 0x84) != build_hud_vtable) return {};
    return static_cast<BuildMode>(pal::load<unsigned>(target + 0xb4));
}

void append(std::string &message, std::string_view part) {
    if (part.empty() || message == part) return;
    if (!message.empty()) {
        if (std::string_view(".?!").find(message.back()) == std::string_view::npos) message += '.';
        message += ' ';
    }
    message += part;
}

std::string indexed_value(const Panel &state, std::string_view key, int index, bool two_digits = false) {
    if (index < 0 || index > 99) return {};
    auto suffix = std::to_string(index);
    if (two_digits && index < 10) suffix.insert(suffix.begin(), '0');
    return value(state, std::string(key) + suffix);
}

std::optional<int> number(std::string_view text) {
    int result = 0;
    const auto end = text.data() + text.size();
    const auto parsed = std::from_chars(text.data(), end, result);
    if (parsed.ec != std::errc{} || parsed.ptr != end) return {};
    return result;
}

std::string recipe_condition(std::string text) {
    // The personal information panel reads these hundredths of a skill point from the Sim's Neighbor record.
    constexpr std::array skills{
        std::pair{"skill_cooking", 0x7eu}, std::pair{"skill_mechanical", 0x82u},
        std::pair{"skill_charisma", 0x80u}, std::pair{"skill_body", 0x8cu},
        std::pair{"skill_logic", 0x8eu}, std::pair{"skill_creativity", 0x88u}};
    const auto separator = text.rfind(':');
    if (separator == 0 || separator == std::string::npos) return text;
    const auto name_end = text.find_last_not_of(' ', separator - 1);
    const auto level_start = text.find_first_not_of(' ', separator + 1);
    if (name_end == std::string::npos || level_start == std::string::npos) return text;
    const auto name = std::string_view(text).substr(0, name_end + 1);
    const auto required = number(std::string_view(text).substr(level_start));
    if (!required) return text;
    const auto tables = pal::load<Address>(pal::load<Address>(quick_data_locale) + 0x14);
    const auto stock_name = [&](std::string_view key) {
        return pal::label(quick_data_label(tables, "PDAStrings", key));
    };
    if (*required == 2 && name == stock_name("req_axe"))
        return tr("Topór poziomu 2, na przykład metalowa siekiera");
    const auto skill = std::find_if(skills.begin(), skills.end(), [&](const auto &entry) {
        return stock_name(entry.first) == name;
    });
    if (skill == skills.end()) return text;
    const auto neighbor = pal::load<Address>(pal::load<Address>(selected_sim) + 0x590);
    if (!pal::in_ram(neighbor, 0x90)) return text;
    const auto points = pal::load<std::int16_t>(neighbor + skill->second);
    return std::string(name) + tr(". Masz poziom ") + std::to_string(points / 100) + tr(", potrzeba ") + std::to_string(*required);
}

std::string selection(Screen screen, const Panel &state) {
    switch (screen) {
        case Screen::dialog: return indexed_value(state, "G2D_sel", state.focus);
        case Screen::crew:
            if (state.editor_mode == 1 || state.editor_mode == 2) return value(state, "CAF_MemberName");
            return value(state, "CAF_Selection");
        case Screen::editor: {
            auto name = indexed_value(state, "CMU_button_", state.focus, true);
            if (state.editor_mode == 0 && state.focus == 0) {
                const auto &gender = value(state, "CMU_GenderLabel");
                if (!gender.empty()) name += ". " + gender;
            }
            const auto variants = indexed_value(state, "CMU_arrNum_", state.focus, true);
            const auto separator = variants.find('/');
            if (!name.empty() && separator != std::string::npos) {
                const auto variant = number(std::string_view(variants).substr(0, separator));
                const auto total = std::string_view(variants).substr(separator + 1);
                name += tr(". Wariant ") + variants.substr(0, separator) + tr(" z ") + variants.substr(separator + 1);
                if (state.editor_mode == 2 && state.focus == 0 && total == "5" && variant && *variant >= 1 && *variant <= 5) {
                    constexpr std::array shades{"jasny", "średnio jasny", "średnio ciemny", "ciemny", "bardzo jasny"};
                    name += tr(". Odcień ") + std::string(tr(shades[*variant - 1]));
                } else if (state.editor_mode == 2 && state.focus == 1 && total == "2" && variant) {
                    if (*variant == 1) name += tr(". Smuklejsza");
                    if (*variant == 2) name += tr(". Pełniejsza");
                }
            }
            if ((state.editor_mode == 3 || state.editor_mode == 4) && state.focus >= 0 && state.focus < 5) {
                if (const auto percent = state.morph_values[state.editor_mode - 3][state.focus])
                    name += tr(". Ustawienie ") + std::to_string(*percent) + tr(" procent");
            }
            return name;
        }
        case Screen::occupation: return value(state, "CHT_Name");
        case Screen::personality: return value(state, "CAS_cpr_signName");
        case Screen::keyboard: return value(state, "Tekst pola");
        case Screen::recipe:
            return state.grid_active && state.focus < 0 ? tr("Puste pole") : value(state, "KFT_PlanName");
        case Screen::placement: return value(state, "BBH_item");
        case Screen::catalog: return value(state, "CAT_ObjName");
        case Screen::plate: return indexed_value(state, "FCI_option_", std::max(0, state.focus), true);
        case Screen::goals: return value(state, "GOL_tabTitle");
        case Screen::pause: return value(state, "PAZ_TabName");
        case Screen::plans: return value(state, "BBS_item");
        case Screen::map: return value(state, "LSM_island_name");
        case Screen::options: return indexed_value(state, "M2M_item_text", state.focus);
        case Screen::preferences: return value(state, "O2T_TabName");
        case Screen::collections: return value(state, "COL_tabTitle");
        case Screen::interaction: return value(state, "IMU_title");
        case Screen::relations: return value(state, "R2L_FullName");
        case Screen::personal:
            if (state.focus == 2) return tr("Praca");
            if (state.focus == 3) return tr("Umiejętności");
            if (state.focus == 5) return tr("Osobowość");
            return {};
        case Screen::progress: return value(state, "PRG_title");
        case Screen::main_menu: {
            const std::array fallback{"Kontynuacja gry", "Autorzy gry", "Nowa gra"};
            if (state.focus < 0 || state.focus >= static_cast<int>(main_menu_labels.size())) return {};
            const auto &label = value(state, main_menu_labels[state.focus]);
            return label.empty() ? tr(fallback[state.focus]) : label;
        }
        case Screen::appearance: {
            if (state.focus < 0 || state.focus >= state.grid_count) return tr("Puste pole");
            auto name = tr("Wariant ") + std::to_string(state.focus + 1) + tr(" z ") + std::to_string(state.grid_count);
            const auto description = std::find_if(appearance_descriptions.begin(), appearance_descriptions.end(),
                [&](const auto &entry) { return entry.first == state.appearance_asset; });
            if (description != appearance_descriptions.end()) name += ". " + std::string(tr(description->second));
            return name;
        }
        case Screen::credits:
        case Screen::count: return {};
    }
    return {};
}

std::string placement_scope_label();
const Placement *live_placement_preview();

bool can_select_placement_shelter(std::optional<BuildMode> mode, const Placement *preview) {
    return mode != BuildMode::place_hut && (mode == BuildMode::place || preview) &&
        (!preview || pal::load<Address>(preview->manipulator + 0x68) != hut_manipulator_vtable);
}

std::string describe(Screen screen, bool focus_only) {
    const auto &state = panel(screen);
    std::string message;
    const auto add = [&](std::string_view key) { append(message, value(state, key)); };
    const auto focus = selection(screen, state);
    if (focus_only) {
        if (screen == Screen::main_menu || screen == Screen::pause) return focus;
        if (screen == Screen::plans)
            return !focus.empty() && state.available == false ? focus + ". " + tr("Niedostępne") : focus;
        if (screen == Screen::occupation && !focus.empty()) return tr("Zawód. ") + focus + ".";
        if (screen == Screen::crew && !focus.empty()) return tr("Załoga. ") + focus + ".";
        if (screen == Screen::appearance) return focus.empty() ? std::string{} : focus + ".";
        if (screen == Screen::dialog || screen == Screen::editor || screen == Screen::options) {
            if (focus.empty()) return {};
            return tr("Wybrano. ") + focus + "." +
                (screen == Screen::options && state.available == false ? tr(" Niedostępne.") : "");
        }
    }
    switch (screen) {
        case Screen::dialog:
            add("G2D_title_text");
            if (!frontend.ending_text[0].empty() && value(state, "G2D_body_text").starts_with(frontend.ending_text[0]))
                append(message, tr("Sim wypływa nocą na katamaranie. Później stoi na pokładzie statku. Po powrocie do domu przegląda dokumenty przy stole"));
            else if (!frontend.ending_text[1].empty() && value(state, "G2D_body_text").starts_with(frontend.ending_text[1]))
                append(message, tr("Statek płynie nocą, a Sim macha z wyspy. Po powrocie do domu przegląda dokumenty przy stole"));
            if (const auto &continued = value(state, "G2D_body2_text"); !continued.empty())
                append(message, value(state, "G2D_body_text") + " " + continued);
            else add("G2D_body_text");
            if (!focus.empty()) append(message, tr("Wybrano. ") + focus);
            for (const auto *key : {"G2D_sel0", "G2D_sel1", "G2D_sel2"}) {
                if (value(state, key) != focus) add(key);
            }
            break;
        case Screen::crew:
            if (state.editor_mode == 1 || state.editor_mode == 2) {
                append(message, state.editor_mode == 1 ? tr("Wybierz początkowego członka załogi") : tr("Wybierz członka załogi"));
                if (!focus.empty()) append(message, tr("Wybrano. ") + focus);
                append(message, tr("Zmień Sima klawiszami ") + frontend.keys.horizontal + tr(". <BUTTON_00> wybiera. Escape wraca"));
            } else {
                append(message, tr("Załoga"));
                append(message, focus);
            }
            break;
        case Screen::editor:
            if (focus.empty()) return {};
            add("CMU_title");
            append(message, tr("Wybrano. ") + focus);
            if (state.editor_mode == 0 && state.focus == 0)
                append(message, tr("Zmień płeć klawiszami ") + frontend.keys.horizontal + tr(". <BUTTON_00> zatwierdza"));
            break;
        case Screen::appearance:
            if (focus.empty()) return {};
            add(tr("Tytuł"));
            add("Kategoria");
            append(message, focus);
            append(message, tr("Użyj <BUTTON_03>, aby zmienić wariant. <BUTTON_00> wybiera. Escape wraca"));
            break;
        case Screen::occupation:
            add("CHT_Title");
            append(message, focus);
            add("CHT_Desc");
            break;
        case Screen::personality:
            add("CAS_ScreenTitle");
            if (!focus.empty()) append(message, tr("Znak zodiaku. ") + focus);
            for (std::size_t i = 0; i < personality_traits.size(); ++i) {
                if (!frontend.points[i].empty())
                    append(message, std::string(tr(personality_traits[i].label)) + " " + frontend.points[i]);
            }
            break;
        case Screen::keyboard:
            if (value(state, "Nazwa pola").empty()) add("K2Y_title");
            else add("Nazwa pola");
            append(message, focus.empty() ? tr("Puste pole") : focus);
            if (frontend.keyboard_overflow) append(message, tr("Osiągnięto limit znaków"));
            if (!focus_only) append(message, tr("Wpisz tekst. Enter zatwierdza pole, Backspace usuwa znak, Escape wraca"));
            break;
        case Screen::recipe:
            add("KFT_ScreenTitle");
            append(message, focus);
            if (state.grid_active && state.focus < 0) break;
            if (!focus_only) add("KFT_PlanDescription");
            for (const auto &[key, name] : state.fields) {
                constexpr std::string_view material = "KFT_ResourceName";
                constexpr std::string_view requirement = "KFT_PTSName";
                if (key.starts_with(requirement) && !name.empty()) {
                    const auto index = number(std::string_view(key).substr(requirement.size())).value_or(-1);
                    const bool missing = index >= 0 && static_cast<unsigned>(index) < state.missing_requirements.size() &&
                        state.missing_requirements[index] && name.find(tr(". Masz poziom ")) == std::string::npos;
                    append(message, missing ? tr("Brakuje. ") + name : name);
                }
                if (!key.starts_with(material) || name.empty()) continue;
                const auto &quantity = value(state, "KFT_ResourceValue" + key.substr(material.size()));
                const auto slash = quantity.find('/');
                if (slash == std::string::npos) append(message, quantity.empty() ? name : name + ". " + quantity);
                else append(message, name + tr(". Masz ") + quantity.substr(0, slash) + tr(", potrzeba ") + quantity.substr(slash + 1));
            }
            if (state.available) append(message, *state.available ? tr("Możesz zbudować") : tr("Wymagania budowy nie są spełnione"));
            break;
        case Screen::placement: {
            const auto mode = current_build_mode(state);
            if (!value(state, "BBH_mode").empty()) add("BBH_mode");
            else if (mode == BuildMode::grab) append(message, tr("Tryb chwytania"));
            else if (mode == BuildMode::place || mode == BuildMode::place_hut) append(message, tr("Tryb układania"));
            else append(message, tr("Tryb budowy"));
            append(message, focus.empty() ? frontend.placing_item : focus);
            if (!focus_only && frontend.placement_scope) {
                const auto scope = placement_scope_label();
                if (scope != frontend.placement_hint) append(message, scope);
            }
            append(message, frontend.placement_hint);
            const auto *where = live_placement_preview();
            if (where) {
                if (where->at_passage) append(message, tr("To pole jest w przejściu. Wybierz inne miejsce"));
                else if (where->outside_shelter) append(message, tr("Poza wybranym szałasem. Home szuka miejsca w środku"));
                else append(message, where->valid() ? tr("Można ustawić tutaj") : tr("Tu nie można ustawić"));
                if ((!focus_only || !frontend.placement_hint.empty()) && where->row >= 0 && where->column >= 0)
                    append(message, tr("Kolumna ") + std::to_string(where->column / 16 + 1) + tr(", rząd ") + std::to_string(where->row / 16 + 1));
            }
            if (!focus_only) {
                for (const auto *key : {"BBH_callout_X", "BBH_callout_Square", "BBH_callout_Circle", "BBH_callout_Triangle"}) add(key);
                if (mode == BuildMode::grab && !where)
                    append(message, frontend.keys.movement + tr(" przesuwają kursor. <BUTTON_00> chwyta przedmiot. Escape wraca"));
                else if (where || !frontend.placing_item.empty() || mode == BuildMode::place || mode == BuildMode::place_hut)
                    append(message, frontend.keys.movement + tr(" przesuwają kursor. Home szuka wolnego pola. <BUTTON_00> zatwierdza miejsce. Escape anuluje układanie"));
                if (can_select_placement_shelter(mode, where)) {
                    const std::string_view help = tr(" Page Up i Page Down wybierają szałas albo całą lokację.");
                    append(message, help.starts_with(' ') ? help.substr(1) : help);
                }
            }
            break;
        }
        case Screen::catalog:
            if (!focus.empty() && state.catalog_name_tab && state.catalog_item_tab &&
                state.catalog_name_tab != state.catalog_item_tab) {
                if (!focus_only) append(message, tr("Wyposażenie. Otwieram zakładkę"));
                break;
            }
            add("CAT_ScreenTitle");
            add("CAT_TabName");
            if (focus.empty() && !message.empty()) append(message, tr("Puste pole"));
            else append(message, focus);
            if (!focus.empty() && state.item_quantity > 0)
                append(message, tr("Liczba sztuk ") + std::to_string(state.item_quantity));
            add("CAT_ObjInfo1");
            add("CAT_ObjInfo2");
            if (!focus_only) {
                add("CAT_ObjDescription");
                add("CAT_XCallout");
                append(message, tr("Tab i Shift z Tab zmieniają zakładkę. Escape wraca"));
            }
            break;
        case Screen::plate:
            append(message, tr("Wybrane składniki"));
            if (state.focus == 4) append(message, tr("Wybrano. Gotowe"));
            else if (!focus.empty()) append(message, tr("Pole ") + std::to_string(std::max(0, state.focus) + 1) + ". " + focus);
            if (state.available) append(message, *state.available ? tr("Gotowe jest dostępne") : tr("Dodaj co najmniej jeden składnik"));
            if (!focus_only) {
                for (int i = 0; i < 4; ++i) {
                    if (i == state.focus) continue;
                    const auto item = indexed_value(state, "FCI_option_", i, true);
                    if (!item.empty()) append(message, tr("Pole ") + std::to_string(i + 1) + ". " + item);
                }
                append(message, tr("Spacja wybiera pole. <BUTTON_07> usuwa składnik. Enter rozpoczyna gotowanie"));
            }
            break;
        case Screen::goals:
            add("GOL_title");
            append(message, focus);
            add("GOL_pageNum");
            for (int i = 0; i < static_cast<int>(state.goal_progress.size()); ++i) {
                auto goal = indexed_value(state, "GOL_goalText", i);
                if (goal.empty()) continue;
                if (state.goal_progress[i] == 1) goal = tr("Ukończono. ") + goal;
                else if (state.goal_progress[i] == 0) goal = tr("Do zrobienia. ") + goal;
                append(message, goal);
            }
            if (!focus_only) {
                add("GOL_desc");
                append(message, tr("Przewijaj strony klawiszami ") + frontend.keys.horizontal);
            }
            break;
        case Screen::pause:
            if (focus.empty()) return {};
            append(message, tr("Pauza"));
            append(message, focus);
            if (!focus_only) {
                add("PAZ_sim_name");
                append(message, tr("Zmień rząd klawiszami ") + frontend.keys.vertical);
            }
            break;
        case Screen::plans:
            add("BBS_title");
            append(message, focus);
            if (!focus.empty() && state.available == false) append(message, tr("Niedostępne"));
            break;
        case Screen::map:
            if (focus.empty()) return {};
            append(message, tr("Mapa wyspy"));
            append(message, focus);
            add("LSM_travel_time");
            if (!focus_only) append(message, tr("Page Up i Page Down wybierają miejsce. Tab i Shift z Tab zmieniają wyspę. <BUTTON_00> zatwierdza podróż. Escape wraca"));
            break;
        case Screen::options:
            add("M2M_body_text");
            if (!focus.empty()) {
                append(message, tr("Wybrano. ") + focus);
                if (state.available == false) append(message, tr("Niedostępne"));
            }
            for (int i = 0; i < 8; ++i) {
                if (i != state.focus) append(message, indexed_value(state, "M2M_item_text", i));
            }
            break;
        case Screen::preferences:
            if (focus.empty()) return {};
            if (focus_only && state.focus >= 0) return state.preference_values[state.focus];
            add("O2T_TitleText");
            append(message, focus);
            for (const auto &setting : state.preference_values) append(message, setting);
            break;
        case Screen::collections:
            if (focus.empty()) return {};
            add("COL_title");
            append(message, focus);
            if (state.collection_count >= 0)
                append(message, tr("Zebrano ") + std::to_string(state.collection_count) + tr(" z ") + std::to_string(collection_size));
            if (!focus_only) {
                if (state.collection_count == collection_size) add("COL_desc");
                append(message, tr("Tab i Shift z Tab zmieniają zakładkę. Escape wraca do pauzy"));
            }
            break;
        case Screen::interaction: {
            const auto focused = std::max(0, state.focus);
            append(message, focus);
            append(message, indexed_value(state, "IMU_", focused, true));
            if (const auto count = number(value(state, "IMU_count")); count && *count > 0)
                append(message, tr("Liczba ") + std::to_string(*count));
            if (!focus_only) {
                for (int index = 0; index < 8; ++index) {
                    if (index != focused) append(message, indexed_value(state, "IMU_", index, true));
                }
                add("IMU_MoreText");
            }
            break;
        }
        case Screen::relations:
            append(message, tr("Związki"));
            append(message, focus);
            add("R2L_RelationshipLevel");
            add("R2L_RelationshipValue");
            if (!focus_only || focus.empty() || value(state, "R2L_RelationshipValue").empty()) add("R2L_Description");
            break;
        case Screen::personal:
            append(message, focus);
            if (state.focus == 2) {
                add("CSP_JobName");
                add("CSP_JobTime");
                if (!focus_only) add("CSP_JobDescription");
            } else if (state.focus == 3) {
                for (int i = 0; i < 7; ++i) {
                    const auto skill = indexed_value(state, "CSP_SkillName", i);
                    const auto level = indexed_value(state, "CSP_SkillValueText", i);
                    if (!skill.empty() && !level.empty()) append(message, skill + " " + level);
                }
            } else if (state.focus == 5) {
                add("CSP_ZodiacSignName");
                for (std::size_t i = 0; i < personality_traits.size(); ++i)
                    append(message, std::string(tr(personality_traits[i].label)) + " " + std::to_string(state.trait_points[i]));
            }
            break;
        case Screen::progress:
            append(message, focus.empty() ? tr("Postępy") : focus);
            add("PRG_aspiration_title");
            add("PRG_aspiration_value");
            add("PRG_overall_title");
            add("PRG_overall_value");
            if (!focus_only) {
                for (int i = 0; i < 13; ++i) {
                    const auto stat = indexed_value(state, "PRG_Stat", i);
                    const auto count = indexed_value(state, "PRG_StatVal", i);
                    if (!stat.empty() && !count.empty()) append(message, stat + " " + count);
                }
            }
            break;
        case Screen::main_menu:
            append(message, tr("Menu główne"));
            if (!focus.empty()) append(message, tr("Wybrano. ") + focus);
            break;
        case Screen::credits: {
            append(message, tr("Napisy końcowe"));
            if (!focus_only && state.focus >= 0 && static_cast<std::size_t>(state.focus) < frontend.credits_blocks.size()) {
                append(message, tr("Część ") + std::to_string(state.focus + 1) + tr(" z ") +
                                std::to_string(frontend.credits_blocks.size()));
                append(message, frontend.credits_blocks[state.focus]);
            }
            append(message, tr("F6 czyta tekst. Page Up i Page Down przewijają części. Escape zamyka napisy"));
            break;
        }
        case Screen::count: break;
    }
    return message;
}

struct NoticeField {
    std::string_view name;
    Notice Frontend::*notice;
    std::string Notice::*field;
};

const NoticeField *notice_field(std::string_view name) {
    static constexpr std::array fields{
        NoticeField{"MDI_title", &Frontend::message, &Notice::title},
        NoticeField{"MDI_body", &Frontend::message, &Notice::body},
        NoticeField{"HUD_modeless_dialog_title", &Frontend::tutorial, &Notice::title},
        NoticeField{"HUD_modeless_dialog_text", &Frontend::tutorial, &Notice::body},
        NoticeField{"HUD_modeless_continue_text", &Frontend::tutorial, &Notice::continuation},
        NoticeField{"HUD_warning_text", &Frontend::warning, &Notice::body},
    };
    const auto field = std::find_if(fields.begin(), fields.end(), [&](const auto &entry) { return entry.name == name; });
    return field == fields.end() ? nullptr : &*field;
}

std::string describe_notice(const Notice &notice) {
    if (notice.body.empty()) return {};
    std::string text;
    if (notice.title != notice.body) append(text, notice.title);
    append(text, notice.body);
    if (notice.continuation != notice.body) append(text, notice.continuation);
    return text;
}

void queue_notice(Notice &notice) {
    if (!std::exchange(notice.changed, false)) return;
    auto text = describe_notice(notice);
    if (text.empty() || text == notice.announced) return;
    notice.announced = text;
    frontend.notices.push_back(std::move(text));
}

void hide_notice(Notice &notice) {
    queue_notice(notice);
    notice = {};
}

void update_notice(const NoticeField &binding, std::string text) {
    auto &notice = frontend.*binding.notice;
    auto &field = notice.*binding.field;
    if (text == field) return;
    if (binding.field == &Notice::body) {
        queue_notice(notice);
        if (text.empty()) notice.announced.clear();
    }
    field = std::move(text);
    if (binding.field != &Notice::title) notice.changed = true;
}

void localized(Address owner, const std::string &key, std::string text) {
    if (key.starts_with("MMU_button_")) frontend.title_visible = false;
    if (key.starts_with("G2D_") || key.starts_with("M2M_")) {
        update_localized_resources();
        if (const auto replacement = legacy_replacement(text)) text = replacement;
    }
    if (key == "IMU_count" && Clock::now() < frontend.suppress_harvest_count_until) return;
    if (key.starts_with("MMU_") && !key.starts_with("MMU_button_")) return;
    if (key.starts_with("O2T_") && key != "O2T_TitleText" && key != "O2T_TabName") return;
    if (key.starts_with("COL_") && key != "COL_title" && key != "COL_tabTitle" && key != "COL_desc") return;
    const auto prefix = std::find_if(prefixes.begin(), prefixes.end(), [&](auto p) { return key.starts_with(p); });
    if (prefix == prefixes.end() || !owner) return;
    const auto screen = static_cast<Screen>(prefix - prefixes.begin());
    if (screen == Screen::personality && key != "CAS_ScreenTitle" && !key.starts_with("CAS_cpr_")) return;
    auto &state = panel(screen);
    const bool new_owner = state.owner != owner;
    if (new_owner) {
        state = {};
        state.owner = owner;
        state.awaiting_show = screen == Screen::plate || (screen == Screen::catalog && owner >= 0x48 &&
            pal::load<Address>(owner - 0x48 + 0x84) == ingredients_vtable) ||
            (screen == Screen::plans && owner >= 0x48 &&
             pal::load<Address>(owner - 0x48 + 0x84) == plan_categories_vtable);
    }
    if (key == "CMU_title" && !value(state, key).empty() && value(state, key) != text) {
        std::erase_if(state.fields, [](const auto &field) {
            return field.first.starts_with("CMU_button_") || field.first.starts_with("CMU_arrNum_");
        });
        state.focus = -1;
        state.editor_mode = -1;
    }
    if (key == "IMU_title" && !text.empty() && value(state, key) != text) state.fields.clear();
    if (key == "O2T_TabName" && value(state, key) != text) {
        state.preference_values = {};
        state.focus = -1;
        state.announce_details = true;
        state.preference_cursor = 0;
        state.preference_cursor_checked = false;
    }
    if (key == "COL_tabTitle" && value(state, key) != text) state.collection_count = -1;
    if (key == "BBH_mode" && current_build_mode(state) == BuildMode::grab && value(state, key) != text)
        clear_placement();
    bool catalog_tab_changed = false;
    if (screen == Screen::catalog && owner >= 0x48 && (key == "CAT_TabName" || key == "CAT_ObjName")) {
        const auto target = owner - 0x48;
        const auto offset = pal::load<Address>(target + 0x84) == ingredients_vtable ? 0x1cb8 : 0x154;
        const auto tab = pal::load<unsigned>(target + offset);
        auto &previous = key == "CAT_TabName" ? state.catalog_name_tab : state.catalog_item_tab;
        catalog_tab_changed = previous != tab;
        previous = tab;
    }
    const bool had_screen = std::find(frontend.screens.begin(), frontend.screens.end(), screen) != frontend.screens.end();
    const bool changed = value(state, key) != text || catalog_tab_changed;
    if (text.empty()) {
        if (changed) {
            state.fields.erase(key);
            if (active_screen() == screen) queue_speech();
        }
        return;
    }
    state.fields.insert_or_assign(key, std::move(text));
    // The ingredient picker preloads both panels. Plans is already visible during its entrance.
    if (state.awaiting_show && screen != Screen::plans) return;
    if (!had_screen) frontend.screens.push_back(screen);
    if (state.awaiting_show) return;
    if (screen == Screen::pause) {
        if (!had_screen || new_owner) {
            frontend.pause_shown_frame = ps2::frame_count();
            state.announce_details = true;
        }
        if (active_screen() == screen && key == "PAZ_TabName" && (changed || !had_screen)) {
            frontend.last_spoken.clear();
            queue_speech(std::chrono::milliseconds(0));
        }
        return;
    }
    if ((screen == Screen::dialog || screen == Screen::options) && (new_owner || !had_screen ||
         key == "G2D_body_text" || key == "M2M_body_text") && changed) state.announce_details = true;
    if (active_screen() == screen && (changed || !had_screen)) queue_speech();
}

void native_callback(const std::string &name, Address caller) {
    if (name == "mmuHide") {
        clear_main_menu_input();
        if (active_screen() == Screen::main_menu) {
            frontend.last_spoken.clear();
            frontend.ready = {};
        }
        std::erase(frontend.screens, Screen::main_menu);
    }
    else if (name == "mmuShow") {
        frontend.title_visible = false;
        if (panel(Screen::main_menu).owner &&
            std::find(frontend.screens.begin(), frontend.screens.end(), Screen::main_menu) == frontend.screens.end()) {
            frontend.screens.push_back(Screen::main_menu);
            frontend.last_spoken.clear();
            queue_speech(std::chrono::milliseconds(0));
        }
    } else if (name == "cafHide") close_panel(Screen::crew);
    else if (name == "cmuHide") close_panel(Screen::editor);
    else if (name == "catHide") {
        const auto &catalog = panel(Screen::catalog);
        // The inventory hides itself as the game switches to the placement controller.
        if (caller == catalog_placement_caller)
            frontend.placing_item = value(catalog, "CAT_ObjName");
        close_panel(Screen::catalog);
    }
    else if (name == "kftHide") close_panel(Screen::recipe);
    else if (name == "fciHide") close_panel(Screen::plate);
    else if (name == "hudResetWarning") hide_notice(frontend.warning);
    else if (name == "hudHide" || name == "HUD_hideImmediate") {
        hide_notice(frontend.warning);
        hide_notice(frontend.tutorial);
    }
}

void set_focus(Screen screen, Address owner, int index, int mode = -1) {
    auto &state = panel(screen);
    if (state.owner && owner != state.owner) return;
    if (screen == Screen::plate && !state.owner) state.awaiting_show = true;
    state.owner = owner;
    if (screen == Screen::main_menu && (index == main_menu_continue_row || index == main_menu_new_row))
        state.main_menu_left_row = index;
    if (index == state.focus && mode == state.editor_mode) return;
    state.focus = index;
    state.editor_mode = mode;
    if (active_screen() == screen) {
        frontend.last_spoken.clear();
        if (screen == Screen::main_menu || screen == Screen::dialog || screen == Screen::options || screen == Screen::plans)
            queue_speech(std::chrono::milliseconds(0));
        else queue_speech();
    }
}

void read_plan_category(Address target, unsigned index, bool opening, std::optional<bool> available) {
    if (pal::load<Address>(target + 0x84) != plan_categories_vtable) return;
    if (index >= plan_category_count) return;
    const auto entry = plan_category_table + index * 24;
    const auto key = pal::symbol(pal::load<Address>(entry + 4));
    const auto tables = pal::load<Address>(pal::load<Address>(quick_data_locale) + 0x14);
    auto name = clean(pal::label(quick_data_label(tables, "PDAStrings", key)));
    if (name.empty()) return;

    const auto owner = target + 0x48;
    const auto &state = panel(Screen::plans);
    const bool entering = opening || state.owner != owner || state.focus < 0;
    if (entering) {
        auto title = clean(pal::label(quick_data_label(tables, "PDAStrings", "header_plans_and_ideas")));
        localized(owner, "BBS_title", std::move(title));
    }
    localized(owner, "BBS_item", std::move(name));
    auto &plans = panel(Screen::plans);
    plans.awaiting_show = false;
    if ((plans.available == false) != (available == false) && active_screen() == Screen::plans) {
        frontend.last_spoken.clear();
        queue_speech(std::chrono::milliseconds(0));
    }
    plans.available = available;
    set_focus(Screen::plans, owner, static_cast<int>(index));
    if (entering && active_screen() == Screen::plans) {
        panel(Screen::plans).announce_details = true;
        frontend.last_spoken.clear();
        queue_speech(std::chrono::milliseconds(0));
    }
    if (opening) {
        plans.plan_clip.reset();
        plans.plan_tile = 0;
    }
}

void update_editor_gender(Address target) {
    localized(target + 0x48, "CMU_GenderLabel",
              pal::load<unsigned>(target + 0xc4) & (1u << 16) ? tr("Mężczyzna") : tr("Kobieta"));
}

void update_crew_picker(Address target) {
    if (pal::load<Address>(target + 0x84) != crew_vtable) return;
    const auto owner = target + 0x48;
    const auto mode = pal::load<int>(target + 0x104);
    auto &state = panel(Screen::crew);
    if (mode != 1 && mode != 2) {
        if (state.owner == owner && (state.editor_mode == 1 || state.editor_mode == 2)) {
            state.fields.erase("CAF_MemberName");
            set_focus(Screen::crew, owner, -1);
        }
        return;
    }
    const auto limit = std::clamp(pal::load<int>(crew_size_limit), 0, 6);
    const auto index = pal::load<int>(target + 0xcc);
    if (index < 0 || index >= limit) return;
    const auto entries = pal::load<Address>(target + 0xc4);
    if (!pal::in_ram(entries, limit * 4)) return;
    const auto selected = pal::load<Address>(entries + 4 * index);
    if (pal::load<Address>(selected + 4) != crew_member_vtable) return;
    const auto person = pal::load<Address>(selected + 8);
    if (!pal::in_ram(person, 0x80)) return;
    auto name = pal::label(person, 32);
    const auto surname = pal::label(person + 0x40, 32);
    if (!surname.empty()) name += (name.empty() ? "" : " ") + surname;
    if (name.empty()) return;
    int count = 0;
    int number = 0;
    for (int i = 0; i < limit; ++i) {
        if (pal::load<Address>(entries + 4 * i)) ++count;
        if (i == index) number = count;
    }
    const bool entering = state.owner != owner || state.editor_mode != mode;
    localized(owner, "CAF_MemberName", name + ". " + std::to_string(number) + tr(" z ") + std::to_string(count));
    set_focus(Screen::crew, owner, index, mode);
    if (entering) state.announce_details = true;
}

void grid_focus(Screen screen, int index, int count) {
    auto &state = panel(screen);
    if (state.grid_active && state.focus == index && state.grid_count == count) return;
    state.grid_active = true;
    state.focus = index;
    state.grid_count = count;
    if (screen == Screen::recipe) {
        state.available.reset();
        state.missing_requirements = {};
    }
    if (active_screen() == screen) queue_speech();
}

void update_appearance_grid(Address target, std::string_view key, std::string_view parameter) {
    if (pal::load<Address>(target + 0x84) != character_grid_vtable) return;
    auto &state = panel(Screen::appearance);
    const auto owner = target + 0x48;
    if (key == "CGR_ShadMax") {
        const auto cells = number(parameter);
        if (!cells || *cells < 1 || *cells > 64) return;
        if (state.owner != owner) {
            close_panel(Screen::appearance);
            state.owner = owner;
            const auto &editor = panel(Screen::editor);
            state.fields.emplace(tr("Tytuł"), value(editor, "CMU_title"));
            state.fields.emplace("Kategoria", selection(Screen::editor, editor));
            frontend.screens.push_back(Screen::appearance);
            state.announce_details = true;
        }
        state.grid_count = pal::load<int>(target + 0x98);
    } else if (state.owner != owner) {
        return;
    } else if (key == "CGR_Hi") {
        const auto index = number(parameter);
        if (!index) return;
        // The focus is a catalog index. The thumbnail slots shift while the grid scrolls.
        state.focus = *index;
        state.appearance_asset = 0;
        if (*index >= 0 && *index < state.grid_count) {
            const auto records = pal::load<Address>(target + 0xe8);
            if (records) state.appearance_asset = pal::load<std::uint32_t>(records + static_cast<Address>(*index) * 8);
        }
    } else {
        return;
    }
    if (active_screen() == Screen::appearance) queue_speech();
}

void update_morph_value(Address target, Address key_address, float value) {
    auto &editor = panel(Screen::editor);
    const auto mode = pal::load<int>(target + 0x40c);
    if (editor.owner != target + 0x48 || (mode != 3 && mode != 4) || !std::isfinite(value)) return;
    const auto key = pal::symbol(key_address);
    if (key.size() != 15 || (!key.starts_with("CMU_iniMorph_") && !key.starts_with("CMU_morphVal_"))) return;
    const auto index = number(std::string_view(key).substr(13));
    if (!index || *index < 0 || *index >= (mode == 3 ? 3 : 5)) return;
    const auto percent = static_cast<int>(std::lround(std::clamp(value, 0.0f, 1.0f) * 100));
    auto &current = editor.morph_values[mode - 3][*index];
    if (current == percent) return;
    current = percent;
    if (active_screen() == Screen::editor && editor.focus == *index) queue_speech();
}

Address selected_recipe_record(Address target) {
    const auto index = static_cast<unsigned>(pal::load<int>(target + 0xe8));
    const auto first = pal::load<Address>(target + 0xec);
    const auto end = pal::load<Address>(target + 0xf0);
    if (end <= first || index >= (end - first) / 4 || !pal::in_ram(first, end - first)) return 0;
    const auto record = pal::load<Address>(first + index * 4);
    return pal::in_ram(record, 0x20) ? record : 0;
}

void set_recipe_availability(bool available, Address record) {
    auto &recipe = panel(Screen::recipe);
    // KFTTarget's selected record has three station, tool or skill requirements.
    std::array<bool, 3> missing{};
    for (unsigned i = 0; i < missing.size(); ++i) {
        const auto requirement = pal::load<Address>(record + 0x14 + i * 4);
        missing[i] = pal::in_ram(requirement, 0xc) && pal::load<int>(requirement + 8) == 0;
    }
    if (recipe.available == available && recipe.missing_requirements == missing) return;
    recipe.available = available;
    recipe.missing_requirements = missing;
    if (active_screen() == Screen::recipe) queue_speech();
}

void read_recipe_availability(ps2::Cpu &cpu) {
    if (ps2::probe_call_pending()) return;
    Address target = 0;
    {
        std::lock_guard lock(frontend.mutex);
        const auto &recipe = panel(Screen::recipe);
        if (active_screen() != Screen::recipe || recipe.available || recipe.owner < 0x48 ||
            selection(Screen::recipe, recipe).empty() || (recipe.grid_active && recipe.focus < 0)) return;
        target = recipe.owner - 0x48;
    }
    if (pal::load<Address>(target + 0x84) != crafting_vtable) return;
    const auto record = selected_recipe_record(target);
    const auto stack = cpu.r[29].w[0];
    if (!record || !pal::in_ram(stack - 0x2000, 0x2000) || stack % 16) return;
    // The first highlight can be visible before Flash asks for the build button state.
    const std::array args{target, record};
    const auto available = ps2::call_from_probe(cpu, crafting_requirements_met, stack - 0x80, args);
    if (!available) return;
    std::lock_guard lock(frontend.mutex);
    if (panel(Screen::recipe).owner == target + 0x48 && selected_recipe_record(target) == record)
        set_recipe_availability(*available != 0, record);
}

void select_personal_tab(Address target, int tab) {
    std::optional<Screen> selected;
    Address child = 0;
    switch (tab) {
        case 1: selected = Screen::relations; child = pal::load<Address>(target + 0x90); break;
        case 2: case 3: case 5: selected = Screen::personal; child = pal::load<Address>(target + 0x94); break;
        case 6: selected = Screen::progress; child = pal::load<Address>(target + 0x98); break;
    }
    for (const auto screen : {Screen::relations, Screen::personal, Screen::progress}) {
        if (screen != selected && panel(screen).owner) close_panel(screen);
    }
    if (!selected || !child) return;
    auto &state = panel(*selected);
    const auto owner = child + 0x48;
    if (state.owner != owner) {
        state = {};
        state.owner = owner;
    } else if (state.focus == tab && active_screen() == selected) return;
    // Flash can publish the labels before the game reports the selected tab.
    state.focus = tab;
    if (tab == 5) {
        for (unsigned i = 0; i < state.trait_points.size(); ++i)
            state.trait_points[i] = pal::load<int>(child + 0xbc + 4 * i);
    }
    std::erase(frontend.screens, *selected);
    frontend.screens.push_back(*selected);
    queue_speech();
}

void update_goal_progress(Address owner) {
    if (owner < 0x48) return;
    const auto target = owner - 0x48;
    if (pal::load<Address>(target + 0x84) != goals_vtable) return;
    const auto tab = pal::load<unsigned>(target + 0xa0);
    if (tab >= 8) return;
    const auto book = pal::load<Address>(target + 0xa4 + tab * 4);
    const auto page = pal::load<unsigned>(book + 0x48);
    if (!book || page >= 3) return;
    auto &progress = panel(Screen::goals).goal_progress;
    for (std::size_t i = 0; i < progress.size(); ++i)
        progress[i] = pal::load<int>(book + 0xc + page * 0x14 + static_cast<Address>(i * 4));
}

void update_plate(Address target) {
    if (pal::load<Address>(target + 0x84) != ingredients_vtable) return;
    const auto owner = target + 0x48;
    set_focus(Screen::plate, owner, std::clamp(pal::load<int>(target + 0x1cc0), 0, 4));
    auto &plate = panel(Screen::plate);
    if (plate.owner != owner) return;
    bool ready = false;
    for (unsigned i = 0; i < 4; ++i) ready |= pal::load<Address>(target + 0x1ca8 + i * 4) != 0;
    if (plate.available != ready) {
        plate.available = ready;
        if (active_screen() == Screen::plate) queue_speech();
    }
}

void ingredients_screen_shown(Screen screen, Address owner) {
    auto &state = panel(screen);
    if (state.owner && state.owner != owner) return;
    state.owner = owner;
    state.awaiting_show = false;
    if (std::find(frontend.screens.begin(), frontend.screens.end(), screen) == frontend.screens.end())
        frontend.screens.push_back(screen);
    if (active_screen() == screen) queue_speech();
}

void update_catalog_quantity(Address owner) {
    if (owner < 0x48) return;
    auto &state = panel(Screen::catalog);
    if (state.owner != owner) return;
    const auto target = owner - 0x48;
    int quantity = -1;
    if (pal::load<Address>(target + 0x84) == ingredients_vtable) {
        const auto tab = pal::load<unsigned>(target + 0x1cb8);
        const auto index = pal::load<unsigned>(target + 0x1cbc);
        if (tab < 9 && index < 48) {
            const auto list = target + 0x15c + tab * 0x308;
            if (index < pal::load<unsigned>(list + 0x300)) quantity = pal::load<int>(list + 16 * index + 0xc);
        }
    } else {
        const auto index = pal::load<unsigned>(target + 0x150);
        const auto tab = pal::load<unsigned>(target + 0x154);
        if (tab == state.counts_tab && index < state.item_counts.size()) quantity = state.item_counts[index];
    }
    if (state.item_quantity == quantity) return;
    state.item_quantity = quantity;
    if (active_screen() == Screen::catalog) queue_speech();
}

void update_map_cursor(Address target, Address cursor) {
    if (pal::load<Address>(target + 0x84) != map_vtable || cursor != target + 0x19c) return;
    if (!panel(Screen::map).owner) {
        panel(Screen::map).owner = target + 0x48;
        frontend.screens.push_back(Screen::map);
    }
    if (active_screen() != Screen::map || panel(Screen::map).owner != target + 0x48) return;
    if (std::abs(pal::load<float>(target + 0x1a8)) > 0.01f || std::abs(pal::load<float>(target + 0x1ac)) > 0.01f)
        frontend.map_keyboard_lot = -1;
    if (!frontend.map_step && frontend.map_keyboard_lot < 0) return;
    const auto island = pal::load<unsigned>(target + 0x140);
    constexpr std::array boundaries{0, 6, 16, 27};
    if (island >= boundaries.size() - 1) return;
    std::vector<int> lots;
    for (int i = boundaries[island]; i < boundaries[island + 1]; ++i) {
        const auto entry = pal::load<Address>(target + 0x8c + 4 * i);
        if (pal::load<int>(entry) != 0 && pal::load<int>(entry + 4) == 0 && pal::load<int>(entry + 0x14) != 6)
            lots.push_back(i);
    }
    const auto steps = std::exchange(frontend.map_step, 0);
    if (lots.empty()) return;
    const auto previous = frontend.map_keyboard_lot >= 0 ? frontend.map_keyboard_lot : pal::load<int>(target + 0x120);
    const auto current = std::find(lots.begin(), lots.end(), previous);
    if (!steps && current == lots.end()) {
        frontend.map_keyboard_lot = -1;
        return;
    }
    const auto size = static_cast<int>(lots.size());
    const int first = current == lots.end() ? (steps > 0 ? -1 : 0) : static_cast<int>(current - lots.begin());
    const auto next = lots[(first + steps % size + size * 2) % size];
    frontend.map_keyboard_lot = next;
    const Address rectangle = map_lot_rectangles + 16 * next;
    const auto x = (pal::load<int>(rectangle) + pal::load<int>(rectangle + 8)) / 2 + pal::load<int>(target + 0x12c);
    const auto y = (pal::load<int>(rectangle + 4) + pal::load<int>(rectangle + 12)) / 2 + pal::load<int>(target + 0x130);
    pal::store(cursor, std::array{static_cast<float>(x), static_cast<float>(y)});
    if (steps) {
        if (trace) std::fprintf(stderr, "[ui] map step %d from %d to %d at %d,%d\n", steps, previous, next, x, y);
        frontend.last_spoken.clear();
        queue_speech();
    }
}

void set_trait(std::size_t index, std::string points) {
    if (points.empty() || frontend.points[index] == points) return;
    frontend.points[index] = std::move(points);
    if (active_screen() == Screen::personality) queue_speech();
}

std::string stored_text(Address field) {
    const auto bstring = pal::load<Address>(field);
    return pal::load<int>(bstring + 4) > 0 ? clean(pal::label(pal::load<Address>(bstring), 4096)) : std::string{};
}

void update_options(Address target) {
    if (pal::load<Address>(target + 0x84) != options_vtable || pal::load<int>(target + 0x1a0) != 2) return;
    const auto owner = target + 0x48;
    const auto entries = std::clamp(pal::load<int>(target + 0x1b8), 0, 8);
    const auto index = pal::load<int>(target + 0x1bc);
    if (index < 0 || index >= entries) return;
    auto &options = panel(Screen::options);
    if (options.owner != owner || options.fields.empty()) {
        localized(owner, "M2M_body_text", stored_text(target + 0x14c));
        for (int entry = 0; entry < entries; ++entry)
            localized(owner, "M2M_item_text" + std::to_string(entry), stored_text(target + 0x150 + entry * 4));
    }
    set_focus(Screen::options, owner, index);
    options.available = pal::load<int>(target + 0x170 + index * 4) != 0;
}

Address flash_member(Address properties, std::string_view name) {
    const auto count = pal::load<Address>(properties);
    const auto entries = pal::load<Address>(properties + 4);
    if (!count || count > 512 || !pal::in_ram(entries, count * 8)) return 0;
    for (Address entry = entries; entry < entries + count * 8; entry += 8) {
        const auto key = pal::load<Address>(entry);
        if (key && pal::load<std::uint16_t>(key + 2) == name.size() && pal::symbol(key + 8) == name)
            return entry + 4;
    }
    return 0;
}

Address find_plan_clip() {
    Address found = 0;
    for (Address address = 0x10010; address < ps2::kRamSize - 4; address += 4) {
        if (pal::load<Address>(address) != flash_clip_vtable) continue;
        const auto properties = pal::load<Address>(address - 8);
        if (!flash_member(properties, "bArr") || !flash_member(properties, "idObj") ||
            !flash_member(properties, "setupLayout") || !flash_member(properties, "updTxt")) continue;
        if (found && found != properties) return 0;
        found = properties;
    }
    return found;
}

Address flash_array_element(Address array, unsigned index) {
    if (pal::load<Address>(array + 8) != flash_array_vtable) return 0;
    const auto count = pal::load<unsigned>(array + 0x2c);
    const auto entries = pal::load<Address>(array + 0x24);
    if (count > plan_category_count || index >= count || !pal::in_ram(entries, count * 4)) return 0;
    return pal::load<Address>(entries + index * 4);
}

void read_plan_cursor() {
    std::lock_guard lock(frontend.mutex);
    auto &plans = panel(Screen::plans);
    if (active_screen() != Screen::plans || plans.awaiting_show || plans.owner < 0x48) return;
    const auto target = plans.owner - 0x48;
    if (pal::load<Address>(target + 0x84) != plan_categories_vtable) return;
    if (!plans.plan_clip) plans.plan_clip = find_plan_clip();
    const auto properties = *plans.plan_clip;
    if (!properties) return;

    const auto row = pal::load<Address>(flash_member(properties, "SEL_ROW"));
    const auto column = pal::load<Address>(flash_member(properties, "SEL_COL"));
    if (pal::load<Address>(row + 8) != flash_integer_vtable ||
        pal::load<Address>(column + 8) != flash_integer_vtable) return;
    const auto rows = pal::load<Address>(flash_member(properties, "bArr"));
    const auto selected_row = flash_array_element(rows, pal::load<unsigned>(row + 0xc));
    const auto tile = flash_array_element(selected_row, pal::load<unsigned>(column + 0xc));
    if (!tile || tile == plans.plan_tile) return;

    // The visible selection can move to a disabled tile without BBS_Hilite.
    // Read the ID and availability from the highlighted character instance.
    const auto character = pal::load<Address>(tile + 0x4c);
    if (pal::load<Address>(tile + 8) != flash_tile_vtable || !pal::in_ram(character, 0x10)) return;
    const auto tile_properties = pal::load<Address>(character + 0xc);
    const auto id = pal::load<Address>(flash_member(tile_properties, "ID"));
    const auto enabled = pal::load<Address>(flash_member(tile_properties, "ENABLED"));
    if (pal::load<Address>(id + 8) != flash_string_vtable ||
        pal::load<Address>(enabled + 8) != flash_boolean_vtable) return;
    const auto position = pal::symbol(pal::load<Address>(id + 0xc) + 8);
    if (position.size() != 4 || position[1] != '_' || (position[0] != '0' && position[0] != '1')) return;
    const auto item = number(std::string_view(position).substr(2));
    const unsigned offset = position[0] == '0' ? 0 : first_plan_section_count;
    const unsigned count = offset ? plan_category_count - offset : first_plan_section_count;
    if (!item || *item < 0 || static_cast<unsigned>(*item) >= count) return;
    plans.plan_tile = tile;
    read_plan_category(target, offset + *item, false, pal::load<unsigned>(enabled + 0xc) != 0);
}

Address find_preferences_cursor() {
    Address cursor = 0;
    // The settings clip keeps the actual controller focus in its Flash navList object.
    // Locate the live properties once while the native Options screen is active.
    for (Address address = 0x10010; address < ps2::kRamSize - 4; address += 4) {
        if (pal::load<Address>(address) != flash_clip_vtable) continue;
        const auto properties = pal::load<Address>(address - 8);
        const auto navigation = pal::load<Address>(flash_member(properties, "navList"));
        if (pal::load<Address>(navigation + 8) != flash_object_vtable || !flash_member(properties, "settingsSave")) continue;
        const auto member = flash_member(navigation + 0xc, "mySelectedIndex");
        if (!member) continue;
        if (cursor && cursor != member) return 0;
        cursor = member;
    }
    return cursor;
}

void read_game_preferences() {
    std::lock_guard lock(frontend.mutex);
    auto &state = panel(Screen::preferences);
    if (!state.owner) return;
    if (pal::load<unsigned>(current_ui_mode) != preferences_mode) {
        if (pal::load<unsigned>(requested_ui_mode) != preferences_mode) close_panel(Screen::preferences);
        return;
    }
    const auto target = state.owner - 0x48;
    const auto preferences = pal::load<Address>(game_preferences);
    if (pal::load<Address>(target + 0x84) != preferences_vtable || !pal::in_ram(preferences, 0x2e)) return;

    std::array<std::string, 4> values;
    int focus = -1;
    const auto tab = pal::load<int>(target + 0x8c);
    if (tab == 0) {
        // The native volume sliders each store a level from zero to ten.
        constexpr std::array labels{"Głośność muzyki", "Efekty dźwiękowe", "Głos", "Tło"};
        constexpr std::array offsets{0x21u, 0x20u, 0x2cu, 0x2du};
        for (unsigned i = 0; i < labels.size(); ++i) {
            const auto volume = pal::load<std::uint8_t>(preferences + offsets[i]);
            if (volume <= 10) values[i] = std::string(tr(labels[i])) + ". " + std::to_string(volume * 10) + tr(" procent.");
        }
        if (!state.preference_cursor_checked) {
            state.preference_cursor = find_preferences_cursor();
            state.preference_cursor_checked = true;
        }
        const auto row = pal::load<Address>(state.preference_cursor);
        if (pal::load<Address>(row + 8) == flash_integer_vtable) {
            const auto index = pal::load<unsigned>(row + 12);
            if (index < values.size()) focus = static_cast<int>(index);
        }
    } else if (tab == 2) {
        constexpr std::array labels{"Odwrócenie kamery w sterowaniu bezpośrednim", "Odwrócenie kamery w trybie klasycznym",
                                    "Autonomia w sterowaniu bezpośrednim", "Autonomia w trybie klasycznym"};
        constexpr std::array offsets{0x28u, 0x1cu, 0x00u, 0x04u};
        for (unsigned i = 0; i < labels.size(); ++i) {
            values[i] = std::string(tr(labels[i])) + (pal::load<Address>(preferences + offsets[i]) ? tr(". Włączona.") : tr(". Wyłączona."));
        }
    }
    const bool changed_values = values != state.preference_values;
    if (focus < 0 && changed_values && !state.preference_values.front().empty()) {
        const auto changed = std::mismatch(values.begin(), values.end(), state.preference_values.begin());
        if (changed.first != values.end()) focus = static_cast<int>(changed.first - values.begin());
    }
    if (!changed_values && (focus < 0 || focus == state.focus)) return;
    state.focus = focus;
    state.preference_values = std::move(values);
    if (active_screen() == Screen::preferences) queue_speech();
}

void read_collection_count(ps2::Cpu &cpu) {
    if (ps2::probe_call_pending()) return;
    Address owner;
    int tab;
    {
        std::lock_guard lock(frontend.mutex);
        if (active_screen() != Screen::collections) return;
        const auto &collection = panel(Screen::collections);
        if (collection.owner < 0x48 || collection.collection_count >= 0 || value(collection, "COL_tabTitle").empty()) return;
        owner = collection.owner;
        tab = pal::load<int>(owner - 0x48 + 0x90);
    }
    const auto actor = pal::load<Address>(selected_sim);
    const auto stack = cpu.r[29].w[0];
    if ((tab != 0 && tab != 1) || !actor || !pal::load<Address>(actor + 0x590) ||
        !pal::in_ram(stack - 0x2000, 0x2000) || stack % 16) return;
    const auto collection = ps2::call_from_probe(cpu, current_collection, stack - 0x80, {});
    if (!collection || !*collection) return;
    const std::array args{*collection};
    const auto count = ps2::call_from_probe(cpu, tab == 0 ? hieroglyph_count : treasure_map_count, stack - 0x80, args);
    if (!count || *count > collection_size) return;
    std::lock_guard lock(frontend.mutex);
    auto &state = panel(Screen::collections);
    if (state.owner == owner && active_screen() == Screen::collections) {
        state.collection_count = static_cast<int>(*count);
        queue_speech();
    }
}

bool is_placement_manipulator(Address table) {
    return table == place_manipulator_vtable || table == grab_manipulator_vtable || table == hut_manipulator_vtable;
}

void record(Address pc, Address caller, std::string name, std::string text);

const world::PlacementShelter *selected_placement_shelter() {
    if (!frontend.placement_scope || !frontend.placement_shelters) return nullptr;
    return &(*frontend.placement_shelters)[frontend.placement_scope - 1];
}

std::string placement_scope_label() {
    const auto *shelter = selected_placement_shelter();
    if (!shelter) return tr("Miejsce ustawienia. Cała lokacja.");
    std::string label = tr("Wnętrze szałasu");
    label += " " + std::to_string(frontend.placement_scope) + tr(" z ") +
        std::to_string(frontend.placement_shelters->size());
    append(label, tr("Kolumna ") + std::to_string(shelter->anchor.column + 1) +
        tr(", rząd ") + std::to_string(shelter->anchor.row + 1));
    return label;
}

bool outside_placement_shelter(Address object, int row, int column) {
    const auto *shelter = selected_placement_shelter();
    return shelter && !world::placement_within_shelter(object, row, column, *shelter);
}

void select_placement_scope(ps2::Cpu &cpu, Address manipulator, Address object) {
    if (!frontend.placement_scope_step) return;
    if (!frontend.placement_shelters) frontend.placement_shelters = world::placement_shelters(cpu, object);
    const int count = static_cast<int>(frontend.placement_shelters->size());
    const int scopes = count + 1;
    const int current = static_cast<int>(frontend.placement_scope);
    frontend.placement_scope = ((current + frontend.placement_scope_step) % scopes + scopes) % scopes;
    frontend.placement_scope_step = 0;
    frontend.placement_hint = count ? placement_scope_label() : tr("W tej lokacji nie ma gotowych szałasów.");
    if (auto &preview = frontend.placement; preview && preview->manipulator == manipulator && preview->object == object) {
        preview->outside_shelter = outside_placement_shelter(object, preview->row, preview->column);
        if (preview->valid()) frontend.placement_search.reset();
    }
    queue_speech();
}

const Placement *live_placement_preview() {
    const auto &where = frontend.placement;
    return where && pal::load<Address>(where->manipulator + 0x190) == where->object ? &*where : nullptr;
}

void search_placement(ps2::Cpu &cpu, Address manipulator) {
    if (active_screen() != Screen::placement) return;
    const auto object = pal::load<Address>(manipulator + 0x190);
    if (frontend.placement && frontend.placement->manipulator == manipulator && frontend.placement->object != object)
        frontend.placement.reset();
    const auto table = pal::load<Address>(manipulator + 0x68);
    if (!object || !is_placement_manipulator(table)) return;
    const bool hut = table == hut_manipulator_vtable;
    if (hut) {
        if (frontend.placement_scope) frontend.placement_hint.clear();
        frontend.placement_scope = 0;
        frontend.placement_scope_step = 0;
    }
    if (!frontend.placement_search && !frontend.placement_scope_step) return;
    // The native update pins the cursor for a few frames after a grab or rotation.
    if (pal::load<int>(manipulator + 0x1d4)) return;
    select_placement_scope(cpu, manipulator, object);
    if (!frontend.placement_search || (cpu.pc & ps2::kUnwind)) return;
    auto &search = *frontend.placement_search;
    const auto *shelter = selected_placement_shelter();
    if (!search.manipulator) {
        const auto lot = pal::load<Address>(loaded_lot);
        // The build controller checks these dimensions before constructing a signed-byte CTilePt.
        const auto columns = std::min(pal::load<int>(lot + 0x14), 129);
        const auto rows = std::min(pal::load<int>(lot + 0x10), 129);
        if (rows <= 2 || columns <= 2) return;
        search.manipulator = manipulator;
        search.object = object;
        search.origin = pal::load<std::array<float, 2>>(manipulator + 8);
        const auto actor = pal::load<Address>(selected_sim);
        const std::array<float, 2> player{pal::load<int>(actor + 0xc8) / 16.0f,
                                          pal::load<int>(actor + 0xc4) / 16.0f};
        if (!std::isfinite(search.origin[0]) || !std::isfinite(search.origin[1])) search.origin = player;
        auto reference = player;
        if (const auto &preview = frontend.placement; preview && preview->manipulator == manipulator &&
            preview->object == object && preview->row >= 16 && preview->row < (rows - 1) * 16 &&
            preview->column >= 16 && preview->column < (columns - 1) * 16) {
            reference = {preview->column / 16.0f, preview->row / 16.0f};
            search.origin = reference;
        }
        if (shelter) {
            search.tiles.reserve(shelter->cells.size());
            for (const auto &cell : shelter->cells) {
                if (cell.row < rows - 1 && cell.column < columns - 1)
                    search.tiles.push_back({cell.column, cell.row});
            }
        } else {
            search.tiles.reserve((rows - 2) * (columns - 2));
            for (int row = 1; row < rows - 1; ++row) {
                for (int column = 1; column < columns - 1; ++column)
                    search.tiles.push_back({column, row});
            }
        }
        const auto distance_squared = [](const auto &tile, const auto &point) {
            const float dx = tile[0] - point[0];
            const float dy = tile[1] - point[1];
            return dx * dx + dy * dy;
        };
        const auto rank = [&](const auto &tile) {
            const float cursor_distance = distance_squared(tile, reference);
            const float player_distance = distance_squared(tile, player);
            const float distance = std::min(cursor_distance, 16.0f + player_distance);
            if (shelter || std::min(cursor_distance, player_distance) <= 16.0f)
                return std::pair{0, distance};
            // Sample the rest of the lot before filling the gaps if both starting areas are obstructed.
            const bool sample = tile[0] % 4 == 0 && tile[1] % 4 == 0;
            return std::pair{sample ? 1 : 2, distance};
        };
        std::stable_sort(search.tiles.begin(), search.tiles.end(), [&](const auto &a, const auto &b) {
            return rank(a) < rank(b);
        });
    }
    if (search.manipulator != manipulator || search.object != object) {
        frontend.placement_search.reset();
        return;
    }
    const auto set_cursor = [&](std::array<float, 2> position) {
        pal::store(manipulator + 8, position);
        // The update already loaded Y and checked whether the cursor moved before reaching this probe.
        cpu.f[1] = std::bit_cast<std::uint32_t>(position[1]);
        cpu.r[21].d[0] = 1;
    };
    if (search.attempts && search.next < search.tiles.size()) {
        const auto &tile = search.tiles[search.next];
        const auto row = pal::load<int>(manipulator + 0x1dc);
        const auto column = pal::load<int>(manipulator + 0x1e0);
        const bool attempted = hut ? search.hut_candidate_applied : row == tile[1] * 16 && column == tile[0] * 16;
        // An unchanged native tile can skip the preview callback entirely.
        if (attempted || search.attempts >= 3) {
            ++search.next;
            search.attempts = 0;
            search.hut_candidate_applied = false;
        }
    }
    if (search.next < search.tiles.size()) {
        const auto &tile = search.tiles[search.next];
        ++search.attempts;
        set_cursor({static_cast<float>(tile[0]), static_cast<float>(tile[1])});
        return;
    }
    set_cursor(search.origin);
    frontend.placement_search.reset();
    frontend.placement_hint = tr(shelter ? "Gra nie znalazła wolnego miejsca w wybranym szałasie" :
                                          "Gra nie znalazła wolnego pola w tej lokacji");
    queue_speech();
}

PlacementSearch *active_hut_placement_search(Address manipulator) {
    auto &search = frontend.placement_search;
    if (active_screen() != Screen::placement || !search || search->manipulator != manipulator || !search->attempts ||
        search->next >= search->tiles.size() ||
        pal::load<Address>(manipulator + 0x68) != hut_manipulator_vtable ||
        pal::load<Address>(manipulator + 0x190) != search->object) return nullptr;
    return &*search;
}

void store_hut_tile(Address tile, const std::array<int, 2> &candidate) {
    pal::store(tile, std::array{static_cast<std::int8_t>(candidate[1]), static_cast<std::int8_t>(candidate[0])});
}

void apply_hut_placement_candidate(ps2::Cpu &cpu, Address manipulator, Address tile) {
    auto *search = active_hut_placement_search(manipulator);
    if (!search) return;
    // The full hut checks a second, coarse tile derived from the preview object, which can remain at its last position.
    store_hut_tile(tile, search->tiles[search->next]);
    cpu.r[2].d[0] = 0;  // Run the stock hut check even if it thought the tile was unchanged.
    search->hut_candidate_applied = true;
}

void check_hut_placement_candidates(ps2::Cpu &cpu, Address manipulator, Address tile, Address facing) {
    auto *search = active_hut_placement_search(manipulator);
    const Address stack = cpu.r[29].w[0];
    if (!search || !search->hut_candidate_applied || !pal::in_ram(stack - 0x2000, 0x2000) || stack % 16 ||
        ps2::probe_call_pending()) return;
    const std::array args{pal::load<Address>(manipulator + 0x238), pal::load<Address>(manipulator + 0x234), tile, facing};
    if (!args[0] || !args[1]) return;
    // The game has already lifted the hut ghost. Use its checks without applying every rejected position.
    constexpr std::size_t checks_per_update = 16;
    const auto end = std::min(search->next + checks_per_update, search->tiles.size());
    for (;;) {
        const auto &candidate = search->tiles[search->next];
        store_hut_tile(tile, candidate);
        const auto bounds = ps2::call_from_probe(cpu, hut_in_bounds, stack - 0x80, args);
        if (!bounds) return;
        if (*bounds) {
            const auto valid = ps2::call_from_probe(cpu, hut_location_valid, stack - 0x80, args);
            if (!valid || *valid) return;  // The original preview applies and verifies this candidate.
        }
        if (search->next + 1 == end) return;
        ++search->next;
    }
}

bool align_hut_placement_cursor(const ps2::Cpu &cpu, Address manipulator, int row, int column) {
    const auto *search = active_hut_placement_search(manipulator);
    if (!search || search->tiles[search->next] != std::array{column, row}) return true;
    // The normal hut update subtracts its recipe's center offset from the world cursor.
    const int cursor_row = row + static_cast<int>(cpu.r[23].w[0]);
    const int cursor_column = column + static_cast<int>(cpu.r[30].w[0]);
    const auto lot = pal::load<Address>(loaded_lot);
    const int rows = std::min(pal::load<int>(lot + 0x10), 129);
    const int columns = std::min(pal::load<int>(lot + 0x14), 129);
    if (rows <= 2 || columns <= 2 || cursor_row <= 0 || cursor_row >= rows - 1 ||
        cursor_column <= 0 || cursor_column >= columns - 1)
        return false;
    pal::store(manipulator + 8, std::array{static_cast<float>(cursor_column), static_cast<float>(cursor_row)});
    pal::store(manipulator + 0x1dc, std::array{cursor_row * 16, cursor_column * 16});
    return true;
}

void update_placement_preview(Address manipulator, Address object, int row, int column, bool stock_valid) {
    const bool blocked = world::placement_overlaps_passage(object, row, column);
    const Placement preview{stock_valid, row, column, blocked, outside_placement_shelter(object, row, column), manipulator, object};
    if (const auto &search = frontend.placement_search; search && search->manipulator == manipulator &&
        search->object == object && search->attempts && search->next < search->tiles.size() && preview.valid() &&
        search->tiles[search->next] == std::array{preview.column / 16, preview.row / 16}) {
        frontend.placement_search.reset();
        frontend.placement_hint = tr("Znaleziono wolne pole");
        queue_speech();
    }
    if (!frontend.placement || frontend.placement->valid() != preview.valid() ||
        frontend.placement->at_passage != preview.at_passage || frontend.placement->outside_shelter != preview.outside_shelter) {
        record(placement_preview, manipulator, "Placement", preview.valid() ? "valid" : "blocked");
        if (active_screen() == Screen::placement && !frontend.placement_search) queue_speech();
    }
    frontend.placement = preview;
}

bool block_native_placement(Address object, int row, int column) {
    if (!object || active_screen() != Screen::placement) return false;
    if (frontend.placement_scope_step || frontend.placement_search) {
        frontend.placement_hint = tr("Szukam wolnego pola.");
    } else if (world::placement_overlaps_passage(object, row, column)) {
        frontend.placement_hint = tr("To pole jest w przejściu. Wybierz inne miejsce");
    } else if (outside_placement_shelter(object, row, column)) {
        frontend.placement_hint = tr("Poza wybranym szałasem. Home szuka miejsca w środku");
    } else {
        return false;
    }
    frontend.last_spoken.clear();
    queue_speech();
    return true;
}

// An already open dialog may keep its text in the game state across a quick load.
void restore_dialog() {
    const auto target = pal::load<Address>(dialog_target);
    if (!target || pal::load<Address>(target + 0x84) != dialog_vtable || pal::load<int>(target + 0x14c) != 3) return;
    const auto owner = target + 0x48;
    std::lock_guard lock(frontend.mutex);
    frontend.dialog_visible = true;
    if (panel(Screen::dialog).owner == owner && !panel(Screen::dialog).fields.empty()) return;
    constexpr std::array fields{
        std::pair{"G2D_title_text", 0x120u}, std::pair{"G2D_body_text", 0x11cu},
        std::pair{"G2D_body2_text", 0x194u}, std::pair{"G2D_sel0", 0x124u},
        std::pair{"G2D_sel1", 0x128u}, std::pair{"G2D_sel2", 0x12cu}};
    for (const auto &[key, offset] : fields) localized(owner, key, stored_text(target + offset));
    set_focus(Screen::dialog, owner, pal::load<int>(target + 0xb4));
}

void update_menu_navigation(ps2::Cpu &cpu) {
    const auto stack = cpu.r[29].w[0];
    if (ps2::probe_call_pending() || !pal::in_ram(stack - 0x2000, 0x2000) || stack % 16) return;
    Address target, callback;
    std::array<Address, 3> args;
    Screen screen;
    MenuKey key;
    {
        std::lock_guard lock(frontend.mutex);
        auto &navigation = frontend.menu_navigation;
        if (navigation.keys.empty()) return;
        screen = navigation.screen;
        const auto owner = navigation.owner;
        target = owner - 0x48;
        if (active_screen() != screen || panel(screen).owner != owner) {
            navigation = {};
            return;
        }
        // A quick load can restore the clip after its initial tab was queried.
        if (screen == Screen::pause && frontend.pause_ready_owner != owner &&
            ps2::frame_count() - frontend.pause_shown_frame < pause_opening_frames) return;
        if (screen == Screen::plans && panel(screen).awaiting_show) return;
        key = navigation.keys.front();
        navigation.keys.pop_front();
        const auto index = static_cast<unsigned>(key);
        if (screen == Screen::pause || screen == Screen::plans) {
            const auto vtable = screen == Screen::pause ? pause_vtable : plan_categories_vtable;
            if (pal::load<Address>(target + 0x84) != vtable) {
                navigation = {};
                return;
            }
            // The stock Flash input manager handles the layout and availability of cells.
            callback = apt_send_input;
            args = {apt_menu_keys[index], 0, 2};
        } else {
            const bool dialog = screen == Screen::dialog;
            const bool live = dialog ?
                pal::load<Address>(dialog_target) == target && pal::load<Address>(target + 0x84) == dialog_vtable &&
                    pal::load<int>(target + 0x14c) == 3 && pal::load<unsigned>(target + 0xa8) - 1 < 3 :
                pal::load<Address>(target + 0x84) == options_vtable && pal::load<int>(target + 0x1a0) == 2 &&
                    pal::load<unsigned>(target + 0x1b8) - 1 < 8;
            if (!live) {
                navigation = {};
                return;
            }
            callback = dialog ? dialog_input : options_input;
            args = {target, (dialog ? dialog_keys : options_keys)[index], 0};
        }
    }
    const auto result = ps2::call_from_probe(cpu, callback, stack - 0x80, args);
    if (result && screen == Screen::options && key != MenuKey::confirm) {
        std::lock_guard lock(frontend.mutex);
        if (active_screen() == screen && panel(screen).owner == target + 0x48) update_options(target);
    }
}

void update_main_menu(ps2::Cpu &cpu) {
    const auto stack = cpu.r[29].w[0];
    if (ps2::probe_call_pending() || !pal::in_ram(stack - 0x2000, 0x2000) || stack % 16) return;
    Address target = 0;
    int next_row = -1;
    {
        std::lock_guard lock(frontend.mutex);
        if (frontend.main_menu_steps.empty()) return;
        const auto &state = panel(Screen::main_menu);
        if (active_screen() != Screen::main_menu || state.owner < 0x48 ||
            pal::load<Address>(state.owner - 0x48 + 0x84) != main_menu_vtable) {
            clear_main_menu_input();
            return;
        }
        target = state.owner - 0x48;
        const auto current = std::find(main_menu_order.begin(), main_menu_order.end(), state.focus);
        if (current == main_menu_order.end()) {
            clear_main_menu_input();
            return;
        }
        const int direction = frontend.main_menu_steps.front();
        frontend.main_menu_steps.pop_front();
        frontend.main_menu_stepping = true;
        if (direction == 0) {
            int row = main_menu_credits_row;
            if (state.focus == main_menu_credits_row) {
                row = state.main_menu_left_row;
                if (value(state, main_menu_labels[row]).empty())
                    row = row == main_menu_continue_row ? main_menu_new_row : main_menu_continue_row;
            }
            if (!value(state, main_menu_labels[row]).empty()) next_row = row;
        } else {
            const auto count = static_cast<int>(main_menu_order.size());
            int index = static_cast<int>(current - main_menu_order.begin());
            for (int remaining = count - 1; remaining > 0; --remaining) {
                index = (index + direction + count) % count;
                const int row = main_menu_order[index];
                if (!value(state, main_menu_labels[row]).empty()) {
                    next_row = row;
                    break;
                }
            }
        }
    }
    bool selected = next_row < 0;
    if (next_row >= 0) {
        // mmuSel sets the Flash menu's row used by Confirm and also emits MMU_Highlight.
        const auto method = stack - 0x30;
        const auto first = stack - 0x28;
        const auto row = stack - 0x24;
        const auto argv = stack - 0x20;
        pal::store(method, "mmuSel");
        pal::store(first, "0");
        pal::store(row, std::array{static_cast<char>('0' + next_row), '\0'});
        pal::store(argv, std::array{first, row});
        const std::array args{method, Address{0}, Address{0}, Address{2}, argv};
        selected = ps2::call_from_probe(cpu, call_flash_handler, stack - 0x80, args).has_value() &&
                   pal::load<int>(target + 0x9c) == next_row;
    }
    std::lock_guard lock(frontend.mutex);
    frontend.main_menu_stepping = false;
    if (!selected || active_screen() != Screen::main_menu || panel(Screen::main_menu).owner != target + 0x48) {
        clear_main_menu_input();
        return;
    }
    if (frontend.main_menu_steps.empty() && frontend.main_menu_confirm) {
        ps2::queue_pad_tap(*frontend.main_menu_confirm, false);
        frontend.main_menu_confirm.reset();
    }
}

void read_credits(ps2::Cpu &cpu) {
    const auto stack = cpu.r[29].w[0];
    if (ps2::probe_call_pending() || !pal::in_ram(stack - 0x2000, 0x2000) || stack % 16) return;
    {
        std::lock_guard lock(frontend.mutex);
        if (active_screen() != Screen::credits || std::exchange(frontend.queried_credits, true)) return;
    }
    // Read the same localized blocks the game's credits scroller loads as it advances.
    std::vector<std::string> blocks;
    for (int index = 0; index < credit_block_count; ++index) {
        const auto scratch = stack - 0x20;
        std::array<char, 16> key{};
        std::snprintf(key.data(), key.size(), "creditsblock%d", index);
        pal::store(scratch, key);
        const std::array args{credits_text_table, scratch, Address{0}};
        const auto found = ps2::call_from_probe(cpu, find_localized_text, stack - 0x80, args);
        if (!found) return;
        auto block = clean(pal::label(pal::load<Address>(*found), 0x1501));
        if (!block.empty()) blocks.push_back(std::move(block));
    }
    if (blocks.empty()) return;
    std::lock_guard lock(frontend.mutex);
    if (active_screen() == Screen::credits) {
        auto &state = panel(Screen::credits);
        state.focus = std::clamp(state.focus, 0, static_cast<int>(blocks.size()) - 1);
        frontend.credits_blocks = std::move(blocks);
    }
}

void submit_ingredients(ps2::Cpu &cpu) {
    if (ps2::probe_call_pending()) return;
    Address target = 0;
    {
        std::lock_guard lock(frontend.mutex);
        if (!std::exchange(frontend.submit_ingredients, false) || active_screen() != Screen::plate) return;
        const auto &plate = panel(Screen::plate);
        if (plate.awaiting_show || !plate.available.value_or(false) || plate.owner < 0x48) return;
        target = plate.owner - 0x48;
    }
    const auto stack = cpu.r[29].w[0];
    if (pal::load<Address>(target + 0x84) != ingredients_vtable || !pal::load<Address>(target) ||
        !pal::in_ram(stack - 0x2000, 0x2000) || stack % 16) return;
    const std::array args{target, plate_choice_key, plate_done_parameter};
    ps2::call_from_probe(cpu, ingredients_input, stack - 0x80, args);
}

void finish_cooking_catalog_close(ps2::Cpu &cpu) {
    constexpr unsigned cooking_mode = 27;
    if (ps2::probe_call_pending() || pal::load<unsigned>(current_ui_mode) != direct_control_mode ||
        pal::load<unsigned>(previous_ui_mode) != cooking_mode) return;

    const auto manager = pal::load<Address>(screen_manager);
    constexpr Address catalog_id = 71;
    constexpr Address plate_id = 77;
    constexpr Address removing = 3;
    constexpr Address slots_offset = 0x88;
    constexpr unsigned slot_count = 23;
    if (!pal::in_ram(manager, slots_offset + slot_count * 16)) return;

    bool catalog_removing = false;
    for (unsigned i = 0; i < slot_count; ++i) {
        const auto slot = manager + slots_offset + i * 16;
        const auto screen = pal::load<Address>(slot);
        if (screen == plate_id) return;
        if (screen == catalog_id) catalog_removing = pal::load<Address>(slot + 4) == removing;
    }
    if (!catalog_removing) return;

    // The ingredient catalog is already hidden when the cooking target is destroyed.
    // A missing unload callback leaves CAT in the registry and blocks the next menu.
    const auto stack = cpu.r[29].w[0];
    if (!pal::in_ram(stack - 0x2000, 0x2000) || stack % 16) return;
    const std::array args{manager, screen_unloaded_key, catalog_screen_key};
    ps2::call_from_probe(cpu, screen_unloaded, stack - 0x80, args);
}

void retry_hud_pause(ps2::Cpu &cpu) {
    if (ps2::probe_call_pending()) return;
    {
        std::lock_guard lock(frontend.mutex);
        if (!frontend.pause_request) return;
        const auto screen = active_screen();
        if ((screen && screen != Screen::interaction) ||
            pal::load<unsigned>(requested_ui_mode) != direct_control_mode ||
            pal::load<unsigned>(current_ui_mode) != direct_control_mode) {
            frontend.pause_request.reset();
            return;
        }
        const auto elapsed = Clock::now() - *frontend.pause_request;
        if (elapsed < std::chrono::milliseconds(180)) return;
        frontend.pause_request.reset();
        if (elapsed > std::chrono::seconds(1)) return;
    }

    // Start normally reaches the HUD through Flash. If the renderer dropped the
    // event, pass it to the same HUD callback, including the game's pause guards.
    const auto target = pal::load<Address>(hud_target);
    const auto stack = cpu.r[29].w[0];
    if (!pal::load<Address>(selected_sim) || pal::load<Address>(target + 0x84) != hud_vtable ||
        !pal::load<Address>(target) || !pal::in_ram(stack - 0x2000, 0x2000) || stack % 16) return;
    const std::array args{target, hud_pause_key, Address{0}};
    ps2::call_from_probe(cpu, hud_input, stack - 0x80, args);
}

// Update the current K2YTarget field before the original frontend reads it for drawing.
// The game owns the buffer, its length limit and the callbacks that accept or cancel a field.
void update_keyboard(ps2::Cpu &cpu) {
    if (ps2::probe_call_pending()) return;
    Address target = 0;
    Address command = 0;
    {
        std::lock_guard lock(frontend.mutex);
        target = frontend.keyboard_target;
        if (!target) return;
        const int count = pal::load<int>(target + 0x98);
        const int field = pal::load<int>(target + 0x9c);
        if (pal::load<Address>(target + 0x84) != keyboard_vtable || !pal::load<Address>(target + 0xa0) ||
            field < 0 || field >= count || count > 8) {
            close_panel(Screen::keyboard);
            return;
        }
        const Address record = pal::load<Address>(target + 0x94) + static_cast<Address>(field) * 16;
        const auto buffer = pal::load<Address>(record + 4);
        const auto limit = pal::load<unsigned>(record + 12);
        if (limit == 0 || limit > 19 || buffer != pal::load<Address>(keyboard_buffer) ||
            !pal::in_ram(buffer, 2 * (limit + 1))) return;
        if (frontend.keyboard_field != field) {
            frontend.keyboard_field = field;
            frontend.replace_text = true;
            frontend.keyboard_overflow = false;
            const auto prompt = pal::symbol(pal::load<Address>(record));
            auto &fields = panel(Screen::keyboard).fields;
            if (prompt == "k2y_enter_first_name") fields.insert_or_assign("Nazwa pola", tr("Imię"));
            else if (prompt == "k2y_enter_last_name") fields.insert_or_assign("Nazwa pola", tr("Nazwisko"));
            else fields.erase("Nazwa pola");
            queue_speech();
        }
        if (active_screen() != Screen::keyboard) return;
        std::wstring content;
        for (unsigned i = 0; i < limit; ++i) {
            const auto ch = pal::load<wchar_t>(buffer + i * 2);
            if (!ch) break;
            content += ch;
        }
        auto input = std::exchange(frontend.keyboard_input, {});
        for (const wchar_t ch : input) {
            if (ch == L'\x01') {
                frontend.replace_text = true;
                continue;
            }
            if (ch == L'\r' || ch == L'\x1b') {
                command = ch == L'\r' ? keyboard_enter : keyboard_exit;
                break;
            }
            if (std::exchange(frontend.replace_text, false)) content.clear();
            if (ch == L'\b') {
                if (!content.empty()) content.pop_back();
                frontend.keyboard_overflow = false;
            } else if (content.size() < limit) {
                content += ch;
                frontend.keyboard_overflow = false;
            } else {
                frontend.keyboard_overflow = true;
            }
        }
        if (!input.empty()) {
            for (std::size_t i = 0; i < content.size(); ++i) pal::store(buffer + static_cast<Address>(i) * 2, content[i]);
            pal::store(buffer + static_cast<Address>(content.size()) * 2, L'\0');
        }
        auto text = pal::label(buffer, limit + 1);
        auto &state = panel(Screen::keyboard);
        if (text != value(state, "Tekst pola") || !input.empty()) {
            state.fields.insert_or_assign("Tekst pola", std::move(text));
            queue_speech();
        }
    }
    if (command) {
        const std::array<Address, 3> args{target, command, 0};
        const auto stack = cpu.r[29].w[0];
        if (pal::in_ram(stack - 0x2000, 0x2000) && stack % 16 == 0)
            ps2::call_from_probe(cpu, keyboard_command, stack - 0x80, args);
    }
}

void record(pal::Address pc, pal::Address caller, std::string name, std::string text) {
    if (!trace || text.empty()) return;
    const auto key = std::to_string(pc) + "/" + (name.empty() ? text : name);
    if (recorded.size() >= 2048) recorded.clear();
    auto &previous = recorded[key];
    if (previous == text) return;
    previous = text;
    std::fprintf(stderr, "[ui] %llu %08x (%08x) %s = %s\n",
                 static_cast<unsigned long long>(ps2::frame_count()), pc, caller, name.c_str(), text.c_str());
}

void observe_intro() {
    // The transition also owns the save prompt. Loading is requested after that prompt closes.
    const bool playing = pal::load<unsigned>(current_ui_mode) == new_game_transition_mode &&
                         pal::load<unsigned>(requested_ui_mode) == new_game_loading_mode;
    std::lock_guard lock(frontend.mutex);
    if (playing != frontend.intro_playing) {
        frontend.intro_playing = playing;
        frontend.intro_announcement = playing;
    }
}

}  // namespace

void initialize() {
    locale::initialize();
    trace = ps2::os::env("CASTAWAY_UI_TRACE") == "1";
    enabled = ps2::os::env("CASTAWAY_ACCESSIBILITY") == "1";
}

void observe(ps2::Cpu &cpu, std::uint32_t pc) {
    if (!trace && !enabled) return;
    if (pc == placement_cursor && ps2::probe_call_pending()) return;
    if (pc == build_text_block) {
        locale::observe_game();
        if (trace) record(pc, cpu.r[31].w[0], {}, pal::label(cpu.r[9].w[0], 4096));
        return;
    }
    if (pc == text_block_ready) {
        prepare_text_block(cpu);
        return;
    }
    if (pc == finish_text_block) {
        complete_text_block(cpu);
        return;
    }
    if (pc == title_prompt) {
        locale::observe_game();
        show_title_prompt(cpu);
        return;
    }
    if (pc == pause_tab_query) {
        // The pause clip queries its initial tab as its opening animation ends.
        const auto target = cpu.r[17].w[0];
        if (pal::load<Address>(target + 0x84) == pause_vtable) {
            std::lock_guard lock(frontend.mutex);
            frontend.pause_ready_owner = target + 0x48;
        }
        return;
    }
    if (pc == language_current || pc == language_changed) {
        const auto index = cpu.r[pc == language_current ? 2 : 17].w[0];
        if (locale::language_name(index).empty()) return;
        std::lock_guard lock(frontend.mutex);
        if (frontend.language_focus != index) {
            frontend.startup_details = !frontend.language_focus;
            frontend.language_focus = index;
            queue_speech(std::chrono::milliseconds(0));
        }
        if (pc == language_current && !frontend.language_keys.empty()) {
            // Feed the keyboard edge to the game's language handler before it
            // interprets this update's input. The game changes the row and plays the cue.
            const auto key = frontend.language_keys.front();
            frontend.language_keys.pop_front();
            constexpr std::array masks{language_up, language_down, language_confirm};
            cpu.r[18].w[0] = (cpu.r[18].w[0] & ~(language_up | language_down | language_confirm)) |
                             masks[static_cast<unsigned>(key)];
        }
        return;
    }
    if (pc == language_chosen) {
        std::lock_guard lock(frontend.mutex);
        frontend.language_focus.reset();
        frontend.language_keys.clear();
        frontend.startup_details = false;
        locale::observe_game();
        return;
    }
    if (pc == ui_update) {
        locale::observe_game();
        if (enabled) {
            observe_intro();
            restore_dialog();
            read_plan_cursor();
            read_game_preferences();
            update_keyboard(cpu);
            if (!(cpu.pc & ps2::kUnwind)) update_main_menu(cpu);
            if (!(cpu.pc & ps2::kUnwind)) update_menu_navigation(cpu);
            if (!(cpu.pc & ps2::kUnwind)) submit_ingredients(cpu);
            if (!(cpu.pc & ps2::kUnwind)) finish_cooking_catalog_close(cpu);
            if (!(cpu.pc & ps2::kUnwind)) retry_hud_pause(cpu);
            if (!(cpu.pc & ps2::kUnwind)) read_recipe_availability(cpu);
            if (!(cpu.pc & ps2::kUnwind)) read_collection_count(cpu);
            if (!(cpu.pc & ps2::kUnwind)) read_credits(cpu);
        }
        return;
    }
    switch (pc) {
        case call_flash_handler: case unregister_localizer: case translated_variable: case highlight_create_sim:
        case morph_value_initial: case morph_value_changed:
        case dialog_focus_previous: case dialog_focus_next: case dialog_hidden: case input_crafting: case crafting_availability:
        case crafting_visibility: case formatted_text: case set_flash_number:
        case set_flash_text: case editor_input: case editor_gender_changed: case motive_bar:
        case personality_input: case personality_value:
        case personality_changed: case character_grid_input: case build_hud_input: case build_hud_update: case interaction_input:
        case plans_input: case bench_plans_input: case plan_category_opened: case plan_category_moved:
        case placement_cursor: case placement_checked: case placement_preview:
        case hut_placement_candidate: case hut_placement_check: case hut_placement_preview: case hut_placement_adjusted:
        case place_confirmation: case grab_confirmation: case hut_confirmation:
        case pack_item_counts:
        case ingredients_input: case ingredients_plate_focus: case map_cursor_sample: case map_travel_time: case map_lot_label:
        case options_update: case options_hidden: case message_display_input:
        case crew_update: case main_menu_focus: case credits_input: case credits_first_block: case credits_next_block:
        case personal_tab:
            break;
        default: return;
    }
    if (!trace && (pc == formatted_text || pc == set_flash_number ||
                   pc == editor_input || pc == motive_bar || pc == personality_input)) return;
    const auto reg = [&](unsigned index) { return cpu.r[index].w[0]; };
    const auto frame = ps2::frame_count();
    std::lock_guard lock(frontend.mutex);
    if (frame < frontend.last_observed) clear_panels();
    frontend.last_observed = frame;
    switch (pc) {
        case call_flash_handler: {
            auto name = pal::symbol(reg(4));
            record(pc, reg(31), name, "callback");
            native_callback(name, reg(31));
            break;
        }
        case unregister_localizer:
            if (const auto owner = reg(5)) {
                for (unsigned i = 0; i < frontend.panels.size(); ++i) {
                    if (frontend.panels[i].owner == owner) close_panel(static_cast<Screen>(i));
                }
            }
            break;
        case set_flash_number: {
            const auto name = pal::symbol(reg(4));
            if (name.starts_with("PAZ_") || name.starts_with("KFT_") || name.starts_with("CAT_") ||
                name.starts_with("LSM_") || name.starts_with("CAS_") || name.starts_with("GOL_"))
                record(pc, reg(31), name, std::to_string(static_cast<int>(reg(5))));
            break;
        }
        case set_flash_text: {
            const auto name = pal::symbol(reg(4));
            const auto binding = notice_field(name);
            if (binding || trace) {
                auto text = pal::label(reg(5), 2048);
                if (trace) record(pc, reg(31), name, text);
                if (binding) update_notice(*binding, std::move(text));
            }
            break;
        }
        case editor_input:
        case personality_input:
            record(pc, reg(31), pal::symbol(reg(5)), "parameter " + pal::symbol(reg(6)));
            break;
        case editor_gender_changed:
            update_editor_gender(reg(18));
            break;
        case morph_value_initial:
            update_morph_value(reg(18), reg(17), std::bit_cast<float>(cpu.f[0]));
            break;
        case morph_value_changed:
            update_morph_value(reg(19), reg(16), std::bit_cast<float>(cpu.f[20]));
            break;
        case character_grid_input: {
            const auto key = pal::symbol(reg(5));
            const auto parameter = pal::symbol(reg(6));
            record(pc, reg(31), key, "parameter " + parameter);
            update_appearance_grid(reg(4), key, parameter);
            break;
        }
        case personality_value: {
            const auto key = pal::symbol(reg(18));
            const auto found = std::find_if(personality_traits.begin(), personality_traits.end(),
                                            [&](const auto &trait) { return key == trait.key; });
            if (found == personality_traits.end()) break;
            auto points = pal::symbol(reg(2));
            record(pc, reg(31), key, points);
            set_trait(found - personality_traits.begin(), std::move(points));
            break;
        }
        case personality_changed: {
            const auto key = pal::symbol(reg(16));
            const auto found = std::find_if(personality_traits.begin(), personality_traits.end(),
                                            [&](const auto &trait) { return key == trait.key; });
            if (found != personality_traits.end())
                set_trait(found - personality_traits.begin(), std::to_string(pal::load<int8_t>(reg(18) + found->offset)));
            break;
        }
        case motive_bar:
            record(pc, reg(31), pal::symbol(reg(29)), std::to_string(static_cast<int>(reg(17))));
            break;
        case highlight_create_sim: {
            const auto index = pal::symbol(reg(5));
            const auto mode = pal::load<int>(reg(4) + 0x40c);
            int selected;
            if (std::from_chars(index.data(), index.data() + index.size(), selected).ec == std::errc{}) {
                if (panel(Screen::appearance).owner) close_panel(Screen::appearance);
                if (mode == 0) update_editor_gender(reg(4));
                set_focus(Screen::editor, reg(4) + 0x48, selected, mode);
            }
            record(pc, reg(31), "CMU_Highlight", index + " mode " + std::to_string(mode));
            break;
        }
        case dialog_focus_previous:
        case dialog_focus_next:
            set_focus(Screen::dialog, reg(19) + 0x48, pal::load<int>(reg(19) + 0xb4));
            break;
        case dialog_hidden:
            close_panel(Screen::dialog);
            break;
        case crew_update:
            update_crew_picker(reg(4));
            break;
        case input_crafting: {
            const auto key = pal::symbol(reg(5));
            const auto parameter = pal::symbol(reg(6));
            record(pc, reg(31), key, "parameter " + parameter);
            if (key == "KFT_Hi") {
                if (const auto index = number(parameter)) grid_focus(Screen::recipe, *index, 0);
            } else if (key == "KFT_Accept") {
                frontend.placing_item = selection(Screen::recipe, panel(Screen::recipe));
            }
            break;
        }
        case credits_input: {
            const auto name = pal::symbol(reg(5));
            record(pc, reg(31), name, "callback");
            if (name == "CRD_show_callback") {
                if (std::find(frontend.screens.begin(), frontend.screens.end(), Screen::credits) == frontend.screens.end()) {
                    panel(Screen::credits).focus = frontend.credits_blocks.empty() ? -1 : 0;
                    frontend.screens.push_back(Screen::credits);
                    queue_speech();
                }
            } else if (name == "CRD_hide_callback") {
                close_panel(Screen::credits);
            }
            break;
        }
        case main_menu_focus: {
            const auto target = reg(16);
            if (pal::load<Address>(target + 0x84) == main_menu_vtable)
                set_focus(Screen::main_menu, target + 0x48, pal::load<int>(target + 0x9c));
            break;
        }
        case credits_first_block:
        case credits_next_block: {
            // The scroller copies each localized UTF-16 block before it renders the lines.
            auto text = clean(pal::label(reg(5), 0x1501));
            if (text.empty() || frontend.credits_blocks.size() >= credit_block_count ||
                std::find(frontend.credits_blocks.begin(), frontend.credits_blocks.end(), text) != frontend.credits_blocks.end()) break;
            frontend.credits_blocks.push_back(std::move(text));
            if (panel(Screen::credits).focus < 0) panel(Screen::credits).focus = 0;
            break;
        }
        case build_hud_input:
            if (pal::symbol(reg(5)) == "BBH_hide_callback") close_panel(Screen::placement);
            break;
        case build_hud_update: {
            const auto target = reg(4);
            if (!pal::load<int>(target + 0x8c) ||
                std::find(frontend.screens.begin(), frontend.screens.end(), Screen::placement) != frontend.screens.end()) break;
            // Flash can reuse the mode text between two placements, without making a new localization call.
            panel(Screen::placement).owner = target + 0x48;
            frontend.screens.push_back(Screen::placement);
            queue_speech();
            break;
        }
        case placement_cursor:
            search_placement(cpu, reg(17));
            break;
        case placement_checked: {
            const auto manipulator = reg(17);
            const auto object = pal::load<Address>(manipulator + 0x190);
            const auto row = pal::load<int>(manipulator + 0x1dc);
            const auto column = pal::load<int>(manipulator + 0x1e0);
            if (reg(2) && world::placement_overlaps_passage(object, row, column)) cpu.r[2].d[0] = 0;
            break;
        }
        case placement_preview: {
            const auto manipulator = reg(17);
            const auto object = pal::load<Address>(manipulator + 0x190);
            const auto table = pal::load<Address>(manipulator + 0x68);
            if (reg(31) != placement_preview || !object ||
                (table != place_manipulator_vtable && table != grab_manipulator_vtable)) break;
            const auto row = pal::load<int>(manipulator + 0x1dc);
            const auto column = pal::load<int>(manipulator + 0x1e0);
            update_placement_preview(manipulator, object, row, column, reg(19) != 0);
            break;
        }
        case hut_placement_candidate:
            apply_hut_placement_candidate(cpu, reg(19), reg(22));
            break;
        case hut_placement_check:
            check_hut_placement_candidates(cpu, reg(19), reg(22), reg(21));
            break;
        case hut_placement_preview: case hut_placement_adjusted: {
            const auto manipulator = reg(19);
            const auto object = pal::load<Address>(manipulator + 0x190);
            if (!object || pal::load<Address>(manipulator + 0x68) != hut_manipulator_vtable) break;
            const auto tile = reg(pc == hut_placement_preview ? 22 : 16);
            const auto row = pal::load<std::int8_t>(tile);
            const auto column = pal::load<std::int8_t>(tile + 1);
            const bool valid = reg(2) != 0 && align_hut_placement_cursor(cpu, manipulator, row, column);
            update_placement_preview(manipulator, object, row * 16, column * 16, valid);
            break;
        }
        case place_confirmation:
        case grab_confirmation:
        case hut_confirmation: {
            if (pc == place_confirmation && reg(31) != 0x0015cd44) break;
            if (!reg(pc == place_confirmation ? 4 : 2)) break;
            const auto object = pc == place_confirmation ? reg(4) : pal::load<Address>(reg(17) + 0x190);
            const auto tile = reg(16);
            const auto row = pc == hut_confirmation ? pal::load<std::int8_t>(tile) * 16 : pal::load<int>(object + 0xc4);
            const auto column = pc == hut_confirmation ? pal::load<std::int8_t>(tile + 1) * 16 : pal::load<int>(object + 0xc8);
            if (block_native_placement(object, row, column)) cpu.r[pc == place_confirmation ? 4 : 2].d[0] = 0;
            break;
        }
        case plans_input:
        case bench_plans_input:
            if (pal::symbol(reg(17)) == "BBS_Hilite") record(pc, reg(31), "BBS_Hilite", pal::symbol(reg(18)));
            break;
        case plan_category_opened:
        case plan_category_moved: {
            const auto target = reg(pc == plan_category_opened ? 17 : 16);
            const bool opening = pc == plan_category_opened;
            read_plan_category(target, pal::load<unsigned>(target + 0x8c), opening, opening ? std::nullopt : std::optional{true});
            break;
        }
        case interaction_input: {
            const auto key = pal::symbol(reg(5));
            const auto parameter = pal::symbol(reg(6));
            record(pc, reg(31), key, "parameter " + parameter);
            if (key == "IMU_Highlight") {
                if (const auto index = number(parameter); index && *index >= 0 && *index < pal::load<int>(reg(4) + 0x88))
                    set_focus(Screen::interaction, reg(4) + 0x48, *index);
            }
            if (key == "IMU_HideCallback") close_panel(Screen::interaction);
            break;
        }
        case ingredients_input: {
            const auto key = pal::symbol(reg(5));
            const auto parameter = pal::symbol(reg(6));
            record(pc, reg(31), key, "parameter " + parameter);
            if (key == "FCI_HideCallback") close_panel(Screen::plate);
            else if (key == "FCI_ShowCallback" || key == "FCI_RefreshCallback")
                ingredients_screen_shown(Screen::plate, reg(4) + 0x48);
            else if (key == "CAT_ShowCallback") ingredients_screen_shown(Screen::catalog, reg(4) + 0x48);
            else if (key == "FCI_Choice") {
                if (const auto index = number(parameter); index && *index >= 0 && *index < 4)
                    set_focus(Screen::plate, reg(4) + 0x48, *index);
            }
            break;
        }
        case ingredients_plate_focus:
            update_plate(reg(19));
            break;
        case options_update:
            update_options(reg(4));
            break;
        case options_hidden:
            if (panel(Screen::options).owner == reg(4) + 0x48) close_panel(Screen::options);
            break;
        case message_display_input:
            if (pal::symbol(reg(5)) == "MDI_hide_callback") hide_notice(frontend.message);
            break;
        case personal_tab:
            select_personal_tab(reg(4), static_cast<int>(reg(5)));
            break;
        case map_cursor_sample:
            update_map_cursor(reg(19), reg(16));
            break;
        case map_travel_time:
        case map_lot_label: {
            const auto target = reg(19);
            if (pal::load<Address>(target + 0x84) != map_vtable) break;
            const auto key = pc == map_travel_time ? "LSM_travel_time" : "LSM_island_name";
            localized(target + 0x48, key, clean(pal::label(reg(2), 256)));
            break;
        }
        case pack_item_counts: {
            const auto owner = reg(17) + 0x48;
            const auto quantities = pal::symbol(reg(2), 4096);
            record(pc, owner, "CAT_Count", quantities);
            auto &state = panel(Screen::catalog);
            if (state.owner && state.owner != owner) break;
            state.owner = owner;
            state.counts_tab = pal::load<unsigned>(reg(17) + 0x154);
            state.item_counts.clear();
            std::string_view list(quantities);
            while (!list.empty() && state.item_counts.size() < 512) {
                const auto end = list.find(',');
                if (end == std::string_view::npos) break;
                state.item_counts.push_back(number(list.substr(0, end)).value_or(-1));
                list.remove_prefix(end + 1);
            }
            update_catalog_quantity(owner);
            break;
        }
        case crafting_availability: {
            set_recipe_availability(reg(2) != 0, selected_recipe_record(reg(17)));
            break;
        }
        case crafting_visibility:
            if (!reg(5)) close_panel(Screen::recipe);
            record(pc, reg(31), "KFT visibility", std::to_string(reg(5)));
            break;
        case translated_variable: {
            const auto owner = pal::load<Address>(reg(16) + 0xc);
            const auto key = pal::symbol(reg(18));
            const auto binding = notice_field(key);
            if (!trace && !binding && std::none_of(prefixes.begin(), prefixes.end(), [&](auto p) { return key.starts_with(p); }))
                break;
            auto text = pal::label(reg(2), 4096);
            if (trace) record(pc, owner, key, text);
            if (binding) {
                update_notice(*binding, std::move(text));
                break;
            }
            if (key == "BBS_item" && owner == panel(Screen::plans).owner && panel(Screen::plans).focus >= 0 &&
                owner >= 0x48 && pal::load<Address>(owner - 0x48 + 0x84) == plan_categories_vtable) break;
            if (key == "CHT_Name" && number(text)) break;
            if (key == "CHT_Desc") std::replace(text.begin(), text.end(), '_', ' ');
            if (key.starts_with("KFT_PTSName")) localized(owner, key, recipe_condition(clean(text)));
            else if (key.starts_with("CAS_cpr_signName")) localized(owner, "CAS_cpr_signName", clean(text));
            else localized(owner, key, clean(text));
            if (key.starts_with("GOL_goalText")) update_goal_progress(owner);
            if (key == "CAT_ObjName") update_catalog_quantity(owner);
            if (key.starts_with("FCI_option_") && owner >= 0x48) update_plate(owner - 0x48);
            if (key == "IMU_title" && owner >= 0x48)
                set_focus(Screen::interaction, owner, pal::load<int>(owner - 0x48 + 0x8c));
            if (key == "K2Y_title" && !text.empty() && owner >= 0x48 &&
                pal::load<Address>(owner - 0x48 + 0x84) == keyboard_vtable) {
                frontend.keyboard_target = owner - 0x48;
            }
            if (key.starts_with("G2D_") && owner >= 0x48 && panel(Screen::dialog).focus < 0)
                set_focus(Screen::dialog, owner, pal::load<int>(owner - 0x48 + 0xb4));
            if (key.starts_with("MMU_button_") && owner >= 0x48 && panel(Screen::main_menu).focus < 0 &&
                pal::load<Address>(owner - 0x48 + 0x84) == main_menu_vtable)
                set_focus(Screen::main_menu, owner, pal::load<int>(owner - 0x48 + 0x9c));
            break;
        }
        case formatted_text:
            if (trace) record(pc, reg(31), pal::symbol(pal::load<Address>(reg(17) + 0x20)), pal::label(reg(18), 4096));
            break;
    }
}

void reset() {
    std::lock_guard lock(frontend.mutex);
    frontend.localization_table = 0;
    frontend.localization_language = nullptr;
    frontend.legacy_text.clear();
    frontend.ending_text = {};
    frontend.language_focus.reset();
    frontend.language_keys.clear();
    frontend.title_visible = frontend.startup_details = false;
    clear_panels();
    frontend.pause_request.reset();
}

void sample_start_button(bool pressed) {
    static bool was_pressed = false;
    if (pressed && !was_pressed) {
        std::lock_guard lock(frontend.mutex);
        frontend.pause_request = Clock::now();
    }
    was_pressed = pressed;
}

void suppress_native_harvest_count() {
    std::lock_guard lock(frontend.mutex);
    frontend.suppress_harvest_count_until = Clock::now() + std::chrono::milliseconds(400);
    panel(Screen::interaction).fields.erase("IMU_count");
}

void clear_interaction() {
    std::lock_guard lock(frontend.mutex);
    close_panel(Screen::interaction);
}

std::string find_placement() {
    std::lock_guard lock(frontend.mutex);
    const auto &state = panel(Screen::placement);
    const auto mode = current_build_mode(state);
    const auto *where = live_placement_preview();
    if (active_screen() != Screen::placement ||
        (!where && mode != BuildMode::place && mode != BuildMode::place_hut)) return {};
    if (frontend.placement_search) return tr("Szukam wolnego pola.");
    if (!frontend.placement_scope_step && where && where->valid())
        return keyboard_text(describe(Screen::placement, false));
    frontend.placement_hint.clear();
    frontend.placement_search.emplace();
    return tr("Szukam wolnego pola.");
}

bool step_placement_shelter(int direction) {
    std::lock_guard lock(frontend.mutex);
    if (active_screen() != Screen::placement) return false;
    const auto mode = current_build_mode(panel(Screen::placement));
    if (!can_select_placement_shelter(mode, live_placement_preview())) return false;
    frontend.placement_search.reset();
    frontend.placement_scope_step = std::clamp(frontend.placement_scope_step + direction, -32, 32);
    return true;
}

bool reject_placement_confirmation() {
    std::lock_guard lock(frontend.mutex);
    if (active_screen() != Screen::placement) return false;
    const auto *where = live_placement_preview();
    if (frontend.placement_scope_step || frontend.placement_search) {
        frontend.placement_hint = tr("Szukam wolnego pola.");
    } else if (!where || (!where->at_passage && !where->outside_shelter)) {
        return false;
    }
    frontend.last_spoken.clear();
    queue_speech();
    return true;
}

std::string read(bool focus_only) {
    std::lock_guard lock(frontend.mutex);
    const auto active = active_screen();
    if (frontend.intro_playing && active != Screen::dialog && active != Screen::options)
        return std::string(tr(shipwreck_intro));
    if (!focus_only && (!active || active == Screen::interaction)) {
        std::string notices;
        append(notices, describe_notice(frontend.message));
        append(notices, describe_notice(frontend.tutorial));
        append(notices, describe_notice(frontend.warning));
        if (!notices.empty()) return keyboard_text(notices);
    }
    if (active) return keyboard_text(describe(*active, focus_only));
    if (auto startup = read_startup(focus_only); !startup.empty()) return startup;
    if (panel(Screen::plate).awaiting_show || panel(Screen::catalog).awaiting_show)
        return tr("Otwieranie wyboru składników.");
    return {};
}

std::string announcement(bool interaction_overlay) {
    std::lock_guard lock(frontend.mutex);
    const auto focus = [&]() -> std::string {
        const auto active = active_screen();
        if (frontend.intro_playing && active != Screen::dialog && active != Screen::options) {
            if (std::exchange(frontend.intro_announcement, false)) return std::string(tr(shipwreck_intro));
            return {};
        }
        if (frontend.ready == Clock::time_point{} || Clock::now() < frontend.ready) return {};
        if (active == Screen::dialog && !frontend.dialog_visible) return {};
        if (active && panel(*active).awaiting_show) return {};
        frontend.ready = {};
        if (active == Screen::interaction && interaction_overlay) return {};
        if (!active) return read_startup(!std::exchange(frontend.startup_details, false));
        const bool read_all = panel(*active).announce_details;
        auto text = keyboard_text(describe(*active, !read_all));
        if (text.empty() || text == frontend.last_spoken) return {};
        panel(*active).announce_details = false;
        if (*active == Screen::placement) frontend.placement_hint.clear();
        frontend.last_spoken = text;
        return text;
    };
    auto text = focus();
    queue_notice(frontend.message);
    queue_notice(frontend.tutorial);
    queue_notice(frontend.warning);
    for (const auto &notice : frontend.notices) append(text, keyboard_text(notice));
    frontend.notices.clear();
    return text;
}

void set_key_labels(KeyLabels labels) {
    std::lock_guard lock(frontend.mutex);
    frontend.keys = std::move(labels);
}

std::string format_keyboard_text(std::string_view text) {
    std::lock_guard lock(frontend.mutex);
    return keyboard_text(text);
}

KeyboardContext keyboard_context() {
    std::lock_guard lock(frontend.mutex);
    const auto screen = active_screen();
    const bool world = (!screen || screen == Screen::interaction) && !frontend.intro_playing &&
                       !frontend.language_focus && !frontend.title_visible;
    const bool tabs = screen == Screen::catalog || screen == Screen::map || screen == Screen::collections;
    const auto escape = screen == Screen::credits ? EscapeAction::close_credits :
        !screen || screen == Screen::main_menu || screen == Screen::interaction ? EscapeAction::pause : EscapeAction::back;
    const bool navigation = frontend.language_focus.has_value() ||
                           (screen && !world && screen != Screen::keyboard && screen != Screen::credits);
    return {escape, tabs, world, screen == Screen::plate, navigation, screen == Screen::main_menu};
}

std::string keyboard_help() {
    std::lock_guard lock(frontend.mutex);
    const auto screen = active_screen();
    if (!screen)
        if (auto text = read_startup(false); !text.empty()) return text;
    if (!screen || screen == Screen::interaction) {
        return frontend.keys.movement + tr(" prowadzą Sima. Escape otwiera pauzę. ") + frontend.keys.buttons[7] +
               tr(" otwiera szybkie wyposażenie. Page Up i Page Down przeglądają skaner. Ctrl z nimi zmienia kategorię. "
               "Home rozpoczyna dojście. End blokuje kamerę na celu i włącza prowadzenie przy ruchu naprzód. "
               "Delete przenosi Sima. E otwiera menu czynności przy celu. F4 odczytuje stan Sima. F6 odczytuje ekran.");
    }
    if (screen == Screen::keyboard)
        return tr("Wpisz imię lub nazwisko. Enter zatwierdza, Escape wraca. Backspace usuwa znak. Ctrl z A zaznacza cały tekst.");
    if (screen == Screen::plate)
        return keyboard_text(tr("Spacja dodaje składnik. <BUTTON_07> usuwa wybrany składnik. Enter rozpoczyna gotowanie. Escape wraca."));
    if (screen == Screen::credits)
        return tr("Page Up i Page Down przewijają napisy. F6 odczytuje bieżącą część. Escape zamyka napisy.");
    std::string help = tr("Użyj <BUTTON_03>, aby zmienić pozycję. <BUTTON_00> potwierdza wybór. Escape wraca.");
    if (screen == Screen::catalog || screen == Screen::map || screen == Screen::collections)
        help += tr(" Tab przełącza w przód. Shift z Tab przełącza wstecz.");
    if (screen == Screen::map) help += tr(" Page Up i Page Down przeglądają miejsca podróży.");
    if (screen == Screen::placement) {
        const auto mode = current_build_mode(panel(Screen::placement));
        const auto *preview = live_placement_preview();
        if (preview || mode == BuildMode::place || mode == BuildMode::place_hut)
            help += tr(" Home szuka wolnego pola.");
        if (can_select_placement_shelter(mode, preview))
            help += tr(" Page Up i Page Down wybierają szałas albo całą lokację.");
    }
    return keyboard_text(help);
}

bool keyboard_active() {
    std::lock_guard lock(frontend.mutex);
    return frontend.keyboard_target && active_screen() == Screen::keyboard;
}

bool menu_key(MenuKey key, bool repeat) {
    std::lock_guard lock(frontend.mutex);
    const auto screen = active_screen();
    if (screen != Screen::pause && screen != Screen::plans && (key == MenuKey::left || key == MenuKey::right)) return false;
    auto *keys = &frontend.language_keys;
    if (screen == Screen::pause || screen == Screen::plans || screen == Screen::options ||
        (screen == Screen::dialog && frontend.dialog_visible)) {
        const auto &state = panel(*screen);
        if (state.owner < 0x48 || (screen != Screen::pause && state.focus < 0 &&
            (screen != Screen::plans || !state.awaiting_show))) return false;
        auto &navigation = frontend.menu_navigation;
        if (navigation.owner != state.owner || navigation.screen != *screen)
            navigation = {*screen, state.owner, {}};
        keys = &navigation.keys;
    } else if (!frontend.language_focus || screen) return false;
    if ((!repeat || key != MenuKey::confirm) && keys->size() < (repeat ? 2u : 12u) &&
        (keys->empty() || keys->back() != MenuKey::confirm)) keys->push_back(key);
    return true;
}

bool confirm_ingredients() {
    std::lock_guard lock(frontend.mutex);
    if (active_screen() != Screen::plate) return false;
    if (panel(Screen::plate).awaiting_show) return true;
    frontend.submit_ingredients = panel(Screen::plate).available.value_or(false);
    if (!frontend.submit_ingredients) {
        frontend.last_spoken.clear();
        queue_speech();
    }
    return true;
}

bool step_map(int direction) {
    std::lock_guard lock(frontend.mutex);
    if (active_screen() != Screen::map) return false;
    frontend.map_step = std::clamp(frontend.map_step + direction, -27, 27);
    return true;
}

bool step_credits(int direction) {
    std::lock_guard lock(frontend.mutex);
    if (active_screen() != Screen::credits) return false;
    const int count = static_cast<int>(frontend.credits_blocks.size());
    auto &state = panel(Screen::credits);
    if (count > 0) state.focus = (std::max(0, state.focus) + direction + count) % count;
    state.announce_details = true;
    frontend.last_spoken.clear();
    queue_speech();
    return true;
}

bool step_main_menu(int direction, bool repeat) {
    std::lock_guard lock(frontend.mutex);
    if (active_screen() != Screen::main_menu || direction < -1 || direction > 1) return false;
    const auto &state = panel(Screen::main_menu);
    if (!state.owner || state.focus < 0 || state.focus >= static_cast<int>(main_menu_labels.size())) return false;
    if (!frontend.main_menu_confirm && frontend.main_menu_steps.size() < (repeat ? 2u : 12u))
        frontend.main_menu_steps.push_back(direction);
    return true;
}

bool defer_main_menu_confirm(std::uint16_t pad_button) {
    std::lock_guard lock(frontend.mutex);
    if (active_screen() != Screen::main_menu ||
        (!frontend.main_menu_stepping && frontend.main_menu_steps.empty())) return false;
    frontend.main_menu_confirm = pad_button;
    return true;
}

void clear_menu_keys() {
    std::lock_guard lock(frontend.mutex);
    clear_main_menu_input();
    frontend.language_keys.clear();
    frontend.menu_navigation = {};
}

void input_text(std::string_view text) {
    if (text.empty() || text.size() > 256) return;
    std::array<wchar_t, 256> wide{};
    const int size = MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, text.data(), static_cast<int>(text.size()),
                                         wide.data(), static_cast<int>(wide.size()));
    std::lock_guard lock(frontend.mutex);
    if (!frontend.keyboard_target || active_screen() != Screen::keyboard) return;
    for (int i = 0; i < size && frontend.keyboard_input.size() < 256; ++i) {
        const auto ch = wide[i];
        if (ch >= L' ' && (ch < 0xd800 || ch > 0xdfff)) frontend.keyboard_input += ch;
    }
}

void edit(Edit action) {
    std::lock_guard lock(frontend.mutex);
    if (!frontend.keyboard_target || active_screen() != Screen::keyboard || frontend.keyboard_input.size() >= 256) return;
    switch (action) {
        case Edit::backspace: frontend.keyboard_input += L'\b'; break;
        case Edit::select_all: frontend.keyboard_input += L'\x01'; break;
        case Edit::enter: frontend.keyboard_input += L'\r'; break;
        case Edit::cancel: frontend.keyboard_input += L'\x1b'; break;
    }
}

}  // namespace castaway::ui
