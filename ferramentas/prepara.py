"""Prepara um clone do repositório para montar a tradução (depois de copia_originais.py):
- extrai backup/loc_eng.spk em extraido/loc_eng (7-Zip; caminho em SEVENZIP ou o padrão) e copia para build/loc_eng;
- monta extraido/mestre.json (id -> arquivo .loc) a partir de traducao/original_en_fr.tsv;
- grava traducao/pt.tsv em texto/pt/000.json (formato que monta.py lê);
- copia dados/ (telas "Carregando...", cata-vento e patches do datapco.spk) para build/ e recria build/datapco.spk
  aplicando dados/datapco.fpt sobre backup/datapco.spk (confere com o SHA-1 do .iss)."""
import os, re, json, shutil, subprocess, struct, hashlib, glob
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(P)
Z = os.environ.get('SEVENZIP', r'C:\Program Files\7-Zip\7z.exe')
un = lambda t: re.sub(r'\\(.)', lambda m: {'n': '\n', 't': '\t', '\\': '\\'}[m.group(1)], t)
shutil.rmtree('extraido/loc_eng', ignore_errors=True)
subprocess.run([Z, 'x', '-y', '-oextraido/loc_eng', 'backup/loc_eng.spk'], check=True, stdout=subprocess.DEVNULL)
shutil.rmtree('build/loc_eng', ignore_errors=True); shutil.copytree('extraido/loc_eng', 'build/loc_eng')   # o pacote inteiro; monta.py troca os .loc
for raiz, _, fs in os.walk('build/loc_eng'):
    for n in fs: os.chmod(os.path.join(raiz, n), 0o666)   # o 7z extrai como somente leitura
m = []
with open('traducao/original_en_fr.tsv', encoding='utf-8') as f:
    next(f)
    for l in f:
        i, arq, en, fr = l.rstrip('\r\n').split('\t'); m.append({'id': i, 'file': arq, 'en': un(en), 'fr': un(fr)})
json.dump(m, open('extraido/mestre.json', 'w', encoding='utf-8'), ensure_ascii=False)
pt = {}
with open('traducao/pt.tsv', encoding='utf-8') as f:
    next(f)
    for l in f:
        k, v = l.rstrip('\r\n').split('\t', 1); pt[k] = un(v)
os.makedirs('texto/pt', exist_ok=True)
for x in glob.glob('texto/pt/*.json'): os.remove(x)
json.dump(pt, open('texto/pt/000.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
for raiz, _, fs in os.walk('dados'):
    for n in fs:
        d = os.path.join('build', os.path.relpath(os.path.join(raiz, n), 'dados')); os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copyfile(os.path.join(raiz, n), d)
b = open('build/datapco.fpt', 'rb').read(); assert b[:4] == b'FPT1'
n = struct.unpack('<I', b[4:8])[0]; pos = 8 + 17 * n
h = hashlib.sha1()
with open('backup/datapco.spk', 'rb') as a, open('build/datapco.spk', 'wb') as o:
    for i in range(n):
        t, off, ln = struct.unpack('<BQQ', b[8 + 17 * i:25 + 17 * i])
        if t == ord('C'):
            a.seek(off); r = ln
            while r: c = a.read(min(r, 1 << 24)); o.write(c); h.update(c); r -= len(c)
        else: c = b[pos:pos + ln]; pos += ln; o.write(c); h.update(c)
s = open('instalador/Faery_PTBR.iss', encoding='utf-8-sig').read()
esp = re.search(r"MUNDO_SHA_PT = '([0-9a-f]+)'", s).group(1)
assert h.hexdigest() == esp, ('datapco.spk recriado não confere', h.hexdigest(), esp)
print('ok:', len(m), 'ids,', len(pt), 'traduções; build/datapco.spk confere')
