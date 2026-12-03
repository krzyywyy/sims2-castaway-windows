import os
from pathlib import Path
from subprocess import BELOW_NORMAL_PRIORITY_CLASS, CREATE_NO_WINDOW, run
import sys

work = Path(__file__).resolve().parents[1]
folder = work/'investigation'/sys.argv[1]
folder.mkdir(exist_ok=True)
state = Path(sys.argv[2]).resolve()
frame = int(sys.argv[3])
disc = next(work.parent.glob('*.iso'))
exe = Path(os.environ.get('CASTAWAY_TEST_EXE', work/'native-build'/'ps2run.exe'))
if checkpoint := os.environ.get('CASTAWAY_TEST_CHECKPOINT'):
    save_frame = int(checkpoint)
    save_path = folder/f'checkpoint-{checkpoint}.state'
else:
    save_frame = frame
    save_path = folder/'progress.state'
options = [exe, '--disc', disc, '--game-dir', folder, '--pal', '--no-record',
           '--frames', str(frame + 10), '--memcard', folder/'card.ps2', '--load-state', state,
           '--save-state', f'{save_frame}:{save_path}']
if capture := os.environ.get('CASTAWAY_TEST_CAPTURE'):
    options += ['--frames-dir', folder]
    for frame_at in capture.split():
        options += ['--frame-at', frame_at]
for press in sys.argv[4:]:
    options += ['--axis' if press.count(':') == 3 else '--press', press]
env = dict(os.environ, CASTAWAY_ACCESSIBILITY='1', CASTAWAY_UI_TRACE='1', CASTAWAY_WORLD_TRACE='1',
           PS2_EE_LIVE='0', PS2_NO_BEEP='1', PS2_ONE_THREAD='1',
           PATH=str(work/'native-build')+os.pathsep+os.environ['PATH'])
with (folder/'boot.log').open('wb') as log:
    result = run(options, env=env, cwd=folder, stdout=log, stderr=log, timeout=480,
                 creationflags=CREATE_NO_WINDOW | BELOW_NORMAL_PRIORITY_CLASS)
raise SystemExit(result.returncode)
