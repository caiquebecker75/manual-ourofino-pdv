"""Mochila oficial: recorta a foto enviada pela Ourofino em 14/12/2026 e põe no fundo de estúdio das ferramentas de trabalho.
Nada é redesenhado: tecido, zíper e logo são os da foto. Uso: python3 tools/v6/mochila.py"""
import os
import numpy as np
from PIL import Image, ImageFilter
from rembg import new_session, remove
from scipy import ndimage as nd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FOTO = "/Volumes/hd caique becker/Mac Caique/Downloads/ourofino-referencia/mochila-2026-12-14/WhatsApp Image 2026-12-10 at 15.46.25.jpeg"
L, FUNDO, ALT = 1024, (232, 234, 240), 930

im = Image.open(FOTO).convert("RGB")
m = np.asarray(remove(im, session=new_session("isnet-general-use"), only_mask=True)).astype(float) / 255
b = m > .5
b = nd.binary_opening(b, iterations=5)                      # tira fiapos do fundo
r, n = nd.label(b); b = r == (1 + np.argmax(nd.sum(b, r, range(1, n + 1))))
b = nd.binary_fill_holes(nd.binary_closing(np.pad(b, 40), iterations=14))[40:-40, 40:-40]  # fecha o cursor do zíper
b = nd.binary_erosion(b, iterations=2)
a = Image.fromarray((b * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(3)).point(lambda v: max(0, min(255, int((v - 96) * 4))))
a = a.filter(ImageFilter.GaussianBlur(.8))
bb = a.point(lambda v: 255 if v > 8 else 0).getbbox()
p = im.crop(bb); a = a.crop(bb)
c = np.asarray(p).astype(float); lum = c[..., 0] * .299 + c[..., 1] * .587 + c[..., 2] * .114   # o vermelho do fundo refletido nas partes pretas vira cinza
k = np.clip((c[..., 0] - c[..., 1] - 3) / 8, 0, 1) * (lum < 120); k = np.asarray(Image.fromarray((k * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.2))) / 255
p = Image.fromarray((c * (1 - k[..., None]) + np.minimum(lum, 60)[..., None] * k[..., None]).astype("uint8"))
f = ALT / p.height; t = (round(p.width * f), ALT)
p = p.resize(t, Image.LANCZOS); a = a.resize(t, Image.LANCZOS)
x, y = (L - t[0]) // 2, (L - ALT) // 2 - 6
fundo = Image.new("RGB", (L, L), FUNDO)
for dy, raio, forca in ((16, 22, .26), (5, 6, .22)):        # sombra de peça deitada, como a da camiseta
    s = Image.new("L", (L, L), 0); s.paste(a, (x + 4, y + dy)); s = s.filter(ImageFilter.GaussianBlur(raio)).point(lambda v, k=forca: int(v * k))
    fundo.paste((70, 78, 98), (0, 0), s)
fundo.paste(p, (x, y), a)
alvo = os.path.join(ROOT, "assets/ia/v6-kit-mochila-oficial.png")
fundo.save(alvo); print(alvo, t)
