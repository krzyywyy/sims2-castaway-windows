"""Trace an actual craft station and nearby exit using a private copied save."""

from argparse import ArgumentParser
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
SCANNER = runpy.run_path(str(HERE / "scanner_groups_regression.py"))
WORLD = SCANNER["WORLD"]
MENU = SCANNER["MENU"]
FIXTURE = HERE / "station-portal-private"


def instrument_window(source, journey=False, placement=False, legacy=False, raw_cross=False):
    source = SCANNER["instrument_window"](source)
    raw_guard = "        else if (blocked_confirmation || castaway::ui::reject_placement_confirmation()) {"
    if raw_guard in source:
        source = MENU["replace_once"](source, raw_guard, raw_guard + r'''
            if (!blocked_confirmation)
                std::fprintf(stderr, "[station-pad-veto] %llu raw kCross blocked by placement filter\n",
                    (unsigned long long)ps2::frames_run());''')
    source = ('#include <atomic>\nextern std::atomic<int> portal_test_station;\n'
              'extern std::atomic<int> portal_test_selected;\nextern std::atomic<unsigned> portal_test_house;\n'
              'extern std::atomic<int> portal_test_cursor;\nextern std::atomic<bool> portal_test_rescan;\n'
              'extern std::atomic<unsigned> portal_test_category;\n') + source
    begin = source.index("    if (frame >= 3000 && world_index == std::size(world_keys)) {")
    end = source.index("\n#ifdef CASTAWAY_ACCESSIBILITY", begin)
    body = r'''    if (frame >= 3000 && world_index == std::size(world_keys)) {
        static constexpr bool visit_skull = false;
        static constexpr bool try_placement = false;
        static constexpr bool legacy_placement = false;
        static constexpr bool try_raw_cross = false;
        static std::uint64_t next = 3070;
        static unsigned stage = 0, steps = 0, moves = 0, map_steps = 0, pause_steps = 0, previous_house = 0;
        static bool started_journey = false, legacy_use = false, confirming_passage = false, inventory_checked = false;
        static bool legacy_approached = false;
        static unsigned plan_steps = 0, action_steps = 0;
        const auto act = [&](SDL_Scancode key, unsigned wait = 16, Uint16 mods = 0, bool held = false) {
            send_world_input({frame, key, mods, held});
            next = frame + wait;
        };
        if (frame >= next) {
            const auto context = castaway::ui::keyboard_context();
            const auto focus = castaway::ui::read(true);
            const auto text = castaway::ui::read(false);
            const auto &speech = scanner_test_speech;
            if (stage < 4 && !context.world && !castaway::world::interaction_active()) {
                if (focus == "Wybrano. OK." || focus == "Wybrano. Ok." || focus == "Wybrano. Nie.")
                    act(SDL_SCANCODE_RETURN, 45, 0, true);
                else if (focus == "Wybrano. Tak." && text.find("samouczk") != std::string::npos)
                    act(SDL_SCANCODE_DOWN, 30);
            } else if (stage == 0) {
                stage = 1;
                act(SDL_SCANCODE_PAGEDOWN, 55);
            } else if (stage == 1) {
                const int station = portal_test_station.load();
                if (portal_test_house.load() == previous_house && steps++ < 15) {
                    next = frame + 15;
                } else if (station && station == portal_test_selected.load()) {
                    std::fprintf(stderr, "[station-selected] %llu %s\n", (unsigned long long)frame, speech.c_str());
                    if (legacy_placement && !legacy_approached) {
                        legacy_approached = true;
                        stage = 24;
                        act(SDL_SCANCODE_HOME, 235);
                    } else {
                        stage = 2;
                        act(SDL_SCANCODE_E, 34);
                    }
                } else if (station && steps++ < 36) {
                    static constexpr std::array groups{"Obiekty.", "Budowle.", "Meble i stanowiska.", "Rośliny i jedzenie.",
                        "Surowce.", "Simowie.", "Zwierzęta.", "Przejścia."};
                    const auto group = portal_test_category.load();
                    const bool item_group = group < groups.size() && speech.starts_with(groups[group]);
                    act(SDL_SCANCODE_PAGEDOWN, 18, item_group ? 0 : KMOD_LCTRL);
                } else if (!station && visit_skull && !started_journey) {
                    started_journey = true;
                    previous_house = portal_test_house.load();
                    stage = 6;
                    act(SDL_SCANCODE_ESCAPE, 60);
                } else if (!station && try_placement && !legacy_use && portal_test_house.load() == 10) {
                    stage = 10;
                    act(SDL_SCANCODE_ESCAPE, 54);
                } else {
                    std::fprintf(stderr, "[station-failure] %llu nearest station %d did not become selectable\n",
                        (unsigned long long)frame, station);
                    stage = 5;
                }
            } else if (stage == 2) {
                const auto menu = castaway::world::read_interaction();
                if (!menu.empty() && castaway::world::interaction_active()) {
                    const auto focused = menu.substr(0, menu.find(" z "));
                    const bool preferred = focused.find("Włącz") != std::string::npos || focused.find("Odtwarzaj") != std::string::npos ||
                                           focused.find("Rozpal") != std::string::npos || focused.find("Wytwórz") != std::string::npos;
                    if (legacy_placement && !preferred && action_steps++ < 4) {
                        act(SDL_SCANCODE_DOWN, 30);
                    } else {
                        std::fprintf(stderr, "[station-menu] %llu %s\n", (unsigned long long)frame, menu.c_str());
                        stage = 4;
                        act(SDL_SCANCODE_RETURN, 360);
                    }
                } else if ((speech.starts_with("Podejdź bliżej") || speech.starts_with("Sim jest zajęty")) && moves++ < 3) {
                    stage = 3;
                    act(SDL_SCANCODE_DELETE, 69);
                } else {
                    std::fprintf(stderr, "[station-failure] %llu E: %s\n", (unsigned long long)frame, speech.c_str());
                    stage = 5;
                }
            } else if (stage == 3) {
                stage = 2;
                act(SDL_SCANCODE_E, 34);
            } else if (stage == 4) {
                std::fprintf(stderr, "[station-after] %llu %s | %s\n", (unsigned long long)frame,
                    text.c_str(), speech.c_str());
                stage = legacy_placement && legacy_use && !confirming_passage ? 17 : 5;
            } else if (stage == 6) {
                if (text.starts_with("Pauza.") && focus.find("Mapa wyspy") != std::string::npos) {
                    stage = 7;
                    act(SDL_SCANCODE_SPACE, 60);
                } else if (pause_steps++ < 12) {
                    if (text.starts_with("Pauza.")) act(SDL_SCANCODE_RIGHT, 25);
                    else if (focus.find("Wybrano. OK") != std::string::npos)
                        act(SDL_SCANCODE_RETURN, 45, 0, true);
                    else act(SDL_SCANCODE_ESCAPE, 60);
                } else stage = 5;
            } else if (stage == 7) {
                if (focus == "Wybrano. Tak.") {
                    stage = 8;
                    act(SDL_SCANCODE_RETURN, 240, 0, true);
                } else if (focus == "Wybrano. Nie.") act(SDL_SCANCODE_DOWN, 30);
                else if (text.starts_with("Mapa wyspy.")) stage = 8;
                else if (pause_steps++ < 20) next = frame + 40;
                else stage = 5;
            } else if (stage == 8) {
                if (text.starts_with("Mapa wyspy.") && focus.find("Dżungla Kamiennej Czaszki") != std::string::npos) {
                    std::fprintf(stderr, "[station-journey] %llu %s\n", (unsigned long long)frame, text.c_str());
                    stage = 9;
                    act(SDL_SCANCODE_RETURN, 380, 0, true);
                } else if (text.starts_with("Mapa wyspy.") && map_steps < 42) {
                    if (map_steps++ % 15 == 0) act(SDL_SCANCODE_TAB, 36, KMOD_LSHIFT);
                    else act(SDL_SCANCODE_PAGEDOWN, 24);
                } else if (map_steps++ < 42) next = frame + 45;
                else stage = 5;
            } else if (stage == 9) {
                if (context.world) {
                    stage = 0;
                    steps = 0;
                    next = frame + 100;
                } else if (focus == "Wybrano. Tak." || focus.find("Wybrano. OK") != std::string::npos)
                    act(SDL_SCANCODE_RETURN, 60, 0, true);
                else if (focus == "Wybrano. Nie.") act(SDL_SCANCODE_DOWN, 45);
                else if (map_steps++ < 60) next = frame + 65;
                else stage = 5;
            } else if (stage == 10) {
                const auto tab = inventory_checked ? "Plany" : "Wyposażenie";
                if (text.starts_with("Pauza.") && focus.find(tab) != std::string::npos) {
                    stage = inventory_checked ? 11 : 21;
                    plan_steps = 0;
                    act(SDL_SCANCODE_SPACE, 84);
                } else if (plan_steps++ < 14) {
                    act(text.starts_with("Pauza.") ? SDL_SCANCODE_RIGHT : SDL_SCANCODE_ESCAPE, 34);
                } else stage = 17;
            } else if (stage == 11) {
                if (text.starts_with("Plany i pomysły") && focus.find("Plany palenisk i pieców") != std::string::npos &&
                    focus.find("Niedostępne") == std::string::npos) {
                    std::fprintf(stderr, "[station-plans] %llu %s\n", (unsigned long long)frame, text.c_str());
                    stage = 12;
                    plan_steps = 0;
                    act(SDL_SCANCODE_RETURN, 115, 0, true);
                } else if (plan_steps < 25) {
                    act(plan_steps++ % 5 == 4 ? SDL_SCANCODE_DOWN : SDL_SCANCODE_RIGHT, 26);
                } else stage = 17;
            } else if (stage == 12) {
                if (text.find("Palenisko improwizowane") != std::string::npos) {
                    std::fprintf(stderr, "[station-recipe] %llu %s\n", (unsigned long long)frame, text.c_str());
                    if (text.find("Możesz zbudować") != std::string::npos || text.find("Możesz wykonać") != std::string::npos) {
                        stage = 13;
                        act(SDL_SCANCODE_SPACE, 93);
                    } else stage = 17;
                } else if (plan_steps < 12) {
                    act(plan_steps++ < 6 ? SDL_SCANCODE_DOWN : SDL_SCANCODE_RIGHT, 32);
                } else stage = 17;
            } else if (stage == 13) {
                if (text.find("Tryb układania") != std::string::npos) {
                    portal_test_cursor.store(1);
                    stage = 14;
                    next = frame + 32;
                } else stage = 17;
            } else if (stage == 14) {
                std::fprintf(stderr, "[station-place-before] %llu %s\n", (unsigned long long)frame, text.c_str());
                stage = 15;
                act(SDL_SCANCODE_RETURN, 70, 0, true);
            } else if (stage == 15) {
                std::fprintf(stderr, "[station-place-after] %llu %s | %s\n", (unsigned long long)frame, text.c_str(), speech.c_str());
                if (text.find("Tryb układania") != std::string::npos) {
                    stage = 25;
                    act(SDL_SCANCODE_SPACE, 70);
                } else stage = 17;
            } else if (stage == 16) {
                std::fprintf(stderr, "[station-place-home] %llu %s | %s\n", (unsigned long long)frame, text.c_str(), speech.c_str());
                stage = 17;
                if (text.find("Można ustawić") != std::string::npos || text.find("Znaleziono wolne pole") != std::string::npos)
                    act(SDL_SCANCODE_RETURN, 85, 0, true);
            } else if (stage == 17) {
                if (context.world) {
                    stage = 18;
                    plan_steps = 0;
                    portal_test_rescan.store(true);
                    act(SDL_SCANCODE_F3, 85);
                } else if (plan_steps < 16) {
                    const bool stock_grab_exit = text.find("Tryb chwytania") != std::string::npos && plan_steps % 2 == 1;
                    ++plan_steps;
                    act(stock_grab_exit ? SDL_SCANCODE_T : SDL_SCANCODE_ESCAPE, 60, 0, stock_grab_exit);
                }
                else stage = 5;
            } else if (stage == 18) {
                if (speech.starts_with("Przejścia. Zachodnie równiny nadrzeczne.")) {
                    stage = 19;
                    act(SDL_SCANCODE_DELETE, 102);
                } else if (plan_steps++ < 12) act(SDL_SCANCODE_PAGEDOWN, 28, KMOD_LCTRL);
                else stage = 5;
            } else if (stage == 19) {
                if (legacy_placement && !legacy_use) {
                    legacy_use = true;
                    stage = 0;
                    steps = 0;
                    next = frame + 40;
                } else {
                    stage = 20;
                    act(SDL_SCANCODE_E, 34);
                }
            } else if (stage == 20) {
                const auto menu = castaway::world::read_interaction();
                std::fprintf(stderr, "[station-explicit-exit] %llu %s | %s\n", (unsigned long long)frame, menu.c_str(), speech.c_str());
                if (menu.find("Przejdź") != std::string::npos) {
                    confirming_passage = true;
                    stage = 4;
                    act(SDL_SCANCODE_RETURN, 650);
                } else stage = 5;
            } else if (stage == 21) {
                if (text.starts_with("Wyposażenie.") && text.find("Inne obiekty.") != std::string::npos) {
                    stage = 22;
                    plan_steps = 0;
                } else if (plan_steps++ < 14) act(SDL_SCANCODE_TAB, 34);
                else stage = 23;
            } else if (stage == 22) {
                if (text.find("Radiostacja samolotowa") != std::string::npos || text.find("Grzechotka") != std::string::npos) {
                    std::fprintf(stderr, "[station-inventory] %llu %s\n", (unsigned long long)frame, text.c_str());
                    stage = 13;
                    act(SDL_SCANCODE_SPACE, 96);
                } else if (plan_steps < 23) {
                    const unsigned step = plan_steps++;
                    act(step < 8 ? SDL_SCANCODE_DOWN : step < 14 ? SDL_SCANCODE_UP : step == 14
                        ? SDL_SCANCODE_RIGHT : SDL_SCANCODE_DOWN, 27);
                } else {
                    std::fprintf(stderr, "[station-inventory-unavailable] %llu %s\n", (unsigned long long)frame, text.c_str());
                    plan_steps = 0;
                    stage = 23;
                }
            } else if (stage == 23) {
                if (text.starts_with("Pauza.")) {
                    inventory_checked = true;
                    stage = 10;
                    plan_steps = 0;
                } else if (plan_steps++ < 28) act(SDL_SCANCODE_ESCAPE, 49);
                else stage = 17;
            } else if (stage == 24) {
                std::fprintf(stderr, "[station-after-home] %llu %s\n", (unsigned long long)frame, speech.c_str());
                stage = 2;
                act(SDL_SCANCODE_E, 34);
            } else if (stage == 25) {
                std::fprintf(stderr, "[station-place-space] %llu %s | %s\n", (unsigned long long)frame, text.c_str(), speech.c_str());
                if (text.find("Tryb układania") != std::string::npos) {
                    if (try_raw_cross) {
                        std::fprintf(stderr, "[station-input] %llu raw kCross queued through pad sampler\n",
                            (unsigned long long)frame);
                        press_from_keyboard(SDL_SCANCODE_UNKNOWN, kCross);
                        stage = 26;
                        next = frame + 70;
                    } else {
                        stage = 16;
                        act(SDL_SCANCODE_HOME, 130);
                    }
                } else stage = 17;
            } else if (stage == 26) {
                std::fprintf(stderr, "[station-place-native] %llu %s | %s\n", (unsigned long long)frame, text.c_str(), speech.c_str());
                if (text.find("Tryb układania") != std::string::npos) {
                    stage = 16;
                    act(SDL_SCANCODE_HOME, 130);
                } else stage = 17;
            } else if (!quit_requested) {
                quit_requested = true;
                SDL_Event event{};
                event.type = SDL_QUIT;
                SDL_PushEvent(&event);
            }
        }
    }'''
    if journey:
        body = body.replace("static constexpr bool visit_skull = false;", "static constexpr bool visit_skull = true;")
    if placement:
        body = body.replace("static constexpr bool try_placement = false;", "static constexpr bool try_placement = true;")
    if legacy:
        body = body.replace("static constexpr bool legacy_placement = false;", "static constexpr bool legacy_placement = true;")
    if raw_cross:
        body = body.replace("static constexpr bool try_raw_cross = false;", "static constexpr bool try_raw_cross = true;")
    return source[:begin] + body + source[end:]


def instrument_world(source):
    replace = MENU["replace_once"]
    source = ('#include <atomic>\nstd::atomic<int> portal_test_station{};\n'
              'std::atomic<int> portal_test_selected{};\nstd::atomic<unsigned> portal_test_house{};\n'
              'std::atomic<bool> portal_test_rescan{};\nstd::atomic<unsigned> portal_test_category{};\n') + source
    if "    if (using_object) cpu.r[2].d[0] = 1;" in source:
        source = replace(source, "    if (using_object) cpu.r[2].d[0] = 1;", r'''    if (using_object) {
        static std::uint64_t last_test_block = 0;
        const auto frame = ps2::frames_run();
        if (frame - last_test_block >= 15) {
            last_test_block = frame;
            std::fprintf(stderr, "[station-passive-veto] %llu house=%u portal=%d\n",
                (unsigned long long)frame, house_number(), target_of(portal).id);
        }
        cpu.r[2].d[0] = 1;
    }''')
    elif "    if (using_object) {\n        deferred_passages.push_back({portal, actor, grid, radius});" in source:
        marker = "    if (using_object) {\n        deferred_passages.push_back({portal, actor, grid, radius});"
        source = replace(source, marker, marker + r'''
        std::fprintf(stderr, "[station-passive-veto] %llu house=%u portal=%d radius=%.2f\n",
            (unsigned long long)ps2::frames_run(), house_number(), portal.id, radius);''')
    marker = "        case passive_passage_trigger:\n            keep_passage_for_interaction(cpu);\n            break;"
    if marker in source:
        source = replace(source, marker, r'''        case passive_passage_trigger: {
            const auto before = cpu.r[2].w[0];
            keep_passage_for_interaction(cpu);
            if (!before && house_number() == 10 && cpu.r[22].w[0] == load<Address>(selected_sim) &&
                load<Address>(cpu.r[17].w[0]) == passage_vtable) {
                const auto frame = ps2::frames_run();
                const auto portal = target_of(cpu.r[19].w[0]);
                static std::uint64_t last_test_branch = 0;
                if (frame - last_test_branch >= 15) {
                    last_test_branch = frame;
                    std::fprintf(stderr, "[station-passive-branch] %llu route=%08x portal=%d v0=%u->%u\n",
                        (unsigned long long)frame, cpu.r[17].w[0], portal.id, before, cpu.r[2].w[0]);
                }
            }
            break;
        }''')
    result = "    const auto &item = *scanner.selection;"
    source = replace(source, result, result + "\n    portal_test_selected.store(item.target.id);")
    marker = "    std::stable_sort(items.begin(), items.end(), [](const Item &a, const Item &b) {"
    source = replace(source, marker, r'''    static unsigned test_house = 0;
    if (scope == ScanScope::location && (test_house != house_number() || portal_test_rescan.exchange(false))) {
        test_house = house_number();
        float best = std::numeric_limits<float>::max();
        portal_test_station.store(0);
        const auto location = area_name(cpu, test_house);
        std::fprintf(stderr, "[station-lot] %llu house=%u player=%.3f,%.3f %s\n",
            (unsigned long long)ps2::frames_run(), test_house, player.x, player.y, location.c_str());
        for (const auto &passage : passages) {
            const auto label = area_name(cpu, passage.house);
            std::fprintf(stderr, "[station-portal] %llu id=%d house=%u xy=%.3f,%.3f trigger=%.3f notice=%.3f %s\n",
                (unsigned long long)ps2::frames_run(), passage.target.id, passage.house, passage.position.x,
                passage.position.y, passage.trigger, passage.notice, label.c_str());
        }
        for (const auto &item : items) {
            const auto source = source_name(item.target.selector);
            if (!source.starts_with("crafting_workbench_") && !source.starts_with("firepit_") &&
                source.find("radio") == std::string::npos && item.name.find("Radio") == std::string::npos) continue;
            const auto pos = target_position(item, grid);
            if (!pos) continue;
            auto margin = std::numeric_limits<float>::max();
            int neighbor = 0;
            for (const auto &passage : passages) {
                const float distance = distance_between(*pos, passage.position) - passage.trigger;
                if (distance < margin) {
                    margin = distance;
                    neighbor = passage.target.id;
                }
            }
            std::fprintf(stderr, "[station-object] %llu id=%d %s xy=%.3f,%.3f distance=%.3f exit=%d margin=%.3f %s\n",
                (unsigned long long)ps2::frames_run(), item.target.id, source.c_str(), pos->x, pos->y, item.distance,
                neighbor, margin, item.name.c_str());
            if (margin < best) {
                portal_test_category.store(static_cast<unsigned>(item.category));
                portal_test_station.store(item.target.id);
                best = margin;
            }
        }
        const auto [first, last] = object_registry();
        for (auto entry = first; entry < last; entry += sizeof(Address)) {
            const auto target = target_of(load<Address>(entry));
            if (target.id <= 0) continue;
            const auto source = source_name(target.selector);
            if (!source.starts_with("crafting_workbench_") && !source.starts_with("firepit_") &&
                source.find("radio") == std::string::npos) continue;
            const auto tile = load<Tile>(target.object + 0xc4);
            std::fprintf(stderr, "[station-registry] %llu %d %s tile=%d,%d level=%u\n",
                (unsigned long long)ps2::frames_run(), target.id, source.c_str(), tile.column, tile.row,
                load<Address>(target.object + 0xe0));
        }
        portal_test_house.store(test_house);
    }
''' + marker)
    marker = "    const auto &action = *request.action;"
    source = replace(source, marker, marker + r'''
        std::fprintf(stderr, "[station-confirm] %llu house=%u id=%d source=%s action=%d is_passage=%d pos=%.2f,%.2f gap=%.2f %s\n",
            (unsigned long long)ps2::frames_run(), house_number(), item.target.id, source_name(item.target.selector).c_str(),
            action.index, item.passive_passage, player.x, player.y, gap, action.name.c_str());''')
    marker = "    const bool changed_house = house != last_house_number;"
    source = replace(source, marker, marker + r'''
    if (changed_house)
        std::fprintf(stderr, "[station-transition] %llu %u -> %u\n",
            (unsigned long long)ps2::frames_run(), last_house_number, house);''')
    marker = "    check_relocation(cpu, actor, grid, position);"
    return replace(source, marker, r'''    if (portal_test_station.load() && ps2::frames_run() % 30 == 0) {
        const auto passages = registered_passages(grid, actor);
        std::fprintf(stderr, "[station-motion] %llu house=%u xy=%.3f,%.3f busy=%d inside=%d\n",
            (unsigned long long)ps2::frames_run(), house_number(), position.x, position.y,
            sim_is_busy(actor), inside_passage(position, passages));
    }
''' + marker)


def instrument_ui(source, legacy=False):
    source = WORLD["instrument_ui"](source)
    source = '#include <atomic>\nstd::atomic<int> portal_test_cursor{};\nbool portal_test_cursor_trace = false;\n' + source
    marker = "            search_placement(cpu, reg(17));"
    source = MENU["replace_once"](source, marker, marker + r'''
            if (portal_test_cursor.load() && active_screen() == Screen::placement) {
                const auto manipulator = reg(17);
                if (pal::load<Address>(manipulator + 0x68) == grab_manipulator_vtable &&
                    pal::load<Address>(manipulator + 0x190) && portal_test_cursor.exchange(0)) {
                    // Set only the private cursor, then go through ordinary previews and keyboard confirmation.
                    const std::array<float, 2> sample{38.5f, 23.5f};
                    portal_test_cursor_trace = true;
                    pal::store(manipulator + 8, sample);
                    cpu.f[1] = std::bit_cast<std::uint32_t>(sample[1]);
                    cpu.r[21].w[0] = 1;
                    std::fprintf(stderr, "[station-cursor] forced preview %.1f,%.1f\n", sample[0], sample[1]);
                }
            }''')
    marker = "            if (reg(2) && world::placement_overlaps_passage(object, row, column)) cpu.r[2].d[0] = 0;"
    if marker in source:
        source = MENU["replace_once"](source, marker, r'''            if (portal_test_cursor_trace) {
                const std::array<int, 3> signature{row, column, static_cast<int>(reg(2))};
                static std::array<int, 3> previous{};
                if (previous != signature) {
                    previous = signature;
                    std::fprintf(stderr, "[station-placement-check] %llu row=%d column=%d stock=%u guard=%d\n",
                        (unsigned long long)ps2::frames_run(), row, column, reg(2),
                        world::placement_overlaps_passage(object, row, column));
                }
            }
''' + marker)
    marker = "            const auto column = pal::load<int>(object + 0xc8);"
    if marker in source:
        source = MENU["replace_once"](source, marker, marker + r'''
            if (portal_test_cursor_trace)
                std::fprintf(stderr, "[station-placement-commit] %llu object=%08x row=%d column=%d stock=%u guard=%d\n",
                    (unsigned long long)ps2::frames_run(), object, row, column, reg(2),
                    world::placement_overlaps_passage(object, row, column));''')
    marker = "            const auto object_column = pal::load<int>(object + 0xc8);"
    if marker in source:
        source = MENU["replace_once"](source, marker, marker + r'''
            if (portal_test_cursor_trace)
                std::fprintf(stderr, "[station-placement-commit] %llu object=%08x row=%d column=%d object_tile=%d,%d guard=%d,%d\n",
                    (unsigned long long)ps2::frames_run(), object, row, column, object_row, object_column,
                    world::placement_overlaps_passage(object, row, column),
                    world::placement_overlaps_passage(object, object_row, object_column));''')
    marker = "        case placement_commit: {"
    if marker in source:
        source = MENU["replace_once"](source, marker, marker + r'''
            if (portal_test_cursor_trace)
                std::fprintf(stderr, "[station-commit-registers] %llu pc=%08x v0=%08x s0=%08x s1=%08x\n",
                    (unsigned long long)ps2::frames_run(), pc, reg(2), reg(16), reg(17));''')
    if legacy:
        condition = "if (reg(2) && world::placement_overlaps_passage(object, row, column))"
        assert source.count(condition) in (1, 2)
        source = source.replace(condition, "if (false)")
        new_commit = ("            if (!world::placement_overlaps_passage(object, row, column) &&\n"
                      "                !world::placement_overlaps_passage(object, object_row, object_column)) break;")
        if new_commit in source:
            source = MENU["replace_once"](source, new_commit, "            break;")
        source = MENU["replace_once"](source,
            "            const auto blocked = world::placement_overlaps_passage(object, row, column);",
            "            const bool blocked = false;")
    return source


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--card", type=Path, default=MENU["GAME"] / "Saves/zapis.dat")
    parser.add_argument("--tag", choices=("baseline", "candidate", "backup", "journey", "inventory", "final", "legacy", "guarded", "keyboard"), default="baseline")
    parser.add_argument("--journey", action="store_true")
    parser.add_argument("--place", action="store_true")
    parser.add_argument("--legacy-placement", action="store_true")
    parser.add_argument("--probe-native", action="store_true")
    parser.add_argument("--frames", type=int, default=4800)
    parser.add_argument("--inspect-log", action="store_true")
    args = parser.parse_args()
    executable = FIXTURE / "The Sims 2 - Bezludna Wyspa.exe"
    log = FIXTURE / f"{args.tag}.log"
    if not args.inspect_log:
        SCANNER["prepare"].__globals__["FIXTURE"] = FIXTURE
        SCANNER["prepare"](args.card)
        placement = args.place or args.legacy_placement
        make_window = lambda source: instrument_window(source, journey=args.journey or placement,
            placement=placement, legacy=args.legacy_placement, raw_cross=args.probe_native)
        make_ui = lambda source: instrument_ui(source, legacy=args.legacy_placement)
        MENU["make_executable"].__globals__.update(TEST=FIXTURE, instrument_window=make_window,
            instrument_ui=make_ui, instrument_speech=SCANNER["instrument_speech"])
        WORLD["run"].__globals__["TEST"] = FIXTURE
        MENU["make_executable"](executable, extra_sources=(("/native/world.cpp", instrument_world),))
        WORLD["run"](executable, log, args.frames)
    for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith(("[station-", "[mc] card use", "[ee] stopped")):
            print(line)
        elif line.startswith(("[world-key]", "[menu-speech]")) and int(line.split()[1]) >= 2800:
            print(line)


if __name__ == "__main__":
    main()
