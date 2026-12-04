"""Rodapé de animais geométricos: os mesmos bichos da faixa vertical oficial
(assets/marca/elementos/animais-faixa.svg), sem redesenhar nenhum, postos em pé lado a lado
para a pré-capa (pedido de 04/12: ilustração só no rodapé).
    python3 tools/v6/rodape_animais.py  ->  assets/marca/elementos/animais-rodape.svg
Os grupos (quais caminhos formam cada bicho) foram medidos com getBBox no navegador: tools/v6/animais_grupos.json"""
import json, os, re

AQUI = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(AQUI))
EL = os.path.join(ROOT, "assets", "marca", "elementos")
W, H, S = 1600, 190, 1.42          # largura do slide, altura do rodapé, escala dos bichos

# ordem da fileira: bichos de corpo inteiro; o número é o índice em animais_grupos.json
ORDEM = [5, 2, 8, 10, 6, 11, 4, 7, 13]
# forma azul atrás de alguns bichos: (índice na fileira, id do caminho azul, deslocamento x em px)
AZUIS = [(0, 1, -38), (2, 5, 30), (4, 3, -34), (5, 4, 46), (7, 0, -30), (8, 2, 18)]

def main():
    s = open(os.path.join(EL, "animais-faixa.svg"), encoding="utf-8").read()
    paths = re.findall(r"<path[^>]*/>", s)
    G = json.load(open(os.path.join(AQUI, "animais_grupos.json"), encoding="utf-8"))
    bichos = G["animais"]; azul = {b[0]: b[2:] for b in G["azuis"]}
    larg = [(bichos[i]["box"][2] - bichos[i]["box"][0]) * S for i in ORDEM]
    folga = (W - 120 - sum(larg)) / (len(ORDEM) - 1)
    x = 60; pos = []
    for i, w in zip(ORDEM, larg):
        pos.append((i, x, w)); x += w + folga
    fundo, frente = [], []
    for k, pid, dx in AZUIS:
        i, xk, w = pos[k]
        x0, y0, x1, y1 = azul[pid]
        bw, bh = (x1 - x0) * S, (y1 - y0) * S
        tx = xk + w / 2 - bw / 2 + dx; ty = H + 26 - bh        # sangra pela borda de baixo
        fundo.append(f'<g transform="translate({tx:.1f},{ty:.1f}) scale({S}) translate({-x0},{-y0})">{paths[pid]}</g>')
    for i, xk, w in pos:
        x0, y0, x1, y1 = bichos[i]["box"]
        tx = xk; ty = H - 4 - (y1 - y0) * S                    # em pé na borda de baixo
        frente.append(f'<g transform="translate({tx:.1f},{ty:.1f}) scale({S}) translate({-x0},{-y0})">'
                      + "".join(paths[p] for p in bichos[i]["ids"]) + "</g>")
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax meet">'
           + "".join(fundo) + "".join(frente) + "</svg>")
    open(os.path.join(EL, "animais-rodape.svg"), "w", encoding="utf-8").write(svg)
    print("animais-rodape.svg", len(svg) // 1024, "KB")

if __name__ == "__main__":
    main()
