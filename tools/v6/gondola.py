"""Gôndolas ilustradas com as embalagens reais da Ourofino (SVG), usadas no capítulo da gôndola e no de MPDV.

Medidas em centímetros; a escala vira pixel no desenho. Concorrente é sempre uma caixa branca ("Concorrente A").
Item de prateleira, em texto:
    wellpet-a*2      duas frentes lado a lado            topdog-a^2        duas embalagens empilhadas
    conc:A:8x14*3    três frentes do concorrente A       vazio:14          espaço sem produto (ruptura)
    |                separador de grupo (folga maior)     //                 separador de categoria (folga maior ainda)
    banni@90         embalagem deitada                    banni@-9          embalagem torta
    topdog-a!        embalagem com a lateral virada para o corredor (não frenteada)
"""
import json, os, re

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DIR = "assets/img/fr/"
MED = json.load(open(os.path.join(R, DIR, "medidas.json"), encoding="utf-8"))
NAVY, VERDE, AZUL, CIANO = "#072047", "#10AD31", "#007CC1", "#20D5F2"
LADO = {"topdog-a": "#B8414F", "topdog-b": "#B98018", "topdog-c": "#0F6A74", "banni": "#9C2F8A", "banni3-a": "#6E9075", "banni3-b": "#6B5AA6",
        "wellpet-a": "#C23D8C", "wellpet-b": "#5B3FA0", "wellpet-c": "#5E9C5A", "wellpet-d": "#2E86BE", "wellpet-e": "#C8452F"}
FONTE = 'font-family="Poppins, sans-serif"'
f1 = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")


def item(t):
    t = t.strip()
    if t in ("|", "//"): return dict(tipo=t)
    m = re.match(r"vazio:([\d.]+)$", t)
    if m: return dict(tipo="vazio", w=float(m[1]), h=0, n=1, pilha=1)
    m = re.match(r"(conc:(\w):([\d.]+)x([\d.]+)|[\w-]+?)(!?)((?:[@*^]-?\d+)*)$", t)
    q = {c: int(v) for c, v in re.findall(r"([@*^])(-?\d+)", m[6])} if m else {}
    base = dict(n=q.get("*", 1), pilha=q.get("^", 1), ang=q.get("@", 0), lado=bool(m and m[5]))
    if m and m[2]: return dict(tipo="conc", nome=m[2], w=float(m[3]), h=float(m[4]), **base)
    if not m or m[1] not in MED: raise SystemExit(f"item de prateleira desconhecido: {t}")
    return dict(tipo="prod", sku=m[1], w=MED[m[1]]["w"], h=MED[m[1]]["h"], **base)


def larg(i, k):
    if i["tipo"] in ("|", "//"): return 0
    if i["tipo"] == "vazio": return i["w"]
    w = i["w"] * k
    if i.get("ang") in (90, -90): w = i["h"] * k
    if i.get("lado"): w = min(i["w"], i["h"]) * k * .42
    return w * i["n"]


def produto(i, x, base, k, e):
    """uma coluna de embalagens empilhadas, com o canto inferior esquerdo em (x, base), em pixels"""
    w, h = i["w"] * k * e, i["h"] * k * e; out = ""
    for p in range(i["pilha"]):
        y = base - h * (p + 1)
        if i["tipo"] == "conc":
            tn = min(w * .5, h * .42); tp = min(w * .142, h * .2)
            out += (f'<rect x="{f1(x)}" y="{f1(y)}" width="{f1(w)}" height="{f1(h)}" rx="{f1(min(w, h) * .03)}" fill="#fff" stroke="#AEB9C6" stroke-width="1"/>'
                    f'<text x="{f1(x + w / 2)}" y="{f1(y + h * .5 - tn * .18)}" font-size="{f1(tp)}" text-anchor="middle" fill="#5D6B7E" {FONTE}>Concorrente</text>'
                    f'<text x="{f1(x + w / 2)}" y="{f1(y + h * .5 + tn * .72)}" font-size="{f1(tn)}" font-weight="600" text-anchor="middle" fill="#5D6B7E" {FONTE}>{i["nome"]}</text>')
        elif i.get("lado"):
            lw = min(i["w"], i["h"]) * k * e * .42
            out += (f'<rect x="{f1(x)}" y="{f1(y)}" width="{f1(lw)}" height="{f1(h)}" fill="{LADO.get(i["sku"], "#8894A5")}" stroke="#00000022" stroke-width=".8"/>'
                    f'<rect x="{f1(x + lw * .34)}" y="{f1(y + h * .12)}" width="{f1(lw * .32)}" height="{f1(h * .76)}" rx="1.5" fill="#fff" opacity=".38"/>')
        else:
            img = f'<image href="{DIR}{i["sku"]}.webp" x="0" y="0" width="{f1(w)}" height="{f1(h)}" preserveAspectRatio="none"/>'
            a = i.get("ang", 0)
            if a == 90: tr = f"translate({f1(x + h)} {f1(base - w * (p + 1))}) rotate(90)"
            elif a == -90: tr = f"translate({f1(x)} {f1(base - w * p)}) rotate(-90)"
            elif a: tr = f"translate({f1(x)} {f1(y)}) rotate({a} {f1(w if a > 0 else 0)} {f1(h)})"
            else: tr = f"translate({f1(x)} {f1(y)})"
            out += f'<g transform="{tr}">{img}</g>'
    return out


def prateleira(x, y, w, itens, e, k=1.0, tag=True, trilho=3.2, folga=.5, grupo=3.0, categoria=6.0, justifica=True, sombra=True, vao=None):
    """x, y (tampo) e w em cm; e = px por cm; k = aumento do produto. Devolve (svg, posições em px de cada item)"""
    its = [item(t) for t in itens.split()] if isinstance(itens, str) else itens
    nat = 0; gaps = []
    for a, b in zip(its, its[1:]):
        sep = "//" if "//" in (a["tipo"], b["tipo"]) else "|" if "|" in (a["tipo"], b["tipo"]) else ""
        gaps.append({"//": categoria / 2, "|": grupo / 2, "": folga}[sep])
    for i in its: nat += larg(i, k) + (folga * (i["n"] - 1) if i.get("n") else 0)
    nat += sum(gaps); util = w - 3; sobra = util - nat
    if sobra < -.6: print(f"  aviso: prateleira estourou {-sobra:.1f} cm: {itens}")
    ngs = sum(1 for g in gaps if g > folga)
    ex = min(sobra / ngs, 9) if justifica and ngs and sobra > 0 else 0
    cx = x + 1.5 + (sobra - ex * ngs) / 2
    s = ""; pos = []; tags = ""
    for j, i in enumerate(its):
        if i["tipo"] not in ("|", "//"):
            li = larg(i, k) / i["n"]; x0 = cx
            for c in range(i["n"]):
                if i["tipo"] != "vazio":
                    if sombra: s += f'<rect x="{f1((cx + .4) * e)}" y="{f1(y * e - 1.2)}" width="{f1(li * e)}" height="2.4" fill="#072047" opacity=".22"/>'
                    s += produto(i, cx * e, y * e, k, e)
                cx += li + (folga if c < i["n"] - 1 else 0)
            alt = (i["h"] if i.get("ang") not in (90, -90) else i["w"]) * k * i["pilha"] if i["tipo"] != "vazio" else (vao or 12)
            pos.append(dict(x=x0 * e, w=(cx - x0) * e, y=(y - alt) * e, h=alt * e, i=i))
        if j < len(gaps): cx += gaps[j] + (ex if gaps[j] > folga else 0)
    tr = (f'<rect x="{f1(x * e)}" y="{f1(y * e)}" width="{f1(w * e)}" height="{f1(trilho * e)}" fill="#F7F9FB" stroke="#C3CDD8" stroke-width="1"/>'
          f'<rect x="{f1(x * e)}" y="{f1(y * e)}" width="{f1(w * e)}" height="{f1(max(1.5, trilho * e * .16))}" fill="#DDE4EB"/>')
    if tag:
        tw, th = trilho * 2.1 * e, trilho * .74 * e; ult = -1e9
        for p in pos:
            if tag == "parcial" and (p["i"]["tipo"] == "vazio" or p["i"].get("ang")): continue
            c = p["x"] + p["w"] / 2
            if c - tw / 2 < ult + 2: continue
            ult = c + tw / 2
            tags += (f'<rect x="{f1(c - tw / 2)}" y="{f1((y + trilho * .2) * e)}" width="{f1(tw)}" height="{f1(th)}" rx="1.5" fill="#FFE07A"/>'
                     f'<text x="{f1(c)}" y="{f1((y + trilho * .2) * e + th * .76)}" font-size="{f1(th * .76)}" font-weight="600" text-anchor="middle" fill="{NAVY}" {FONTE}>R$</text>')
    return s + tr + tags, pos


def movel(x, y, w, h, e, pe=8, topo=4, fundo="#E9EEF3"):
    """painel de fundo, montantes e base da gôndola (cm)"""
    X, Y, W, H = x * e, y * e, w * e, h * e; m = 1.6 * e
    return (f'<rect x="{f1(X)}" y="{f1(Y)}" width="{f1(W)}" height="{f1(H)}" fill="{fundo}"/>'
            f'<rect x="{f1(X - m)}" y="{f1(Y)}" width="{f1(m)}" height="{f1(H)}" fill="#CBD4DD"/><rect x="{f1(X + W)}" y="{f1(Y)}" width="{f1(m)}" height="{f1(H)}" fill="#CBD4DD"/>'
            + (f'<rect x="{f1(X - m)}" y="{f1(Y + H - pe * e)}" width="{f1(W + 2 * m)}" height="{f1(pe * e)}" fill="#DDE4EB"/>' if pe else "")
            + (f'<rect x="{f1(X - m)}" y="{f1(Y)}" width="{f1(W + 2 * m)}" height="{f1(topo * e)}" fill="{NAVY}"/>' if topo else ""))


def pino(x, y, n, cor=NAVY, r=17):
    return (f'<g class="gd-pino"><circle cx="{f1(x)}" cy="{f1(y)}" r="{r}" fill="{cor}" stroke="#fff" stroke-width="3"/>'
            f'<text x="{f1(x)}" y="{f1(y + r * .36)}" font-size="{f1(r * 1.02)}" font-weight="600" text-anchor="middle" fill="#fff" {FONTE}>{n}</text></g>')


def svg(w, h, corpo, rotulo, cls=""):
    return f'<svg class="gd {cls}" viewBox="0 0 {f1(w)} {f1(h)}" role="img" aria-label="{rotulo}">{corpo}</svg>'
