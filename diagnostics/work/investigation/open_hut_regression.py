"""Exercise the stock open-hut recipe and Home on a private live-card copy."""

from argparse import ArgumentParser
from pathlib import Path
import re
import runpy


HERE = Path(__file__).resolve().parent
DRIVER = runpy.run_path(str(HERE / "shelter_placement_regression.py"))
SCANNER = DRIVER["SCANNER"]
WORLD = DRIVER["WORLD"]
MENU = DRIVER["MENU"]
FIXTURE = HERE / "open-hut-private"


def instrument_window(source, verify_no_scope=False, finish=False):
    source = DRIVER["instrument_window"](source, home_only=True)
    source = ('#include <atomic>\nextern std::atomic<int> hut_test_plan;\n'
              'extern std::atomic<std::uint64_t> hut_test_home_frame;\n') + source
    begin = source.index("            } else if (stage == 1) {")
    end = source.index("            } else if (stage == 2) {", begin)
    source = source[:begin] + r'''            } else if (stage == 1 && context.world) {
                stage = 2;
                act(SDL_SCANCODE_ESCAPE, 60);
''' + source[end:]
    source = source.replace("                    act(SDL_SCANCODE_HOME, 130);",
        "                    hut_test_home_frame.store(frame);\n                    act(SDL_SCANCODE_HOME, 130);", 1)
    source = source.replace('if (text.find("Tryb układania") != std::string::npos || text.find("Tryb budowania") != std::string::npos) {',
                             'if (text.starts_with("Tryb ")) {', 1)
    if verify_no_scope:
        marker = '            } else if (stage == 5) {\n                if (text.starts_with("Tryb ")) {'
        source = MENU["replace_once"](source, marker, marker + r'''
                    static bool scope_tested = false;
                    if (!scope_tested) {
                        scope_tested = true;
                        std::fprintf(stderr, "[hut-scope-before] %llu %s\n", (unsigned long long)frame, text.c_str());
                        act(SDL_SCANCODE_PAGEDOWN, 25);
                        return;
                    }
                    std::fprintf(stderr, "[hut-scope-after] %llu %s | %s\n", (unsigned long long)frame, text.c_str(), speech.c_str());''')
    if finish:
        source = MENU["replace_once"](source, 'stage = only_home ? 8 : 9;', 'stage = 9;')
        source = MENU["replace_once"](source,
            'speech.starts_with("Budowle.") && speech.find("Dach.") != std::string::npos',
            'speech.starts_with("Budowle.") && (speech.find("Dach.") != std::string::npos || '
            'speech.find("szałas.") != std::string::npos || speech.find("Szałas.") != std::string::npos)')
        source = MENU["replace_once"](source, 'steps++ < 12)\n                    act(SDL_SCANCODE_PAGEDOWN, 25',
                                      'steps++ < 20)\n                    act(SDL_SCANCODE_PAGEDOWN, 25')
    begin = source.index("            } else if (stage == 3) {")
    end = source.index("            } else if (stage == 5) {", begin)
    body = r'''            } else if (stage == 3) {
                const int plan = hut_test_plan.load();
                std::fprintf(stderr, "[hut-category] %llu idx=%d %s\n", (unsigned long long)frame, plan, text.c_str());
                const bool shelter = plan == 10 || text.find("Plany szałas") != std::string::npos ||
                                      text.find("Plany chat") != std::string::npos;
                if (text.starts_with("Plany i pomysły") && shelter) {
                    if (text.find("Niedostępne") == std::string::npos) {
                        steps = 0;
                        stage = 4;
                        act(SDL_SCANCODE_RETURN, 111, 0, true);
                    } else stage = 8;
                } else if (steps < 33) {
                    const auto step = steps++;
                    act(step < 5 || step % 6 == 5 ? SDL_SCANCODE_DOWN : SDL_SCANCODE_RIGHT, 27);
                } else stage = 8;
            } else if (stage == 4) {
                std::fprintf(stderr, "[hut-recipe] %llu %s\n", (unsigned long long)frame, text.c_str());
                if (text.find("Otwarty szałas") != std::string::npos || text.find("Otwarty Szałas") != std::string::npos) {
                    if (text.find("Możesz zbudować") != std::string::npos) {
                        stage = 5;
                        act(SDL_SCANCODE_SPACE, 108);
                    } else stage = 8;
                } else if (steps < 20) {
                    const auto step = steps++;
                    act(step % 5 == 4 ? SDL_SCANCODE_RIGHT : SDL_SCANCODE_DOWN, 27);
                } else stage = 8;
'''
    return source[:begin] + body + source[end:]


def instrument_ui(source):
    replace = MENU["replace_once"]
    source = DRIVER["instrument_ui"](source)
    source = '#include <atomic>\nstd::atomic<int> hut_test_plan{-1};\n' + source
    marker = '    if (entering && active_screen() == Screen::plans) {'
    source = replace(source, marker, '    hut_test_plan.store(static_cast<int>(index));\n' + marker)
    marker = '            search_placement(cpu, reg(17));'
    source = replace(source, marker, r'''            if (active_screen() == Screen::placement) {
                const auto manipulator = reg(17);
                const auto object = pal::load<Address>(manipulator+0x190);
                const auto vt = pal::load<Address>(manipulator+0x68);
                const auto frame = ps2::frames_run();
                static std::uint64_t last = 0;
                if (frame - last >= (frontend.placement_search ? 4 : 30)) {
                    last = frame;
                    std::fprintf(stderr,"[hut-cursor] %llu vtable=%08x manip=%08x held=%08x lock=%d lock2=%d raw=%d,%d xy=%.3f,%.3f state230=%08x pending=%d\n",
                        (unsigned long long)frame,vt,manipulator,object,pal::load<int>(manipulator+0x1d4),
                        pal::load<int>(manipulator+0x1d8),pal::load<int>(manipulator+0x1dc),pal::load<int>(manipulator+0x1e0),
                        pal::load<float>(manipulator+8),pal::load<float>(manipulator+12),pal::load<Address>(manipulator+0x230),
                        static_cast<bool>(frontend.placement_search));
                }
            }
''' + marker)
    marker = '        case hut_placement_preview: case hut_placement_adjusted: {'
    if marker in source:
        source = replace(source, marker, marker + r'''
            const auto h_manipulator=reg(19);
            const auto h_tile=reg(pc==hut_placement_preview ? 22 : 16);
            const auto h_frame=ps2::frames_run();
            static std::uint64_t h_last=0;
            if (h_frame-h_last>=2 || reg(2)) {
                h_last=h_frame;
                const auto h_attempt=frontend.placement_search ? frontend.placement_search->next : 0;
                std::fprintf(stderr,"[hut-native] %llu pc=%08x vtable=%08x held=%08x tile=%d,%d v0=%08x +230=%08x next=%zu lock=%d\n",
                    (unsigned long long)h_frame,pc,pal::load<Address>(h_manipulator+0x68),
                    pal::load<Address>(h_manipulator+0x190),(int)pal::load<std::int8_t>(h_tile),(int)pal::load<std::int8_t>(h_tile+1),
                    reg(2),pal::load<Address>(h_manipulator+0x230),h_attempt,pal::load<int>(h_manipulator+0x1d4));
            }''')
    marker = 'std::string find_placement() {\n    std::lock_guard lock(frontend.mutex);'
    source = replace(source, marker, marker + r'''
    const auto h_mode = current_build_mode(panel(Screen::placement));
    const auto *h_preview = live_placement_preview();
    std::fprintf(stderr,"[hut-home] %llu active=%d mode=%d preview=%d valid=%d raw=%d,%d pending=%d\n",
        (unsigned long long)ps2::frames_run(),active_screen()==Screen::placement,h_mode ? static_cast<int>(*h_mode) : -1,
        h_preview!=nullptr,h_preview && h_preview->valid(),h_preview ? h_preview->row : -1,h_preview ? h_preview->column : -1,
        static_cast<bool>(frontend.placement_search));''')
    return source


def instrument_world(source, stock=False):
    source = DRIVER["instrument_world"](source)
    source = '#include <atomic>\n#include <cstdint>\nstd::atomic<std::uint64_t> hut_test_home_frame{};\n' + source
    if not stock:
        return source
    source = '#include <atomic>\nstd::atomic<int> hut_test_plan{-1};\n' + source
    marker = 'void observe(ps2::Cpu &cpu, Address pc) {'
    return MENU["replace_once"](source, marker, marker + r'''
    if (!ps2::probe_call_pending()) {
        const auto reg = [&](unsigned index) { return cpu.r[index].w[0]; };
        const auto frame = ps2::frames_run();
        if (pc == 0x002f7600 || pc == 0x002f7710) {
            const auto target = reg(pc == 0x002f7710 ? 17 : 16);
            if (in_ram(target, 0x90)) hut_test_plan.store(load<int>(target+0x8c));
        }
        const auto home = hut_test_home_frame.load();
        if (pc == 0x0015aca0 || pc == 0x0015e908) {
            const auto manipulator = reg(pc == 0x0015e908 ? 19 : 17);
            const auto table = load<Address>(manipulator+0x68);
            static std::uint64_t last_cursor = 0;
            if (table == 0x004b2438 && frame-last_cursor >= (home && frame-home < 500 ? 4 : 30)) {
                last_cursor = frame;
                std::fprintf(stderr,"[hut-cursor] %llu pc=%08x vtable=%08x manip=%08x held=%08x lock=%d lock2=%d raw=%d,%d xy=%.3f,%.3f state230=%08x\n",
                    (unsigned long long)frame,pc,table,manipulator,load<Address>(manipulator+0x190),
                    load<int>(manipulator+0x1d4),load<int>(manipulator+0x1d8),load<int>(manipulator+0x1dc),load<int>(manipulator+0x1e0),
                    load<float>(manipulator+8),load<float>(manipulator+12),load<Address>(manipulator+0x230));
            }
        }
        if (pc == 0x0015e988 || pc == 0x0015eb68) {
            const auto manipulator = reg(19);
            const auto tile = reg(pc == 0x0015e988 ? 22 : 16);
            static std::uint64_t last_preview = 0;
            if (frame-last_preview >= 4 || reg(2)) {
                last_preview = frame;
                std::fprintf(stderr,"[hut-native] %llu pc=%08x vtable=%08x held=%08x tile=%d,%d v0=%08x +230=%08x lock=%d\n",
                    (unsigned long long)frame,pc,load<Address>(manipulator+0x68),load<Address>(manipulator+0x190),
                    (int)load<std::int8_t>(tile),(int)load<std::int8_t>(tile+1),reg(2),
                    load<Address>(manipulator+0x230),load<int>(manipulator+0x1d4));
            }
        }
    }''')


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--tag", choices=("baseline", "candidate", "alternate", "final"), default="candidate")
    parser.add_argument("--card", type=Path, default=MENU["GAME"] / "Saves/zapis.dat")
    parser.add_argument("--frames", type=int, default=6750)
    parser.add_argument("--stock-ui", action="store_true")
    parser.add_argument("--verify-no-scope", action="store_true")
    parser.add_argument("--verify-stable-anchor", action="store_true")
    parser.add_argument("--finish", action="store_true")
    execution = parser.add_mutually_exclusive_group()
    execution.add_argument("--inspect-log", action="store_true")
    execution.add_argument("--build-only", action="store_true")
    execution.add_argument("--run-only", action="store_true")
    args = parser.parse_args()
    log = FIXTURE / f"{args.tag}.log"
    executable = FIXTURE / "The Sims 2 - Bezludna Wyspa.exe"
    if not args.inspect_log and not args.run_only:
        SCANNER["prepare"].__globals__["FIXTURE"] = FIXTURE
        SCANNER["prepare"](args.card)
        make_window = lambda source: instrument_window(source, args.verify_no_scope, args.finish)
        MENU["make_executable"].__globals__.update(TEST=FIXTURE, instrument_window=make_window,
            instrument_ui=instrument_ui, instrument_speech=SCANNER["instrument_speech"])
        substitutions = []
        if args.stock_ui:
            build = MENU["BUILD"]
            ui_object = next(build.glob("CMakeFiles/ps2run.dir/**/native/ui.cpp.obj"))
            substitutions.append((ui_object.relative_to(build).as_posix(), FIXTURE / "ui-stock.obj"))
        make_world = lambda source: instrument_world(source, stock=args.stock_ui)
        MENU["make_executable"](executable, extra_objects=substitutions,
            extra_sources=(("/native/world.cpp", make_world),), include_ui=not args.stock_ui)
    if args.build_only:
        return
    if not args.inspect_log:
        WORLD["run"].__globals__["TEST"] = FIXTURE
        WORLD["run"](executable, log, args.frames)
    lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
    for line in lines:
        if line.startswith(("[hut-", "[shelter-", "[mc] card use", "[ee] stopped")):
            print(line)
        elif line.startswith(("[world-key]", "[menu-speech]")) and int(line.split()[1]) >= 2800:
            print(line)
    if args.verify_stable_anchor:
        position = re.compile(r"Kolumna (\d+), rząd (\d+)")
        announcement = next((line for line in lines if line.startswith("[menu-speech]") and
                             "Znaleziono wolne pole" in line), "")
        confirmation = next((line for line in lines if line.startswith("[world-key]") and
                             " Return | Tryb układania" in line and "Można ustawić" in line), "")
        announced = position.search(announcement)
        confirmed = position.search(confirmation)
        if not announced or not confirmed or announced.groups() != confirmed.groups():
            raise SystemExit("Announced placement differs from position at confirmation.")
        if not any(line.startswith("[shelter-item]") and "roof_makeshift_3x4" in line for line in lines):
            raise SystemExit("The confirmed placement did not create an actual open-hut roof.")
        print(f"[hut-anchor] PASS column={announced[1]} row={announced[2]}")


if __name__ == "__main__":
    main()
