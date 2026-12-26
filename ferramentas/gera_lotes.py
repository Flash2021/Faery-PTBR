# Divide mestre.json em lotes de leitura (texto/lotes/NNN.txt) na ordem das conversas.
# Tradução de cada lote vai em texto/pt/NNN.json  {id: pt}  (id_f = variante feminina nova)
import json, os, re
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
m = json.load(open(os.path.join(BASE, 'extraido', 'mestre.json'), encoding='utf-8'))
ORDEM = ['dialog_level01_avalon', 'dialog_companions', 'dialog_level02_tree', 'dialog_level03_boat',
         'dialog_level04_beetle', 'common', 'terminology', 'credits', 'credits_misc']
LIM = 1600  # palavras EN por lote

def words(e): return len((e.get('en') or '').split())

# blocos = conversa dividida em nós de nível 0
blocos = []
for f in ORDEM:
    cur = None
    for e in m:
        if e['file'] != f: continue
        if e['role'] == 'LINK':
            if cur: cur['ents'].append(e)
            continue
        if cur is None or e['conv'] != cur['conv'] or e['depth'] == 0 and f != 'common' or (f == 'common' and e['conv'] != cur['conv']):
            cur = dict(file=f, conv=e['conv'], ents=[]); blocos.append(cur)
        cur['ents'].append(e)

lotes = []; atual = []; n = 0
for b in blocos:
    w = sum(words(e) for e in b['ents'])
    if atual and (n + w > LIM or atual[-1]['file'] != b['file']):
        lotes.append(atual); atual = []; n = 0
    atual.append(b); n += w
if atual: lotes.append(atual)

os.makedirs(os.path.join(BASE, 'texto', 'lotes'), exist_ok=True)
indice = []
for k, L in enumerate(lotes, 1):
    nome = f'{k:03d}'
    with open(os.path.join(BASE, 'texto', 'lotes', nome + '.txt'), 'w', encoding='utf-8') as fo:
        conv = None
        for b in L:
            if b['conv'] != conv:
                conv = b['conv']; fo.write(f"\n##### {b['file']} :: {conv}\n")
            for e in b['ents']:
                ind = '  ' * e['depth']
                if e['role'] == 'LINK':
                    fo.write(f"{ind}-> {e['link']}\n"); continue
                fo.write(f"{ind}[{e['role']}] {e['id']} {' '.join(e['info'])}\n")
                if e.get('fr') and e['fr'].strip() != (e['en'] or '').strip() and re.search(r"[éèàêçùâîô]|\b(vous|je|les|est|pas|une|des|et|il|elle)\b", e['fr']):
                    fo.write(f"{ind}  FR: {e['fr']}\n")
                fo.write(f"{ind}  EN: {e['en']}\n")
    ids = [e['id'] for b in L for e in b['ents'] if e['role'] != 'LINK']
    indice.append(dict(lote=nome, file=L[0]['file'], convs=sorted({b['conv'] for b in L}), n=len(ids),
                       palavras=sum(words(e) for b in L for e in b['ents']), ids=ids))
json.dump(indice, open(os.path.join(BASE, 'texto', 'lotes', 'indice.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for i in indice: print(i['lote'], i['file'], i['n'], i['palavras'], ','.join(i['convs'])[:90])
print(len(indice), 'lotes')
