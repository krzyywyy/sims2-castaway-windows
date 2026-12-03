from pathlib import Path
import json
import os
import re
import subprocess

root = Path.cwd()
build = root / '.work/native-build'
test = root / '.work/investigation/pc-keyboard-driver'
test.mkdir(exist_ok=True)
flags = subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS
cache = (build/'CMakeCache.txt').read_text(encoding='utf-8')
ninja = re.search(r'^CMAKE_MAKE_PROGRAM:FILEPATH=(.+)$',cache,re.M)[1]
entries = json.loads(subprocess.check_output(
    [ninja,'-t','compdb','CXX_COMPILER__ps2run_unscanned_Release','CXX_EXECUTABLE_LINKER__ps2run_Release'],
    cwd=build,creationflags=flags,encoding='utf-8'))
window = next(e for e in entries if e['file'].endswith('/host/window.cpp'))
window_cpp = Path(window['file'])
source = window_cpp.read_text(encoding='utf-8')

def replace(old,new):
    global source
    assert source.count(old)==1,old
    source = source.replace(old,new)

replace('castaway::access::is_enabled() && e.type == SDL_KEYDOWN && !e.key.repeat &&',
        'e.type == SDL_KEYDOWN && !e.key.repeat &&')
replace('if (castaway::access::is_enabled() && !g_menu.is_open()) {\n        auto announcement =',
        'if (!g_menu.is_open()) {\n        auto announcement =')
replace('if (!announcement.empty()) castaway::access::speak(announcement, true);',
        'if (!announcement.empty()) std::fprintf(stderr,"[pc] %s\\n", announcement.c_str());')
replace('    const auto down = [&](int input) {\n        switch',
        '''    const auto down = [&](int input) {
        if (input == SDL_SCANCODE_I && ps2::frames_run() >= 363252 && ps2::frames_run() < 363259) return true;
        switch''')
replace('if (key == SDL_SCANCODE_F1 && (modifiers & KMOD_SHIFT)) {',
        'if (key == SDL_SCANCODE_F1 && (modifiers & KMOD_SHIFT)) {\n'
        '                std::fprintf(stderr, "[pc-help] %s\\n", castaway::ui::keyboard_help().c_str());')
replace('    update_window_status();\n    poll();',
        '''    update_window_status();
    struct Input { std::uint64_t frame; SDL_Scancode key; Uint16 modifiers; };
    static constexpr Input inputs[] = {
        {363035, SDL_SCANCODE_ESCAPE, KMOD_NONE},
        {363085, SDL_SCANCODE_F1, KMOD_LSHIFT},
        {363125, SDL_SCANCODE_ESCAPE, KMOD_NONE},
        {363340, SDL_SCANCODE_TAB, KMOD_NONE},
        {363435, SDL_SCANCODE_TAB, KMOD_LSHIFT},
        {363540, SDL_SCANCODE_ESCAPE, KMOD_NONE},
        {363625, SDL_SCANCODE_PAGEDOWN, KMOD_NONE},
        {363705, SDL_SCANCODE_PAGEDOWN, KMOD_LCTRL},
        {363805, SDL_SCANCODE_E, KMOD_NONE},
    };
    static std::size_t next = 0;
    const auto frame = ps2::frames_run();
    if (next < std::size(inputs) && frame >= inputs[next].frame) {
        const auto item = inputs[next++];
        SDL_Event event = {};
        event.type = SDL_KEYDOWN;
        event.key.windowID = SDL_GetWindowID(g_window);
        event.key.keysym.scancode = item.key;
        event.key.keysym.mod = item.modifiers;
        SDL_PushEvent(&event);
        event.type = SDL_KEYUP;
        SDL_PushEvent(&event);
        std::fprintf(stderr, "[pc-key] %llu %s %u\\n", (unsigned long long)frame,
                     SDL_GetScancodeName(item.key), item.modifiers);
    }
    poll();
    static std::string last_text;
    if (frame % 20 == 0) {
        const auto text = castaway::ui::read(false);
        if (!text.empty() && text != last_text)
            std::fprintf(stderr, "[pc-read] %llu %s\\n", (unsigned long long)frame, text.c_str());
        last_text = text;
    }''')
test_src = test/'window.cpp'
test_obj = test/'window.cpp.obj'
exe = test/'pc-keyboard.exe'
test_src.write_text(source,encoding='utf-8')
compiler = window['command'].split(' -MD ',1)[0]
subprocess.run(compiler+' '+subprocess.list2cmdline(
    ['-I'+str(window_cpp.parent),'-o',str(test_obj),'-c',str(test_src)]),
    cwd=build,creationflags=flags,check=True)
link=next(e['command'] for e in entries if e['output']=='ps2run.exe').split(' && ',2)[1]
link=link.replace(window['output'],test_obj.as_posix()).replace('-o ps2run.exe',f'-o {exe.as_posix()}')
link=link.replace('-Wl,--out-implib,libps2run.dll.a ','')
subprocess.run(link,cwd=build,creationflags=flags,check=True)
actual = next((root/'.work/investigation/ui-summit-return/states').glob('*f362968.state'))
variant = test/'controls.ini'
variant.write_text('cross = G\ndpad_up = Y\ndpad_down = H\n',encoding='ascii')
data = root/'Gra Windows/Data'
env=dict(os.environ, CASTAWAY_ACCESSIBILITY='1', CASTAWAY_UI_TRACE='1', CASTAWAY_WORLD_TRACE='1',
         SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy', PS2_SDL_RENDERER='1',
         PS2_ONE_THREAD='1', PS2_NO_BEEP='1', PS2_PAD_LOG='1', PS2_EE_LIVE='0', PS2_VU_LIVE='0',
         PS2_KEYS=str(variant), PATH=str(build)+os.pathsep+os.environ['PATH'])
args=[exe,'--disc',data,'--game-dir',test,'--memcard',test/'card.dat','--load-state',actual,
      '--window','--pal','--no-record','--frames','363990']
log=test/'boot.log'
with log.open('wb') as stream:
    result=subprocess.run(args,stdout=stream,stderr=stream,env=env,cwd=test,creationflags=flags,timeout=90)
text = log.read_text(encoding='utf-8',errors='replace')
for line in text.splitlines():
    if line.startswith(('[pc-key]','[pc-read]','[pc-help]','[pc]','[ee] stopped')) or re.search(r'buttons (0008 start|1000 triangle|2000 circle|0800 r1|0400 l1)',line):
        print(line)
assert 'Zmień rząd klawiszami Y i H' in text
assert '[pc-help] Użyj klawiszy Y' in text and 'G potwierdza wybór' in text
assert 'G Użyj' in text and 'Wyposażenie. Jedzenie. Puste pole' in text
assert 'Dodano czynność. Odtwarzaj muzykę. Radiostacja samolotowa.' in text
raise SystemExit(result.returncode)
