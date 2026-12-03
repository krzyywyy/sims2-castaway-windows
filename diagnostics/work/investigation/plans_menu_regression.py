"""Silently exercise the pause and Plans menus after a real packaged launch."""

from argparse import ArgumentParser
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
WORLD = runpy.run_path(str(HERE / "world_after_load_regression.py"))
MENU = WORLD["MENU"]
TEST = WORLD["TEST"]


def instrument_window(source):
    source = WORLD["instrument_window"](source)
    start = source.index("    static constexpr WorldInput world_keys[]{")
    stop = source.index("    static std::size_t world_index", start)
    source = source[:start] + r'''    static constexpr WorldInput world_keys[]{
        {220, SDL_SCANCODE_DOWN}, {260, SDL_SCANCODE_DOWN}, {300, SDL_SCANCODE_DOWN},
        {340, SDL_SCANCODE_DOWN}, {380, SDL_SCANCODE_DOWN}, {420, SDL_SCANCODE_DOWN},
        {460, SDL_SCANCODE_DOWN}, {500, SDL_SCANCODE_DOWN}, {540, SDL_SCANCODE_DOWN}, {580, SDL_SCANCODE_DOWN},
        {1269, SDL_SCANCODE_RETURN, 0, true}, {1711, SDL_SCANCODE_RETURN, 0, true},
        {1847, SDL_SCANCODE_P, 0, true}, {2138, SDL_SCANCODE_RETURN, 0, true},
        {2312, SDL_SCANCODE_RETURN, 0, true}, {2414, SDL_SCANCODE_RETURN, 0, true},
        {2550, SDL_SCANCODE_RETURN, 0, true}
    };
''' + source[stop:]
    start = source.index("    if (frame >= 4240) {")
    stop = source.index("\n#ifdef CASTAWAY_ACCESSIBILITY", start)
    return source[:start] + r'''    if (frame >= 3010) {
        static std::uint64_t checked = 0, next_ack = 3010, world_since = 0, pause_started = 0, opened = 0, plans_ready = 0;
        static std::uint64_t confirmed = 0;
        static std::size_t pause_index = 0, grid_index = 0, recipe_index = 0;
        static unsigned seek_count = 0, choose_attempts = 0;
        static std::uint64_t next_seek = 0, next_choose = 0;
        static constexpr WorldInput pause_keys[]{
            {50, SDL_SCANCODE_DOWN}, {65, SDL_SCANCODE_UP},
            {80, SDL_SCANCODE_DOWN}, {95, SDL_SCANCODE_UP}, {110, SDL_SCANCODE_F6}
        };
        static constexpr WorldInput grid_keys[]{
            {30, SDL_SCANCODE_F6}, {55, SDL_SCANCODE_RIGHT}, {75, SDL_SCANCODE_RIGHT},
            {95, SDL_SCANCODE_DOWN}, {115, SDL_SCANCODE_UP}, {135, SDL_SCANCODE_LEFT}
        };
        static constexpr WorldInput recipe_keys[]{
            {62, SDL_SCANCODE_F6}, {82, SDL_SCANCODE_DOWN}, {104, SDL_SCANCODE_UP},
            {126, SDL_SCANCODE_RIGHT}, {148, SDL_SCANCODE_LEFT}, {182, SDL_SCANCODE_F6},
            {217, SDL_SCANCODE_ESCAPE}, {252, SDL_SCANCODE_F6}
        };
        if (frame != checked) {
            checked = frame;
            if (!pause_started) {
                const auto context = castaway::ui::keyboard_context();
                if (context.world) {
                    if (!world_since) world_since = frame;
                    if (frame >= world_since + 110) {
                        pause_started = frame;
                        send_world_input({frame, SDL_SCANCODE_ESCAPE});
                    }
                } else {
                    world_since = 0;
                    if (frame >= next_ack) {
                        const auto focus = castaway::ui::read(true);
                        const auto text = castaway::ui::read(false);
                        if (focus == "Selected. OK." || focus == "Selected. Ok." ||
                            focus == "Wybrano. OK." || focus == "Wybrano. Ok.") {
                            send_world_input({frame, SDL_SCANCODE_RETURN, 0, true});
                            next_ack = frame + 60;
                        } else if (text.find("Moneywell") != std::string::npos && focus != "Wybrano. Nie." && focus != "Selected. No.") {
                            send_world_input({frame, SDL_SCANCODE_DOWN});
                            next_ack = frame + 16;
                        } else if (text.find("Moneywell") != std::string::npos) {
                            send_world_input({frame, SDL_SCANCODE_RETURN, 0, true});
                            next_ack = frame + 60;
                        }
                    }
                }
            } else if (pause_index < std::size(pause_keys) && frame >= pause_started + pause_keys[pause_index].frame) {
                send_world_input(pause_keys[pause_index++]);
            } else if (!opened && pause_index == std::size(pause_keys) && frame >= pause_started + 135 && frame >= next_seek) {
                const auto focus = castaway::ui::read(true);
                if (focus.find("Plany") != std::string::npos || focus.find("Plans") != std::string::npos) {
                    opened = frame;
                    std::fprintf(stderr,"[plans-open] %llu %s\n", (unsigned long long)frame, focus.c_str());
                    send_world_input({frame, SDL_SCANCODE_SPACE});
                } else if (seek_count++ < 9) {
                    send_world_input({frame, SDL_SCANCODE_RIGHT});
                    next_seek = frame + 25;
                }
            } else if (opened && !plans_ready) {
                if (castaway::ui::read(false).starts_with("Plany i pomysły")) {
                    plans_ready = frame;
                    std::fprintf(stderr,"[plans-ready] %llu\n", (unsigned long long)frame);
                }
            } else if (plans_ready && grid_index < std::size(grid_keys) && frame >= plans_ready + grid_keys[grid_index].frame) {
                send_world_input(grid_keys[grid_index++]);
            } else if (plans_ready && grid_index == std::size(grid_keys) && !confirmed &&
                       frame >= plans_ready + 157 && frame >= next_choose) {
                const auto focus = castaway::ui::read(true);
                if (focus.find("Plany palenisk i pieców") != std::string::npos &&
                    focus.find("niedost") == std::string::npos && focus.find("Niedost") == std::string::npos) {
                    confirmed = frame;
                    std::fprintf(stderr,"[plans-confirm] %llu %s\n", (unsigned long long)frame, focus.c_str());
                    send_world_input({frame, SDL_SCANCODE_RETURN, 0, true});
                } else if (choose_attempts++ < 8) {
                    send_world_input({frame, choose_attempts == 4 ? SDL_SCANCODE_UP : SDL_SCANCODE_RIGHT});
                    next_choose = frame + 30;
                }
            } else if (confirmed && recipe_index < std::size(recipe_keys) && frame >= confirmed + recipe_keys[recipe_index].frame) {
                send_world_input(recipe_keys[recipe_index++]);
            } else if (confirmed && recipe_index == std::size(recipe_keys) && frame >= confirmed + 280 && !quit_requested) {
                quit_requested = true;
                SDL_Event event{};
                event.type = SDL_QUIT;
                SDL_PushEvent(&event);
            }
        }
    }''' + source[stop:]


def instrument_ui(source):
    replace = MENU["replace_once"]
    source = WORLD["instrument_ui"](source)
    source = replace(source, "    if (!trace || text.empty()) return;",
                     '    if (text.empty() || (!trace && !name.starts_with("BBS_") && !name.starts_with("PAZ_"))) return;')
    source = replace(source, "void localized(Address owner, const std::string &key, std::string text) {",
                     r'''void localized(Address owner, const std::string &key, std::string text) {
    if (key.starts_with("BBS_") || key == "PAZ_TabName" || key == "KFT_PlanName")
        std::fprintf(stderr,"[plans-native] %llu %08x %s = %s\n", (unsigned long long)ps2::frames_run(),
                     owner, key.c_str(), text.c_str());''')
    category = '    const bool entering = opening || state.owner != owner || state.focus < 0;'
    if category in source:
        has_availability = 'void read_plan_category(Address target, unsigned index, bool opening, std::optional<bool> available)' in source
        availability = 'available ? static_cast<int>(*available) : -1' if has_availability else '-1'
        trace_category = r'''    std::fprintf(stderr, "[plans-category] %llu %08x %u %d available=%d %s\n",
                 (unsigned long long)ps2::frames_run(), target, index, opening, ''' + availability + ', name.c_str());'
        source = replace(source, category, category + "\n" + trace_category)
    apt = '            args = {apt_menu_keys[index], 0, 2};'
    if apt in source:
        source = replace(source, apt, apt + r'''
            if (screen == Screen::plans)
                std::fprintf(stderr,"[plans-apt] %llu %08x %u %u\n", (unsigned long long)ps2::frames_run(), target, index, args[0]);''')
    source = replace(source, '            if (pal::symbol(reg(17)) == "BBS_Hilite") record(pc, reg(31), "BBS_Hilite", pal::symbol(reg(18)));',
                     r'''            if (const auto name = pal::symbol(reg(17)); name.starts_with("BBS_")) {
                const auto value = pal::symbol(reg(18));
                std::fprintf(stderr,"[plans-callback] %llu %08x %s = %s\n", (unsigned long long)ps2::frames_run(),
                             reg(16), name.c_str(), value.c_str());
                record(pc, reg(31), name, value);
            }''')
    source = replace(source, "void read_game_preferences() {", r'''void trace_plans_clip() {
    const auto frame = ps2::frames_run();
    if (!(frame >= 3382 && frame <= 3550) && !(frame >= 3720 && frame <= 3780)) return;
    static Address properties = 0;
    static std::uint64_t seen = 0;
    static unsigned attempts = 0;
    if (!properties && attempts < 2 && frame >= (attempts ? 3391u : 3382u)) {
        ++attempts;
        for (Address address = 0x10010; address < ps2::kRamSize - 4; address += 4) {
            if (pal::load<Address>(address) != flash_clip_vtable) continue;
            const auto props = pal::load<Address>(address - 8);
            if (flash_member(props,"bArr") && flash_member(props,"idObj") &&
                flash_member(props,"setupLayout") && flash_member(props,"updTxt")) {
                properties = props;
                std::fprintf(stderr,"[plans-clip] %llu clip %08x props %08x\n",
                             (unsigned long long)frame, address - 8, properties);
                break;
            }
        }
        if (!properties) std::fprintf(stderr,"[plans-clip] %llu clip missing\n", (unsigned long long)frame);
    }
    if (!properties || frame == seen) return;
    seen = frame;
    const auto field = [](Address props, std::string_view key) {
        return pal::load<Address>(flash_member(props,key));
    };
    static bool root_sampled = false;
    if (!root_sampled) {
        root_sampled = true;
        const auto engine = pal::load<Address>(0x0052b4b8);
        const auto list = pal::load<Address>(engine + 0x28);
        for (Address root = pal::load<Address>(list), tried = 0; root && tried < 48; ++tried, root = pal::load<Address>(root + 0x54)) {
            if (pal::load<Address>(root + 0x58) & 0x1ffff) continue;
            const auto root_cih = pal::load<Address>(root + 0x4c);
            const auto function = field(pal::load<Address>(root_cih + 0xc), "bbsSel");
            const auto owner = pal::load<Address>(function + 0x24);
            const auto owner_props = pal::load<Address>(pal::load<Address>(owner + 0x4c) + 0xc);
            std::fprintf(stderr,"[plans-root] %llu %08x func=%08x vt=%08x owner=%08x props=%08x\n",
                         (unsigned long long)frame, root, function, pal::load<Address>(function + 8), owner, owner_props);
            break;
        }
    }
    const auto array_item = [](Address array, unsigned index) -> Address {
        if (pal::load<Address>(array + 8) != 0x004e3128 || index >= pal::load<unsigned>(array + 0x2c)) return 0;
        return pal::load<Address>(pal::load<Address>(array + 0x24) + index * 4);
    };
    const auto row = field(properties,"SEL_ROW");
    const auto col = field(properties,"SEL_COL");
    const auto lockout = field(properties,"LOCKOUT");
    const auto row_index = pal::load<unsigned>(row + 0xc);
    const auto col_index = pal::load<unsigned>(col + 0xc);
    const auto b_arr = field(properties,"bArr");
    const auto rows = array_item(b_arr, row_index);
    const auto tile = array_item(rows, col_index);
    const auto tile_vtable = pal::load<Address>(tile + 8);
    const auto cih = pal::load<Address>(tile + 0x4c);
    const auto tile_props = tile_vtable == flash_object_vtable ? tile + 0xc :
        tile_vtable == 0x004e50a0 && pal::in_ram(cih,0x18) ? pal::load<Address>(cih + 0xc) : 0;
    const auto id_object = field(properties,"idObj");
    char alias[40]{};
    std::snprintf(alias,sizeof alias,"icn_%u_%02u", row_index, col_index);
    const auto alias_tile = pal::load<Address>(id_object + 8) == flash_object_vtable ? field(id_object + 0xc, alias) : 0;
    const auto id = field(tile_props,"ID");
    const auto active = field(tile_props,"ACTIVE");
    const auto enabled = field(tile_props,"ENABLED");
    const auto label = pal::load<Address>(id + 8) == 0x004f0e10 ? pal::symbol(pal::load<Address>(id + 0xc) + 8) : std::string{};
    const auto known_tile = !label.empty() && pal::load<Address>(id_object + 8) == flash_object_vtable ?
        field(id_object + 0xc, "icn_" + label) : 0;
    const std::array sample{row_index, col_index, pal::load<unsigned>(lockout+0xc), tile, id,
                            pal::load<unsigned>(active+0xc), pal::load<unsigned>(enabled+0xc)};
    static std::array<unsigned, 7> previous{};
    if (previous == sample) return;
    previous = sample;
    std::fprintf(stderr,"[plans-clip] %llu row=%08x:%u col=%08x:%u lockout=%08x:%u array=%08x rowarr=%08x tile=%08x coord-alias=%08x id-alias=%08x cih=%08x cih-vt=%08x ID=%s ACTIVE=%08x:%u ENABLED=%08x:%u\n",
                 (unsigned long long)frame, pal::load<Address>(row+8), row_index, pal::load<Address>(col+8), col_index,
                 pal::load<Address>(lockout+8), pal::load<unsigned>(lockout+0xc), b_arr, rows, tile, alias_tile, known_tile,
                 cih, pal::load<Address>(cih+0x14), label.c_str(),
                 pal::load<Address>(active+8), pal::load<unsigned>(active+0xc), pal::load<Address>(enabled+8), pal::load<unsigned>(enabled+0xc));
    static Address last_tile = 0;
    if (tile && tile != last_tile && pal::in_ram(tile, 0x60)) {
        last_tile = tile;
        std::fprintf(stderr,"[plans-tile] %llu %08x vt=%08x props=%08x",
                     (unsigned long long)frame, tile, tile_vtable, tile_props);
        for (Address offset = 0; offset < 0x60; offset += 4)
            std::fprintf(stderr," %08x", pal::load<Address>(tile+offset));
        std::fputc('\n',stderr);
    }
}

void read_game_preferences() {''')
    source = replace(source, '    if (pc == ui_update) {',
                     '    if (pc == ui_update) {\n        trace_plans_clip();')
    marker = 'std::string read(bool focus_only) {\n    std::lock_guard lock(frontend.mutex);\n    const auto active = active_screen();'
    return replace(source, marker, marker + r'''
    if (ps2::frames_run() >= 2600) {
        const auto screen = active ? static_cast<int>(*active) : -1;
        const auto owner = active ? panel(*active).owner : 0;
        const auto index = active ? panel(*active).focus : -1;
        static int last_screen = -2, last_index = -2;
        static Address last_owner = 0;
        if (screen != last_screen || index != last_index || owner != last_owner) {
            last_screen = screen;
            last_index = index;
            last_owner = owner;
            std::fprintf(stderr,"[plans-screen] %llu %d %08x %d\n", (unsigned long long)ps2::frames_run(), screen, owner, index);
        }
    }''')


def report(log):
    for row in log.read_text(encoding="utf-8", errors="replace").splitlines():
        if row.startswith(("[plans-", "[ui]", "[mc]", "[ee] stopped")):
            print(row)
        elif row.startswith(("[world-key]", "[menu-focus]", "[menu-speech]")) and int(row.split()[1]) >= 2600:
            print(row)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--tag", choices=("baseline", "baseline-control", "candidate", "final", "grid", "grid-fixed"), default="baseline")
    parser.add_argument("--frames", type=int, default=6170)
    parser.add_argument("--inspect-log", action="store_true")
    args = parser.parse_args()
    window, ui = instrument_window, instrument_ui
    if args.tag == "baseline-control" and not args.inspect_log:
        window = lambda source: (TEST / "plans-old-window.cpp").read_text(encoding="utf-8").replace(
            "if (frame >= 2600) {\n        static std::uint64_t checked = 0, next_ack = 2600,",
            "if (frame >= 3010) {\n        static std::uint64_t checked = 0, next_ack = 3010,",
        )
        ui = lambda source: (TEST / "plans-old-ui.cpp").read_text(encoding="utf-8")
    MENU["make_executable"].__globals__.update(TEST=TEST, instrument_window=window, instrument_ui=ui)
    executable = TEST / "The Sims 2 - Bezludna Wyspa.exe"
    log = TEST / f"plans-{args.tag}.log"
    if not args.inspect_log:
        MENU["make_executable"](executable)
        WORLD["run"](executable, log, args.frames)
    report(log)


if __name__ == "__main__":
    main()
