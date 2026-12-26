# Monta "Carregando..." com letras recortadas das texturas EN e FR originais
from PIL import Image
import sys
E=Image.open('imagens/orig/splash_eng.png'); F=Image.open('imagens/orig/splash_fra.png'); H=48
L={'C':(F,84,99,H),'a':(E,180,189,H),'r':(F,127,136,33),'e':(F,150,159,H),'g':(E,226,237,H),'n':(E,212,223,H),'d':(E,193,203,H),'o':(E,168,178,H),'...':(E,238,252,H)}
seq=['C','a','r','r','e','g','a','n','d','o','...']
gap={('C','a'):1,('o','...'):1}
def slice_(im,s,e,hh):
    # colunas s..e = letra; e+1 = sombra (fica só o escuro, para não pegar a letra vizinha)
    sl=im.crop((s,0,e+2,hh)).copy(); px=sl.load(); x=sl.width-1
    for y in range(sl.height):
        if px[x,y][0]>100: px[x,y]=(255,255,255,0)
    return sl
pieces=[];x=0;prev=None
for ch in seq:
    im,s,e,hh=L[ch]; sl=slice_(im,s,e,hh)
    if prev: x+=gap.get((prev,ch),2)
    pieces.append((x,sl)); x+=e-s+1; prev=ch
total=x+1; x0=round(211-total/2)
out=Image.new('RGBA',(420,48),(255,255,255,0))
for px_,sl in pieces:
    layer=Image.new('RGBA',out.size,(0,0,0,0)); layer.paste(sl,(x0+px_,0)); out=Image.alpha_composite(out,layer)
out.save('imagens/splash_pt.png')
S=sys.argv[1]
sheet=Image.new('RGBA',(840,320),(40,70,120,255))
for i,im in enumerate([E,F,out]): sheet.alpha_composite(im.resize((840,96),Image.NEAREST),(0,i*106))
sheet.save(S+'/cmp.png')
z=Image.new('RGBA',(170,48),(40,70,120,255)); z.alpha_composite(out.crop((x0-5,0,x0+165,48))); z.resize((1020,288),Image.NEAREST).save(S+'/zoom.png')
