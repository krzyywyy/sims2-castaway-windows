from pathlib import Path
from shutil import copy2
import os
import subprocess
import sys

root = Path.cwd()
work = root / ".work"
native = work / "native-build"
install = root / "Gra Windows"
tests = work / "investigation/pc-locales"
cases = "en de fr it es nl da fi nb sv pl pt el".split()
program = Path(os.environ.get("CASTAWAY_TEST_EXE", native / "ps2run.exe"))
source = install / "Saves/zapis.dat"
env = dict(os.environ, CASTAWAY_ACCESSIBILITY="1", CASTAWAY_UI_TRACE="1",
           PS2_EE_LIVE="0", PS2_VU_LIVE="0", PS2_NO_BEEP="1",
           PS2_ONE_THREAD="1", PATH=str(native)+os.pathsep+os.environ["PATH"])
flags = subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS
captures = {"pl", "en", "de", "el"}
for code in sys.argv[1:] or cases:
    test = tests / code
    test.mkdir(parents=True, exist_ok=True)
    card = test / "test.dat"
    if source.exists() and not card.exists():
        copy2(source, card)
    idx = cases.index(code)
    args = [program, "--disc", install/"Data", "--game-dir", test, "--memcard", card, "--no-record",
            "--pal", "--frames", "2520"]
    if code in captures:
        args += ["--frames-dir", test, "--frame-every", "0",
                 "--frame-at", "1225", "--frame-at", "1320", "--frame-at", "1800", "--frame-at", "2090"]
    for i in range(idx):
        args += ["--press", f"{240+i*78}:down:8"]
    args += ["--press", "1269:cross:8", "--press", "1711:cross:8", "--press", "1847:start:8",
             "--press", "2155:cross:8", "--press", "2355:cross:8"]
    log = test/"boot.log"
    with log.open("wb") as stream:
        result = subprocess.run(args, env=env, cwd=test, stdout=stream, stderr=stream, timeout=300,
                                creationflags=flags)
    trace = log.read_text(encoding="utf-8", errors="replace")
    records = [line for line in trace.splitlines() if line.startswith(("[locale]", "[pc-text]")) or
               "0027c308" in line and "MMU_button_" in line]
    print(code,result.returncode,len(records),flush=True)
    print(*records[:9],sep="\n",flush=True)
    if result.returncode:
        raise SystemExit(result.returncode)
