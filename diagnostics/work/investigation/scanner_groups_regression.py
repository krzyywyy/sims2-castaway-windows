"""Exercise the full-location Polish scanner with a copied card and silent SDL."""

from argparse import ArgumentParser
import os
from pathlib import Path
import runpy
from shutil import copy2


HERE = Path(__file__).resolve().parent
WORLD = runpy.run_path(str(HERE / "world_after_load_regression.py"))
MENU = WORLD["MENU"]
FIXTURE = HERE / "scanner-groups-private"


def instrument_window(source, try_roof=False):
    source = WORLD["instrument_window"](source)
    source = '#include <string>\nextern std::string scanner_test_speech;\n' + source
    begin = source.index("    static constexpr WorldInput world_keys[]{")
    end = source.index("    static std::size_t world_index", begin)
    source = source[:begin] + r'''    static constexpr WorldInput world_keys[]{
        {220, SDL_SCANCODE_DOWN}, {260, SDL_SCANCODE_DOWN}, {300, SDL_SCANCODE_DOWN},
        {340, SDL_SCANCODE_DOWN}, {380, SDL_SCANCODE_DOWN}, {420, SDL_SCANCODE_DOWN},
        {460, SDL_SCANCODE_DOWN}, {500, SDL_SCANCODE_DOWN}, {540, SDL_SCANCODE_DOWN},
        {580, SDL_SCANCODE_DOWN}, {1269, SDL_SCANCODE_RETURN, 0, true},
        {1711, SDL_SCANCODE_RETURN, 0, true}, {1847, SDL_SCANCODE_P, 0, true},
        {2138, SDL_SCANCODE_RETURN, 0, true}, {2312, SDL_SCANCODE_RETURN, 0, true},
        {2414, SDL_SCANCODE_RETURN, 0, true}, {2550, SDL_SCANCODE_RETURN, 0, true}
    };
''' + source[end:]
    source = MENU["replace_once"](source, "world_press_frame = frame + 8;",
                                  "world_press_frame = frame + (input.key == SDL_SCANCODE_W ? 58 : 8);")
    begin = source.index("    if (frame >= 4240) {")
    end = source.index("\n#ifdef CASTAWAY_ACCESSIBILITY", begin)
    exercise = r'''    if (frame >= 3000 && world_index == std::size(world_keys)) {
        static constexpr bool place_roof = false;
        static std::uint64_t next = 3000, world_since = 0;
        static unsigned stage = 0, category_steps = 0, nearby_steps = 0, moves = 0, plan_steps = 0;
        static std::string first_category;
        static bool checked_distance = false;
        const auto act = [&](SDL_Scancode key, unsigned wait = 16, Uint16 mods = 0, bool held = false) {
            send_world_input({frame, key, mods, held});
            next = frame + wait;
        };
        if (frame >= next) {
            const auto context = castaway::ui::keyboard_context();
            const auto focus = castaway::ui::read(true);
            const auto text = castaway::ui::read(false);
            const auto &speech = scanner_test_speech;
            const auto period = speech.find('.');
            const auto heading = speech.substr(0, period);
            const auto position = speech.find("Odległość ");
            const auto distance = position == std::string::npos ? -1.0f :
                std::strtof(speech.c_str() + position + std::string_view("Odległość ").size(), nullptr);
            if (stage < 9 && !context.world && !castaway::world::interaction_active()) {
                world_since = 0;
                if (focus == "Wybrano. OK." || focus == "Wybrano. Ok." || focus == "Wybrano. Nie.") {
                    act(SDL_SCANCODE_RETURN, 45, 0, true);
                } else if (focus == "Wybrano. Tak." &&
                           (text.find("wskazówk") != std::string::npos || text.find("samouczk") != std::string::npos ||
                            text.find("Moneywell") != std::string::npos)) {
                    act(SDL_SCANCODE_DOWN, 30);
                }
            } else if (stage == 0) {
                if (!world_since) world_since = frame;
                if (frame >= world_since + 45) {
                    stage = 1;
                    act(SDL_SCANCODE_PAGEDOWN, 36);
                }
            } else if (stage == 1) {
                if (distance >= 0.0f) {
                    if (first_category.empty()) first_category = heading;
                    else if (heading == first_category && category_steps > 1) {
                        stage = 3;
                        act(SDL_SCANCODE_PAGEUP, 24, KMOD_LCTRL);
                    }
                    if (stage == 1 && !checked_distance && distance >= 5.0f) {
                        checked_distance = true;
                        stage = 2;
                        act(SDL_SCANCODE_E, 30);
                    }
                }
                if (stage == 1 && category_steps++ < 10) act(SDL_SCANCODE_PAGEDOWN, 24, KMOD_LCTRL);
                else if (stage == 1) stage = 3;
            } else if (stage == 2) {
                std::fprintf(stderr, "[scanner-check] %llu far E: %s\n", (unsigned long long)frame, speech.c_str());
                stage = 1;
                ++category_steps;
                act(castaway::world::interaction_active() ? SDL_SCANCODE_ESCAPE : SDL_SCANCODE_PAGEDOWN,
                    26, castaway::world::interaction_active() ? 0 : KMOD_LCTRL);
            } else if (stage == 3) {
                stage = 4;
                act(SDL_SCANCODE_F3, 700);
            } else if (stage == 4) {
                stage = 5;
                act(SDL_SCANCODE_PAGEDOWN, 32, KMOD_LCTRL);
            } else if (stage == 5) {
                const bool candidate = (heading == "Rośliny i jedzenie" || heading == "Meble i stanowiska" ||
                    heading == "Budowle" || speech.find("Palma") != std::string::npos) && distance >= 0.0f;
                if (candidate) {
                    stage = 6;
                    act(SDL_SCANCODE_DELETE, 54);
                } else if (nearby_steps++ < 12) {
                    act(SDL_SCANCODE_PAGEDOWN, 23, nearby_steps < 8 ? KMOD_LCTRL : 0);
                } else {
                    stage = 8;
                }
            } else if (stage == 6) {
                if (speech.starts_with("Sim jest zajęty") && moves++ < 2) {
                    act(SDL_SCANCODE_DELETE, 104);
                } else if (speech.starts_with("Sim jest zajęty")) {
                    stage = 15;
                    act(SDL_SCANCODE_END, 25);
                } else {
                    stage = 7;
                    act(SDL_SCANCODE_E, 20);
                }
            } else if (stage == 7) {
                const auto menu = castaway::world::read_interaction();
                const bool opened = castaway::world::interaction_active() && !menu.empty();
                std::fprintf(stderr, "[scanner-check] %llu near E open=%d: %s\n", (unsigned long long)frame, opened,
                    menu.empty() ? speech.c_str() : menu.c_str());
                stage = 8;
                if (opened) act(SDL_SCANCODE_ESCAPE, 45);
            } else if (stage == 8 && place_roof) {
                stage = 9;
                act(SDL_SCANCODE_ESCAPE, 45);
            } else if (stage == 9) {
                if (text.starts_with("Pauza.") && focus.find("Plany") != std::string::npos) {
                    stage = 10;
                    plan_steps = 0;
                    act(SDL_SCANCODE_SPACE, 66);
                } else if (plan_steps++ < 15) {
                    act(text.starts_with("Pauza.") ? SDL_SCANCODE_RIGHT : SDL_SCANCODE_ESCAPE, 30);
                } else stage = 16;
            } else if (stage == 10) {
                if (focus.find("dach") != std::string::npos && focus.find("Niedost") == std::string::npos &&
                    focus.find("niedost") == std::string::npos) {
                    std::fprintf(stderr, "[scanner-roof-plan] %llu %s\n", (unsigned long long)frame, text.c_str());
                    stage = 11;
                    plan_steps = 0;
                    act(SDL_SCANCODE_RETURN, 82, 0, true);
                } else if (plan_steps < 22) {
                    const auto column = plan_steps++ % 6;
                    act(column == 5 ? SDL_SCANCODE_DOWN : plan_steps <= 6 || plan_steps > 12
                        ? SDL_SCANCODE_RIGHT : SDL_SCANCODE_LEFT, 24);
                } else {
                    std::fprintf(stderr, "[scanner-roof-unavailable] %llu no selectable roof category in this save: %s\n",
                        (unsigned long long)frame, text.c_str());
                    stage = 16;
                }
            } else if (stage == 11) {
                if (focus.find("dach") != std::string::npos && !text.starts_with("Plany i pomysły")) {
                    std::fprintf(stderr, "[scanner-roof-recipe] %llu %s\n", (unsigned long long)frame, text.c_str());
                    stage = 12;
                    plan_steps = 0;
                    act(SDL_SCANCODE_RETURN, 110, 0, true);
                } else if (plan_steps++ < 10) {
                    act(SDL_SCANCODE_DOWN, 30);
                } else {
                    std::fprintf(stderr, "[scanner-roof-unavailable] %llu no roof recipe opened: %s\n",
                        (unsigned long long)frame, text.c_str());
                    stage = 16;
                }
            } else if (stage == 12) {
                if (text.find("Tryb układania") != std::string::npos || text.find("Tryb budowania") != std::string::npos) {
                    std::fprintf(stderr, "[scanner-roof-placement] %llu %s\n", (unsigned long long)frame, text.c_str());
                    if (text.find("Można ustawić") != std::string::npos || text.find("Znaleziono wolne pole") != std::string::npos) {
                        stage = 13;
                        plan_steps = 0;
                        act(SDL_SCANCODE_SPACE, 95);
                    } else if (plan_steps++ < 2) act(SDL_SCANCODE_HOME, 120);
                    else stage = 16;
                } else {
                    std::fprintf(stderr, "[scanner-roof-unavailable] %llu %s | %s\n",
                        (unsigned long long)frame, text.c_str(), speech.c_str());
                    stage = 16;
                }
            } else if (stage == 13) {
                if (context.world) {
                    stage = 14;
                    act(SDL_SCANCODE_F3, 140);
                } else if (plan_steps++ < 3) act(SDL_SCANCODE_ESCAPE, 60);
                else stage = 16;
            } else if (stage == 14) {
                if (heading == "Budowle") {
                    std::fprintf(stderr, "[scanner-roof-live] %llu %s\n", (unsigned long long)frame, speech.c_str());
                    stage = 16;
                } else if (plan_steps++ < 8) act(SDL_SCANCODE_PAGEDOWN, 26, KMOD_LCTRL);
                else stage = 16;
            } else if (stage == 15) {
                stage = 17;
                act(SDL_SCANCODE_W, 90, 0, true);
            } else if (stage == 17) {
                stage = 7;
                act(SDL_SCANCODE_E, 35);
            } else if (!quit_requested) {
                quit_requested = true;
                SDL_Event event{};
                event.type = SDL_QUIT;
                SDL_PushEvent(&event);
            }
        }
    }'''
    if try_roof:
        exercise = exercise.replace("static constexpr bool place_roof = false;", "static constexpr bool place_roof = true;")
    return source[:begin] + exercise + source[end:]


def instrument_speech(source):
    source = MENU["instrument_speech"](source)
    source = '#include <string>\nstd::string scanner_test_speech;\n' + source
    marker = "    const PrismError status = PRISM_OK;"
    return MENU["replace_once"](source, marker, "    scanner_test_speech = last_message;\n" + marker)


def instrument_world(source):
    marker = "    std::stable_sort(items.begin(), items.end(), [](const Item &a, const Item &b) {"
    probe = ""
    if "Category category_for(" in source:
        probe = r'''
    if (test_scan_number == 1) {
        // These are actual selector names from the installed DATASETS archive.
        for (const auto* name : {"roof_survival_2x2", "crafting_workbench_wood", "resource_food_papaya"})
            std::fprintf(stderr, "[scanner-classifier] %s | %s\n", name,
                category_names[static_cast<std::size_t>(category_for(name, false))]);
    }
'''
    return MENU["replace_once"](source, marker, r'''    static unsigned test_scan_number = 0;
    if (++test_scan_number <= 4) {
        std::fprintf(stderr, "[scanner-catalog] %llu count=%zu\n", (unsigned long long)ps2::frames_run(), items.size());
        for (const auto &item : items) {
            std::fprintf(stderr, "[scanner-item] %llu %s | %s | %.2f | %s\n",
                (unsigned long long)ps2::frames_run(), category_names[static_cast<std::size_t>(item.category)],
                source_name(item.target.selector).c_str(), item.distance, item.name.c_str());
            if (is_person(item.target.selector) && in_ram(item.target.object, 0x594)) {
                const auto neighbor = load<Address>(item.target.object + 0x590);
                if (in_ram(neighbor, 0xc6))
                    std::fprintf(stderr, "[scanner-species] %llu id=%d species=%d %s\n",
                        (unsigned long long)ps2::frames_run(), item.target.id, load<std::int16_t>(neighbor + 0xc4),
                        item.name.c_str());
            }
        }
    }
''' + probe + marker)


def prepare(card):
    FIXTURE.mkdir(exist_ok=True)
    game = MENU["GAME"]
    for source in (game / "Data").rglob("*"):
        if source.is_file():
            target = FIXTURE / source.relative_to(game)
            target.parent.mkdir(exist_ok=True, parents=True)
            if not target.exists():
                os.link(source, target)
    target = FIXTURE / "Saves/zapis.dat"
    target.parent.mkdir(exist_ok=True)
    copy2(card, target)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--card", type=Path, default=MENU["ROOT"] / ".work/play/card.ps2")
    parser.add_argument("--tag", choices=("baseline", "candidate", "final", "followup"), default="candidate")
    parser.add_argument("--roof", action="store_true")
    parser.add_argument("--frames", type=int, default=5500)
    parser.add_argument("--inspect-log", action="store_true")
    args = parser.parse_args()
    executable = FIXTURE / "The Sims 2 - Bezludna Wyspa.exe"
    log = FIXTURE / f"{args.tag}.log"
    if not args.inspect_log:
        prepare(args.card)
        make_window = lambda source: instrument_window(source, try_roof=args.roof)
        MENU["make_executable"].__globals__.update(TEST=FIXTURE, instrument_window=make_window,
                                                  instrument_ui=WORLD["instrument_ui"], instrument_speech=instrument_speech)
        WORLD["run"].__globals__["TEST"] = FIXTURE
        MENU["make_executable"](executable, extra_sources=(("/native/world.cpp", instrument_world),))
        WORLD["run"](executable, log, args.frames)
    for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith(("[scanner-", "[mc] card use", "[ee] stopped")):
            print(line)
        elif line.startswith(("[world-key]", "[menu-speech]")) and int(line.split()[1]) >= 2100:
            print(line)


if __name__ == "__main__":
    main()
