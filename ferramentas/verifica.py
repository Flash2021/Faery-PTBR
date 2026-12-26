# Confere texto/pt/NNN.json contra o lote: cobertura, fichas, "|", _f, formas PT-PT
import json, os, re, sys
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
m = {e['id']: e for e in json.load(open(os.path.join(BASE, 'extraido', 'mestre.json'), encoding='utf-8')) if e['role'] != 'LINK'}
ind = {i['lote']: i for i in json.load(open(os.path.join(BASE, 'texto', 'lotes', 'indice.json'), encoding='utf-8'))}
TOK = re.compile(r'#[A-Z][A-Z0-9_]+|@[A-Za-z]+(?:\([^)]*\))?')
PTPT = re.compile(r'\b(tu|teu|tua|teus|tuas|contigo|vós|vosso|vossa)\b|\b\w+-(me|te|lhe|nos|vos)\b|\b(estás|és|fazes|queres|podes|tens|vais|sabes)\b', re.I)
ENCLISE_OK = re.compile(r'\b(permita|deixe|diga|siga|ajude|perdoe|desculpe|dê|mostre)-me\b', re.I)

def check(lote):
    pt = json.load(open(os.path.join(BASE, 'texto', 'pt', lote + '.json'), encoding='utf-8'))
    ids = ind[lote]['ids']
    prob = []
    for i in ids:
        if i not in pt: prob.append(f'FALTA {i}')
    for k, v in pt.items():
        base = k[:-2] if k.endswith(('_f','_F')) and k not in m else k
        if base not in m: prob.append(f'ID DESCONHECIDO {k}'); continue
        en = m[k]['en'] if k in m else m[base]['en']
        fr = (m[k] if k in m else m[base]).get('fr') or (m.get(k[:-2], {}).get('fr') if k.endswith(('_f','_F')) else '') or ''
        ref = set(TOK.findall(en)) | set(TOK.findall(fr))
        for t in set(TOK.findall(v)) - ref:
            if t.startswith('#') and t[1:] not in m: prob.append(f'FICHA INVÁLIDA {k}: {t}')
            elif t.startswith('@') and t not in ref: prob.append(f'FICHA @ A MAIS {k}: {t}')
        for t in set(TOK.findall(en)) & set(TOK.findall(fr) if fr else TOK.findall(en)):
            if t not in v and not (k not in m) and not (k.endswith('_f') and not m[k].get('fr')): prob.append(f'FICHA SUMIU {k}: {t}')
        for t in set(TOK.findall(en)):
            if t.startswith('@ICONE') and t not in v: prob.append(f'ÍCONE SUMIU {k}: {t}')
        if (' | ' in en or en.startswith('| ') or '|' in en) != ('|' in v):
            prob.append(f'BARRA {k}')
        if en.count('\n') != v.count('\n') and 'CRE_' not in k:
            prob.append(f'LINHAS {k}: EN {en.count(chr(10))} PT {v.count(chr(10))}')
        if '—' in v: prob.append(f'TRAVESSÃO {k}')
        for mm in PTPT.finditer(v):
            if not ENCLISE_OK.match(mm.group(0)): prob.append(f'PT-PT? {k}: {mm.group(0)}')
    return prob

if __name__ == '__main__':
    for l in sys.argv[1:]:
        p = check(l)
        print(l, 'OK' if not p else f'{len(p)} avisos')
        for x in p: print('   ', x)
