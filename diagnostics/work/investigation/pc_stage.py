from pathlib import Path
import difflib
import subprocess
import sys

source = Path('.work/ps2-native-recomp')
snapshot = Path('.work/investigation/pc-turn-before')
patch = Path('patches/05-direct-audio.patch')
parts = []
for old in sorted(p for p in snapshot.rglob('*') if p.is_file()):
    rel = old.relative_to(snapshot).as_posix()
    before = old.read_text(encoding='utf-8').splitlines(keepends=True)
    after = (source / rel).read_text(encoding='utf-8').splitlines(keepends=True)
    if before != after:
        parts.append(f'diff --git a/{rel} b/{rel}\n')
        parts.extend(difflib.unified_diff(before, after, 'a/'+rel, 'b/'+rel))
patch.write_text(''.join(parts), encoding='utf-8', newline='\n')
subprocess.run(['git','apply','--reverse','--check',patch.resolve()],cwd=source,check=True)
log = Path('.work/investigation') / (sys.argv[1] if len(sys.argv)>1 else 'build-pc-stage.log')
with log.open('wb') as stream:
    child = subprocess.run([sys.executable,'-X','utf8','-c',
                            'import castaway; castaway.install_game=lambda _: None; castaway.build(castaway.DATA, 2)'],
                           stdout=stream, stderr=stream,
                           creationflags=subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS)
print(log.read_text(encoding='utf-8', errors='replace')[-3300:])
raise SystemExit(child.returncode)
