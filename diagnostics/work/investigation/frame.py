from pathlib import Path
from subprocess import run
import os
import sys

from PIL import Image

work = Path(__file__).resolve().parents[1]
name, path, frame_arg = sys.argv[1:4]
frame = int(frame_arg)
folder = work / 'investigation' / name
folder.mkdir(exist_ok=True)
state = Path(path).resolve()
disc = next(work.parent.glob('*.iso'))
cmd = [work/'native-build/ps2run.exe', '--disc', disc, '--game-dir', folder, '--pal', '--no-record',
       '--frames', str(frame + 3), '--frame-at', str(frame), '--frames-dir', folder,
       '--memcard', folder/'card.ps2', '--save-state', f'{frame}:' + str(folder/'snapshot.state')]
if path != '-':
    cmd += ['--load-state', state]
for press in sys.argv[4:]:
    command = '--axis' if press.split(':', 2)[1] in {'lx', 'ly', 'rx', 'ry'} else '--press'
    cmd += [command, press]
with (folder/'frame.log').open('wb') as report:
    run(cmd, cwd=folder, env=dict(os.environ, PS2_EE_LIVE='0', CASTAWAY_UI_TRACE='1'), stdout=report,
        stderr=report, check=True, timeout=180)
ppm = folder / f'frame_{frame:05}.ppm'
png = ppm.with_suffix('.png')
Image.open(ppm).save(png)
print(png)
