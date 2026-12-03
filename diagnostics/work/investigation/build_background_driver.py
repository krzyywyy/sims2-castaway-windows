from pathlib import Path
import json
import re
import subprocess
import sys


tests = Path(__file__).resolve().parent
workspace = tests.parents[1]
build = workspace / '.work/native-build'
out = tests / 'background-driver'
out.mkdir(exist_ok=True)
cache = (build / 'CMakeCache.txt').read_text(encoding='utf-8')
ninja = re.search(r'^CMAKE_MAKE_PROGRAM:FILEPATH=(.+)$', cache, re.M)[1]
no_window = subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS
database = json.loads(subprocess.check_output([
    ninja, '-t', 'compdb', 'CXX_COMPILER__ps2run_unscanned_Release', 'CXX_EXECUTABLE_LINKER__ps2run_Release',
], cwd=build, encoding='utf-8', creationflags=no_window))

compile_entry = next(entry for entry in database if entry['file'].endswith('/host/main.cpp'))
original = Path(compile_entry['file'])
source = original.read_text(encoding='utf-8')
hook = '        ps2::g_options.load_state_path = load_path;'
assert source.count(hook) == 1
include_at = source.index('namespace {')
driver_include = f'#include "{(tests / "background_driver.inc").as_posix()}"\n\n'
source = source[:include_at] + driver_include + source[include_at:]
source = source.replace(hook, hook + '\n        if (!window) background_commands();')
test_main = out / 'main.cpp'
test_main.write_text(source, encoding='utf-8')

native_walk = '--native-walk' in sys.argv[1:]
shore_walk = '--shore-walk' in sys.argv[1:]
edge_walk = '--edge-walk' in sys.argv[1:]
trace_walk = '--trace-walk' in sys.argv[1:]
trace_appearance = '--trace-appearance' in sys.argv[1:]
terrain_survey = '--terrain-survey' in sys.argv[1:]
terrain_query = '--terrain-query' in sys.argv[1:]
waypoint_file = next((Path(s.split('=', 1)[1]) for s in sys.argv[1:] if s.startswith('--waypoints=')), None)
assert sum((native_walk, shore_walk, edge_walk, trace_walk, trace_appearance, terrain_survey, terrain_query, bool(waypoint_file))) <= 1
variant = ('native-walk' if native_walk else 'shore-walk' if shore_walk else 'edge-walk' if edge_walk
           else 'trace-walk' if trace_walk else 'trace-appearance' if trace_appearance else 'terrain-survey' if terrain_survey
           else 'terrain-query' if terrain_query else 'waypoint-walk' if waypoint_file else '')
launcher = out / (f'ps2run-bg-{variant}.exe' if variant else 'ps2run-bg.exe')
object_path = out / 'main.cpp.obj'
compile_prefix = compile_entry['command'].split(' -MD ', 1)[0]
compile_command = compile_prefix + ' ' + subprocess.list2cmdline([
    '-I' + str(original.parent), '-o', str(object_path), '-c', str(test_main),
])
subprocess.run(compile_command, check=True, cwd=build, creationflags=no_window)

link_entry = next(entry for entry in database if entry['output'] == 'ps2run.exe')
link_command = link_entry['command'].split(' && ', 2)[1]
link_command = link_command.replace(compile_entry['output'], object_path.as_posix())
if trace_appearance:
    ui_entry = next(entry for entry in database if entry['file'].endswith('/native/ui.cpp'))
    ui_source = Path(ui_entry['file'])
    source = ui_source.read_text(encoding='utf-8')
    marker = '        state.grid_count = pal::load<int>(target + 0x98);'
    assert source.count(marker) == 1
    source = source.replace(marker, marker + '''
        const auto records = pal::load<Address>(target + 0xe8);
        if (records && state.grid_count >= 0 && state.grid_count <= 256) {
            std::fprintf(stderr, "[appearance] %llu %s / %s:", (unsigned long long)ps2::frame_count(),
                         value(state, "Tytuł").c_str(), value(state, "Kategoria").c_str());
            for (int i = 0; i < state.grid_count; ++i) {
                const auto record = records + 8u * static_cast<Address>(i);
                std::fprintf(stderr, " %08x", pal::load<std::uint32_t>(record));
            }
            std::fprintf(stderr, "\\n");
        }
''')
    test_ui = out / 'trace-appearance-ui.cpp'
    test_ui.write_text(source, encoding='utf-8')
    ui_object = out / 'trace-appearance-ui.cpp.obj'
    ui_compile = ui_entry['command'].split(' -MD ', 1)[0]
    subprocess.run(ui_compile + ' ' + subprocess.list2cmdline([
        '-I' + str(ui_source.parent), '-o', str(ui_object), '-c', str(test_ui),
    ]), check=True, cwd=build, creationflags=no_window)
    link_command = link_command.replace(ui_entry['output'], ui_object.as_posix())
elif variant:
    world_entry = next(entry for entry in database if entry['file'].endswith('/native/world.cpp'))
    world_source = Path(world_entry['file'])
    source = world_source.read_text(encoding='utf-8')
    if native_walk:
        marker = 'void apply_request(ps2::Cpu &cpu,'
        assert source.count(marker) == 1
        source = source.replace(marker, (tests / 'native_walk_probe.inc').read_text(encoding='utf-8') + '\n' + marker)
        marker = '    const auto goal = center_of(*destination);'
        assert source.count(marker) == 1
        source = source.replace(marker, '''    if (test_native_walk(cpu, actor, *destination)) {
        announce("Idę do celu. " + item.name + ".");
        return;
    }
''' + marker)
    elif shore_walk:
        marker = '    walking = Walking{item, grid, actor, frame, frame, distance_between(player, goal), {goal}};'
        assert source.count(marker) == 1
        source = source.replace(marker, '''    const Point coast[] = {{36.5f, 48.5f, 0}, {33.5f, 45.5f, 0}, {32.5f, 39.5f, 0}};
    std::vector<Point> path{goal};
    path.insert(path.end(), std::begin(coast), std::end(coast));
    walking = Walking{item, grid, actor, frame, frame, distance_between(player, path.back()), std::move(path)};
''')
    elif trace_walk:
        marker = '    const auto heading = camera_heading(direct);\n    auto autowalk ='
        assert source.count(marker) == 1
        source = source.replace(marker, '''    const auto heading = camera_heading(direct);
    static std::uint64_t last_trace = 0;
    if (ps2::frame_count() - last_trace >= 10) {
        last_trace = ps2::frame_count();
        const auto &route = walking ? walking : guided_walk;
        const auto next = route && !route->path.empty() ? route->path.back() : Point{};
        const auto direction = bearing(position, next, heading);
        const auto camera = load<Address>(direct + 4);
        const auto eye = load<Point>(camera + 0x660);
        const auto focus = load<Point>(camera + 0x6fc);
        const auto camera_vector = Point{focus.x - eye.x, focus.y - eye.y, focus.z - eye.z};
        const auto model = load<Address>(actor + 0x5f0);
        std::fprintf(stderr, "[movement] %llu xy %.3f %.3f z %.2f yaw %.3f pad %.2f %.2f cam %08x view %.3f %.3f %.3f avatar %.3f next %.2f %.2f want %.3f %.3f replans %d\\n",
                     (unsigned long long)ps2::frame_count(), position.x, position.y, position.z, heading,
                     load<float>(direct + 0x34), load<float>(direct + 0x38), camera,
                     camera_vector.x, camera_vector.y, camera_vector.z, load<float>(model + 0x160), next.x, next.y,
                     direction.right, direction.forward, route ? route->replans : -1);
    }
    auto autowalk =''')
    elif waypoint_file:
        waypoints = [tuple(map(float, line.split())) for line in waypoint_file.read_text().splitlines() if line.strip()]
        assert all(len(p) == 2 for p in waypoints)
        points = ', '.join(f'Point{{{x:.3f}f, {y:.3f}f, 0}}' for x, y in reversed(waypoints))
        marker = 'void apply_request(ps2::Cpu &cpu,'
        source = source.replace(marker, f'''std::vector<Point> test_path(Point target) {{
    return {{target, {points}}};
}}

''' + marker)
        source = source.replace('distance_between(player, goal), {goal}};',
                                'distance_between(player, test_path(goal).back()), test_path(goal)};')
        source = source.replace('distance_between(position, *target), {*target}};',
                                'distance_between(position, test_path(*target).back()), test_path(*target)};')
    elif terrain_query:
        marker = '    check_relocation(cpu, actor, grid, position);'
        assert source.count(marker) == 1
        source = source.replace(marker, """    static bool surveyed = false;
    if (!surveyed) {
        surveyed = true;
        const auto table = load<Address>(actor + 0x50);
        const auto can_place = load<Address>(table + 0x134);
        const auto adjusted = actor + load<std::int16_t>(table + 0x130);
        const auto level = load<Address>(actor + 0xe0);
        const auto scratch = cpu.r[29].w[0] - 0x60;
        const auto previous_f12 = cpu.f[12];
        const int width = std::min(static_cast<int>(load<Address>(grid + 4)), 128);
        const int height = std::min(static_cast<int>(load<Address>(grid)), 128);
        for (int y = 1; y < height - 1 && !ps2::halted(); ++y) {
            for (int x = 1; x < width - 1 && !ps2::halted(); ++x) {
                store(scratch, Point{x + 0.5f, y + 0.5f, 0.0f});
                cpu.f[12] = std::bit_cast<std::uint32_t>(1000.0f);
                const auto found = game_call(cpu, 0x0018c4e8, {scratch, scratch + 0x10, 0});
                const auto elevation = found.value_or(0) ? load<float>(scratch + 0x10) : std::numeric_limits<float>::quiet_NaN();
                store(scratch, Tile{y * 16 + 8, x * 16 + 8});
                const auto passable = game_call(cpu, can_place, {adjusted, scratch, level, 0, 0});
                std::fprintf(stderr, "[ray] %d %d %.5g %u\\n", x, y, elevation, passable.value_or(0));
            }
        }
        cpu.f[12] = previous_f12;
    }
""" + marker)
    elif terrain_survey:
        marker = '    check_relocation(cpu, actor, grid, position);'
        assert source.count(marker) == 1
        source = source.replace(marker, '''    static std::uint64_t last_sample = 0;
    static int cell = 0;
    static std::optional<Tile> previous;
    const int width = std::clamp(static_cast<int>(load<Address>(grid + 4)) - 4, 0, 65);
    const int height = std::clamp(static_cast<int>(load<Address>(grid)) - 4, 0, 65);
    const int columns = (width + 3) / 4;
    const int rows = (height + 3) / 4;
    if (cell <= columns * rows && ps2::frame_count() - last_sample >= 4) {
        last_sample = ps2::frame_count();
        if (previous) {
            const auto measured = load<Tile>(actor + 0xc4);
            const auto local = instance_of(actor);
            std::fprintf(stderr, "[terrain] %2d %2d %.4f %.4f %d\\n", previous->column / 16, previous->row / 16,
                load<float>(actor + 0xcc), local ? load<Point>(local + 0x54).z : 0.0f, int(measured == *previous));
        }
        if (cell < columns * rows) {
            const auto next = Tile{(2 + 4 * (cell / columns)) * 16 + 8, (2 + 4 * (cell % columns)) * 16 + 8};
            if (relocate(cpu, actor, next)) previous = next;
            else previous.reset();
        }
        ++cell;
        return;
    }
''' + marker)
    else:
        updates = {
            'bool change_side = false, std::optional<Tile> approach = {})': (
                'bool change_side = false, std::optional<Tile> approach = {}, bool prefer_outer = false)'),
            '    for (const float radius : {1.0f, std::min(1.5f, reach), reach - 0.25f}) {': (
                '    std::array radii{1.0f, std::min(1.5f, reach), reach - 0.25f};\n'
                '    if (prefer_outer) std::swap(radii.front(), radii.back());\n'
                '    for (const float radius : radii) {'),
            'item.reach, previous, change_side, item.approach);': (
                'item.reach, previous, change_side, item.approach, !changing_location && item.passive_passage);'),
            '{}, false, route.item.approach);': '{}, false, route.item.approach, route.item.passive_passage);',
            'route.path.empty() && distance_between(player, target) <= route.item.reach': (
                'distance_between(player, target) <= route.item.reach'),
        }
        for previous, updated in updates.items():
            assert source.count(previous) == 1, previous
            source = source.replace(previous, updated)
    test_world = out / f'{variant}-world.cpp'
    test_world.write_text(source, encoding='utf-8')
    world_object = out / f'{variant}-world.cpp.obj'
    world_compile = world_entry['command'].split(' -MD ', 1)[0]
    subprocess.run(world_compile + ' ' + subprocess.list2cmdline([
        '-I' + str(world_source.parent), '-o', str(world_object), '-c', str(test_world),
    ]), check=True, cwd=build, creationflags=no_window)
    link_command = link_command.replace(world_entry['output'], world_object.as_posix())
link_command = link_command.replace('-o ps2run.exe', f'-o {launcher.as_posix()}')
link_command = link_command.replace('-Wl,--out-implib,libps2run.dll.a ', '')
subprocess.run(link_command, check=True, cwd=build, creationflags=no_window)
print(launcher)
