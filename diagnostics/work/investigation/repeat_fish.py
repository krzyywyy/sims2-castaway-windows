from pathlib import Path
from subprocess import run
import os
import sys

work = Path(__file__).resolve().parents[1]
folder = work/'investigation'/sys.argv[1]
folder.mkdir(exist_ok=True)
state = Path(sys.argv[2]).resolve()
disc = next(work.parent.glob('*.iso'))
start, end, step = map(int, sys.argv[3:6])
options = [work/'native-build/ps2run.exe', '--disc', disc, '--game-dir', folder, '--pal', '--no-record',
           '--load-state', state, '--frames', str(end + 420), '--frame-every', '0',
           '--frames-dir', folder, '--memcard', folder/'card.ps2']
for t in range(start, end, step):
    options += ['--press', f'{t}:cross:5']
for t, button in [(end + 60, 'triangle'), (end + 135, 'circle'), (end + 270, 'r1')]:
    options += ['--press', f'{t}:{button}:6']
for t in (end - 5, end + 360):
    options += ['--frame-at', str(t), '--save-state', f'{t}:' + str(folder/f'{t}.state')]
env = dict(os.environ, PS2_EE_LIVE='0', CASTAWAY_UI_TRACE='1',
           PS2_PAD_LOG='1', PS2_DUMP_AUDIO=str(folder/'fish.wav'))
with (folder/'boot.log').open('wb') as log:
    run(options, cwd=folder, env=env, stdout=log, stderr=log, timeout=480, check=True)
