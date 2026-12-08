"""Packshot dos materiais de PDV do kit com as peças reais da Ourofino (fotos enviadas pela Ourofino em 08/12/2026).

Pedido da Ourofino na reunião de 04/12: no kit, os materiais de PDV devem aparecer como "um wobblerzinho, um cubo",
e não como caixas genéricas. Este script recorta o cubo do Herbalvet T.A. e o wobbler do WellPet das fotos oficiais
(fundo branco) e monta os dois no mesmo estúdio cinza-claro dos outros packshots do kit.

    python3 tools/v6/kit_mpdv.py      ->  assets/ia/v6-kit-mpdv.png  (o livro.py converte para assets/img/v6/*.webp)
"""
import os
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
from scipy import ndimage as ndi

AQUI = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(AQUI))
FOTOS = "/Volumes/hd caique becker/Mac Caique/Downloads/ourofino-referencia/cliente-2026-12-08/fotos-whatsapp"
CUBO = "WhatsApp Image 2026-12-08 at 09.39.55.jpeg"       # cubo Herbalvet T.A.
WOBBLER = "WhatsApp Image 2026-12-08 at 09.39.57.jpeg"    # wobbler WellPet
SAIDA = os.path.join(ROOT, "assets/ia/v6-kit-mpdv.png")
FUNDO = (233, 236, 241)   # mesmo estúdio dos outros packshots do kit (canto das fotos v6-kit-*)


def recorta(nome, limiar=246):
    """Recorte pela cor do fundo: as fotos oficiais têm fundo branco liso. Tudo o que é branco e encosta na borda
    sai; o resto fica, inclusive a cena impressa no cubo e a haste branca do wobbler (o contorno cinza fecha a haste).
    O rembg apagava as duas coisas, por isso não é usado aqui."""
    im = Image.open(os.path.join(FOTOS, nome)).convert("RGB")
    a = np.asarray(im).astype(int)
    branco = (a.min(2) >= limiar) & ((a.max(2) - a.min(2)) < 10)
    lab, _ = ndi.label(branco)
    borda = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    obj = ndi.binary_opening(~np.isin(lab, list(borda)), iterations=2)
    lab2, n2 = ndi.label(obj)
    tam = ndi.sum(obj, lab2, range(1, n2 + 1))
    obj = ndi.binary_fill_holes(np.isin(lab2, [k + 1 for k, t in enumerate(tam) if t > 2000]))
    alfa = Image.fromarray((obj * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    im.putalpha(alfa)
    return im.crop(alfa.point(lambda v: 255 if v > 10 else 0).getbbox())


def sombra(peca, deslocar=(0, 0), raio=26, forca=110):
    """sombra de contato: a silhueta achatada e borrada embaixo da peça"""
    w, h = peca.size
    s = Image.new("L", (w + raio * 4, raio * 6), 0)
    ImageDraw.Draw(s).ellipse((raio * 2, raio * 2, raio * 2 + w, raio * 4), fill=forca)
    return s.filter(ImageFilter.GaussianBlur(raio))


def estudio(lado=1024):
    """fundo infinito com luz de cima: um pouco mais claro no alto, mais escuro no pé"""
    base = Image.new("RGB", (lado, lado), FUNDO)
    luz = Image.new("L", (lado, lado), 0)
    d = ImageDraw.Draw(luz)
    for y in range(lado):
        d.line([(0, y), (lado, y)], fill=int(max(0, (y - lado * .55)) / (lado * .45) * 26))
    escuro = Image.new("RGB", (lado, lado), (212, 215, 221))
    return Image.composite(escuro, base, luz)


def monta():
    cubo = recorta(CUBO); wob = recorta(WOBBLER)
    lado = 1024; tela = estudio(lado)
    chao = 892   # linha onde as peças tocam o chão
    # cubo atrás, à esquerda
    ch = 620; cubo = cubo.resize((round(cubo.width * ch / cubo.height), ch), Image.LANCZOS)
    cx = 54; cy = chao - ch
    # wobbler na frente, à direita, um pouco mais baixo para dar profundidade
    wh = 700; wob = wob.resize((round(wob.width * wh / wob.height), wh), Image.LANCZOS)
    wx = lado - wob.width - 50; wy = chao + 30 - wh
    for peca, x, y in ((cubo, cx, cy), (wob, wx, wy)):
        s = sombra(peca)
        preto = Image.new("RGB", s.size, (60, 66, 80))
        tela.paste(preto, (x - 52, y + peca.height - 78), s)
        tela.paste(peca, (x, y), peca)
    tela.save(SAIDA)
    return SAIDA


if __name__ == "__main__":
    print(monta())
