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


root = Path.cwd()
folder = root / '.work/investigation/window-title'
exe = root / '.work/native-build/ps2run.exe'
disc = next(root.glob('*.iso'))
name = f'CastawayWindowTest-{os.getpid()}'
desktop = create_desktop(name, None, None, 0, 0x01ff, None)
assert desktop and name_of(desktop) == name, 'A private desktop is required for this test.'
process = ProcessInfo()
titles = set()
observed = []

@Callback
def record_title(hwnd, _):
    pid = w.DWORD()
    window_pid(hwnd, byref(pid))
    if pid.value == process.pid and is_visible(hwnd):
        class_name = create_unicode_buffer(256)
        window_class(hwnd, class_name, len(class_name))
        text = create_unicode_buffer(256)
        if window_text(hwnd, text, len(text)):
            titles.add((class_name.value, text.value))
            observed.append(monotonic())
    return True


try:
    startup = StartupInfo()
    startup.cb = sizeof(startup)
    startup.desktop = f'{name_of(window_station())}\\{name}'
    env = dict(os.environ, CASTAWAY_ACCESSIBILITY='1', PS2_WINDOW_TITLE='The Sims 2: Castaway',
               SDL_VIDEODRIVER='windows', SDL_AUDIODRIVER='dummy', PS2_SDL_RENDERER='1',
               PS2_NO_BEEP='1', PS2_ONE_THREAD='1', PS2_EE_LIVE='0')
    environment = create_unicode_buffer('\0'.join(f'{k}={env[k]}' for k in sorted(env, key=str.upper)) + '\0\0')
    args = [str(exe), '--disc', str(disc), '--game-dir', str(folder),
            '--memcard', str(folder/'private-window.ps2'), '--pal', '--no-record', '--window', '--frames', '240']
    command = create_unicode_buffer(subprocess.list2cmdline(args))
    flags = subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS | 0x400
    assert create_process(str(exe), command, None, None, False, flags, environment, str(folder), byref(startup), byref(process))
    deadline = monotonic() + 40
    while wait(process.process, 40) == 258 and monotonic() < deadline:
        enumerate_windows(desktop, record_title, 0)
    status = w.DWORD()
    assert exit_code(process.process, byref(status)) and status.value == 0, status.value
    assert titles == {('SDL_app', 'The Sims 2: Castaway')}, titles
    seconds = max(observed) - min(observed)
    assert seconds > 3.0, seconds
    print(f'Observed one Win32 window title for {seconds:.1f} seconds on the private desktop: {next(iter(titles))[1]}')
finally:
    if process.process:
        if wait(process.process, 0) == 258:
            terminate(process.process, 1)
            wait(process.process, 5000)
        close(process.process)
        close(process.thread)
    close_desktop(desktop)
