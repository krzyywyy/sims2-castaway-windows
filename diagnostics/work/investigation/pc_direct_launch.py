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



from shutil import copy2

post = bind(user,'PostMessageW',w.BOOL,w.HWND,w.UINT,w.WPARAM,w.LPARAM)
root=Path.cwd()
test=root/'.work/investigation/pc-direct-launch'
portable=test/'Próba - Żółta plaża'
install=root/'Gra Windows'
for f in install.iterdir():
    if f.is_file():
        copy2(f,portable/f.name)
exe=portable/'The Sims 2 - Bezludna Wyspa.exe'
assert exe.is_file() and (portable/'Data/disc_manifest.tsv').is_file()
assert not any(portable.rglob('*.iso'))
name=f'CastawayDirectLaunch-{os.getpid()}'
desktop=create_desktop(name,None,None,0,0x01ff,None)
assert desktop and name_of(desktop)==name
process=ProcessInfo()
main_window=0
titles=set()

@Callback
def record_window(hwnd,_):
    global main_window
    pid=w.DWORD()
    window_pid(hwnd,byref(pid))
    cls=create_unicode_buffer(256)
    if pid.value==process.pid and is_visible(hwnd) and window_class(hwnd,cls,len(cls)) and cls.value=='SDL_app':
        main_window=hwnd
        title=create_unicode_buffer(256)
        if window_text(hwnd,title,len(title)):
            titles.add(title.value)
    return True

try:
    startup=StartupInfo()
    startup.cb=sizeof(startup)
    startup.desktop=f'{name_of(window_station())}\\{name}'
    env={k:v for k,v in os.environ.items() if not k.startswith(('PS2_','CASTAWAY_'))}
    env.update(SDL_VIDEODRIVER='windows',SDL_AUDIODRIVER='dummy',
               PS2_SDL_RENDERER='1',PS2_NO_BEEP='1')
    environment=create_unicode_buffer('\0'.join(f'{k}={env[k]}' for k in sorted(env,key=str.upper))+'\0\0')
    command=create_unicode_buffer(subprocess.list2cmdline([str(exe)]))
    flags=subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS | 0x400
    assert create_process(str(exe),command,None,None,False,flags,environment,str(test),byref(startup),byref(process))
    deadline=monotonic()+25
    visible_since=None
    while wait(process.process,40)==258 and monotonic()<deadline:
        enumerate_windows(desktop,record_window,0)
        if main_window:
            if visible_since is None:
                visible_since=monotonic()
            if monotonic()-visible_since>5:
                assert post(main_window,0x0010,0,0)
                break
    assert wait(process.process,15000)==0
    status=w.DWORD()
    assert exit_code(process.process,byref(status)) and status.value==0,status.value
    assert titles=={'The Sims 2: Bezludna Wyspa'},titles
    trace=max((portable/'Saves/logs').glob('*.log'),key=lambda item:item.stat().st_mtime).read_text(encoding='utf-8',errors='replace')
    for m in ('[disc-folder] mounted extracted disc directory','PS2_VU_LIVE=0','PS2_EE_LIVE=0','frame','window closed'):
        assert m in trace,m
    assert str(portable/'Data').replace('\\','/').casefold() in trace.replace('\\','/').casefold()
    print(f'No-argument Windows launch succeeded from {portable.name}.')
    print('Data came from beside the EXE, both live compilers were disabled, and the private window closed normally.')
finally:
    if process.process:
        if wait(process.process,0)==258:
            terminate(process.process,1)
            wait(process.process,5000)
        close(process.process)
        close(process.thread)
    close_desktop(desktop)
