from pathlib import Path
import difflib, subprocess, sys
root=Path.cwd()
private=root/'.work/investigation'
source=root/'.work/ps2-native-recomp'
before=private/'interaction-menu-before'
patch=root/'patches/06-interaction-menu.patch'
parts=[]
for old in sorted(before.rglob('*.cpp'))+sorted(before.rglob('*.hpp')):
    name=old.relative_to(before).as_posix()
    a=old.read_text(encoding='utf-8').splitlines(keepends=True)
    b=(source/name).read_text(encoding='utf-8').splitlines(keepends=True)
    if a!=b:
        parts.append(f'diff --git a/{name} b/{name}\n')
        parts.extend(difflib.unified_diff(a,b,'a/'+name,'b/'+name))
assert parts
patch.write_text(''.join(parts),encoding='utf-8',newline='\n')
subprocess.run(['git','apply','--reverse','--check',str(patch)],cwd=source,check=True)
flags = subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS
log=private/'build-interaction-menu.log'
with log.open('wb') as stream:
    result=subprocess.run([sys.executable,'-X','utf8','-c','import castaway; castaway.install_game=lambda _:None; castaway.build(castaway.DATA,2)'],cwd=root,stdout=stream,stderr=stream,creationflags=flags)
print(log.read_text(encoding='utf-8',errors='replace')[-4600:])
raise SystemExit(result.returncode)
