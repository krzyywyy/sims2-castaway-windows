import os, struct, sys, zlib
from pathlib import Path
from subprocess import run

work = Path('.work').resolve()
folder = work / 'crew-live'
shots = folder / 'island-play-frames'
shots.mkdir(parents=True, exist_ok=True)
cmd = [str(work / 'native-build' / 'ps2run.exe'), '--disc', sys.argv[1], '--game-dir', str(folder), '--pal', '--frames', '12600', '--frame-every', '0', '--frames-dir', str(shots), '--no-record', '--memcard', str(folder / 'catest-card.ps2'), '--quick-dir', str(folder / 'states'), '--load-state', str(folder / 'beach.state'), '--save-state', '12000:' + str(folder / 'island-play.state')]
for frame in (10500, 10800, 11200, 11500, 11900, 12300, 12580):
    cmd.extend(('--frame-at', str(frame)))
for frame, key in ((11300,'cross'), (11700,'cross'), (12400,'cross')):
    cmd.extend(('--press',f'{frame}:{key}:5'))
cmd.extend(('--press', '12040:lup:45', '--press', '12230:lright:30'))
env = dict(os.environ, PS2_EE_LIVE='1', PS2_EE_LIVE_BG='0', PS2_THREADS='1', PS2_VU_LIVE='1')
with (folder / 'island-play.log').open('wb') as log:
    result = run(cmd, cwd=folder, env=env, stdout=log, stderr=log, timeout=160)
    print('Exit code:', result.returncode)
for file in shots.glob('*.ppm'):
    _, size, _, rgb = file.read_bytes().split(b'\n', 3)
    w, h = map(int, size.split())
    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))
    raw = b''.join(b'\x00' + rgb[y * w * 3:(y + 1) * w * 3] for y in range(h))
    file.with_suffix('.png').write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b''))
trace = (folder / 'island-play.log').read_text(encoding='utf-8', errors='replace')
print('Frames:', ', '.join(p.name for p in shots.glob('*.ppm')))
print(next((line for line in trace.splitlines() if '[ee] stopped after' in line), 'No end marker'))
