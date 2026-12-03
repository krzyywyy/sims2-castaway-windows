from pathlib import Path
from zipfile import ZipFile
import json, os, re, subprocess, sys

if '--worker' not in sys.argv:
    root = Path('.work/localization-tools')
    with (root/'translate.log').open('wb') as log:
        res = subprocess.run(['py','-3.13','-X','utf8',__file__,'--worker',*sys.argv[1:]],
                             stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)
    print((root/'translate.log').read_text(encoding='utf-8')[-900:])
    raise SystemExit(res.returncode)

root = Path('.work/localization-tools')
sys.path.insert(0,str(root/'python'))
import ctranslate2
import sentencepiece as spm
with ZipFile(root/'nllb.zip') as archive:
    marker, = [n for n in archive.namelist() if n.endswith('/model.bin')]
    model = root/Path(marker).parent
    if not (model/'model.bin').is_file():
        safe = []
        for name in archive.namelist():
            path = Path(name)
            if not path.is_absolute() and '..' not in path.parts and not path.name.startswith('.'):
                safe.append(name)
        archive.extractall(root, safe)
print('Loading',model,flush=True)
sp = spm.SentencePieceProcessor(model_file=str(root/'flores.spm'))
mt = ctranslate2.Translator(str(model),'cpu', compute_type='int8',inter_threads=1,intra_threads=3)
languages = dict(en='eng_Latn',de='deu_Latn',fr='fra_Latn',it='ita_Latn',es='spa_Latn',
                 nl='nld_Latn',da='dan_Latn',fi='fin_Latn',nb='nob_Latn',sv='swe_Latn',pt='por_Latn',el='ell_Grek')
sources = set()
for path in (sys.argv[2:] or ['.work/investigation/strings-pool.json']):
    data = json.loads(Path(path).read_text(encoding='utf-8'))
    sources.update(data)
# Preserve markup, replacement fields, keyboard shortcuts and metric abbreviations.
protected = re.compile(r'<(?:BUTTON_[0-9A-F]{2}|MOVE_KEYS)>|\{\d+\}|(?<!\w)(?:Page Up|Page Down|Backspace|Delete|Escape|Enter|Home|Shift|Ctrl|Tab|End|F(?:1[01]|[1-9]))(?!\w)')
for lang,target in languages.items():
    destination = root/f'{lang}.json'
    translations = json.loads(destination.read_text(encoding='utf-8')) if destination.exists() else {}
    todo = sorted(sources-translations.keys())
    print(lang,len(todo),flush=True)
    for start in range(0,len(todo),48):
        block = todo[start:start+48]
        saved = []
        normalized = []
        for source in block:
            found = []
            def mask(match):
                found.append(match[0])
                return 'ZX'+str(len(found)+70)+'XZ'
            normalized.append(protected.sub(mask,source))
            saved.append(found)
        inputs = [['pol_Latn',*sp.encode(t,out_type=str),'</s>'] for t in normalized]
        result = mt.translate_batch(inputs,target_prefix=[[target]]*len(block),beam_size=2,
                                    batch_type='tokens',max_batch_size=256,max_decoding_length=180)
        for source,out,found in zip(block,result,saved):
            hypothesis = out.hypotheses[0]
            if hypothesis and hypothesis[0]==target:
                hypothesis=hypothesis[1:]
            translation=sp.decode(hypothesis).strip()
            for i,item in enumerate(found,71):
                translation=re.sub(r'Z\s*X\s*'+str(i)+r'\s*X\s*Z',lambda _:item,translation,flags=re.I)
            translations[source]=translation
        pending=destination.with_suffix('.new')
        pending.write_text(json.dumps(translations,ensure_ascii=False,indent=1),encoding='utf-8')
        pending.replace(destination)
