#!/usr/bin/env python3
"""Imagens das 19 peças de MPDV do capítulo 5, todas sem fundo, em assets/img/mp/*.webp.

Reais (fotos enviadas pela Ourofino em 08/12): wobbler, faixa, gargaleira, cubo, cartaz, totem, folheto no porta-folhetos.
Ilustradas, sempre com embalagem e arte reais: stopper, etiqueta, displays, clip strip, banner, móbile, adesivos, catálogo, orelha de monitor, triedro.
Uso: CHR=<chrome-headless-shell> python3 tools/v6/mpdv_pecas.py [peça ...]
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gondola as G

R = G.R; REF = "/Volumes/hd caique becker/Mac Caique/Downloads/ourofino-referencia/cliente-2026-12-08/mpdv-pecas/"
OUT = os.path.join(R, "assets/img/mp"); TMP = os.environ.get("TMP_MP", os.path.join(__import__("tempfile").gettempdir(), "mpdv-pecas")); os.makedirs(TMP, exist_ok=True); os.makedirs(OUT, exist_ok=True)
NODE = "/Volumes/hd caique becker/Mac Caique/Projetos/ariuno-site/node_modules/playwright-core"


def recorta(arq, limiar=246):
    im = Image.open(arq).convert("RGB"); a = np.asarray(im).astype(int)
    br = (a.min(2) >= limiar) & ((a.max(2) - a.min(2)) < 10); lab, _ = ndi.label(br)
    borda = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    ob = ndi.binary_opening(~np.isin(lab, list(borda)), iterations=2); l2, n = ndi.label(ob)
    tam = ndi.sum(ob, l2, range(1, n + 1)); ob = ndi.binary_fill_holes(np.isin(l2, [k + 1 for k, t in enumerate(tam) if t > 2000]))
    ob = ndi.binary_erosion(ob, iterations=1)
    al = Image.fromarray((ob * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(.8)); im.putalpha(al)
    return im.crop(al.point(lambda v: 255 if v > 10 else 0).getbbox())


def salva(nome, im, lado=760):
    im.thumbnail((lado, lado), Image.LANCZOS); im.save(os.path.join(OUT, nome + ".webp"), quality=88, method=5); print("  ", nome, im.size)


def reais(quais):
    for nome, arq in dict(wobbler="ref-wobbler-wellpet", faixa="ref-regua-bris", cubo="ref-cubo", cartaz="ref-cartaz-topdog", totem="ref-totem").items():
        if quais and nome not in quais: continue
        im = recorta(REF + arq + ".png")
        salva(nome, im, 1000 if nome == "faixa" else 760)
    if not quais or "gargaleira" in quais:
        im = recorta(REF + "ref-gargaleira.png"); a = np.array(im); h, w = a.shape[:2]   # reabre o furo do gargalo
        furo = (a[..., :3].min(2) > 244); lab, _ = ndi.label(furo); k = lab[int(h * .18), w // 2]
        if k: a[..., 3] = np.where(ndi.binary_dilation(lab == k, iterations=1), 0, a[..., 3])
        salva("gargaleira", Image.fromarray(a))
    if not quais or "folheto" in quais:   # folhetos reais dentro do porta-folhetos real
        d = recorta(REF + "ref-display-roxo.png"); f = recorta(REF + "ref-folheto-wellpet.png"); W, H = d.size
        f.thumbnail((int(W * .80), H)); boca = int(H * .455); C = Image.new("RGBA", (W, H + 60), (0, 0, 0, 0)); C.alpha_composite(d, (0, 60))
        F = Image.new("RGBA", C.size, (0, 0, 0, 0)); F.alpha_composite(f, ((W - f.width) // 2, 0)); m = np.array(F); m[60 + boca:, :, 3] = 0
        C.alpha_composite(Image.fromarray(m)); salva("folheto", C.crop(C.getbbox()))


U = lambda p: "file://" + os.path.join(R, p).replace(" ", "%20")
LOGO_N, LOGO_B = U("assets/marca/logo-negativo.svg"), U("assets/marca/ourofino_negativo_branco_semslogan.png")   # o todo branco vai sobre verde e azul
ARTE = "file://" + REF.replace(" ", "%20") + "peca-folheto-wellpet.png"
fr = lambda s: U(f"assets/img/fr/{s}.webp")


def prat(itens, w, h, e, k=1.0, **kw):
    s, _ = G.prateleira(0, h, w, itens, e, k, **kw)
    return s.replace('href="assets/', f'href="{U("assets/")}')


def pecas():
    P = {}
    P["stopper"] = (f'<svg style="position:absolute;left:40px;top:150px" width="620" height="420" viewBox="0 0 620 420">{prat("wellpet-a wellpet-d wellpet-c wellpet-b wellpet-e", 38, 22, 16.3, 1.09, tag=False, trilho=2.6)}</svg>'
                    f'<div style="position:absolute;left:478px;top:196px;width:210px;height:330px;transform:perspective(900px) rotateY(48deg);transform-origin:0 50%;background:url({ARTE}) 50% 0/100% auto #C23D8C;border-radius:0 26px 26px 0;box-shadow:0 0 0 3px #fff inset"></div>'
                    f'<div style="position:absolute;left:470px;top:190px;width:10px;height:370px;background:#C3CDD8;border-radius:3px"></div>')
    P["etiqueta"] = (f'<svg style="position:absolute;left:30px;top:120px" width="640" height="440" viewBox="0 0 640 440">{prat("topdog-a^2 topdog-b^2 topdog-c^2", 46, 21.5, 13.9, 1.12, trilho=5.6)}</svg>')
    W, H, e = 46, 140, 4.6; s = G.movel(2, 24, W, H - 24, e, pe=7, topo=0, fundo="#12305F").replace("#CBD4DD", "#0B2650").replace("#DDE4EB", "#0B2650")
    for y, it in [(50, "wellpet-a wellpet-d wellpet-c wellpet-b wellpet-e"), (75, "banni banni3-a banni3-b"), (100, "topdog-a^2 topdog-b^2 topdog-c^2"), (125, "plenipil-snacks uree longil seren-snacks")]:
        s += G.prateleira(2, y, W, it, e, {"topdog-a^2 topdog-b^2 topdog-c^2": 1.08, "wellpet-a wellpet-d wellpet-c wellpet-b wellpet-e": 1.33, "banni banni3-a banni3-b": 1.3}.get(it, 1.36), tag=False, trilho=2.4, justifica=False)[0]
    s = s.replace('href="assets/', f'href="{U("assets/")}')
    P["display-chao"] = (f'<svg style="position:absolute;left:232px;top:16px" width="236" height="662" viewBox="0 0 230 645">{s}</svg>'
                         f'<div style="position:absolute;left:234px;top:16px;width:227px;height:104px;border-radius:0 34px 0 0;background:#10AD31;display:grid;place-items:center"><img src="{LOGO_B}" style="width:150px"></div>')
    P["display-balcao"] = (f'<div style="position:absolute;left:70px;top:150px;width:560px;height:330px;border-radius:0 60px 0 0;background:#007CC1"></div><img src="{LOGO_B}" style="position:absolute;left:230px;top:172px;width:240px">'
                           + "".join(f'<img src="{fr("wellpet-" + c)}" style="position:absolute;left:{98 + j * 102}px;top:262px;width:96px">' for j, c in enumerate("adcbe"))
                           + '<div style="position:absolute;left:58px;top:440px;width:584px;height:92px;background:#072047;border-radius:4px 4px 10px 10px"></div>'
                             '<div style="position:absolute;left:58px;top:440px;width:584px;height:10px;background:#16407F;border-radius:4px"></div>'
                             f'<img src="{LOGO_N}" style="position:absolute;left:260px;top:472px;width:180px">')
    P["clipstrip"] = ('<div style="position:absolute;left:318px;top:10px;width:64px;height:680px;border-radius:14px;background:linear-gradient(90deg,#DCE6EF,#F7FAFC 45%,#D3DFE9);box-shadow:0 0 0 2px #B9C6D3 inset"></div>'
                      '<div style="position:absolute;left:337px;top:22px;width:26px;height:26px;border-radius:50%;background:#fff;box-shadow:0 0 0 2px #B9C6D3"></div>'
                      + "".join(f'<img src="{fr(s)}" style="position:absolute;left:{350 - 84}px;top:{66 + j * 206}px;width:168px"><div style="position:absolute;left:343px;top:{66 + j * 206 + 14}px;width:14px;height:20px;border-radius:7px;background:#8796A8"></div>'
                                for j, s in enumerate(["banni", "banni3-a", "banni3-b"])))
    P["banner"] = (f'<div style="position:absolute;left:218px;top:14px;width:264px;height:12px;background:#9AA7B6;border-radius:6px"></div><div style="position:absolute;left:222px;top:22px;width:256px;height:553px;background:url({ARTE}) 50% 0/100% 100%"></div>'
                   '<div style="position:absolute;left:200px;top:572px;width:300px;height:34px;border-radius:8px 8px 4px 4px;background:linear-gradient(#C9D2DC,#8C99A8)"></div>'
                   '<div style="position:absolute;left:232px;top:606px;width:44px;height:14px;background:#6C7987;border-radius:0 0 6px 6px"></div><div style="position:absolute;left:424px;top:606px;width:44px;height:14px;background:#6C7987;border-radius:0 0 6px 6px"></div>')
    disco = lambda x, y, d, conteudo, cor: f'<div style="position:absolute;left:{x}px;top:{y}px;width:{d}px;height:{d}px;border-radius:50%;overflow:hidden;background:{cor};display:grid;place-items:center;box-shadow:0 0 0 5px #fff inset">{conteudo}</div>'
    P["mobile"] = ('<div style="position:absolute;left:90px;top:26px;width:520px;height:12px;border-radius:6px;background:#9AA7B6"></div>'
                   + "".join(f'<div style="position:absolute;left:{x}px;top:38px;width:3px;height:{h}px;background:#9AA7B6"></div>' for x, h in ((178, 130), (350, 290), (522, 130)))
                   + disco(80, 160, 200, f'<img src="{LOGO_B}" style="width:140px">', "#10AD31") + disco(424, 160, 200, f'<img src="{LOGO_B}" style="width:140px">', "#007CC1")
                   + f'<div style="position:absolute;left:206px;top:314px;width:290px;height:284px;background:url({U("assets/img/mp/wobbler.webp")}) 50% 100%/100% auto"></div>')
    piso = "".join(f'<div style="position:absolute;left:0;top:{k * 140}px;width:840px;height:2px;background:#C6D0DB"></div><div style="position:absolute;top:0;left:{k * 140}px;height:840px;width:2px;background:#C6D0DB"></div>' for k in range(7))
    P["adesivo-chao"] = (f'<div style="position:absolute;left:-70px;top:-60px;width:840px;height:840px;transform:perspective(1100px) rotateX(50deg);background:#E6ECF2;border-radius:40px">{piso}'
                         '<div style="position:absolute;left:110px;top:110px;width:620px;height:620px;border-radius:50%;background:#10AD31;box-shadow:0 0 0 14px #fff inset;display:grid;place-items:center;text-align:center;color:#fff;font:600 74px/1.1 Poppins,sans-serif">'
                         f'<div><svg viewBox="0 0 64 64" width="190" fill="#fff"><ellipse cx="32" cy="43" rx="14" ry="11"/><ellipse cx="13" cy="30" rx="6" ry="8"/><ellipse cx="25" cy="18" rx="6" ry="8.5"/><ellipse cx="39" cy="18" rx="6" ry="8.5"/><ellipse cx="51" cy="30" rx="6" ry="8"/></svg><br>Farmácia<br><img src="{LOGO_B}" style="width:300px;margin-top:26px"></div></div></div>')
    P["adesivo-vitrine"] = ('<div style="position:absolute;left:90px;top:30px;width:520px;height:640px;background:#072047;border-radius:10px"></div>'
                            + "".join(f'<div style="position:absolute;left:{x}px;top:52px;width:238px;height:596px;background:linear-gradient(115deg,#DDF1F8 0 34%,#F3FBFD 34% 46%,#DDF1F8 46% 62%,#EAF7FB 62% 68%,#DDF1F8 68%)"></div>' for x in (112, 350))
                            + '<div style="position:absolute;left:330px;top:300px;width:8px;height:96px;background:#8C99A8;border-radius:4px"></div><div style="position:absolute;left:362px;top:300px;width:8px;height:96px;background:#8C99A8;border-radius:4px"></div>'
                            + f'<div style="position:absolute;left:392px;top:96px;width:156px;height:337px;background:url({ARTE}) 50% 0/100% 100%;border-radius:0 24px 24px 24px"></div>'
                            + f'<div style="position:absolute;left:138px;top:150px;width:184px;height:184px;border-radius:50%;background:#10AD31;display:grid;place-items:center"><img src="{LOGO_B}" style="width:134px"></div>')
    P["catalogo"] = ('<div style="position:absolute;left:150px;top:70px;width:400px;height:560px;background:#C9D2DC;border-radius:4px 12px 12px 4px;transform:rotate(3deg) translate(12px,8px)"></div>'
                     '<div style="position:absolute;left:150px;top:70px;width:400px;height:560px;background:#F3F5F8;border-radius:4px 12px 12px 4px;transform:rotate(1.5deg) translate(6px,4px)"></div>'
                     f'<div style="position:absolute;left:150px;top:70px;width:400px;height:560px;background:#072047;border-radius:4px 12px 12px 4px;overflow:hidden"><div style="position:absolute;left:0;top:0;width:16px;height:560px;background:#ffffff1f"></div>'
                     f'<img src="{LOGO_N}" style="position:absolute;left:52px;top:56px;width:220px"><div style="position:absolute;left:52px;top:118px;color:#fff;font:400 42px/1.1 Young Serif,serif">Catálogo<br>de produtos</div>'
                     '<div style="position:absolute;left:0;right:0;bottom:0;height:250px;background:#10AD31;border-radius:0 120px 0 0"></div>'
                     f'<img src="{fr("plenipil-snacks")}" style="position:absolute;left:38px;bottom:44px;width:104px"><img src="{fr("wellpet-a")}" style="position:absolute;left:150px;bottom:44px;width:76px"><img src="{fr("banni3-a")}" style="position:absolute;left:236px;bottom:44px;width:128px"></div>')
    P["orelha"] = ('<div style="position:absolute;left:30px;top:120px;width:470px;height:330px;background:#1B2638;border-radius:14px"></div><div style="position:absolute;left:46px;top:136px;width:438px;height:284px;background:#EAF1F7;border-radius:4px"></div>'
                   + "".join(f'<div style="position:absolute;left:66px;top:{158 + k * 38}px;width:{w}px;height:16px;border-radius:8px;background:{c}"></div>' for k, (w, c) in enumerate([(170, "#072047"), (396, "#C8D4E0"), (340, "#C8D4E0"), (396, "#C8D4E0"), (280, "#C8D4E0"), (396, "#C8D4E0"), (140, "#10AD31")]))
                   + '<div style="position:absolute;left:232px;top:450px;width:66px;height:80px;background:#33425A"></div><div style="position:absolute;left:160px;top:526px;width:210px;height:18px;border-radius:9px;background:#33425A"></div>'
                   f'<div style="position:absolute;left:500px;top:104px;width:168px;height:363px;background:url({ARTE}) 50% 0/100% 100%;border-radius:0 26px 26px 0"></div>')
    P["triedro"] = (f'<div style="position:absolute;left:80px;top:60px;width:290px;height:520px;transform:perspective(1500px) rotateY(-38deg);transform-origin:100% 50%;background:url({ARTE}) 50% 0/100% auto #C8452F"></div>'
                    f'<div style="position:absolute;left:370px;top:60px;width:290px;height:520px;transform:perspective(1500px) rotateY(38deg);transform-origin:0 50%;background:#12A333;overflow:hidden"><img src="{LOGO_B}" style="position:absolute;left:48px;top:36px;width:190px">'
                    f'<img src="{fr("topdog-a")}" style="position:absolute;left:36px;top:128px;width:218px"><img src="{fr("topdog-b")}" style="position:absolute;left:36px;top:258px;width:218px"><img src="{fr("topdog-c")}" style="position:absolute;left:36px;top:388px;width:218px"></div>')
    return P


def main():
    quais = sys.argv[1:]; reais(quais)
    P = {k: v for k, v in pecas().items() if not quais or k in quais}
    if not P: return
    h = ('<!doctype html><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Young+Serif&family=Poppins:wght@400;600&display=swap" rel="stylesheet"><style>body{margin:0;background:transparent}.p{position:relative;width:700px;height:700px;overflow:hidden}</style>'
         + "".join(f'<div class="p" id="{k}">{v}</div>' for k, v in P.items()))
    f = os.path.join(TMP, "pecas.html"); open(f, "w", encoding="utf-8").write(h)
    js = (f'const {{chromium}}=require({json.dumps(NODE)});(async()=>{{const b=await chromium.launch({{executablePath:process.env.CHR}});const p=await b.newPage({{viewport:{{width:700,height:700}},deviceScaleFactor:2}});'
          f'await p.goto("file://{f}");await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(1500);for(const k of {json.dumps(list(P))})await p.locator("#"+k).screenshot({{path:"{TMP}/"+k+".png",omitBackground:true}});await b.close()}})()')
    open(os.path.join(TMP, "r.cjs"), "w").write(js); subprocess.run(["node", os.path.join(TMP, "r.cjs")], check=True, env=os.environ)
    for k in P:
        im = Image.open(os.path.join(TMP, k + ".png")); salva(k, im.crop(im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()))


if __name__ == "__main__": main()
