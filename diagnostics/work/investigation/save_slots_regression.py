"""Drive the stock save and load menus with two private Windows save files."""

from argparse import ArgumentParser
from hashlib import sha256
import os
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
SCANNER = runpy.run_path(str(HERE / "scanner_groups_regression.py"))
MENU = SCANNER["MENU"]
WORLD = SCANNER["WORLD"]
FIXTURE = HERE / "save-slots-private"


def instrument_window(source):
    source = "#include <fstream>\n" + SCANNER["instrument_window"](source)
    source = source.replace("""        {1711, SDL_SCANCODE_RETURN, 0, true}, {1847, SDL_SCANCODE_P, 0, true},
        {2138, SDL_SCANCODE_RETURN, 0, true}, {2312, SDL_SCANCODE_RETURN, 0, true},
        {2414, SDL_SCANCODE_RETURN, 0, true}, {2550, SDL_SCANCODE_RETURN, 0, true}""", """        {1711, SDL_SCANCODE_RETURN, 0, true}, {1847, SDL_SCANCODE_P, 0, true}""", 1)
    begin = source.index("    if (frame >= 3000 && world_index")
    end = source.index("\n#ifdef CASTAWAY_ACCESSIBILITY", begin)
    return source[:begin] + r'''    if (frame >= 2000 && world_index == std::size(world_keys)) {
        static const std::string scenario = std::getenv("SAVE_SLOT_SCENARIO");
        static const std::string requested = scenario == "load-second" ? "Plik zapisów 2" : "Plik zapisów 1";
        static unsigned stage = 0;
        static unsigned command_read = 0;
        static std::uint64_t next = 2040;
        if (frame >= next) {
            const auto context = castaway::ui::keyboard_context();
            const auto focus = castaway::ui::read(true);
            const auto text = castaway::ui::read(false);
            const auto matches = [&](const char *marker) { return text.find(marker) != std::string::npos; };
            const auto act = [&](SDL_Scancode key, unsigned wait = 35, bool held = false) {
                send_world_input({frame, key, 0, held});
                next = frame + wait;
            };
            const auto enter = [&](unsigned wait = 55) { act(SDL_SCANCODE_RETURN, wait, true); };
            const auto yes = [&]() {
                if (focus.find("Nie.") != std::string::npos) act(SDL_SCANCODE_DOWN);
                else enter(72);
            };
            if (frame % 25 == 0) {
                unsigned nonce, phase, key;
                std::string target;
                std::ifstream input("save-slots-control.txt");
                if (input >> target >> nonce >> phase >> key && target == scenario &&
                    nonce > command_read && phase <= 9 && key < SDL_NUM_SCANCODES) {
                    command_read = nonce;
                    stage = phase;
                    act(static_cast<SDL_Scancode>(key), 65, true);
                }
            }
            if (frame < next) return;
            if (frame % 250 == 0)
                std::fprintf(stderr, "[slots-phase] %llu %u %s | %s\n", (unsigned long long)frame, stage, focus.c_str(), text.c_str());
            if (stage == 0) {
                if (matches("Ekran tytułowy")) act(SDL_SCANCODE_P, 100, true);
                else if (frame >= 2138 && matches("Kontynuuj grę")) {
                    stage = 1;
                    enter(90);
                }
            } else if (stage == 1) {
                if (matches("Menu główne") && matches("Kontynuuj grę")) enter(105);
                else if (matches("Wybierz plik") || matches("Plik zapisów ")) {
                    if (focus.find(requested) == std::string::npos) act(SDL_SCANCODE_DOWN);
                    else {
                        std::fprintf(stderr, "[slots-load-selected] %llu %s\n", (unsigned long long)frame, focus.c_str());
                        stage = 2;
                        enter(100);
                    }
                }
            } else if (stage == 2) {
                if (matches("Wczytać grę z tego pliku")) yes();
                else if (matches("Wczytywanie zakończone") || matches("Wczytano grę")) {
                    std::fprintf(stderr, "[slots-load-complete] %llu %s\n", (unsigned long long)frame, text.c_str());
                    stage = 3;
                    enter(110);
                } else if (context.world && frame >= 2650) stage = 3;
                else if (focus.find("OK.") != std::string::npos && !matches("Wczytuję")) enter();
            } else if (stage == 3) {
                if (context.world && frame >= 3150) {
                    std::fprintf(stderr, "[slots-world] %llu %s\n", (unsigned long long)frame, scanner_test_speech.c_str());
                    stage = scenario == "save-second" ? 4 : 9;
                    act(SDL_SCANCODE_F3, 80);
                } else if (matches("Wczytywanie zakończone") || matches("Wczytano grę")) enter(105);
                else if (focus == "Wybrano. OK." || focus == "Wybrano. Ok." ||
                           (matches("samouczk") && focus == "Wybrano. Nie.")) enter();
                else if (matches("samouczk") && focus == "Wybrano. Tak.") act(SDL_SCANCODE_DOWN);
            } else if (stage == 4) {
                if (context.world) {
                    stage = 5;
                    act(SDL_SCANCODE_ESCAPE, 70);
                }
            } else if (stage == 5) {
                if (matches("Pauza.") && matches("Zapisz / Wyjdź")) {
                    stage = 6;
                    enter(72);
                } else if (matches("Pauza.")) {
                    const bool bottom = focus.find("Cele") != std::string::npos ||
                        focus.find("Zbiory") != std::string::npos || focus.find("Moda") != std::string::npos;
                    act(bottom ? SDL_SCANCODE_RIGHT : SDL_SCANCODE_DOWN);
                } else if (context.world) act(SDL_SCANCODE_ESCAPE, 70);
            } else if (stage == 6) {
                if (matches("Co chcesz zrobić?") && focus.find("Zapisz") != std::string::npos) {
                    stage = 7;
                    enter(100);
                } else if (matches("Co chcesz zrobić?")) act(SDL_SCANCODE_UP);
            } else if (stage == 7) {
                if (matches("Wybierz plik") || (matches("Plik zapisów ") && !matches("wymaga przygotowania"))) {
                    if (focus.find("Plik zapisów 2") == std::string::npos) act(SDL_SCANCODE_DOWN);
                    else {
                        std::fprintf(stderr, "[slots-save-selected] %llu %s\n", (unsigned long long)frame, focus.c_str());
                        stage = 8;
                        enter(82);
                    }
                }
            } else if (stage == 8) {
                if (matches("Czy go przygotować") || matches("Przygotowanie pliku usunie") ||
                    matches("Zapisać grę w tym pliku") || matches("Zastąpić poprzedni zapis")) yes();
                else if (matches("Plik zapisów jest gotowy")) enter(105);
                else if (matches("Zapis zakończony") || matches("Zapisywanie zakończone")) {
                    std::fprintf(stderr, "[slots-save-complete] %llu %s\n", (unsigned long long)frame, text.c_str());
                    stage = 9;
                    enter(130);
                }
            } else if (!quit_requested) {
                quit_requested = true;
                SDL_Event event{};
                event.type = SDL_QUIT;
                SDL_PushEvent(&event);
            }
        }
    }''' + source[end:]


def checksum(path):
    return sha256(path.read_bytes()).hexdigest() if path.exists() else None


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("scenario", choices=("save-second", "load-first", "load-second"))
    parser.add_argument("--rebuild", action="store_true")
    parser.add_argument("--build-only", action="store_true")
    args = parser.parse_args()
    executable = FIXTURE / "The Sims 2 - Bezludna Wyspa.exe"
    first = FIXTURE / "Saves/zapis.dat"
    second = FIXTURE / "Saves/zapis-2.dat"
    if not first.exists():
        SCANNER["prepare"].__globals__["FIXTURE"] = FIXTURE
        SCANNER["prepare"](MENU["GAME"] / "Saves/zapis.dat")
    if args.rebuild or not executable.exists():
        MENU["make_executable"].__globals__.update(
            TEST=FIXTURE, instrument_window=instrument_window, instrument_speech=SCANNER["instrument_speech"])
        MENU["make_executable"](executable, include_ui=False)
    if args.build_only:
        return

    before_first, before_second = checksum(first), checksum(second)
    log = FIXTURE / f"{args.scenario}.log"
    WORLD["run"].__globals__["TEST"] = FIXTURE
    os.environ["SAVE_SLOT_SCENARIO"] = args.scenario
    WORLD["run"](executable, log, 6400)
    text = log.read_text(encoding="utf-8", errors="replace")
    assert "[slots-load-selected]" in text and "[slots-world]" in text, log
    assert checksum(first) == before_first, "Slot 1 changed in the private fixture"
    if args.scenario == "save-second":
        assert "[slots-save-complete]" in text and "card file written:" in text, log
        assert second.stat().st_size == first.stat().st_size and checksum(second) != before_second, log
    else:
        assert checksum(second) == before_second, "Slot 2 changed during load"
    print(args.scenario, before_first, checksum(second))


if __name__ == "__main__":
    main()
