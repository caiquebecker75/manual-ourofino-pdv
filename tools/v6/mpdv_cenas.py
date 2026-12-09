"""Cenas de loja com os materiais de PDV reais da Ourofino (fotos enviadas em 08/12/2026), para o cap. 4.

Passo 1 (este arquivo): o ChatGPT gera cada cena com a peça real como referência, no lugar certo da loja.
Passo 2 (tools/v6/mpdv_monta.py): a arte original de cada peça é colada por cima da peça que o ChatGPT desenhou,
para que logo, texto e cor fiquem idênticos aos da Ourofino.

    python3 tools/v6/mpdv_cenas.py [nome ...]   ->  assets/ia/mpdv-cena-<nome>.png
"""
import os, sys
from concurrent.futures import ThreadPoolExecutor

AQUI = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(AQUI))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import chatgpt_img as G

REF = os.environ.get("MPDV_REF", "/Volumes/hd caique becker/Mac Caique/Downloads/ourofino-referencia/cliente-2026-12-08/mpdv-pecas")
PK = os.path.join(ROOT, "assets/img/pk")
r = lambda n: os.path.join(REF, f"ref-{n}.png")
p = lambda n: os.path.join(PK, f"{n}.webp")

LOJA = ("Petshop brasileiro moderno, limpo e bem iluminado: prateleiras de metal brancas, coluna azul-marinho, "
        "piso de porcelanato claro, luz de loja somada à luz natural. Foto de celular boa ou câmera profissional, "
        "como uma foto de execução tirada por um promotor de trade depois de arrumar a loja. ")

CENAS = {
    "wobbler": ("paisagem", [r("wobbler-wellpet"), p("wellpet")],
        LOJA + "Prateleira na altura dos olhos, câmera quase de frente, com leve ângulo vindo da esquerda, enquadrando cerca de "
        "1 metro de prateleira. Na prateleira do meio, um bloco de caixas de WellPet (embalagem da imagem 2): as cores lado a lado, "
        "duas caixas de cada, todas em pé e de frente para o corredor. Preso na borda frontal dessa prateleira, na ponta direita do bloco, "
        "o wobbler da imagem 1 (placa colorida de cantos arredondados com a haste branca), saltando para fora da prateleira em direção ao corredor, "
        "com a placa inteira virada para a câmera, sem tampar nenhuma caixa. Prateleiras de cima e de baixo com outros produtos para pets, desfocados."),
    "regua": ("paisagem", [r("regua-enziclim"), p("enziclim"), p("herbalvet")],
        LOJA + "Prateleira vista de frente, câmera na altura do peito, enquadrando 1,2 metro de largura. Na prateleira, uma fileira de "
        "borrifadores EnziClim (imagem 2), rótulos para a frente. Encaixada na borda da frente dessa prateleira, logo abaixo dos frascos e sem cobri-los, "
        "a faixa de gôndola azul da imagem 1, inteira, reta e legível, com a MESMA proporção da imagem 1 (cerca de 5,5 vezes mais larga do que alta, "
        "uma faixa alta de papelão impresso, e não uma etiqueta fina). Abaixo da faixa, a prateleira de baixo com galões de Herbalvet T.A. (imagem 3), "
        "só o topo deles aparece no quadro."),
    "gargaleira": ("paisagem", [r("gargaleira"), p("herbalvet")],
        LOJA + "Close de uma prateleira com galões de Herbalvet T.A. de 1 litro (imagem 2), seis lado a lado, rótulos para a frente, câmera de frente "
        "na altura dos galões. No galão do meio, a gargaleira da imagem 1 (peça branca em forma de cabide de porta, com o furo redondo no alto) "
        "encaixada pelo furo no gargalo e caindo na frente do galão, inteira e virada para a câmera."),
    "cubo": ("paisagem", [r("cubo"), r("wobbler-herbalvet"), p("herbalvet")],
        LOJA + "Ponta de gôndola dedicada ao Herbalvet T.A.: três prateleiras com galões de Herbalvet T.A. (imagem 3), seis galões de frente em cada "
        "prateleira e três de fundo, rótulos para a frente. No chão, encostado na base da ponta, o cubo de papelão da imagem 1 (cerca de 50 cm de lado), "
        "na mesma posição em 3/4 da imagem 1, dando volume ao ponto. Preso na borda da prateleira do meio, o wobbler redondo da imagem 2, virado para o corredor. "
        "Câmera a 1,40 m do chão e a 2,5 metros, de 3/4 vindo da esquerda, a ponta inteira no quadro, do chão ao topo."),
    "cartaz": ("paisagem", [r("cartaz-topdog"), p("topdog")],
        LOJA + "Parede branca ao lado da área de farmácia veterinária do petshop. Na parede, na altura dos olhos, o cartaz vertical da imagem 1, inteiro, "
        "preso numa moldura fina de alumínio, câmera de frente. Logo ao lado do cartaz, uma prateleira com caixas de Top Dog (imagem 2) em bloco, de frente para o corredor."),
    "display-balcao": ("paisagem", [r("display-roxo"), p("wellpet")],
        LOJA + "Balcão de atendimento do petshop com tampo branco, visto do lado do cliente, câmera de frente na altura do tampo. Em cima do balcão, "
        "ao lado da máquina de cartão, o display de papelão roxo da imagem 1 (painel de fundo alto e bolso na frente), de frente para o cliente, "
        "com caixas de WellPet (imagem 2) em pé dentro do bolso. O display fica inteiro e reto no quadro. Atrás do balcão, prateleiras desfocadas."),
    "folheto": ("paisagem", [os.path.join(REF, "peca-folheto-wellpet.png"), p("wellpet")],
        LOJA + "No balcão do petshop, a mão de um atendente com camisa polo azul-marinho entrega ao tutor UM folheto, o da imagem 1: "
        "estreito e comprido, no formato 10 x 21 cm (duas vezes mais alto do que largo), inteiro, plano e com a frente virada para a câmera. "
        "O atendente segura pela ponta de cima e a mão do tutor pega pela ponta de baixo, sem cobrir o meio do folheto. Em cima do balcão, "
        "uma caixa de WellPet (imagem 2). Sem rosto no quadro, só mãos, folheto e balcão. Câmera de frente, um pouco acima, folheto no centro do quadro."),
    "totem": ("paisagem", [r("totem"), p("wellpet")],
        LOJA + "Entrada do petshop, logo depois da porta de vidro, ao lado do começo de uma gôndola. No CENTRO do quadro, no chão, o totem cilíndrico "
        "da imagem 1, com cerca de 1,60 m de altura, inteiro do pé ao topo, virado de frente para a câmera, ocupando 80% da altura do quadro, com as "
        "caixas de WellPet (imagem 2) no anel do alto. Câmera de frente a 1,1 m do chão, a 3,5 metros do totem; a porta à esquerda e a gôndola à direita."),
    "display-campanha": ("paisagem", [r("display-campanha")],
        LOJA + "Balcão do caixa do petshop com tampo branco, câmera do lado do cliente, de frente, na altura do tampo. Em cima do balcão, o display de campanha "
        "da imagem 1 exatamente como ele é (base com grama impressa, caixas de WellPet e Top Dog em pé sobre a base, bola e o arco branco com a frase no alto), "
        "inteiro e reto no quadro, ao lado da máquina de cartão."),
    # o display de campanha entra inteiro por cima de um balcão vazio (o ChatGPT desenhava o arco maior que o real)
    "balcao-vazio": ("paisagem", [],
        LOJA + "Balcão do caixa do petshop com tampo branco liso, câmera do lado do cliente, de frente, na altura de 20 cm acima do tampo. "
        "O tampo está VAZIO no centro e à esquerda: um espaço livre de 1,2 metro, sem nenhum objeto, para expor um display. Só uma máquina de cartão "
        "na ponta direita do tampo. Atrás do balcão, a loja desfocada com prateleiras de ração e acessórios, coluna azul-marinho e janelas com luz natural. "
        "O tampo ocupa o terço de baixo do quadro."),
    # o totem também entra inteiro por cima (o ChatGPT desenhava o cilindro mais largo que o real)
    "entrada-vazia": ("paisagem", [],
        LOJA + "Entrada do petshop vista de dentro da loja: a porta de vidro aberta à esquerda, o começo de uma gôndola de ração à direita e, "
        "no CENTRO do quadro, um trecho de piso livre e vazio de 1 metro, sem nenhum objeto, logo depois da porta. Câmera de frente a 1,1 m do chão, "
        "a 3,5 metros desse espaço livre. Ao fundo, o resto da loja desfocado. Luz natural entrando pela porta."),
}


def um(nome):
    prop, refs, pr = CENAS[nome]
    try:
        return nome, G.gerar(f"mpdv-cena-{nome}", pr, "foto", prop, refs, tentativas=2, tempo=900)
    except SystemExit:
        return nome, "SEM COTA"
    except Exception as e:
        return nome, f"ERRO {e}"


if __name__ == "__main__":
    nomes = sys.argv[1:] or list(CENAS)
    with ThreadPoolExecutor(4) as ex:
        for n, res in ex.map(um, nomes):
            print(n, res, flush=True)
