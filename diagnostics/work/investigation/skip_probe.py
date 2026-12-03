import os
from pathlib import Path
from subprocess import run

root = Path(__file__).resolve().parents[2]
work = root / '.work'
folder = Path(__file__).parent / 'skip'
folder.mkdir(exist_ok=True)
disc = next(root.glob('*.iso'))
options = [work/'native-build'/'ps2run.exe', '--disc', disc, '--game-dir', folder, '--pal',
           '--no-record', '--frames', '11450', '--memcard', folder/'card-alt.ps2',
           '--load-state', work/'crew-live'/'beach.state', '--save-state', f'11280:{folder / "tutorial.state"}']
env = dict(os.environ, CASTAWAY_UI_TRACE='1', PS2_EE_LIVE='0')
with (folder/'headless.log').open('wb') as log:
    result = run(options, env=env, cwd=folder, stdout=log, stderr=log, timeout=240)
raise SystemExit(result.returncode)
