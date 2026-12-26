# Junta: texto EN dos .loc + FR (text_sample) e árvore dos diálogos (design/dialogs/*.xml)
# Saída: extraido/mestre.json  (lista na ordem de leitura) e texto/cenas/*.txt (leitura humana)
import sys, os, re, json, glob
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(__file__))
import loc_io

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOC = os.path.join(BASE, 'extraido', 'loc_eng', 'data', 'text')
DLG = os.path.join(BASE, 'extraido', 'data', 'design', 'dialogs')

def num_key(s):
    return [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', s)]

def parse_xml(fn):
    raw = open(fn, 'rb').read().decode('latin-1')
    raw = re.sub(r'<\?xml[^>]*\?>', '', raw)
    root = ET.fromstring('<root>' + raw + '</root>')
    rows = []  # (conv, path, role, id, fr, info)
    def walk(el, conv, path, depth):
        for ch in el:
            tag = ch.tag
            if re.fullmatch(r'[PA]\d+', tag):
                p = path + '/' + tag
                t = ch.find('text'); s = ch.find('text_sample'); ln = ch.find('link')
                info = []
                for c in ch:
                    if c.tag in ('Quest_State', 'Tag', 'Player_Is_Male', 'Player_Is_Female', 'Friendship_Min', 'Friendship_Max', 'addTextIsAggressive', 'addTextIsFriendly', 'addFriendship'):
                        info.append(c.tag + ('=' + c.text.strip() if c.text and c.text.strip() else ''))
                if t is not None and t.text:
                    rows.append(dict(conv=conv, path=p, role='NPC' if tag[0] == 'P' else 'JOG',
                                     id=t.text.strip().lstrip('#'), fr=(s.text or '') if s is not None else '',
                                     depth=depth, info=info))
                elif ln is not None:
                    rows.append(dict(conv=conv, path=p, role='LINK', id='', fr='', link=ln.text.strip(), depth=depth, info=info))
                walk(ch, conv, p, depth + 1)
    for conv in root:
        walk(conv, conv.tag, conv.tag, 0)
    return rows

def main():
    master = []
    os.makedirs(os.path.join(BASE, 'texto', 'cenas'), exist_ok=True)
    for fn in sorted(glob.glob(os.path.join(LOC, '*.loc'))):
        name = os.path.basename(fn)[:-4]
        if name in ('main', 'engine'):
            continue
        ents = loc_io.entries_text(fn)
        if not ents:
            continue
        en = dict(ents)
        xmlf = os.path.join(DLG, name + '.xml')
        seen = set()
        out = []
        if os.path.exists(xmlf):
            for r in parse_xml(xmlf):
                if r['role'] == 'LINK':
                    out.append(dict(file=name, **r)); continue
                i = r['id']
                r['en'] = en.get(i)
                out.append(dict(file=name, **r)); seen.add(i)
                if i + '_f' in en and i + '_f' not in seen:
                    out.append(dict(file=name, conv=r['conv'], path=r['path'] + '(_f)', role=r['role'], id=i + '_f',
                                    fr='', en=en[i + '_f'], depth=r['depth'], info=['VARIANTE FEMININA']))
                    seen.add(i + '_f')
        rest = [(i, t) for i, t in ents if i not in seen]
        for i, t in rest:
            conv = re.sub(r'_\d+(_f)?$', '', i) if name.startswith('dialog') else i.split('_')[0] + '_' + (i.split('_')[1] if '_' in i else '')
            out.append(dict(file=name, conv=conv, path='(fora da árvore)', role='?', id=i, fr='', en=t, depth=0, info=[]))
        master += out
    json.dump(master, open(os.path.join(BASE, 'extraido', 'mestre.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    # leitura humana por arquivo
    for name in sorted({m['file'] for m in master}):
        with open(os.path.join(BASE, 'texto', 'cenas', name + '.txt'), 'w', encoding='utf-8') as f:
            cur = None
            for m in master:
                if m['file'] != name: continue
                if m['conv'] != cur:
                    cur = m['conv']; f.write('\n==================== ' + cur + '\n')
                ind = '  ' * m['depth']
                if m['role'] == 'LINK':
                    f.write(f"{ind}-> {m['link']}\n"); continue
                f.write(f"{ind}[{m['role']}] {m['id']}  {' '.join(m['info'])}\n")
                if m['fr']: f.write(f"{ind}   FR: {m['fr']}\n")
                f.write(f"{ind}   EN: {m['en']}\n")
    n = [m for m in master if m['role'] != 'LINK']
    print('entradas', len(n), 'com FR', sum(1 for m in n if m['fr']), 'sem EN (id só no xml)', sum(1 for m in n if m['en'] is None))

if __name__ == '__main__':
    main()
