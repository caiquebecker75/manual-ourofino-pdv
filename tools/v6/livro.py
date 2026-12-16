"""Guia Ourofino v6 · diagramação de livro: cada slide tem composição própria.
Texto em conteudo-v6/*.md (um bloco === por slide, com @layout). Rodar da raiz:
    python3 tools/v6/livro.py   ->  index.html
Fotos do ensaio: assets/ia/v6-*.png (geradas por tools/v6/ensaio.py) -> assets/img/v6/*.webp"""
import html, os, re, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(AQUI))
sys.path.insert(0, os.path.join(ROOT, "tools", "deck")); sys.path.insert(0, os.path.join(ROOT, "tools"))
import build_deck as B
import gondola as G
from icones import icone, I as ICONES, CSS as CSS_ICONES

C = os.path.join(ROOT, "conteudo-v6"); IMG = "assets/img/"; V6 = "assets/img/v6/"
esc = lambda s: html.escape(s or "", quote=True)
inl = B.inline

# ------------------------------------------------------------------ fotos do ensaio
def prepara_fotos():
    from PIL import Image
    src = os.path.join(ROOT, "assets/ia"); dst = os.path.join(ROOT, V6); os.makedirs(dst, exist_ok=True)
    for f in sorted(os.listdir(src)):
        if not (f.startswith("v6-") and f.endswith(".png")): continue
        nome = f[:-4]; a = os.path.join(src, f); b = os.path.join(dst, nome + ".webp")
        if os.path.exists(b) and os.path.getmtime(b) > os.path.getmtime(a): continue
        im = Image.open(a).convert("RGB"); w, h = im.size
        alvo = 1800 if w >= h else 1200
        g = im.resize((alvo, round(h * alvo / w)), Image.LANCZOS) if w > alvo or w < alvo else im
        g.save(b, quality=84, method=6)
        im.resize((900, round(h * 900 / w)), Image.LANCZOS).save(os.path.join(dst, nome + "-900.webp"), quality=80, method=6)

def ft(nome, cls="ft", pos="50% 50%", alt="", sizes="100vw"):
    """foto do ensaio v6 ou foto de loja (F-...)"""
    if nome.startswith("F-"):
        return B.img_fig(nome, alt, cls).replace("<img ", f'<img style="object-position:{pos}" ', 1)
    p = os.path.join(ROOT, V6 + nome + ".webp")
    if not os.path.exists(p):
        return f'<span class="{cls} falta" style="object-position:{pos}">foto {esc(nome)}</span>'
    from PIL import Image
    w, h = Image.open(p).size
    return (f'<img class="{cls}" src="{V6}{nome}.webp" srcset="{V6}{nome}-900.webp 900w, {V6}{nome}.webp {w}w" sizes="{sizes}" '
            f'width="{w}" height="{h}" style="object-position:{pos}" alt="{esc(alt)}" loading="lazy" decoding="async">')

def sera(pose, cls="sera"):
    return B.recorte("serafina-" + pose, cls, "Serafina")

# ------------------------------------------------------------------ peças comuns
VERSAO = "21"
ULT = 11   # último capítulo numerado
FIM = 12   # fechamento (fechamento.md)
CAPS = {}

FECHO = {"quiz": (FIM + 1, "Teste final")}   # o teste é o capítulo 13; checklist e considerações são o 12
FECHO_PEN = (FIM, "Checklist e considerações finais")

def rh(n, claro=False, tipo=""):
    m = CAPS.get(n, {}); t = m.get("titulo", "")
    if n == FIM: num, t = FECHO.get(tipo, FECHO_PEN); dir_ = f"{num} · {esc(t)}"
    else: dir_ = f"{n} · {esc(t)}" if 1 <= n <= ULT else esc(t)
    return f'<header class="rh"><span>Guia de execução no PDV</span><span>{dir_}</span></header>'

def folio():
    return '<footer class="fo"><b data-pagina></b></footer>'

def h2(t, cls="h2"):
    return f'<h2 class="{cls}">{inl(t)}</h2>' if t else ""

def kick(t, cls="kick"):
    """pré-título manuscrito: a Ourofino pediu para tirar de todas as páginas (reunião de 04/12)"""
    return ""

def txt(corpo, cls="txt"):
    return f'<div class="{cls}">{B.md(corpo)}</div>'

def pilula(texto, cls=""):
    """Pílula de Trade (11/12): a caixa azul sai do meio da pílula, que fica grande e para fora da caixa; é a única forma de dica do guia"""
    return (f'<aside class="pt {cls}"><img class="pt-img" src="assets/marca/pilula-icone.webp" alt="" width="360" height="362">'
            f'<div class="pt-cx"><b>Pílula de Trade</b><p>{inl(texto)}</p></div></aside>')

def nota_sf(mk, cls=""):
    """qualquer dica da página (dica, lembre-se, na prática) vira Pílula de Trade"""
    t = next((mk[k][0] for k in ("dica", "lembre", "na-pratica") if mk.get(k)), "")
    return pilula(t, cls.replace("sf-nota", "").strip()) if t else ""

def lembre(mk, cls=""):
    return nota_sf(mk, "pt-in " + cls)

def fonte(mk, cls="nf"):
    return f'<p class="{cls}"><sup>1</sup> Fonte: {inl(mk["fonte"][0])}</p>' if mk.get("fonte") else ""

def pratica(mk, cls=""):
    return nota_sf(mk, "pt-in " + cls)

def legenda(mk, n, k, cls="leg"):
    return f'<p class="{cls}"><b>Fig. {n}.{k}</b> {inl(mk["legenda"][0])}</p>' if mk.get("legenda") else ""

def itens(corpo):
    out = []
    for l in corpo:
        l = re.sub(r"^\d+\.\s*", "", l.strip())
        if not l: continue
        mm = re.match(r"\*\*(.+?)\*\*\s*·\s*(.*)", l)
        if mm: out.append((mm.group(1), mm.group(2)))
    return out

def mais_menos(corpo):
    bons = [l.strip()[1:].strip() for l in corpo if l.strip().startswith("+")]
    maus = [l.strip()[1:].strip() for l in corpo if l.strip().startswith("-")]
    return bons, maus

def ics(mk):
    return [x.split()[0] for x in mk.get("icone", [])]

def ic(nome, cls="ic-s"):
    if nome == "pilula":   # selo da Pílula de Trade no lugar de um ícone desenhado
        return f'<span class="{cls} ic-img"><img src="assets/marca/pilula-icone.webp" alt="" width="360" height="362"></span>'
    return f'<span class="{cls}">{icone(nome)}</span>' if nome in ICONES else ""

def validar(notas):
    return B.validar_html(notas)

def pagina(x, cls, inner, tema="papel", sem_rh=False):
    n = x["n"]; nome = "%d. %s" % FECHO_PEN if n == FIM else B.cap_nome(CAPS[n])
    return (f'<section class="slide lv {cls} t-{tema}" id="{x["sid"]}" data-cap="{n:02d}" data-cap-nome="{esc(nome)}">'
            f'{"" if sem_rh else rh(n)}{inner}{folio()}{validar(x["notas"])}</section>')

# ------------------------------------------------------------------ capas
CAPAS = {
    # painel largo com o texto; foto do outro lado, com o bicho no canto. Ordem de capítulos de 11/12: cada foto seguiu o seu capítulo
    1: dict(foto="v6-c02", pos="100% 50%", painel="dir", tema="papel"),
    2: dict(foto="v6-c01", pos="6% 50%", painel="dir", tema="navy"),
    3: dict(foto="v6-c07", pos="84% 50%", painel="esq", tema="navy"),
    4: dict(foto="v6-cao-passeio", pos="50% 30%", painel="dir", tema="azul"),   # capítulo novo, pedido em 14/12
    5: dict(foto="v6-c04", pos="96% 50%", painel="dir", tema="papel"),
    6: dict(foto="v6-c06", pos="96% 70%", painel="dir", tema="papel"),
    7: dict(foto="v6-c05", pos="94% 50%", painel="esq", tema="verde"),
    8: dict(foto="v6-c-portfolio", pos="90% 50%", painel="esq", tema="azul"),
    9: dict(foto="v6-c08", pos="76% 50%", painel="dir", tema="papel"),
    10: dict(foto="v6-c03b", pos="50% 50%", painel="esq", tema="navy"),
    11: dict(foto="v6-c09", pos="88% 50%", painel="dir", tema="navy"),
}

def capa_cap(m, toc=()):
    """abertura de capítulo: painel largo com número, título, uma ou duas linhas e o que tem no capítulo; foto do outro lado"""
    n = m["n"]; c = CAPAS[n]
    itens = "".join(f'<li><a href="#{sid}"><span class="cv-it">{inl(t)}</span><i class="sm-dots"></i><span class="sm-p">{{{{PG:{sid}}}}}</span></a></li>' for sid, t in toc)
    tempo = f'<span class="cv-tempo">{esc(m["tempo"])} de leitura</span>' if m.get("tempo") else ""
    abre = f'<p class="cv-abre">{inl(m["abertura"])}</p>' if m.get("abertura") else ""
    painel = (f'<div class="cv-p z"><div class="cv-top"><span class="cv-num">{n:02d}</span><span class="cv-rot">Capítulo {n}</span></div>'
              f'<div class="cv-intro"><h2 class="cv-tit">{inl(m["titulo"])}</h2>{abre}</div>'
              f'<nav class="cv-toc" aria-label="Neste capítulo"><div class="cv-toc-cab"><b>Neste capítulo</b>{tempo}</div><ol>{itens}</ol></nav></div>')
    longo = " cv-longo" if len(toc) > 5 else ""
    return (f'<section class="slide lv capa cv cap-{n:02d} cv-{c["painel"]} cv-t-{c["tema"]}{longo}" id="cap{n:02d}" data-cap="{n:02d}" '
            f'data-cap-nome="{esc(B.cap_nome(m))}"><figure class="cv-f z zf">{ft(c["foto"], "ft", c["pos"], m["titulo"])}</figure>{painel}</section>')

def pre_capa():
    """pré-capa: só o nome do guia, centralizado, logo grande; os animais da marca só no rodapé (pedidos de 04/12)"""
    return (f'<section class="slide lv pre-capa" id="inicio" data-cap="00" data-cap-nome="Guia de execução no PDV" style="--fundo:#0B1F45">'
            f'{B.animais_geo("geo pc0-rod z", "animais-rodape")}'
            f'<div class="pc0-t z"><img class="pc0-logo" src="assets/marca/logo-negativo.svg" alt="Ourofino Saúde Animal" width="963" height="164">'
            f'<span class="pc0-fio" aria-hidden="true"></span><h1>Guia de Execução no<br>Ponto de Venda</h1></div></section>')

def capa_guia():
    """capa como estava na v10 (o Caique pediu para não mexer nesta página)"""
    return (f'<section class="slide lv capa-guia" id="capa" data-cap="00" data-cap-nome="Guia de execução no PDV" style="--fundo:#0B1F45">'
            f'<div class="cg-f z zf">{ft("v6-capa", "ft", "70% 50%", "Golden retriever e gato branco")}</div>'
            f'<div class="cg-t z"><img class="cg-logo" src="assets/marca/logo-negativo.svg" alt="Ourofino Saúde Animal" width="320" height="54">'
            f'<h1>Guia de execução no ponto de venda</h1>'
            f'<p>Da preparação da visita ao PDV ideal.</p>'
            f'<div class="cg-bts"><a class="bt" href="#cap00">Começar {icone("seta")}</a><a class="bt claro" href="#sumario">Sumário</a>'
            f'<button type="button" class="bt claro" data-pdf>Baixar PDF</button></div>'
            f'<span class="cg-ver">Versão {VERSAO} · dezembro de 2026 · em validação com a Ourofino</span></div></section>')

def prefacio(m):
    """capa da abertura: o nome da Serafina gigante, ela na frente das letras"""
    return (f'<section class="slide lv prefacio t-navy" id="cap00" data-cap="00" data-cap-nome="{esc(B.cap_nome(m))}">'
            f'{B.animais_geo("geo pf-geo z")}<span class="pf-nome z" aria-hidden="true">Serafina</span>'
            f'<div class="pf-sera z">{sera("acena", "pf-img")}</div>'
            f'<span class="pf-kick z">prazer,</span>'
            f'<div class="pf-t z"><span class="pf-cap">00 · Abertura</span><p>{inl(m.get("abertura", ""))}</p></div></section>')

def sumario():
    def item(n, d, t):
        return (f'<li><a href="#{d}"><span class="sm-n">{n}</span><span class="sm-t">{inl(t)}</span>'
                f'<i class="sm-dots"></i><span class="sm-p">{{{{PG:{d}}}}}</span></a></li>')
    f = f"cap{FIM:02d}"
    its = [item(n, f"cap{n:02d}", CAPS[n]["titulo"]) for n in range(1, ULT + 1)]
    its += [item(ULT + 1 + i, d, t) for i, (d, t) in enumerate([(f, "Checklist e considerações finais"), (f + "-3", "Teste final")])]
    x = dict(n=0, sid="sumario", notas=[])
    inner = (f'<div class="sm-f z zf">{ft("v6-sumario", "ft", "50% 60%", "Border collie olhando para cima")}</div>'
             f'<div class="sm-q z"><h2 class="h2 sm-h">Sumário</h2><ol class="sm-l sm-13">{"".join(its)}</ol></div>')
    return pagina(x, "L-sumario", inner, sem_rh=True)

# ------------------------------------------------------------------ layouts dos slides
def L_carta(x):
    mk, corpo = x["mk"], x["corpo"]
    inner = (f'<span class="ca-aspas z" aria-hidden="true">“</span>'
             f'<div class="ca-q z">{kick("uma carta antes de começar")}{h2(x["titulo"])}<div class="txt col2 capitular">{B.md(corpo)}</div>'
             f'<p class="ca-ass">Serafina<small>promotora da Ourofino Pet há oito anos</small></p></div>'
             f'<figure class="ca-ret z"><div class="ca-folha">{sera("explica", "ca-img")}</div></figure>')
    return pagina(x, "L-carta", inner)

def L_legenda(x):
    it = itens(x["corpo"]); I = ics(x["mk"])
    lis = "".join(f'<li>{ic(I[i] if i < len(I) else "", "lg-ic")}<b>{inl(t)}</b><p>{inl(d)}</p></li>' for i, (t, d) in enumerate(it))
    inner = (f'<div class="lg-lado z">{kick("antes da primeira página")}{h2(x["titulo"])}'
             f'<p class="lead">Seis dicas para aproveitar melhor o guia: no celular, no treinamento ou no papel.</p>'
             f'{ft("v6-acessar-gato", "ft lg-pet", "50% 100%", "Gato laranja e branco deitado")}</div><ul class="lg-l z">{lis}</ul>')
    return pagina(x, "L-legenda", inner, "papel")

def L_lista_foto(x):
    mk = x["mk"]; it = itens(x["corpo"])
    lis = "".join(f'<li><span class="lf-n">{i + 1}</span><p><b>{inl(t)}.</b> {inl(d)}</p></li>' for i, (t, d) in enumerate(it))
    inner = (f'<figure class="lf-f z zf">{ft(mk["foto"][0], "ft", "50% 50%", "Kit da visita")}{legenda(mk, x["n"], x["k"], "leg sobre")}</figure>'
             f'<div class="lf-q z">{kick("antes de sair")}{h2(x["titulo"])}<ol class="lf-l">{lis}</ol></div>{nota_sf(mk, "sf-nota lf-sf z")}')
    return pagina(x, "L-lista-foto", inner)

def L_trilha(x):
    """os oito passos como tabuleiro de jogo: caminho largo, casas coloridas, início e chegada"""
    it = itens(x["corpo"]); I = ics(x["mk"])
    cols = [150, 500, 850, 1200]
    pos = [(cols[i], 0) for i in range(4)] + [(cols[3 - i], 1) for i in range(4)]
    cores = ["verde", "azul", "ciano", "navy"] * 2
    passos = ""
    for i, (t, d) in enumerate(it):
        xx, row = pos[i]
        passos += (f'<li class="tb-casa r{row} c-{cores[i]}" style="left:{xx}px;--i:{i}"><span class="tb-bola">{ic(I[i] if i < len(I) else "", "tb-ic")}<span class="tb-n">{i + 1}</span></span>'
                   f'<b>{inl(t)}</b><p>{inl(d)}</p></li>')
    # script oficial de 7 passos (08/12): a oitava casa vira o quadro das oportunidades extras e o caminho termina no check-out
    extras = [[q.strip() for q in e.split("|")] for e in x["mk"].get("extra", [])]
    fim = pos[len(it) - 1][0] + 48 if extras else 96
    caminho = f"M96 330 H1300 A155 155 0 0 1 1300 640 H{fim}"
    svg = (f'<svg class="tb-svg z" viewBox="0 0 1600 900" aria-hidden="true">'
           f'<path class="tb-rua" d="{caminho}" fill="none" stroke="#E2F4F8" stroke-width="64" stroke-linecap="round"/>'
           f'<path class="tb-tra" d="{caminho}" fill="none" stroke="#fff" stroke-width="5" stroke-dasharray="18 22" stroke-linecap="round"/></svg>')
    inicio = '<span class="tb-ini z"><i></i>entrada<br>da loja</span>' + ("" if extras else '<span class="tb-fim z"><i></i>até a<br>próxima visita</span>')
    quadro = ""
    if extras:
        lis = "".join(f'<li>{ic(e[0], "tb-xic")}<div><b>{inl(e[1])}</b><p>{inl(e[2]) if len(e) > 2 else ""}</p></div></li>' for e in extras)
        quadro = f'<aside class="tb-extra z"><p class="tb-xt">Oportunidades extras</p><ul>{lis}</ul></aside>'
    inner = f'{svg}{inicio}<div class="tr-cab z">{kick("na loja")}{h2(x["titulo"])}</div><ol class="tb-l z">{passos}</ol>{quadro}'
    return pagina(x, "L-trilha L-tabuleiro", inner, "papel")

def balcao_vidro_svg():
    """balcão de vidro de farmácia pet, com produtos nas prateleiras (pedido da Ourofino em 04/12)"""
    cores = ["#10AD31", "#007CC1", "#20D5F2", "#FFFFFF", "#10AD31", "#072047", "#20D5F2", "#007CC1"]
    def fila(y, hs, x0=22):
        out = ""; xx = x0
        for k, hh in enumerate(hs):
            c = cores[(k + y) % len(cores)]; w = 30 + (k % 3) * 6
            out += f'<rect x="{xx}" y="{y - hh}" width="{w}" height="{hh}" rx="2" fill="{c}"/>'
            out += f'<rect x="{xx + 5}" y="{y - hh + 8}" width="{w - 10}" height="5" rx="1" fill="{"#10AD31" if c == "#FFFFFF" else "#FFFFFF"}" opacity=".8"/>'
            xx += w + 6
            if xx > 290: break
        return out
    prods = fila(168, [52, 44, 58, 48, 40, 56, 46, 50]) + fila(292, [60, 50, 44, 62, 54, 42, 58])
    return (f'<svg class="rt-vidro" viewBox="0 0 320 360" aria-hidden="true">'
            f'<rect x="6" y="18" width="308" height="300" rx="6" fill="#EAF6FA"/>{prods}'
            f'<rect x="6" y="168" width="308" height="6" fill="#C9D1DB"/><rect x="6" y="292" width="308" height="6" fill="#C9D1DB"/>'
            f'<rect x="6" y="18" width="308" height="300" rx="6" fill="#BFE6F2" opacity=".35"/>'
            f'<path d="M40 30 L110 30 L40 140 Z" fill="#fff" opacity=".35"/><path d="M200 190 L250 190 L180 300 L130 300 Z" fill="#fff" opacity=".22"/>'
            f'<rect x="6" y="18" width="308" height="300" rx="6" fill="none" stroke="#fff" stroke-width="7"/>'
            f'<rect x="0" y="6" width="320" height="16" rx="4" fill="#fff" stroke="#D5DAE1" stroke-width="2"/>'
            f'<rect x="4" y="318" width="312" height="42" fill="#072047"/><rect x="4" y="330" width="312" height="8" fill="#10AD31"/></svg>')

def L_roteiro(x):
    """a chegada como conversa em balões, com a cena da promotora cumprimentando o balconista no balcão de vidro"""
    falas = ""; k = 0
    for l in x["corpo"]:
        if ":" not in l: continue
        q, _, f = l.partition(":"); qq = q.strip()
        eu = qq.lower() in ("você", "voce")
        quem = "Você" if eu else qq[:1].upper() + qq[1:]
        falas += (f'<div class="bl{" eu" if eu else ""}" style="--k:{k}"><span class="bl-av" aria-hidden="true"></span>'
                  f'<div class="bl-b"><span class="bl-q">{esc(quem)}</span><p>{inl(f.strip().strip(chr(34)).strip("“”"))}</p></div></div>')
        k += 1
    nota = f'<p class="rt-post z"><b>Lembre-se</b>{inl(x["mk"]["lembre"][0])}</p>' if x["mk"].get("lembre") else ""
    inner = (f'<div class="rt-cena z"><span class="rt-sol"></span>{B.recorte("cena-chegada-sem-fundo", "rt-cimg", "Promotora cumprimenta o balconista")}{balcao_vidro_svg()}<span class="rt-piso"></span></div>'
             f'<div class="rt-cab z">{kick("roteiro da chegada")}{h2(x["titulo"])}</div><div class="rt-chat z">{falas}</div>{nota}')
    return pagina(x, "L-roteiro L-chat", inner)

def L_faixa_foto(x):
    mk = x["mk"]; it = itens(x["corpo"]); I = ics(mk)
    lis = "".join(f'<li><span class="ff-n">{i + 1}</span><b>{inl(t)}</b><p>{inl(d)}</p></li>' for i, (t, d) in enumerate(it))
    q = mk["lembre"][0] if mk.get("lembre") else ""
    inner = (f'<figure class="ff-f z zf">{ft(mk["foto"][0], "ft", "50% 55%", "Promotora fotografando a prateleira")}</figure>'
             f'<div class="ff-cab z">{kick("depois da visita")}{h2(x["titulo"])}</div>'
             f'<blockquote class="ff-cit z">{inl(q)}</blockquote><ol class="ff-l z">{lis}</ol>')
    return pagina(x, "L-faixa-foto", inner, sem_rh=True)

def L_numero(x):
    mk = x["mk"]; dado = mk["dado"][0]; num = re.search(r"\d+(?:,\d+)?\s?%", dado).group(0)
    inner = (f'<div class="nu-n z" aria-hidden="true">{esc(num.replace(" ", ""))}</div>'
             f'<p class="nu-d z">{inl(dado)}<sup>1</sup></p>'
             f'<div class="nu-q z">{kick("por que importa")}{h2(x["titulo"])}{txt(x["corpo"])}</div>{fonte(mk, "nf nu-nf z")}')
    return pagina(x, "L-numero", inner, "navy")

def L_cadeia(x):
    mk = x["mk"]
    nos = [("fabrica", "Ourofino", "fabrica o produto"), ("caminhao", "Distribuidor", "compra, estoca e entrega"),
           ("loja", "Loja", "expõe, orienta e vende"), ("casa", "Tutor", "leva para casa e cuida do pet")]
    setas = [("abastece", ""), ("sell-in", "v"), ("sell-out", "a")]
    h = ""
    for i, (icn, t, s) in enumerate(nos):
        h += f'<li class="cd-no"><span class="cd-ic">{icone(icn)}</span><b>{t}</b><small>{s}</small></li>'
        if i < 3: h += f'<li class="cd-seta {setas[i][1]}" aria-hidden="true"><span>{setas[i][0]}</span></li>'
    inner = (f'<div class="cd-cab z">{kick("o caminho do produto")}{h2(x["titulo"])}</div><div class="cd-txt z">{B.md(x["corpo"])}</div>'
             f'<div class="cd-faixa z"><ol class="cd-l">{h}</ol>{pratica(mk, "np cd-np")}</div>')
    return pagina(x, "L-cadeia", inner)

def L_dicionario(x):
    ents = ""
    for l in x["corpo"]:
        mm = re.match(r"\*\*(.+?)\*\*\s*(?:_(.+?)_)?\s*·\s*(.*)", l.strip())
        if mm: ents += f'<div class="dc-e"><dt><b>{inl(mm.group(1))}</b>{f"<i>{esc(mm.group(2))}</i>" if mm.group(2) else ""}</dt><dd>{inl(mm.group(3))}</dd></div>'
    inner = (f'<span class="dc-aa z" aria-hidden="true">Aa</span><div class="dc-cab z">{kick("pequeno dicionário do trade")}{h2(x["titulo"])}</div>'
             f'<dl class="dc-l z">{ents}</dl>')
    return pagina(x, "L-dicionario", inner)

def L_quatro(x):
    mk = x["mk"]; it = itens(x["corpo"]); I = ics(mk)
    it = [(re.sub(r"^\d+\.\s*", "", t), d) for t, d in it]
    lis = "".join(f'<li><span class="qt-n">{i + 1}</span>{ic(I[i] if i < len(I) else "", "qt-ic")}<b>{inl(t)}</b><p>{inl(d)}</p></li>' for i, (t, d) in enumerate(it))
    inner = (f'<figure class="qt-f z zf">{ft(mk["foto"][0], "ft", "50% 50%", "Mãos alinhando caixas na prateleira")}</figure>'
             f'<div class="qt-cab z">{kick("na gôndola")}{h2(x["titulo"])}{nota_sf(mk, "sf-nota qt-sf")}</div><ol class="qt-l z">{lis}</ol>')
    return pagina(x, "L-quatro", inner, sem_rh=True)

def L_diagrama_dado(x):
    mk = x["mk"]; fid = mk["fig"][0].split()[0]; nn, nt = [s.strip() for s in mk["numero"][0].split("|")]
    inner = (f'<figure class="dd-f z"><div class="dg-caixa">{B.diagrama(fid)}</div></figure>'
             f'<div class="dd-q z">{kick("frente e bloco")}{h2(x["titulo"])}{txt(x["corpo"])}'
             f'<p class="dd-n"><b>+{esc(nn)}</b><span>{esc(nt)}<sup>1</sup></span></p>{fonte(mk)}</div>')
    return pagina(x, "L-diagrama-dado", inner)

def L_alturas(x):
    mk = x["mk"]; fid = mk["fig"][0].split()[0]
    # zona mágica de 1,30 m a 1,70 m: medida do treinamento PRO Trade (PDV Master, junho de 2026)
    faixas = [("alta", "acima de 1,70 m", "vista, mas pede esforço", 140, 230), ("quente", "1,30 m a 1,70 m", "zona mágica, na linha dos olhos", 230, 410),
              ("media", "0,80 m a 1,30 m", "ao alcance da mão", 410, 590), ("baixa", "abaixo de 0,80 m", "é preciso se abaixar", 590, 800)]
    fx = "".join(f'<div class="al-fx {c}" style="top:{a}px;height:{b - a}px"><b>{t}</b><small>{s}</small></div>' for c, t, s, a, b in faixas)
    inner = (f'<div class="al-q z">{kick("as três alturas")}{h2(x["titulo"])}{txt(x["corpo"])}{fonte(mk)}</div>'
             f'<div class="al-regua z" aria-hidden="true">{fx}<span class="al-chao">chão</span></div>'
             f'<figure class="al-f z zf">{ft(fid, "ft", "50% 50%", "Gôndola com a zona mágica")}</figure>')
    return pagina(x, "L-alturas", inner)

def L_comparador_cheio(x):
    mk = x["mk"]; f = [y.split()[0] for y in mk["fig"]]
    inner = (f'<div class="cc-comp z zf">{B.visual_fig(f, x["titulo"])}</div>'
             f'<div class="cc-cx z">{kick("arraste para comparar")}<h3>{inl(x["titulo"])}</h3>{txt(x["corpo"])}{lembre(mk)}</div>')
    return pagina(x, "L-comparador-cheio", inner, sem_rh=True)

def L_catalogo(x):
    its = ""
    for i, l in enumerate([l for l in x["corpo"] if "|" in l]):
        esq, _, d = l.partition("|"); pp = esq.split(); fid = pp[0]; pos = " ".join(pp[1:]) or "50% 50%"
        mm = re.match(r"\s*\*\*(.+?)\*\*\s*·\s*(.*)", d)
        its += (f'<li><div class="ct-img">{ft(fid, "ft", pos, mm.group(1))}</div><div><span class="ct-n">{i + 1}</span>'
                f'<b>{inl(mm.group(1))}</b><p>{inl(mm.group(2))}</p></div></li>')
    inner = (f'<div class="ct-cab z">{kick("materiais de prateleira")}{h2(x["titulo"])}'
             f'<p class="lead ct-lead">Cada peça tem um lugar e uma função. Longe do produto, nenhuma delas funciona.</p></div><ul class="ct-l z">{its}</ul>')
    return pagina(x, "L-catalogo", inner)

def L_filme(x):
    """tira de fotos com legenda embaixo; @inicio N numera a partir de N, @lead põe uma linha ao lado do título"""
    mk = x["mk"]; ini = int(mk["inicio"][0]) if mk.get("inicio") else 7
    linhas = [l for l in x["corpo"] if "|" in l]; n = len(linhas); its = ""; caps = ""
    for i, l in enumerate(linhas):
        esq, _, d = l.partition("|"); pp = esq.split(); fid = pp[0]; pos = " ".join(pp[1:]) or "50% 50%"
        mm = re.match(r"\s*\*\*(.+?)\*\*\s*·\s*(.*)", d)
        if "desenvolvimento" in mk:  # @desenvolvimento: foto ainda em produção, quadro no lugar da arte
            its += (f'<div class="fm-q fm-dev"><span class="fm-n">{i + ini}</span><div class="fm-ph">'
                    f'<span class="fm-ph-k">em desenvolvimento</span><b>{inl(mm.group(1))}</b><small>foto da peça na loja</small></div></div>')
        else:
            its += f'<div class="fm-q"><span class="fm-n">{i + ini}</span>{ft(fid, "ft", pos, mm.group(1))}</div>'
        caps += f'<li><b>{inl(mm.group(1))}</b><p>{inl(mm.group(2))}</p></li>'
    lead = f'<p class="lead fm-lead">{inl(mk["lead"][0])}</p>' if mk.get("lead") else ""
    col = f' style="grid-template-columns:repeat({n},1fr)"' if n != 5 else ""
    inner = (f'<div class="fm-cab z{" fm-cab2" if lead else ""}">{kick("fora da prateleira")}{h2(x["titulo"])}{lead}</div>'
             f'<div class="fm-tira z zf"{col}>{its}</div><ol class="fm-l z"{col}>{caps}</ol>')
    return pagina(x, "L-filme", inner)

def L_erro(x):
    j = " ".join(l.strip() for l in x["corpo"])
    mm = re.match(r"\*\*O que acontece:\*\*(.*?)\*\*Faça assim:\*\*(.*)", j, re.S)
    a, b = mm.group(1).strip(), mm.group(2).strip()
    inner = (f'<div class="er-sera er-sinal z" aria-hidden="true"><span>{icone("alerta")}</span></div>'
             f'<div class="er-q z"><span class="er-k">erro comum</span>{h2(x["titulo"])}'
             f'<div class="er-a"><b>{icone("errado")}O que acontece</b><p>{inl(a)}</p></div>'
             f'<div class="er-b"><b>{icone("certo")}Faça assim</b><p>{inl(b)}</p></div></div>{lembre(x["mk"], "lb er-lb z")}')
    return pagina(x, "L-erro", inner, "n1")

def L_definicoes(x):
    mk = x["mk"]; it = itens(x["corpo"])
    defs = "".join(f'<div class="df-d"><span class="df-g">{"termo do trade"}</span><b>{inl(t)}</b><p>{inl(d)}</p></div>' for t, d in it[:2])
    notas = "".join(f'<div class="df-n"><span class="kick">{esc(t.lower())}</span><p>{inl(d)}</p></div>' for t, d in it[2:])
    inner = (f'<div class="df-cab z">{kick("cruzar")}{h2(x["titulo"])}</div><div class="df-defs z">{defs}</div><div class="df-notas z">{notas}</div>'
             f'<figure class="df-f z zf">{ft(mk["foto"][0], "ft", "50% 50%", "Gato cheirando sacos de areia")}{legenda(mk, x["n"], x["k"], "leg sobre")}</figure>')
    return pagina(x, "L-definicoes", inner, sem_rh=False)

def L_mapa(x):
    mk = x["mk"]; fid = mk["fig"][0].split()[0]
    inner = (f'<div class="mp-q z">{kick("onde cruzar")}{h2(x["titulo"])}{txt(x["corpo"])}{fonte(mk)}</div>'
             f'<figure class="mp-f z"><div class="dg-caixa">{B.diagrama(fid)}</div></figure>')
    return pagina(x, "L-mapa", inner, "n1")

def L_foto_painel(x):
    mk = x["mk"]; fid = mk["fig"][0].split()[0]
    inner = (f'<figure class="fp-f z zf">{ft(fid, "ft", "70% 50%", x["titulo"])}</figure>'
             f'<div class="fp-p z"><span class="er-k">erro comum</span>{h2(x["titulo"])}{txt(x["corpo"])}{lembre(mk)}</div>')
    return pagina(x, "L-foto-painel", inner, sem_rh=True)

def L_comparador_quadro(x):
    mk = x["mk"]; f = [y.split()[0] for y in mk["fig"]]; nn, nt = [s.strip() for s in mk["numero"][0].split("|")]
    inner = (f'<div class="cq-q z">{kick("certo e errado")}{h2(x["titulo"])}{txt(x["corpo"])}'
             f'<p class="dd-n"><b>+{esc(nn)}</b><span>{esc(nt)}<sup>1</sup></span></p>{fonte(mk)}</div>'
             f'<div class="cq-comp z">{B.visual_fig(f, x["titulo"])}</div>')
    return pagina(x, "L-comparador-quadro", inner)

def L_escada(x):
    mk = x["mk"]; it = itens(x["corpo"]); I = ics(mk)
    lis = "".join(f'<li style="--h:{250 + i * 52}px"><span class="es-n">{i + 1}</span>{ic(I[i] if i < len(I) else "", "es-ic")}<b>{inl(t)}</b><p>{inl(d)}</p></li>' for i, (t, d) in enumerate(it))
    inner = f'<div class="es-cab z">{kick("passo a passo")}{h2(x["titulo"])}</div>{nota_sf(mk, "sf-nota es-sf z")}<ol class="es-l z">{lis}</ol>'
    return pagina(x, "L-escada", inner)

def L_etiqueta(x):
    mk = x["mk"]; it = itens(x["corpo"])
    lis = "".join(f'<li><span class="et-n">{i + 1}</span><b>{inl(t)}</b><p>{inl(d)}</p></li>' for i, (t, d) in enumerate(it))
    inner = (f'<figure class="et-f z zf">{ft(mk["foto"][0], "ft", "35% 50%", "Pessoa com cão no balcão do petshop")}</figure>'
             f'<div class="et-q z">{kick("na casa dos outros")}{h2(x["titulo"])}<ol class="et-l">{lis}</ol></div>')
    return pagina(x, "L-etiqueta", inner, sem_rh=True)

def L_citacoes(x):
    mk = x["mk"]; it = itens(x["corpo"]); I = ics(mk)
    cols = ""
    for i, (t, d) in enumerate(it):
        mm = re.match(r'"([^"]+)"\s*(.*)', d)
        q, resto = (mm.group(1), mm.group(2)) if mm else ("", d)
        cols += f'<div class="cz-c"><span class="cz-a" aria-hidden="true">“</span><blockquote>{esc(q)}</blockquote><b>{ic(I[i] if i < len(I) else "", "cz-ic")}{inl(t)}</b><p>{inl(resto)}</p></div>'
    inner = f'<div class="cz-cab z">{kick("o que o lojista diz")}{h2(x["titulo"])}</div>{nota_sf(mk, "sf-nota cz-sf z")}<div class="cz-l z">{cols}</div>'
    return pagina(x, "L-citacoes", inner)

def rotula_tabela(h):
    """põe o nome da coluna em cada célula (data-th), para a tabela virar cartões no celular"""
    ths = [re.sub(r"<.*?>", "", t).strip() for t in re.findall(r"<th[^>]*>(.*?)</th>", h, flags=re.S)]
    def linha(m):
        k = [0]
        def cel(c):
            i = k[0]; k[0] += 1
            return f'<td data-th="{esc(ths[i]) if i < len(ths) else ""}"' if i else '<td class="tf-rot"'
        return re.sub(r"<td", cel, m.group(0))
    return re.sub(r"<tr>.*?</tr>", linha, h, flags=re.S)

def L_tabela_foto(x):
    mk = x["mk"]
    inner = (f'<div class="tf-q z">{kick("quem decide")}{h2(x["titulo"])}<div class="tf-t">{rotula_tabela(B.md(x["corpo"]))}</div>{lembre(mk)}</div>'
             f'<figure class="tf-f z zf">{ft(mk["foto"][0], "ft", "50% 40%", "Veterinária com gato no colo")}{legenda(mk, x["n"], x["k"], "leg sobre")}</figure>')
    return pagina(x, "L-tabela-foto", inner)

def L_sempre_nunca(x):
    bons, maus = mais_menos(x["corpo"])
    lb = lambda L, i: "".join(f'<li>{icone(i)}<span>{inl(y)}</span></li>' for y in L)
    inner = (f'<div class="sn-cab z">{kick("postura em campo")}{h2(x["titulo"])}</div>'
             f'<div class="sn-c sn-s z"><h3>Sempre</h3><ul>{lb(bons, "certo")}</ul></div>'
             f'<div class="sn-c sn-n z"><h3>Nunca</h3><ul>{lb(maus, "errado")}</ul></div>{lembre(x["mk"], "lb sn-lb z")}')
    return pagina(x, "L-sempre-nunca", inner)

def L_cbv(x):
    mk = x["mk"]
    # 14/12: a sigla CBV saiu do guia; no lugar das letras, um ícone para cada frase
    deg = [("caixa", "O que é", "a frase que apresenta o produto", mk["c"][0]), ("pata", "Benefício", "o que muda para o pet e para quem cuida dele", mk["b"][0]),
           ("estrela", "Custo-benefício e vantagem", "por que vale a pena escolher este", mk["v"][0])]
    h = "".join(f'<li class="cb-d d{i}"><span class="cb-l">{ic(l)}</span><b>{t}</b><small>{s}</small><p>{inl(e)}</p>{"<span class=cb-e>e daí?</span>" if i < 2 else ""}</li>' for i, (l, t, s, e) in enumerate(deg))
    inner = (f'<div class="cb-q z">{kick("como falar")}{h2(x["titulo"])}{txt(x["corpo"])}{pratica(mk)}</div>'
             f'<figure class="cb-f z zf">{ft(mk["foto"][0], "ft", "50% 50%", "Cão pegando petisco da mão")}</figure><ol class="cb-esc z">{h}</ol>')
    return pagina(x, "L-cbv", inner, sem_rh=True)

def prods(corpo):
    out = []
    for l in corpo:
        if l.count("|") < 4: continue
        fid, nome, tag, desc, frase = [y.strip() for y in l.split("|", 4)]
        out.append((fid, re.sub(r"[*]", "", nome), tag, desc, frase))
    return out

def L_produtos4(x):
    lis = "".join(f'<li><div class="p4-img">{B.img_fig(fid, nome)}</div><span class="p4-tag">{esc(tag)}</span><b>{esc(nome)}</b><p>{inl(desc)}</p>'
                  f'<p class="p4-fr"><span>No balcão</span>{inl(fr)}</p></li>' for fid, nome, tag, desc, fr in prods(x["corpo"]))
    inner = f'<div class="p4-cab z">{kick("produtos heróis")}{h2(x["titulo"])}<p class="lead">Os quatro que protegem o pet de parasitas.</p></div><ul class="p4-l z">{lis}</ul>'
    return pagina(x, "L-produtos4", inner, "n1")

def L_produtos_linhas(x):
    mk = x["mk"]
    lis = "".join(f'<li><div class="pl-img">{B.img_fig(fid, nome)}</div><div class="pl-t"><span class="p4-tag">{esc(tag)}</span><b>{esc(nome)}</b><p>{inl(desc)}</p></div>'
                  f'<blockquote class="pl-fr"><span>No balcão</span>{inl(fr)}</blockquote></li>' for fid, nome, tag, desc, fr in prods(x["corpo"]))
    inner = (f'<figure class="pl-f z zf">{ft(mk["foto"][0], "ft", "86% 50%", "Filhote no tapete higiênico")}{legenda(mk, x["n"], x["k"], "leg sobre")}</figure>'
             f'<div class="pl-q z">{kick("produtos heróis")}{h2(x["titulo"])}<ul class="pl-l">{lis}</ul></div>')
    return pagina(x, "L-produtos-linhas", inner, sem_rh=True)

def L_pode_nao(x):
    mk = x["mk"]; bons, maus = mais_menos(x["corpo"])
    lb = lambda L, i: "".join(f'<li>{icone(i)}<span>{inl(y)}</span></li>' for y in L)
    inner = (f'<figure class="pn-f z zf">{ft(mk["foto"][0], "ft", "50% 60%", "Gato olhando para a câmera")}</figure>'
             f'<div class="pn-q z">{kick("o limite da conversa")}{h2(x["titulo"])}<div class="pn-g"><div class="pn-c ok"><h3>Pode</h3><ul>{lb(bons, "certo")}</ul></div>'
             f'<div class="pn-c no"><h3>Não pode</h3><ul>{lb(maus, "errado")}</ul></div></div>{lembre(mk)}</div>')
    return pagina(x, "L-pode-nao", inner, sem_rh=True)

def L_figura_pinos(x):
    mk = x["mk"]; fid = mk["fig"][0].split()[0]; rot = B.V3.rotulos(fid)
    inner = (f'<div class="fq-q z">{kick("a prateleira ideal")}{h2(x["titulo"])}{txt(x["corpo"])}'
             f'<p class="leg"><b>Fig. {x["n"]}.{x["k"]}</b> Os pontos mostram o que cada bloco resolve.</p></div>'
             f'<figure class="fq-f z zf"><div class="foto-q">{B.img_fig(fid, x["titulo"])}<div class="rot">{rot}</div>'
             f'<button class="rot-btn" type="button">Ocultar marcações</button></div></figure>')
    return pagina(x, "L-figura-pinos", inner, "n1", sem_rh=True)

def L_regras(x):
    mk = x["mk"]; it = itens(x["corpo"])
    lis = "".join(f'<li><span class="rg-n">{i + 1}</span><b>{inl(t)}</b><p>{inl(d)}</p></li>' for i, (t, d) in enumerate(it))
    inner = (f'<figure class="rg-f z zf">{ft(mk["foto"][0], "ft", "50% 50%", "Cão passeando de coleira")}{nota_sf(mk, "sf-nota rg-sf")}</figure>'
             f'<div class="rg-q z">{kick("cinco regras")}{h2(x["titulo"])}<ol class="rg-l">{lis}</ol></div>')
    return pagina(x, "L-regras", inner, sem_rh=True)

def L_epilogo(x):
    corpo = [l for l in x["corpo"] if l.strip()]
    prim = re.split(r"(?<=[.:])\s", corpo[0], 1)
    cit = prim[0]; resto = [prim[1]] + corpo[1:] if len(prim) > 1 else corpo[1:]
    inner = (f'<div class="ep-q z">{kick("para fechar")}{h2(x["titulo"])}<blockquote class="ep-cit">{inl(cit)}</blockquote>'
             f'<div class="txt">{B.md(resto)}</div></div>'
             f'<figure class="ep-f z zf">{ft("v6-fim", "ft", "88% 60%", "Filhotes de cão e gato dormindo juntos")}</figure>')
    return pagina(x, "L-epilogo", inner, "navy")

def L_reuso(x, tipo):
    """checklist e teste: aproveita a marcação da v5 e troca o cabeçalho"""
    s = B.slide(CAPS[x["n"]], x["k"], tipo, x["titulo"], x["linhas"], x["notas"])
    s = re.sub(r'<header class="cab">.*?</footer>', rh(x["n"], tipo=tipo) + folio(), s, count=1, flags=re.S)
    s = re.sub(r'data-cap-nome="[^"]*"', 'data-cap-nome="%d. %s"' % FECHO.get(tipo, FECHO_PEN), s, count=1)
    s = s.replace('class="slide s-', 'class="slide lv L-' + tipo + ' s-', 1).replace(f'id="cap{x["n"]:02d}-{x["k"]}"', f'id="{x["sid"]}"', 1)
    s = re.sub(r'<div class="ts-sera[^"]*">.*?</div>', "", s, flags=re.S)   # sem a personagem (reunião de 04/12)
    return s

def L_contracapa(x):
    mk = x["mk"]
    return (f'<section class="slide lv contracapa" id="fim" data-cap="{FIM}" data-cap-nome="{esc(B.cap_nome(CAPS[FIM]))}" style="--fundo:#0B1F45">'
            f'<div class="cg-f z zf">{ft(mk["foto"][0], "ft", "70% 50%", "Filhotes de cão e gato dormindo juntos")}</div>'
            f'<div class="cg-t z"><img class="cg-logo" src="assets/marca/logo-negativo.svg" alt="Ourofino Saúde Animal" width="320" height="54">'
            f'<h1>{inl(x["titulo"])}</h1>{B.md(x["corpo"])}'
            f'<div class="cg-bts"><a class="bt" href="#inicio">Voltar ao início</a><a class="bt claro" href="#cap{FIM:02d}">Checklist</a>'
            f'<button type="button" class="bt claro" data-pdf>Baixar PDF</button></div>'
            f'<span class="cg-ver">Guia de execução no PDV · Ourofino · versão {VERSAO}, dezembro de 2026</span></div></section>')

# ------------------------------------------------------------------ v8: planta da clínica e categoria
def planta_clinica_svg():
    N, V, CZ, LN = "#072047", "#10AD31", "#7A8597", "#C9CFD8"
    t = lambda x, y, txt, cls="pc-z", anc="middle": f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{anc}">{txt}</text>'
    o = ['<svg class="pc-svg" viewBox="0 0 860 600" role="img" aria-label="Planta de uma clínica veterinária com petshop: recepção e farmácia na entrada, sala de espera no meio, consultórios ao fundo e área de petshop">']
    o.append(f'<rect x="20" y="20" width="820" height="540" rx="6" fill="#FBFAF7" stroke="{N}" stroke-width="6"/>')
    # consultórios
    for i, x0 in enumerate((20, 300, 580)):
        w = 280 if i < 2 else 260
        o.append(f'<rect x="{x0}" y="20" width="{w}" height="170" fill="#EEF1F5" stroke="{N}" stroke-width="3"/>')
        o.append(t(x0 + w / 2, 100, f"Consultório {i + 1}", "pc-z"))
        o.append(f'<rect x="{x0 + w / 2 - 34}" y="186" width="68" height="8" fill="#FBFAF7"/><path d="M{x0 + w / 2 - 34} 190 a68 68 0 0 1 68 -68" fill="none" stroke="{LN}" stroke-width="2"/>')
    # recepção e farmácia
    o.append(f'<rect x="32" y="232" width="26" height="300" fill="#DDE7D9" stroke="{N}" stroke-width="2"/>')
    for k in range(6): o.append(f'<rect x="36" y="{240 + k * 48}" width="18" height="38" rx="2" fill="{["#10AD31", "#007CC1", "#20D5F2"][k % 3]}" opacity=".85"/>')
    o.append(f'<path d="M110 286 h120 v24 h-96 v130 h-24 z" fill="#fff" stroke="{N}" stroke-width="3"/>')
    o.append(t(84, 552, "FARMÁCIA", "pc-r", "start")); o.append(t(176, 272, "RECEPÇÃO", "pc-r"))
    # sala de espera
    o.append(t(560, 236, "SALA DE ESPERA", "pc-r"))
    for fila in (270, 330):
        for k in range(7): o.append(f'<rect x="{350 + k * 58}" y="{fila}" width="40" height="34" rx="8" fill="#fff" stroke="{LN}" stroke-width="2"/>')
    o.append(f'<rect x="832" y="250" width="8" height="90" fill="{V}"/>')
    # petshop
    o.append(f'<rect x="520" y="430" width="300" height="20" fill="#E9EDF2" stroke="{N}" stroke-width="2"/><rect x="520" y="512" width="300" height="20" fill="#E9EDF2" stroke="{N}" stroke-width="2"/>')
    o.append(t(640, 482, "PETSHOP · ração e acessórios", "pc-r"))
    # entrada
    o.append(f'<rect x="300" y="554" width="120" height="12" fill="#FBFAF7"/>')
    o.append(t(360, 590, "ENTRADA", "pc-r"))
    # caminho do tutor
    ida = "M330 572 V430 L262 362 L520 300 L440 200"
    volta = "M440 200 L404 300 L262 404 L92 470 L300 532 L390 572"
    cam = ida + " " + volta.replace("M", "L", 1)
    o.append(f'<path d="{ida}" fill="none" stroke="{V}" stroke-width="3.5" stroke-dasharray="3 10" stroke-linecap="round" stroke-linejoin="round"/>')
    o.append(f'<path d="{volta}" fill="none" stroke="#007CC1" stroke-width="3.5" stroke-dasharray="3 10" stroke-linecap="round" stroke-linejoin="round"/>')
    o.append(t(560, 588, "— chegada", "pc-k1", "start").replace("— ", "")); o.append(t(660, 588, "saída", "pc-k2", "start"))
    o.append(f'<path d="M538 583 h16" stroke="{V}" stroke-width="4" stroke-dasharray="3 5"/><path d="M638 583 h16" stroke="#007CC1" stroke-width="4" stroke-dasharray="3 5"/>')
    o.append(f'<g class="pc-tutor"><circle r="13" fill="{V}" stroke="#fff" stroke-width="4"/><animateMotion dur="9s" repeatCount="indefinite" path="{cam}" rotate="0"/></g>')
    # pinos
    def pino(x, y, n, cor=V):
        return f'<g class="pc-pino"><circle cx="{x}" cy="{y}" r="19" fill="{cor}" stroke="#fff" stroke-width="4"/><text x="{x}" y="{y + 6}" text-anchor="middle" class="pc-n">{n}</text></g>'
    o += [pino(176, 330, 1), pino(806, 296, 2), pino(46, 470, 3), pino(800, 482, 4), pino(440, 64, "✕", N)]
    o.append('</svg>')
    return "".join(o)

def L_planta_clinica(x):
    mk = x["mk"]
    pts = []
    for pnt in mk.get("ponto", []):
        n, nome, d = [y.strip() for y in pnt.split("|", 2)]
        cls = " nao" if n.lower() == "x" else ""
        pts.append(f'<li class="pc-i{cls}"><span>{"✕" if cls else n}</span><p><b>{esc(nome)}.</b> {inl(d)}</p></li>')
    inner = (f'<div class="pc-q z">{kick("na clínica")}{h2(x["titulo"])}{txt(x["corpo"])}<ol class="pc-l">{"".join(pts)}</ol>{lembre(mk)}</div>'
             f'<figure class="pc-f z">{planta_clinica_svg()}{legenda(mk, x["n"], x["k"])}</figure>')
    return pagina(x, "L-planta-clinica", inner, "n1")

def L_categoria(x):
    mk = x["mk"]
    lst = lambda L: "".join(f'<li>{icone("certo")}<span>{inl(y)}</span></li>' for y in L)
    falas = "".join(f'<li><b>{esc(a.split("|")[0].strip())}</b><span>{inl(a.split("|", 1)[1].strip())}</span></li>' for a in mk.get("fala", []))
    inner = (f'<div class="ca2-q z">{kick("uma semente")}{h2(x["titulo"])}{txt(x["corpo"])}'
             f'<h3 class="ca2-h">Como falar disso na loja</h3><ul class="ca2-falas">{falas}</ul>{pratica(mk)}</div>'
             f'<figure class="ca2-f z zf">{ft(mk["foto"][0], "ft", "50% 40%", "Shih-tzu sentado numa cesta de compras")}</figure>'
             f'<div class="ca2-p z"><div><h3>O Responsável Pet ganha</h3><ul>{lst(mk.get("tutor", []))}</ul></div>'
             f'<div><h3>A loja ganha</h3><ul>{lst(mk.get("loja", []))}</ul></div></div>')
    return pagina(x, "L-categoria", inner)

# ------------------------------------------------------------------ capítulo 9: os 10 de cada categoria (fichas CBV)
PK = "assets/img/pk/"
CBV3 = (("c", "C", "Característica"), ("b", "B", "Benefício"), ("v", "V", "Vantagem"))

def ficha_l(l):
    p = [y.strip() for y in l.split("|")]
    if len(p) < 7: return None
    return dict(pk=p[0], nome=p[1], esp=p[2], flags=p[3].split(), c=p[4], b=p[5], v=p[6])

def fichas(corpo):
    """[(grupo, [ficha])]; linhas '## Grupo' abrem grupo"""
    gr = [[None, []]]
    for l in corpo:
        s = l.strip()
        if s.startswith("## "):
            gr.append([s[3:].strip(), []]); continue
        f = ficha_l(s)
        if f: gr[-1][1].append(f)
    return [g for g in gr if g[1]]

def pk_img(f, cls="fx-pk"):
    p = os.path.join(ROOT, PK + f["pk"] + ".webp")
    if not os.path.exists(p): return f'<span class="{cls} falta">{esc(f["nome"])}</span>'
    from PIL import Image
    w, h = Image.open(p).size
    return f'<img class="{cls}" src="{PK}{f["pk"]}.webp" width="{w}" height="{h}" alt="Embalagem de {esc(f["nome"])}" loading="lazy" decoding="async">'

def selos(f):
    s = ""
    if "heroi" in f["flags"]: s += '<span class="fx-heroi" title="Produto foco, capítulo 9">herói</span>'
    if "receita" in f["flags"]: s += '<span class="fx-rx" title="Medicamento: sai com orientação do veterinário">com receita</span>'
    return s

def fx_cbv(f, rotulo=False, notas=None):
    notas = notas or {}
    return '<dl class="fx-cbv">' + "".join(
        f'<div class="fx-{k}"><dt title="{t}"><span class="fx-L">{L}</span>{f"<small>{t}</small>" if rotulo else ""}</dt><dd>{inl(f[k])}</dd>{notas.get(k, "")}</div>' for k, L, t in CBV3) + "</dl>"

def ficha(f, cls="fx", notas=None, rotulo=False):
    notas = notas or {}
    fl = " ".join("is-" + x for x in f["flags"])
    return (f'<article class="{cls} {fl}"><div class="fx-img">{pk_img(f)}{notas.get("img", "")}</div>'
            f'<div class="fx-t"><header class="fx-cab"><b class="fx-n">{esc(f["nome"])}</b><span class="fx-esp">{esc(f["esp"])}</span>{selos(f)}{notas.get("cab", "")}</header>'
            f'{fx_cbv(f, rotulo, notas)}</div></article>')

def cat_cab(x, n_total, pagina=""):
    """cabeça de categoria: chamada, título, contagem"""
    mk = x["mk"]
    num = (f'<div class="ct-num"><span>{n_total:02d}</span><small>produtos{pagina}</small></div>') if n_total else ""
    lead = f'<p class="lead">{inl(mk["lead"][0])}</p>' if mk.get("lead") else ""
    return (kick("categoria") + h2(x["titulo"]) + lead, num)

def linha_extra(mk, cls="fx-linha"):
    return f'<p class="{cls}">{inl(mk["linha"][0])}</p>' if mk.get("linha") else ""

def L_fichas_guia(x):
    mk = x["mk"]; ex = ficha_l(mk["exemplo"][0])
    call = lambda t: f'<i class="fg-c"><b>{t}</b></i>'
    ex_html = ficha(ex, "fx fx-ex", {"img": call("A embalagem, como está na loja"), "cab": call("Nome, espécie e selo"),
                                      "c": call("O que o produto é"), "b": call("O que muda para o pet e para quem cuida dele"), "v": call("Por que escolher este")}, rotulo=True)
    cats = []
    for c in mk.get("cat", []):
        nome, n, alvo = [y.strip() for y in c.split("|")]
        cats.append(f'<li><a href="#{alvo}"><span class="fg-k">{int(n):02d}</span><span class="fg-t">{esc(nome)}</span><i class="sm-dots"></i><span class="sm-p">{{{{PG:{alvo}}}}}</span></a></li>')
    inner = (f'<div class="fg-q z">{kick("antes das fichas")}{h2(x["titulo"])}{txt(x["corpo"])}'
             f'<ol class="fg-cats">{"".join(cats)}</ol>'
             f'<p class="fg-selos"><span class="fx-heroi">herói</span> produto do capítulo 9 <span class="fx-rx">com receita</span> medicamento: sai com orientação do veterinário</p></div>'
             f'<div class="fg-ex z">{ex_html}</div>')
    return pagina(x, "L-fichas-guia", inner)

def L_fichas_grade(x):
    g = fichas(x["corpo"]); fs = [f for _, L in g for f in L]
    cab, num = cat_cab(x, len(fs))
    inner = (f'<div class="fr-cab z"><div>{cab}{linha_extra(x["mk"])}</div>{num}</div>'
             f'<div class="fr-l z">{"".join(ficha(f, "fx fx-h") for f in fs)}</div>')
    return pagina(x, "L-fichas-grade", inner, "n1")

def L_fichas_prateleira(x):
    g = fichas(x["corpo"]); fs = [f for _, L in g for f in L]
    cab, num = cat_cab(x, int(x["mk"].get("numero", ["0"])[0]), " · página 1 de 2")
    potes = "".join(f'<li><div class="fp-img">{pk_img(f)}</div></li>' for f in fs)
    textos = "".join(f'<li><div class="fx-img fp-mini">{pk_img(f)}</div><div class="fp-tt"><header class="fx-cab"><b class="fx-n">{esc(f["nome"])}</b><span class="fx-esp">{esc(f["esp"])}</span>{selos(f)}</header>{fx_cbv(f)}</div></li>' for f in fs)
    inner = (f'<div class="fp-cab z"><div>{cab}</div>{num}</div>'
             f'<ul class="fp-potes z">{potes}</ul><div class="fp-tabua z" aria-hidden="true"></div><ul class="fp-txt z">{textos}</ul>')
    return pagina(x, "L-fichas-prateleira", inner)

def L_fichas_tabela(x):
    mk = x["mk"]; g = fichas(x["corpo"]); fs = [f for _, L in g for f in L]
    cab, _ = cat_cab(x, 0)
    th = "".join(f'<th scope="col"><span class="tb-l tb-{k}">{L}</span>{t}</th>' for k, L, t in CBV3)
    linhas = "".join(f'<tr><th scope="row"><div class="tb-p">{pk_img(f)}<div><b class="fx-n">{esc(f["nome"])}</b><span class="fx-esp">{esc(f["esp"])}</span>{selos(f)}</div></div></th>'
                     + "".join(f'<td>{inl(f[k])}</td>' for k, _, _ in CBV3) + "</tr>" for f in fs)
    inner = (f'<div class="tb-q z"><span class="tb-pg">Suplementos · página 2 de 2</span>{cab}'
             f'<table class="tb-t"><thead><tr><th scope="col">Produto</th>{th}</tr></thead><tbody>{linhas}</tbody></table>{linha_extra(mk)}</div>'
             f'<figure class="tb-f z zf">{ft(mk["foto"][0], "ft", "50% 60%", "Cão idoso de focinho grisalho")}{legenda(mk, x["n"], x["k"], "leg sobre")}</figure>')
    return pagina(x, "L-fichas-tabela", inner, sem_rh=True)

def L_fichas_bula(x):
    mk = x["mk"]; g = fichas(x["corpo"])
    n_tot = sum(len(L) for _, L in g)
    cols = "".join(f'<section class="bu-col"><h3><span>{i + 1}</span>{esc(nome)}</h3>'
                   + "".join(ficha(f, "fx fx-bu") for f in L) + "</section>" for i, (nome, L) in enumerate(g))
    inner = (f'<div class="bu-cab z">{kick("categoria")}{h2(x["titulo"])}<p class="lead">{inl(mk["lead"][0])}</p></div>'
             f'<div class="bu-selo z" aria-hidden="true"><span>uso com orientação do</span><b>veterinário</b><span>medicamentos · 10 produtos</span></div>'
             f'<div class="bu-cols z">{cols}</div>')
    return pagina(x, "L-fichas-bula", inner)

def L_fichas_quadro(x):
    mk = x["mk"]; g = fichas(x["corpo"])
    blocos = "".join(f'<section class="qd-g"><h3>{esc(nome)}</h3><div class="qd-l">{"".join(ficha(f, "fx fx-qd") for f in L)}</div></section>' for nome, L in g)
    regras = "".join(f'<li><span>{i + 1}</span>{inl(r)}</li>' for i, r in enumerate(mk.get("regra", [])))
    inner = (f'<div class="qd-cab z">{kick("categoria")}{h2(x["titulo"])}</div><div class="qd-q z">{blocos}</div>'
             f'<aside class="qd-ps z"><b class="qd-pt">No balcão, com receita</b><ol>{regras}</ol>{linha_extra(mk, "qd-linha")}'
             f'<span class="qd-pg">Medicamentos · página 2 de 2</span></aside>')
    return pagina(x, "L-fichas-quadro", inner, "navy")

def L_fichas_ritual(x):
    mk = x["mk"]; g = fichas(x["corpo"]); fs = [f for _, L in g for f in L]
    bris = [f for f in fs if f["pk"].startswith("bris")]; ouv = [f for f in fs if not f["pk"].startswith("bris")]
    passos = ("no banho", "depois do banho", "para finalizar")
    br = "".join(f'<li><span class="ri-n">{i + 1}<small>{passos[i]}</small></span>{ficha(f, "fx fx-rt")}</li>' for i, f in enumerate(bris))
    ou = "".join(ficha(f, "fx fx-h fx-ou") for f in ouv)
    cab, num = cat_cab(x, len(fs))
    inner = (f'<figure class="ri-f z zf">{ft(mk["foto"][0], "ft", "50% 70%", "Gato enrolado na toalha depois do banho")}{legenda(mk, x["n"], x["k"], "leg sobre")}</figure>'
             f'<div class="ri-q z"><div class="ri-cab"><div>{cab}</div>{num}</div>'
             f'<h3 class="ri-sub">Pele e pelos: a linha Bris em três passos</h3><ol class="ri-l">{br}</ol>'
             f'<h3 class="ri-sub">Ouvidos</h3><div class="ri-ou">{ou}</div></div>')
    return pagina(x, "L-fichas-ritual", inner, sem_rh=True)

def L_fichas_dupla(x):
    mk = x["mk"]; g = fichas(x["corpo"]); fs = [f for _, L in g for f in L]
    cab, num = cat_cab(x, len(fs))
    inner = (f'<figure class="du-f z zf">{ft(mk["foto"][0], "ft", "50% 65%", "Filhote deitado no piso limpo")}{legenda(mk, x["n"], x["k"], "leg sobre")}</figure>'
             f'<div class="du-q z"><div class="du-cab"><div>{cab}</div>{num}</div>'
             f'<div class="du-l">{"".join(ficha(f, "fx fx-du", rotulo=True) for f in fs)}</div>{nota_sf(mk, "sf-nota du-sf")}</div>')
    return pagina(x, "L-fichas-dupla", inner, sem_rh=True)

# ------------------------------------------------------------------ v9 · slides mais lúdicos
CHECK = ('<svg class="ck-v" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.2 4.2L19 7" fill="none" stroke="currentColor" '
         'stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round" pathLength="1"/></svg>')

def post_it(mk, chave="lembre", rotulo="", cls=""):
    """os post-its amarelos viraram Pílula de Trade (pedido de 11/12)"""
    return nota_sf(mk, " ".join(c for c in cls.split() if c != "post"))

KIT = [("v6-kit-polo", "Camiseta"), ("v6-kit-cracha", "Crachá"), ("v6-kit-celular", "Celular"), ("v6-kit-mochila-oficial", "Mochila"), ("v6-kit-mpdv", "MPDV")]

def cor_fundo(nome):
    """cor do canto da foto: o quadro do packshot fica da mesma cor do fundo da imagem"""
    try:
        from PIL import Image
        im = Image.open(os.path.join(ROOT, V6 + nome + "-900.webp")).convert("RGB")
        w, h = im.size
        px = [im.getpixel((x_, y_)) for x_, y_ in ((4, 4), (w - 5, 4), (4, h - 5), (w - 5, h - 5))]
        return "#%02X%02X%02X" % tuple(sum(c[k] for c in px) // 4 for k in range(3))
    except Exception:
        return "#E8EBF0"

def L_prancheta(x):
    """antes de sair: o kit oficial em packshots e a prancheta com os passos ticando"""
    mk = x["mk"]; it = itens(x["corpo"])
    pks = "".join(f'<figure class="kt-it k{i}" style="--i:{i};--bg:{cor_fundo(f)}">{ft(f, "ft", "50% 50%", t)}<figcaption><b>{t}</b></figcaption></figure>'
                  for i, (f, t) in enumerate(KIT))
    lis = "".join(f'<li style="--i:{i}"><span class="kt-cx">{CHECK}</span><div><b>{inl(t)}</b><p>{inl(d)}</p></div></li>' for i, (t, d) in enumerate(it))
    inner = (f'<div class="kt-cab z">{kick("antes de sair")}{h2(x["titulo"])}</div>'
             f'<p class="kt-rot z">Ferramentas de trabalho</p><div class="kt-pk z" role="group" aria-label="Ferramentas de trabalho">{pks}</div>'
             f'{nota_sf(mk, "sf-nota kt-sf z")}'
             f'<div class="kt-pr z"><span class="kt-clip" aria-hidden="true"></span><div class="kt-papel">'
             f'<div class="kt-ft" aria-hidden="true"><span>loja:<i></i></span><span>data:<i class="c"></i></span></div><ol class="kt-l">{lis}</ol></div></div>')
    return pagina(x, "L-prancheta L-kit", inner)

def L_notificacoes(x):
    """depois da visita: os passos chegam como lembretes na tela do celular"""
    mk = x["mk"]; it = itens(x["corpo"]); I = ics(mk); horas = ["18:02", "18:05", "18:08", "18:11", "18:14"]
    nts = "".join(f'<li class="nt-c" style="--i:{i}"><span class="nt-app">{ic(I[i] if i < len(I) else "", "nt-ic")}</span><div>'
                  f'<span class="nt-meta">Lembrete<i>{horas[i % 5]}</i></span><b>{inl(t)}</b><p>{inl(d)}</p></div></li>' for i, (t, d) in enumerate(it))
    inner = (f'<figure class="nt-f z zf">{ft(mk["foto"][0], "ft", "50% 55%", "Promotora fotografando a prateleira")}</figure>'
             f'<div class="nt-cab z">{kick("depois da visita")}{h2(x["titulo"])}{post_it(mk, cls="post nt-post")}</div>'
             f'<div class="nt-tel z"><div class="nt-tela"><span class="nt-hora">18:15</span><span class="nt-dia">saindo da última loja</span><ol class="nt-l">{nts}</ol></div></div>')
    return pagina(x, "L-notificacoes", inner, sem_rh=True)

def L_wobbler(x):
    """76% pendurado num wobbler que balança na beira da prateleira"""
    mk = x["mk"]; dado = mk["dado"][0]; num = re.search(r"\d+(?:,\d+)?\s?%", dado).group(0).replace(" ", "")
    cxs = [(40, 70, "#10AD31"), (122, 54, "#20D5F2"), (196, 80, "#007CC1"), (300, 62, "#10AD31"), (520, 74, "#20D5F2"), (604, 58, "#E9EDF2"), (684, 82, "#10AD31")]
    caixas = "".join(f'<span class="wb-cx" style="left:{l}px;height:{h}px;background:{c}"></span>' for l, h, c in cxs)
    precos = "".join(f'<i style="left:{l}px"></i>' for l in (52, 210, 530, 690))
    inner = (f'<div class="wb-cena z" aria-hidden="true">{caixas}<span class="wb-gond">{precos}</span>'
             f'<div class="wb-pend"><span class="wb-presa"></span><span class="wb-haste"></span><span class="wb-disco"><b>{esc(num)}</b><small>decidido na loja</small></span></div></div>'
             f'<p class="wb-d z">{inl(dado)}<sup>1</sup></p>'
             f'<div class="wb-q z">{kick("por que importa")}{h2(x["titulo"])}{txt(x["corpo"])}</div>{fonte(mk, "nf wb-nf z")}')
    return pagina(x, "L-wobbler", inner, "navy")

def estrada_svg():
    nv, vd, az, ci = "#072047", "#10AD31", "#007CC1", "#20D5F2"
    listras = "".join(f'<rect x="{860 + k * 31.25:.2f}" y="132" width="31.25" height="34" fill="{vd if k % 2 == 0 else "#fff"}"/>'
                      f'<circle cx="{875.6 + k * 31.25:.2f}" cy="166" r="15.6" fill="{vd if k % 2 == 0 else "#fff"}"/>' for k in range(8))
    placa = lambda cx, t, cor: (f'<g><rect x="{cx - 4}" y="150" width="8" height="112" fill="#9AA4B2"/>'
                                f'<path d="M{cx - 82} 104 H{cx + 62} L{cx + 84} 128 L{cx + 62} 152 H{cx - 82} Z" fill="{cor}"/>'
                                f'<text x="{cx - 8}" y="137" text-anchor="middle" class="rd-pl">{t}</text></g>')
    patas = "".join(f'<g transform="translate({x0} {372 + (8 if k % 2 else 0)}) rotate(90)" class="rd-pata"><ellipse cx="0" cy="0" rx="6" ry="5"/>'
                    f'<circle cx="-7" cy="-7" r="2.4"/><circle cx="0" cy="-9.5" r="2.4"/><circle cx="7" cy="-7" r="2.4"/></g>' for k, x0 in enumerate(range(1160, 1300, 34)))
    return (f'<svg class="rd-svg" viewBox="0 0 1600 430" aria-hidden="true">'
            f'<rect x="0" y="262" width="1600" height="168" fill="#EAF6EE"/><rect x="0" y="262" width="1600" height="72" fill="#DCE3EA"/>'
            f'<path d="M0 298 H1600" stroke="#fff" stroke-width="5" stroke-dasharray="30 22"/>'
            # fábrica
            f'<rect x="268" y="34" width="24" height="70" fill="#0B2E5E"/><g class="rd-fumo"><circle cx="280" cy="22" r="11" fill="#D5DAE1"/><circle cx="294" cy="6" r="8" fill="#E9EDF2"/></g>'
            f'<path d="M90 120 V78 L167 120 V78 L244 120 V78 L320 120 Z" fill="{az}"/><rect x="90" y="120" width="230" height="142" fill="{nv}"/>'
            f'<rect x="110" y="148" width="40" height="30" rx="3" fill="{ci}"/><rect x="165" y="148" width="40" height="30" rx="3" fill="{ci}"/><rect x="220" y="148" width="40" height="30" rx="3" fill="{ci}"/>'
            f'<rect x="90" y="190" width="230" height="8" fill="{vd}"/><rect x="185" y="208" width="44" height="54" fill="#fff" opacity=".9"/>'
            # depósito do distribuidor
            f'<path d="M466 138 Q595 54 724 138 Z" fill="{nv}"/><rect x="480" y="136" width="230" height="126" fill="{az}"/>'
            f'<rect x="540" y="170" width="110" height="92" fill="#fff"/>' + "".join(f'<path d="M540 {y} H650" stroke="#C9D1DB" stroke-width="3"/>' for y in range(184, 262, 14)) +
            f'<rect x="664" y="226" width="30" height="36" fill="{ci}"/><rect x="668" y="196" width="24" height="30" fill="{vd}"/>'
            # loja
            f'<rect x="870" y="120" width="230" height="142" fill="#fff" stroke="{nv}" stroke-width="4"/><rect x="864" y="90" width="242" height="42" rx="4" fill="{nv}"/>'
            f'<text x="985" y="119" text-anchor="middle" class="rd-loja">petshop</text>{listras}'
            f'<rect x="888" y="192" width="122" height="58" rx="3" fill="#E6F5FA" stroke="{nv}" stroke-width="3"/><path d="M888 220 H1010" stroke="{nv}" stroke-width="3"/>'
            f'<rect x="900" y="204" width="14" height="16" fill="{vd}"/><rect x="918" y="207" width="14" height="13" fill="{az}"/><rect x="960" y="232" width="16" height="18" fill="{ci}"/><rect x="980" y="235" width="14" height="15" fill="{vd}"/>'
            f'<rect x="1028" y="190" width="54" height="72" fill="{vd}"/><circle cx="1072" cy="228" r="3.5" fill="#fff"/>'
            # casa
            f'<path d="M1270 156 L1380 78 L1490 156 Z" fill="{vd}"/><rect x="1290" y="152" width="180" height="110" fill="#FBF4E4" stroke="{nv}" stroke-width="4"/>'
            f'<rect x="1360" y="198" width="40" height="64" fill="{nv}"/><rect x="1306" y="176" width="40" height="36" rx="3" fill="{ci}"/><rect x="1414" y="176" width="40" height="36" rx="3" fill="{ci}"/>'
            f'<path d="M1440 120 c-6-8-18-4-14 6 l14 12 14-12 c4-10-8-14-14-6z" fill="#C2392D" class="rd-cor"/>'
            # placas
            + placa(400, "abastece", nv) + placa(790, "sell-in", vd) + placa(1190, "sell-out", az) + patas +
            # caminhão
            f'<g class="rd-cam"><g transform="translate(140 324)"><rect x="0" y="-62" width="112" height="56" rx="4" fill="#fff" stroke="{nv}" stroke-width="3"/>'
            f'<rect x="0" y="-30" width="112" height="9" fill="{vd}"/><path d="M114 -46 H140 L156 -28 V-6 H114 Z" fill="{vd}"/><path d="M122 -42 H138 L148 -30 H122 Z" fill="#E6F5FA"/>'
            f'<circle cx="26" cy="-4" r="11" fill="{nv}"/><circle cx="88" cy="-4" r="11" fill="{nv}"/><circle cx="138" cy="-4" r="11" fill="{nv}"/>'
            f'<circle cx="26" cy="-4" r="4" fill="#fff"/><circle cx="88" cy="-4" r="4" fill="#fff"/><circle cx="138" cy="-4" r="4" fill="#fff"/></g></g>'
            # sacola indo para casa
            f'<g class="rd-sac"><g transform="translate(1126 352)"><path d="M-16 0 H16 L13 30 H-13 Z" fill="{vd}"/><path d="M-8 0 C-8 -14 8 -14 8 0" fill="none" stroke="{nv}" stroke-width="3"/></g></g>'
            f'</svg>')

def L_estrada(x):
    """o caminho do produto como estrada: caminhão da fábrica à loja, placas de sell-in e sell-out, sacola até a casa"""
    mk = x["mk"]
    nos = [("Ourofino", "fabrica o produto", 205), ("Distribuidor", "compra, estoca e entrega", 595),
           ("Loja", "expõe, orienta e vende", 985), ("Tutor", "leva para casa e cuida do pet", 1380)]
    lbl = "".join(f'<li style="left:{cx}px"><b>{t}</b><small>{s}</small></li>' for t, s, cx in nos)
    inner = (f'<div class="rd-cab z">{kick("o caminho do produto")}{h2(x["titulo"])}<div class="rd-txt">{B.md(x["corpo"])}</div></div>'
             f'{post_it(mk, "na-pratica", "Na prática", "post rd-post z")}'
             f'<div class="rd-cena z">{estrada_svg()}<ol class="rd-nos">{lbl}</ol></div>')
    return pagina(x, "L-estrada", inner)

def L_album(x):
    """as palavras do trade como figurinhas de álbum"""
    I = ics(x["mk"]); cores = ["verde", "azul", "ciano", "navy", "verde", "azul"]; rots = [-1.4, .9, -.6, 1.1, -1, .7]
    cards = []
    for l in x["corpo"]:
        mm = re.match(r"\*\*(.+?)\*\*\s*(?:_(.+?)_)?\s*·\s*(.*)", l.strip())
        if not mm: continue
        n = len(cards)
        cards.append(f'<li class="ab-c c-{cores[n % 6]}" style="--r:{rots[n % 6]}deg;--i:{n}"><span class="ab-n">{n + 1:02d}</span>{ic(I[n] if n < len(I) else "", "ab-ic")}'
                     f'<b>{inl(mm.group(1))}</b>{f"<i>{esc(mm.group(2))}</i>" if mm.group(2) else ""}<p>{inl(mm.group(3))}</p></li>')
    inner = (f'<div class="ab-cab z">{kick("álbum do trade")}{h2(x["titulo"])}</div>'
             f'<ol class="ab-l z">{"".join(cards)}</ol>')
    return pagina(x, "L-album", inner)

def L_carimbos(x):
    """o básico como quatro carimbos batidos em ordem"""
    mk = x["mk"]; it = [(re.sub(r"^\d+\.\s*", "", t), d) for t, d in itens(x["corpo"])]; I = ics(mk)
    cores = ["verde", "azul", "ciano", "navy"]; rots = [-8, 6, -5, 7]
    lis = "".join(f'<li style="--i:{i}"><span class="cm-s c-{cores[i % 4]}" style="--r:{rots[i % 4]}deg">{ic(I[i] if i < len(I) else "", "cm-ic")}'
                  f'<span class="cm-n">{i + 1}</span></span><b>{inl(t)}</b><p>{inl(d)}</p></li>' for i, (t, d) in enumerate(it))
    inner = (f'<figure class="cm-f z zf">{ft(mk["foto"][0], "ft", "50% 50%", "Mãos alinhando caixas na prateleira")}</figure>'
             f'<div class="cm-cab z">{kick("na gôndola")}{h2(x["titulo"])}{nota_sf(mk, "sf-nota cm-sf")}</div>'
             f'<span class="cm-seta z" aria-hidden="true"></span><ol class="cm-l z">{lis}</ol>')
    return pagina(x, "L-carimbos", inner, sem_rh=True)

def merch_svg():
    nv, vd, az, ci = "#072047", "#10AD31", "#007CC1", "#20D5F2"
    cx = "".join(f'<rect x="{30 + (k % 4) * 27}" y="{34 + (k // 4) * 38}" width="22" height="30" rx="2" fill="{[vd, az, ci, vd][k % 4]}"/>' for k in range(8))
    sacos = "".join(f'<rect x="{262 + (k % 3) * 38}" y="{40 + (k // 3) * 38}" width="32" height="32" rx="7" fill="{["#E3D7C1", "#D9CDB5", "#EDE3CF"][k % 3]}"/>' for k in range(6))
    return (f'<svg class="xj-svg" viewBox="0 0 400 140" aria-hidden="true">'
            f'<rect x="20" y="24" width="124" height="90" rx="6" fill="#fff" stroke="{nv}" stroke-width="3"/><path d="M20 66 H144 M20 104 H144" stroke="{nv}" stroke-width="3"/>{cx}'
            f'<rect x="252" y="30" width="128" height="84" rx="6" fill="#fff" stroke="{nv}" stroke-width="3"/><path d="M252 74 H380 M252 112 H380" stroke="{nv}" stroke-width="3"/>{sacos}'
            f'<g class="xj-wob"><path d="M300 74 V92" stroke="#9AA4B2" stroke-width="3"/><circle cx="300" cy="104" r="15" fill="{vd}"/><path d="M294 104 l4 4 8-8" stroke="#fff" stroke-width="3" fill="none"/></g>'
            f'<path class="xj-arco" d="M96 20 Q190 -26 284 86" fill="none" stroke="{vd}" stroke-width="3" stroke-dasharray="7 7"/>'
            f'<path d="M276 76 l8 10 3-13" fill="none" stroke="{vd}" stroke-width="3" stroke-linecap="round"/>'
            f'<text x="82" y="134" text-anchor="middle" class="xj-t">farmácia</text><text x="316" y="134" text-anchor="middle" class="xj-t">ração de gato</text></svg>')

def L_cruzar(x):
    """os dois tipos de cross com desenho e o jeito de achar o par como jogo"""
    mk = x["mk"]; it = itens(x["corpo"]); fr = (mk.get("frase") or [""])[0]
    sep = lambda d: (re.split(r"(?<=\.)\s", d, 1) + [""])[:2]
    (t1, d1), (t2, d2), (t3, d3), (t4, d4) = it[:4]
    a1, e1 = sep(d1); a2, e2 = sep(d2)
    lead3, _, resto = d3.partition(":"); pp = [p.strip() for p in resto.split("?")]
    qs = [p[:1].upper() + p[1:] + "?" for p in pp[:-1] if p]; fim3 = pp[-1]
    s4 = re.split(r"(?<=\.)\s", d4); s4a = s4[0]; s4b = " ".join(p for p in s4[1:] if '"' not in p)
    frase = re.sub(r"\[(.+?)\]", r'<span class="xj-v">\1</span>', esc(fr))
    selling = (f'<div class="xj-par"><img src="{IMG}pk/topdog.webp" alt="Top Dog" loading="lazy"><span class="xj-mais">+</span>'
               f'<img src="{IMG}pk/herbalvet.webp" alt="Herbalvet T.A." loading="lazy"></div>')
    inner = (f'<div class="xj-cab z">{kick("cruzar")}{h2(x["titulo"])}</div>'
             f'<div class="xj-d z"><div class="xj-c"><div class="xj-il">{merch_svg()}</div><h3>{inl(t1)}</h3><p>{inl(a1)}</p><p class="xj-ex">{inl(e1)}</p></div>'
             f'<div class="xj-c"><div class="xj-il">{selling}</div><h3>{inl(t2)}</h3><p>{inl(a2)}</p><p class="xj-ex">{inl(e2)}</p></div></div>'
             f'<div class="xj-jogo z"><div class="xj-c xj-acha"><h3>{icone("lupa")}{inl(t3)}</h3><p>{inl(lead3)}:</p>'
             f'{"".join(f"<span class=xj-q>{inl(q)}</span>" for q in qs)}<p class="xj-fim">{inl(fim3)}</p></div>'
             f'<div class="xj-c xj-teste"><h3>{icone("balao")}{inl(t4)}</h3><p>{inl(s4a)}</p><p class="xj-frase">{frase}</p>'
             f'<p class="xj-ok">{icone("certo")}passa no teste</p><p class="xj-fim">{inl(s4b)}</p></div></div>'
             f'<figure class="xj-f z zf">{ft(mk["foto"][0], "ft", "50% 50%", "Gato cheirando sacos de areia")}{legenda(mk, x["n"], x["k"], "leg sobre")}</figure>')
    return pagina(x, "L-cruzar", inner)

def L_convite(x):
    """você é convidado: as boas maneiras da visita num convite tirado do envelope"""
    mk = x["mk"]; it = itens(x["corpo"]); I = ics(mk)
    lis = "".join(f'<li style="--i:{i}">{ic(I[i] if i < len(I) else "", "cvt-ic")}<div><b>{inl(t)}</b><p>{inl(d)}</p></div></li>' for i, (t, d) in enumerate(it))
    inner = (f'<figure class="cvt-f z zf">{ft(mk["foto"][0], "ft", "35% 50%", "Pessoa com cão no balcão do petshop")}</figure>'
             f'<div class="cvt-env z" aria-hidden="true"><i></i></div>'
             f'<div class="cvt-card z"><span class="cvt-k">convite</span>{h2(x["titulo"])}<p class="cvt-sub">as regras da casa, em toda visita</p>'
             f'<ol class="cvt-l">{lis}</ol><span class="cvt-selo" aria-hidden="true">{icone("pata")}</span></div>')
    return pagina(x, "L-convite", inner, sem_rh=True)

def L_falas(x):
    """três frases que você quer ouvir: a gerente fala em balões"""
    mk = x["mk"]; it = itens(x["corpo"]); I = ics(mk); rows = ""
    for i, (t, d) in enumerate(it):
        mm = re.match(r'"([^"]+)"\s*(.*)', d); q, resto = (mm.group(1), mm.group(2)) if mm else ("", d)
        rows += (f'<li class="fl-r" style="--i:{i}"><blockquote class="fl-b">{esc(q)}</blockquote>'
                 f'<div class="fl-x"><b>{ic(I[i] if i < len(I) else "", "fl-ic")}{inl(t)}</b><p>{inl(resto)}</p></div></li>')
    cena = (f'<div class="fl-cena z"><span class="fl-sol" aria-hidden="true"></span>'
            f'<span class="fl-ger" aria-hidden="true"><img src="{IMG}cena-conversa-sem-fundo.webp" alt="" width="1053" height="1024"></span>'
            f'<span class="fl-balcao" aria-hidden="true"><i></i></span>{nota_sf(mk, "sf-nota fl-sf")}</div>')
    inner = f'{cena}<div class="fl-cab z">{kick("o que a loja diz")}{h2(x["titulo"])}</div><ol class="fl-l z">{rows}</ol>'
    return pagina(x, "L-falas", inner)

def fachada_svg(i):
    nv = "#072047"; cor = ["#10AD31", "#007CC1", "#072047"][i % 3]
    lis = "".join(f'<rect x="{20 + k * 37.5}" y="52" width="37.5" height="30" fill="{cor if k % 2 == 0 else "#fff"}"/>'
                  f'<circle cx="{38.75 + k * 37.5}" cy="82" r="18.75" fill="{cor if k % 2 == 0 else "#fff"}"/>' for k in range(8))
    cruz = (f'<g transform="translate(262 128)"><circle r="22" fill="#fff" stroke="{cor}" stroke-width="4"/><path d="M-5 -13 H5 V-5 H13 V5 H5 V13 H-5 V5 H-13 V-5 H-5 Z" fill="{cor}"/></g>'
            if i else "")
    janela = (f'<rect x="40" y="112" width="{150 if i else 190}" height="78" rx="4" fill="#E6F5FA" stroke="{nv}" stroke-width="3"/>'
              f'<path d="M40 150 H{190 if i else 230}" stroke="{nv}" stroke-width="3"/>'
              f'<rect x="54" y="124" width="18" height="24" fill="#10AD31"/><rect x="78" y="128" width="18" height="20" fill="#007CC1"/><rect x="104" y="160" width="20" height="28" fill="#20D5F2"/>')
    porta = f'<rect x="{214 if i else 252}" y="{160 if i else 112}" width="{46 if i else 50}" height="{40 if i else 88}" fill="{cor}"/>' if not i else f'<rect x="204" y="152" width="40" height="48" fill="{cor}"/>'
    return (f'<svg viewBox="0 0 340 200" aria-hidden="true"><rect x="20" y="70" width="300" height="130" fill="#fff" stroke="{nv}" stroke-width="3"/>'
            f'<rect x="14" y="26" width="312" height="30" rx="4" fill="{nv}"/>{lis}{janela}{porta}{cruz}<path d="M0 199 H340" stroke="#C9D1DB" stroke-width="3"/></svg>')

def L_fachadas(x):
    """quem decide: três fachadas de loja e, em cada uma, quem responde por cada decisão"""
    mk = x["mk"]
    linhas = [l.strip() for l in x["corpo"] if l.strip().startswith("|") and not re.match(r"^\|\s*:?-", l.strip())]
    cels = [[c.strip() for c in l.strip("|").split("|")] for l in linhas]
    cab, rows = cels[0], cels[1:]; lojas = cab[1:]
    icd = ["prateleira", "wobbler", "balao", "carrinho"]
    papeis = [("veterin", "vet"), ("balcon", "conversa"), ("recep", "relogio"), ("gerente", "pessoa"), ("dono", "estrela"), ("administr", "checklist"), ("compr", "carrinho")]
    def qic(s):
        s2 = s.lower()
        return next((i for k, i in papeis if k in s2), "pessoa")
    tops = "".join(f'<div class="fc-top c{j}">{fachada_svg(j)}<h3>{inl(l)}</h3></div>' for j, l in enumerate(lojas))
    corpo = ""
    for r, row in enumerate(rows):
        cel = "".join(f'<div class="fc-cel c{j}" data-th="{esc(lojas[j])}"><span class="fc-chip"><span class="fc-ci">{icone(qic(v))}</span>{inl(v)}</span></div>'
                      for j, v in enumerate(row[1:]))
        corpo += f'<div class="fc-row" style="--i:{r}"><div class="fc-lab">{ic(icd[r % 4], "fc-li")}{inl(row[0])}</div>{cel}</div>'
    inner = (f'<div class="fc-cab z">{kick("quem decide")}{h2(x["titulo"])}</div>'
             f'<div class="fc-g z"><div class="fc-tops"><div class="fc-vazio"></div>{tops}</div>{corpo}</div>{lembre(mk, "lb fc-lb z")}')
    return pagina(x, "L-fachadas", inner)

def L_placas(x):
    """postura em campo como placas de trânsito: sempre (verde) e nunca (proibido)"""
    bons, maus = mais_menos(x["corpo"]); I = ics(x["mk"])
    def fila(L, cls, off):
        return "".join(f'<li style="--i:{i + off}"><span class="pq-s {cls}">{ic(I[i + off] if i + off < len(I) else "", "pq-ic")}</span>'
                       f'<span class="pq-poste a"></span><p class="pq-p">{inl(y)}</p><span class="pq-poste b"></span></li>' for i, y in enumerate(L))
    inner = (f'<div class="pq-cab z">{kick("postura em campo")}{h2(x["titulo"])}</div>'
             f'<div class="pq-fila pq-sim z"><h3>Sempre</h3><ol>{fila(bons, "sim", 0)}</ol></div>'
             f'<div class="pq-fila pq-nao z"><h3>Nunca</h3><ol>{fila(maus, "nao", len(bons))}</ol></div>{lembre(x["mk"], "lb pq-lb z")}')
    return pagina(x, "L-placas", inner)

def L_baloes(x):
    """o que pode e o que não pode dizer, em balões de fala; o gato pergunta se pode"""
    mk = x["mk"]; bons, maus = mais_menos(x["corpo"])
    bl = lambda L, c, o: "".join(f'<li class="bp-b {c}" style="--i:{i + o}"><span class="bp-x">{icone("certo" if c == "ok" else "errado")}</span>{inl(y)}</li>' for i, y in enumerate(L))
    inner = (f'<figure class="bp-f z zf">{ft(mk["foto"][0], "ft", "50% 88%", "Gato olhando para a câmera")}'
             f'<span class="bp-pensa" aria-hidden="true">posso falar isso?<i></i><i></i></span></figure>'
             f'<div class="bp-q z">{kick("o limite da conversa")}{h2(x["titulo"])}<div class="bp-g">'
             f'<div><h3 class="bp-h ok">Pode</h3><ul>{bl(bons, "ok", 0)}</ul></div>'
             f'<div><h3 class="bp-h no">Não pode</h3><ul>{bl(maus, "no", len(bons))}</ul></div></div>{lembre(mk)}</div>')
    return pagina(x, "L-baloes", inner, sem_rh=True)

def prateleira_svg():
    nv, vd, az, ci, cz = "#072047", "#10AD31", "#007CC1", "#20D5F2", "#C9CED6"
    def cxs(x0, y_base, cores, w=40, hs=(78, 70, 84, 74, 80, 72)):
        out = ""; xx = x0
        for k, c in enumerate(cores):
            hh = hs[k % len(hs)]; out += f'<rect x="{xx}" y="{y_base - hh}" width="{w}" height="{hh}" rx="3" fill="{c}"/>'
            if c != cz: out += f'<rect x="{xx + 6}" y="{y_base - hh + 12}" width="{w - 12}" height="7" rx="2" fill="#fff" opacity=".75"/>'
            xx += w + 5
        return out
    prats = (210, 350, 490, 630)
    prod = (cxs(80, 210, [vd, vd, vd, cz, cz]) + cxs(340, 210, [ci, ci, ci, cz, cz]) +
            cxs(80, 350, [vd, vd, vd, vd, cz], hs=(96, 100, 92, 98)) + cxs(340, 350, [ci, ci, ci, ci, cz], hs=(96, 100, 92, 98)) +
            cxs(80, 490, [az, az, az, cz, cz]) + cxs(340, 490, [az, az, cz, cz]) +
            cxs(80, 630, [az, cz], hs=(60, 56)) + cxs(340, 630, [cz], hs=(58,)))
    return (f'<svg class="pi-svg" viewBox="0 0 640 720" aria-hidden="true">'
            f'<rect x="60" y="232" width="566" height="118" rx="4" fill="#FFF1BF"/><text x="610" y="302" text-anchor="middle" class="pi-zq" transform="rotate(-90 610 302)">zona mágica</text>'
            f'<rect x="56" y="90" width="12" height="570" rx="3" fill="#C9D1DB"/><rect x="572" y="90" width="12" height="570" rx="3" fill="#C9D1DB"/>'
            f'<rect x="196" y="28" width="248" height="46" rx="8" fill="{nv}"/><text x="320" y="59" text-anchor="middle" class="pi-tt">farmácia</text>'
            f'{prod}' + "".join(f'<rect x="56" y="{y}" width="528" height="14" rx="3" fill="#9AA4B2"/>' for y in prats) +
            f'<path d="M320 96 V660" stroke="{nv}" stroke-width="3" stroke-dasharray="9 8"/>'
            f'<text x="190" y="114" text-anchor="middle" class="pi-pet">cão</text><text x="452" y="114" text-anchor="middle" class="pi-pet">gato</text>'
            f'<path d="M28 120 V600" stroke="{nv}" stroke-width="3"/><path d="M18 586 L28 604 L38 586" fill="none" stroke="{nv}" stroke-width="3" stroke-linecap="round"/>'
            f'<g transform="translate(70 690)"><rect width="18" height="18" rx="3" fill="{vd}"/><text x="26" y="15" class="pi-lg">pulga e carrapato</text>'
            f'<rect x="196" width="18" height="18" rx="3" fill="{az}"/><text x="222" y="15" class="pi-lg">vermes</text>'
            f'<rect x="318" width="18" height="18" rx="3" fill="{cz}"/><text x="344" y="15" class="pi-lg">outra marca</text></g></svg>')

def L_prateleira_regras(x):
    """as cinco regras marcadas numa farmácia desenhada"""
    mk = x["mk"]; it = itens(x["corpo"])
    pinos = [(150, 130), (610, 214), (28, 380), (276, 300), (320, 152)]
    pins = "".join(f'<span class="pi-pin" style="left:{px / 6.4:.2f}%;top:{py / 7.2:.2f}%;--i:{i}">{i + 1}</span>' for i, (px, py) in enumerate(pinos))
    lis = "".join(f'<li style="--i:{i}"><span class="pi-n">{i + 1}</span><div><b>{inl(t)}</b><p>{inl(d)}</p></div></li>' for i, (t, d) in enumerate(it))
    inner = (f'<figure class="pi-f z"><div class="pi-cx">{prateleira_svg()}{pins}</div></figure>'
             f'<div class="pi-q z">{kick("cinco regras")}{h2(x["titulo"])}<ol class="pi-l">{lis}</ol>{nota_sf(mk, "sf-nota pi-sf")}</div>')
    return pagina(x, "L-prateleira-regras", inner)

# ------------------------------------------------------------------ v10 · ajustes da reunião de 04/12
def L_objetivo(x):
    """para que serve o guia: texto institucional curto e o que ele orienta, sem personagem"""
    mk = x["mk"]; it = itens(x["corpo"]); I = ics(mk)
    lead = [l.strip() for l in x["corpo"] if l.strip() and not l.strip().startswith("**")]
    lis = "".join(f'<li style="--i:{i}">{ic(I[i] if i < len(I) else "", "ob-ic")}<div><b>{inl(t)}</b><p>{inl(d)}</p></div></li>' for i, (t, d) in enumerate(it))
    inner = (f'<div class="ob-l z"><img class="ob-logo" src="assets/marca/logo-negativo.svg" alt="Ourofino Saúde Animal" width="220" height="37">'
             f'{h2(x["titulo"])}<p class="ob-lead">{inl(lead[0]) if lead else ""}</p>{B.animais_geo("geo ob-geo")}</div>'
             f'<div class="ob-r z"><p class="ob-k">O guia orienta você a</p><ol class="ob-lista">{lis}</ol></div>')
    return pagina(x, "L-objetivo", inner, sem_rh=True)

def L_dois_dias(x):
    """os dois tipos de visita: gestão de loja e abordagem"""
    mk = x["mk"]; it = itens(x["corpo"]); I = ics(mk)
    # reunião de 11/12: três lojas ou mais nos dias de gestão; uma loja no dia de abordagem
    vis = [f'<span class="dd2-lojas">{icone("loja") * 3}<em>+</em></span>',
           f'<span class="dd2-lojas">{icone("loja")}<em>+</em>{icone("pessoas")}</span>']
    pts = [mk.get("ponto1", []), mk.get("ponto2", [])]
    SEM = [("dom", "D"), ("seg", "S"), ("ter", "T"), ("qua", "Q"), ("qui", "Q"), ("sex", "S"), ("sab", "S")]
    def semana(i):
        on = ((mk.get(f"dias{i + 1}") or [""])[0]).split()
        if not on: return ""
        dias = "".join(f'<i class="{"on" if k in on else ""}" title="{k}">{l}</i>' for k, l in SEM)
        lj = (mk.get(f"lojas{i + 1}") or [""])[0]
        return (f'<div class="dd2-quando"><span class="dd2-sem" aria-label="dias: {esc(", ".join(on))}">{dias}</span>'
                f'{f"<b>{inl(lj)}<sup>*</sup></b>" if lj else ""}</div>')
    cards = "".join(f'<div class="dd2-c c{i}"><div class="dd2-topo">{ic(I[i] if i < len(I) else "", "dd2-ic")}<span class="dd2-tag">tipo {i + 1}</span>{vis[i] if i < 2 else ""}</div>'
                    f'{semana(i)}<h3>{inl(t)}</h3><p>{inl(d)}</p><ul class="dd2-pts">{"".join(f"<li>{inl(q)}</li>" for q in (pts[i] if i < 2 else []))}</ul></div>'
                    for i, (t, d) in enumerate(it[:2]))
    obs = f'<p class="dd2-obs z"><sup>*</sup> {inl(mk["obs"][0])}</p>' if mk.get("obs") else ""
    inner = f'<div class="dd2-cab z">{h2(x["titulo"])}</div><div class="dd2-g z">{cards}</div>{obs}{post_it(mk, cls="post dd2-post z")}'
    return pagina(x, "L-dois-dias", inner)

def L_relatorio(x):
    """depois da visita: os três passos, o que o relatório registra e o modelo para baixar"""
    mk = x["mk"]; it = itens(x["corpo"])
    blocos = [[q.strip() for q in b.split("|")] for b in mk.get("bloco", [])]
    passos = "".join(f'<li><span class="rl-n">{i + 1}</span><div><b>{inl(t)}</b><p>{inl(d)}</p></div></li>' for i, (t, d) in enumerate(it))
    linhas = "".join(f'<li style="--i:{i}"><span class="rl-ic">{icone(b[0]) if b[0] in ICONES else ""}</span><div><b>{esc(b[1])}</b>'
                     f'<small>{esc(b[2]) if len(b) > 2 else ""}</small></div><i class="rl-ck" aria-hidden="true"></i></li>' for i, b in enumerate(blocos))
    href, _, rot = [q.strip() for q in (mk.get("baixar") or [""])[0].partition("|")]
    botao = f'<a class="bt rl-bt" href="{esc(href)}" download><span class="rl-seta">{icone("seta")}</span>{esc(rot or "Baixar o modelo")}</a>' if href else ""
    ahref, _, arot = [q.strip() for q in (mk.get("app") or [""])[0].partition("|")]
    if ahref: botao = f'<div class="rl-bts">{botao}<a class="bt claro rl-app" href="{esc(ahref)}" target="_blank" rel="noopener">{icone("tablet")}{esc(arot or "Ver o app")}</a></div>'
    camera = ('<div class="rl-cam" aria-hidden="true"><span class="rl-cam-t"><i></i>Foto depois · do mesmo lugar</span>'
              '<span class="rl-cam-c"><i></i><i></i><i></i><i></i></span><span class="rl-cam-b"><i></i></span></div>')
    inner = (f'<figure class="rl-f z zf">{ft(mk["foto"][0], "ft", "50% 50%", "Prateleira montada com produtos Ourofino, vista pela câmera do celular")}{camera}</figure>'
             f'<div class="rl-q z">{h2(x["titulo"])}<ol class="rl-passos">{passos}</ol>{botao}{post_it(mk, cls="post rl-post")}</div>'
             f'<div class="rl-tel z"><div class="rl-tela"><div class="rl-tt"><b>Relatório da visita</b><span>o que registrar em cada loja</span></div>'
             f'<ol class="rl-l">{linhas}</ol></div></div>')
    return pagina(x, "L-relatorio", inner, sem_rh=True)

def L_dia_inteiro(x):
    """dia de abordagem (script oficial PRO Trade, 08/12): uma loja o dia todo; a linha do dia em sete passos,
    com a conversa com o tutor e o apoio à equipe como o centro do dia; à esquerda, as oportunidades extras e a Pílula"""
    mk = x["mk"]; it = itens(x["corpo"]); I = ics(mk)
    centro = (4, 5)   # passos 5 e 6: o que pesa em cada tipo de dia
    tom = (mk.get("tom") or ["azul"])[0]; k_ = (mk.get("k") or ["uma loja, o dia todo"])[0]
    def passo(i, t, d, cls="di-p"):
        return (f'<li class="{cls}" style="--i:{i}"><span class="di-b">{ic(I[i] if i < len(I) else "", "di-ic")}<span class="di-n">{i + 1}</span></span>'
                f'<div><b>{inl(t)}</b><p>{inl(d)}</p></div></li>')
    lis = ""
    for i, (t, d) in enumerate(it):
        if i == centro[0]:
            grupo = "".join(passo(k, *it[k], cls="di-p di-c") for k in centro if k < len(it))
            lis += f'<li class="di-grupo" style="--i:{i}"><span class="di-tag">o centro do dia</span><ol>{grupo}</ol></li>'
        elif i in centro: continue
        else: lis += passo(i, t, d)
        if i == 0: lis += f'<li class="di-entra" style="--i:{i}"><span>{icone("loja")}entrada na loja</span></li>'   # o preparo vem antes de entrar
    extras = [[q.strip() for q in e.split("|")] for e in mk.get("extra", [])]
    xl = "".join(f'<li>{ic(e[0], "di-xic")}<div><b>{inl(e[1])}</b><p>{inl(e[2]) if len(e) > 2 else ""}</p></div></li>' for e in extras)
    sol = ('<svg class="di-sol" viewBox="0 0 120 60" aria-hidden="true"><path d="M6 56 A54 54 0 0 1 114 56" fill="none" stroke="currentColor" '
           'stroke-width="2.5" stroke-dasharray="5 7"/><circle cx="60" cy="8" r="7"/><path d="M2 58 H118" stroke="currentColor" stroke-width="2.5"/></svg>')
    inner = (f'<div class="di-q z">{h2(x["titulo"])}<p class="di-lead">{inl(mk["lead"][0]) if mk.get("lead") else ""}</p>'
             f'<div class="di-extra"><p class="di-xt">Oportunidades extras</p><ul>{xl}</ul></div>{nota_sf(mk, "sf-nota di-sf")}</div>'
             f'<div class="di-linha z"><p class="di-k">{sol}<span>{esc(k_)}</span></p><ol class="di-l">{lis}</ol></div>')
    return pagina(x, f"L-dia-inteiro di-{tom}", inner)

# ------------------------------------------------------------------ v11 · rodada de ajustes da etapa 1 (04/12, tarde)
PATA = ('<svg viewBox="0 0 24 24" aria-hidden="true"><ellipse cx="12" cy="15.6" rx="5.3" ry="4.5"/>'
        '<circle cx="5.3" cy="9.7" r="2.35"/><circle cx="9.4" cy="5.5" r="2.45"/><circle cx="14.6" cy="5.5" r="2.45"/><circle cx="18.7" cy="9.7" r="2.35"/></svg>')

def L_impulso(x):
    """por que a venda se decide na frente da prateleira: dado brasileiro em cem patas e o que leva o tutor à loja"""
    mk = x["mk"]; it = itens(x["corpo"]); I = ics(mk)
    lead = [l.strip() for l in x["corpo"] if l.strip() and not l.strip().startswith("**")]
    num, _, cap = [q.strip() for q in mk["dado"][0].partition("|")]
    n = int(re.search(r"\d+", num).group(0))
    patas = "".join(f'<i class="{"on" if k < n else ""}" style="--k:{k}">{PATA}</i>' for k in range(100))
    lis = "".join(f'<li style="--i:{i}">{ic(I[i] if i < len(I) else "", "im-ic")}<div><b>{inl(t)}</b><span>{inl(d)}</span></div></li>' for i, (t, d) in enumerate(it))
    d2n, _, d2t = [q.strip() for q in (mk.get("dado2") or ["|"])[0].partition("|")]
    dado2 = f'<p class="im-d2"><b>{esc(d2n)}</b><span>{inl(d2t)}<sup>2</sup></span></p>' if d2n else ""
    fecho = f'<p class="im-fecho">{inl(lead[1])}</p>' if len(lead) > 1 else ""
    fontes = "".join(f'<span><sup>{i + 1}</sup> Fonte: {inl(f)}</span>' for i, f in enumerate(mk.get("fonte", [])))
    inner = (f'<div class="im-dado z"><p class="im-num">{esc(num)}<sup>1</sup></p><p class="im-cap">{inl(cap)}</p>'
             f'<div class="im-patas" aria-hidden="true">{patas}</div></div>'
             f'<div class="im-q z">{h2(x["titulo"])}<p class="im-lead">{inl(lead[0]) if lead else ""}</p>'
             f'<p class="im-k">O que leva o Responsável Pet à loja</p><ul class="im-l">{lis}</ul>{fecho}{dado2}</div>'
             f'<p class="nf im-nf z">{fontes}</p>')
    return pagina(x, "L-impulso", inner, "navy")

def L_caminho(x):
    """o caminho do produto em quatro fotos ligadas por linhas: sell-in (Ourofino vende), sell-out (distribuidor vende para a loja), sell-out efetivo (loja vende para o tutor)"""
    mk = x["mk"]
    nos = [("v6-fabrica-wellpet", "Ourofino", "fabrica e vende"), ("v6-cam-distribuidor", "Distribuidor", "compra, guarda e revende"),
           ("v6-loja-real", "Loja", "expõe e vende"), ("v6-cam-casa", "Responsável Pet", "leva para casa")]
    xs = [230, 610, 990, 1370]; Y = 556; R = 92
    bolas = "".join(f'<li class="cm-no n{i}" style="left:{xs[i]}px;top:{Y}px;--i:{i}"><span class="cm-foto">{ft(f, "ft", "50% 45%", t, "220px")}</span>'
                    f'<b>{t}</b><small>{s_}</small></li>' for i, (f, t, s_) in enumerate(nos))
    def seta(x0, x1, cls):
        return f'<path class="cm-ln {cls}" d="M{x0 + R + 10} {Y} H{x1 - R - 16}"/><path class="cm-pt {cls}" d="M{x1 - R - 20} {Y - 9} L{x1 - R - 6} {Y} L{x1 - R - 20} {Y + 9}"/>'
    arco = f'M{xs[0]} {Y - R - 10} C{xs[0] + 60} {Y - 250}, {xs[2] - 60} {Y - 250}, {xs[2]} {Y - R - 14}'
    svg = (f'<svg class="cm-svg z" viewBox="0 0 1600 900" aria-hidden="true">'
           f'{seta(xs[0], xs[1], "c-in")}{seta(xs[1], xs[2], "c-out")}{seta(xs[2], xs[3], "c-ef")}'
           f'<path class="cm-ln c-in cm-arco" d="{arco}"/><path class="cm-pt c-in" d="M{xs[2] - 14} {Y - R - 30} L{xs[2]} {Y - R - 12} L{xs[2] + 8} {Y - R - 34}"/></svg>')
    # v14: os nomes das vendas seguem o treinamento PRO Trade (sell-in, sell-out e sell-out efetivo)
    pil = (f'<span class="cm-pil c-in z" style="left:{(xs[0] + xs[1]) // 2}px;top:{Y - 44}px">sell in</span>'
           f'<span class="cm-pil c-out z" style="left:{(xs[1] + xs[2]) // 2}px;top:{Y - 44}px">sell out</span>'
           f'<span class="cm-pil c-ef z" style="left:{(xs[2] + xs[3]) // 2}px;top:{Y - 44}px">sell through</span>'
           f'<span class="cm-pil c-in cm-pil-arco z" style="left:{(xs[0] + xs[2]) // 2}px;top:{Y - 214}px">canal direto · sell in</span>')
    defs = (f'<div class="cm-defs z"><p class="c-in"><b>Sell in</b> é a venda <em>da Ourofino</em> para o distribuidor ou direto para a loja.</p>'
            f'<p class="c-out"><b>Sell out</b> é a venda <em>do distribuidor para a loja</em>. O produto entra na loja.</p>'
            f'<p class="c-ef"><b>Sell through</b> é a venda <em>da loja para o Responsável Pet</em>: o giro. O produto sai.</p></div>')
    inner = (f'<div class="cm-cab z">{h2(x["titulo"])}<div class="cm-txt">{B.md(x["corpo"])}</div></div>'
             f'{nota_sf(mk, "cm-post z")}{svg}{pil}<ol class="cm-nos z">{bolas}</ol>{defs}')
    return pagina(x, "L-caminho", inner)

def L_situacoes(x):
    """a chegada em quatro situações de loja, só com os balões: cada loja reage de um jeito"""
    sits = []
    for l in x["linhas"]:
        l = l.strip()
        if l.startswith("@sit "): sits.append([l[5:].strip(), []]); continue
        if not l or l.startswith("@") or ":" not in l or not sits: continue
        q, _, f = l.partition(":"); qq = q.strip().lower()
        if qq not in ("você", "voce", "loja"): continue
        sits[-1][1].append((qq != "loja", f.strip().strip(chr(34)).strip("“”")))
    cards = ""
    for i, (t, falas) in enumerate(sits):
        bl = "".join(f'<div class="st-b{" eu" if eu else ""}" style="--k:{k}"><span>{"Você" if eu else "Loja"}</span><p>{inl(f)}</p></div>' for k, (eu, f) in enumerate(falas))
        cards += f'<div class="st-c c{i}" style="--i:{i}"><p class="st-t"><i>{i + 1}</i>{inl(t)}</p><div class="st-chat">{bl}</div></div>'
    nota = nota_sf(x["mk"], "st-pil z")
    inner = f'<div class="st-cab z">{h2(x["titulo"])}<p class="st-lead">{inl(x["mk"]["lead"][0]) if x["mk"].get("lead") else ""}</p></div><div class="st-g z">{cards}</div>{nota}'
    return pagina(x, "L-situacoes", inner)

# ------------------------------------------------------------------ v18 · ajustes da etapa 1 pedidos em 11/12
def L_trade(x):
    """o que é trade marketing: a frase da Ourofino, o encontro de marketing e vendas e os três porquês embaixo"""
    mk = x["mk"]; it = itens(x["corpo"]); I = ics(mk)
    lead = [l.strip() for l in x["corpo"] if l.strip() and not l.strip().startswith("**")]
    frase = re.sub(r"\[(.+?)\]", r"<em>\1</em>", esc(mk["frase"][0]))
    g = lambda k: inl((mk.get(k) or [""])[0])
    venn = ('<svg class="td-svg" viewBox="0 0 760 500" aria-hidden="true"><defs><clipPath id="tdc"><circle cx="250" cy="250" r="238"/></clipPath></defs>'
            '<circle class="td-c1" cx="250" cy="250" r="238"/><circle class="td-c2" cx="510" cy="250" r="238"/>'
            '<circle class="td-c3" cx="510" cy="250" r="238" clip-path="url(#tdc)"/></svg>')
    cols = "".join(f'<li style="--i:{i}">{ic(I[i] if i < len(I) else "", "td-ic")}<div><b>{inl(t)}</b><p>{inl(d)}</p></div></li>' for i, (t, d) in enumerate(it))
    inner = (f'<div class="td-q z">{h2(x["titulo"])}<p class="td-frase">{frase}</p><p class="td-lead">{inl(lead[0]) if lead else ""}</p></div>'
             f'<div class="td-venn z">{venn}<div class="td-t td-m"><b>Marketing</b><span>{g("marketing")}</span></div>'
             f'<div class="td-t td-v"><b>Vendas</b><span>{g("vendas")}</span></div><div class="td-t td-x"><b>Trade marketing</b><span>{g("trade")}</span></div></div>'
             f'<ul class="td-l z">{cols}</ul>')
    return pagina(x, "L-trade", inner)

def L_glossario(x):
    """as palavras do trade em dez figurinhas; as três vendas usam as mesmas cores do caminho do produto, na página seguinte"""
    I = ics(x["mk"]); cores = ["verde", "azul", "navy", "ciano", "verde", "azul", "ciano", "navy", "verde", "azul"]; rots = [-1, .7, -.6, .9, -.8, .8, -.7, 1, -.9, .6]
    cards = []
    for l in x["corpo"]:
        mm = re.match(r"\*\*(.+?)\*\*\s*(?:_(.+?)_)?\s*·\s*(.*)", l.strip())
        if not mm: continue
        n = len(cards)
        cards.append(f'<li class="gl-c c-{cores[n % 10]}" style="--r:{rots[n % 10]}deg;--i:{n}">{ic(I[n] if n < len(I) else "", "gl-ic")}'
                     f'<b>{inl(mm.group(1))}</b>{f"<i>{esc(mm.group(2))}</i>" if mm.group(2) else ""}<p>{inl(mm.group(3))}</p></li>')
    return pagina(x, "L-glossario", f'<div class="gl-cab z">{h2(x["titulo"])}</div><ol class="gl-l z">{"".join(cards)}</ol>')

def L_jornadas(x):
    """os dois tipos de dia lado a lado, cada um na sua trilha: início, entrada na loja depois do passo 1, centro do dia e o resultado"""
    mk = x["mk"]
    # casas na trilha de cada painel (coordenadas do painel, 700 x 560): ida, volta e ida
    P = [(92, 70), (350, 70), (608, 70), (608, 262), (388, 262), (136, 262), (92, 462)]
    via = "M92 70 H608 C700 70 700 262 608 262 H92 C0 262 0 462 92 462 H250"
    def painel(n):
        nome, dias, lojas, fim = [q.strip() for q in mk[f"lado{n}"][0].split("|")]
        ps = [[q.strip() for q in p.split("|")] for p in mk[f"p{n}"]]
        casas = ""
        for i, p in enumerate(ps):
            cx, cy = P[i]; forte = i in (4, 5)
            casas += (f'<li class="jn-p{" jn-f" if forte else ""}" style="left:{cx}px;top:{cy}px;--i:{i}"><span class="jn-b">{ic(p[0], "jn-ic")}<i>{i + 1}</i></span>'
                      f'<b>{inl(p[1])}</b>{f"<small>{inl(p[2])}</small>" if len(p) > 2 else ""}</li>')
        return (f'<div class="jn-c jn-{n} z"><div class="jn-cab"><h3>{inl(nome)}</h3><p><span>{esc(dias)}</span><span>{esc(lojas)}</span></p></div>'
                f'<div class="jn-mapa"><svg class="jn-via" viewBox="0 0 700 560" aria-hidden="true"><path class="jn-v1" d="{via}"/><path class="jn-v2" d="{via}"/>'
                f'<path class="jn-sv" d="M474 59 l11 11 l-11 11 M664 160 l11 11 l11 -11 M509 251 l-11 11 l11 11 M14 356 l11 11 l11 -11"/></svg>'
                f'<span class="jn-entra">{icone("loja")}entrada na loja</span><span class="jn-centro">o centro do dia</span><ol>{casas}</ol>'
                f'<p class="jn-fim">{icone("estrela")}<span><small>resultado do dia</small>{inl(fim)}</span></p></div></div>')
    return pagina(x, "L-jornadas", f'<div class="jn-t z">{h2(x["titulo"])}</div>{painel(1)}{painel(2)}')

# ================================================================== etapa 2 refeita em 14/12 (gôndola, MPDV e jornada do shopper)
# as gôndolas são montadas com as embalagens reais (gondola.py); concorrente é sempre embalagem branca
FT = G.FONTE

def rodape(mk, marca=""):
    """fonte do dado no pé da página, pequena, ao lado do número da página"""
    return f'<p class="nf nf-rod z">{marca and f"<sup>{marca}</sup> "}Fonte: {inl(mk["fonte"][0])}</p>' if mk.get("fonte") else ""

def partes3(corpo):
    """linhas **Nome** · a · b · c  ->  [(nome, [a, b, c])]"""
    out = []
    for l in corpo:
        mm = re.match(r"\*\*(.+?)\*\*\s*·\s*(.*)", l.strip())
        if mm: out.append((mm.group(1), [p.strip() for p in mm.group(2).split(" · ")]))
    return out

def prosa(corpo):
    return [l for l in corpo if l.strip() and not l.strip().startswith(("**", "+", "-", "|"))]

def L_waffle(x):
    mk = x["mk"]; partes = [(int(p.split("|")[0]), p.split("|")[1].strip()) for p in mk["parte"]]
    cores = ["#072047", "#007CC1", "#20D5F2", "#C9CED6", "#10AD31"]
    cel = ""; cum = 0; legs = ""
    for i, (v, t) in enumerate(partes):
        cel += "".join(f'<i style="background:{cores[i]};--n:{cum + j}"></i>' for j in range(v))
        legs += f'<li style="left:{cum}%;width:{max(v, 11)}%"><b style="color:{cores[i] if i not in (2, 3) else "#072047"}">{v}</b><span>{esc(t)}</span></li>'
        cum += v
    inner = (f'<div class="wf-cab z">{h2(x["titulo"])}<p class="wf-con">{inl(mk["conceito"][0])}</p></div>'
             f'<div class="wf-txt z">{txt(x["corpo"])}{nota_sf(mk, "wf-pil")}</div>'
             f'<p class="wf-d z">{inl(mk["dado"][0])}<sup>1</sup></p><div class="wf-g z" aria-hidden="true">{cel}</div><ol class="wf-leg z">{legs}</ol>{rodape(mk, "1")}')
    return pagina(x, "L-waffle", inner)

def L_quatro_pontos(x):
    """uma prateleira corrida com produtos reais; cada trecho mostra um dos quatro pontos, com o texto embaixo, fora da imagem"""
    mk = x["mk"]; it = itens(x["corpo"]); e = 9; w = 1408 / e / 4; H = 25
    trechos = [("wellpet-a wellpet-d wellpet-c wellpet-b", 1.36), ("bris-shampoo bris-spray bris-serum dermotrat", 1.2), ("topdog-a^2 topdog-b^2", 1.42), ("plenipil-snacks uree longil", 1.5)]
    s = f'<rect width="1408" height="{H * e}" fill="#E9EEF3"/>'
    for j, (t, k) in enumerate(trechos): s += G.prateleira(j * w, H, w, t, e, k, folga=1.0)[0]
    s += "".join(f'<path d="M{j * 352} 0 V{(H + 3.2) * e}" stroke="#fff" stroke-width="10"/>' for j in (1, 2, 3))
    cores = ["#10AD31", "#007CC1", "#0BA9C4", "#072047"]
    lis = "".join(f'<li style="--c:{cores[i]};--i:{i}"><span>{i + 1}</span><b>{inl(t)}</b><p>{inl(d)}</p></li>' for i, (t, d) in enumerate(it))
    inner = (f'<div class="qp-cab z">{h2(x["titulo"])}</div>{nota_sf(mk, "qp-pil z")}'
             f'<figure class="qp-f z">{G.svg(1408, (H + 3.2) * e, s, "Prateleira com WellPet, Linha Bris, Top Dog e suplementos, todos de frente para o corredor")}</figure><ol class="qp-l z">{lis}</ol>')
    return pagina(x, "L-quatro-pontos", inner)

def L_diagrama_lateral(x):
    mk = x["mk"]; fid = mk["fig"][0].split()[0]
    ps = [[y.strip() for y in p.split("|", 1)] for p in mk.get("passo", [])]
    passos = "".join(f'<li><span>{i + 1}</span><p><b>{inl(a)}</b> {inl(b)}</p></li>' for i, (a, b) in enumerate(ps))
    inner = (f'<div class="dl-q z">{h2(x["titulo"])}{txt(x["corpo"])}{nota_sf(mk)}</div>'
             f'<figure class="dl-f z"><div class="dg-caixa">{B.diagrama(fid)}</div><ol class="dl-p">{passos}</ol></figure>')
    return pagina(x, "L-diagrama-lateral", inner, "n1")

def L_dois_conceitos(x):
    """frenteamento e blocagem em dois quadros, cada um com o errado e o certo desenhados com produto real"""
    mk = x["mk"]; it = itens(x["corpo"]); e = 8; W = 664
    pts = {}
    for l in x["corpo"]:
        if l.strip().startswith("+"):
            a, b = [y.strip() for y in l.strip()[1:].split("|", 1)]; pts.setdefault(a, []).append(b)
    def cena(a, b, ka, kb, wa, rot):
        w = W / e; wb = w - wa - 2
        s = f'<rect width="{wa * e}" height="216" fill="#EDF0F4"/><rect x="{(wa + 2) * e}" width="{wb * e}" height="216" fill="#E2F4E6"/>'
        s += G.prateleira(0, 27, wa, a, e, ka, tag=False, trilho=2.4)[0] + G.prateleira(wa + 2, 27, wb, b, e, kb, tag=False, trilho=2.4)[0]
        mk_ = lambda cx, cor, d: f'<circle cx="{cx}" cy="28" r="17" fill="{cor}"/><path d="{d}" transform="translate({cx} 28)" fill="none" stroke="#fff" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>'
        s += mk_(28, "#C2392D", "M-6 -6 L6 6 M6 -6 L-6 6") + mk_((wa + 2) * e + 28, "#10AD31", "M-8 0 L-2 6 L8 -6")
        return G.svg(W, 236, s, rot)
    c1 = cena("banni! banni3-a! banni3-b! banni! banni3-a!", "banni banni3-a banni3-b", 1.12, 1.36, 30, "À esquerda, embalagens de lado; à direita, as mesmas embalagens com a identificação voltada para o corredor")
    c2 = cena("wellpet-a conc:A:6x12 topdog-b wellpet-c", "wellpet-a wellpet-d wellpet-c wellpet-b wellpet-e", 1.05, 1.24, 37, "À esquerda, linhas misturadas com o concorrente; à direita, o WellPet agrupado em um único bloco")
    cs = "".join(f'<article class="dc-c" style="--i:{j}"><figure>{[c1, c2][j]}</figure><div class="dc-t"><h3>{inl(t)}</h3><p>{inl(d)}</p><ul>' + "".join(f'<li>{icone("certo")}<span>{inl(b)}</span></li>' for b in pts.get(t, [])) + "</ul></div></article>"
                 for j, (t, d) in enumerate(it))
    inner = f'<div class="dc-cab z">{h2(x["titulo"])}</div><div class="dc-g z">{cs}</div>{nota_sf(mk, "dc-pil z")}'
    return pagina(x, "L-dois-conceitos", inner)

def L_blocagens(x):
    mk = x["mk"]; it = itens(x["corpo"]); e = 4.7; w = 84; n = 4; vao = 27; topo = 4; alt = topo + n * vao + 8
    vert = ["wellpet-a wellpet-d wellpet-c // topdog-a^2 topdog-a^2 // plenipil-snacks uree", "wellpet-c wellpet-b wellpet-e // topdog-b^2 topdog-b^2 // longil seren-snacks",
            "wellpet-e wellpet-a wellpet-d // topdog-c^2 topdog-c^2 // imunees kardio", "wellpet-b wellpet-c wellpet-a // topdog-a^2 topdog-b^2 // uree plenipil-snacks"]
    hor = ["wellpet-a*2 wellpet-d*2 wellpet-c*2 wellpet-b*2 wellpet-e", "plenipil-snacks uree longil seren-snacks imunees kardio plenipil-snacks", "banni banni3-a banni3-b banni banni3-a", "topdog-a^2 topdog-a^2 topdog-b^2 topdog-c^2"]
    def gond(linhas, k, rot, colunas):
        s = G.movel(1.6, 0, w, alt, e, pe=8, topo=topo)
        if colunas:
            for j, c in enumerate(("#FCE4EF", "#FDF0D8", "#DFF5F4")): s += f'<rect x="{(1.6 + j * w / 3) * e:.1f}" y="{topo * e}" width="{w / 3 * e:.1f}" height="{(alt - topo - 8) * e}" fill="{c}"/>'
        else:
            for j, c in enumerate(("#FCE4EF", "#DFF5F4", "#EAE6F6", "#FDF0D8")): s += f'<rect x="{1.6 * e}" y="{(topo + j * vao) * e}" width="{w * e}" height="{vao * e}" fill="{c}"/>'
        for r, l in enumerate(linhas):
            y = topo + (r + 1) * vao - 3
            if colunas:
                for j, t in enumerate(l.split(" // ")): s += G.prateleira(1.6 + j * w / 3, y, w / 3, t, e, [1.28, .97, 1.5][j], tag=False, trilho=3)[0]
            else: s += G.prateleira(1.6, y, w, l, e, k[r], tag=False, trilho=3)[0]
        return G.svg((w + 3.2) * e, alt * e, s, rot)
    g = [gond(vert, None, "Gôndola com três linhas em colunas: WellPet, Top Dog e suplementos", True),
         gond(hor, [1.38, 1.32, 1.42, 1.4], "Gôndola com uma linha por prateleira: WellPet, suplementos, Banni e Top Dog", False)]
    cs = "".join(f'<article class="bl-c" style="--i:{j}"><figure>{g[j]}</figure><div><h3>{inl(t)}</h3><p>{inl(d)}</p><p class="bl-qd"><b>Quando usar</b>{inl(mk["quando"][j])}</p></div></article>' for j, (t, d) in enumerate(it))
    nn, nt = [s.strip() for s in mk["numero"][0].split("|")]
    inner = (f'<div class="bl-cab z">{h2(x["titulo"])}</div><p class="bl-n z"><b>{esc(nn)}</b><span>{esc(nt)}<sup>1</sup></span></p><div class="bl-g z">{cs}</div>{rodape(mk, "1")}')
    return pagina(x, "L-blocagens", inner)

def pessoa_svg(x, chao, e, cor="#072047"):
    """silhueta de costas, 1,72 m, diante da gôndola"""
    t = lambda a, b: f"{x + a * e:.1f} {chao - b * e:.1f}"
    braco = lambda s: f'<path d="M{t(s * 17, 139)} C{t(s * 21, 126)} {t(s * 22, 112)} {t(s * 21, 82)}" fill="none" stroke="{cor}" stroke-width="{7.4 * e:.1f}" stroke-linecap="round"/>'
    perna = lambda s: f'<path d="M{t(s * 7.6, 84)} L{t(s * 8, 7)}" fill="none" stroke="{cor}" stroke-width="{12 * e:.1f}" stroke-linecap="butt"/><path d="M{t(s * 2, 0)} H{x + s * 15 * e:.1f} C{t(s * 15, 5)} {t(s * 13, 8)} {t(s * 9, 8)} H{x + s * 2 * e:.1f} Z" fill="{cor}"/>'
    return (f'<g><ellipse cx="{x:.1f}" cy="{chao - 160.5 * e:.1f}" rx="{8.6 * e:.1f}" ry="{11 * e:.1f}" fill="{cor}"/><path d="M{t(-4.2, 152)} H{x + 4.2 * e:.1f} V{chao - 143 * e:.1f} H{x - 4.2 * e:.1f} Z" fill="{cor}"/>'
            f'<path d="M{t(-4, 147)} C{t(-9, 145)} {t(-20, 144)} {t(-20.5, 136)} L{t(-14.5, 108)} L{t(-14.5, 80)} H{x + 14.5 * e:.1f} L{t(14.5, 108)} L{t(20.5, 136)} C{t(20, 144)} {t(9, 145)} {t(4, 147)} Z" fill="{cor}"/>{braco(-1)}{braco(1)}{perna(-1)}{perna(1)}</g>')

def L_zona_magica(x):
    mk = x["mk"]; it = itens(x["corpo"]); e = 3.75; W, H = 800, 742; chao = 725; X0, w = 214 / e, 140
    y = lambda cm: chao / e - cm
    s = f'<path d="M0 {chao} H{W}" stroke="#C3CDD8" stroke-width="3"/>' + G.movel(X0, y(188), w, 188, e, pe=9, topo=6)
    s += f'<rect x="{X0 * e}" y="{y(172) * e:.1f}" width="{w * e}" height="{43 * e:.1f}" fill="#BFEBC9"/>'
    linhas = [(152, "conc:A:9x15*3 | wellpet-a*2 wellpet-d*2 wellpet-c wellpet-b wellpet-e // bris-shampoo bris-spray dermotrat | conc:C:7x15*2", 1.17),
              (130.5, "conc:B:8x14*3 | banni banni3-a banni3-b // regepil*2 bris-serum*2 | conc:A:8x14*2", 1.19),
              (106, "conc:C:11x8^2*2 | topdog-a^2 topdog-b^2 topdog-c^2 // prediderm^2 | conc:B:11x8^2", 1.16),
              (80, "conc:A:9x16*4 conc:B:10x15*3 // conc:C:9x16*5", 1.12),
              (52, "conc:B:12x17*5 // conc:A:11x17*5", 1.05), (18, "conc:C:16x21*4 // conc:B:15x21*4", 1.02)]
    for cm, l, k in linhas: s += G.prateleira(X0, y(cm), w, l, e, k, tag=False, trilho=3.2)[0]
    xr = (X0 + w + 2.4) * e
    for cm in (170, 130):
        s += f'<path d="M{xr:.1f} {y(cm) * e:.1f} H{xr + 26:.1f}" stroke="#0A7F23" stroke-width="3"/>'
    s += (f'<path d="M{xr + 26:.1f} {y(170) * e:.1f} V{y(130) * e:.1f}" stroke="#0A7F23" stroke-width="3"/>')
    s += pessoa_svg(96, chao, e) + f'<path d="M142 {y(162) * e:.1f} H{X0 * e - 12:.1f}" stroke="#10AD31" stroke-width="3" stroke-dasharray="2 9" stroke-linecap="round"/>'
    cotas = f'<span class="zm-c" style="top:{y(170) * e / H * 100:.1f}%">1,70 m</span><span class="zm-z" style="top:{y(150) * e / H * 100:.1f}%">Zona<br>mágica</span><span class="zm-c" style="top:{y(130) * e / H * 100:.1f}%">1,30 m</span>'
    lis = "".join(f'<li><b>{inl(t)}</b><p>{inl(d)}</p></li>' for t, d in it)
    inner = (f'<div class="zm-q z">{h2(x["titulo"])}<p class="lead">{inl(" ".join(l.strip() for l in prosa(x["corpo"])))}</p><ul>{lis}</ul></div>'
             f'<figure class="zm-f z">{G.svg(W, H, s, "Gôndola com a faixa de 1,30 m a 1,70 m destacada e os produtos Ourofino nessa altura")}<div class="zm-r">{cotas}</div></figure>{rodape(mk)}')
    return pagina(x, "L-zona-magica", inner)

CATS = [("Antiparasitários", "#10AD31", ["conc:A:8x15*2 | wellpet-a wellpet-d wellpet-c wellpet-b wellpet-e | conc:B:8x15*2", "banni banni3-a banni3-b | conc:C:9x13*3", "conc:B:11x7.5^2 | topdog-a^2 topdog-b^2 topdog-c^2 | conc:A:11x7.5^2"]),
        ("Dermatológicos", "#007CC1", ["bris-shampoo bris-spray bris-serum dermotrat | conc:C:6x16*3 | conc:A:6x15*3", "conc:A:8x14*4 | regepil*2 dermotrat*2", "prediderm^2 prediderm^2 | conc:B:12x7^2*3"]),
        ("Suplementos", "#0BA9C4", ["plenipil-snacks uree longil seren-snacks | conc:B:8x12*4", "conc:C:8x12*3 | imunees kardio | conc:A:8x12*2", "condromax ativi | conc:A:12x9 | conc:C:12x9*2"])]

def L_categorizacao(x):
    mk = x["mk"]; it = itens(x["corpo"]); e = 5.1; w = 88; gap = 4; H = 92; vao = 27
    ks = [[1.2, 1.28, 1.06], [1.2, 1.25, 1.15], [1.32, 1.32, 1.2]]; s = ""
    for j, (nome, cor, linhas) in enumerate(CATS):
        x0 = 2 + j * (w + gap); s += G.movel(x0, 0, w, H, e, pe=3, topo=0)
        s += f'<rect x="{(x0 - 1.6) * e:.1f}" y="0" width="{(w + 3.2) * e:.1f}" height="{8.6 * e:.1f}" fill="{cor}"/><text x="{(x0 + w / 2) * e:.1f}" y="{6 * e:.1f}" font-size="23" font-weight="600" text-anchor="middle" fill="#fff" {FT}>{nome}</text>'
        for r, l in enumerate(linhas): s += G.prateleira(x0, 8.6 + (r + 1) * vao - 2.8, w, l, e, ks[j][r], trilho=3)[0]
    W = (3 * w + 2 * gap + 4) * e
    bs = "".join(f'<li style="--i:{i}">{icone(ic_)}<div><b>{inl(t)}</b><p>{inl(d)}</p></div></li>' for i, ((t, d), ic_) in enumerate(zip(it, ["lupa", "etiqueta", "olho"])))
    inner = (f'<div class="cz2-q z">{h2(x["titulo"])}<p>{inl(" ".join(l.strip() for l in prosa(x["corpo"])))}</p></div><ul class="cz2-b z">{bs}</ul>'
             f'<figure class="cz2-f z">{G.svg(W, H * e, s, "Gôndola com três categorias: antiparasitários, dermatológicos e suplementos, com os produtos Ourofino em bloco e os concorrentes em branco")}</figure>')
    return pagina(x, "L-categorizacao", inner)

def L_cat_compara(x):
    mk = x["mk"]; bons, maus = mais_menos(x["corpo"]); e = 6.4; w = 100; H = 62; vao = 25
    mist = ["wellpet-a conc:B:8x15 plenipil-snacks conc:A:8x14 bris-shampoo topdog-b conc:C:8x15 uree", "conc:A:9x13 banni conc:C:7x14 dermotrat wellpet-c conc:B:8x13 longil banni3-a"]
    cat = [("Antiparasitários", "#10AD31", 46, ["conc:A:8x14 | wellpet-a wellpet-c topdog-b^2", "banni banni3-a | conc:C:8x14"]), ("Dermatológicos", "#007CC1", 25, ["bris-shampoo dermotrat | conc:B:6x15", "regepil | conc:C:7x14"]),
           ("Suplementos", "#0BA9C4", 29, ["plenipil-snacks uree | conc:A:6.5x13", "longil | conc:B:8x13"])]
    s1 = G.movel(1.6, 0, w, H, e, pe=3, topo=0) + f'<rect x="0" y="0" width="{(w + 3.2) * e}" height="{6.5 * e}" fill="#8A97A8"/>'
    for r, l in enumerate(mist): s1 += G.prateleira(1.6, 6.5 + (r + 1) * vao - 1, w, l, e, 1.12, trilho=3, folga=1.4)[0]
    s2 = G.movel(1.6, 0, w, H, e, pe=3, topo=0); cx = 1.6
    for nome, cor, lw, linhas in cat:
        s2 += f'<rect x="{cx * e + (2 if cx > 2 else -1.6 * e):.1f}" y="0" width="{lw * e - 2 + (1.6 * e if cx < 2 or cx > 60 else 0):.1f}" height="{6.5 * e}" fill="{cor}"/><text x="{(cx + lw / 2) * e:.1f}" y="{4.5 * e:.1f}" font-size="17" font-weight="600" text-anchor="middle" fill="#fff" {FT}>{nome}</text>'
        for r, l in enumerate(linhas): s2 += G.prateleira(cx, 6.5 + (r + 1) * vao - 1, lw, l, e, 1.12, trilho=3)[0]
        cx += lw
    W = (w + 3.2) * e
    def lado(cls, tit, sv, pts, sinal):
        return (f'<article class="ck-c {cls}"><h3>{icone(sinal)}{tit}</h3><figure>{sv}</figure><ul>' + "".join(f"<li>{inl(p)}</li>" for p in pts) + "</ul></article>")
    inner = (f'<div class="ck-cab z">{h2(x["titulo"])}</div><div class="ck-g z">'
             + lado("nao", "Não categorizada", G.svg(W, H * e, s1, "Prateleiras com antiparasitários, dermatológicos, suplementos e concorrentes misturados"), maus, "errado")
             + lado("sim", "Categorizada", G.svg(W, H * e, s2, "As mesmas embalagens separadas por categoria, com a Ourofino em bloco"), bons, "certo") + f'</div>{nota_sf(mk, "ck-pil z")}')
    return pagina(x, "L-cat-compara", inner, "n1")

def L_posicao(x):
    mk = x["mk"]; it = itens(x["corpo"]); e = 8.2; w = 100; vao = 27; H = 8 + 3 * vao + 3
    linhas = [("conc:A:9.5x17*2", "wellpet-a wellpet-d wellpet-c wellpet-b wellpet-e", "conc:B:9.5x17*2", 1.2), ("conc:A:9.5x16*2", "banni banni3-a banni3-b", "conc:C:9.5x16*2", 1.3), ("conc:C:15x9^2", "topdog-a^2 topdog-b^2*2 topdog-c^2", "conc:B:15x9^2", .98)]
    s = G.movel(1.6, 0, w, H, e, pe=3, topo=0) + f'<rect x="0" y="0" width="{(w + 3.2) * e}" height="{8 * e}" fill="#10AD31"/><text x="{(1.6 + w / 2) * e}" y="{5.6 * e}" font-size="27" font-weight="600" text-anchor="middle" fill="#fff" {FT}>Antiparasitários</text>'
    s += f'<rect x="{1.6 * e}" y="{8 * e}" width="{w * e}" height="{(vao - 2.8) * e}" fill="#D3F1DA"/>'
    pos = []; LC = 23
    for r, (c1, l, c2, k) in enumerate(linhas):
        y = 8 + (r + 1) * vao - 2.8
        s += G.prateleira(1.6, y, LC, c1, e, 1, trilho=3)[0]; sv, p = G.prateleira(1.6 + LC, y, w - 2 * LC, l, e, k, trilho=3); s += sv; pos.append([q for q in p if q["i"]["tipo"] == "prod"])
        s += G.prateleira(1.6 + w - LC, y, LC, c2, e, 1, trilho=3)[0]
    x1, x2 = (1.6 + LC) * e + 2, (1.6 + w - LC) * e - 2
    s += f'<rect x="{x1:.1f}" y="{8 * e + 7:.1f}" width="{x2 - x1:.1f}" height="{3 * vao * e - 5:.1f}" rx="10" fill="none" stroke="#0A7F23" stroke-width="4" stroke-dasharray="12 8"/>'
    W = (w + 3.2) * e
    b2 = [q for q in pos[2] if q["i"]["sku"] == "topdog-b"][0]
    s += G.pino(x1, 8 * e + (vao * 1.5) * e, 1, "#0A7F23", 21) + G.pino((1.6 + w / 2) * e, 8 * e + 27, 2, "#0A7F23", 21)
    s += G.pino(pos[0][0]["x"] - 4, 8 * e + (vao - 2.8) * e - 40, 3, "#0A7F23", 21) + G.pino(b2["x"] + b2["w"] / 2, b2["y"] - 6, 4, "#0A7F23", 21)
    lis = "".join(f'<li style="--i:{i}"><span>{i + 1}</span><div><b>{inl(t)}</b><p>{inl(d)}</p></div></li>' for i, (t, d) in enumerate(it))
    inner = (f'<figure class="ps-f z">{G.svg(W, H * e, s, "Categoria de antiparasitários com a Ourofino em um bloco central, Produtos Foco na altura dos olhos e concorrentes em branco")}</figure>'
             f'<div class="ps-q z">{h2(x["titulo"])}<ol>{lis}</ol></div>')
    return pagina(x, "L-posicao", inner)

def L_antes_depois(x):
    mk = x["mk"]; e = 8.4; w = 105.7; vao = 26; H = 3 * vao + 4
    antes = [("wellpet-a conc:A:9x15 vazio:15 wellpet-c@90 wellpet-e! wellpet-b! banni", 1.28), ("banni3-b! wellpet-d@90 uree vazio:15 banni3-a@-7 conc:B:9x13 topdog-b", 1.24), ("topdog-c plenipil-snacks conc:A:10x12 topdog-a! vazio:14 longil topdog-b^2", 1.14)]
    depois = [("conc:A:9x15*2 | wellpet-a*2 wellpet-d*2 wellpet-c*2 wellpet-b*2 wellpet-e", 1.2), ("conc:B:9x13 | plenipil-snacks uree longil | banni banni3-a banni3-b", 1.3), ("conc:A:9x12*2 | topdog-a^2 topdog-b^2 topdog-b^2 topdog-c^2", 1.3)]
    def lado(linhas, tag):
        s = G.movel(1.6, 0, w, H, e, pe=4, topo=0); P = []
        for r, (l, k) in enumerate(linhas):
            sv, p = G.prateleira(1.6, (r + 1) * vao - 3, w, l, e, k, trilho=3.4, tag=tag, folga=.6 if tag is True else 1.6); s += sv; P.append(p)
        return s, P
    sa, pa = lado(antes, "parcial"); sd, pd = lado(depois, True); R1 = 19
    meio = lambda p, dy=0: (p["x"] + p["w"] / 2, p["y"] + p["h"] * .5 + dy)
    rail = lambda n: (n * vao - 1.3) * e
    vz = [p for p in pa[0] if p["i"]["tipo"] == "vazio"][0]; sa += G.pino(*meio(vz), 1, "#C2392D", R1)
    sa += G.pino(pa[1][1]["x"] + pa[1][1]["w"] / 2, pa[1][1]["y"] - 14, 2, "#C2392D", R1) + G.pino(pa[2][1]["x"] + pa[2][1]["w"] / 2, pa[2][1]["y"] - 14, 3, "#C2392D", R1) + G.pino(pa[1][1]["x"] + pa[1][1]["w"] / 2, rail(2), 4, "#C2392D", R1)
    sd += G.pino(pd[0][-2]["x"], pd[0][-2]["y"] - 4, 1, "#0A7F23", R1) + G.pino(pd[1][-2]["x"] + pd[1][-2]["w"], pd[1][-2]["y"] - 2, 2, "#0A7F23", R1)
    sd += G.pino(pd[2][-1]["x"], pd[2][-1]["y"] - 2, 3, "#0A7F23", R1) + G.pino(pd[2][-1]["x"] + pd[2][-1]["w"], rail(3), 4, "#0A7F23", R1)
    W = (w + 3.2) * e
    comp = (f'<div class="comp" data-comp><div class="comp-quadro"><div class="comp-b">{G.svg(W, H * e, sd, "Depois: gôndola abastecida, com produtos frenteados, em bloco e com etiquetas")}</div>'
            f'<div class="comp-a">{G.svg(W, H * e, sa, "Antes: gôndola com espaços vazios, embalagens deitadas e linhas misturadas")}</div><div class="comp-linha"><span>{icone("seta")}</span></div>'
            f'<input class="comp-range" type="range" min="0" max="100" value="50" aria-label="Arraste para comparar o antes e o depois"></div></div>')
    trs = ""
    for i, (t, d) in enumerate(itens(x["corpo"])):
        a, b = [y.strip() for y in d.split("|")]
        trs += f'<li style="--i:{i}"><span class="ad-n">{i + 1}</span><div><b>{inl(t)}</b><p class="ad-a">{inl(a)}</p><p class="ad-d">{inl(b)}</p></div></li>'
    inner = (f'<div class="ad-q z">{h2(x["titulo"])}<ol>{trs}</ol>{nota_sf(mk)}</div>'
             f'<div class="ad-r z"><span class="ad-ta">Antes</span><span class="ad-m">arraste para comparar</span><span class="ad-td">Depois</span></div><figure class="ad-f z">{comp}</figure>')
    return pagina(x, "L-antes-depois", inner)

# ------------------------------------------------------------------ MPDV
def mp_img(nome, alt):
    from PIL import Image
    p = f"assets/img/mp/{nome}.webp"; w, h = Image.open(os.path.join(ROOT, p)).size
    return f'<img src="{p}" width="{w}" height="{h}" alt="{esc(alt)}" loading="lazy" decoding="async">'

def L_mpdv(x):
    """catálogo de peças: nome, objetivo e principal aplicação; a grade muda com a quantidade de peças da página"""
    mk = x["mk"]; ini = int(mk["inicio"][0]); ls = [l for l in x["corpo"] if "|" in l]; its = ""
    forma = {5: "col5", 6: "gr3", 4: "gr2" if ini < 10 else "col4"}[len(ls)]
    for i, l in enumerate(ls):
        img, _, d = l.partition("|"); (nome, ps), = partes3([d.strip()]); obj, apl = ps[0], " · ".join(ps[1:])
        its += (f'<li style="--i:{i}" class="mz-{img.strip()}"><figure>{mp_img(img.strip(), nome)}</figure><div><h3><span>{i + ini}</span>{inl(nome)}</h3>'
                f'<p class="mz-o"><b>Objetivo</b>{inl(obj)}</p><p class="mz-a"><b>Principal aplicação</b>{inl(apl)}</p></div></li>')
    inner = f'<div class="mz-cab z">{h2(x["titulo"])}</div><ul class="mz-l z">{its}</ul>'
    return pagina(x, f"L-mpdv mz-{forma}", inner, "n1" if forma in ("gr2", "col4") else "papel")

def L_mpdv_matriz(x):
    mk = x["mk"]; ar = mk["area"]; rows = [[y.strip() for y in l.split("|")] for l in x["corpo"] if "|" in l]
    meio = -(-len(rows) // 2); n = 1; tabs = ""
    for bloco in (rows[:meio], rows[meio:]):
        tr = ""
        for nome, v in bloco:
            cel = "".join(f'<td>{f"<i><span>sim</span></i>" if c == "1" else "<em><span>não</span></em>"}</td>' for c in v.split())
            tr += f'<tr><th scope="row"><span>{n}</span>{inl(nome)}</th>{cel}</tr>'; n += 1
        tabs += f'<table><thead><tr><td></td>{"".join(f"<th scope=col>{esc(a)}</th>" for a in ar)}</tr></thead><tbody>{tr}</tbody></table>'
    inner = f'<div class="mt-cab z">{h2(x["titulo"])}<p>{inl(mk["legenda"][0])}</p></div><div class="mt-g z">{tabs}</div>{nota_sf(mk, "mt-pil z")}'
    return pagina(x, "L-mpdv-matriz", inner)

# ------------------------------------------------------------------ jornada do shopper
def fachada_agro_svg():
    nv = "#072047"; cor = "#072047"
    return (f'<svg viewBox="0 0 340 200" aria-hidden="true"><path d="M20 200 V86 L170 20 L320 86 V200 Z" fill="#fff" stroke="{nv}" stroke-width="3"/><path d="M6 94 L170 22 L334 94" fill="none" stroke="{cor}" stroke-width="13" stroke-linejoin="round"/>'
            f'<rect x="132" y="62" width="76" height="26" rx="13" fill="#10AD31"/><path d="M158 75 h24 M170 66 v18" stroke="#fff" stroke-width="4" stroke-linecap="round"/>'
            f'<rect x="128" y="112" width="84" height="88" fill="#E6F5FA" stroke="{nv}" stroke-width="3"/><path d="M170 112 V200 M128 112 L170 156 L212 112" fill="none" stroke="{nv}" stroke-width="3"/>'
            f'<rect x="42" y="120" width="64" height="46" rx="4" fill="#E6F5FA" stroke="{nv}" stroke-width="3"/><rect x="234" y="120" width="64" height="46" rx="4" fill="#E6F5FA" stroke="{nv}" stroke-width="3"/>'
            f'<rect x="52" y="136" width="16" height="28" fill="#10AD31"/><rect x="74" y="142" width="16" height="22" fill="#007CC1"/><rect x="246" y="138" width="18" height="26" fill="#20D5F2"/><rect x="270" y="142" width="16" height="22" fill="#10AD31"/>'
            f'<path d="M36 200 q4 -24 22 -24 t22 24 Z M60 200 q4 -20 20 -20 t20 20 Z" fill="#E0B75A" stroke="{nv}" stroke-width="2.4"/><path d="M0 199 H340" stroke="#C9D1DB" stroke-width="3"/></svg>')

def L_canais(x):
    mk = x["mk"]; fs = [fachada_svg(0), fachada_svg(1), fachada_agro_svg()]; rot = ["Perfil da loja", "Exposição", "Frentes de trabalho do Trade"]
    cs = "".join(f'<article style="--i:{j}" class="cn-{j}">{fs[j]}<h3>{inl(t)}</h3><dl>' + "".join(f'<dt>{rot[k]}</dt><dd>{inl(p)}</dd>' for k, p in enumerate(ps)) + "</dl></article>" for j, (t, ps) in enumerate(partes3(x["corpo"])))
    inner = f'<div class="cn-cab z">{h2(x["titulo"])}<p>{inl(mk["lead"][0])}</p></div><div class="cn-g z">{cs}</div>{rodape(mk)}'
    return pagina(x, "L-canais", inner, "n1")

def L_jornada_etapas(x):
    mk = x["mk"]; I = ["calendario", "alerta", "lupa", "conversa", "carrinho", "coracao"]; ps = partes3(x["corpo"])
    xs = [60 + j * 257.6 for j in range(6)]; ys = [78, 40, 78, 40, 78, 40]
    d = f"M0 90 C20 86 40 {ys[0]} {xs[0]} {ys[0]} " + " ".join(f"S{xs[j] - 110:.0f} {ys[j]} {xs[j]:.0f} {ys[j]}" for j in range(1, 6)) + " S1400 60 1408 64"
    li = "".join(f'<li style="--i:{j}"><span class="je-b" style="top:{ys[j] - 38}px">{ic(I[j], "je-ic")}</span><h3><i>{j + 1}</i>{inl(t)}</h3><p>{inl(a)}</p><div class="je-t"><b>Apoio do Trade</b>{inl(b)}</div></li>' for j, (t, (a, b)) in enumerate(ps))
    inner = (f'<div class="je-cab z">{h2(x["titulo"])}</div><svg class="je-p z" viewBox="0 0 1408 120" aria-hidden="true"><path d="{d}" fill="none" stroke="#10AD31" stroke-width="5" stroke-dasharray="1 13" stroke-linecap="round"/></svg>'
             f'<ol class="je-l z">{li}</ol>{rodape(mk)}')
    return pagina(x, "L-jornada-etapas", inner)

def L_destino_descoberta(x):
    mk = x["mk"]; it = itens(x["corpo"])
    ic1 = ["vet", "seta", "conversa", "carrinho"]; ic2 = ["casa", "loja", "wobbler", "carrinho"]
    def trilha(cls, t, d, passos, ics_, trade, svg_):
        li = "".join(f'<li style="--i:{j}">{ic(ics_[j], "dz-ic")}<span>{inl(p)}</span></li>' for j, p in enumerate(passos))
        return (f'<section class="dz-f {cls} z"><div class="dz-h"><h3>{inl(t)}</h3><p>{inl(d)}</p></div><div class="dz-v">{svg_}<ol>{li}</ol></div><p class="dz-t"><b>Oportunidade do Trade</b>{inl(trade)}</p></section>')
    reta = '<svg viewBox="0 0 940 60" preserveAspectRatio="none" aria-hidden="true"><path d="M4 30 H936" stroke="currentColor" stroke-width="4" stroke-dasharray="1 12" stroke-linecap="round" fill="none"/></svg>'
    curva = '<svg viewBox="0 0 940 60" preserveAspectRatio="none" aria-hidden="true"><path d="M4 52 Q60 70 117 30 Q235 -52 352 30 Q470 112 587 30 Q705 -52 822 30 Q880 70 936 40" stroke="currentColor" stroke-width="4" stroke-dasharray="1 12" stroke-linecap="round" fill="none"/></svg>'
    inner = (f'<div class="dz-cab z">{h2(x["titulo"])}</div>' + trilha("dz-1", *it[0], mk["destino"], ic1, mk["trade"][0], reta) + trilha("dz-2", *it[1], mk["descoberta"], ic2, mk["trade"][1], curva) + rodape(mk))
    return pagina(x, "L-destino-descoberta", inner)

def L_niveis(x):
    mk = x["mk"]; li = ""
    for j, (t, (q, r)) in enumerate(partes3(x["corpo"])):
        ap, ex = [y.strip() for y in r.split("|")]
        im = {2: '<img src="assets/img/fr/topdog-a.webp" alt="" loading="lazy"><img src="assets/img/fr/topdog-b.webp" alt="" loading="lazy"><img src="assets/img/fr/topdog-c.webp" alt="" loading="lazy">', 3: '<img src="assets/img/fr/topdog-b.webp" alt="" loading="lazy">'}.get(j, ic("cao", "nv-ic") if j == 0 else ic("comprimido", "nv-ic"))
        li += f'<li style="--i:{j}"><div class="nv-f"><span>{j + 1}</span><div><b>{inl(t)}</b><p>{inl(q)}</p></div></div><p class="nv-a">{inl(ap)}</p><div class="nv-e">{im}<span>{inl(ex)}</span></div></li>'
    inner = (f'<div class="nv-cab z">{h2(x["titulo"])}<p>{inl(mk["lead"][0])}</p></div><div class="nv-top z" aria-hidden="true"><span>Nível de decisão</span><span>O que apoia a escolha no PDV</span><span>Exemplo</span></div><ol class="nv-l z">{li}</ol>')
    return pagina(x, "L-niveis", inner)

def L_agentes(x):
    mk = x["mk"]; ls = [[c.strip() for c in l.strip().strip("|").split("|")] for l in x["corpo"] if l.strip().startswith("|") and not re.match(r"^\|\s*:?-", l.strip())]
    cab, rows = ls[0][1:], ls[1:]; I = ["vet", "conversa", "pessoa"]
    top = "".join(f'<th scope="col">{inl(c)}</th>' for c in cab); tr = ""
    for j, r in enumerate(rows):
        cel = ""
        for c, v in zip(cab, r[1:]):
            p, d = v.split(":", 1); cel += f'<td data-th="{esc(c)}"><span class="ag-p {"dec" if p.startswith("Dec") else "inf"}">{p}</span>{inl(d.strip()[0].upper() + d.strip()[1:])}</td>'
        tr += f'<tr style="--i:{j}"><th scope="row">{ic(I[j], "ag-ic")}<span>{inl(r[0])}</span></th>{cel}</tr>'
    inner = (f'<div class="ag-cab z">{h2(x["titulo"])}<p>{inl(mk["lead"][0])}</p></div><table class="ag-t z"><thead><tr><td></td>{top}</tr></thead><tbody>{tr}</tbody></table>{nota_sf(mk, "ag-pil z")}{rodape(mk)}')
    return pagina(x, "L-agentes", inner, "navy")

CALOR = {1: ("#D7301F", 62), 2: ("#EF6C3A", 56), 3: ("#F9A03F", 50), 4: ("#FBC96B", 46)}   # 1 = maior importância no estudo

def planta_svg(canal):
    """planta de exemplo com mapa de calor: nível de importância de 1 a 4 do estudo de jornadas; o ponto azul é de marca e informação"""
    N, PI, MV = "#072047", "#FBFAF7", "#E1E7EE"; W, H = 520, 740
    t = lambda x, y, s, cls="pn-r": f'<text x="{x}" y="{y}" class="{cls}" text-anchor="middle">{s}</text>'
    r = lambda x, y, w, h, f=MV, e=N, sw=2, rx=2: f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{f}" stroke="{e}" stroke-width="{sw}"/>'
    par = lambda d: f'<path d="{d}" fill="none" stroke="{N}" stroke-width="6" stroke-linejoin="round"/>'
    o = ['<defs>' + "".join(f'<radialGradient id="cl{canal}{k}"><stop offset="0" stop-color="{c}" stop-opacity=".92"/><stop offset=".45" stop-color="{c}" stop-opacity=".55"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>' for k, (c, _) in CALOR.items()) + "</defs>",
         r(13, 13, W - 26, H - 26, PI, N, 6, 4)]
    if canal in ("petshop", "clinica"):
        cl = canal == "clinica"
        if not cl:
            o += [r(13, 13, 180, 232, "#EEF1F5", N, 4), t(103, 124, "ESTOQUE"), r(205, 20, 290, 26), t(350, 84, "FARMÁCIA"), r(240, 140, 255, 30)]
            caixa = (13, 258, 150, 128); calor = [(365, 33, 2), (300, 155, 2), (430, 155, 2), (58, 372, 1), (150, 336, 1), (310, 600, 3), (478, 470, 4)]; azul = [(310, 368), (395, 246), (498, 220), (285, 727)]
            gon = (284, 386, 52, 200); cam = "M352 724 V650 H395 V212 H222 V434 H110"
        else:
            o += [r(13, 13, 180, 96, "#EEF1F5", N, 4), t(103, 66, "ESTOQUE"), r(13, 109, 180, 196, "#E9F3FA", N, 4), t(103, 134, "CONSULTÓRIO 1"), r(290, 13, 217, 150, "#E9F3FA", N, 4), t(398, 38, "CONSULTÓRIO 2"), r(300, 176, 195, 24), t(398, 232, "FARMÁCIA"), r(250, 268, 245, 28),
                  r(74, 176, 58, 88, "#fff"), r(368, 78, 88, 44, "#fff")]
            caixa = (13, 318, 150, 112); calor = [(103, 222, 1), (412, 100, 1), (430, 188, 2), (385, 282, 2), (140, 410, 1), (310, 640, 3), (478, 548, 4)]; azul = [(310, 426), (398, 356), (498, 326), (60, 520), (285, 727)]
            gon = (284, 444, 52, 180); cam = "M352 724 V682 H398 V330 H222 V466 H110"
            o += [r(24, 470 + k * 42, 34, 34, "#fff", "#8C99A8", 2, 9) for k in range(3)] + [t(112, 526, "ESPERA")]
        cx, cy, cw, ch = caixa; o += [r(cx, cy, cw, ch, "#fff", N, 4), t(cx + 56, cy + 32, "CAIXA"), r(cx + 8, cy + ch - 22, cw - 18, 22), r(cx + cw - 24, cy + ch - 62, 24, 62)]
        gx, gy, gw, gh = gon; o += [r(gx, gy, gw, gh), f'<path d="M{gx + gw / 2} {gy + 14} V{gy + gh - 14}" stroke="{N}" stroke-width="2"/>']
        o += [r(466, 300 if not cl else 380, 34, 360 if not cl else 290), r(20, 560 if not cl else 640, 26, 150 if not cl else 70)]
        ent = (250, 130); rot_g = t(gx + gw / 2, gy + gh + 60 if not cl else gy + gh + 62, "")
    else:
        o += [r(13, 13, W - 26, 140, "#EEF1F5", N, 4), t(260, 90, "ESTOQUE"), r(110, 160, 180, 22), r(306, 160, 189, 22), t(352, 226, "FARMÁCIA"), r(110, 296, 340, 32), t(200, 276, "BALCÃO E CAIXA"), r(462, 236, 34, 92),
              r(160, 410, 62, 118), r(302, 410, 62, 118), r(160, 606, 66, 56), r(302, 606, 66, 56), r(20, 470, 34, 240), r(466, 470, 34, 240), t(262, 562, "ILHAS E GÔNDOLAS")]
        calor = [(380, 171, 1), (262, 312, 1), (478, 300, 1), (193, 634, 2), (480, 540, 3), (38, 634, 4)]; azul = [(392, 396), (262, 727)]
        cam = "M318 724 V690 H405 V360 H110 V460"; ent = (220, 130)
    o.append(f'<rect x="{ent[0]}" y="{H - 19}" width="{ent[1]}" height="12" fill="{PI}"/>')
    o += [f'<circle class="pn-c" style="--i:{j}" cx="{x}" cy="{y}" r="{CALOR[k][1]}" fill="url(#cl{canal}{k})"/>' for j, (x, y, k) in enumerate(calor)]
    o.append(f'<path d="{cam}" fill="none" stroke="{N}" stroke-width="4" stroke-dasharray="2 11" stroke-linecap="round" stroke-linejoin="round"/>')
    o.append(f'<g class="pn-a"><circle r="11" fill="{N}" stroke="#fff" stroke-width="3.5"/><animateMotion dur="11s" repeatCount="indefinite" path="{cam}" rotate="0"/></g>')
    o += [f'<g><circle cx="{x}" cy="{y}" r="16" fill="{CALOR[k][0]}" stroke="#fff" stroke-width="3"/><text x="{x}" y="{y + 6}" class="pn-n{" esc" if k > 2 else ""}" text-anchor="middle">{k}</text></g>' for x, y, k in calor]
    o += [f'<g transform="translate({x} {y})"><circle r="14" fill="#007CC1" stroke="#fff" stroke-width="3"/><path d="M0 -6.4 L1.9 -2 6.6 -1.6 3 1.5 4.1 6.2 0 3.7 -4.1 6.2 -3 1.5 -6.6 -1.6 -1.9 -2 Z" fill="#fff"/></g>' for x, y in azul]
    o.append(t(ent[0] + ent[1] / 2, H + 22, "ENTRADA E VITRINE"))
    nome = {"petshop": "pet shop", "clinica": "pet shop com clínica", "agro": "agropecuária"}[canal]
    return f'<svg class="pn-svg" viewBox="0 0 {W} {H + 32}" role="img" aria-label="Planta de exemplo de {nome} com o percurso do consumidor e os pontos de maior conversão">{"".join(o)}</svg>'

def L_planta_canal(x):
    mk = x["mk"]; canal = mk["canal"][0].strip(); lado = {"petshop": "dir", "clinica": "esq", "agro": "dir"}[canal]
    lis = "".join(f'<li style="--i:{i}"><b>{inl(t)}</b><p>{inl(d)}</p></li>' for i, (t, d) in enumerate(itens(x["corpo"])))
    leg = ('<div class="pn-leg"><p><b>Conversão</b> produto e oferta</p><ul>' + "".join(f'<li><i style="background:{CALOR[k][0]}">{k}</i></li>' for k in CALOR) + '</ul><small>maior para menor importância</small>'
           f'<p class="pn-az"><i><svg viewBox="-8 -8 16 16" width="24" height="24"><path d="M0 -6.4 L1.9 -2 6.6 -1.6 3 1.5 4.1 6.2 0 3.7 -4.1 6.2 -3 1.5 -6.6 -1.6 -1.9 -2 Z" fill="#fff"/></svg></i><span><b>Consideração</b> marca e informação</span></p><p class="pn-pe"><i></i><span><b>Percurso</b> do Responsável Pet</span></p></div>').replace("produto e oferta", "produto e promoção")
    inner = (f'<div class="pn-q z">{h2(x["titulo"])}<p class="lead">{inl(" ".join(l.strip() for l in prosa(x["corpo"])))}</p><h3>Oportunidades de conversão</h3><ol class="pn-l">{lis}</ol>{nota_sf(mk)}</div>'
             f'<figure class="pn-f z">{planta_svg(canal)}</figure><aside class="pn-k z">{leg}</aside>{rodape(mk)}')
    return pagina(x, f"L-planta-canal pn-{lado} pn-{canal}", inner, "n1" if canal == "clinica" else "papel")

LAYOUTS = {k[2:]: v for k, v in globals().items() if k.startswith("L_")}

# ------------------------------------------------------------------ montagem
ORDEM = [f"cap{n:02d}.md" for n in range(ULT + 1)] + ["fechamento.md"]

def ler():
    caps = []
    for a in ORDEM:
        meta, body = B.front(open(os.path.join(C, a), encoding="utf-8").read())
        meta["n"] = int(meta["cap"]); meta["body"] = body; caps.append(meta); CAPS[meta["n"]] = meta
    return caps

def capitulo(m):
    n = m["n"]; out = []
    lista = []
    for tipo, tit, linhas in B.slides_do(m["body"]):
        if tipo == "validar":
            if lista: lista[-1][3].append(" ".join(l.strip() for l in linhas if l.strip()))
            continue
        lista.append([tipo, tit, linhas, []])
    if n == 0: pass  # a abertura não tem capa própria (a página da Serafina saiu em 04/12)
    elif m.get("capa") != "nao":
        out.append(capa_cap(m, [(f"cap{n:02d}-{k}", it[1]) for k, it in enumerate(lista, 1)]))
    for k, (tipo, tit, linhas, notas) in enumerate(lista, 1):
        mk, corpo = B.separa(linhas)
        sid = f"cap{n:02d}" if (k == 1 and (m.get("capa") == "nao" or n == 0)) else f"cap{n:02d}-{k}"
        x = dict(n=n, k=k, tipo=tipo, titulo=tit, mk=mk, corpo=corpo, notas=notas, sid=sid, linhas=linhas)
        lay = (mk.get("layout") or [""])[0]
        if lay in ("checklist", "quiz"): out.append(L_reuso(x, lay))
        elif lay in LAYOUTS: out.append(LAYOUTS[lay](x))
        else: raise SystemExit(f"layout desconhecido: {lay} em cap{n} slide {k}")
    if n == 0: out.append(sumario())
    return "".join(out)

def css_sem_sombra(css):
    """No PDF, o Mac e o iPhone desenham sombra esfumada como bloco cinza: na impressão ficam só os contornos e filetes (sombra sem desfoque)."""
    limpo = re.sub(r"/\*.*?\*/", "", css, flags=re.S); out = []
    for sel, corpo in re.findall(r"([^{}@;]+)\{([^{}]*)\}", limpo):
        sel = sel.strip()
        if re.match(r"^(from|to|[\d.]+%)", sel): continue
        m = re.findall(r"(?<![-\w])box-shadow:([^;]+)", corpo)
        if m:
            fica = []
            for p in re.split(r",(?![^(]*\))", m[-1].replace("!important", "")):
                med = re.findall(r"(?<![\w#(.,-])-?[\d.]+(?:px)?(?![\w%)])", re.sub(r"(?:rgba?|var|calc|color-mix)\([^)]*\)|#[0-9A-Fa-f]+", "", p))
                if len(med) >= 3 and float(med[2].replace("px", "")) == 0: fica.append(p.strip())
                elif len(med) == 2: fica.append(p.strip())
            out.append(f"{sel}{{box-shadow:{','.join(fica) or 'none'}!important}}")
        if "drop-shadow(" in corpo: out.append(f"{sel}{{filter:none!important}}")
    return "\n@media print{*{text-shadow:none!important}" + "".join(out) + "}\n"

def montar():
    prepara_fotos()
    caps = ler()
    corpo = pre_capa() + capa_guia() + "".join(capitulo(m) for m in caps)
    ids = re.findall(r'<section class="slide[^"]*"[^>]*?id="([^"]+)"', corpo)
    corpo = re.sub(r"\{\{PG:([\w-]+)\}\}", lambda x: str(ids.index(x.group(1)) + 1) if x.group(1) in ids else "", corpo)
    k = [0]
    def par(mm):
        k[0] += 1; return mm.group(0).replace('class="slide ', f'class="slide {"pg-par" if k[0] % 2 == 0 else "pg-impar"} ', 1)
    corpo = re.sub(r'<section class="slide [^"]*"', par, corpo)
    nval = corpo.count('class="validar"')
    css = (open(os.path.join(ROOT, "tools/deck/estrutura.css"), encoding="utf-8").read() + CSS_ICONES
           + open(os.path.join(ROOT, "tools/deck/visual.css"), encoding="utf-8").read()
           + open(os.path.join(AQUI, "livro.css"), encoding="utf-8").read())
    css += css_sem_sombra(css)
    js = open(os.path.join(ROOT, "tools/deck/deck.js"), encoding="utf-8").read()
    indice = "".join(f'<li><a href="#cap{m["n"]:02d}" data-cap="{m["n"]:02d}"><span>{m["n"] if 1 <= m["n"] <= ULT else ""}</span>{inl(m["titulo"])}</a></li>' for m in caps)
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Guia de Execução no PDV · Ourofino</title>
<meta name="description" content="Guia de execução no ponto de venda da Ourofino, para promotores, vendedores do distribuidor e equipes de loja.">
<meta name="theme-color" content="#072047">
<link rel="icon" href="assets/marca/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Young+Serif&family=Poppins:ital,wght@0,400;0,500;0,600;0,700;1,400;1,500&family=Caveat:wght@600;700&display=swap" rel="stylesheet">
<style>{css}</style>
</head>
<body>
<div class="rolo"><main class="palco">
{corpo}
</main></div>
<div class="prog"><i></i></div>
<nav class="nav" aria-label="Navegação do guia">
<img class="nav-logo" src="assets/marca/logo-negativo.svg" alt="Ourofino" width="130" height="22">
<button type="button" data-abre-indice title="Índice">{icone("checklist", "nav-ic")}<span class="nav-r">Índice</span></button>
<span class="nav-cap" data-cap-txt></span>
<button type="button" data-rev aria-pressed="false" title="Mostrar as {nval} notas para a Ourofino validar"><span class="nav-r">Revisão</span><span class="nav-c">R</span></button>
<button type="button" data-pdf title="Baixar PDF"><span class="nav-r">PDF</span><span class="nav-c">PDF</span></button>
<span class="nav-cont" data-cont></span>
<button type="button" class="seta-bt" data-ant aria-label="Slide anterior">{icone("seta", "seta-v")}</button>
<button type="button" class="seta-bt" data-prox aria-label="Próximo slide">{icone("seta")}</button>
</nav>
<div class="indice" id="indice" hidden><div class="fecha-fundo" data-fecha></div><div class="indice-painel"><button type="button" class="ind-x" data-fecha aria-label="Fechar">×</button>
<h3>Índice</h3><ol>{indice}</ol><a class="ind-tr" href="#sumario">Sumário com as páginas</a></div></div>
<script>{js}</script>
</body>
</html>"""

if __name__ == "__main__":
    out = montar()
    open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(out)
    print("index.html", len(out) // 1024, "KB", out.count('<section class="slide'), "slides")
