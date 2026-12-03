"""Inspect sleeping mat registry/scan state and inventory using a private save."""

from argparse import ArgumentParser
import os
from pathlib import Path
import runpy
from shutil import copy2


HERE = Path(__file__).resolve().parent
WORLD = runpy.run_path(str(HERE / "world_after_load_regression.py"))
MENU = WORLD["MENU"]
TEST = HERE / "mat-private"


def instrument_window(source, ground=False):
    source = WORLD["instrument_window"](source)
    source = '#include <string>\nextern std::string mat_test_scan;\nextern std::string mat_test_speech;\n' + source
    start = source.index("    static constexpr WorldInput world_keys[]{")
    stop = source.index("    static std::size_t world_index", start)
    source = source[:start] + r'''    static constexpr WorldInput world_keys[]{
        {220, SDL_SCANCODE_DOWN}, {260, SDL_SCANCODE_DOWN}, {300, SDL_SCANCODE_DOWN},
        {340, SDL_SCANCODE_DOWN}, {380, SDL_SCANCODE_DOWN}, {420, SDL_SCANCODE_DOWN},
        {460, SDL_SCANCODE_DOWN}, {500, SDL_SCANCODE_DOWN}, {540, SDL_SCANCODE_DOWN},
        {580, SDL_SCANCODE_DOWN}, {1269, SDL_SCANCODE_RETURN, 0, true},
        {1711, SDL_SCANCODE_RETURN, 0, true}, {1847, SDL_SCANCODE_P, 0, true},
        {2138, SDL_SCANCODE_RETURN, 0, true}, {2312, SDL_SCANCODE_RETURN, 0, true},
        {2414, SDL_SCANCODE_RETURN, 0, true}, {2550, SDL_SCANCODE_RETURN, 0, true},
        {3130, SDL_SCANCODE_F3}, {3240, SDL_SCANCODE_PAGEDOWN},
        {3290, SDL_SCANCODE_W, 0, true}, {3420, SDL_SCANCODE_PAGEDOWN},
        {3500, SDL_SCANCODE_ESCAPE}
    };
''' + source[stop:]
    source = MENU["replace_once"](source, "world_press_frame = frame + 8;",
                                  "world_press_frame = frame + (input.key == SDL_SCANCODE_W ? 82 : 8);")
    start = source.index("    if (frame >= 4240) {")
    stop = source.index("\n#ifdef CASTAWAY_ACCESSIBILITY", start)
    navigation = r'''    if (frame >= 3550 && world_index == std::size(world_keys)) {
        static std::uint64_t next = 3550;
        static unsigned age = 0, tab_steps = 0, cells = 0, checked_tabs = 0, exit_steps = 0, scan_steps = 0, home_moves = 0;
        static int stage = 0;
        static constexpr bool test_ground = false;
        static bool choosing_tab = true, searched_tools = false, searched_objects = false, walked_home = false;
        const auto act = [&](SDL_Scancode key, unsigned spacing = 24, bool hold = false) {
            send_world_input({frame, key, 0, hold});
            next = frame + spacing;
        };
        if (frame >= next) {
            const auto text = castaway::ui::read(false);
            const auto focus = castaway::ui::read(true);
            const auto context = castaway::ui::keyboard_context();
            if (stage == 0 && text.starts_with("Pauza.")) {
                if (focus.find("Wyposażenie") != std::string::npos) {
                    stage = 1;
                    act(SDL_SCANCODE_SPACE, 120);
                } else if (age++ < 10) {
                    act(SDL_SCANCODE_RIGHT);
                }
            } else if (stage == 1 && text.starts_with("Wyposażenie.")) {
                if (text.find("Mata do spania") != std::string::npos) {
                    std::fprintf(stderr,"[mat-inventory] %llu %s\n", (unsigned long long)frame, text.c_str());
                    stage = 2;
                    act(SDL_SCANCODE_SPACE, 90, true);
                } else {
                    const bool tools = text.find("Narzędzia.") != std::string::npos;
                    const bool other = text.find("Inne obiekty.") != std::string::npos;
                    if (choosing_tab && ((tools && !searched_tools) || (other && !searched_objects && !test_ground))) {
                        choosing_tab = false;
                        cells = 0;
                        if (tools) searched_tools = true;
                        if (other) searched_objects = true;
                        ++checked_tabs;
                    }
                    if (choosing_tab) {
                        if (tab_steps++ < 15 && checked_tabs < (test_ground ? 1u : 2u)) act(SDL_SCANCODE_TAB, 34);
                        else {
                            std::fprintf(stderr,"[mat-inventory] %llu mat not in visited inventory focus paths\n", (unsigned long long)frame);
                            stage = 5;
                            act(SDL_SCANCODE_ESCAPE,60);
                        }
                    } else if (cells < 36) {
                        const unsigned position = cells++;
                        act(position < 6 ? SDL_SCANCODE_DOWN : position < 12 ? SDL_SCANCODE_UP :
                            position % 8 == 4 ? SDL_SCANCODE_RIGHT : SDL_SCANCODE_DOWN, 17);
                    } else {
                        choosing_tab = true;
                        act(SDL_SCANCODE_TAB, 34);
                    }
                }
            } else if (stage == 2 && context.world && focus.find("Mata do spania") != std::string::npos) {
                if (test_ground) {
                    if (text.find("Śpij na ziemi") != std::string::npos) {
                        std::fprintf(stderr,"[mat-tool-ready] %llu %s\n", (unsigned long long)frame, text.c_str());
                        stage = 6;
                    }
                } else if (++home_moves == 3) {
                    std::fprintf(stderr,"[mat-tool-ready] %llu %s\n", (unsigned long long)frame, text.c_str());
                    stage = 6;
                    act(SDL_SCANCODE_HOME, 390);
                } else {
                    std::fprintf(stderr,"[mat-tool-ready] %llu %s\n", (unsigned long long)frame, text.c_str());
                    act(SDL_SCANCODE_HOME, 100);
                }
            } else if (stage == 2 && text.find("Tryb układania") != std::string::npos && exit_steps < 3) {
                std::fprintf(stderr,"[mat-placement] %llu %s\n", (unsigned long long)frame, text.c_str());
                if (text.find("Można ustawić tutaj") != std::string::npos || text.find("Znaleziono wolne pole") != std::string::npos) {
                    stage = 3;
                    act(SDL_SCANCODE_SPACE, 105);
                } else if (exit_steps++ < 3) act(SDL_SCANCODE_HOME, 100);
            } else if (stage == 3 || stage == 5) {
                if (!context.world && exit_steps++ < 6) act(SDL_SCANCODE_ESCAPE, 70);
                else if (context.world) {
                    stage = 4;
                    act(SDL_SCANCODE_PAGEDOWN, 90);
                }
            } else if (stage == 4) {
                stage = 6;
                act(SDL_SCANCODE_W, 125, true);
            } else if (stage == 6) {
                stage = 7;
                mat_test_scan.clear();
                act(SDL_SCANCODE_F3, 110);
            } else if (stage == 7) {
                if (mat_test_scan.find("Mata do spania") != std::string::npos) {
                    std::fprintf(stderr,"[mat-selected] %llu %s\n", (unsigned long long)frame, mat_test_scan.c_str());
                    stage = 9;
                    act(SDL_SCANCODE_E, 48);
                } else if (scan_steps++ < 70) {
                    act(SDL_SCANCODE_PAGEDOWN, 12);
                } else {
                    stage = 8;
                }
            } else if (stage == 9) {
                const auto menu = castaway::world::read_interaction();
                if (castaway::world::interaction_active() && menu.find("Mata do spania") != std::string::npos) {
                    std::fprintf(stderr,"[mat-interaction] %llu %s\n", (unsigned long long)frame, menu.c_str());
                    if (test_ground && menu.find("Śpij na ziemi. 1 z") != std::string::npos) {
                        stage = 12;
                        act(SDL_SCANCODE_RETURN, 90);
                    } else {
                        stage = 10;
                        act(SDL_SCANCODE_DOWN, 28);
                    }
                } else if (!walked_home && mat_test_speech.find("Podejdź bliżej") != std::string::npos) {
                    walked_home = true;
                    stage = 11;
                    act(SDL_SCANCODE_HOME, 130);
                } else {
                    stage = 8;
                }
            } else if (stage == 10) {
                std::fprintf(stderr,"[mat-interaction] %llu %s\n", (unsigned long long)frame, castaway::world::read_interaction().c_str());
                stage = 8;
                act(SDL_SCANCODE_ESCAPE, 35);
            } else if (stage == 11) {
                stage = 9;
                act(SDL_SCANCODE_E, 48);
            } else if (stage == 12) {
                stage = 13;
                act(SDL_SCANCODE_PAGEDOWN, 14);
            } else if (stage == 13) {
                stage = 14;
                act(SDL_SCANCODE_PAGEUP, 200);
            } else if (stage == 14) {
                stage = 8;
                act(SDL_SCANCODE_F6, 65);
            } else if (stage == 8 && !quit_requested) {
                quit_requested = true;
                SDL_Event event{};
                event.type = SDL_QUIT;
                SDL_PushEvent(&event);
            }
        }
    }'''
    if ground:
        navigation = navigation.replace("static constexpr bool test_ground = false;", "static constexpr bool test_ground = true;")
    return source[:start] + navigation + source[stop:]


def instrument_world(source):
    selected = "    const auto &item = *scanner.selection;"
    source = MENU["replace_once"](source, selected, selected + r'''
    if (in_ram(item.target.object, 0xec)) {
        const auto definition = load<Address>(item.target.object + 0xe8);
        if (in_ram(definition, 0x20)) {
            const auto guid = load<Address>(definition + 0x1c);
            if (guid == 0x275ea10d || guid == 0x2ec1385e)
                std::fprintf(stderr, "[mat-key-selection] %llu guid=%08x id=%d distance=%.2f %s\n",
                             (unsigned long long)ps2::frames_run(), guid, item.target.id,
                             item.distance, item.name.c_str());
        }
    }''')
    key = '    auto passages = registered_passages(grid, actor);'
    return MENU["replace_once"](source, key, r'''    static std::uint64_t last_trace = 0;
    static Address last_test_focus = 0;
    const auto test_frame = ps2::frames_run();
    if (test_frame >= 2900 && (test_frame - last_trace >= 46 || (test_frame >= 4500 && focused != last_test_focus))) {
        last_trace = test_frame;
        last_test_focus = focused;
        unsigned matches = 0;
        const auto [registry_first, registry_last] = object_registry();
        for (auto entry = registry_first; entry < registry_last; entry += sizeof(Address)) {
            const auto object = load<Address>(entry);
            if (!in_ram(object,0x144)) continue;
            const auto target = target_of(object);
            const auto source = source_name(target.selector);
            if (source != "accessory_sleeping_mat" && source != "tools_sleep") continue;
            ++matches;
            const auto tile = load<Tile>(object + 0xc4);
            unsigned occupants = 0;
            for (Address cell = first_cell; cell < first_cell + rows * columns * 16; cell += 16) {
                const auto begin = load<Address>(cell), end = load<Address>(cell + 4);
                if (end <= begin || end - begin > 4096 || (end - begin) % 4 || !in_ram(begin, end - begin)) continue;
                for (auto member = begin; member < end; member += 4)
                    occupants += load<Address>(member) == object;
            }
            const auto found = std::find_if(items.begin(), items.end(), [&](const Item &item) { return item.target.object == object; });
            const auto definition = load<Address>(object + 0xe8);
            const auto position = object_position(object, grid, source);
            const auto menu_label = label(game_call(cpu, get_menu_name, {object}).value_or(0));
            if (cpu.pc & ps2::kUnwind) return items;
            std::fprintf(stderr,"[mat-registry] %llu %s obj=%08x id=%d index=%u tile=%d,%d level=%08x actor-level=%08x GUID=%08x TTAB=%d links=%08x,%08x instance=%08x grid-members=%u distance=%.2f scanner=%d actual-label=%s\n",
                         (unsigned long long)test_frame,source.c_str(),object,target.id,
                         (unsigned)((entry-registry_first)/sizeof(Address)+1),tile.row,tile.column,load<Address>(object+0xe0),
                         load<Address>(actor+0xe0),load<Address>(definition+0x1c),load<std::int16_t>(definition+0x14),load<Address>(object+0x13c),
                         load<Address>(object+0x140),instance_of(object),occupants,
                         position ? distance_between(player,*position) : -1.0f,found != items.end(),menu_label.c_str());
            const auto attributes=load<Address>(object+0x54), fields=load<Address>(object+0x5c);
            const auto attribute_count=load<int>(object+0x58), field_count=load<int>(object+0x60);
            std::fprintf(stderr,"[mat-owner] %llu actor=%d attrs=%d slot11=%d fields=%d slot11=%d\n",
                         (unsigned long long)test_frame,target_of(actor).id,attribute_count,
                         attribute_count>11 && in_ram(attributes,24) ? load<std::int16_t>(attributes+22) : -1,
                         field_count,field_count>11 && in_ram(fields,24) ? load<std::int16_t>(fields+22) : -1);
            if (position) {
                const auto actions = available_actions(cpu, object, actor, false);
                if (cpu.pc & ps2::kUnwind) return items;
                std::fprintf(stderr,"[mat-native-actions] %llu obj=%08x focused=%08x %zu",
                             (unsigned long long)test_frame,object,focused,actions.size());
                for (const auto &action : actions) std::fprintf(stderr," | %s",action.name.c_str());
                std::fputc('\n', stderr);
            }
        }
        const auto listed = std::count_if(items.begin(), items.end(), [](const Item &item) {
            const auto guid = load<Address>(load<Address>(item.target.object+0xe8)+0x1c);
            return guid == 0x275ea10d || guid == 0x2ec1385e;
        });
        std::fprintf(stderr,"[mat-scan] %llu wide=%d matches=%u listed=%d player=%.2f,%.2f actor-carry=%08x actor-mode=%d focused=%08x\n",
                     (unsigned long long)test_frame,whole_area,matches,(int)listed,player.x,player.y,load<Address>(actor+0x2e8),
                     load<int>(actor+0x2f0),focused);
    }
''' + key)


def instrument_ui(source):
    source = WORLD["instrument_ui"](source)
    marker = "void localized(Address owner, const std::string &key, std::string text) {"
    return MENU["replace_once"](source, marker, marker + r'''
    if ((key == "CAT_ObjName" || key == "CAT_TabName" || key == "CAT_XCallout" || key.starts_with("BBH_")) &&
        ps2::frames_run() >= 3400)
        std::fprintf(stderr,"[mat-ui] %llu %s = %s\n", (unsigned long long)ps2::frames_run(),key.c_str(),text.c_str());''')


def instrument_speech(source):
    source = MENU["instrument_speech"](source)
    source = '#include <string>\nstd::string mat_test_scan;\nstd::string mat_test_speech;\n' + source
    marker = "    const PrismError status = PRISM_OK;"
    return MENU["replace_once"](source, marker, r'''    mat_test_speech = last_message;
    if (last_message.starts_with("Obiekty.") || last_message.starts_with("Simowie.") || last_message.starts_with("Przejścia."))
        mat_test_scan = last_message;
''' + marker)


def prepare():
    TEST.mkdir(exist_ok=True)
    original = MENU["GAME"]
    for source in (original / "Data").rglob("*"):
        if source.is_file():
            destination = TEST / source.relative_to(original)
            destination.parent.mkdir(exist_ok=True, parents=True)
            if not destination.exists():
                os.link(source, destination)
    card = TEST / "Saves/zapis.dat"
    card.parent.mkdir(exist_ok=True)
    if not card.exists():
        saved_copy = TEST / "card.dat"
        copy2(saved_copy if saved_copy.exists() else original / "Saves/zapis.dat", card)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--tag", choices=("baseline", "candidate", "moved", "ground", "ground-fixed"), default="baseline")
    parser.add_argument("--frames", type=int, default=6870)
    parser.add_argument("--inspect-log", action="store_true")
    args = parser.parse_args()
    executable = TEST / "The Sims 2 - Bezludna Wyspa.exe"
    log = TEST / f"{args.tag}.log"
    if not args.inspect_log:
        prepare()
        menu_window = lambda source: instrument_window(source, ground=args.tag.startswith("ground"))
        MENU["make_executable"].__globals__.update(TEST=TEST, instrument_window=menu_window,
                                                  instrument_ui=instrument_ui, instrument_speech=instrument_speech)
        WORLD["run"].__globals__["TEST"] = TEST
        MENU["make_executable"](executable, extra_sources=(("/native/world.cpp", instrument_world),))
        WORLD["run"](executable, log, args.frames)
    for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith(("[mat-", "[mc]", "[ee] stopped")):
            print(line)
        elif line.startswith(("[world-key]", "[menu-speech]")) and int(line.split()[1]) >= 2900:
            print(line)


if __name__ == "__main__":
    main()
