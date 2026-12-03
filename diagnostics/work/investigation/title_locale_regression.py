"""Verify that the real title changes only after confirming the game's language."""

from argparse import ArgumentParser
import os
from pathlib import Path
import re
import runpy


HERE = Path(__file__).resolve().parent
SCANNER = runpy.run_path(str(HERE / "scanner_groups_regression.py"))
MENU = SCANNER["MENU"]
WORLD = SCANNER["WORLD"]
FIXTURE = HERE / "title-locale-private"


def instrument_window(source):
    source, setters = re.subn(
        r"(?m)^(\s*)SDL_SetWindowTitle\(g_window, ([^;]+)\);$",
        lambda match: match[0] + ("\n" + match[1] + r'''
std::fprintf(stderr, "[title-set] %llu %s\n", (unsigned long long)ps2::frames_run(),
             SDL_GetWindowTitle(g_window));''').rstrip(),
        source,
    )
    assert setters, "Window title setter vanished"
    source = MENU["replace_once"](source, "    SDL_ShowWindow(g_window);", r'''    std::fprintf(stderr,
        "[title-initial] %llu %s\n", (unsigned long long)ps2::frames_run(), SDL_GetWindowTitle(g_window));
    SDL_ShowWindow(g_window);''')
    return MENU["replace_once"](source, "void poll() {", r'''void poll() {
    const auto frame = ps2::frames_run();
    static int sequence = 0;
    static const bool choose_polish = std::string_view(std::getenv("TITLE_TEST_LOCALE")) == "pl";
    static std::uint64_t last_frame = UINT64_MAX;
    if (frame != last_frame) {
        last_frame = frame;
        SDL_Scancode key = SDL_SCANCODE_UNKNOWN;
        if (sequence < (choose_polish ? 10 : 13) && frame >= 220 + 38 * sequence) {
            ++sequence;
            key = SDL_SCANCODE_DOWN;
        } else if (frame == 1269) key = SDL_SCANCODE_RETURN;
        else if (frame == 1540 || frame == 1950) key = SDL_SCANCODE_F6;
        else if (frame == 1670) key = SDL_SCANCODE_F2;
        else if (frame >= 2095) {
            SDL_Event event{};
            event.type = SDL_QUIT;
            SDL_PushEvent(&event);
        }
        if (frame == 180 || frame == 565 || frame == 1220 || frame == 1400 || frame == 1900 || frame == 2060)
            std::fprintf(stderr, "[title-sample] %llu %s | focus=%s\n", (unsigned long long)frame,
                         SDL_GetWindowTitle(g_window), castaway::ui::read(true).c_str());
        if (key != SDL_SCANCODE_UNKNOWN) {
            std::fprintf(stderr, "[title-key] %llu %s | focus=%s\n", (unsigned long long)frame,
                         SDL_GetScancodeName(key), castaway::ui::read(true).c_str());
            SDL_Event event{};
            event.type = SDL_KEYDOWN;
            event.key.state = SDL_PRESSED;
            event.key.windowID = SDL_GetWindowID(g_window);
            event.key.keysym.scancode = key;
            SDL_PushEvent(&event);
            event.type = SDL_KEYUP;
            event.key.state = SDL_RELEASED;
            SDL_PushEvent(&event);
        }
    }''')


def check(log, language, verify_intro=False):
    lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
    diagnostics = [line for line in lines if line.startswith(("[title-", "[ee] stopped"))]
    print("\n".join(diagnostics))
    initial = next(line for line in diagnostics if line.startswith("[title-initial]")).split(" ", 2)[2]
    assert initial.startswith("The Sims 2: Castaway"), initial
    for key in ("F6", "Shift+F1", "F1"):
        assert key in initial, initial
    confirm = next(line for line in diagnostics if "Return | focus=" in line)
    assert confirm.endswith("focus=" + ("Polski" if language == "pl" else "English")), confirm
    changes = [line.split(" ", 2)[1:] for line in diagnostics if line.startswith("[title-set]")]
    if language == "en":
        assert not changes, changes
        expected = initial
    else:
        assert len(changes) == 1, changes
        frame, expected = changes[0]
        assert int(frame) >= 1269 and "Bezludna Wyspa" in expected, changes
    for line in diagnostics:
        if match := re.match(r"^\[title-sample\] (\d+) (.+) \| focus=", line):
            frame, title = match.groups()
            assert title == (expected if int(frame) >= 1400 else initial), line
    if verify_intro:
        intro = next((line for line in lines if line.startswith("[menu-speech]") and
                      "F6 reads the screen. Shift+F1 lists shortcuts." in line), "")
        assert intro and int(intro.split()[1]) < 1269 and "The Sims 2: Castaway." in intro, intro
        print(intro)
    print(f"[title-result] {language}: {len(changes)} setter calls")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--locale", choices=("pl", "en"), default="pl")
    parser.add_argument("--reuse", action="store_true")
    parser.add_argument("--inspect-log", action="store_true")
    parser.add_argument("--verify-intro", action="store_true")
    args = parser.parse_args()
    executable = FIXTURE / "The Sims 2 - Bezludna Wyspa.exe"
    log = FIXTURE / f"title-{args.locale}.log"
    if not args.inspect_log:
        if not args.reuse:
            SCANNER["prepare"].__globals__["FIXTURE"] = FIXTURE
            SCANNER["prepare"](MENU["GAME"] / "Saves/zapis.dat")
            MENU["make_executable"].__globals__.update(
                TEST=FIXTURE, instrument_window=instrument_window, instrument_speech=SCANNER["instrument_speech"],
            )
            MENU["make_executable"](executable, include_ui=False)
        os.environ["TITLE_TEST_LOCALE"] = args.locale
        WORLD["run"].__globals__["TEST"] = FIXTURE
        WORLD["run"](executable, log, 2095)
    check(log, args.locale, args.verify_intro)


if __name__ == "__main__":
    main()
