from pathlib import Path
import difflib,subprocess,sys
import castaway
root=castaway.ROOT
source=castaway.SOURCE
private=castaway.WORK/'investigation'
baseline=private/'focus-native-before'
paths=('host/main.cpp','host/window.cpp','host/stretch.cpp','host/stretch.hpp','runtime/src/system.cpp','runtime/include/ps2/system.hpp')
missing=[rel for rel in paths if not (baseline/rel).is_file()]
if missing:
    for rel in missing:
        target=baseline/rel
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(subprocess.check_output(['git','show','HEAD:'+rel],cwd=source))
    for p in sorted((root/'patches').glob('0[1-6]-*.patch')):
        subprocess.run(['git','apply',*[f'--include={rel}' for rel in missing],str(p)],cwd=baseline,check=True)
change=[]
for rel in paths:
    before=(baseline/rel).read_text(encoding='utf-8').splitlines(keepends=True)
    after=(source/rel).read_text(encoding='utf-8').splitlines(keepends=True)
    if before!=after:
        change.append(f'diff --git a/{rel} b/{rel}\n')
        change.extend(difflib.unified_diff(before,after,'a/'+rel,'b/'+rel))
patch=root/'patches/07-responsive-input.patch'
assert change
patch.write_text(''.join(change),encoding='utf-8',newline='\n')
subprocess.run(['git','apply','--reverse','--check',str(patch)],cwd=source,check=True)
if '--patch-only' in sys.argv:
    raise SystemExit(0)
flags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS
log=private/'focus-build.log'
with log.open('wb') as out:
    job=subprocess.run([sys.executable,'-X','utf8','-c','import castaway; castaway.install_game=lambda _:None; castaway.build(castaway.DATA,3)'],cwd=root,stdout=out,stderr=out,creationflags=flags)
print(log.read_text(encoding='utf-8',errors='replace')[-3100:])
raise SystemExit(job.returncode)
