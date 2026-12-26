"""Copia do jogo para backup/ os 5 arquivos originais que a tradução altera, conferindo o SHA-1 guardado em instalador/Faery_PTBR.iss.
Uso: python ferramentas/copia_originais.py "<pasta do jogo>"   (ex.: "C:/Program Files (x86)/Steam/steamapps/common/Faery - Legends of Avalon")
Se um arquivo já estiver traduzido/corrigido ou a Steam o tiver mudado, avisa e não copia."""
import os, re, sys, shutil, hashlib
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if len(sys.argv) < 2: sys.exit(__doc__)
J = sys.argv[1]
s = open(os.path.join(P, 'instalador', 'Faery_PTBR.iss'), encoding='utf-8-sig').read()
v = dict(re.findall(r"^\s+([A-Z_]+) = '([^']*)';", s, re.M))
def sha1(p):
    d = hashlib.sha1()
    with open(p, 'rb') as a:
        for b in iter(lambda: a.read(1 << 20), b''): d.update(b)
    return d.hexdigest()
DEST = {'TEXTOS': 'backup/loc_eng.spk', 'SPLASH_ENG': 'backup/boot/splash_loading_text_eng.pssg.gz',
        'SPLASH_USA': 'backup/boot/splash_loading_text_usa.pssg.gz', 'ARQEXE': 'backup/FaerySteam.exe', 'MUNDO': 'backup/datapco.spk'}
erro = 0
for k, d in DEST.items():
    o = os.path.join(J, v[k].replace('\\', '/')); dest = os.path.join(P, d)
    if not os.path.exists(o): print('FALTA no jogo:', v[k]); erro = 1; continue
    x = sha1(o)
    if x == v[k + '_SHA']:
        os.makedirs(os.path.dirname(dest), exist_ok=True); shutil.copyfile(o, dest); print('ok', v[k])
    elif x == v[k + '_SHA_PT']: print('JÁ TRADUZIDO/CORRIGIDO no jogo (desinstale a tradução ou verifique os arquivos na Steam):', v[k]); erro = 1
    else: print('DIFERENTE do original esperado (a Steam atualizou o jogo?):', v[k]); erro = 1
sys.exit(erro)
