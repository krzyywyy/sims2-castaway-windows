from pathlib import Path
from subprocess import Popen, TimeoutExpired
import os
import sys
import time

root = Path(__file__).resolve().parents[2]
work = root / ".work"
exec((work / 'prism_verify.py').read_text(encoding='utf8').split('work = Path', 1)[0])

mode = sys.argv[1]
folder = Path(__file__).parent / ("ui-" + mode)
folder.mkdir(exist_ok=True)
log = folder / "boot.log"
disc = next(root.glob("*.iso"))
state = work / 'pal-aot-playthrough' / 'island.state'
env = dict(os.environ, CASTAWAY_ACCESSIBILITY='1', CASTAWAY_ACCESSIBILITY_LOG='1', CASTAWAY_WORLD_TRACE='1',
           PS2_WINDOW_TITLE='Castaway NVDA test launcher 8193', PS2_EE_LIVE='0', PS2_NO_BEEP='1',
           PS2_DUMP=str(folder/'memory.bin'), PS2_PAD_LOG='1', CASTAWAY_UI_TRACE='1')
cmd = [work/'native-build/ps2run.exe', '--disc', disc, '--game-dir', folder, '--pal', '--no-record', '--window',
       '--quick-dir', folder/'states', '--memcard', folder/'card.ps2', '--load-state', state]
previous = u.GetForegroundWindow()

def wait_log(word, match='[prism] NVDA status=0', timeout=8, start=0):
    until = time.monotonic()+timeout
    while time.monotonic() < until:
        rows = log.read_bytes()[start:].decode('utf8', errors='replace').splitlines()
        for row in rows:
            if row.startswith(match) and word in row:
                print(row, flush=True)
                return row
        if p.poll() is not None:
            raise RuntimeError(f'Game exited with {p.poll()} while waiting for {word}')
        time.sleep(.1)
    raise RuntimeError(f'Timed out waiting for {word}')

def switch_category(window, code):
    modifier = u.MapVirtualKeyW(0x11, 0) << 16 | 1
    u.PostMessageW(window, 0x100, 0x11, modifier)
    time.sleep(.1)
    try:
        key(window, code, True)
    finally:
        u.PostMessageW(window, 0x101, 0x11, modifier | 3 << 30)

def scan_key(window, code):
    scan = u.MapVirtualKeyW(code, 0) << 16 | 1 << 24 | 1
    assert u.PostMessageW(window, 0x100, code, scan)
    time.sleep(.025)
    assert u.PostMessageW(window, 0x101, code, scan | 3 << 30)

def seek_action(window, phrase, row=''):
    for index in range(120):
        if phrase in row:
            return row
        start = log.stat().st_size
        scan_key(window, 0x22)
        row = wait_log('Czynności.', start=start)
    raise RuntimeError(f'Scanner could not find {phrase}')

def take_action(window, phrase):
    start = log.stat().st_size
    key(window, 0x2e, True)
    wait_log('Przeniesiono Sima.', start=start)
    time.sleep(.25)
    key(window, 0x79)
    wait_log('Dodano czynność. ' + phrase, start=start)

def settle_action(window, seconds, start=None):
    if start is None:
        start = log.stat().st_size
    until = time.monotonic() + seconds
    while time.monotonic() < until:
        end = log.stat().st_size
        rows = log.read_bytes()[start:end].decode('utf8', errors='replace').splitlines()
        if any(row.startswith('[prism] NVDA status=0') and 'Wybrano. OK' in row for row in rows):
            key(window, 0x20)
            time.sleep(.5)
        start = end
        time.sleep(.15)

with log.open('wb') as report:
    p = Popen(cmd, cwd=folder, env=env, stdout=report, stderr=report)
    hwnd = None
    try:
        for attempt in range(150):
            hwnd = matching_window(p.pid)
            if hwnd or p.poll() is not None:
                break
            time.sleep(.1)
        if not hwnd or not activate(hwnd):
            raise RuntimeError('Cannot focus test game')
        wait_log('Bezludna wyspa.')
        time.sleep(.75)
        key(hwnd, 0x22, True)
        wait_log('Obiekty. Drewno z morza.')
        if mode == 'walk':
            key(hwnd, 0x24, True)
            wait_log('Idę do celu.')
            wait_log('Cel w zasięgu.', timeout=16)
        if mode == 'relocate':
            key(hwnd, 0x2e, True)
            wait_log('Przeniesiono Sima.')
        if mode == 'guide':
            key(hwnd, 0x23, True)
            wait_log('Kamera na celu.')
            stroke = u.MapVirtualKeyW(ord('W'), 0) << 16 | 1
            assert u.PostMessageW(hwnd, 0x100, ord('W'), stroke)
            time.sleep(3.2)
            assert u.PostMessageW(hwnd, 0x101, ord('W'), stroke | 3 << 30)
            wait_log('Cel w zasięgu.')
        if mode == 'categories':
            switch_category(hwnd, 0x22)
            wait_log('Czynności. Włóż do wyposażenia. Drewno z morza.')
            key(hwnd, 0x22, True)
            wait_log('Czynności. Jedz. Kokos.')
            key(hwnd, 0x21, True)
            switch_category(hwnd, 0x21)
            wait_log('Obiekty. Drewno z morza.')
        if mode == 'action':
            switch_category(hwnd, 0x22)
            wait_log('Czynności. Włóż do wyposażenia. Drewno z morza.')
            key(hwnd, 0x2e, True)
            wait_log('Przeniesiono Sima.')
            time.sleep(.4)
            key(hwnd, 0x79)
            wait_log('Dodano czynność. Włóż do wyposażenia. Drewno z morza.')
        if mode in {'craft', 'workbench'}:
            switch_category(hwnd, 0x22)
            row = wait_log('Czynności. Włóż do wyposażenia. Drewno z morza.')
            if mode == 'workbench':
                for index in range(3):
                    seek_action(hwnd, 'Włóż do wyposażenia. Drewno z morza.', row if not index else '')
                    take_action(hwnd, 'Włóż do wyposażenia. Drewno z morza.')
                    settle_action(hwnd, 5)
                row = ''
            seek_action(hwnd, 'Zbuduj stół warsztatowy.', row)
            take_action(hwnd, 'Zbuduj stół warsztatowy.')
            settle_action(hwnd, 8)
            key(hwnd, 0x75)
            time.sleep(2)
            key(hwnd, 0x74)
            time.sleep(1.5)
            if mode == 'workbench':
                seek_action(hwnd, 'Stół warsztatowy.')
                key(hwnd, 0x79)
                time.sleep(2)
                for button in (0x27, 0x28, 0x25, 0x26, 0x75):
                    key(hwnd, button, True)
                    time.sleep(1.2)
        time.sleep(1.5)
    finally:
        if hwnd and p.poll() is None:
            u.PostMessageW(hwnd, 0x0010, 0, 0)
        try:
            p.wait(8)
        except TimeoutExpired:
            p.terminate()
            p.wait()
        if previous:
            u.SetForegroundWindow(previous)
if p.returncode:
    raise SystemExit(p.returncode)
