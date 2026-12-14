#!/usr/bin/env python3
"""Recorta cada embalagem real da Ourofino de frente, para montar as gôndolas ilustradas do guia.

Entrada: fotos oficiais (pasta de referência no HD) e as faces já endireitadas em assets/tex.
Saída:   assets/frentes/<sku>.png (fora do git) + assets/frentes/medidas.json com largura e altura aproximadas em cm.
Uso:     python3 tools/v6/frentes.py
"""
import json, os
import numpy as np
from PIL import Image

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
E = "/Volumes/hd caique becker/Mac Caique/Downloads/ourofino-referencia/embalagens/"
T = os.path.join(R, "assets", "tex") + "/"
W = os.path.join(R, "assets", "produtos", "raw") + "/"
PK = os.path.join(R, "assets", "img", "pk") + "/"
OUT = os.path.join(R, "assets", "frentes"); os.makedirs(OUT, exist_ok=True)
med = {}


def coef(dst, src):
    A, B = [], []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); B.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); B.append(v)
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()


def salva(sku, im, w, h):
    im.save(os.path.join(OUT, sku + ".png")); med[sku] = dict(w=w, h=h)


def caixa(sku, arq, quad, w, h, px=900):
    """quad em milésimos do recorte (alfa > 200) escalado para 1000 no maior lado: TL, TR, BR, BL"""
    im = Image.open(arq).convert("RGBA")
    bb = im.getchannel("A").point(lambda a: 255 if a > 200 else 0).getbbox(); im = im.crop(bb)
    k = max(im.size) / 1000
    S = px / max(w, h); dw, dh = round(w * S), round(h * S)
    chapa = Image.new("RGBA", im.size, (255, 255, 255, 255)); chapa.alpha_composite(im)
    c = coef([(0, 0), (dw, 0), (dw, dh), (0, dh)], [(x * k, y * k) for x, y in quad])
    salva(sku, chapa.transform((dw, dh), Image.PERSPECTIVE, c, Image.BICUBIC), w, h)


def face(sku, arq, w, h):
    salva(sku, Image.open(T + arq).convert("RGBA"), w, h)


def solto(sku, arq, h, corte=None, limiar=250):
    """frasco ou pote: recorta pelo alfa e tira a sombra do chão"""
    im = Image.open(arq).convert("RGBA")
    if corte: im = im.crop(corte)
    a = np.array(im); al = a[..., 3].astype(int)
    al = np.clip((al - limiar + 30) * 255 / 30, 0, 255)
    a[..., 3] = al; im = Image.fromarray(a.astype("uint8"))
    bb = im.getchannel("A").point(lambda v: 255 if v > 128 else 0).getbbox(); im = im.crop(bb)
    salva(sku, im, round(h * im.width / im.height, 2), h)


COMP = [(98, 125), (1000, 24), (1000, 530), (98, 638)]
for n in "celesporin doxifin enrotrat maxicam maxicam-plus prediderm".split():
    caixa(n, E + n + ".png", COMP, 12.5, 7.0)
caixa("condromax", E + "condromax.png", [(80, 98), (998, 22), (998, 740), (80, 820)], 11.5, 9.6)
caixa("ativi", E + "ativi.png", [(58, 388), (846, 334), (846, 938), (58, 995)], 12.0, 9.4)
caixa("regepil", E + "regepil.png", [(258, 42), (694, 88), (694, 982), (258, 978)], 6.7, 13.5)
caixa("limp-hidrat", E + "limp-hidrat.png", [(224, 40), (449, 18), (449, 988), (224, 976)], 4.8, 18.0)
for s, f, w, h in [("topdog-a", "topdog_a_front.png", 12.5, 7.2), ("topdog-b", "topdog_b_front.png", 12.5, 7.2), ("topdog-c", "topdog_c_front.png", 12.6, 7.2),
                   ("wellpet-a", "wellpet_a_front.png", 6, 15), ("wellpet-b", "wellpet_b_front.png", 6, 15), ("wellpet-c", "wellpet_c_front.png", 6, 15),
                   ("wellpet-d", "wellpet_d_front.png", 6, 15), ("wellpet-e", "wellpet_e_front.png", 6, 15)]:
    face(s, f, w, h)
solto("banni", E + "banni.png", 13.5, limiar=250)
solto("banni3-a", W + "banni3_a.png", 13.5); solto("banni3-b", W + "banni3_b.png", 13.5)
for n, h in [("bris-serum", 14), ("bris-shampoo", 17), ("bris-spray", 19), ("dermotrat", 17), ("imunees", 11), ("kardio", 11), ("longil", 11),
             ("plenipil-snacks", 11), ("seren-snacks", 11), ("uree", 11)]:
    solto(n, PK + n + ".webp", h)   # packshot do guia, já sem o selo "nova embalagem"
solto("enziclim", W + "enziclim_b.png", 25); solto("herbalvet", T + "herbalvet_bb.png", 27)
json.dump(med, open(os.path.join(OUT, "medidas.json"), "w"), indent=1)

# folha de conferência
from PIL import ImageDraw
t = 250; c = 9; n = len(med); F = Image.new("RGB", (c * t, -(-n // c) * t), (170, 185, 200)); d = ImageDraw.Draw(F)
for k, s in enumerate(med):
    im = Image.open(os.path.join(OUT, s + ".png")); im.thumbnail((t - 20, t - 30), Image.LANCZOS)
    F.paste(im, (k % c * t + 8, k // c * t + 6), im); d.text((k % c * t + 8, k // c * t + t - 18), s, fill="black")
F.save(os.path.join(__import__("tempfile").gettempdir(), "frentes.jpg"), quality=90); print(len(med), "frentes")
