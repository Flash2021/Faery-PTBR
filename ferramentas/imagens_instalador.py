"""Imagens do instalador com a arte do próprio jogo (fundo do menu com a torre, img_outgame_background, também na miniatura);
icone.ico e creditos.bmp são os de todos os projetos."""
from PIL import Image
f = Image.open('imagens/gui_png/img_outgame_background_1920.png').convert('RGB')
w = round(1200 * 410 / 785)
x0 = 180
f.crop((x0, 0, x0 + w, 1200)).resize((410, 785), Image.LANCZOS).save('instalador/imagens/wizard.bmp')
# miniatura: o alto da torre, do mesmo fundo
f.crop((485 - 260, 160, 485 + 260, 680)).resize((138, 138), Image.LANCZOS).save('instalador/imagens/wizard_pequena.bmp')
