import ctypes as c
from ctypes import wintypes as w
import os
from pathlib import Path
from subprocess import Popen, TimeoutExpired
import sys
import time

u = c.WinDLL('user32', use_last_error=True)
k = c.WinDLL('kernel32', use_last_error=True)
for api, args, result in (
    ('SetForegroundWindow', [w.HWND], w.BOOL),
    ('GetForegroundWindow', [], w.HWND),
    ('GetWindowThreadProcessId', [w.HWND, c.POINTER(w.DWORD)], w.DWORD),
    ('GetWindowTextW', [w.HWND, w.LPWSTR, c.c_int], c.c_int),
    ('ShowWindow', [w.HWND, c.c_int], w.BOOL),
    ('BringWindowToTop', [w.HWND], w.BOOL),
    ('AttachThreadInput', [w.DWORD, w.DWORD, w.BOOL], w.BOOL),
    ('PeekMessageW', [c.POINTER(w.MSG), w.HWND, w.UINT, w.UINT, w.UINT], w.BOOL),
    ('MapVirtualKeyW', [w.UINT, w.UINT], w.UINT),
    ('PostMessageW', [w.HWND, w.UINT, w.WPARAM, w.LPARAM], w.BOOL),
):
    entry = getattr(u, api)
    entry.argtypes = args
    entry.restype = result
k.GetCurrentThreadId.restype = w.DWORD
callback = c.WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM)
u.EnumWindows.argtypes = [callback, w.LPARAM]
u.EnumWindows.restype = w.BOOL

def matching_window(pid):
    found = None
    @callback
    def match(window, _):
        nonlocal found
        owner = w.DWORD()
        title = c.create_unicode_buffer(512)
        u.GetWindowThreadProcessId(window, c.byref(owner))
        u.GetWindowTextW(window, title, len(title))
        if owner.value == pid and title.value.startswith('Castaway NVDA test'):
            found = window
            return False
        return True
    u.EnumWindows(match, 0)
    return found

def activate(window):
    u.PeekMessageW(c.byref(w.MSG()), None, 0, 0, 0)
    fg = u.GetForegroundWindow()
    thread = u.GetWindowThreadProcessId(fg, None) if fg else 0
    tester = k.GetCurrentThreadId()
    attached = thread and thread != tester and u.AttachThreadInput(tester, thread, True)
    try:
        u.ShowWindow(window, 9)
        u.BringWindowToTop(window)
        u.SetForegroundWindow(window)
    finally:
        if attached:
            u.AttachThreadInput(tester, thread, False)
    time.sleep(0.25)
    return u.GetForegroundWindow() == window

def key(window, code, extended=False):
    scan = u.MapVirtualKeyW(code, 0) << 16 | int(extended) << 24 | 1
    assert u.PostMessageW(window, 0x100, code, scan)
    time.sleep(0.16)
    assert u.PostMessageW(window, 0x101, code, scan | 3 << 30)

work = Path('.work').resolve()
folder = work / 'nvda-tutorial'
folder.mkdir(exist_ok=True)
log = folder / 'nvda.log'
env = dict(os.environ, CASTAWAY_ACCESSIBILITY='1', CASTAWAY_ACCESSIBILITY_LOG='1', PS2_WINDOW_TITLE='Castaway NVDA test', PS2_EE_LIVE='0', PS2_NO_BEEP='1')
cmd = [str(work / 'native-build' / 'ps2run.exe'), '--disc', sys.argv[1], '--game-dir', str(folder), '--window', '--pal', '--no-record', '--load-state', str(work / 'crew-live' / 'island-play.state'), '--memcard', str(folder / 'card.ps2')]
previous = u.GetForegroundWindow()
with log.open('wb') as f:
    p = Popen(cmd, cwd=folder, env=env, stdout=f, stderr=f)
    hwnd = None
    try:
        for attempt in range(120):
            hwnd = matching_window(p.pid)
            if hwnd or p.poll() is not None:
                break
            time.sleep(0.1)
        if not hwnd:
            raise RuntimeError(f'Cannot find game window, exit={p.poll()}')
        time.sleep(5)
        if not activate(hwnd):
            raise RuntimeError('The game window could not get focus')
        print('Testing the foreground game window.', flush=True)
        key(hwnd, 0x75)
        time.sleep(1.6)
        key(hwnd, 0x74)
        time.sleep(2.0)
        key(hwnd, 0x77)
        time.sleep(2.0)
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
text = log.read_text(encoding='utf-8', errors='replace')
for line in text.splitlines():
    if line.startswith(('[nvda]', '[ee] stopped', '[gpu] NVIDIA', '[window]')):
        print(line)
expected = ['Wskaz\u00f3wka dla rozbitka', 'klawisze I, J, K i L']
missing = [message for message in expected if not any(message in line and line.startswith('[nvda] status=0') for line in text.splitlines())]
if missing:
    raise SystemExit('Missing verified NVDA calls: ' + ', '.join(missing))

assert '[state] saved frame' in text, 'F5 did not save'
assert text.count('[state] loaded frame') >= 2, 'F8 did not load'
print('Quick save and quick load accepted by the game.')
