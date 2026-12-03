from pathlib import Path
from shutil import copy2
import os
import subprocess

root = Path.cwd()
private = root/".work/investigation"
base = (private/"pc_keyboard_driver.py").read_text(encoding="utf-8")
prefix = base.split("replace('castaway::access::is_enabled()", 1)[0]
prefix = prefix.replace("pc-keyboard-driver", "interaction-keyboard")
exec(prefix)

replace('castaway::access::is_enabled() && e.type == SDL_KEYDOWN && !e.key.repeat &&',
        'e.type == SDL_KEYDOWN && !e.key.repeat &&')
replace('if (castaway::access::is_enabled() && !g_menu.is_open()) {\n        auto announcement =',
        'if (!g_menu.is_open()) {\n        auto announcement =')
replace('if (!announcement.empty()) castaway::access::speak(announcement, true);',
        'if (!announcement.empty()) std::fprintf(stderr, "[speech] %s\\n", announcement.c_str());')
replace('else if (interaction) castaway::access::speak(castaway::world::read_interaction(), true);',
        'else if (interaction) std::fprintf(stderr, "[read] %s\\n", castaway::world::read_interaction().c_str());')
replace('castaway::access::speak(castaway::world::interaction_key(*choice), true);',
        'std::fprintf(stderr, "[choice] %s\\n", castaway::world::interaction_key(*choice).c_str());')
replace('    const quickmenu::Picture &p = g_menu_picture;',
        '''    const quickmenu::Picture &p = g_menu_picture;
    if (choices) {
        if (auto *out = std::fopen("actions.ppm", "wb")) {
            std::fprintf(out, "P6\\n%d %d\\n255\\n", p.width, p.height);
            for (auto pixel : p.rgba) {
                std::fputc(pixel & 255, out);
                std::fputc((pixel >> 8) & 255, out);
                std::fputc((pixel >> 16) & 255, out);
            }
            std::fclose(out);
        }
    }''')
replace('    update_window_status();\n    poll();',
        '''    update_window_status();
    static constexpr std::pair<std::uint64_t, SDL_Scancode> keys[]{
        {359820, SDL_SCANCODE_E},
        {359855, SDL_SCANCODE_UP},
        {359870, SDL_SCANCODE_PAGEDOWN},
        {359900, SDL_SCANCODE_F6},
        {359920, SDL_SCANCODE_ESCAPE},
        {359965, SDL_SCANCODE_F10},
        {359990, SDL_SCANCODE_RETURN},
    };
    static std::size_t next = 0;
    const auto frame = ps2::frames_run();
    if (next < std::size(keys) && frame >= keys[next].first) {
        SDL_Event input{};
        input.type = SDL_KEYDOWN;
        input.key.windowID = SDL_GetWindowID(g_window);
        input.key.keysym.scancode = keys[next++].second;
        std::fprintf(stderr, "[key] %llu %s\\n", (unsigned long long)frame,
                     SDL_GetScancodeName(input.key.keysym.scancode));
        SDL_PushEvent(&input);
        input.type = SDL_KEYUP;
        SDL_PushEvent(&input);
    }
    poll();''')
tail = base[base.index("test_src = test/'window.cpp'"):base.index('actual = next(')]
exec(tail)
for dll in ("SDL2.dll", "dxcompiler.dll", "dxil.dll", "prism.dll"):
    target = test/dll
    if not target.exists():
        copy2(build/dll, target)
state = next((private/"ui-summit-radio/states").glob("*f359798.state"))
env = dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy", PS2_ONE_THREAD="1",
           CASTAWAY_ACCESSIBILITY="1", CASTAWAY_WORLD_TRACE="1", PS2_PAD_LOG="1", PS2_SDL_RENDERER="1",
           PS2_NO_BEEP="1", PS2_EE_LIVE="0", PS2_VU_LIVE="0")
args = [exe, "--disc", root/"Gra Windows/Data", "--game-dir", test, "--memcard", test/"card.dat",
        "--load-state", state, "--window", "--pal", "--no-record", "--frames", "360145"]
log = test/"boot.log"
with log.open("wb") as stream:
    result = subprocess.run(args, cwd=test, env=env, stdout=stream, stderr=stream, creationflags=flags, timeout=70)
output = log.read_text(encoding="utf-8", errors="replace")
for line in output.splitlines():
    if line.startswith(("[key]", "[speech]", "[choice]", "[read]")):
        print(line)
assert result.returncode == 0, result.returncode
assert "[speech] Radiostacja samolotowa. Odtwarzaj muzykę. 1 z 3." in output
assert "[choice] Wyślij SOS. 3 z 3." in output
assert "[choice] Zamknięto menu czynności." in output
assert "[read] Radiostacja samolotowa. Wyślij SOS. 3 z 3. Odtwarzaj muzykę. Włóż do wyposażenia." in output
before_enter, after_enter = output.split("[key] 359990 Return", 1)
assert "Dodano czynność" not in before_enter and "buttons 0008 start" not in before_enter
assert "[speech] Dodano czynność. Odtwarzaj muzykę." in after_enter
assert (test/"actions.ppm").is_file()
