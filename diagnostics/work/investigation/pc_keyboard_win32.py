from ctypes import Structure, WinDLL, WINFUNCTYPE, byref, create_unicode_buffer, sizeof
from ctypes import wintypes as w
import os
from pathlib import Path
import subprocess
from time import monotonic


class StartupInfo(Structure):
    _fields_ = [
        ('cb', w.DWORD), ('reserved', w.LPWSTR), ('desktop', w.LPWSTR), ('title', w.LPWSTR),
        *((name, w.DWORD) for name in ('x', 'y', 'width', 'height', 'chars_x', 'chars_y', 'fill', 'flags')),
        ('show', w.WORD), ('reserved_size', w.WORD), ('reserved_bytes', w.LPVOID),
        ('input', w.HANDLE), ('output', w.HANDLE), ('error', w.HANDLE),
    ]


class ProcessInfo(Structure):
    _fields_ = [('process', w.HANDLE), ('thread', w.HANDLE), ('pid', w.DWORD), ('tid', w.DWORD)]


def bind(dll, name, result, *args):
    api = getattr(dll, name)
    api.restype, api.argtypes = result, args
    return api


user = WinDLL('user32', use_last_error=True)
kernel = WinDLL('kernel32', use_last_error=True)
desktop_info = bind(user, 'GetUserObjectInformationW', w.BOOL, w.HANDLE, w.INT, w.LPVOID, w.DWORD, w.LPDWORD)
window_station = bind(user, 'GetProcessWindowStation', w.HANDLE)
create_desktop = bind(user, 'CreateDesktopW', w.HANDLE, w.LPCWSTR, w.LPCWSTR, w.LPVOID, w.DWORD, w.DWORD, w.LPVOID)
close_desktop = bind(user, 'CloseDesktop', w.BOOL, w.HANDLE)
create_process = bind(kernel, 'CreateProcessW', w.BOOL, w.LPCWSTR, w.LPWSTR, w.LPVOID, w.LPVOID,
                      w.BOOL, w.DWORD, w.LPVOID, w.LPCWSTR, w.LPVOID, w.LPVOID)
wait = bind(kernel, 'WaitForSingleObject', w.DWORD, w.HANDLE, w.DWORD)
close = bind(kernel, 'CloseHandle', w.BOOL, w.HANDLE)
terminate = bind(kernel, 'TerminateProcess', w.BOOL, w.HANDLE, w.UINT)
exit_code = bind(kernel, 'GetExitCodeProcess', w.BOOL, w.HANDLE, w.LPDWORD)
window_pid = bind(user, 'GetWindowThreadProcessId', w.DWORD, w.HWND, w.LPDWORD)
window_text = bind(user, 'GetWindowTextW', w.INT, w.HWND, w.LPWSTR, w.INT)
is_visible = bind(user, 'IsWindowVisible', w.BOOL, w.HWND)
window_class = bind(user, 'GetClassNameW', w.INT, w.HWND, w.LPWSTR, w.INT)
Callback = WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM)
enumerate_windows = bind(user, 'EnumDesktopWindows', w.BOOL, w.HANDLE, Callback, w.LPARAM)


def name_of(handle):
    buffer = create_unicode_buffer(256)
    assert desktop_info(handle, 2, buffer, sizeof(buffer), None)
    return buffer.value



post = bind(user, 'PostMessageW', w.BOOL, w.HWND, w.UINT, w.WPARAM, w.LPARAM)
map_key = bind(user, 'MapVirtualKeyW', w.UINT, w.UINT, w.UINT)
root = Path.cwd()
folder = root / '.work/investigation/pc-window-keys'
folder.mkdir(exist_ok=True)
exe = root / 'Gra Windows/The Sims 2 - Bezludna Wyspa.exe'
state = next((root / '.work/investigation/ui-summit-return/states').glob('*f362968.state'))
name = f'CastawayKeyboardTest-{os.getpid()}'
desktop = create_desktop(name, None, None, 0, 0x01ff, None)
assert desktop and name_of(desktop) == name
process = ProcessInfo()
main_window = 0
titles = set()
trace_file = None
loaded_time = None
release = None
inputs = [
    (0.6, 0x1b, 'pause'),
    (1.8, 0x1b, 'return from pause'),
    (3.0, ord('I'), 'quick inventory'),
    (4.2, 0x09, 'next tab'),
    (5.1, 0x09, 'next tab'),
    (6.25, 0x1b, 'return from inventory'),
    (7.3, 0x22, 'scanner'),
]

@Callback
def record_window(hwnd, _):
    global main_window
    pid = w.DWORD()
    window_pid(hwnd, byref(pid))
    cls = create_unicode_buffer(256)
    if pid.value == process.pid and is_visible(hwnd) and window_class(hwnd, cls, len(cls)) and cls.value == 'SDL_app':
        main_window = hwnd
        title = create_unicode_buffer(256)
        if window_text(hwnd, title, len(title)):
            titles.add(title.value)
    return True


def key(vk, down):
    bits = (map_key(vk, 0) << 16) | 1
    if vk == 0x22:
        bits |= 1 << 24
    if not down:
        bits |= (1 << 31) | (1 << 30)
    assert post(main_window, 0x0100 if down else 0x0101, vk, bits)
    

try:
    startup = StartupInfo()
    startup.cb = sizeof(startup)
    startup.desktop = f'{name_of(window_station())}\\{name}'
    env = dict(os.environ, CASTAWAY_ACCESSIBILITY='1', CASTAWAY_UI_TRACE='1', CASTAWAY_WORLD_TRACE='1',
               SDL_VIDEODRIVER='windows', SDL_AUDIODRIVER='dummy', PS2_SDL_RENDERER='1',
               PS2_NO_BEEP='1', PS2_ONE_THREAD='1', PS2_PAD_LOG='1')
    environment = create_unicode_buffer('\0'.join(f'{k}={env[k]}' for k in sorted(env, key=str.upper)) + '\0\0')
    args = [str(exe), '--window', '--frames', '363660', '--load-state', str(state),
            '--game-dir', str(folder), '--quick-dir', str(folder), '--memcard', str(folder/'zapis.dat')]
    command = create_unicode_buffer(subprocess.list2cmdline(args))
    flags = subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS | 0x400
    old_logs = set((folder/'logs').glob('*.log'))
    assert create_process(str(exe), command, None, None, False, flags, environment, str(folder), byref(startup), byref(process))
    deadline = monotonic() + 50
    while wait(process.process, 35) == 258 and monotonic() < deadline:
        enumerate_windows(desktop, record_window, 0)
        if not main_window:
            continue
        if loaded_time is None:
            new_logs = set((folder/'logs').glob('*.log')) - old_logs
            if new_logs:
                trace_file = max(new_logs,key=lambda p:p.stat().st_mtime)
                trace = trace_file.read_text(encoding='utf-8',errors='replace')
                if '[state] loaded frame 362968' in trace:
                    loaded_time = monotonic()
                    assert post(main_window, 0x0007, 0, 0)
            continue
        now = monotonic()
        if release and now >= release[0]:
            key(release[1], False)
            release = None
        if inputs and now - loaded_time >= inputs[0][0] and release is None:
            _, vk, action = inputs.pop(0)
            key(vk, True)
            release = (now + 0.075, vk)
            print(f'Passed {action} to isolated game window.', flush=True)
    status = w.DWORD()
    assert exit_code(process.process, byref(status)) and status.value == 0, status.value
    assert not inputs and trace_file, (inputs,trace_file)
    print('Window title:', ', '.join(sorted(titles)))
    trace = trace_file.read_text(encoding='utf-8',errors='replace')
    print('Trace:', trace_file)
    for line in trace.splitlines():
        if ('[pad]' in line and ('0008 start' in line or '1000 triangle' in line or '2000 circle' in line or '0800 r1' in line)
            or 'PAZ_TabName =' in line or 'CAT_TabName =' in line or '[disc-folder]' in line or '[ee] stopped' in line):
            print(line)
    assert '[disc-folder] mounted extracted disc directory' in trace
    assert '[ee] stopped after 363660 frames' in trace
    assert '0008 start' in trace and '1000 triangle' in trace and '2000 circle' in trace and '0800 r1' in trace
    assert len({line.split('CAT_TabName = ')[1] for line in trace.splitlines() if 'CAT_TabName = ' in line}) >= 2
finally:
    if process.process:
        if wait(process.process, 0) == 258:
            terminate(process.process, 1)
            wait(process.process, 5000)
        close(process.process)
        close(process.thread)
    close_desktop(desktop)
