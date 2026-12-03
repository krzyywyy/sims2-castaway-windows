from pathlib import Path
from shutil import copy2
import os
import re
import subprocess
import sys

root = Path.cwd()
build = root/".work/native-build"
private = root/".work/investigation"
game = root/"Gra Windows"
suite = private/"pc-acceptance"
driver = private/"background-driver/ps2run-bg.exe"
flags = subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS
subprocess.run([sys.executable,"-X","utf8",str(private/"build_background_driver.py")],
               check=True,cwd=root,creationflags=flags)
for dll in ("dxcompiler.dll","dxil.dll","SDL2.dll","prism.dll"):
    destination=driver.parent/dll
    if not destination.exists():
        copy2(build/dll,destination)

def run(name, frames, commands, needed, state=None, press=(), pictures=(), from_card=False):
    case = suite/name
    case.mkdir(parents=True,exist_ok=True)
    script=case/"commands.txt"
    script.write_text(commands,encoding="utf-8")
    card=case/"zapis.dat"
    if from_card and not card.is_file():
        copy2(game/"Saves/zapis.dat",card)
    env=dict(os.environ, CASTAWAY_ACCESSIBILITY="1", CASTAWAY_UI_TRACE="1",
             CASTAWAY_WORLD_TRACE="1", PS2_NO_BEEP="1", PS2_EE_LIVE="0", PS2_VU_LIVE="0",
             PS2_ONE_THREAD="1", CASTAWAY_BACKGROUND_PLAN=str(script),
             PATH=str(build)+os.pathsep+os.environ["PATH"])
    args=[driver,"--disc",game/"Data","--game-dir",case,"--memcard",card,
          "--no-record","--pal","--frames",str(frames)]
    if state:
        args+=["--load-state",state]
    for item in press:
        args+=["--press",item]
    if pictures:
        args+=["--frames-dir",case,"--frame-every","0"]
        for frame in pictures:
            args+=["--frame-at",str(frame)]
    with (case/"boot.log").open("wb") as out:
        child = subprocess.run(args,env=env,cwd=case,stdout=out,stderr=out,
                               timeout=420,creationflags=flags)
    logs=(case/"boot.log").read_text(encoding="utf-8",errors="replace")
    samples=[line for line in logs.splitlines() if line.startswith(("[background]","[pc-text]","[locale]"))]
    print(name,child.returncode,len(samples),flush=True)
    for row in samples[:5]:
        print(row[:250],flush=True)
    if child.returncode:
        print(logs[-2600:],flush=True)
    assert child.returncode == 0,name
    assert not any(re.search(r"memory[ _]card|PlayStation|DUALSHOCK", sample, flags=re.I)
                   for sample in samples),name
    for expectation in needed:
        assert any(re.search(expectation, sample, flags=re.I) for sample in samples),(name,expectation)
    return logs

if "startup" in sys.argv or len(sys.argv) == 1:
    for lang, index, title, save, beach in [
        ("pl",10,"Ekran tytułowy","Plik zapisów 1","Pierwsza plaża"),
        ("en",0,"Title screen","Save file 1","First Beach"),
        ("de",1,"Titelbildschirm","Speicherdatei 1",".*Strand"),
        ("el",12,"Οθόνη τίτλου","Αρχείο αποθήκευσης 1",""),
    ]:
        keys = [f"{240 + index*78}:down:8" for index in range(index)]
        keys += ["1269:cross:8","1711:cross:8","1847:start:8","2138:cross:8",
                 "2312:cross:8","2414:cross:8","2550:cross:8","3210:start:8"]
        run(f"start-{lang}",3450,
            "215 read\n1225 read\n1324 read\n1780 read\n1815 read\n2030 read\n2210 read\n"
            "2460 read\n3030 needs\n3070 page-down\n3120 category-down\n3330 read\n",
            [check for check in (title,save,beach) if check],
            press=keys,pictures=(1225,1320,1900,1950,1970,1990,2090,2209,3350),from_card=True)

if "title" in sys.argv:
    keys = [f"{240 + index*78}:down:8" for index in range(10)]
    keys += ["1269:cross:8","1711:cross:8"]
    run("title-pl",2330,"2030 read\n2250 read\n",["Ekran tytułowy"],press=keys,
        pictures=(1950,1970,1990,2030,2140,2250,2310),from_card=True)

if "game" in sys.argv or len(sys.argv) == 1:
    run("radio",362730,(private/"background-sos-preview.plan").read_text(encoding="utf-8"),
        ["Dodano czynność. Wyślij SOS", "Statek płynie nocą", "Ratunek już nadciąga"],
        state=next((private/"ui-summit-radio/states").glob("*f359798.state")))
    run("catamaran",389100,(driver.parent/"catamaran-escape.plan").read_text(encoding="utf-8"),
        ["Dodano czynność. Ucieknij z wyspy", "Sim wypływa nocą na katamaranie", "Gratulacje!"],
        state=private/"background-craft-catamaran/progress.state")
    fixture=next(private.rglob("fixture-catamaran-plan-ready.state"))
    run("craft",383280,(private/"background-fixed-craft-text.plan").read_text(encoding="utf-8"),
        ["Zbuduj katamaran", "Kondycja", "Masz poziom", "drewno"],
        state=fixture,pictures=(383245,))

if "creator" in sys.argv:
    run("creator",9510,(private/"background-creator-fields.plan").read_text(encoding="utf-8"),
        ["Zmień głowę", "Zmień tułów", "Nakrycia głowy", "Wariant.*wybiera.*Escape"],
        state=private/"background-appearance-preview/progress.state",
        press=("7700:triangle:8","7780:up:7","7860:cross:8","8060:triangle:8","8140:up:7","8220:cross:8",
               "8420:triangle:8","8530:triangle:8","8650:down:7","8760:cross:8","8940:cross:8",
               "9080:triangle:8","9200:down:7","9260:cross:8","9380:triangle:8"),
        pictures=(9290,))
