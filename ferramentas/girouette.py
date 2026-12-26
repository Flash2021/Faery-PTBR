# Cata-vento de Avalon: E S W N -> L S O N (texturas diff + alpha, DXT1 com mipmaps)
import sys, gzip, io, random
sys.path.insert(0, 'ferramentas'); import pssg
from PIL import Image, ImageDraw, ImageFilter
SRC = 'extraido/mundo/background/bac01_avalon/textures/bac01_girouette_%s.pssg.gz'
def load(n):
    d = gzip.decompress(open(SRC % n, 'rb').read())
    t = pssg.textures(pssg.parse(d)[0])[0]
    return d, t, pssg.to_image(t).convert('RGB')
dD, tD, D = load('diff'); dA, tA, A = load('alpha')
D0, A0 = D.copy(), A.copy()
pD, pA = D.load(), A.load()
bgpatch = D0.crop((0, 60, 256, 92))          # fundo cinza sem letras, mesma largura
def erase(x0, y0, x1, y1):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            pA[x, y] = (0, 0, 0)
            pD[x, y] = bgpatch.getpixel((x, 60 - 60 + (y - 19) % 32))
# --- L a partir do E (imagem guardada de cabeça para baixo: o "pé" do L fica nas linhas 21-32)
erase(28, 31, 47, 40)      # braço do meio
erase(36, 37, 47, 44)      # serifa do braço de cima
erase(32, 45, 47, 51)      # braço de cima (fica só a serifa curta do topo do L)
# --- O no lugar do W
erase(130, 19, 190, 52)
SS = 8; cx, cy = 160.5, 35.5; ox, oy, ix, iy = 17.0, 15.0, 7.5, 8.5
m = Image.new('L', (256 * SS, 256 * SS), 0); dr = ImageDraw.Draw(m)
dr.ellipse(((cx - ox) * SS, (cy - oy) * SS, (cx + ox + 1) * SS, (cy + oy + 1) * SS), fill=255)
dr.ellipse(((cx - ix) * SS, (cy - iy) * SS, (cx + ix + 1) * SS, (cy + iy + 1) * SS), fill=0)
m = m.resize((256, 256), Image.LANCZOS)
# cor/grão da letra: pixels do W original (alpha forte)
ink = [D0.getpixel((x, y)) for x in range(133, 187) for y in range(21, 51) if A0.getpixel((x, y))[0] > 200]
random.seed(7)
for y in range(17, 56):
    for x in range(128, 194):
        a = m.getpixel((x, y))
        if a == 0: continue
        c = random.choice(ink); b = pD[x, y]; f = a / 255
        pD[x, y] = tuple(round(c[i] * f + b[i] * (1 - f)) for i in range(3))
        pA[x, y] = (a, a, a)
def dxt1_chain(img):
    out = b''; w = img.width; lvl = img
    while True:
        bio = io.BytesIO(); lvl.convert('RGBA').save(bio, 'DDS', pixel_format='DXT1')
        raw = bio.getvalue(); hdr = 128 + (20 if raw[84:88] == b'DX10' else 0)
        out += raw[hdr:]
        if w == 1: break
        w //= 2; lvl = img.resize((w, w), Image.LANCZOS)
    return out
for n, d, t, img in (('diff', dD, tD, D), ('alpha', dA, tA, A)):
    blk = []; pssg.walk(t, lambda x: blk.append(x.data) if x.name == 'TEXTUREIMAGEBLOCKDATA' else None)
    new = dxt1_chain(img); assert len(new) == len(blk[0]), (len(new), len(blk[0]))
    assert d.count(blk[0]) == 1
    nd = d.replace(blk[0], new)
    open('build/girouette_%s.pssg.gz' % n, 'wb').write(gzip.compress(nd, 9, mtime=0))
    img.save('imagens/girouette_%s_pt.png' % n)
print('ok')
