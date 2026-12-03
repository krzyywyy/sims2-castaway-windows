from pathlib import Path
import re,runpy,sys
here=Path(__file__).resolve().parent
sys.argv=[str(here/'pc_acceptance.py'),'interactions']
run=runpy.run_path(str(here/'pc_acceptance.py'))['run']

def state(directory, frame):
    return next((here/directory/'states').glob(f'*f{frame:06}.state'))

radio = run('action-radio',362900,'''359820 interact
359855 action-read
359875 action-down
359900 action-read
359920 action-cancel
359940 interact
359975 choose-action Wyślij SOS
362770 read
''',[r'Radiostacja samolotowa\. Odtwarzaj muzykę\. 1 z 3',r'2 z 3','Zamknięto menu czynności','Dodano czynność. Wyślij SOS','Ratunek już nadciąga'],
            state=state('ui-summit-radio',359798))
assert len(re.findall(r'^\[background\].*Dodano czynność\.',radio,re.M))==1 and '[background] 359976 Dodano czynność. Wyślij SOS' in radio

craft = run('action-craft',383525,'''382730 range
382760 select Przejścia. |Prastara przystań
382865 interact
382945 relocate
383030 interact
383055 action-read
383110 choose-action Zbuduj katamaran
383450 read
''',['Podejdź bliżej','Przeniesiono Sima. Prastara przystań',r'Prastara przystań\. Zbuduj katamaran\. 1 z 1','Dodano czynność. Zbuduj katamaran','Kondycja','Masz poziom'],
            state=here/'fixture-catamaran-plan-ready.state')
assert not re.search(r'^\[background\].*(Przejścia\. Zbuduj|Czynności\. Zbuduj)',craft,re.M)

travel = run('action-travel',360700,'''359624 range
359650 select Przejścia. |Kryształowa Wyspa
359735 relocate
359810 interact
359835 action-read
359880 action-confirm
360610 needs
''',[r'Przejścia\. Kryształowa Wyspa\.',r'Kryształowa Wyspa\. Przejdź\. 1 z 1','Wchodzę do przejścia. Kryształowa Wyspa','Miejsce. Kryształowa Wyspa'],
             state=here/'background-crystal-passage/progress.state')
assert len(re.findall(r'^\[background\].*Wchodzę do przejścia',travel,re.M))==1

rod = run('action-rod',48550,'''48408 interact
48415 action-read
48418 action-confirm
48500 read
''',['Przygotuj zwinięcie żyłki','Czekam na branie','Branie. Zwijam żyłkę'],
          state=here/'rod-bg-cast/rod-48400.state')

cat = run('action-catamaran',389380,'''385290 range
385335 select Przejścia. |Katamaran
385470 relocate
385575 interact
385610 choose-action Ucieknij z wyspy
388960 read
''',[r'Katamaran\. Ucieknij z wyspy',r'Dodano czynność\. Ucieknij z wyspy',r'Gratulacje'],
          state=here/'background-craft-catamaran/progress.state')
