from difflib import unified_diff
from pathlib import Path

root=Path('.work/ps2-native-recomp')
saved=Path('.work/investigation/pc-controls-diff')
parts=[]
for name in ('host/window.cpp','host/keymap.cpp','host/keymap.hpp','host/quickmenu.cpp'):
    previous=(saved/name).read_text(encoding='utf-8').splitlines(keepends=True)
    current=(root/name).read_text(encoding='utf-8').splitlines(keepends=True)
    assert previous!=current
    parts.append(f'diff --git a/{name} b/{name}\n'+''.join(unified_diff(previous,current,'a/'+name,'b/'+name)))
Path('patches/04-keyboard-interface.patch').write_text(''.join(parts),encoding='utf-8',newline='\n')
