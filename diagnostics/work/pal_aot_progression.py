import os, re, struct, sys, zlib
from pathlib import Path
from subprocess import run

work = Path('.work').resolve()
folder = work / 'pal-aot-playthrough'
shots = folder / 'frames'
shots.mkdir(parents=True, exist_ok=True)
cmd = [str(work / 'native-build' / 'ps2run.exe'), '--disc', sys.argv[1], '--game-dir', str(folder), '--pal', '--frames', '12600', '--frame-every', '0', '--frames-dir', str(shots), '--no-record', '--memcard', str(folder / 'card.ps2'), '--quick-dir', str(folder / 'states'), '--misses', str(folder / 'misses.txt'), '--save-state', '12000:' + str(folder / 'island.state')]
for frame in (300, 1550, 4400, 5500, 7700, 10800, 11900, 12580):
    cmd.extend(('--frame-at', str(frame)))
for frame in range(250, 450, 20):
    cmd.extend(('--press', f'{frame}:down:4'))
for frame, key in ((550, 'cross'), (760, 'cross'), (960, 'cross'), (1200, 'start'), (1480, 'down'), (1680, 'cross'), (1970, 'down'), (2150, 'cross'), (2590, 'start'), (3000, 'start'), (3750, 'cross'), (4350, 'cross'), (4650, 'down'), (4750, 'cross'), (4900, 'down'), (5160, 'cross'), (5400, 'down'), (5590, 'cross'), (5810, 'start'), (6200, 'down'), (6250, 'down'), (6300, 'down'), (6350, 'down'), (6600, 'cross'), (7000, 'right'), (7200, 'right'), (7650, 'right'), (7850, 'cross'), (8090, 'down'), (8350, 'cross'), (8800, 'start'), (9200, 'start'), (9900, 'cross'), (11300, 'cross'), (11700, 'cross'), (12400, 'cross')):
    cmd.extend(('--press', f'{frame}:{key}:5'))
cmd.extend(('--press', '12040:lup:45', '--press', '12230:lright:30'))
env = dict(os.environ, PS2_EE_LIVE='0', PS2_THREADS='1', PS2_VU_LIVE='1')
with (folder / 'boot.log').open('wb') as log:
    result = run(cmd, cwd=folder, env=env, stdout=log, stderr=log, timeout=300)
    print('Exit code:', result.returncode)
for file in shots.glob('*.ppm'):
    signature, size, depth, rgb = file.read_bytes().split(b'\n', 3)
    w, h = map(int, size.split())
    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))
    raw = b''.join(b'\x00' + rgb[y * w * 3:(y + 1) * w * 3] for y in range(h))
    file.with_suffix('.png').write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b''))
trace = (folder / 'boot.log').read_text(encoding='utf-8', errors='replace')
print('Frames:', ', '.join(p.name for p in shots.glob('*.ppm')))
print(next((line for line in trace.splitlines() if '[ee] stopped after' in line), 'No end marker'))
if 'frame limit reached' not in trace:
    raise SystemExit(1)
