"""Casa C Térreo, 27/11 (7): os restos e sujeiras que a conferência item a item ainda achou no 12K B.

Cada função é um pedido da lista mestra (o número do item) ou um defeito visto de passagem na conferência; as peças
vizinhas ficam, e o que sai vira o que é certo ali (piso, parede, madeira, bancada), copiado do mesmo material ao lado
(ao longo das réguas, dos veios ou da grade das pastilhas) e não pintado por cima:

- **cabeceira_q3, cabeceira_q2, cabeceira_q1, cabeceira_externo** (itens 34 e 50, restos da cama antiga junto às
  cabeceiras novas de 27/11; as camas e as cabeceiras novas ficam): no quarto 3, a faixa creme e o risquinho marrom sob
  a cama, junto à cabeceira, e os cantos dos dois lados da cabeceira voltam a ser o vinílico (com a sombra curta da
  cama), o friso do criado-mudo de cima chega à parede e os fios claros na beira da cabeceira saem; no quarto 2, os
  borrões cinza e os tiquinhos escuros da parede nas pontas da cabeceira viram vinílico; no quarto 1, a lasca cinza, os
  dois tiquinhos escuros saindo da parede e o vinílico desbotado abaixo da cabeceira viram o vinílico das réguas ao
  lado (parede reta); no quarto externo, a tira branca entre a cama e a cabeceira vira o lado escuro da própria
  cabeceira (a madeira alargada até a cama).
- **porta_corredor** (item 55): o toquinho cinza solto na ponta de cima da porta de correr, o tique cinza (e o dente)
  no topo da parede do louceiro 2, o ponto branco no canto do vão e o caco branco no fim da folha dentro do vão.
- **janela_escritorio** (item 81): o borrão branco/cinza do batente antigo na parede, na ponta direita da soleira, vira
  parede lisa; o filete claro do piso junto à parede vira o vinílico das réguas ao lado.
- **manchas_servico** (item 83): a mancha escura junto à quina de baixo da bancada dos tanques e o pontinho escuro
  acima da janela do quarto de serviço (o granito do piso, no tom em volta).
- **cozinha_servico** (item 84): os pontinhos brancos ao longo da face direita da parede entre a cozinha e a área de
  serviço, o caco na ponta de baixo da folha e os riscos laranja entre as geladeiras e a parede viram o granito do
  piso.
- **piscina_vidro** (item 13): as manchas pretas na água junto ao vidro (a água de algumas pastilhas abaixo, com a
  grade casando), o calombo da pedra de baixo à direita do vidro (borda reta) e o toco do vidro com o quadradinho claro
  na junção de cima (a pedra).
- Defeitos vistos de passagem: **jardim1_fio** (o fio cinza logo abaixo do filete do JARDIM 1), **soleira_louceiro2**
  (os fios escuros nas pontas da soleira do louceiro 2 e os toquinhos nos cantos das paredes), **batentes_louceiro1**
  (as manchinhas cinza sob os batentes da porta do louceiro 1), **vaso_hall** (a ponta da parede do lavabo acima do
  vaso do hall reta e nítida, e a sombra manchada do vaso refeita suave), **pilar_estar** (o pilar do canto do pano de
  vidro do estar num retângulo de bordas retas), **janela_pia** (o carimbo branco na parede da esquerda e o bloco
  listrado do caixilho antigo na ponta direita da janela da pia, que vira bancada com o batente da esquerda espelhado
  junto à parede) e **folha_bh1_q1** (a folha emoldurada que descia por cima da cortina entre o BH 1 e o quarto 1 acaba
  no trilho, como as outras). O resto dos encontros de parede nas faixas das portas de correr segue o desenho das
  outras pontas das faixas e fica como está.

Final, prancha e 12K A e B (pelo registro local).

  python3 terreo_casac_2711g.py [itens]
"""
import json
import os
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage

Image.MAX_IMAGE_PIXELS = None
sys.path.insert(0, str(Path(__file__).resolve().parent))
import esquadrias_pretas_1911 as EP              # noqa: E402
import vetor_2511 as V                           # noqa: E402
import terreo_casaa_2511g as G                   # noqa: E402
import terreo_casac_2711f as F                   # noqa: E402
import um_pav_casaa_2511d as DD                  # noqa: E402

PLANTA = "C_Terreo"
DZ = json.loads((EP.PROJ / "POE642_Book/checklist/dados/doze_k.json").read_text())[PLANTA]


# ----------------------------------------------------------------------------------------------------------------------
# auxiliares (tudo em unidades da planta)
def _alfa(jan, s, o, zonas):
    """A cobertura das zonas [(forma, lados)]: forma = retângulo (x0, y0, x1, y1), com a emenda suave (0,5 u) só nos
    lados abertos, ou polígono [(x, y), ...], de borda nítida."""
    X0, Y0, X1, Y1 = jan
    a = np.zeros((Y1 - Y0, X1 - X0), np.float32)
    for forma, lados in zonas:
        if len(forma) == 4 and np.isscalar(forma[0]):
            a += G._pena(jan, s, o, forma, lados, 0.5)
        else:
            a += V.cob([forma], jan, s, o)
    return np.clip(a, 0, 1)


def _caixa(zonas):
    pts = []
    for forma, _ in zonas:
        if len(forma) == 4 and np.isscalar(forma[0]):
            pts += [(forma[0], forma[1]), (forma[2], forma[3])]
        else:
            pts += list(forma)
    pts = np.float64(pts)
    return pts[:, 0].min(), pts[:, 1].min(), pts[:, 0].max(), pts[:, 1].max()


def _desloc(img, s, o, zonas, d, ref=None, manter=None, ganho=None):
    """As zonas recebem os px a d = (dx, dy) unidades (o mesmo piso ou parede, ao longo das réguas). ref: retângulos
    de piso limpo junto às zonas; o ganho (por canal) leva o tom da fonte ao tom dali. manter(reg) -> peso (0..1) dos
    px que ficam (a peça vizinha)."""
    jan = V.janela(img, _caixa(zonas), s, o, folga=2)
    X0, Y0, X1, Y1 = jan
    dx, dy = int(round(d[0] * s)), int(round(d[1] * s))
    reg = img[Y0:Y1, X0:X1].astype(np.float32)
    fon = img[Y0 + dy:Y1 + dy, X0 + dx:X1 + dx].astype(np.float32)
    ganho = np.ones(3, np.float32) * (1.0 if ganho is None else ganho)
    if ref:
        a_, b_ = [], []
        for r in ref:
            ja = V.janela(img, r, s, o, folga=0)
            a_.append(img[ja[1]:ja[3], ja[0]:ja[2]].reshape(-1, 3))
            b_.append(img[ja[1] + dy:ja[3] + dy, ja[0] + dx:ja[2] + dx].reshape(-1, 3))
        ganho = np.median(np.vstack(a_), 0) / np.maximum(np.median(np.vstack(b_), 0), 1.0)
    a = _alfa(jan, s, o, zonas)
    if manter is not None:
        a *= 1 - manter(reg)
    reg = reg * (1 - a[..., None]) + fon * ganho * a[..., None]
    return F._por(img, jan, reg)


def _mancha(img, s, o, zonas, d, sig=0.8):
    """Como _desloc, mas só a textura fina vem da fonte (d unidades ao lado); o tom de fundo é o do entorno, preenchido
    para dentro da zona (inpaint): some a mancha sem deixar retângulo mais claro ou mais escuro."""
    cx = _caixa(zonas)
    jan = V.janela(img, (cx[0] - 3, cx[1] - 3, cx[2] + 3, cx[3] + 3), s, o, folga=2)
    X0, Y0, X1, Y1 = jan
    dx, dy = int(round(d[0] * s)), int(round(d[1] * s))
    reg = img[Y0:Y1, X0:X1].astype(np.float32)
    fon = img[Y0 + dy:Y1 + dy, X0 + dx:X1 + dx].astype(np.float32)
    a = _alfa(jan, s, o, zonas)
    m = cv2.dilate((a > 0.01).astype(np.uint8), np.ones((3, 3), np.uint8))
    fundo = cv2.inpaint(np.clip(reg, 0, 255).astype(np.uint8), m, max(3, int(2 * s)), cv2.INPAINT_TELEA)
    sg = max(sig * s, 0.6)
    fundo = cv2.GaussianBlur(fundo.astype(np.float32), (0, 0), sg)
    novo = fundo + fon - cv2.GaussianBlur(fon, (0, 0), sg)
    reg = reg * (1 - a[..., None]) + novo * a[..., None]
    return F._por(img, jan, reg)


def _claros(img, s, o, r, dif=25.0, k=6.0, eixo=0):
    """No retângulo r, os px mais claros que a mediana ao longo do eixo (0: vertical, k unidades) por mais de `dif`
    recebem essa mediana: tira fios e borrões claros de uma peça listrada (a madeira da cabeceira, a parede)."""
    jan, reg = F._reg(img, s, o, r, folga=0)
    n = max(3, int(k * s) | 1)
    tam = (n, 1) if eixo == 0 else (1, n)
    med = np.stack([ndimage.median_filter(reg[..., c], size=tam, mode="nearest") for c in range(3)], -1)
    m = (reg.mean(2) - med.mean(2)) > dif
    m = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    reg[m] = med[m]
    return F._por(img, jan, reg)


def _sombra(img, s, o, r, lado, forca=0.22, alcance=1.0):
    """Escurece o retângulo r a partir do lado ('l', 't', 'r', 'b'): a sombra curta de uma peça vizinha."""
    jan, reg = F._reg(img, s, o, r, folga=0)
    xs, ys = V.coords(jan, s, o)
    dist = {"t": ys - r[1], "b": r[3] - ys, "l": xs - r[0], "r": r[2] - xs}[lado]
    f = 1 - forca * np.exp(-np.clip(dist, 0, None) / alcance)
    f = f[:, None] if lado in "tb" else f[None, :]
    a = V.cob([V.ret(*r)], jan, s, o)
    reg *= (1 - a * (1 - f))[..., None]
    return F._por(img, jan, reg)


def _esticar_x(img, s, o, r, x_fonte, lados="tb"):
    """O retângulo r = (x0, y0, x1, y1) recebe, linha a linha, a faixa x_fonte..x1 esticada até x0 (a peça vizinha
    alargada por cima de um resto); emenda suave nos lados abertos."""
    x0, y0, x1, y1 = r
    jan = V.janela(img, (x_fonte - 1, y0, x1 + 1, y1), s, o, folga=2)
    X0, Y0, X1, Y1 = jan
    reg = img[Y0:Y1, X0:X1].astype(np.float32)
    xs, ys = V.coords(jan, s, o)
    xf = np.where(xs < x1, x_fonte + (xs - x0) * (x1 - x_fonte) / (x1 - x0), xs)
    mapx = np.tile(((xf - o[0]) * s - 0.5 - X0).astype(np.float32)[None], (Y1 - Y0, 1))
    mapy = np.tile(np.arange(Y1 - Y0, dtype=np.float32)[:, None], (1, X1 - X0))
    novo = cv2.remap(reg, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    a = G._pena(jan, s, o, r, lados, 0.5)[..., None]
    return F._por(img, jan, reg * (1 - a) + novo * a)


def _aresta_h(img, s, o, x0, x1, y, d_cima=-1.5, d_baixo=1.5):
    """Refaz a aresta horizontal em y (de x0 a x1): acima, a peça de cima (d_cima unidades acima); abaixo, a de baixo;
    no px da aresta, a mistura pela cobertura: uma borda reta e nítida."""
    jan = V.janela(img, (x0, y - 1.0, x1, y + 1.0), s, o, folga=0)
    X0, Y0, X1, Y1 = jan
    reg = img[Y0:Y1, X0:X1].astype(np.float32)
    dc, db = int(round(d_cima * s)), int(round(d_baixo * s))
    A = img[Y0 + dc:Y1 + dc, X0:X1].astype(np.float32)
    B = img[Y0 + db:Y1 + db, X0:X1].astype(np.float32)
    c = V.cob([V.ret(x0 - 5, y - 5, x1 + 5, y)], jan, s, o)[..., None]
    a = V.cob([V.ret(x0, y - 1.0, x1, y + 1.0)], jan, s, o)[..., None]
    novo = A * c + B * (1 - c)
    return F._por(img, jan, reg * (1 - a) + novo * a)


def _espelho(img, s, o, fonte, x_destino, lados=""):
    """O retângulo fonte (x0, y0, x1, y1) espelhado na horizontal e colado com o canto esquerdo em x_destino."""
    x0, y0, x1, y1 = fonte
    dest = (x_destino, y0, x_destino + (x1 - x0), y1)
    jan = V.janela(img, dest, s, o, folga=2)
    X0, Y0, X1, Y1 = jan
    reg = img[Y0:Y1, X0:X1].astype(np.float32)
    xs, _ = V.coords(jan, s, o)
    xf = x1 - (xs - x_destino)                    # o x da fonte de cada coluna (espelhado)
    mapx = np.tile(((xf - o[0]) * s - 0.5).astype(np.float32)[None], (Y1 - Y0, 1))
    mapy = np.tile(np.arange(Y0, Y1, dtype=np.float32)[:, None], (1, X1 - X0))
    novo = cv2.remap(img, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    a = G._pena(jan, s, o, dest, lados, 0.5)[..., None]
    return F._por(img, jan, reg * (1 - a) + novo * a)


def _branco_cama(reg):
    """O peso dos px da cama (branco, quase sem cor)."""
    L = reg.mean(2)
    croma = reg.max(2) - reg.min(2)
    return np.clip((L - 196.0) / 16.0, 0, 1) * (croma < 18)


# ----------------------------------------------------------------------------------------------------------------------
# Item 34/50: restos da cama antiga junto às cabeceiras novas
# quarto 3: cabeceira (madeira) x 1426,9-1434,4, y 384,6-480,5; parede x >= 1434,4; cama até y 484,4 (embaixo) e
# y 380,3 (em cima); criados-mudos com o friso escuro em y 487,0 (embaixo) e y 380,2 (em cima)
Q3 = dict(piso_baixo=[((1406.8, 484.45, 1434.9, 487.05), "l"),
                      ([(1426.9, 480.6), (1431.0, 481.35), (1434.9, 481.35), (1434.9, 484.5), (1426.9, 484.5)], ""),
                      ((1424.6, 482.4, 1427.0, 484.6), "")],
          piso_cima=[([(1426.9, 380.25), (1434.9, 380.25), (1434.9, 382.6), (1426.9, 384.6)], ""),
                     ((1424.6, 380.25, 1427.0, 382.4), "")],
          fonte_baixo=(0.0, 46.0), fonte_cima=(0.0, 150.0),
          sombra_baixo=(1406.8, 484.3, 1434.4, 487.05), sombra_cima=(1426.9, 380.2, 1434.4, 384.6),
          friso=((1432.2, 376.6, 1434.4, 380.25), (-4.0, 0.0)),
          fios=(1426.85, 384.8, 1428.2, 480.3))


def cabeceira_q3(img, s=1.0, o=(0.0, 0.0), q=Q3):
    img = _desloc(img, s, o, q["piso_baixo"], q["fonte_baixo"], manter=_branco_cama)
    img = _sombra(img, s, o, q["sombra_baixo"], "t", 0.25, 0.9)
    img = _desloc(img, s, o, q["piso_cima"], q["fonte_cima"], manter=_branco_cama)
    img = _sombra(img, s, o, q["sombra_cima"], "t", 0.2, 1.2)
    img = _desloc(img, s, o, [(q["friso"][0], "")], q["friso"][1])
    return _claros(img, s, o, q["fios"], dif=18.0, k=10.0)


# quarto 2: parede (face em x 1444,3 acima da cabeceira), cabeceira x 1443,9-1449,5, y 373,45-427,0; cama de
# x 1449,6 (cantos arredondados em y ~371,5 e ~429,8); embaixo, a faixa de piso y 429,8-432 e o criado-mudo
Q2 = dict(cima=[((1443.6, 365.6, 1450.6, 373.45), "t")], fonte_cima=(0.0, -13.0),
          baixo=[((1443.6, 426.95, 1450.6, 429.9), "")], fonte_baixo=(0.0, -72.0),
          ref_baixo=[(1446.0, 430.2, 1462.0, 431.8)], sombra_baixo=(1443.6, 426.95, 1449.6, 429.9))


def cabeceira_q2(img, s=1.0, o=(0.0, 0.0), q=Q2):
    img = _desloc(img, s, o, q["cima"], q["fonte_cima"], manter=_branco_cama)
    img = _desloc(img, s, o, q["baixo"], q["fonte_baixo"], q["ref_baixo"], manter=_branco_cama)
    return _sombra(img, s, o, q["sombra_baixo"], "t", 0.18, 0.8)


# quarto 1: parede (face em x 2163,1), cabeceira x 2155,3-2163,1 até o chanfro claro de baixo (y 516,3 a 517,8),
# cama até y 521,35 (canto arredondado em x ~2155), cômoda a partir de y 531,0; as réguas do vinílico são
# horizontais (junta em y 528,7)
Q1 = dict(piso=[((2147.5, 521.35, 2163.4, 531.0), "l")], fonte=(-14.0, 0.0),
          canto=[([(2155.3, 516.75), (2160.0, 518.0), (2161.0, 517.95), (2161.5, 517.5), (2163.4, 517.5),
                   (2163.4, 522.7), (2155.3, 522.7)], ""), ((2155.3, 521.3, 2163.4, 523.2), "lb")],
          fonte_canto=(0.0, 7.15), ganho_canto=0.93, sombra_canto=(2155.3, 516.8, 2163.1, 521.4),
          parede=(2163.1, 517.3, 2164.4, 531.0), parede_amostra=(2163.8, 535.0, 2165.5, 548.0))


def _cama_creme(reg):
    """O peso dos px da cama creme do quarto 1 (mais clara que o piso)."""
    return np.clip((reg.mean(2) - 168.0) / 20.0, 0, 1)


def cabeceira_q1(img, s=1.0, o=(0.0, 0.0), q=Q1):
    img = _desloc(img, s, o, q["piso"], q["fonte"], manter=_cama_creme)
    img = _desloc(img, s, o, q["canto"], q["fonte_canto"], manter=_cama_creme, ganho=q["ganho_canto"])
    img = _sombra(img, s, o, q["sombra_canto"], "t", 0.15, 0.8)
    img = _sombra(img, s, o, q["sombra_canto"], "l", 0.12, 0.8)
    return F._parede(img, s, o, q["parede"], q["parede_amostra"])


# quarto externo: cama até x 3160,6; a cabeceira (lado de dentro escuro, x 3163,0-3163,6, e a face amarela até a
# parede) tem, entre os cantos chanfrados (y 760,4 e 802,3), uma tira clara da cama antiga por cima (x 3160,6-3163,0)
EXTERNO = dict(tira=(3160.7, 760.4, 3165.6, 803.3), fonte_x=3163.25, ponta=(3160.3, 799.6, 3161.2, 803.0))


def cabeceira_externo(img, s=1.0, o=(0.0, 0.0), q=EXTERNO):
    img = _esticar_x(img, s, o, q["tira"], q["fonte_x"])
    return _desloc(img, s, o, [(q["ponta"], "tb")], (0.0, -5.0))


# ----------------------------------------------------------------------------------------------------------------------
# Item 55: a porta de correr da circulação (folhas em x 2277,9-2282,4, de y 740,1 ao fim da folha em y 840,1, dentro do
# vão da parede do louceiro 2, que começa em y 811,8); o travertino tem os veios na horizontal
PORTA_CORR = dict(toco=[((2282.55, 737.2, 2285.9, 741.4), "trb")], fonte_toco=(6.0, 0.0),
                  tique=[((2282.7, 808.6, 2286.8, 811.55), "tlr"), ((2290.7, 809.4, 2293.4, 811.55), "tlr")],
                  fonte_tique=(10.0, 0.0),
                  vao=[((2279.05, 840.15, 2282.35, 844.8), "b"), ((2277.6, 840.15, 2279.05, 845.0), "b")],
                  fonte_vao=(0.0, 6.0), folha=[((2277.6, 838.4, 2280.2, 840.15), "t")],
                  fonte_folha=(0.0, -4.0), ponto=[((2277.65, 811.9, 2279.1, 813.4), "b")], fonte_ponto=(0.0, 3.0))


def porta_corredor(img, s=1.0, o=(0.0, 0.0), q=PORTA_CORR):
    img = _desloc(img, s, o, q["toco"], q["fonte_toco"])
    img = _desloc(img, s, o, q["tique"], q["fonte_tique"])
    img = _desloc(img, s, o, q["vao"], q["fonte_vao"])
    img = _desloc(img, s, o, q["ponto"], q["fonte_ponto"])
    return _desloc(img, s, o, q["folha"], q["fonte_folha"])


# ----------------------------------------------------------------------------------------------------------------------
# Item 81: a janela do escritório; a soleira acaba em x 2800,0, a parede vai de x 2800,0 (junto à soleira) e 2801,95
# (junto ao piso) até o filete escuro de fora em x 2810,3, com o topo em y 918,15; as réguas do piso são horizontais
JANELA_ESCR = dict(parede=(2800.0, 918.15, 2810.25, 932.3), parede_amostra=(2803.0, 933.0, 2809.5, 945.0),
                   piso=[((2798.7, 930.55, 2801.95, 981.0), "l")], fonte_piso=(-3.6, 0.0),
                   sombra=(2798.7, 930.55, 2801.95, 981.0))


def janela_escritorio(img, s=1.0, o=(0.0, 0.0), q=JANELA_ESCR):
    img = _desloc(img, s, o, q["piso"], q["fonte_piso"])
    img = _sombra(img, s, o, q["sombra"], "r", 0.1, 0.7)
    return F._parede(img, s, o, q["parede"], q["parede_amostra"])


# ----------------------------------------------------------------------------------------------------------------------
# Item 83: a mancha escura no piso junto à quina de baixo da bancada dos tanques (a bancada começa em x 2656,1) e o
# pontinho escuro acima da janela do quarto de serviço: o granito do piso ao lado
MANCHAS_SERV = dict(mancha=[((2651.2, 488.4, 2655.85, 492.7), "ltrb")], fonte_mancha=(0.0, -5.6),
                    ponto=[((2524.5, 489.2, 2527.1, 492.5), "ltrb")], fonte_ponto=(6.0, 0.0))


def manchas_servico(img, s=1.0, o=(0.0, 0.0), q=MANCHAS_SERV):
    img = _mancha(img, s, o, q["mancha"], q["fonte_mancha"])
    return _mancha(img, s, o, q["ponto"], q["fonte_ponto"])


# ----------------------------------------------------------------------------------------------------------------------
# Item 84: entre a cozinha e a área de serviço. A parede vai de x 2464,6 a 2474,9 (o filete escuro da face direita em
# x 2473,7-2474,9); a folha de correr acaba em y 420,0; as geladeiras vão até x 2461,9. O vão entre as geladeiras e a
# parede e a faixa junto à face direita da parede voltam a ser o granito do piso (o da área de serviço, ao lado)
COZ_SERV = dict(piso=[((2474.95, 419.75, 2480.6, 483.0), "rb"), ((2476.75, 418.4, 2481.0, 420.2), "tr")],
                fonte_piso=(9.0, 0.0), sombra=(2474.95, 420.0, 2478.0, 483.0),
                parede=[((2472.9, 419.75, 2474.95, 423.8), "b")], fonte_parede=(0.0, 5.0),
                vao=[((2461.95, 386.0, 2464.45, 485.6), "tb")], fonte_vao=(20.0, 0.0),
                ref_vao=[(2461.95, 485.0, 2464.4, 489.5)])


def cozinha_servico(img, s=1.0, o=(0.0, 0.0), q=COZ_SERV):
    img = _desloc(img, s, o, q["piso"], q["fonte_piso"])
    img = _sombra(img, s, o, q["sombra"], "l", 0.15, 0.6)
    img = _desloc(img, s, o, q["parede"], q["fonte_parede"])
    return _desloc(img, s, o, q["vao"], q["fonte_vao"], q["ref_vao"])


# ----------------------------------------------------------------------------------------------------------------------
# Item 13: o vidro da piscina (x 646,2-648,3) entre as pedras de cima (borda em y 1487,9) e de baixo (borda em y 1636,0
# do lado da grama e 1637,0 do lado da água). As pastilhas têm ~8,65 u; as manchas pretas na água junto ao vidro recebem
# a água de algumas pastilhas abaixo (a grade casa), a pedra de baixo volta à borda reta (sem o calombo à direita do
# vidro) e a pedra de cima cobre o toco do vidro e o quadradinho da junção
VIDRO = dict(manchas=[(((648.0, 1500.0, 651.4, 1510.8), "trb"), (0.0, 43.25)),
                      (((648.0, 1515.6, 651.4, 1523.6), "trb"), (0.0, 51.9)),
                      (((648.0, 1530.0, 651.4, 1534.9), "trb"), (0.0, 52.6)),
                      (((648.0, 1558.8, 652.8, 1563.4), "trb"), (0.0, 43.9)),
                      (((648.0, 1590.2, 651.0, 1593.4), "trb"), (0.0, 25.75))],
             borda_baixo=[((648.35, 1633.8, 653.8, 1637.3), "tr")], fonte_baixo=(8.7, 0.0),
             pedra_cima=[((644.4, 1484.6, 648.9, 1488.0), "tlr")], fonte_cima=(-6.0, 0.0))


def piscina_vidro(img, s=1.0, o=(0.0, 0.0), q=VIDRO):
    for zona, d in q["manchas"]:
        img = _desloc(img, s, o, [zona], d)
    img = _desloc(img, s, o, q["borda_baixo"], q["fonte_baixo"])
    return _desloc(img, s, o, q["pedra_cima"], q["fonte_cima"])


# ----------------------------------------------------------------------------------------------------------------------
# Defeitos vistos na conferência (fora do texto dos pedidos)
# o fio cinza logo abaixo do filete do JARDIM 1 (y 980,35-981,2): o travertino de 1,5 u abaixo (veios horizontais)
JARDIM1 = dict(fio=[((1121.0, 980.0, 1230.6, 981.4), "ltb")], fonte=(0.0, 1.5))


def jardim1_fio(img, s=1.0, o=(0.0, 0.0), q=JARDIM1):
    return _desloc(img, s, o, q["fio"], q["fonte"])


# os fios escuros nas pontas da soleira do louceiro 2 (soleira x 2395,35-2459,0, y 811,85-820,8) e os toquinhos nos
# cantos das paredes: a borda da soleira e o travertino do meio dela / de cima
SOLEIRA_L2 = [(((2395.35, 820.8, 2401.8, 822.4), "rb"), (20.0, 0.0)),
              (((2450.3, 820.8, 2453.0, 821.8), "lb"), (-30.0, 0.0)),
              (((2453.0, 820.8, 2459.0, 821.4), ""), (-30.0, 0.0)),
              (((2450.8, 810.6, 2459.0, 811.85), "lt"), (-30.0, 0.0)),
              (((2392.2, 810.4, 2395.4, 811.75), "lt"), (0.0, -2.0)),
              (((2458.9, 810.4, 2462.2, 811.8), "rt"), (0.0, -2.0))]


def soleira_louceiro2(img, s=1.0, o=(0.0, 0.0), q=SOLEIRA_L2):
    for zona, d in q:
        img = _desloc(img, s, o, [zona], d)
    return img


# as manchinhas cinza sob os batentes da porta do louceiro 1 (batentes em x 2228,3-2232,6 e 2273,8-2277,2, até
# y ~631,4; folha em x 2271,1-2274,8; parede da direita a partir de x 2282,2): o travertino / a faixa clara ao lado
LOUCEIRO1 = [(((2227.9, 631.05, 2235.3, 633.8), "lrb"), (10.0, 0.0)),
             (((2232.6, 630.6, 2235.3, 631.05), "rt"), (10.0, 0.0)),
             (((2227.3, 630.55, 2228.75, 631.05), "l"), (10.0, 0.0)),
             (((2259.5, 630.0, 2271.0, 631.9), "ltb"), (-20.0, 0.0)),
             (((2268.4, 634.0, 2271.05, 637.8), "ltb"), (-6.0, 0.0)),
             (((2274.85, 631.3, 2282.15, 634.2), "b"), (0.0, 4.0))]


def batentes_louceiro1(img, s=1.0, o=(0.0, 0.0), q=LOUCEIRO1):
    for zona, d in q:
        img = _desloc(img, s, o, [zona], d)
    return img


# o vaso do hall (vaso de r 17,6 em (2455,0, 1214,25), por cima da face de baixo da parede do lavabo, que vai até
# y 1199,55 e acaba em x 2474,35): a ponta direita da parede reta e nítida, sem os dentes escuros embaixo; a sombra
# manchada do vaso (borda dura e serrilhada) é refeita: travertino limpo com uma sombra suave para baixo e à esquerda
VASO = dict(centro=(2455.0, 1214.25), raio=17.6, parede=(2436.0, 1187.0, 2474.35, 1199.55),
            parede_ponta=[((2469.5, 1187.0, 2474.35, 1199.55), "")], fonte_parede_ponta=(-5.0, 0.0),
            parede_baixo=[((2436.0, 1194.3, 2469.5, 1199.55), "lt")], fonte_parede_baixo=(0.0, -5.0),
            aparador=(2370.0, 1199.55, 2433.2, 1223.8),
            ponta=[((2474.0, 1187.0, 2476.4, 1201.6), "rb")], fonte_ponta=(4.6, 0.0),
            dentes=[(((2433.4, 1199.45, 2438.4, 1201.2), "lrb"), (0.0, 3.0)),
                    (((2467.4, 1199.45, 2474.3, 1201.4), "lb"), (8.0, 0.0))],
            fonte_trav=(55.0, 0.0), sombra_desloc=(-2.2, 2.6), sombra_sig=1.5, sombra_forca=0.22,
            arestas=((2436.0, 2444.6), (2465.3, 2474.35)), cisco=[((2450.0, 1237.0, 2453.4, 1239.6), "ltrb")],
            fonte_cisco=(6.0, 0.0))


def _nao_parede(reg):
    """O peso dos px que não são parede (o vaso e as folhas por cima dela): ficam."""
    L = reg.mean(2)
    croma = reg.max(2) - reg.min(2)
    return 1 - np.clip((178.0 - L) / 20.0, 0, 1) * np.clip((20.0 - croma) / 6.0, 0, 1)


def vaso_hall(img, s=1.0, o=(0.0, 0.0), q=VASO):
    img = _desloc(img, s, o, q["ponta"], q["fonte_ponta"])
    for zona, d in q["dentes"]:
        img = _desloc(img, s, o, [zona], d)
    img = _desloc(img, s, o, q["parede_ponta"], q["fonte_parede_ponta"])
    img = _desloc(img, s, o, q["parede_baixo"], q["fonte_parede_baixo"], manter=_nao_parede)
    for x0, x1 in q["arestas"]:
        img = _aresta_h(img, s, o, x0, x1, q["parede"][3])
    # a sombra: refeita em volta do vaso
    cx, cy = q["centro"]
    R = q["raio"] + 8.0
    jan = V.janela(img, (cx - R, q["parede"][3], cx + R, cy + R), s, o, folga=2)
    X0, Y0, X1, Y1 = jan
    reg = img[Y0:Y1, X0:X1].astype(np.float32)
    xs, ys = V.coords(jan, s, o)
    d = np.hypot(xs[None, :] - cx, ys[:, None] - cy)
    b, g, r_ = reg[..., 0], reg[..., 1], reg[..., 2]
    folha = ((g - r_) > 3) & ((g - b) > 15)
    disco = d <= q["raio"]
    fixo = (ys[:, None] < q["parede"][3]) | V.cob([V.ret(*q["aparador"])], jan, s, o).astype(bool)
    obj = disco | folha
    obj = cv2.dilate(obj.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    sombra_velha = ~obj & ~fixo & (d < R - 1.5) & (((r_ - b) < 28) | (reg.mean(2) < 200))
    k = max(3, int(2.0 * s) | 1)
    zona = cv2.dilate(sombra_velha.astype(np.uint8), np.ones((k, k), np.uint8)) > 0
    # a sombra nova: o vaso, as folhas e o aparador deslocados para baixo e à esquerda, desfocados
    dx, dy = q["sombra_desloc"]
    M = np.float32([[1, 0, dx * s], [0, 1, dy * s]])
    proj = cv2.warpAffine((obj | fixo & (ys[:, None] >= q["parede"][3])).astype(np.float32), M, (X1 - X0, Y1 - Y0))
    S = cv2.GaussianBlur(proj, (0, 0), q["sombra_sig"] * s) * q["sombra_forca"]
    zona |= (S > 0.01) & ~obj & ~fixo & (d < R)
    a = cv2.GaussianBlur(zona.astype(np.float32), (0, 0), max(0.6 * s, 0.5))
    a = np.where(obj | fixo, 0.0, np.maximum(a, zona.astype(np.float32) * (d < R - 2)))
    a *= np.clip((R - d) / 2.0, 0, 1)
    fx = int(round(q["fonte_trav"][0] * s))
    trav = img[Y0:Y1, X0 + fx:X1 + fx].astype(np.float32)
    novo = trav * (1 - S)[..., None]
    reg = reg * (1 - a[..., None]) + novo * a[..., None]
    img = F._por(img, jan, reg)
    return _mancha(img, s, o, q["cisco"], q["fonte_cisco"])


# o pilar do canto do pano de vidro do estar: um retângulo de bordas retas (x 2390,55-2404,15, y 1462,5-1476,4), no
# perfil vertical do próprio pilar (mais escuro em cima), no lugar do canto arredondado e do halo claro
PILAR = dict(ret=(2390.55, 1462.5, 2404.15, 1476.4), amostra_x=(2391.5, 2395.5), perfil_ate=1475.2,
             grama=[((2398.7, 1476.4, 2404.4, 1477.8), "lrb")], fonte_grama=(0.0, 2.2))


def pilar_estar(img, s=1.0, o=(0.0, 0.0), q=PILAR):
    x0, y0, x1, y1 = q["ret"]
    jan, reg = F._reg(img, s, o, q["ret"], folga=2)
    ja, ra = F._reg(img, s, o, (q["amostra_x"][0], jan[1] / s + o[1], q["amostra_x"][1], jan[3] / s + o[1]), folga=0)
    n = min(ra.shape[0], reg.shape[0])
    perfil = np.median(ra[:n], axis=1)
    _, ys = V.coords(jan, s, o)
    k = int(np.searchsorted(ys[:n], q["perfil_ate"]))
    perfil[k:] = perfil[k - 1]
    novo = reg.copy()
    novo[:n] = perfil[:, None, :]
    a = V.cob([V.ret(*q["ret"])], jan, s, o)[..., None]
    img = F._por(img, jan, reg * (1 - a) + novo * a)
    return _desloc(img, s, o, q["grama"], q["fonte_grama"])


# a janela da pia da cozinha: o "carimbo" branco na parede da esquerda (a parede ao lado) e, na ponta da direita, o
# bloco listrado do caixilho antigo (x 2407,8-2417,1) vira a bancada (a de baixo), com o batente da ponta esquerda
# (x 2197,75-2202,1) espelhado junto à parede da direita (face em x 2417,15)
JANELA_PIA = dict(carimbo=[((2189.0, 248.3, 2197.65, 255.6), "ltb")], fonte_carimbo=(-8.5, 0.0),
                  bloco=[((2404.6, 244.62, 2417.15, 258.3), "lb")], fonte_bloco=(0.0, 14.0),
                  batente=(2197.75, 244.3, 2202.1, 253.3), batente_x=2412.8, borda=(2404.45, 2412.9, 244.58))


def janela_pia(img, s=1.0, o=(0.0, 0.0), q=JANELA_PIA):
    img = _desloc(img, s, o, q["carimbo"], q["fonte_carimbo"])
    img = _desloc(img, s, o, q["bloco"], q["fonte_bloco"])
    x0, x1, y = q["borda"]
    img = _aresta_h(img, s, o, x0, x1, y, -1.2, 1.2)
    return _espelho(img, s, o, q["batente"], q["batente_x"], "b")


# o encontro de paredes na faixa das portas de correr entre o BH 1 e o quarto 1: a folha emoldurada (x 1992,0-1995,65)
# descia até y 344,2, por cima da cortina; acaba no trilho como as outras (contorno de baixo em y 340,95-341,5) e a
# cortina (período de 12,35 u) volta por baixo dela. O resto dos encontros (Q3/Q2 e BH 1/Q1) segue o desenho das
# outras pontas das faixas e fica como está
FOLHA_BH1 = dict(cortina=[((1990.9, 341.5, 1996.4, 345.2), "b")], fonte=(12.35, 0.0),
                 contorno=(1991.95, 340.95, 1995.65, 341.5), contorno_amostra=(1992.1, 328.0, 1992.45, 338.0))


def folha_bh1_q1(img, s=1.0, o=(0.0, 0.0), q=FOLHA_BH1):
    img = _desloc(img, s, o, q["cortina"], q["fonte"])
    return F._parede(img, s, o, q["contorno"], q["contorno_amostra"])


# o retângulo de registro de cada correção no 12K (a janela que se mexe pode ser maior)
ITENS = {"cabeceira_q3": (1330.0, 360.0, 1460.0, 520.0), "cabeceira_q2": (1380.0, 340.0, 1560.0, 480.0),
         "cabeceira_q1": (2000.0, 400.0, 2200.0, 560.0), "cabeceira_externo": (3080.0, 700.0, 3200.0, 880.0),
         "porta_corredor": (2200.0, 700.0, 2360.0, 880.0), "janela_escritorio": (2700.0, 880.0, 2860.0, 1000.0),
         "manchas_servico": (2440.0, 400.0, 2720.0, 600.0), "cozinha_servico": (2380.0, 340.0, 2540.0, 520.0),
         "piscina_vidro": (580.0, 1460.0, 720.0, 1680.0), "jardim1_fio": (1090.0, 900.0, 1260.0, 1040.0),
         "soleira_louceiro2": (2340.0, 760.0, 2500.0, 880.0), "batentes_louceiro1": (2150.0, 580.0, 2310.0, 700.0),
         "vaso_hall": (2380.0, 1150.0, 2540.0, 1290.0), "pilar_estar": (2340.0, 1400.0, 2480.0, 1540.0),
         "janela_pia": (2160.0, 200.0, 2440.0, 300.0), "folha_bh1_q1": (1930.0, 260.0, 2050.0, 380.0)}
JANELA = {}


def item(img, nome, s=1.0, origem=(0.0, 0.0)):
    return globals()[nome](img, s, origem)


def main(so=None):
    c, pav = PLANTA.split("_")
    base = cv2.imread(str(EP.PROJ / EP.PLANTAS[PLANTA][0]))
    nomes = [n for n in ITENS if not so or n in so]
    for f in EP.PLANTAS[PLANTA]:
        im = cv2.imread(str(EP.PROJ / f))
        for nome in nomes:
            im = item(im, nome)
        cv2.imwrite(str(EP.PROJ / f), im)
        if f == EP.PLANTAS[PLANTA][0]:
            novo = im
    pf = EP.PROJ / f"POE642_Casa{c}/entrega/POE642_Casa{c}_PH_{pav}_entrega.png"
    pr = cv2.imread(str(pf))
    pr[:2160] = novo
    cv2.imwrite(str(pf), pr)
    for op in os.environ.get("OPCOES", "AB"):
        rel = EP.PROJ / f"POE642_Casa{c}/entrega/POE642_Casa{c}_PH_{pav}_12K_opcao_{op}.jpg"
        pil = Image.open(rel)
        dpi = pil.info.get("dpi", (743, 743))
        im = cv2.cvtColor(np.array(pil.convert("RGB")), cv2.COLOR_RGB2BGR)
        del pil
        cinza = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        for nome in nomes:
            sx, org, cc = DD._registro(base, cinza, DZ, ITENS[nome])
            im = item(im, nome, sx, org)
            print(f"   {op}: {nome} (registro {cc:.3f}, escala {sx:.3f})")
        Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).save(rel, quality=95, subsampling=0, dpi=dpi)
        del im, cinza


if __name__ == "__main__":
    main(sys.argv[1:] or None)
