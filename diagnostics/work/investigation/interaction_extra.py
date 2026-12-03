from pathlib import Path
import runpy,sys
here=Path.cwd()/'.work/investigation'
sys.argv=[str(here/'pc_acceptance.py'),'extra-interactions']
run=runpy.run_path(str(here/'pc_acceptance.py'))['run']
source=(here/'interaction_acceptance.py').read_text(encoding='utf-8-sig')
exec(source[source.index("cat = run("):])
run('action-rod-long',50500,'''48404 trace-rod
48408 interact
48415 action-read
48418 action-confirm
48422 interact
48426 action-read
48428 action-confirm
48432 interact
48437 action-confirm
49800 read
''',['Przygotuj zwinięcie żyłki','Czekam na branie','Anuluj przygotowanie zwinięcia żyłki','Anulowano przygotowanie zwinięcia żyłki.','Branie. Zwijam żyłkę'],state=here/'rod-bg-cast/rod-48400.state')
run('action-english',4560,'''3070 page-down
3100 lock
3120 guide
3510 interact
3920 interact
3955 interact
3965 action-read
3975 choose-action Put in Inventory
4430 read
''',['Objects. Driftwood',r'Driftwood\. Put in Inventory\. 1 of',r'Action queued.*Driftwood'],
    press=['1269:cross:8','1711:cross:8','1847:start:8','2138:cross:8','2312:cross:8','2414:cross:8','2550:cross:8',
           '3810:cross:8'],from_card=True)
