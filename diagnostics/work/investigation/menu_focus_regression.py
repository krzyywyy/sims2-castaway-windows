"""Exercise the PAL language picker and title menu in a private silent SDL run."""

from argparse import ArgumentParser
import json
import os
from pathlib import Path
import re
from shutil import copy2
import subprocess


ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / ".work/native-build"
TEST = Path(__file__).resolve().parent / "menu-focus"
GAME = ROOT / "Gra Windows"
FLAGS = subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS
LANGUAGES = (
    "English", "Deutsch", "Français", "Italiano", "Español", "Nederlands",
    "Dansk", "Suomi", "Norsk", "Svenska", "Polski", "Português", "Ελληνικά",
)
MENU = ("Kontynuuj grę", "Rozpocznij nową grę", "Autorzy gry")


def replace_once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new, 1)


def replace_body(source, signature, body):
    # These private source copies use the production definitions, with only
    # the desktop gate and synthesizer output exchanged for a trace.
    start = source.index(signature) + len(signature)
    stop = start
    depth = 1
    while depth:
        depth += (source[stop] == "{") - (source[stop] == "}")
        stop += 1
    return source[:start] + "\n" + body + "\n}" + source[stop:]


def make_executable(output, extra_objects=(), extra_sources=(), include_ui=True):
    cache = (BUILD / "CMakeCache.txt").read_text(encoding="utf-8")
    ninja = re.search(r"^CMAKE_MAKE_PROGRAM:FILEPATH=(.+)$", cache, re.M)[1]
    entries = json.loads(subprocess.check_output(
        [ninja, "-t", "compdb"], cwd=BUILD, creationflags=FLAGS, encoding="utf-8",
    ))
    link = next(entry["command"] for entry in entries if entry["output"] == "ps2run.exe")
    if " && " in link:
        link = link.split(" && ", 2)[1]

    fixture_sources = [("/host/window.cpp", instrument_window), ("/native/accessibility.cpp", instrument_speech)]
    if include_ui:
        fixture_sources.append(("/native/ui.cpp", instrument_ui))
    for filename, instrument in (*fixture_sources, *extra_sources):
        entry = next(entry for entry in entries if entry["file"].replace("\\", "/").endswith(filename))
        original = Path(entry["file"])
        source = TEST / original.name
        obj = source.with_suffix(".cpp.obj")
        source.write_text(instrument(original.read_text(encoding="utf-8")), encoding="utf-8")
        compiler = re.split(r" -MD | -o ", entry["command"], maxsplit=1)[0]
        args = ["-I" + str(original.parent), "-o", str(obj), "-c", str(source)]
        result = subprocess.run(compiler + " " + subprocess.list2cmdline(args), cwd=BUILD,
                                creationflags=FLAGS, capture_output=True, encoding="utf-8", errors="replace")
        if result.returncode:
            raise SystemExit(f"Private compile failed ({result.returncode})\n{result.stdout}{result.stderr}")
        assert entry["output"] in link, entry["output"]
        link = link.replace(entry["output"], obj.as_posix())

    for original, replacement in extra_objects:
        link = replace_once(link, original, f'"{replacement.as_posix()}"')
    link = re.sub(r"-Wl,--out-implib,libps2run\.dll\.a\s+", "", link)
    link = replace_once(link, "-o ps2run.exe", f'-o "{output.as_posix()}"')
    result = subprocess.run(link, cwd=BUILD, creationflags=FLAGS, capture_output=True,
                            encoding="utf-8", errors="replace")
    if result.returncode:
        raise SystemExit(f"Private link failed ({result.returncode})\n{result.stdout}{result.stderr}")


def instrument_speech(source):
    if '#include "ps2/system.hpp"' not in source:
        source = '#include "ps2/system.hpp"\n' + source
    source = replace_body(source, "bool on_game_desktop() {", "    return game_window != nullptr;")
    source = replace_body(source, "bool have_nvda() {", "    return true;")
    source = replace_body(source, "void open(SDL_Window *window) {",
                          "    game_window = reinterpret_cast<HWND>(window);")
    return replace_once(
        source,
        "const PrismError status = prism_backend_output(nvda, last_message.c_str(), true);",
        """const PrismError status = PRISM_OK;
    std::fprintf(stderr, "[menu-speech] %llu %llu %s\\n",
                 (unsigned long long)ps2::frames_run(), (unsigned long long)SDL_GetTicks64(), last_message.c_str());""",
    )


def instrument_ui(source):
    source = replace_once(source, "    if (pc == language_current || pc == language_changed) {", """    if (pc == language_current || pc == language_changed) {
        const auto frame = ps2::frames_run();
        if (frame >= 210 && frame <= 380)
            std::fprintf(stderr, "[menu-game] %llu %x %u %u\\n", (unsigned long long)frame,
                         pc, cpu.r[18].w[0], cpu.r[pc == language_current ? 2 : 17].w[0]);""")
    return replace_once(source, "        case main_menu_focus: {", """        case main_menu_focus: {
            const auto frame = ps2::frames_run();
            if (frame >= 2080 && frame <= 2250)
                std::fprintf(stderr, "[menu-game] %llu %x %d\\n", (unsigned long long)frame,
                             pc, pal::load<int>(reg(16) + 0x9c));""")


def instrument_window(source):
    source = replace_once(source, "const Uint8 *keys = SDL_GetKeyboardState(nullptr);",
                          "const Uint8 *keys = menu_test_keys.data();")
    start = source.index("void read_keyboard(")
    source = (source[:start] + "std::array<Uint8, SDL_NUM_SCANCODES> menu_test_keys{};\n\n"
              + source[start:])
    source = replace_once(source, "    while (timed_poll_event(e)) {", """    while (timed_poll_event(e)) {
        if (e.type == SDL_KEYDOWN || e.type == SDL_KEYUP) {
            std::fprintf(stderr, "[menu-event] %llu %u %u %s\\n",
                         (unsigned long long)ps2::frames_run(), e.type, SDL_IsTextInputActive(),
                         SDL_GetScancodeName(e.key.keysym.scancode));
        }""")
    source = replace_once(source, "void poll() {", """void poll() {
    struct KeyInput { int frame; SDL_Scancode key; int phase = 0; };
    // phase 0 emits a complete tap in one SDL poll. Phase 1 holds the key,
    // phase 2 emits a Windows-style repeat, and phase 3 releases it.
    static constexpr KeyInput keys[]{
        {220, SDL_SCANCODE_DOWN}, {224, SDL_SCANCODE_DOWN}, {229, SDL_SCANCODE_DOWN},
        {233, SDL_SCANCODE_DOWN}, {237, SDL_SCANCODE_DOWN}, {241, SDL_SCANCODE_DOWN},
        {245, SDL_SCANCODE_DOWN}, {249, SDL_SCANCODE_DOWN}, {252, SDL_SCANCODE_DOWN},
        {256, SDL_SCANCODE_DOWN}, {260, SDL_SCANCODE_DOWN}, {264, SDL_SCANCODE_DOWN},
        {268, SDL_SCANCODE_DOWN}, {272, SDL_SCANCODE_UP}, {276, SDL_SCANCODE_DOWN},
        {300, SDL_SCANCODE_DOWN, 1}, {326, SDL_SCANCODE_DOWN, 2},
        {330, SDL_SCANCODE_DOWN, 2}, {355, SDL_SCANCODE_DOWN, 3},
        {2100, SDL_SCANCODE_DOWN}, {2104, SDL_SCANCODE_DOWN}, {2108, SDL_SCANCODE_DOWN},
        {2112, SDL_SCANCODE_UP}, {2116, SDL_SCANCODE_UP}, {2120, SDL_SCANCODE_UP},
        {2124, SDL_SCANCODE_DOWN}, {2128, SDL_SCANCODE_UP}, {2132, SDL_SCANCODE_DOWN},
        {2136, SDL_SCANCODE_UP}, {2140, SDL_SCANCODE_DOWN},
        {2160, SDL_SCANCODE_DOWN, 1}, {2186, SDL_SCANCODE_DOWN, 2},
        {2190, SDL_SCANCODE_DOWN, 2}, {2215, SDL_SCANCODE_DOWN, 3},
        {2220, SDL_SCANCODE_DOWN}, {2228, SDL_SCANCODE_LEFT},
        {2236, SDL_SCANCODE_RIGHT}, {2244, SDL_SCANCODE_LEFT},
    };
    static std::size_t next = 0;
    static const bool mixed_arrows = std::getenv("MENU_TEST_MIXED") != nullptr;
    const auto frame = ps2::frames_run();
    menu_test_keys[SDL_SCANCODE_RETURN] = frame >= 1711 && frame < 1719;
    menu_test_keys[SDL_SCANCODE_P] = frame >= 1847 && frame < 1855;
    const auto confirm_after_move = [](SDL_Scancode confirm) {
        SDL_Event event{};
        event.key.windowID = SDL_GetWindowID(g_window);
        for (const auto key : {SDL_SCANCODE_DOWN, confirm}) {
            event.type = SDL_KEYDOWN;
            event.key.state = SDL_PRESSED;
            event.key.keysym.scancode = key;
            SDL_PushEvent(&event);
            event.type = SDL_KEYUP;
            event.key.state = SDL_RELEASED;
            SDL_PushEvent(&event);
        }
    };
    static bool language_confirmed = false;
    static bool title_confirmed = false;
    if (!language_confirmed && frame >= 1269) {
        language_confirmed = true;
        std::fprintf(stderr, "[menu-confirm] %llu %s Down Enter\\n", (unsigned long long)frame,
                     castaway::ui::read(true).c_str());
        confirm_after_move(SDL_SCANCODE_RETURN);
    }
    if (!title_confirmed && frame >= 2270) {
        title_confirmed = true;
        std::fprintf(stderr, "[menu-confirm] %llu %s Down Space\\n", (unsigned long long)frame,
                     castaway::ui::read(true).c_str());
        confirm_after_move(SDL_SCANCODE_SPACE);
    }
    if (next < std::size(keys) && (mixed_arrows || keys[next].frame < 2220) &&
        frame >= static_cast<std::uint64_t>(keys[next].frame)) {
        const auto key = keys[next++];
        SDL_Event event{};
        event.type = key.phase == 3 ? SDL_KEYUP : SDL_KEYDOWN;
        event.key.state = key.phase == 3 ? SDL_RELEASED : SDL_PRESSED;
        event.key.repeat = key.phase == 2;
        event.key.windowID = SDL_GetWindowID(g_window);
        event.key.keysym.scancode = key.key;
        if (key.phase == 1 || key.phase == 3) menu_test_keys[key.key] = key.phase == 1;
        std::fprintf(stderr, "[menu-key] %llu %llu %d %s\\n", (unsigned long long)frame,
                     (unsigned long long)SDL_GetTicks64(), key.phase, SDL_GetScancodeName(key.key));
        if (SDL_PushEvent(&event) <= 0) std::fprintf(stderr, "[menu-push] %s\\n", SDL_GetError());
        if (key.phase == 0) {
            event.type = SDL_KEYUP;
            event.key.state = SDL_RELEASED;
            SDL_PushEvent(&event);
        }
    }
    static std::uint64_t last_setup = 0;
    if (frame >= 455 && frame <= 1200 && frame != last_setup) {
        last_setup = frame;
        static SDL_Scancode setup_key = SDL_SCANCODE_UNKNOWN;
        const auto cycle = (frame - 455) % 45;
        if (cycle == 0) {
            const auto selection = castaway::ui::read(true);
            setup_key = selection == "Svenska" ? SDL_SCANCODE_UNKNOWN :
                selection == "Polski" || selection == "Português" || selection == "Ελληνικά" ? SDL_SCANCODE_UP : SDL_SCANCODE_DOWN;
        }
        if (setup_key != SDL_SCANCODE_UNKNOWN && (cycle == 0 || cycle == 8)) {
            menu_test_keys[setup_key] = cycle == 0;
        }
    }""")
    return replace_once(source, "    castaway::access::poll();\n#endif\n    show_notice();",
                        """    castaway::access::poll();
    if ((frame >= 210 && frame <= 380) || (frame >= 2080 && frame <= 2250)) {
        static std::string last_focus;
        const auto focus = castaway::ui::read(true);
        if (focus != last_focus) {
            last_focus = focus;
            std::fprintf(stderr, "[menu-focus] %llu %llu %s\\n", (unsigned long long)frame,
                         (unsigned long long)SDL_GetTicks64(), focus.c_str());
        }
    }
#endif
    show_notice();""")


def stage_runtime(no_save):
    # The small test reuses the installed data and takes a private snapshot
    # of the memory card so Continue Game is present.
    card = TEST / ("empty-card.dat" if no_save else "card.dat")
    if not no_save and not card.exists():
        copy2(GAME / "Saves/zapis.dat", card)
    for library in ("dxcompiler.dll", "dxil.dll"):
        if not (TEST / library).exists():
            os.link(GAME / library, TEST / library)
    return card


def launch(executable, log, threaded, language_only, no_save, mixed):
    env = {key: value for key, value in os.environ.items() if not key.startswith(("PS2_", "CASTAWAY_", "SDL_"))}
    env.update(CASTAWAY_ACCESSIBILITY="1", CASTAWAY_UI_TRACE="1", SDL_VIDEODRIVER="dummy",
               SDL_AUDIODRIVER="dummy", PS2_SDL_RENDERER="1",
               PS2_AUDIO_STRETCH="0", PS2_NO_BEEP="1", PS2_EE_LIVE="0", PS2_VU_LIVE="0",
               PATH=str(GAME) + os.pathsep + env.get("PATH", ""))
    if not threaded:
        env["PS2_ONE_THREAD"] = "1"
    if mixed:
        env["MENU_TEST_MIXED"] = "1"
    card = stage_runtime(no_save)
    args = [executable, "--disc", GAME / "Data", "--game-dir", TEST, "--memcard", card,
            "--window", "--pal", "--no-record", "--frames", "390" if language_only else "2420"]
    with log.open("wb") as stream:
        subprocess.run(args, cwd=TEST, env=env, stdout=stream, stderr=stream,
                       creationflags=FLAGS, timeout=105, check=True)


def analyze(log, limit, frame_limit, report_only, language_only, no_save, mixed):
    sample = re.compile(r"^\[menu-(key|focus|speech)\] (\d+) (\d+) (.*)$", re.M)
    content = log.read_text(encoding="utf-8", errors="replace")
    rows = [(kind, int(frame), int(tick), label) for kind, frame, tick, label in sample.findall(content)]
    keys = [(frame, tick, value) for kind, frame, tick, value in rows if kind == "key"]
    changes = [(frame, tick, value) for kind, frame, tick, value in rows if kind == "focus"]
    speech = [(frame, tick, value) for kind, frame, tick, value in rows if kind == "speech"]
    language_commits = [(int(frame), LANGUAGES[int(row)]) for frame, row in
                        re.findall(r"^\[menu-game\] (\d+) 339704 \d+ (\d+)$", content, re.M)]
    game_menu_order = (MENU[0], MENU[2], MENU[1])
    menu_commits = [(int(frame), game_menu_order[int(row)]) for frame, row in
                    re.findall(r"^\[menu-game\] (\d+) 2e2c94 ([0-2])$", content, re.M)]
    assert len(keys) == (19 if language_only else 38 if mixed else 34), f"{len(keys)} injected events"
    for line in content.splitlines():
        if line.startswith(("[menu-key]", "[menu-focus]", "[menu-speech]", "[menu-confirm]", "[locale]")):
            print(line)
    def check_sequence(screen, labels, commits, start, stop):
        inputs = [(frame, tick, value) for frame, tick, value in keys
                  if start <= frame < stop and not value.startswith("3 ")]
        first = inputs[0][0]
        initial = next((label for frame, _, label in reversed(changes)
                        if start <= frame < first), "")
        expected = []
        if initial in labels:
            current = labels.index(initial)
            for _, _, key in inputs:
                current = (current + (-1 if key.endswith("Up") else 1)) % len(labels)
                expected.append(labels[current])
        focuses = [(frame, tick, value) for frame, tick, value in changes if first <= frame < stop]
        spoken = [(frame, tick, value.rstrip(" .")) for frame, tick, value in speech if first <= frame < stop]
        observed = [value for _, _, value in focuses]
        dispatched = [value for _, _, value in spoken]
        latencies = [(out_tick - key_tick, out_frame - key_frame, key_frame, label)
                     for (key_frame, key_tick, _), (out_frame, out_tick, label) in zip(inputs, spoken)]
        game = [(frame, value) for frame, value in commits if first <= frame < stop]
        game_frames = [frame - key_frame for (key_frame, _, _), (frame, _) in zip(inputs, game)]
        print(f"{screen}: {len(spoken)} dispatches with {len(inputs)} inputs. "
              f"Key to native focus {game_frames} frames. Key to Prism {latencies}")
        print(f"{screen}: expected {expected}, actual focus {observed}, dispatched {dispatched}")
        if not report_only:
            assert initial in labels, initial
            assert observed == expected, observed
            assert [value for _, value in game] == expected, game
            assert dispatched == expected, dispatched
            assert all(0 <= frames <= frame_limit for frames in game_frames), game_frames
            assert all(0 <= ms <= limit for ms, _, _, _ in latencies), latencies

    check_sequence("Language picker", LANGUAGES, language_commits, 210, 380)
    if not language_only:
        check_sequence("Main menu", MENU[1:] if no_save else MENU, menu_commits, 2080, 2220 if mixed else 2250)
        if mixed:
            expected_mixed = [MENU[2], MENU[1], MENU[2], MENU[1]]
            mixed_focus = [value for frame, _, value in changes if 2220 <= frame <= 2250]
            mixed_keys = [(frame, tick) for frame, tick, _ in keys if 2220 <= frame <= 2250]
            mixed_speech = [(frame, tick, value) for frame, tick, value in speech if 2220 <= frame <= 2250]
            mixed_output = [value for _, _, value in mixed_speech]
            mixed_game = [(frame, value) for frame, value in menu_commits if 2220 <= frame <= 2250]
            game_frames = [frame - key_frame for (key_frame, _), (frame, _) in zip(mixed_keys, mixed_game)]
            mixed_delays = [(spoken - pressed, frame - key_frame)
                            for (key_frame, pressed), (frame, spoken, _) in zip(mixed_keys, mixed_speech)]
            print(f"Mixed arrows: expected {expected_mixed}, actual focus {mixed_focus}, dispatched {mixed_output}")
            print(f"Mixed arrows: key to native focus {game_frames} frames. Key to Prism {mixed_delays}")
            if not report_only:
                assert mixed_focus == expected_mixed and mixed_output == expected_mixed, (mixed_focus, mixed_output)
                assert [value for _, value in mixed_game] == expected_mixed, mixed_game
                assert all(0 <= frames <= frame_limit for frames in game_frames), game_frames
                assert all(0 <= ms <= limit for ms, _ in mixed_delays), mixed_delays
        if not report_only:
            assert re.search(r"^\[menu-confirm\] \d+ Svenska Down Enter$", content, re.M)
            assert re.search(r"^\[menu-speech\] 12[67]\d \d+ Polski$", content, re.M)
            assert re.search(r"^\[ui\] \d+ .* getloc:MMU_button_01 = Rozpocznij nową grę$", content, re.M)
            assert re.search(r"^\[menu-confirm\] \d+ Rozpocznij nową grę Down Space$", content, re.M)
            assert re.search(r"^\[ui\] 2[23]\d\d .*CRD_", content, re.M)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--reuse", action="store_true")
    parser.add_argument("--report-only", action="store_true")
    parser.add_argument("--inspect-log", action="store_true")
    parser.add_argument("--threaded", action="store_true")
    parser.add_argument("--language-only", action="store_true")
    parser.add_argument("--no-save", action="store_true")
    parser.add_argument("--mixed", action="store_true")
    parser.add_argument("--limit", type=int, default=45)
    parser.add_argument("--frame-limit", type=int, default=2)
    args = parser.parse_args()
    TEST.mkdir(exist_ok=True)
    executable = TEST / "menu-focus.exe"
    prefix = "language" if args.language_only else "regression"
    if args.no_save:
        prefix += "-no-save"
    if args.mixed:
        prefix += "-mixed"
    log = TEST / (prefix + ("-threaded.log" if args.threaded else ".log"))
    if not args.inspect_log:
        if not args.reuse:
            make_executable(executable)
        launch(executable, log, args.threaded, args.language_only, args.no_save, args.mixed)
    analyze(log, args.limit, args.frame_limit, args.report_only, args.language_only, args.no_save, args.mixed)


if __name__ == "__main__":
    main()
