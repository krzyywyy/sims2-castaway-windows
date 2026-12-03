"""Test general Home and place a handcrafted table under a roof on a private card."""

from pathlib import Path
import runpy
import subprocess
import sys


here = Path(__file__).resolve().parent
driver = runpy.run_path(str(here / "shelter_placement_regression.py"))
fixture = driver["FIXTURE"]
scanner = driver["SCANNER"]
menu = driver["MENU"]
world = driver["WORLD"]
test_bed = "--bed" in sys.argv
wide_roof = "--wide" in sys.argv


def instrument_window(source):
    source = driver["instrument_window"](source, pier=not wide_roof, furniture=True, home_only=not wide_roof)
    if wide_roof:
        source = source.replace("Maleńki dach szałasu", "Mały dach szałasu")
    if not test_bed:
        source = source.replace("if (visit_pier) {", "if (false) {", 1)
        source = source.replace("stage = only_home ? 8 : 9;", "stage = only_home ? 32 : 9;")
        source = source.replace("            } else if (!quit_requested) {", """            } else if (stage == 32) {
                    stage = 27;
                    steps = 0;
                    act(SDL_SCANCODE_ESCAPE, 60);
                } else if (!quit_requested) {""", 1)
    start = source.index("            } else if (stage == 16) {")
    stop = source.index("            } else if (stage == 19) {", start)
    source = source[:start] + r'''            } else if (stage == 16) {
                if (text.starts_with("Pauza.") && focus.find("Plany") != std::string::npos) {
                    stage = 17;
                    steps = 0;
                    act(SDL_SCANCODE_SPACE, 84);
                } else if (steps++ < 15)
                    act(text.starts_with("Pauza.") ? SDL_SCANCODE_RIGHT : SDL_SCANCODE_ESCAPE, 35);
                else stage = 8;
            } else if (stage == 17) {
                std::fprintf(stderr, "[table-plan-categories] %llu %s\n", (unsigned long long)frame, text.c_str());
                if (text.starts_with("Plany i pomysły") && focus.find("Plany stołu") != std::string::npos) {
                    stage = 18;
                    steps = 0;
                    act(SDL_SCANCODE_RETURN, 115, 0, true);
                } else if (steps++ < 16) {
                    if (focus.find("Plany dachu") != std::string::npos ||
                        focus.find("Plany specjalne") != std::string::npos)
                        act(SDL_SCANCODE_UP, 30);
                    else act(SDL_SCANCODE_RIGHT, 30);
                } else stage = 8;
            } else if (stage == 18) {
                std::fprintf(stderr, "[table-plan] %llu %s\n", (unsigned long long)frame, text.c_str());
                if (text.find("Stolik do szałasu") != std::string::npos &&
                    text.find("Możesz zbudować") != std::string::npos) {
                    stage = 19;
                    act(SDL_SCANCODE_SPACE, 104);
                } else if (steps++ < 10) act(SDL_SCANCODE_DOWN, 30);
                else stage = 8;
''' + source[stop:]
    source = source.replace("if (visit_pier && !second_shelter)", "if (!valid && !second_shelter)")
    if test_bed:
        source = source.replace("Plany stołu", "Plany łóżka").replace("Stolik do szałasu", "Zaimprowizowane posłanie")
        source = source.replace("[table-plan", "[bed-plan")
        if not wide_roof:
            source = source.replace("input.key == SDL_SCANCODE_F ? 435 : input.key == SDL_SCANCODE_W", "input.key == SDL_SCANCODE_W")
            source = source.replace("""                    shelter_test_outdoor.store(true);
                    stage = 20;
                    next = frame + 30;""", """                    stage = 20;
                    act(SDL_SCANCODE_HOME, 125);""", 1)
        else:
            source = source.replace("""                    else act(SDL_SCANCODE_RIGHT, 30);""", """                    else if (focus.find("Plany stołu") != std::string::npos) act(SDL_SCANCODE_LEFT, 30);
                    else act(SDL_SCANCODE_RIGHT, 30);""", 1)
        source = source.replace("static bool second_shelter = false;", "static bool second_shelter = false;\n        static unsigned rotations = 0;")
        source = source.replace("                if (valid || steps >= 5) {", """                if (!valid && rotations < 3) {
                    ++rotations;
                    stage = 31;
                    act(SDL_SCANCODE_F, 30, 0, true);
                } else if (valid || steps >= 5) {""", 1)
        source = source.replace("                        second_shelter = true;", "                        second_shelter = true;\n                        rotations = 0;", 1)
    return source


def instrument_world(source):
    source = driver["instrument_world"](source)
    start = source.index('            if (!roof && !floor && source != "electronics_radio_airplane"')
    stop = source.index("            const auto tile", start)
    source = source[:start] + source[stop:]
    marker = "            const auto bits = tile_flag(anchor);"
    return source.replace(marker, marker + '''
            if (!roof && !floor && !(bits & 8) &&
                !source.starts_with("bed_") && !source.starts_with("table_")) continue;''', 1)


if __name__ == "__main__":
    scanner["prepare"].__globals__["FIXTURE"] = fixture
    scanner["prepare"](menu["GAME"] / "Saves/zapis.dat")
    menu["make_executable"].__globals__.update(TEST=fixture, instrument_window=instrument_window,
        instrument_ui=driver["instrument_ui"], instrument_speech=scanner["instrument_speech"])
    world["run"].__globals__["TEST"] = fixture
    if wide_roof:
        class LongerRun:
            @staticmethod
            def run(*args, **kwargs):
                kwargs["timeout"] = 220
                return subprocess.run(*args, **kwargs)

        world["run"].__globals__["subprocess"] = LongerRun
    executable = fixture / "The Sims 2 - Bezludna Wyspa.exe"
    menu["make_executable"](executable, extra_sources=(("/native/world.cpp", instrument_world),))
    log_name = "bed-wide.log" if wide_roof else "bed.log" if test_bed else "table.log"
    world["run"](executable, fixture / log_name, 10500 if wide_roof else 8800)
