from pathlib import Path
import os
import sys

os.environ['CASTAWAY_UI_TRACE'] = '1'
script = Path('.work/pal_aot_progression.py').read_text(encoding='utf-8')
script = script.replace("'pal-aot-playthrough'", "'ui-trace-intro'").replace("'12600'", "'8520'")
exec(script)
