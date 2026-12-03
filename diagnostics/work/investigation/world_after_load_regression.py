"""Exercise a real load from a private card and observe native UI/scanner speech."""

from argparse import ArgumentParser
import os
from pathlib import Path
import re
import runpy
from shutil import copy2
import subprocess


HERE = Path(__file__).resolve().parent
MENU = runpy.run_path(str(HERE / "menu_focus_regression.py"))
TEST = HERE / "world-after-load"
def instrument_window(source):
    replace = MENU["replace_once"]
    source = replace(source,
                     "const bool castaway_input = castaway::access::is_enabled() && !g_menu.is_open() && !interaction &&\n"
                     "        (SDL_GetWindowFlags(g_window) & SDL_WINDOW_INPUT_FOCUS);",
                     "const bool castaway_input = castaway::access::is_enabled() && !g_menu.is_open() && !interaction;")
    source = replace(source, "const Uint8 *keys = SDL_GetKeyboardState(nullptr);",
                     "const Uint8 *keys = menu_test_keys.data();")
    start = source.index("void read_keyboard(")
    source = (source[:start] + "std::array<Uint8, SDL_NUM_SCANCODES> menu_test_keys{};\n\n"
              + source[start:])
    source = replace(source, "void poll() {", r'''void poll() {
    const auto frame = ps2::frames_run();
    static const auto limit = std::strtoull(std::getenv("WORLD_TEST_FRAMES"), nullptr, 10);
    static bool quit_requested = false;
    if (!quit_requested && frame >= limit) {
        quit_requested = true;
        SDL_Event event{};
        event.type = SDL_QUIT;
        SDL_PushEvent(&event);
    }
    static std::uint64_t world_press_frame = 0;
    struct WorldInput { std::uint64_t frame; SDL_Scancode key; Uint16 mods = 0; bool hold = false; };
    static constexpr WorldInput world_keys[]{
        // Native physical presses preserve the stock flow even when command
        // handlers failed to initialize at launch.
        {220, SDL_SCANCODE_DOWN}, {225, SDL_SCANCODE_UP},
        {229, SDL_SCANCODE_DOWN}, {233, SDL_SCANCODE_UP},
        {1269, SDL_SCANCODE_RETURN, 0, true}, {1711, SDL_SCANCODE_RETURN, 0, true},
        {1847, SDL_SCANCODE_P, 0, true},
        {2040, SDL_SCANCODE_DOWN}, {2050, SDL_SCANCODE_UP},
        {2138, SDL_SCANCODE_RETURN, 0, true}, {2175, SDL_SCANCODE_DOWN}, {2186, SDL_SCANCODE_UP},
        {2200, SDL_SCANCODE_F6}, {2312, SDL_SCANCODE_RETURN, 0, true},
        {2414, SDL_SCANCODE_RETURN, 0, true}, {2550, SDL_SCANCODE_RETURN, 0, true},
        {2750, SDL_SCANCODE_PAGEDOWN}, {2830, SDL_SCANCODE_PAGEDOWN, KMOD_LCTRL},
        {2900, SDL_SCANCODE_PAGEUP}, {2990, SDL_SCANCODE_F4},
        {3070, SDL_SCANCODE_PAGEDOWN}, {3120, SDL_SCANCODE_PAGEDOWN, KMOD_LCTRL},
        {3340, SDL_SCANCODE_F6}, {3440, SDL_SCANCODE_PAGEDOWN},
        {3540, SDL_SCANCODE_PAGEUP, KMOD_LCTRL}, {3600, SDL_SCANCODE_PAGEDOWN},
        {3650, SDL_SCANCODE_E}, {3720, SDL_SCANCODE_DOWN}, {3780, SDL_SCANCODE_F6},
        {3810, SDL_SCANCODE_RETURN, 0, true}, {3920, SDL_SCANCODE_PAGEDOWN},
        {4000, SDL_SCANCODE_ESCAPE}, {4040, SDL_SCANCODE_DOWN}, {4060, SDL_SCANCODE_DOWN},
        {4080, SDL_SCANCODE_UP}, {4100, SDL_SCANCODE_UP}, {4130, SDL_SCANCODE_F6},
        {4170, SDL_SCANCODE_DOWN}, {4190, SDL_SCANCODE_RETURN, 0, true}
    };
    static std::size_t world_index = 0;
    static SDL_Scancode held_key = SDL_SCANCODE_UNKNOWN;
    if (held_key != SDL_SCANCODE_UNKNOWN && frame >= world_press_frame) {
        // Some stock panels have no fast navigation context. Match a real held
        // key through SDL_GetKeyboardState as well as the event.
        SDL_Event event{};
        event.type = SDL_KEYUP;
        event.key.state = SDL_RELEASED;
        event.key.windowID = SDL_GetWindowID(g_window);
        event.key.keysym.scancode = held_key;
        SDL_PushEvent(&event);
        menu_test_keys[held_key] = 0;
        held_key = SDL_SCANCODE_UNKNOWN;
    }
    const auto send_world_input = [&](const WorldInput &input) {
        const auto context = castaway::ui::keyboard_context();
        std::fprintf(stderr, "[world-key] %llu %llu world=%d nav=%d interaction=%d %u %s | %s\n",
                     (unsigned long long)frame, (unsigned long long)SDL_GetTicks64(), context.world,
                     context.navigation, castaway::world::interaction_active(), input.mods,
                     SDL_GetScancodeName(input.key), castaway::ui::read(false).c_str());
        SDL_Event event{};
        event.type = SDL_KEYDOWN;
        event.key.state = SDL_PRESSED;
        event.key.windowID = SDL_GetWindowID(g_window);
        event.key.keysym.scancode = input.key;
        event.key.keysym.mod = input.mods;
        if (SDL_PushEvent(&event) <= 0) std::fprintf(stderr, "[world-key-error] %s\n", SDL_GetError());
        if (input.hold) {
            held_key = input.key;
            menu_test_keys[held_key] = 1;
            world_press_frame = frame + 8;
        } else {
            event.type = SDL_KEYUP;
            event.key.state = SDL_RELEASED;
            SDL_PushEvent(&event);
        }
    };
    if (world_index < std::size(world_keys) && frame >= world_keys[world_index].frame)
        send_world_input(world_keys[world_index++]);
    if (frame >= 4240) {
        static std::uint64_t checked = 0;
        static std::uint64_t next_ack = 4240;
        static std::uint64_t world_since = 0;
        static std::uint64_t pause_started = 0;
        static bool scanned = false;
        static std::size_t pause_index = 0;
        static constexpr WorldInput pause_keys[]{
            {40, SDL_SCANCODE_DOWN}, {70, SDL_SCANCODE_DOWN}, {78, SDL_SCANCODE_UP},
            {86, SDL_SCANCODE_UP}, {94, SDL_SCANCODE_DOWN}, {102, SDL_SCANCODE_UP},
            {110, SDL_SCANCODE_DOWN}, {118, SDL_SCANCODE_UP}, {126, SDL_SCANCODE_LEFT},
            {134, SDL_SCANCODE_RIGHT}, {150, SDL_SCANCODE_F6},
            {200, SDL_SCANCODE_ESCAPE}, {270, SDL_SCANCODE_PAGEDOWN}
        };
        if (!pause_started && frame != checked) {
            checked = frame;
            if (!castaway::ui::keyboard_context().world) {
                world_since = 0;
                scanned = false;
                if (frame >= next_ack && castaway::ui::read(true) == "Selected. OK.") {
                    next_ack = frame + 45;
                    send_world_input({frame, SDL_SCANCODE_RETURN, 0, true});
                }
            } else {
                if (!world_since) world_since = frame;
                if (!scanned && frame >= world_since + 50) {
                    scanned = true;
                    send_world_input({frame, SDL_SCANCODE_PAGEDOWN});
                }
                if (frame >= world_since + 100) {
                    pause_started = frame;
                    send_world_input({frame, SDL_SCANCODE_ESCAPE});
                }
            }
        }
        if (pause_started && pause_index < std::size(pause_keys) &&
            frame >= pause_started + pause_keys[pause_index].frame) {
            send_world_input(pause_keys[pause_index++]);
        }
    }''')
    return replace(source, "    show_notice();", r'''    if (frame >= 2080) {
        static std::string last_focus;
        const auto focus = castaway::ui::read(true);
        if (focus != last_focus) {
            last_focus = focus;
            std::fprintf(stderr, "[menu-focus] %llu %llu %s\n", (unsigned long long)frame,
                         (unsigned long long)SDL_GetTicks64(), focus.c_str());
        }
    }
    show_notice();''')


def instrument_ui(source):
    queued = '    frontend.notices.push_back(std::move(text));'
    if queued in source:
        trace = r'    std::fprintf(stderr, "[native-notification] %llu %s\n", (unsigned long long)ps2::frames_run(), text.c_str());'
        return MENU["replace_once"](source, queued, trace + "\n" + queued)
    return MENU["replace_once"](source, '    if (key == "MDI_body") {', r'''    if (key == "MDI_body") {
        std::fprintf(stderr, "[native-notification] %llu %s\n", (unsigned long long)ps2::frames_run(), text.c_str());''')


def run(executable, path, frames):
    env = {key: value for key, value in os.environ.items() if not key.startswith(("PS2_", "CASTAWAY_", "SDL_"))}
    game = MENU["GAME"]
    env.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy", PS2_SDL_RENDERER="1",
               WORLD_TEST_FRAMES=str(frames),
               PATH=str(game) + os.pathsep + env.get("PATH", ""))
    assert (TEST / "Data/disc_manifest.tsv").is_file(), "Private application needs a Data junction"
    card = TEST / "Saves/zapis.dat"
    card.parent.mkdir(exist_ok=True)
    if not card.exists():
        copy2(game / "Saves/zapis.dat", card)
    for library in ("dxcompiler.dll", "dxil.dll"):
        if not (TEST / library).exists():
            os.link(game / library, TEST / library)
    with path.open("wb") as out:
        subprocess.run([executable], cwd=TEST, env=env, stdout=out, stderr=out, creationflags=MENU["FLAGS"],
                       timeout=150, check=True)


def report(path):
    diagnostics = re.compile(r"^\[(world-key|menu-speech|menu-focus)\] (\d+) ")
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if match := diagnostics.match(line):
            if int(match[2]) >= 2030 or 200 <= int(match[2]) <= 240:
                print(line)
        elif line.startswith(("[mc]", "[native-notification]", "[run]")):
            print(line)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--inspect-log", action="store_true")
    parser.add_argument("--reuse", action="store_true")
    parser.add_argument("--tag", default="baseline",
                        choices=("baseline", "candidate", "followup", "pause", "direct", "reliable", "pause-final"))
    parser.add_argument("--frames", type=int, default=5300)
    args = parser.parse_args()
    TEST.mkdir(exist_ok=True)
    MENU["make_executable"].__globals__.update(TEST=TEST, instrument_window=instrument_window, instrument_ui=instrument_ui)
    executable = TEST / "The Sims 2 - Bezludna Wyspa.exe"
    log = TEST / f"{args.tag}.log"
    if not args.inspect_log:
        if not args.reuse:
            old_startup = TEST / "old-launch.obj"
            substitutions = [("CMakeFiles/ps2run.dir/host/main.cpp.obj", old_startup)] if args.tag == "baseline" else []
            MENU["make_executable"](executable, substitutions)
        run(executable, log, args.frames)
    report(log)


if __name__ == "__main__":
    main()
