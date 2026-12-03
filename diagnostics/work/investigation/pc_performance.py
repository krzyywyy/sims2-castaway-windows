from ctypes import byref, create_unicode_buffer, get_last_error, sizeof
import os, runpy, subprocess, sys
from pathlib import Path

root = Path.cwd()
investigation = root/'.work/investigation'
api = {}
prefix = (investigation/'pc_direct_launch.py').read_text(encoding='utf-8').split('from shutil import copy2')[0]
exec(prefix, api)
names = ('StartupInfo ProcessInfo name_of window_station create_desktop close_desktop create_process wait close terminate exit_code w').split()
globals().update({name: api[name] for name in names})

mode = sys.argv[1] if len(sys.argv)>1 else 'baseline'
build = root/'.work/native-build'
install = root/'Gra Windows'
exe = Path(os.environ.get('CASTAWAY_TEST_EXE', build/'ps2run.exe'))
result = investigation/f'pc-performance-{mode}'
result.mkdir(exist_ok=True)
record = investigation/'pc-vu-recordings'
regions = [
    ('forest', next((investigation/'ui-jungle-to-dock/states').glob('*f055423.state')), 55423),
    ('temple', next((investigation/'ui-temple-retry/states').glob('*f354090.state')), 354090),
    ('summit', next((investigation/'ui-summit-radio/states').glob('*f359798.state')), 359798),
    ('crystal', investigation/'background-crystal-destination/progress.state', 361920),
    ('pirate-cave', investigation/'background-pirate-secret-tunnel/progress.state', 370555),
    ('tidal', investigation/'background-tidal-autowalk/progress.state', 379610),
    ('ending', investigation/'background-catamaran-escape/progress.state', 389070),
]
if len(sys.argv) > 2:
    if "boot-to-beach" in sys.argv[2:]:
        regions.append(("boot-to-beach", None, 0))
    regions = [row for row in regions if row[0] in sys.argv[2:]]
desktop_name = f'CastawayBenchmark-{os.getpid()}'
desktop = create_desktop(desktop_name, None, None, 0, 0x01FF, None)
assert desktop, get_last_error()
try:
    for region, state, frame in regions:
        case = result/region
        case.mkdir(exist_ok=True)
        env = {k:v for k,v in os.environ.items() if not k.startswith(('PS2_', 'CASTAWAY_', 'SDL_'))}
        env.update(SDL_VIDEODRIVER='windows', SDL_AUDIODRIVER='dummy', PS2_NO_BEEP='1', PS2_EE_LIVE='0',
                   PS2_VU_LIVE='0', CASTAWAY_ACCESSIBILITY='1', CASTAWAY_SILENT_TEST='1',
                   PS2_FRAME_LOG=str(case/'frames.log'), PS2_AUDIO_PUSHLOG=str(case/'audio.log'),
                   PATH=str(build)+os.pathsep+os.environ['PATH'])
        if override := os.environ.get('CASTAWAY_BENCH_AUDIO'):
            env['SDL_AUDIODRIVER'] = override
        if threshold := os.environ.get('CASTAWAY_BENCH_HITCH'):
            env['PS2_HITCH_LOG'] = threshold
        if os.environ.get('CASTAWAY_BENCH_NO_PUSHLOG') == '1':
            env.pop('PS2_AUDIO_PUSHLOG')
        if os.environ.get('CASTAWAY_BENCH_NO_FRAMELOG') == '1':
            env.pop('PS2_FRAME_LOG')
        if mode == 'baseline':
            for unit, setting in [('vu0', 'PS2_VU0_RECORD'), ('vu1', 'PS2_VU_RECORD')]:
                (record/unit).mkdir(parents=True, exist_ok=True)
                env[setting] = str(record/unit)
        frames = int(os.environ.get("CASTAWAY_BENCH_FRAMES", "450"))
        args = [exe,'--disc',install/'Data','--game-dir',case,
                '--pal','--no-record','--window','--memcard',case/'card.ps2']
        if state:
            args += ["--load-state", state]
        elif region == "boot-to-beach":
            from shutil import copy2
            if not (case/"card.ps2").exists():
                copy2(install/"Saves/zapis.dat",case/"card.ps2")
            for press in [f"{282+i*98}:down:8" for i in range(10)] + [
                    "1269:cross:8", "1711:cross:8", "1847:start:8", "2138:cross:8",
                    "2312:cross:8", "2414:cross:8", "2550:cross:8",
                    "3200:start:9", "3515:triangle:6"]:
                args += ["--press",press]
        opts = [str(item) for item in [*args,'--frames',frame+frames]]
        startup = StartupInfo()
        startup.cb = sizeof(startup)
        startup.desktop = name_of(window_station())+'\\'+desktop_name
        process = ProcessInfo()
        environment = create_unicode_buffer('\0'.join(f'{k}={env[k]}' for k in sorted(env, key=str.upper))+'\0\0')
        command = create_unicode_buffer(subprocess.list2cmdline(opts))
        flags = subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS | 0x400
        assert create_process(str(exe), command, None, None, False, flags, environment, str(case),
                              byref(startup), byref(process)), get_last_error()
        try:
            outcome = wait(process.process, 180_000)
            assert outcome == 0,(region,outcome)
            status = w.DWORD()
            assert exit_code(process.process,byref(status)) and status.value==0, (region,status.value)
            print(region, len(list((record/'vu0').glob('*.bin'))), len(list((record/'vu1').glob('*.bin'))),flush=True)
        finally:
            if wait(process.process,0)==258:
                terminate(process.process,1)
                wait(process.process,5000)
            close(process.process)
            close(process.thread)
finally:
    close_desktop(desktop)
