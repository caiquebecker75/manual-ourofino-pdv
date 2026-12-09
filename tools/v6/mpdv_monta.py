"""Passo 2 das cenas de MPDV: cola a arte original de cada peça da Ourofino por cima da peça que o ChatGPT desenhou.

O ChatGPT acerta o lugar, a luz e a sombra, mas redesenha letras e logos. Aqui cada peça real (foto oficial em fundo
branco, recortada pelo fundo) é localizada na cena por pontos em comum (SIFT + RANSAC) e colada no mesmo lugar,
com a luz da cena. Regra do projeto: logo e arte de cliente nunca são redesenhados.

    python3 tools/v6/mpdv_monta.py [cena ...]   ->  assets/ia/v6-mpdv-<cena>.png  (o livro.py converte para webp)
"""
import json, os, sys
import cv2
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi

AQUI = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(AQUI))
REF = os.environ.get("MPDV_REF", "/Volumes/hd caique becker/Mac Caique/Downloads/ourofino-referencia/cliente-2026-12-08/mpdv-pecas")
IA = os.path.join(ROOT, "assets/ia")
DEBUG = os.path.join(REF, "debug"); os.makedirs(DEBUG, exist_ok=True)

# cena -> peças coladas por cima: (peça, modo) · H = plana (perspectiva), S = objeto 3D (escala, giro e posição)
# opções: "placa" = só a placa do wobbler (a haste fica a da cena), "faixa" = retângulo exato da peça impressa,
# "furo" = o furo de pendurar fica vazado (mostra a cena atrás)
PECAS = {
    "wobbler": [("wobbler-wellpet", "S", "placa")],
    "regua": [("regua-enziclim", "S", "faixa")],
    "gargaleira": [("gargaleira", "S", "furo")],
    "cubo": [("cubo", "S"), ("wobbler-herbalvet", "S", "placa")],
    "cartaz": [("cartaz-topdog", "H")],
    "display-balcao": [("display-roxo", "S")],
    "folheto": [("folheto-wellpet", "H")],
    "totem": [("totem", "S", "sombra")],
    "display-campanha": [("display-campanha", "S", "vazado")],
}
# o que a cena tem na frente da peça e precisa voltar por cima dela: retângulo da cena e o que fica de fora
# (display roxo: as caixas de WellPet que o ChatGPT pôs no bolso; o roxo do display não volta)
DEVOLVE = {"display-balcao": [((500, 285, 1040, 494), "roxo")]}
# quando o casamento automático falha: cantos da peça na cena (TL, TR, BR, BL) em pixels da cena
MANUAL = json.load(open(os.path.join(REF, "manual.json"))) if os.path.exists(os.path.join(REF, "manual.json")) else {}


def recorta(nome, opc="", limiar=246):
    """peça real em RGBA: o branco que encosta na borda sai, o resto fica (mesma regra do kit_mpdv.py).
    peca-<nome>.png na pasta de referência = peça já separada à mão (ex.: um folheto só, tirado da foto com três)"""
    pronta = os.path.join(REF, f"peca-{nome}.png")
    if os.path.exists(pronta):
        im = Image.open(pronta).convert("RGBA"); return im
    im = Image.open(os.path.join(REF, f"ref-{nome}.png")).convert("RGB")
    a = np.asarray(im).astype(int)
    if opc == "faixa":
        y, x = np.where(a.min(2) < 215)
        im = im.crop((x.min(), y.min(), x.max() + 1, y.max() + 1)); im.putalpha(255); return im
    branco = (a.min(2) >= limiar) & ((a.max(2) - a.min(2)) < 12)
    if opc == "sombra":   # a sombra cinza-clara do chão da foto também é fundo
        branco = (a.min(2) >= 185) & ((a.max(2) - a.min(2)) < 14)
    lab, _ = ndi.label(branco)
    borda = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    obj = ndi.binary_opening(~np.isin(lab, list(borda)), iterations=2)
    lab2, n2 = ndi.label(obj)
    tam = ndi.sum(obj, lab2, range(1, n2 + 1))
    obj = ndi.binary_fill_holes(np.isin(lab2, [k + 1 for k, t in enumerate(tam) if t > 2000]))
    if opc == "furo":   # o furo de pendurar: branco fechado, grande, no terço de cima da peça
        ys = np.where(obj.any(1))[0]; topo, alto = ys.min(), ys.max() - ys.min()
        lb, nb = ndi.label(branco & obj)
        for k in range(1, nb + 1):
            z = lb == k
            if z.sum() > 0.01 * obj.sum() and np.where(z)[0].mean() < topo + 0.3 * alto: obj &= ~ndi.binary_dilation(z, iterations=2)
    if opc == "vazado":   # o vão do arco: branco fechado e grande vira transparente
        lb, nb = ndi.label(branco & obj)
        for k in range(1, nb + 1):
            z = lb == k
            if z.sum() > 0.03 * obj.sum(): obj &= ~ndi.binary_dilation(z, iterations=2)
    if opc == "placa":  # tira a haste: fica o bloco de baixo, onde a peça é larga
        larg = obj.sum(1); cheia = larg > 0.55 * larg.max()
        ys = np.where(cheia)[0]; corte = ys.min()
        obj[:max(corte - 4, 0)] = False
    alfa = Image.fromarray((obj * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    im.putalpha(alfa)
    return im.crop(alfa.point(lambda v: 255 if v > 10 else 0).getbbox())


def acha(peca, cena, modo):
    """transformação peça -> cena pelos pontos em comum"""
    sift = cv2.SIFT_create(nfeatures=6000)
    pg = cv2.cvtColor(np.asarray(peca.convert("RGB")), cv2.COLOR_RGB2GRAY)
    m = (np.asarray(peca)[:, :, 3] > 128).astype(np.uint8) * 255
    cg = cv2.cvtColor(np.asarray(cena.convert("RGB")), cv2.COLOR_RGB2GRAY)
    k1, d1 = sift.detectAndCompute(pg, m); k2, d2 = sift.detectAndCompute(cg, None)
    if d1 is None or d2 is None: return None, 0
    bons = [a for a, b in cv2.BFMatcher().knnMatch(d1, d2, k=2) if a.distance < 0.78 * b.distance]
    if len(bons) < 8: return None, len(bons)
    src = np.float32([k1[a.queryIdx].pt for a in bons]); dst = np.float32([k2[a.trainIdx].pt for a in bons])
    if modo == "H":
        T, ok = cv2.findHomography(src, dst, cv2.RANSAC, 4.0)
    else:
        A, ok = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=4.0)
        T = None if A is None else np.vstack([A, [0, 0, 1]])
    return T, int(ok.sum()) if ok is not None else 0


def cola(cena, peca, T):
    W, H = cena.size
    p = np.asarray(peca).astype(np.float32)
    w = cv2.warpPerspective(p, T, (W, H), flags=cv2.INTER_LANCZOS4, borderValue=(0, 0, 0, 0))
    alfa = np.clip(w[:, :, 3] / 255.0, 0, 1)
    alfa = cv2.GaussianBlur(cv2.erode(alfa, np.ones((3, 3), np.uint8)), (0, 0), 0.9)
    c = np.asarray(cena.convert("RGB")).astype(np.float32)
    # luz da cena: a luminância média da peça desenhada pelo ChatGPT vale para a peça real (metade do ajuste)
    zona = alfa > 0.5
    if zona.sum() > 200:
        lc = cv2.cvtColor(c.astype(np.uint8), cv2.COLOR_RGB2LAB)[:, :, 0][zona].mean()
        lp = cv2.cvtColor(np.clip(w[:, :, :3], 0, 255).astype(np.uint8), cv2.COLOR_RGB2LAB)[:, :, 0][zona].mean()
        w[:, :, :3] *= 1 + 0.5 * (lc / max(lp, 1) - 1)
    out = c * (1 - alfa[..., None]) + np.clip(w[:, :, :3], 0, 255) * alfa[..., None]
    return Image.fromarray(out.astype(np.uint8))


def quad(T, peca):
    w, h = peca.size
    pts = np.float32([[0, 0], [w, 0], [w, h], [0, h]]).reshape(-1, 1, 2)
    return cv2.perspectiveTransform(pts, T).reshape(-1, 2).round().astype(int).tolist()


# peça pousada inteira numa cena vazia (sem peça desenhada pelo ChatGPT): cena base, centro x, linha de apoio y, largura em px
POUSA = {"display-campanha": dict(base="balcao-vazio", opc="vazado", cx=650, apoio=818, largura=1000),
         "totem": dict(base="entrada-vazia", opc="sombra", cx=760, apoio=905, altura=770)}


def pousa(nome):
    c = POUSA[nome]
    cena = Image.open(os.path.join(IA, f"mpdv-cena-{c['base']}.png")).convert("RGB")
    peca = recorta(nome, c.get("opc", ""))
    if "altura" in c:
        h = c["altura"]; w = round(peca.width * h / peca.height)
    else:
        w = c["largura"]; h = round(peca.height * w / peca.width)
    peca = peca.resize((w, h), Image.LANCZOS)
    x = c["cx"] - w // 2; y = c["apoio"] - h
    # sombra de contato no tampo: faixa achatada e borrada sob a base, mais escura no meio
    s = Image.new("L", cena.size, 0)
    from PIL import ImageDraw
    ImageDraw.Draw(s).ellipse((x + w * 0.02, c["apoio"] - 10, x + w * 0.98, c["apoio"] + 16), fill=150)
    s = s.filter(ImageFilter.GaussianBlur(9))
    cena = Image.composite(Image.new("RGB", cena.size, (70, 72, 80)), cena, s)
    cena.paste(peca, (x, y), peca)
    cena.save(os.path.join(IA, f"v6-mpdv-{nome}.png"))
    return {"pousada": [x, y, w, h]}


def monta(nome):
    if nome in POUSA: return pousa(nome)
    cena = Image.open(os.path.join(IA, f"mpdv-cena-{nome}.png")).convert("RGB")
    rel = {}
    for item in PECAS[nome]:
        pn, modo = item[0], item[1]; opc = item[2] if len(item) > 2 else ""
        peca = recorta(pn, opc)
        man = MANUAL.get(nome, {}).get(pn)
        if man:
            w, h = peca.size
            T = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32(man)); n = "manual"
        else:
            T, n = acha(peca, cena, modo)
        if T is None:
            rel[pn] = f"sem casamento ({n} pontos)"; continue
        rel[pn] = {"pontos": n, "cantos": quad(T, peca)}
        cena = cola(cena, peca, T)
    orig = np.asarray(Image.open(os.path.join(IA, f"mpdv-cena-{nome}.png")).convert("RGB")).astype(int)
    for (x0, y0, x1, y1), fora in DEVOLVE.get(nome, []):
        c = np.asarray(cena).copy(); o = orig[y0:y1, x0:x1]
        hsv = cv2.cvtColor(o.astype(np.uint8), cv2.COLOR_RGB2HSV).astype(int)
        roxo = (hsv[..., 0] > 118) & (hsv[..., 0] < 150) & (hsv[..., 1] > 90) if fora == "roxo" else np.zeros(o.shape[:2], bool)
        m = ndi.binary_opening(~roxo, iterations=2); m = ndi.binary_fill_holes(m)
        m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.0)[..., None]
        c[y0:y1, x0:x1] = (o * m + c[y0:y1, x0:x1] * (1 - m)).astype(np.uint8)
        cena = Image.fromarray(c)
    cena.save(os.path.join(IA, f"v6-mpdv-{nome}.png"))
    lado = Image.new("RGB", (cena.width * 2, cena.height))
    lado.paste(Image.open(os.path.join(IA, f"mpdv-cena-{nome}.png")).convert("RGB"), (0, 0)); lado.paste(cena, (cena.width, 0))
    lado.thumbnail((2400, 2400)); lado.save(os.path.join(DEBUG, f"{nome}.jpg"), quality=82)
    return rel


if __name__ == "__main__":
    for n in sys.argv[1:] or list(PECAS):
        if not os.path.exists(os.path.join(IA, f"mpdv-cena-{POUSA[n]['base'] if n in POUSA else n}.png")):
            print(n, "cena ainda não gerada"); continue
        print(n, json.dumps(monta(n), ensure_ascii=False))
