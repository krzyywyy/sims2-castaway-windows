"""Survey real shelters and exercise native building with a private card."""

from argparse import ArgumentParser
from pathlib import Path
import runpy
from shutil import copy2


HERE = Path(__file__).resolve().parent
SCANNER = runpy.run_path(str(HERE / "scanner_groups_regression.py"))
WORLD = SCANNER["WORLD"]
MENU = SCANNER["MENU"]
FIXTURE = HERE / "shelter-placement-private"


def instrument_window(source, checkpoint=False, furniture=False, resume=False, stock_ui=False, pier=False, home_only=False):
    source = SCANNER["instrument_window"](source)
    source = MENU["replace_once"](source,
        "world_press_frame = frame + (input.key == SDL_SCANCODE_W ? 58 : 8);",
        "world_press_frame = frame + (input.key == SDL_SCANCODE_F ? 435 : input.key == SDL_SCANCODE_W ? 58 : 8);")
    source = ('#include <atomic>\nextern std::atomic<int> shelter_test_roofs;\n'
              'extern std::atomic<int> shelter_test_built;\nextern std::atomic<bool> shelter_test_rescan;\n'
              'extern std::atomic<bool> shelter_test_outdoor;\nextern std::atomic<bool> shelter_test_repair;\n') + source
    begin = source.index("    if (frame >= 3000 && world_index == std::size(world_keys)) {")
    end = source.index("\n#ifdef CASTAWAY_ACCESSIBILITY", begin)
    body = r'''    if (frame >= 3000 && world_index == std::size(world_keys)) {
        static constexpr bool save_checkpoint = false;
        static constexpr bool test_furniture = false;
        static constexpr bool load_checkpoint = false;
        static constexpr bool visit_pier = false;
        static constexpr bool only_home = false;
        static std::uint64_t next = 3070;
        static unsigned stage = 0, steps = 0, islands = 0;
        static bool second_shelter = false;
        const auto act = [&](SDL_Scancode key, unsigned wait = 25, Uint16 mods = 0, bool held = false) {
            send_world_input({frame, key, mods, held});
            next = frame + wait;
        };
        if (frame >= next) {
            const auto context = castaway::ui::keyboard_context();
            const auto focus = castaway::ui::read(true);
            const auto text = castaway::ui::read(false);
            const auto &speech = scanner_test_speech;
            if (stage == 0) {
                if (context.world) {
                    if (visit_pier) {
                        stage = 27;
                        act(SDL_SCANCODE_ESCAPE, 60);
                    } else if (load_checkpoint) {
                        stage = 15;
                        act(SDL_SCANCODE_F8, 145);
                    } else {
                        stage = 1;
                        act(SDL_SCANCODE_PAGEDOWN, 100);
                    }
                } else if (focus == "Wybrano. OK." || focus == "Wybrano. Ok." || focus == "Wybrano. Nie.")
                    act(SDL_SCANCODE_RETURN, 45, 0, true);
                else if (focus == "Wybrano. Tak." && text.find("samouczk") != std::string::npos)
                    act(SDL_SCANCODE_DOWN, 30);
            } else if (stage == 1) {
                const int roofs = shelter_test_roofs.load();
                if (test_furniture && shelter_test_built.load()) {
                    stage = 16;
                    steps = 0;
                    act(SDL_SCANCODE_ESCAPE, 60);
                } else if (roofs > 0) {
                    std::fprintf(stderr, "[shelter-existing] %llu roofs=%d\n", (unsigned long long)frame, roofs);
                    stage = 8;
                } else if (context.world) {
                    stage = 2;
                    act(SDL_SCANCODE_ESCAPE, 60);
                }
            } else if (stage == 2) {
                if (text.starts_with("Pauza.") && focus.find("Plany") != std::string::npos) {
                    stage = 3;
                    steps = 0;
                    act(SDL_SCANCODE_SPACE, 84);
                } else if (steps++ < 15) {
                    act(text.starts_with("Pauza.") ? SDL_SCANCODE_RIGHT : SDL_SCANCODE_ESCAPE, 35);
                } else stage = 8;
            } else if (stage == 3) {
                if (text.starts_with("Plany i pomysły") && focus.find("Plany dachu") != std::string::npos) {
                    std::fprintf(stderr, "[shelter-category] %llu %s\n", (unsigned long long)frame, text.c_str());
                    if (text.find("Niedostępne") == std::string::npos) {
                        stage = 4;
                        steps = 0;
                        act(SDL_SCANCODE_RETURN, 115, 0, true);
                    } else stage = 8;
                } else {
                    static constexpr std::array movement{
                        SDL_SCANCODE_DOWN, SDL_SCANCODE_LEFT, SDL_SCANCODE_DOWN, SDL_SCANCODE_RIGHT,
                        SDL_SCANCODE_RIGHT, SDL_SCANCODE_RIGHT, SDL_SCANCODE_RIGHT, SDL_SCANCODE_DOWN,
                        SDL_SCANCODE_LEFT, SDL_SCANCODE_LEFT, SDL_SCANCODE_LEFT, SDL_SCANCODE_LEFT,
                        SDL_SCANCODE_DOWN, SDL_SCANCODE_RIGHT, SDL_SCANCODE_RIGHT, SDL_SCANCODE_RIGHT,
                        SDL_SCANCODE_RIGHT, SDL_SCANCODE_DOWN, SDL_SCANCODE_LEFT, SDL_SCANCODE_LEFT};
                    if (steps < movement.size()) act(movement[steps++], 28);
                    else stage = 8;
                }
            } else if (stage == 4) {
                if (text.find("Maleńki dach szałasu") != std::string::npos) {
                    std::fprintf(stderr, "[shelter-recipe] %llu %s\n", (unsigned long long)frame, text.c_str());
                    if (text.find("Możesz zbudować") != std::string::npos) {
                        stage = 5;
                        act(SDL_SCANCODE_SPACE, 106);
                    } else stage = 8;
                } else if (steps++ < 12) act(SDL_SCANCODE_DOWN, 34);
                else stage = 8;
            } else if (stage == 5) {
                if (text.find("Tryb układania") != std::string::npos || text.find("Tryb budowania") != std::string::npos) {
                    std::fprintf(stderr, "[shelter-before-home] %llu %s\n", (unsigned long long)frame, text.c_str());
                    stage = 6;
                    steps = 0;
                    act(SDL_SCANCODE_HOME, 130);
                } else {
                    std::fprintf(stderr, "[shelter-placement-unavailable] %llu %s | %s\n",
                        (unsigned long long)frame, text.c_str(), speech.c_str());
                    stage = 8;
                }
            } else if (stage == 6) {
                std::fprintf(stderr, "[shelter-after-home] %llu %s | %s\n",
                    (unsigned long long)frame, text.c_str(), speech.c_str());
                if (text.find("Można ustawić") != std::string::npos || text.find("Znaleziono wolne pole") != std::string::npos) {
                    stage = 7;
                    steps = 0;
                    act(SDL_SCANCODE_RETURN, 135, 0, true);
                } else if (speech.starts_with("Szukam wolnego pola") && steps++ < 10) next = frame + 145;
                else stage = 8;
            } else if (stage == 7) {
                if (context.world) {
                    shelter_test_rescan.store(true);
                    stage = only_home ? 8 : 9;
                    steps = 0;
                    act(SDL_SCANCODE_F3, 125);
                } else if (steps++ < 9) act(SDL_SCANCODE_ESCAPE, 60);
                else stage = 8;
            } else if (stage == 9) {
                if (speech.starts_with("Budowle.") && speech.find("Dach.") != std::string::npos) {
                    std::fprintf(stderr, "[shelter-blueprint] %llu %s\n", (unsigned long long)frame, speech.c_str());
                    stage = 10;
                    act(SDL_SCANCODE_DELETE, 90);
                } else if (steps++ < 12)
                    act(SDL_SCANCODE_PAGEDOWN, 25, speech.starts_with("Budowle.") ? 0 : KMOD_LCTRL);
                else stage = 8;
            } else if (stage == 10) {
                stage = 11;
                steps = 0;
                act(SDL_SCANCODE_E, 34);
            } else if (stage == 11) {
                const auto menu = castaway::world::read_interaction();
                const auto action = menu.substr(0, menu.find(" z "));
                if (action.find("Buduj") != std::string::npos) {
                    std::fprintf(stderr, "[shelter-finish] %llu %s\n", (unsigned long long)frame, menu.c_str());
                    stage = 12;
                    act(SDL_SCANCODE_RETURN, 57);
                } else if (!menu.empty() && steps++ < 5) act(SDL_SCANCODE_DOWN, 30);
                else stage = 8;
            } else if (stage == 12) {
                stage = 13;
                act(SDL_SCANCODE_F, 720, 0, true);
            } else if (stage == 13) {
                shelter_test_rescan.store(true);
                stage = 14;
                act(SDL_SCANCODE_F3, 135);
            } else if (stage == 14) {
                if ((!shelter_test_built.load() || (save_checkpoint && !shelter_test_repair.load())) && steps++ < 5) {
                    stage = 13;
                    next = frame + 225;
                } else {
                    std::fprintf(stderr, "[shelter-checkpoint] %llu built=%d\n", (unsigned long long)frame, shelter_test_built.load());
                    if (test_furniture && shelter_test_built.load()) {
                        steps = 0;
                        stage = 16;
                        act(SDL_SCANCODE_ESCAPE, 60);
                    } else {
                        stage = 8;
                        if (save_checkpoint && shelter_test_built.load()) act(SDL_SCANCODE_F5, 150);
                    }
                }
            } else if (stage == 15) {
                if (context.world) {
                    stage = 1;
                    shelter_test_rescan.store(true);
                    act(SDL_SCANCODE_F3, 110);
                } else if (steps++ < 10) next = frame + 40;
                else stage = 8;
            } else if (stage == 16) {
                if (text.starts_with("Pauza.") && focus.find("Wyposażenie") != std::string::npos) {
                    stage = 17;
                    steps = 0;
                    act(SDL_SCANCODE_SPACE, 84);
                } else if (steps++ < 15)
                    act(text.starts_with("Pauza.") ? SDL_SCANCODE_RIGHT : SDL_SCANCODE_ESCAPE, 35);
                else stage = 8;
            } else if (stage == 17) {
                if (text.starts_with("Wyposażenie.") && text.find("Inne obiekty.") != std::string::npos) {
                    stage = 18;
                    steps = 0;
                } else if (steps++ < 14) act(SDL_SCANCODE_TAB, 34);
                else stage = 8;
            } else if (stage == 18) {
                if (text.find("Radiostacja samolotowa") != std::string::npos) {
                    std::fprintf(stderr, "[shelter-furniture] %llu %s\n", (unsigned long long)frame, text.c_str());
                    stage = 19;
                    act(SDL_SCANCODE_SPACE, 104);
                } else if (steps < 23) {
                    const unsigned step = steps++;
                    act(step < 8 ? SDL_SCANCODE_DOWN : step < 14 ? SDL_SCANCODE_UP : step == 14
                        ? SDL_SCANCODE_RIGHT : SDL_SCANCODE_DOWN, 27);
                } else stage = 8;
            } else if (stage == 19) {
                if (text.find("Tryb układania") != std::string::npos) {
                    shelter_test_outdoor.store(true);
                    stage = 20;
                    next = frame + 30;
                } else stage = 8;
            } else if (stage == 20) {
                std::fprintf(stderr, "[shelter-outdoor-preview] %llu %s\n", (unsigned long long)frame, text.c_str());
                stage = 21;
                act(SDL_SCANCODE_PAGEDOWN, 36);
            } else if (stage == 21) {
                std::fprintf(stderr, "[shelter-selected] %llu %s | %s\n",
                    (unsigned long long)frame, text.c_str(), speech.c_str());
                stage = 26;
                act(SDL_SCANCODE_RETURN, 63);
            } else if (stage == 26) {
                std::fprintf(stderr, "[shelter-outdoor-confirm] %llu %s | %s\n",
                    (unsigned long long)frame, text.c_str(), speech.c_str());
                if (text.find("Tryb układania") != std::string::npos) {
                    stage = 22;
                    act(SDL_SCANCODE_PAGEUP, 36);
                } else stage = 8;
            } else if (stage == 22) {
                std::fprintf(stderr, "[shelter-whole-lot] %llu %s | %s\n",
                    (unsigned long long)frame, text.c_str(), speech.c_str());
                stage = 23;
                act(SDL_SCANCODE_PAGEDOWN, 36);
            } else if (stage == 23) {
                stage = 24;
                steps = 0;
                act(SDL_SCANCODE_HOME, 130);
            } else if (stage == 24) {
                std::fprintf(stderr, "[shelter-furniture-home] %llu %s | %s\n",
                    (unsigned long long)frame, text.c_str(), speech.c_str());
                const bool valid = text.find("Można ustawić") != std::string::npos || text.find("Znaleziono wolne pole") != std::string::npos;
                if (valid || steps >= 5) {
                    if (visit_pier && !second_shelter) {
                        second_shelter = true;
                        stage = 31;
                        act(SDL_SCANCODE_PAGEDOWN, 40);
                    } else if (valid) {
                        stage = 25;
                        steps = 0;
                        act(SDL_SCANCODE_RETURN, 115, 0, true);
                    } else stage = 8;
                } else if (steps++ < 5) next = frame + 100;
                else stage = 8;
            } else if (stage == 25) {
                if (context.world) {
                    shelter_test_rescan.store(true);
                    stage = 8;
                    act(SDL_SCANCODE_F3, 135);
                } else if (steps++ < 12)
                    act(text.find("Tryb chwytania") != std::string::npos ? SDL_SCANCODE_T : SDL_SCANCODE_ESCAPE,
                        60, 0, text.find("Tryb chwytania") != std::string::npos);
                else stage = 8;
            } else if (stage == 27) {
                if (text.starts_with("Pauza.") && focus.find("Mapa wyspy") != std::string::npos) {
                    stage = 28;
                    steps = 0;
                    act(SDL_SCANCODE_SPACE, 60);
                } else if (steps++ < 14)
                    act(text.starts_with("Pauza.") ? SDL_SCANCODE_RIGHT : SDL_SCANCODE_ESCAPE, 35);
                else stage = 8;
            } else if (stage == 28) {
                if (focus == "Wybrano. Tak.") {
                    stage = 29;
                    act(SDL_SCANCODE_RETURN, 252, 0, true);
                } else if (focus == "Wybrano. Nie.") act(SDL_SCANCODE_DOWN, 30);
                else if (steps++ < 14) next = frame + 40;
                else stage = 8;
            } else if (stage == 29) {
                if (text.starts_with("Mapa wyspy.") && text.find("Plaża z przystanią") != std::string::npos) {
                    std::fprintf(stderr, "[shelter-journey] %llu %s\n", (unsigned long long)frame, text.c_str());
                    stage = 30;
                    steps = 0;
                    act(SDL_SCANCODE_RETURN, 450, 0, true);
                } else if (text.starts_with("Mapa wyspy.") && steps++ < 48) {
                    if (islands < 2) {
                        ++islands;
                        act(SDL_SCANCODE_TAB, 45, KMOD_LSHIFT);
                    } else act(SDL_SCANCODE_PAGEDOWN, 30);
                } else if (steps++ < 48) next = frame + 45;
                else stage = 8;
            } else if (stage == 30) {
                if (context.world) {
                    stage = 1;
                    shelter_test_rescan.store(true);
                    act(SDL_SCANCODE_F3, 110);
                } else if (focus == "Wybrano. Tak." || focus.find("Wybrano. OK") != std::string::npos)
                    act(SDL_SCANCODE_RETURN, 60, 0, true);
                else if (steps++ < 12) next = frame + 50;
                else stage = 8;
            } else if (stage == 31) {
                std::fprintf(stderr, "[shelter-second] %llu %s | %s\n",
                    (unsigned long long)frame, text.c_str(), speech.c_str());
                stage = 24;
                steps = 0;
                act(SDL_SCANCODE_HOME, 130);
            } else if (!quit_requested) {
                quit_requested = true;
                SDL_Event event{};
                event.type = SDL_QUIT;
                SDL_PushEvent(&event);
            }
        }
    }'''
    if checkpoint:
        body = body.replace("static constexpr bool save_checkpoint = false;", "static constexpr bool save_checkpoint = true;")
    if furniture:
        body = body.replace("static constexpr bool test_furniture = false;", "static constexpr bool test_furniture = true;")
    if resume:
        body = body.replace("static constexpr bool load_checkpoint = false;", "static constexpr bool load_checkpoint = true;")
    if pier:
        body = body.replace("static constexpr bool visit_pier = false;", "static constexpr bool visit_pier = true;")
    if home_only:
        body = body.replace("static constexpr bool only_home = false;", "static constexpr bool only_home = true;")
    source = source[:begin] + body + source[end:]
    if stock_ui and "castaway::ui::step_placement_shelter(" in source:
        source += "\nnamespace castaway::ui { bool step_placement_shelter(int) { return false; } }\n"
    return source


def instrument_world(source):
    source = ('#include <atomic>\nstd::atomic<int> shelter_test_roofs{};\n'
              'std::atomic<int> shelter_test_built{};\nstd::atomic<bool> shelter_test_rescan{};\n'
              'std::atomic<bool> shelter_test_outdoor{};\nstd::atomic<int> shelter_test_outdoor_col{};\n'
              'std::atomic<int> shelter_test_outdoor_row{};\nstd::atomic<bool> shelter_test_repair{};\n') + source
    computed = "    std::stable_sort(shelters.begin(), shelters.end(), [&](const auto &a, const auto &b) { return distance(a) < distance(b); });"
    if computed in source:
        source = MENU["replace_once"](source, computed, computed + r'''
    std::fprintf(stderr, "[shelter-computed] %llu count=%zu\n", (unsigned long long)ps2::frames_run(), shelters.size());
    for (const auto &shelter : shelters) {
        std::fprintf(stderr, "[shelter-cells] %llu anchor=%d,%d cells=%zu",
            (unsigned long long)ps2::frames_run(), shelter.anchor.column, shelter.anchor.row, shelter.cells.size());
        for (const auto &cell : shelter.cells) std::fprintf(stderr, " %d,%d", cell.column, cell.row);
        std::fputc('\n', stderr);
    }''')
    marker = "    std::stable_sort(items.begin(), items.end(), [](const Item &a, const Item &b) {"
    probe = r'''    static unsigned test_house = 0;
    if (scope == ScanScope::location && (test_house != house_number() || shelter_test_rescan.exchange(false))) {
        test_house = house_number();
        const auto location = area_name(cpu, test_house);
        const auto level = load<Address>(actor + 0xe0);
        std::fprintf(stderr, "[shelter-lot] %llu house=%u grid=%ux%u actor-level=%u player=%.3f,%.3f %s\n",
            (unsigned long long)ps2::frames_run(), test_house, columns, rows, level, player.x, player.y, location.c_str());
        const auto [first, last] = object_registry();
        const auto flags = load<Address>(load<Address>(lot) + 0x20);
        const auto flag_rows = load<unsigned>(flags + 8);
        const auto flag_cols = load<unsigned>(flags + 4);
        const auto flag_table = load<Address>(flags + 0xc);
        const auto tile_flag = [&](Point pt) -> unsigned {
            if (pt.x < 0 || pt.y < 0 || pt.x >= flag_cols || pt.y >= flag_rows) return 0;
            const auto row = load<Address>(flag_table + static_cast<unsigned>(pt.y) * sizeof(Address));
            return load<std::uint8_t>(row + static_cast<unsigned>(pt.x));
        };
        unsigned roofs = 0, floors = 0, built = 0;
        bool offered_repair = false;
        for (auto entry = first; entry < last; entry += sizeof(Address)) {
            const auto item = target_of(load<Address>(entry));
            if (item.id <= 0) continue;
            const auto source = source_name(item.selector);
            const bool roof = source.starts_with("hut_placement_") || source.starts_with("roof_");
            const bool floor = source.starts_with("floor_");
            if (!roof && !floor && source != "electronics_radio_airplane" && !source.starts_with("bed_") && !source.starts_with("wall_") &&
                !source.starts_with("door_")) continue;
            const auto tile = load<Tile>(item.object + 0xc4);
            const auto object_level = load<Address>(item.object + 0xe0);
            if (roof && in_lot(center_of(tile), grid) && object_level == level) ++roofs;
            if (floor && floors++ >= 18) continue;
            const auto anchor = center_of(tile);
            const auto prev = load<Address>(item.object + 0x140);
            const auto definition = load<Address>(item.object+0xe8);
            const auto stage = load<std::int16_t>(load<Address>(item.object+0x5c) + 2);
            const auto bits = tile_flag(anchor);
            if (roof && !prev && object_level == level && (bits & 8)) {
                shelter_test_outdoor_col.store(tile.column >= 128 ? tile.column - 64 : tile.column + 64);
                shelter_test_outdoor_row.store(tile.row);
                ++built;
            }
            std::fprintf(stderr, "[shelter-item] %llu id=%d %s xy=%.3f,%.3f row=%d col=%d level=%u inLot=%d next=%08x prev=%08x kind=%u stage=%d flags=%02x covered=%d\n",
                (unsigned long long)ps2::frames_run(), item.id, source.c_str(), anchor.x, anchor.y, tile.row, tile.column,
                object_level, in_lot(anchor, grid), load<Address>(item.object+0x13c), prev, load<std::uint16_t>(definition+0x12),
                stage, bits, (bits & 8) != 0);
            if (roof && !prev && in_lot(anchor,grid) && !(cpu.pc & ps2::kUnwind)) {
                const auto actions = available_actions(cpu, item.object, actor, false);
                for (const auto &action : actions) {
                    offered_repair = offered_repair || action.index == 1;
                    std::fprintf(stderr, "[shelter-action] %llu id=%d index=%d %s\n",
                        (unsigned long long)ps2::frames_run(),item.id,action.index,action.name.c_str());
                }
            }
        }
        shelter_test_roofs.store(roofs);
        shelter_test_built.store(built);
        shelter_test_repair.store(offered_repair);
        std::fprintf(stderr, "[shelter-survey] %llu roofs=%u floorActors=%u built=%u flags=%08x map=%ux%u\n",
            (unsigned long long)ps2::frames_run(), roofs, floors, built, flags, flag_cols, flag_rows);
    }
'''
    return MENU["replace_once"](source, marker, probe + marker)


def instrument_ui(source):
    source = WORLD["instrument_ui"](source)
    source = ('#include <atomic>\nextern std::atomic<bool> shelter_test_outdoor;\n'
              'extern std::atomic<int> shelter_test_outdoor_col;\nextern std::atomic<int> shelter_test_outdoor_row;\n') + source
    marker = "            search_placement(cpu, reg(17));"
    if marker in source:
        source = MENU["replace_once"](source, marker, marker + r'''
            if (shelter_test_outdoor.load() && active_screen() == Screen::placement) {
                const auto manipulator = reg(17);
                if (pal::load<Address>(manipulator + 0x190) && shelter_test_outdoor.exchange(false)) {
                    const std::array<float, 2> sample{shelter_test_outdoor_col.load() / 16.0f,
                                                      shelter_test_outdoor_row.load() / 16.0f};
                    pal::store(manipulator + 8, sample);
                    cpu.f[1] = std::bit_cast<std::uint32_t>(sample[1]);
                    cpu.r[21].w[0] = 1;
                    std::fprintf(stderr, "[shelter-cursor] %llu exterior %.2f,%.2f\n",
                        (unsigned long long)ps2::frames_run(), sample[0], sample[1]);
                }
            }''')
    origin = "        search.origin = pal::load<std::array<float, 2>>(manipulator + 8);"
    if origin in source:
        source = MENU["replace_once"](source, origin, origin + r'''
        std::fprintf(stderr, "[shelter-search-origin] %llu x=%.3f y=%.3f preview=%d,%d\n",
            (unsigned long long)ps2::frames_run(), search.origin[0], search.origin[1],
            pal::load<int>(manipulator+0x1e0), pal::load<int>(manipulator+0x1dc));''')
    rank = ("        std::stable_sort(search.tiles.begin(), search.tiles.end(), [&](const auto &a, const auto &b) {\n"
            "            return rank(a) < rank(b);\n        });")
    if rank in source:
        source = MENU["replace_once"](source, rank, rank + r'''
        if (!search.tiles.empty()) {
            const auto &first = search.tiles.front();
            std::fprintf(stderr, "[shelter-first-candidate] %llu ref=%.2f,%.2f actor=%.2f,%.2f tile=%d,%d candidates=%zu\n",
                (unsigned long long)ps2::frames_run(), reference[0], reference[1], player[0], player[1],
                first[0], first[1], search.tiles.size());
        }''')
    marker = "            const auto object = pal::load<Address>(manipulator + 0x190);"
    at = source.index("        case placement_checked: {")
    before, during = source[:at], source[at:]
    return before + during.replace(marker, marker + r'''
            static std::uint64_t last_test_preview = 0;
            const auto test_frame = ps2::frames_run();
            if (test_frame - last_test_preview >= 20) {
                last_test_preview = test_frame;
                std::fprintf(stderr, "[shelter-preview] %llu manip=%08x object=%08x native=%u row=%d col=%d\n",
                    (unsigned long long)test_frame, manipulator, object, reg(2),
                    pal::load<int>(manipulator+0x1dc), pal::load<int>(manipulator+0x1e0));
            }''', 1)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--card", type=Path, default=MENU["GAME"] / "Saves/zapis.dat")
    parser.add_argument("--tag", choices=("baseline", "build", "checkpoint", "saved", "candidate", "pier"), default="baseline")
    parser.add_argument("--checkpoint", action="store_true")
    parser.add_argument("--stock-ui", action="store_true")
    parser.add_argument("--furniture", action="store_true")
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--pier", action="store_true")
    parser.add_argument("--home-only", action="store_true")
    parser.add_argument("--frames", type=int, default=5650)
    parser.add_argument("--inspect-log", action="store_true")
    args = parser.parse_args()
    executable = FIXTURE / "The Sims 2 - Bezludna Wyspa.exe"
    log = FIXTURE / f"{args.tag}.log"
    if not args.inspect_log:
        SCANNER["prepare"].__globals__["FIXTURE"] = FIXTURE
        SCANNER["prepare"](args.card)
        make_window = lambda source: instrument_window(source, checkpoint=args.checkpoint,
            furniture=args.furniture or args.pier, resume=args.resume, stock_ui=args.stock_ui, pier=args.pier,
            home_only=args.home_only)
        MENU["make_executable"].__globals__.update(TEST=FIXTURE, instrument_window=make_window,
            instrument_ui=instrument_ui, instrument_speech=SCANNER["instrument_speech"])
        WORLD["run"].__globals__["TEST"] = FIXTURE
        substitutions = []
        if args.stock_ui:
            build = MENU["BUILD"]
            original = next(build.glob("CMakeFiles/ps2run.dir/**/native/ui.cpp.obj"))
            stock_ui = FIXTURE / "ui-stock.obj"
            if not stock_ui.exists():
                copy2(original, stock_ui)
            substitutions.append((original.relative_to(build).as_posix(), stock_ui))
        MENU["make_executable"](executable, extra_objects=substitutions,
            extra_sources=(("/native/world.cpp", instrument_world),), include_ui=not args.stock_ui)
        WORLD["run"](executable, log, args.frames)
    for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith(("[shelter-", "[mc] card use", "[ee] stopped")):
            print(line)
        elif line.startswith(("[world-key]", "[menu-speech]")) and int(line.split()[1]) >= 2800:
            print(line)


if __name__ == "__main__":
    main()
