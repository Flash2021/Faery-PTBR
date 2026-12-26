# Junta texto/pt/*.json, aplica nos .loc originais e grava em build/loc_eng/data/text
import json, glob, os, shutil, sys
sys.path.insert(0, os.path.dirname(__file__))
import loc_io
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
m = json.load(open(f'{B}/extraido/mestre.json', encoding='utf-8'))
fileof = {e['id']: e['file'] for e in m}
pt = {}
for fn in sorted(glob.glob(f'{B}/texto/pt/*.json')):
    pt.update(json.load(open(fn, encoding='utf-8')))
def base(k):
    if k in fileof: return k
    for suf in ('_f', '_F'):
        if k.endswith(suf) and k[:-2] in fileof: return k[:-2]
    if '_f_PC' in k and k.replace('_f_PC', '_PC') in fileof: return k.replace('_f_PC', '_PC')
    return None
porarq = {}
semdono = []
for k, v in pt.items():
    b = base(k)
    if not b: semdono.append(k); continue
    porarq.setdefault(fileof[b], {})[k] = v
src = f'{B}/extraido/loc_eng/data/text'
dst = f'{B}/build/loc_eng/data/text'
os.makedirs(dst, exist_ok=True)
for f, d in porarq.items():
    head, ents = loc_io.read(f'{src}/{f}.loc')
    have = {fid.lstrip('#') for fid, _ in ents}
    trans = {k: v for k, v in d.items() if k in have}
    extra = [(k, v) for k, v in d.items() if k not in have]
    loc_io.apply(f'{src}/{f}.loc', f'{dst}/{f}.loc', trans, extra)
    faltam = [i for i in have if i not in d and fileof.get(i) == f]
    print(f, 'traduzidas', len(trans), 'novas', len(extra), 'sem PT', len(faltam), faltam[:5])
print('sem dono', semdono[:10], len(semdono))
