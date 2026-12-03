import os
from pathlib import Path
from subprocess import BELOW_NORMAL_PRIORITY_CLASS, CREATE_NO_WINDOW, run
import sys


work = Path(__file__).resolve().parents[1]
investigation = work / 'investigation'
mode = sys.argv[1] if len(sys.argv) > 1 else 'appearance'
folder = investigation / f'background-{mode}-preview'
folder.mkdir(exist_ok=True)
source = investigation / 'watch-cas-preview' / 'snapshot.state'
disc = next(work.parent.glob('*.iso'))
frames = (6740, 6830, 6920, 7010, 7100, 7300, 7640)
presses = ('6670:left:5', '6760:right:5', '6850:right:5', '6940:right:5', '7030:right:5',
           '7120:down:5', '7210:right:5', '7330:down:5', '7390:down:5', '7450:down:5', '7530:cross:8')
if mode == 'hair':
    source = investigation / 'background-appearance-preview' / 'progress.state'
    up = range(7660, 8080, 70)
    down = range(8120, 8540, 70)
    presses = tuple(f'{frame}:up:5' for frame in up) + tuple(f'{frame}:down:5' for frame in down)
    frames = tuple(frame + 45 for frame in (*up, *down))
elif mode == 'hair-first':
    source = investigation / 'background-hair-preview' / 'progress.state'
    presses = ('8550:left:8',)
    frames = (8650,)
elif mode == 'hair-male':
    source, = (investigation / 'ui-crew-gender' / 'states').glob('*f008202.state')
    presses = ('8250:down:5', '8310:down:5', '8370:cross:8', '8520:cross:8', '8620:cross:8',
               '8720:down:5', '8780:down:5', '8840:down:5', '8900:down:5', '8960:cross:8',
               '9080:left:7', '9170:left:7', '9260:right:7', '9350:right:7', '9440:right:7')
    frames = (9040, 9140, 9230, 9320, 9410, 9510)
cmd = [work / 'native-build' / 'ps2run.exe', '--disc', disc, '--game-dir', folder, '--pal', '--no-record',
       '--load-state', source, '--frames', str(frames[-1] + 10), '--frames-dir', folder,
       '--memcard', folder / 'card.ps2', '--save-state', f'{frames[-1]}:{folder / "progress.state"}']
for frame in frames:
    cmd += ['--frame-at', str(frame)]
for press in presses:
    cmd += ['--press', press]
env = dict(os.environ, CASTAWAY_UI_TRACE='1', PS2_EE_LIVE='0', PS2_NO_BEEP='1', PS2_ONE_THREAD='1')
with (folder / 'boot.log').open('wb') as log:
    run(cmd, env=env, cwd=folder, stdout=log, stderr=log, check=True, timeout=400,
        creationflags=CREATE_NO_WINDOW | BELOW_NORMAL_PRIORITY_CLASS)
