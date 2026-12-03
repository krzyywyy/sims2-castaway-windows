"""Verify keyboard scanner output while placing and building an actual open hut."""

from argparse import ArgumentParser
from pathlib import Path
import re
import runpy


HERE = Path(__file__).resolve().parent
HUT = runpy.run_path(str(HERE / "open_hut_regression.py"))
MENU = HUT["MENU"]
WORLD = HUT["WORLD"]
SCANNER = HUT["SCANNER"]
FIXTURE = HERE / "hut-scanner-private"


def instrument_window(original, adjacent=False):
    source = HUT["instrument_window"](original, finish=True)
    replace = MENU["replace_once"]
    start = source.index("            } else if (stage == 9) {")
    stop = source.index("            } else if (stage == 10) {", start)
    source = source[:start] + r'''            } else if (stage == 9) {
                const bool hut = speech.find(". Szałas.") != std::string::npos ||
                                 speech.find(". Otwarty szałas.") != std::string::npos;
                std::fprintf(stderr, "[hut-scan-keyboard] %llu %s\n", (unsigned long long)frame, speech.c_str());
                if (hut) {
                    std::fprintf(stderr, "[shelter-blueprint] %llu %s\n", (unsigned long long)frame, speech.c_str());
                    stage = 10;
                    act(SDL_SCANCODE_DELETE, 90);
                } else if (steps < 25) {
                    const bool next_category = steps++ % 3 == 0;
                    act(SDL_SCANCODE_PAGEDOWN, 25, next_category ? KMOD_LCTRL : 0);
                } else stage = 8;
''' + source[stop:]
    marker = '                    std::fprintf(stderr, "[shelter-checkpoint] %llu built=%d\\n", (unsigned long long)frame, shelter_test_built.load());'
    source = replace(source, marker, marker + r'''
                    if (shelter_test_built.load()) {
                        stage = 51;
                        steps = 0;
                        next = frame + 5;
                        return;
                    }''')
    marker = '            } else if (stage == 15) {'
    finished_hut = r'''            } else if (stage == 51) {
                std::fprintf(stderr, "[hut-post-build-keyboard] %llu %s\n", (unsigned long long)frame, speech.c_str());
                if (speech.starts_with("Budowle.") &&
                    (speech.find(". Szałas.") != std::string::npos || speech.find(". Otwarty szałas.") != std::string::npos)) {
                    HUT_DONE
                } else if (steps++ < 25) {
                    act(SDL_SCANCODE_PAGEDOWN, 25, speech.starts_with("Budowle.") ? 0 : KMOD_LCTRL);
                } else stage = 8;
'''
    if not adjacent:
        return replace(source, marker, finished_hut.replace("HUT_DONE", "stage = 8;") + marker)
    roof = HUT["DRIVER"]["instrument_window"](original, home_only=True)
    start = roof.index("            } else if (stage == 2) {")
    stop = roof.index("            } else if (stage == 9) {", start)
    roof = roof[start:stop]
    roof = replace(roof, "stage = only_home ? 8 : 9;", "stage = 58;")
    roof = re.sub(r"(stage (?:==|=) )([2-7])\b", lambda match: match[1] + str(int(match[2]) + 50), roof)
    start_roof = "stage = 52;\n                    steps = 0;\n                    act(SDL_SCANCODE_ESCAPE, 60);"
    return replace(source, marker, finished_hut.replace("HUT_DONE", start_roof) + roof + r'''            } else if (stage == 58) {
                std::fprintf(stderr, "[hut-neighbor] %llu actual_roof_parts=%d\n",
                    (unsigned long long)frame, shelter_test_roofs.load());
                stage = 8;
''' + marker)


def instrument_repair_window(original):
    source = HUT["DRIVER"]["instrument_window"](original)
    replace = MENU["replace_once"]
    source = replace(source,
        'speech.starts_with("Budowle.") && speech.find("Dach.") != std::string::npos',
        'speech.starts_with("Wymagające uwagi. Dach. Buduj.")')
    source = replace(source, 'speech.starts_with("Budowle.") ? 0 : KMOD_LCTRL',
        'speech.starts_with("Wymagające uwagi.") ? 0 : KMOD_LCTRL')
    start = source.index("            } else if (stage == 14) {")
    stop = source.index("            } else if (stage == 15) {", start)
    return source[:start] + r'''            } else if (stage == 14) {
                if (shelter_test_repair.load()) {
                    std::fprintf(stderr, "[hut-repair-available] %llu %s\n", (unsigned long long)frame, speech.c_str());
                    stage = 51;
                    steps = 0;
                    next = frame + 5;
                } else if (steps++ < 8) {
                    stage = 13;
                    next = frame + 135;
                } else stage = 8;
            } else if (stage == 51) {
                if (speech.starts_with("Wymagające uwagi. Dach. Napraw.")) {
                    std::fprintf(stderr, "[hut-repair-selected] %llu %s\n", (unsigned long long)frame, speech.c_str());
                    stage = 52;
                    act(SDL_SCANCODE_E, 31);
                } else if (steps++ < 18) {
                    act(SDL_SCANCODE_PAGEDOWN, 22, speech.starts_with("Wymagające uwagi.") ? 0 : KMOD_LCTRL);
                } else stage = 8;
            } else if (stage == 52) {
                const auto menu = castaway::world::read_interaction();
                if (menu.find("Napraw") != std::string::npos) {
                    std::fprintf(stderr, "[hut-repair-menu] %llu %s\n", (unsigned long long)frame, menu.c_str());
                    stage = 53;
                    act(SDL_SCANCODE_RETURN, 28);
                } else stage = 8;
            } else if (stage == 53) {
                std::fprintf(stderr, "[hut-repair-queued] %llu %s\n", (unsigned long long)frame, speech.c_str());
                stage = 8;
''' + source[stop:]


def instrument_world(source):
    source = HUT["instrument_world"](source)
    replace = MENU["replace_once"]
    marker = '        unsigned roofs = 0, floors = 0, built = 0;'
    source = replace(source, marker, r'''        for (const auto &scanned : items) {
            std::fprintf(stderr, "[hut-scanner-item] %llu group=%s id=%d ptr=%08x src=%s building=%d tasks=%llx task=%s | %s\n",
                (unsigned long long)ps2::frames_run(), category_names[static_cast<std::size_t>(scanned.category)],
                scanned.target.id, scanned.target.object, source_name(scanned.target.selector).c_str(),
                scanned.building.id, (unsigned long long)scanned.attention_actions, scanned.task.c_str(), scanned.name.c_str());
        }
''' + marker)
    marker = '            if (roof && !prev && in_lot(anchor,grid) && !(cpu.pc & ps2::kUnwind)) {'
    source = replace(source, marker, r'''            const bool architecture = roof || floor || source.starts_with("wall_") ||
                source.starts_with("door_") || source.starts_with("window_");
            if (architecture && in_lot(anchor, grid) && object_level == level && !(cpu.pc & ps2::kUnwind)) {
                const auto actions = available_actions(cpu, item.object, actor, false);
                const auto table = load<std::int16_t>(definition + 0x14);
                const auto selector_definition = load<Address>(item.selector + 0x38);
                std::fprintf(stderr, "[hut-native-component] %llu id=%d ptr=%08x src=%s guid=%08x selector_guid=%08x r=%d c=%d ttab=%d "
                    "stage=%d prev=%d next=%d actions=%zu\n", (unsigned long long)ps2::frames_run(), item.id, item.object,
                    source.c_str(), object_guid(item.object), load<Address>(selector_definition + 0x1c),
                    tile.row, tile.column, static_cast<int>(table), static_cast<int>(stage),
                    target_of(prev).id, target_of(load<Address>(item.object + 0x13c)).id, actions.size());
                for (const auto &action : actions)
                    std::fprintf(stderr, "[hut-component-action] %llu id=%d idx=%d target=%d %s\n",
                        (unsigned long long)ps2::frames_run(), item.id, action.index,
                        target_of(action.target).id, action.name.c_str());
            }
''' + marker)
    marker = '                !source.starts_with("door_")) continue;'
    source = replace(source, marker, '                !source.starts_with("door_") && !source.starts_with("window_")) continue;')
    return replace(source, '            if (floor && floors++ >= 18) continue;', '            if (floor) ++floors;')


def verify_groups(lines):
    results = {}
    item = re.compile(r"^\[hut-scanner-item\] (\d+) group=(.*?) id=.* \| (.*)$")
    survey = re.compile(r"^\[shelter-survey\] (\d+) roofs=(\d+) floorActors=\d+ built=(\d+)")
    for line in lines:
        if match := item.match(line):
            frame, group, label = match.groups()
            results.setdefault(frame, []).append((group, label))
    for line in lines:
        if match := survey.match(line):
            frame, roofs, built = match.groups()
            if roofs == "12":
                results["built" if built != "0" else "pending"] = results.get(frame, [])
            if roofs == "15":
                results["adjacent"] = results.get(frame, [])

    attention = "Wymagające uwagi"
    buildings = "Budowle"
    for phase in ("pending", "built"):
        entries = results.get(phase, [])
        huts = [group for group, label in entries if label in ("Szałas", "Otwarty szałas")]
        loose = [label for _, label in entries if label in ("Dach", "Ściana", "Okno", "Drzwi", "Podłoga")]
        print(f"[hut-group-result] {phase} huts={huts} loose_parts={loose}")
        if loose or huts.count(attention) > 1 or huts.count(buildings) > 1:
            raise SystemExit(f"Duplicate hut or separate hut parts in {phase} stage.")
        if phase == "pending" and huts != [attention]:
            raise SystemExit("The unfinished hut must appear once in Needs attention.")
        if phase == "built" and buildings not in huts:
            raise SystemExit("Missing completed hut in Structures.")
    if not any(line.startswith("[shelter-finish]") and "Buduj" in line for line in lines):
        raise SystemExit("Native building menu was not reached from the scanner.")
    if not any(line.startswith("[hut-post-build-keyboard]") and "Budowle. Szałas." in line for line in lines):
        raise SystemExit("The keyboard did not announce the built hut.")
    if "adjacent" in results:
        adjacent = results["adjacent"]
        if adjacent.count((buildings, "Szałas")) != 1 or adjacent.count((attention, "Dach")) != 1:
            raise SystemExit("The adjacent independent roof and the built hut need distinct entries.")
        print("[hut-group-result] adjacent built hut and independent pending roof")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--card", type=Path, default=MENU["GAME"] / "Saves/zapis.dat")
    parser.add_argument("--frames", type=int, default=7000)
    parser.add_argument("--tag", choices=("hut-scanner", "revised", "repair"), default="hut-scanner")
    scenario = parser.add_mutually_exclusive_group()
    scenario.add_argument("--adjacent", action="store_true")
    scenario.add_argument("--repair", action="store_true")
    parser.add_argument("--verify-groups", action="store_true")
    parser.add_argument("--verify-repair", action="store_true")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--inspect-log", action="store_true")
    mode.add_argument("--build-only", action="store_true")
    mode.add_argument("--run-only", action="store_true")
    args = parser.parse_args()
    executable = FIXTURE / "The Sims 2 - Bezludna Wyspa.exe"
    log = FIXTURE / f"{args.tag}.log"
    if not args.inspect_log and not args.run_only:
        SCANNER["prepare"].__globals__["FIXTURE"] = FIXTURE
        SCANNER["prepare"](args.card)
        make_window = instrument_repair_window if args.repair else lambda source: instrument_window(source, args.adjacent)
        MENU["make_executable"].__globals__.update(
            TEST=FIXTURE, instrument_window=make_window,
            instrument_ui=HUT["instrument_ui"], instrument_speech=SCANNER["instrument_speech"],
        )
        MENU["make_executable"](executable, extra_sources=(("/native/world.cpp", instrument_world),))
    if args.build_only:
        return
    if not args.inspect_log:
        WORLD["run"].__globals__["TEST"] = FIXTURE
        WORLD["run"](executable, log, args.frames)
    lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
    for line in lines:
        if line.startswith("[hut-scanner-item]") and ("group=Budowle " in line or "group=Wymagające uwagi " in line):
            print(line)
        if line.startswith(("[hut-neighbor]", "[hut-post-build-keyboard]", "[hut-repair-", "[shelter-blueprint]",
                            "[shelter-checkpoint]", "[shelter-finish]", "[shelter-survey]", "[ee] stopped")):
            print(line)
    if args.verify_groups:
        verify_groups(lines)
    if args.verify_repair:
        if any(line.startswith("[hut-repair-queued]") and "Dodano czynność. Napraw. Dach." in line for line in lines):
            print("[hut-group-result] independent repair task queued")
        else:
            raise SystemExit("The fixture did not queue a native repair through keyboard scanner.")


if __name__ == "__main__":
    main()
