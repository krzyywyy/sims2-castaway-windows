import os
import sys
from pathlib import Path
from subprocess import run

root = Path(__file__).resolve().parents[2]
test = Path(__file__).parent / (sys.argv[1] if len(sys.argv) > 1 else "trace")
test.mkdir(exist_ok=True)
exe = root / ".work/native-build/ps2run.exe"
disc = next(root.glob("*.iso"))
state = root / ".work/pal-aot-playthrough/island.state"
env = dict(os.environ, CASTAWAY_WORLD_TRACE="1", CASTAWAY_ACCESSIBILITY="1",
           PS2_EE_LIVE="0", PS2_THREADS="1", PS2_DUMP=str(test / "memory.bin"))
args = sys.argv[2:] or ["--frames", "12200", "--press", "12030:lleft:72", "--press", "12139:cross:5",
                        "--frame-at", "12131", "--frames-dir", str(test)]
with (test / "boot.log").open("wb") as log:
    result = run([exe, "--disc", disc, "--game-dir", test, "--no-record", "--pal", "--load-state", state,
                  *args], cwd=test, env=env, stdout=log, stderr=log, timeout=100)
raise SystemExit(result.returncode)
