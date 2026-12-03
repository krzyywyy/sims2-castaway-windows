from pathlib import Path
from subprocess import run
import os
import sys

from PIL import Image, ImageDraw

work = Path(__file__).resolve().parents[1]
name, path, first, last, interval = sys.argv[1:6]
frames = range(int(first), int(last) + 1, int(interval))
folder = work / 'investigation' / name
folder.mkdir(exist_ok=True)
disc = next(work.parent.glob('*.iso'))
cmd = [work/'native-build/ps2run.exe', '--disc', disc, '--game-dir', folder, '--pal', '--no-record',
       '--load-state', Path(path).resolve(), '--frames', str(frames[-1] + 3), '--frame-every', '0',
       '--frames-dir', folder, '--memcard', folder/'card.ps2']
for frame in frames:
    cmd += ['--frame-at', str(frame), '--save-state', f'{frame}:' + str(folder/f'{frame}.state')]
for press in sys.argv[6:]:
    cmd += ['--press', press]
with (folder/'boot.log').open('wb') as log:
    run(cmd, cwd=folder, env=dict(os.environ, PS2_EE_LIVE='0', CASTAWAY_UI_TRACE='1'),
        stdout=log, stderr=log, check=True, timeout=240)
sheet = Image.new('RGB', (960, ((len(frames) + 2) // 3) * 260), '#151515')
draw = ImageDraw.Draw(sheet)
for i, frame in enumerate(frames):
    x, y = i % 3 * 320, i // 3 * 260
    with Image.open(folder/f'frame_{frame:05}.ppm') as source:
        sheet.paste(source.resize((320, 240)), (x, y))
    draw.text((x + 10, y + 243), str(frame), fill='white')
sheet.save(folder/'series.png')
print(folder/'series.png')
