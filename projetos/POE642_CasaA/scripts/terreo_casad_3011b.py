"""Casa D Térreo, 30/11 (b): a faixa do meio (varanda gourmet e deck, living/jantar, hall, adega, lavabo e o jardim
dele, elevador) na conferência item a item do 12K B (`conf_cd/resultado_T_001-040.md`, `resultado_T_041-079.md` e
`resultado_D_regras.md`).

Os pedidos antigos que ainda aparecem no último 12K B entregue, e os defeitos achados no caminho (Obs.); cada função
abaixo é um deles:

- **folhas_correr** (item 56, "CORRIJA OS LINKS ENTRE AS FOLHAS DE CORRER"): as 4 folhas de vidro entre a varanda e o
  living redesenhadas (o perfil de vidro e contorno preto das de antes, cada plano o seu): as do meio se encontram na
  junta do meio (sem a fresta de piso), as das pontas vão do arremate até passar por cima da do meio (o trespasse,
  com o topo preto das duas), sem as peças cinza sem contorno nas juntas.
- **linhas_living** e **linhas_hall** (R12): as linhas retas cinza que parecem emenda no travertino (living, y 738 a
  741, x 1810 a 1905, e o resto de letrinhas junto ao montante; hall, y 1049 a 1052, x 2257 a 2411) voltam ao
  travertino em volta.
- **mesas_varanda** (item 59, "TOM PEDRA TERRACOTA RAJADA E MADEIRA NOGUEIRA"): as 2 mesas de centro do estar da
  varanda com o contorno liso (a oval numa elipse de pedra terracota rajada, a redonda num círculo de nogueira por cima
  dela), sem a escada de px, sem o aro claro da mesa antiga e sem o crescente terracota; o tapete em volta refeito.
- **banco_varanda** (item 28, R23-b): o borrão cinza à esquerda do banco da varanda e os tracinhos da beira do tapete
  nas pontas dele saem (o Bege Bahia ao lado), com a sombra curta do banco.
- **poltronas_terracota** (itens 12 e 23, R23-a): os halos cinza serrilhados, o risco e os carocinhos à esquerda das 2
  poltronas terracota e do pufe saem (o travertino ao lado), com a beira lisa das peças e a sombra curta; o fio
  esverdeado com pontinhos da borda esquerda do tapete vai ao tom do tapete, e a borda fica reta.
- **banco_b1** (itens 46 e 53): sai o filete branco da borda esquerda do banco B1 do living e o retângulo refeito do
  tapete em volta dele (a trama do tapete ao lado, a beira clara do tapete continuada), com a sombra curta do banco.
- **poltronas_estar** (itens 13 e 21): as 4 poltronas creme do estar do jantar voltam inteiras (o PNG da biblioteca na
  mesma pose), sem a concha meio coberta de travertino, sem os halos brancos serrilhados e sem o arco cinza antigo; o
  travertino em volta refeito.
- **elevador** (R25, R19-g, R10-c): a cabine do Térreo no modelo das outras casas e do Subsolo da D (aço escovado com
  o X, corrimãos nas 3 paredes sem porta, folhas telescópicas em inox, soleira em inox com as faces dos batentes); a
  parede da direita inteira (sem os vãos e a trava solta), os braços pretos fora do vinílico e o rótulo ELEVADOR no
  meio da cabine, sem a caixa clara.
- **vaso_lavabo** (R22): o "D" marrom chapado do lavabo vira a bacia Carrara da biblioteca dos banhos 1 a 3; os 2
  riscos retos do piso que partiam dele saem.
- **bancada_lavabo** (item 1, obs.): a faixa verde e branca entre a parede e a bancada do lavabo vira a moldura cinza
  da bancada; a borda serrilhada do travertino junto a ela fica reta, e o dente do canto da moldura sai.
- **x_lavabo** (R8, R10-b): no jardim do lavabo, o X quebrado de traços brancos e grossos e os cacos em volta do rótulo
  saem; entra um X só, de canto a canto, no tracejado fino cinza claro dos outros jardins, fora das plantas e do rótulo.

Fica para a passada seguinte (pedido do 30/11): os poros do travertino (item 9) e o tom das soleiras (R3, item 42).
A final B (`..._final_rotulos_B.png`) ainda está como antes de 17/11 no banco do living (o de linho, sem o B1) e nas
mesas da varanda (os seixos claros): ali `banco_b1` e `mesas_varanda` conferem a peça e não fazem nada; as folhas de
correr dela, também de antes, saem no desenho novo.
O detalhe de cada uma está no comentário junto dela. Tudo em unidades da planta (os px da final de 3840), medido no
registro local de cada caixa de `ITENS`.

Final A e B, prancha e 12K A e B (pelo registro local).

  python3 terreo_casad_3011b.py [itens]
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
import um_pav_casaa_2511d as DD                  # noqa: E402
import terreo_casac_2711f as F                   # noqa: E402
import biblioteca_terreo_casaa_1211 as BT        # noqa: E402

PLANTA = "D_Terreo"
DZ = json.loads((EP.PROJ / "POE642_Book/checklist/dados/doze_k.json").read_text())[PLANTA]
PX_M = 59.7059


# ----------------------------------------------------------------------------------------------------------------------
# auxiliares (tudo em unidades da planta)
def _croma(reg):
    """(R - B) / R: o quanto o px é quente (a nogueira, o couro, o terracota; o tapete e o travertino ficam baixos)."""
    return (reg[..., 2] - reg[..., 0]) / np.maximum(reg[..., 2], 1.0)


def _disco(u, s):
    k = max(1, int(round(u * s)))
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1, 2 * k + 1))


def _ganho(reg, fon, anel):
    """O ganho por canal que leva o tom da fonte (deslocada) ao tom do lugar, no anel de px limpos em volta da zona."""
    if anel.sum() < 20:
        return np.ones(3, np.float32)
    return (np.median(reg[anel], 0) / np.maximum(np.median(fon[anel], 0), 1.0)).astype(np.float32)


def _copia_v(img, s, o, r, dy, lados="lrtb", pena=0.4):
    """O retângulo r recebe os px de `dy` unidades acima (negativo) ou abaixo, nas mesmas colunas (uma beira em pé
    continua), com a emenda macia nos `lados`."""
    jan, reg = F._reg(img, s, o, r, folga=2)
    X0, Y0, X1, Y1 = jan
    D = int(round(dy * s))
    fon = img[Y0 + D:Y1 + D, X0:X1].astype(np.float32)
    a = G._pena(jan, s, o, r, lados, pena)
    return F._por(img, jan, reg * (1 - a[..., None]) + fon * a[..., None])


def _sombra_peca(a, s, forca, d=(-1.0, 1.3), sig=1.2):
    """O fator (0..1) da sombra curta de uma peça (alfa `a`) no piso, como a das peças pousadas em 17/11
    (`instalacao_terreo_casad_1711._pousar`: 1 unidade à esquerda, 1,3 abaixo, macia), fora da peça."""
    h, w = a.shape
    Ms = np.float32([[1, 0, d[0] * s], [0, 1, d[1] * s]])
    sb = cv2.GaussianBlur(cv2.warpAffine(a, Ms, (w, h)), (0, 0), max(sig * s, 0.6)) * (1 - a)
    return 1 - forca * sb


# ----------------------------------------------------------------------------------------------------------------------
# Itens 46 e 53 (o banco do living): o B1 entrou em 17/11 (`instalacao_terreo_casad_1711.banco_b1`) com um filete
# branco-azulado na borda esquerda (x 2206,8 a 2207,6), fora da nogueira, e o tapete em volta dele ficou num retângulo
# refeito mais liso, com a borda à vista (x 2204, y 1103,5 e 1214). O tapete do retângulo inteiro (menos o banco) volta
# do tapete de logo à esquerda, nas mesmas linhas (a trama é deitada: as linhas continuam), `dx` unidades ao lado (fora
# do retângulo velho), no tom do tapete em volta (o ganho no anel de fora, à esquerda, em cima e embaixo); a emenda
# macia nas bordas. O banco fica com os px dele (a nogueira e o couro: o px quente, `_croma`), e o filete branco, que
# não é quente, sai com o tapete. Por cima do tapete novo, a sombra curta do banco (a da instalação, `sombra`).
BANCO_B1 = dict(caixa=(2205.4, 1103.4, 2241.4, 1211.6), zona=(2201.5, 1100.5, 2240.6, 1216.5), dx=-42.0,
                croma=(0.24, 0.22), sombra=0.32, pena=0.8,
                # a beira do tapete à direita (a faixa clara e o fio escuro junto ao travertino) volta da beira de
                # cima e de baixo do banco, deslocada em pé: (y0, y1, dy) de cada pedaço, e a faixa em x
                beira=((2240.0, 2243.6), [(1099.0, 1143.0, -44.0), (1143.0, 1187.0, -88.0), (1187.0, 1218.0, 36.0)]))


def banco_b1(img, s=1.0, o=(0.0, 0.0), q=BANCO_B1):
    zx0, zy0, zx1, zy1 = q["zona"]
    (bx0, bx1), pedacos = q["beira"]
    jan, reg = F._reg(img, s, o, (zx0 - 3, zy0 - 3, bx1 + 1, zy1 + 3), folga=2)
    X0, Y0, X1, Y1 = jan
    d = int(round(q["dx"] * s))
    fon = img[Y0:Y1, X0 + d:X1 + d].astype(np.float32)
    xs, ys = V.coords(jan, s, o)
    X, Y = np.meshgrid(xs, ys)
    # o banco: o px quente dentro da caixa, cheio (sem buracos) e com a beira macia do próprio px
    caixa = V.cob([V.ret(*q["caixa"])], jan, s, o) > 0.5
    c0, cl = q["croma"]
    ab = np.clip((_croma(reg) - c0) / cl, 0, 1) * caixa
    if (ab > 0.5).sum() < 0.4 * caixa.sum():
        # sem o B1 (a final B de antes de 17/11 ainda tem o banco de linho): nada a fazer aqui
        return img
    nucleo = cv2.morphologyEx((ab > 0.5).astype(np.uint8), cv2.MORPH_CLOSE, _disco(1.0, s))
    cont, _ = cv2.findContours(nucleo, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cheio = np.zeros_like(nucleo)
    if cont:
        cv2.drawContours(cheio, [max(cont, key=cv2.contourArea)], -1, 1, -1)
    cheio = cv2.erode(cheio, _disco(0.4, s)).astype(np.float32)
    ab = np.maximum(ab * cv2.dilate(cheio, _disco(1.0, s)), cheio)
    # a beira do tapete à direita, em pé, pedaço a pedaço (emenda macia de 1 unidade entre eles)
    beira = np.zeros(reg.shape, np.float32)
    peso = np.zeros(reg.shape[:2], np.float32)
    for y0, y1, dy in pedacos:
        D = int(round(dy * s))
        f = np.zeros(reg.shape, np.float32)
        a0, a1 = max(0, -D - Y0), min(reg.shape[0], img.shape[0] - Y0 - D)
        f[a0:a1] = img[Y0 + a0 + D:Y0 + a1 + D, X0:X1].astype(np.float32)
        w = np.clip(np.minimum(Y - (y0 - 0.5), (y1 + 0.5) - Y), 0, 1)
        beira += f * w[..., None]
        peso += w
    beira /= np.maximum(peso, 1e-3)[..., None]
    ab_ = G._pena(jan, s, o, (bx0, zy0, bx1, zy1), "lr", 0.5) * (1 - ab)
    reg = reg * (1 - ab_[..., None]) + beira * ab_[..., None]
    # o tapete novo: o de logo à esquerda, nas mesmas linhas, no tom do anel de fora (esquerda, cima, baixo)
    zona = G._pena(jan, s, o, q["zona"], "ltrb", q["pena"])
    anel = ((X < zx0) & (X > zx0 - 2.5) & (Y > zy0) & (Y < zy1)) | \
           (((Y < zy0) & (Y > zy0 - 2.5)) | ((Y > zy1) & (Y < zy1 + 2.5))) & (X > zx0) & (X < zx1 - 2)
    novo = fon * _ganho(reg, fon, anel)
    novo *= _sombra_peca(ab, s, q["sombra"])[..., None]
    a = zona * (1 - ab)
    reg = reg * (1 - a[..., None]) + novo * a[..., None]
    return F._por(img, jan, reg)


# ----------------------------------------------------------------------------------------------------------------------
# Itens 12 e 23 (obs.) e R23-a: à esquerda das 2 poltronas terracota e do pufe do living, sobre o travertino, halos
# cinza serrilhados (1903 a 1921 x 1100 a 1240), um risco escuro em (1904-1915, 1144) e uma faixa clara acinzentada
# junto ao tapete; na borda esquerda do tapete (x 1920,8 a 1922), de ponta a ponta, um fio esverdeado com pontinhos.
# O travertino da faixa (de `zona[0]` à borda do tapete, e numa tira junto à borda de ponta a ponta, que fica reta)
# volta do travertino de logo à esquerda, nas mesmas linhas (o veio é deitado), no tom do anel de fora, menos as peças
# (o px quente, o terracota e o linho do pufe, levado à casca convexa de cada uma: a beira lisa, sem os carocinhos
# grudados); por cima, a sombra curta das peças. No fio da borda do tapete (e no da beira de cima junto ao canto), a
# cor do tapete ao lado na luz do próprio px: os pontinhos esverdeados viram a trama cinza do tapete.
POLTRONAS_T = dict(zona=(1897.5, 1092.0, 1920.9, 1246.0), dx=-24.0, croma=(0.19, 0.06), sombra=0.30,
                   pecas=[(1902.0, 1096.0, 1952.0, 1150.0), (1910.0, 1150.0, 1945.0, 1183.0),
                          (1902.0, 1183.0, 1952.0, 1240.0)],
                   # a beira esquerda do tapete reta de ponta a ponta (os fiapos que passam dela saem)
                   tira=(1916.0, 1049.4, 1920.9, 1291.0),
                   fio=(1920.5, 1924.0, 1049.0, 1292.0), tapete=(1925.0, 1929.0),
                   # o canto de cima: o fio da beira de cima (esverdeado junto ao canto), até `topo[2]`, com rampa
                   topo=(1920.5, 1049.3, 1960.0, 1052.6),
                   # o carocinho marrom-escuro grudado na beira de baixo da poltrona de cima (não é da peça: os px
                   # mais escuros que o terracota saem do alfa)
                   restos=[(1917.6, 1135.6, 1920.8, 1139.4)], escuro=110.0)


def _pecas_quentes(reg, jan, s, o, caixas, croma, abre=1.5, restos=(), escuro=110.0):
    """O alfa (0..1) das peças quentes nas caixas, liso e antisserrilhado: o px quente (`_croma`, a rampa `croma`),
    cheio (sem buracos), aberto (`abre` unidades) e levado à casca convexa de cada peça (as poltronas e o pufe são
    convexos: os carocinhos e o halo grudados na beira ficam de fora); nos `restos`, os px mais escuros que `escuro`
    (um carocinho quente grudado na peça) não contam."""
    caixa = V.cob([V.ret(*c) for c in caixas], jan, s, o) > 0.5
    c0, cl = croma
    ab = np.clip((_croma(reg) - c0) / cl, 0, 1) * caixa
    if restos:
        resto = (V.cob([V.ret(*r) for r in restos], jan, s, o) > 0.5) & (reg.mean(2) < escuro)
        ab *= 1 - cv2.dilate(resto.astype(np.uint8), _disco(0.3, s))
    nucleo = cv2.morphologyEx((ab > 0.5).astype(np.uint8), cv2.MORPH_CLOSE, _disco(1.0, s))
    cont, _ = cv2.findContours(nucleo, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cheio = np.zeros_like(nucleo)
    for c in cont:
        if cv2.contourArea(c) > 30 * s * s:
            cv2.drawContours(cheio, [c], -1, 1, -1)
    cheio = cv2.morphologyEx(cheio, cv2.MORPH_OPEN, _disco(abre, s))
    cont, _ = cv2.findContours(cheio, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    casca = np.zeros(cheio.shape, np.float32)
    for c in cont:
        cv2.drawContours(casca, [cv2.convexHull(c)], -1, 1.0, -1)
    return cv2.GaussianBlur(casca, (0, 0), max(0.35 * s, 0.4))


def poltronas_terracota(img, s=1.0, o=(0.0, 0.0), q=POLTRONAS_T):
    zx0, zy0, zx1, zy1 = q["zona"]
    fx0, fx1, fy0, fy1 = q["fio"]
    jan, reg = F._reg(img, s, o, (zx0 - 3, fy0 - 4, max([q["topo"][2]] + [c[2] for c in q["pecas"]]) + 2, fy1 + 4),
                      folga=2)
    X0, Y0, X1, Y1 = jan
    xs, ys = V.coords(jan, s, o)
    X, Y = np.meshgrid(xs, ys)
    ab = _pecas_quentes(reg, jan, s, o, q["pecas"], q["croma"], restos=q["restos"], escuro=q["escuro"])
    # 1. o fio da borda do tapete (e o da beira de cima junto ao canto): a cor do tapete ao lado, na mesma altura, na
    # luz do próprio px (os pontinhos esverdeados viram a trama cinza do tapete)
    tap = (X > q["tapete"][0]) & (X < q["tapete"][1]) & (ab < 0.01)
    col = (xs > q["tapete"][0]) & (xs < q["tapete"][1])
    cor_t = np.zeros((reg.shape[0], 1, 3), np.float32)
    den = cv2.GaussianBlur(tap.astype(np.float32), (0, 0), 3.0 * s)
    for c in range(3):
        num = cv2.GaussianBlur(np.where(tap, reg[..., c], 0).astype(np.float32), (0, 0), 3.0 * s)
        cor_t[:, 0, c] = np.median((num / np.maximum(den, 1e-3))[:, col], axis=1)
    novo_fio = cor_t / np.maximum(cor_t.mean(2, keepdims=True), 1.0) * reg.mean(2)[..., None]
    tx0, ty0, tx1, ty1 = q["topo"]
    rampa = np.clip((tx1 - X) / 15.0, 0, 1)
    a = np.maximum(G._pena(jan, s, o, (fx0, fy0, fx1, fy1), "lrtb", 0.4),
                   G._pena(jan, s, o, q["topo"], "tb", 0.4) * rampa) * (1 - ab)
    reg = reg * (1 - a[..., None]) + novo_fio * a[..., None]
    # 2. o travertino à esquerda: o de logo ao lado, nas mesmas linhas, no tom do anel de fora, com a sombra das peças
    d = int(round(q["dx"] * s))
    fon = img[Y0:Y1, X0 + d:X1 + d].astype(np.float32)
    anel = ((X < zx0) & (X > zx0 - 2.5) & (Y > zy0) & (Y < zy1)) | \
           (((Y < zy0) & (Y > zy0 - 2.5)) | ((Y > zy1) & (Y < zy1 + 2.5))) & (X > zx0) & (X < zx1 - 1)
    novo = fon * _ganho(reg, fon, anel)
    novo *= _sombra_peca(ab, s, q["sombra"])[..., None]
    a = np.maximum(G._pena(jan, s, o, q["zona"], "ltb", 0.8), G._pena(jan, s, o, q["tira"], "ltb", 0.8)) * (1 - ab)
    reg = reg * (1 - a[..., None]) + novo * a[..., None]
    return F._por(img, jan, reg)


# ----------------------------------------------------------------------------------------------------------------------
# Itens 13 e 21 (obs.): as 4 poltronas creme do estar do jantar (o PNG `living/poltrona-creme-madeira-render` da
# biblioteca da Casa D, pousado em 16/11 por `alternativa1_terreo_casad_1611.estar`) tinham a parte de trás da concha,
# a que fica sobre o travertino, coberta por um travertino refeito de borda serrilhada (a concha meio transparente,
# com o veio da pedra), halos brancos serrilhados e a sombra cinza velha em volta, e um arco cinza de um desenho
# antigo junto à de cima à direita (2280 a 2300 x 762 a 800). O travertino em volta de cada poltrona (até `dilata`
# unidades da peça, fora do tapete redondo) volta do travertino limpo da mesma linha, `desl` unidades ao lado (o
# primeiro deslocamento cuja fonte é travertino limpo: fora das poltronas, do tapete, das mesinhas e das caixas
# `fora`), na luz do travertino em volta (a baixa frequência do lugar sobre a da fonte). As poltronas voltam inteiras,
# o mesmo PNG na mesma pose (o centro, o lado e o giro de `estar`, conferidos sobre o 12K: só a concha velha difere),
# com a sombra curta das peças (`BT.SOMBRAS["movel"]`) sobre o travertino novo; sobre o tapete, sem sombra nova (a de
# antes ficou). As 2 mesinhas de nogueira, pousadas depois das poltronas, voltam por cima (os px de antes no disco
# delas).
POLTRONAS_E = dict(png="living/poltrona-creme-madeira-render",
                   pecas=[(2270.4757, 784.9518, 52.2198, -45.4169), (2154.4953, 784.9503, 52.2198, 46.8641),
                          (2270.4757, 900.9337, 52.2198, -136.8395), (2154.4953, 900.9321, 52.2197, 135.3907)],
                   tapete=(2213.15, 843.05, 92.45), mesinhas=[(2126.80, 820.95, 10.2), (2236.26, 921.74, 10.2)],
                   caixa=(2085.0, 735.0, 2340.0, 962.0), dilata=8.0,
                   desl=[(45.0, 0.0), (60.0, 0.0), (-45.0, 0.0), (-60.0, 0.0), (90.0, 0.0), (-90.0, 0.0),
                         (120.0, 0.0), (150.0, 0.0), (180.0, 0.0), (0.0, -45.0), (0.0, 45.0)],
                   fora=[(1990.0, 760.0, 2107.0, 960.0), (2350.0, 785.0, 2520.0, 920.0),
                         (2360.0, 905.0, 2440.0, 980.0)],
                   luz=6.0)
BIB_D = EP.PROJ / "POE642_CasaD" / "biblioteca-objetos" / "02-terreo"


def _ler_d(rel):
    """Um PNG da biblioteca da Casa D (BGRA float), recortado no alfa (como `alternativa1_terreo_casad_1611.ler`)."""
    P = cv2.imread(str(BIB_D / f"{rel}.png"), cv2.IMREAD_UNCHANGED).astype(np.float32)
    ys, xs = np.nonzero(P[..., 3] > 8)
    return np.ascontiguousarray(P[ys.min():ys.max() + 1, xs.min():xs.max() + 1])


def _preencher(img, jan, alvo, limpo, desl, s):
    """Cada px de `alvo` (bool, na janela) recebe o px da imagem no primeiro deslocamento (unidades) de `desl` cuja
    fonte cai em `limpo` (bool, na janela; fora dela não conta); devolve (novo, feito)."""
    X0, Y0, X1, Y1 = jan
    h, w = alvo.shape
    novo = np.zeros((h, w, 3), np.float32)
    feito = np.zeros((h, w), bool)
    falta = alvo.copy()
    for dx, dy in desl:
        DX, DY = int(round(dx * s)), int(round(dy * s))
        ii, jj = np.nonzero(falta)
        si, sj = ii + DY, jj + DX
        ok = (si >= 0) & (si < h) & (sj >= 0) & (sj < w)
        ok[ok] &= limpo[si[ok], sj[ok]]
        novo[ii[ok], jj[ok]] = img[Y0 + si[ok], X0 + sj[ok]]
        feito[ii[ok], jj[ok]] = True
        falta[ii[ok], jj[ok]] = False
        if not falta.any():
            break
    return novo, feito


def _luz(reg, novo, ok_lugar, ok_novo, sig):
    """`novo` na luz do lugar: a baixa frequência do lugar (os px `ok_lugar`, levados para dentro) sobre a de `novo`."""
    def baixa(im, m):
        d = cv2.GaussianBlur(m.astype(np.float32), (0, 0), sig)
        return cv2.GaussianBlur(im * m[..., None], (0, 0), sig) / np.maximum(d, 1e-4)[..., None]
    return novo * baixa(reg, ok_lugar) / np.maximum(baixa(novo, ok_novo), 1.0)


def poltronas_estar(img, s=1.0, o=(0.0, 0.0), q=POLTRONAS_E):
    jan, reg = F._reg(img, s, o, q["caixa"], folga=0)
    X0, Y0, X1, Y1 = jan
    xs, ys = V.coords(jan, s, o)
    X, Y = np.meshgrid(xs, ys)
    P = _ler_d(q["png"])
    branco = P.copy()
    branco[..., :3] = 255
    pose = [((cx - o[0]) * s - X0, (cy - o[1]) * s - Y0, lado * P.shape[1] / P.shape[0] * s, lado * s, g)
            for cx, cy, lado, g in q["pecas"]]
    A = np.zeros(reg.shape[:2], np.float32)
    for px, py, wt, ht, g in pose:
        A = np.maximum(A, BT.pousar(np.zeros(reg.shape, np.float32), branco, px, py, wt, ht, g, [], PX_M * s)[..., 0]
                       / 255)
    tcx, tcy, R = q["tapete"]
    r = np.hypot(X - tcx, Y - tcy)
    mes = np.zeros(reg.shape[:2], bool)
    for mx, my, mr in q["mesinhas"]:
        mes |= np.hypot(X - mx, Y - my) < mr
    fora = V.cob([V.ret(*c) for c in q["fora"]], jan, s, o) > 0.01
    # a zona: até `dilata` unidades das poltronas, fora do tapete (a beira dele fica) e das mesinhas
    zb = cv2.dilate((A > 0.02).astype(np.uint8), _disco(q["dilata"], s)).astype(bool) & (r > R + 0.3) & ~mes
    zs = cv2.GaussianBlur(zb.astype(np.float32), (0, 0), max(0.5 * s, 0.5)) * np.clip((r - R - 0.3) / 0.5, 0, 1)
    zs *= ~cv2.dilate(mes.astype(np.uint8), _disco(0.3, s)).astype(bool)
    alvo = zs > 0.001
    perto = cv2.dilate(zb.astype(np.uint8), _disco(1.5, s)).astype(bool)
    limpo = ~perto & (r > R + 2.0) & ~cv2.dilate((A > 0.01).astype(np.uint8), _disco(3.0, s)).astype(bool) & \
        ~cv2.dilate(mes.astype(np.uint8), _disco(2.0, s)).astype(bool) & ~fora
    novo, feito = _preencher(img, jan, alvo, limpo, q["desl"], s)
    lugar = limpo & (cv2.dilate(zb.astype(np.uint8), _disco(4 * q["luz"], s)) > 0)
    novo = _luz(reg, novo, lugar, feito, q["luz"] * s)
    zs *= feito
    piso = reg * (1 - zs[..., None]) + novo * zs[..., None]
    # as poltronas inteiras de novo: com a sombra curta sobre o travertino, sem sombra nova sobre o tapete
    com = piso.copy()
    sem = piso.copy()
    for px, py, wt, ht, g in pose:
        com = BT.pousar(com, P, px, py, wt, ht, g, BT.SOMBRAS["movel"], PX_M * s)
        sem = BT.pousar(sem, P, px, py, wt, ht, g, [], PX_M * s)
    w = np.clip((r - R + 0.5) / 1.0, 0, 1)[..., None]
    out = sem * (1 - w) + com * w
    # as mesinhas por cima, como estavam
    ms = cv2.GaussianBlur(mes.astype(np.float32), (0, 0), max(0.3 * s, 0.4))[..., None]
    out = out * (1 - ms) + reg * ms
    return F._por(img, jan, out)


# ----------------------------------------------------------------------------------------------------------------------
# Item 28 (obs.) e R23-b: à esquerda do banco do estar da varanda, sobre o Bege Bahia, um borrão cinza em pé (1451 a
# 1459 x 1025 a 1131) e, junto à beira do tapete nas pontas do banco, dois tracinhos escuros (1466,5 x 1021 e 1130).
# O Bege Bahia da faixa (até a beira do tapete, de cima a baixo do banco, com os tracinhos) volta do Bege Bahia de `dx`
# unidades à esquerda, nas mesmas linhas, no tom do anel de fora, menos o banco (o retângulo dele, medido no registro
# local); por cima, a sombra curta do banco, só no Bege Bahia (no tapete, embaixo do banco, a sombra de antes fica).
BANCO_VARANDA = dict(banco=(1457.9, 1022.55, 1491.9, 1128.8), zona=(1446.0, 1013.0, 1467.2, 1140.0), dx=-22.0,
                     sombra=0.30)


def banco_varanda(img, s=1.0, o=(0.0, 0.0), q=BANCO_VARANDA):
    zx0, zy0, zx1, zy1 = q["zona"]
    jan, reg = F._reg(img, s, o, (zx0 - 3, zy0 - 3, q["banco"][2] + 2, zy1 + 3), folga=2)
    X0, Y0, X1, Y1 = jan
    xs, ys = V.coords(jan, s, o)
    X, Y = np.meshgrid(xs, ys)
    d = int(round(q["dx"] * s))
    fon = img[Y0:Y1, X0 + d:X1 + d].astype(np.float32)
    ab = V.cob([V.ret(*q["banco"])], jan, s, o)
    anel = ((X < zx0) & (X > zx0 - 2.5) & (Y > zy0) & (Y < zy1)) | \
           (((Y < zy0) & (Y > zy0 - 2.5)) | ((Y > zy1) & (Y < zy1 + 2.5))) & (X > zx0) & (X < zx1 - 1)
    novo = fon * _ganho(reg, fon, anel) * _sombra_peca(ab, s, q["sombra"])[..., None]
    a = G._pena(jan, s, o, q["zona"], "ltb", 0.8) * (1 - ab)
    reg = reg * (1 - a[..., None]) + novo * a[..., None]
    return F._por(img, jan, reg)


# ----------------------------------------------------------------------------------------------------------------------
# Item 1 (obs.): a bancada de granito marrom do lavabo. Em cima, entre a parede e a bancada (2576 a 2606 x 1210,6 a
# 1213), sobrava uma faixa verde e branca de um resto antigo; à esquerda, a borda do travertino junto à bancada era
# serrilhada, com um halo cinza (2575 a 2576,4, de 1211 a 1329), e o canto de baixo à esquerda da moldura tinha um
# dente escuro. (1) O dente: a moldura de baixo continua para a esquerda (a mesma linha, `dx`) e a da esquerda continua
# para baixo (`dy`), até a quina. (2) O travertino da faixa da esquerda, até a moldura da bancada, volta do travertino
# limpo da mesma linha, no primeiro deslocamento para a esquerda que cai fora das letras do rótulo (o px mais escuro
# que `letra`, com folga), na luz do travertino em volta. (3) A faixa de cima vira a moldura cinza da bancada: a de
# baixo, refletida (a parede de cima em 1210,6 e a de baixo em 1329,4: y -> `espelho` - y), nas mesmas colunas.
BANCADA_LAVABO = dict(quina=[((2576.2, 1327.3, 2577.7, 1329.35), (2.2, 0.0)),
                             ((2576.2, 1325.6, 2577.7, 1327.3), (0.0, -3.0))],
                      zona=(2569.0, 1210.7, 2576.3, 1329.35),
                      desl=[(-8.0, 0.0), (-12.0, 0.0), (-17.0, 0.0), (-25.0, 0.0), (-40.0, 0.0), (-70.0, 0.0)],
                      limpo=(2498.0, 1209.0, 2568.5, 1332.0), letra=150.0, luz=5.0,
                      topo=(2576.4, 1210.55, 2606.3, 1213.05), espelho=2540.0)


def bancada_lavabo(img, s=1.0, o=(0.0, 0.0), q=BANCADA_LAVABO):
    # 1. a quina de baixo à esquerda da moldura
    for r, (dx, dy) in q["quina"]:
        jan, reg = F._reg(img, s, o, r, folga=1)
        X0, Y0, X1, Y1 = jan
        DX, DY = int(round(dx * s)), int(round(dy * s))
        fon = img[Y0 + DY:Y1 + DY, X0 + DX:X1 + DX].astype(np.float32)
        a = V.cob([V.ret(*r)], jan, s, o)
        img = F._por(img, jan, reg * (1 - a[..., None]) + fon * a[..., None])
    # 2. o travertino da esquerda até a moldura
    zx0, zy0, zx1, zy1 = q["zona"]
    jan, reg = F._reg(img, s, o, (q["limpo"][0] - 75, zy0 - 2, zx1 + 1, zy1 + 1), folga=0)
    X0, Y0, X1, Y1 = jan
    xs, ys = V.coords(jan, s, o)
    X, Y = np.meshgrid(xs, ys)
    lx0, ly0, lx1, ly1 = q["limpo"]
    letras = cv2.dilate((reg.mean(2) < q["letra"]).astype(np.uint8), _disco(1.5, s)).astype(bool)
    limpo = (X > lx0) & (X < lx1) & (Y > ly0) & (Y < ly1) & ~letras
    z = G._pena(jan, s, o, q["zona"], "l", 1.0)
    novo, feito = _preencher(img, jan, z > 0.001, limpo, q["desl"], s)
    lugar = limpo & (X > zx0 - 12)
    novo = _luz(reg, novo, lugar, feito, q["luz"] * s)
    z *= feito
    img = F._por(img, jan, reg * (1 - z[..., None]) + novo * z[..., None])
    # 3. a faixa de cima: a moldura de baixo, refletida
    jan, reg = F._reg(img, s, o, q["topo"], folga=1)
    X0, Y0, X1, Y1 = jan
    xs, ys = V.coords(jan, s, o)
    fy = np.clip(np.round((q["espelho"] - ys - o[1]) * s - 0.5).astype(int), 0, img.shape[0] - 1)
    fon = img[fy, X0:X1].astype(np.float32)
    a = G._pena(jan, s, o, q["topo"], "lr", 0.3)
    return F._por(img, jan, reg * (1 - a[..., None]) + fon * a[..., None])


# ----------------------------------------------------------------------------------------------------------------------
# R12 (travertino sem juntas): linhas retas cinza no Navona, que parecem emenda e não veio. No living, junto ao vidro da
# varanda: y 740,5 de x 1810 a 1847, y 739,3 de 1865 a 1875 e y 738,5 de 1895 a 1905, e um resto de letrinhas cinza
# logo abaixo da primeira (1811 a 1819 x 741 a 743); no hall, y 1050,8 de x 2257 a 2372, um remendo cinza em 2372 a
# 2388 e y 1051,6 de 2388 a 2411. Cada faixa (fina, deitada, ao longo do veio) volta ao travertino em volta
# (`_faixa_h`: o tom das linhas logo acima e logo abaixo, em rampa, e o grão fino do travertino de `d` unidades ao
# lado); a emenda macia só nas pontas.
# (no living, a ponta junto ao montante com as letrinhas numa faixa só, o tom de cima e o de baixo das pintas de 744,5;
# o resto da linha com o grão de logo abaixo, sem as pintas de 738 de cima)
LINHAS_LIVING = [((1810.3, 739.7, 1821.0, 743.6), (0.0, -4.8), ((738.7, 739.55), (745.4, 746.2))),
                 ((1820.5, 739.8, 1847.8, 741.3), (0.0, 2.0)),
                 ((1864.0, 738.5, 1876.5, 740.2), (0.0, -2.0)), ((1894.0, 737.8, 1906.5, 739.2), (0.0, 2.0))]
LINHAS_HALL = [((2255.0, 1049.8, 2372.0, 1052.3), (0.0, -2.6)), ((2371.0, 1048.4, 2389.0, 1053.0), (0.0, -5.5)),
               ((2388.0, 1050.9, 2412.0, 1052.3), (0.0, 2.0))]


def _faixa_h(img, s, o, r, d, sig=0.8, tom=None):
    """A faixa deitada r volta ao piso em volta: o tom de fundo é o da linha logo acima e o da logo abaixo (a média de
    `1` unidade de cada lado, alisada ao longo da faixa), em rampa de cima para baixo; o grão fino vem de `d` unidades
    ao lado (o px menos a média de perto). Só as linhas de cima e de baixo contam: uma peça escura na ponta da faixa
    (o montante do vidro) não suja o tom. `tom`: as faixas de linhas (y0, y1) de cima e de baixo, se não as vizinhas."""
    x0, y0, x1, y1 = r
    (ca, cb), (ba, bb) = tom or ((y0 - 1.0, y0 - 0.15), (y1 + 0.15, y1 + 1.0))
    jan = V.janela(img, (x0, min(y0, ca) - 0.5, x1, max(y1, bb) + 0.5), s, o, folga=1)
    X0, Y0, X1, Y1 = jan
    reg = img[Y0:Y1, X0:X1].astype(np.float32)
    xs, ys = V.coords(jan, s, o)
    cima = (ys > ca) & (ys < cb)
    baixo = (ys > ba) & (ys < bb)
    if not cima.any():                             # na final (1 px por unidade), ao menos a linha de logo acima
        cima = ys == ys[ys < y0].max()
    if not baixo.any():
        baixo = ys == ys[ys > y1].min()
    sg = max(sig * s, 0.6)
    A = cv2.GaussianBlur(reg[cima].mean(0, keepdims=True), (0, 0), sigmaX=sg, sigmaY=0.1)[0]
    B = cv2.GaussianBlur(reg[baixo].mean(0, keepdims=True), (0, 0), sigmaX=sg, sigmaY=0.1)[0]
    t_ = np.clip((ys - (ca + cb) / 2) / ((ba + bb) / 2 - (ca + cb) / 2), 0, 1)[:, None, None]
    tom = A[None] * (1 - t_) + B[None] * t_
    DX, DY = int(round(d[0] * s)), int(round(d[1] * s))
    fon = img[Y0 + DY:Y1 + DY, X0 + DX:X1 + DX].astype(np.float32)
    novo = tom + fon - cv2.GaussianBlur(fon, (0, 0), sg)
    a = G._pena(jan, s, o, r, "lr", 0.5)[..., None]
    return F._por(img, jan, reg * (1 - a) + novo * a)


def _linhas(img, s, o, faixas):
    for f in faixas:
        img = _faixa_h(img, s, o, f[0], f[1], tom=f[2] if len(f) > 2 else None)
    return img


def linhas_living(img, s=1.0, o=(0.0, 0.0), q=LINHAS_LIVING):
    return _linhas(img, s, o, q)


def linhas_hall(img, s=1.0, o=(0.0, 0.0), q=LINHAS_HALL):
    return _linhas(img, s, o, q)


# ----------------------------------------------------------------------------------------------------------------------
# Item 59 (17/11, "TOM PEDRA TERRACOTA RAJADA E MADEIRA NOGUEIRA"): as 2 mesas de centro do estar da varanda estavam
# no tom certo, mas com o contorno em escada (o recolorido de `correcoes_terreo_casad_1711.mesas_varanda` pelo px quente
# dos seixos de antes), um aro claro da mesa antiga na beira (a oval, à esquerda e embaixo; a redonda, à esquerda), a
# redonda deformada (achatada à esquerda) e um crescente terracota da oval no canto de cima dela. O tapete em volta
# (até `folga` unidades das mesas de antes e das novas) volta do tapete limpo da mesma linha (`desl`, a trama deitada),
# na luz do tapete em volta; as mesas voltam com o contorno liso: a oval, uma elipse (`oval`: centro, semieixos, giro
# em graus, a direita para cima) na pedra terracota rajada dela mesma; a redonda, um círculo de verdade (`redonda`)
# na nogueira dela mesma, por cima da oval (as colunas da de antes levadas à largura do círculo, `nog_x`; o veio em pé
# continua de cima ou de baixo onde ela era terracota ou aro); a beira um tom abaixo (`beira`) e a sombra curta das
# peças, a da redonda também sobre a oval.
MESAS_VARANDA = dict(caixa=(1532.0, 1030.0, 1624.0, 1095.0), janela=(1490.0, 1012.0, 1680.0, 1138.0),
                     oval=(1565.8, 1056.6, 25.6, 19.8, 8.0), redonda=(1597.8, 1072.7, 13.4), folga=7.5,
                     desl=[(-40.0, 0.0), (-50.0, 0.0), (-62.0, 0.0), (50.0, 0.0), (62.0, 0.0), (72.0, 0.0),
                           (0.0, 40.0), (0.0, -30.0)],
                     fora=[(1440.0, 1000.0, 1497.0, 1140.0), (1500.0, 990.0, 1670.0, 1014.0),
                           (1672.0, 1040.0, 1740.0, 1110.0), (1520.0, 1130.0, 1660.0, 1200.0)],
                     desl_terr=[(-9.0, 0.0), (9.0, 0.0), (0.0, 9.0), (0.0, -9.0), (-13.0, 0.0), (13.0, 0.0),
                                (0.0, 13.0), (0.0, -13.0), (-18.0, 0.0), (18.0, 0.0)],
                     nog_x=(1588.0, 1616.0), nog_dy=2.0,
                     beira=(0.6, 0.88), sombra=0.28, luz=5.0)


def _elipse(cx, cy, a, b, ang, n=180):
    """O polígono da elipse (unidades da planta), girada `ang` graus com a direita para cima."""
    t_ = np.linspace(0, 2 * np.pi, n, endpoint=False)
    c, s_ = np.cos(np.radians(-ang)), np.sin(np.radians(-ang))
    x, y = a * np.cos(t_), b * np.sin(t_)
    return list(zip(cx + x * c - y * s_, cy + x * s_ + y * c))


def _textura(reg, boa, dentro, desl, s, sig=2.5):
    """A textura da própria peça (os px `boa`) em todo o `dentro`: o tom (a média de perto dos px bons, levada para
    dentro da falta por convolução normalizada, sem emenda) mais o detalhe (os veios: o px menos o tom) do primeiro
    deslocamento que cai em px bons."""
    def baixa(m, sg):
        d = cv2.GaussianBlur(m.astype(np.float32), (0, 0), sg)
        return cv2.GaussianBlur(reg * m[..., None], (0, 0), sg) / np.maximum(d, 1e-4)[..., None], d
    tom, d1 = baixa(boa, sig * s)
    tom2, _ = baixa(boa, 3 * sig * s)
    w = np.clip(d1 / 0.15, 0, 1)[..., None]
    tom = tom * w + tom2 * (1 - w)
    detalhe = np.zeros_like(reg)
    detalhe[boa] = (reg - tom)[boa]
    falta = dentro & ~boa
    h, w_ = falta.shape
    feito = np.zeros_like(falta)
    for dx, dy in desl:
        DX, DY = int(round(dx * s)), int(round(dy * s))
        ii, jj = np.nonzero(falta & ~feito)
        si, sj = ii + DY, jj + DX
        ok = (si >= 0) & (si < h) & (sj >= 0) & (sj < w_)
        ok[ok] &= boa[si[ok], sj[ok]]
        detalhe[ii[ok], jj[ok]] = detalhe[si[ok], sj[ok]]
        feito[ii[ok], jj[ok]] = True
    return np.where(boa[..., None], reg, tom + detalhe)


def _nogueira_v(reg, boa, dentro, jan, s, o, q):
    """A nogueira da redonda (o veio em pé): as colunas da de antes (`nog_x`, de x0 a x1) levadas à largura do círculo
    novo, deslocadas `nog_dy` em pé; onde a de antes não tinha nogueira (o crescente terracota, o aro), o px da mesma
    coluna logo acima ou abaixo (o veio continua)."""
    xs, ys = V.coords(jan, s, o)
    rcx, rcy, rr = q["redonda"]
    (fx0, fx1), dy = q["nog_x"], q["nog_dy"]
    xf = fx0 + (xs - (rcx - rr)) * (fx1 - fx0) / (2 * rr)
    mapx = np.tile(((xf - o[0]) * s - 0.5 - jan[0]).astype(np.float32)[None], (len(ys), 1))
    mapy = np.tile(((ys + dy - o[1]) * s - 0.5 - jan[1]).astype(np.float32)[:, None], (1, len(xs)))
    R = cv2.remap(reg, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    B = cv2.remap(boa.astype(np.float32), mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT) > 0.99
    falta = dentro & ~B
    out = R.copy()
    for d in range(1, int(np.ceil(25 * s))):
        if not falta.any():
            break
        for sg in (1, -1):
            src = np.roll(R, -sg * d, axis=0)
            ok = falta & np.roll(B, -sg * d, axis=0)
            out[ok] = src[ok]
            falta &= ~ok
    if falta.any():
        out[falta] = np.median(R[B & dentro], 0)
    return out


def mesas_varanda(img, s=1.0, o=(0.0, 0.0), q=MESAS_VARANDA):
    jan, reg = F._reg(img, s, o, q["janela"], folga=0)
    xs, ys = V.coords(jan, s, o)
    X, Y = np.meshgrid(xs, ys)
    caixa = V.cob([V.ret(*q["caixa"])], jan, s, o) > 0.5
    rb = reg[..., 2] - reg[..., 0]
    L = reg.mean(2)
    velha = (rb > 35) & caixa
    br = reg[..., 0] / np.maximum(reg[..., 2], 1.0)
    terr_v = velha & (br >= 0.448)                 # o terracota (B/R 0,46 a 0,60) e a nogueira (0,31 a 0,44)
    nog_v = velha & (br < 0.448)
    E = _elipse(*q["oval"])
    rcx, rcy, rr = q["redonda"]
    C = _elipse(rcx, rcy, rr, rr, 0.0, n=144)
    aE = V.cob([E], jan, s, o)
    aC = V.cob([C], jan, s, o)
    if terr_v.sum() < 0.3 * aE.sum() or nog_v.sum() < 0.3 * aC.sum():
        # sem as mesas de 17/11 (a final B de antes ainda tem os seixos claros): nada a fazer aqui
        return img
    # 1. o tapete em volta: até `folga` das mesas de antes e das novas, do tapete limpo da mesma linha
    pecas = velha | (aE > 0.01) | (aC > 0.01)
    zb = cv2.dilate(pecas.astype(np.uint8), _disco(q["folga"], s)).astype(bool) & caixa
    fora = V.cob([V.ret(*c) for c in q["fora"]], jan, s, o) > 0.01
    tapete = (rb < 26) & (L > 150)
    limpo = tapete & ~fora & ~cv2.dilate(zb.astype(np.uint8), _disco(1.5, s)).astype(bool)
    alvo = cv2.dilate(zb.astype(np.uint8), _disco(1.0, s)).astype(bool)
    novo, feito = _preencher(img, jan, alvo, limpo, q["desl"], s)
    lugar = limpo & (cv2.dilate(zb.astype(np.uint8), _disco(4 * q["luz"], s)) > 0)
    novo = _luz(reg, novo, lugar, feito, q["luz"] * s)
    zs = cv2.GaussianBlur(zb.astype(np.float32), (0, 0), max(0.5 * s, 0.5)) * feito
    piso = reg * (1 - zs[..., None]) + novo * zs[..., None]
    # 2. as texturas das mesas, delas mesmas, até o contorno novo
    # (sem a beira de antes, misturada com o aro claro)
    miolo_t = cv2.erode(terr_v.astype(np.uint8), _disco(1.0, s)).astype(bool)
    miolo_n = cv2.erode(nog_v.astype(np.uint8), _disco(1.0, s)).astype(bool)
    T = _textura(reg, miolo_t, aE > 0.001, q["desl_terr"], s)
    N = _nogueira_v(reg, miolo_n, aC > 0.001, jan, s, o, q)
    # 3. a oval (com a sombra no tapete), depois a redonda por cima (com a sombra no tapete e na oval)
    lb, fb = q["beira"]

    def beira(a):
        d = cv2.distanceTransform((a > 0.5).astype(np.uint8), cv2.DIST_L2, 5) / s
        return (1 - (1 - fb) * np.clip(1 - d / lb, 0, 1))[..., None]
    out = piso * _sombra_peca(aE, s, q["sombra"])[..., None]
    out = out * (1 - aE[..., None]) + T * beira(aE) * aE[..., None]
    out = out * _sombra_peca(aC, s, q["sombra"])[..., None]
    out = out * (1 - aC[..., None]) + N * beira(aC) * aC[..., None]
    return F._por(img, jan, out)


# ----------------------------------------------------------------------------------------------------------------------
# R22 (peças da biblioteca): o vaso do lavabo era um "D" marrom chapado (2461 a 2493 x 1292 a 1314,5), sem o desenho
# de louça dos banhos. Ele sai (o travertino de `dx` unidades à direita, nas mesmas linhas, no tom do anel em volta) e
# entra a bacia Carrara da biblioteca, a mesma dos banhos 1, 2 e 3 (`biblioteca_terreo_casad_1511.PECAS`: o leitor B1,
# `banho-1/bacia-carrara`, 21,1 x 30,7, a sombra "baixa"), de costas para a parede da esquerda (giro 90, como a do
# banho 1), encostada na face dela (x 2460,8) e no meio do vaso de antes. Antes, os 2 riscos cinza retos do piso que
# partiam do vaso velho (y 1308,5 a 1309,5 e 1316,4, até a bancada) saem (`_riscos_h`), para o travertino de onde vem
# o piso novo vir limpo.
VASO_LAVABO = dict(riscos=(2492.0, 1305.0, 2576.2, 1319.5), zona=(2460.85, 1289.6, 2495.5, 1320.0), dx=40.0,
                   bacia=("banho-1/bacia-carrara", 2476.15, 1303.25, 21.1, 30.7, 90.0))


def _riscos_h(img, s, o, r, thr=7.0, comp=2.5, alt=3.0):
    """Os riscos finos deitados mais escuros que o piso em volta (o px `thr` abaixo da mediana em pé de `alt`
    unidades, em trechos deitados de `comp` unidades ou mais) voltam a essa mediana em pé (o veio é deitado)."""
    jan, reg = F._reg(img, s, o, (r[0], r[1] - alt, r[2], r[3] + alt), folga=1)
    k = max(3, int(round(alt * s)) | 1)
    med = ndimage.median_filter(reg, size=(k, 1, 1))
    d = med.mean(2) - reg.mean(2)
    m = (d > thr).astype(np.uint8)
    lc = max(3, int(round(comp * s)))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((1, lc), np.uint8))
    m = cv2.dilate(m, np.ones((3, 3), np.uint8)).astype(np.float32)
    a = cv2.GaussianBlur(m, (0, 0), 0.6) * V.cob([V.ret(*r)], jan, s, o)
    a = np.clip(a * 1.5, 0, 1)[..., None]
    return F._por(img, jan, reg * (1 - a) + med * a)


def vaso_lavabo(img, s=1.0, o=(0.0, 0.0), q=VASO_LAVABO):
    import biblioteca_1pav_casaa_1211 as B1
    img = _riscos_h(img, s, o, q["riscos"])
    zx0, zy0, zx1, zy1 = q["zona"]
    jan, reg = F._reg(img, s, o, (zx0 - 1, zy0 - 3, zx1 + 3, zy1 + 3), folga=1)
    X0, Y0, X1, Y1 = jan
    xs, ys = V.coords(jan, s, o)
    X, Y = np.meshgrid(xs, ys)
    d = int(round(q["dx"] * s))
    fon = img[Y0:Y1, X0 + d:X1 + d].astype(np.float32)
    anel = (((Y < zy0) & (Y > zy0 - 2.5)) | ((Y > zy1) & (Y < zy1 + 2.5)) | ((X > zx1) & (X < zx1 + 2.5))) & \
        (X > zx0 + 1) & (Y > zy0 - 2.5) & (Y < zy1 + 2.5)
    novo = fon * _ganho(reg, fon, anel)
    a = G._pena(jan, s, o, q["zona"], "trb", 0.8)[..., None]
    out = reg * (1 - a) + novo * a
    png, cx, cy, wt, ht, g = q["bacia"]
    P, wt, ht = B1.preparar(png, wt, ht, None)
    out = BT.pousar(out, P, (cx - o[0]) * s - X0, (cy - o[1]) * s - Y0, wt * s, ht * s, g, BT.SOMBRAS["baixa"],
                    PX_M * s)
    return F._por(img, jan, out)


# ----------------------------------------------------------------------------------------------------------------------
# R25 (o elevador igual ao das outras casas), R19-g e R10-c: a cabine do Térreo era uma caixa cinza lisa de moldura
# branca, sem o X e sem os corrimãos, com um fio dourado em cima; na porta, dois braços pretos sobre o vinílico da sala
# íntima (1449 a 1458 x 1260 e 1302), os batentes com vãos e uma trava cromada solta na parede (1443 a 1447 x 1303 a
# 1318); o rótulo ELEVADOR sobre uma caixa mais clara. A cabine volta no modelo das Casas A a C e do Subsolo da D
# (`final3840_casaa.elevador` com `biblioteca_subsolo_casad_1511.ELEVADOR`, a mesma geometria do PDF do Térreo, em pt
# levados às unidades da planta, `PT_U` e `PT_O`): o poço em branco, o anel cinza, a cabine de aço escovado com o
# brilho largo no meio, o painel do piso com o X fraco, os corrimãos nas 3 paredes sem porta (cima, esquerda, baixo),
# as 4 folhas telescópicas em inox no vão da direita e a soleira em inox (`SOLEIRA_ELEVADOR_D`, Térreo) com as faces
# dos batentes em cinza fino; as larguras em unidades (as do quadro), nítidas em qualquer escala. A parede da direita
# fica cinza 80 inteira acima e abaixo da soleira (sem a trava e os vãos); os braços saem (o vinílico da mesma linha, ao
# lado, e a face da parede em pé). O rótulo de antes (o alfa das letras sobre a caixa clara) volta por cima, no meio da
# cabine, sem a caixa.
PT_U, PT_O = 1.0531998643956215, (127.11, -238.54)       # unidades da planta por pt e a origem (p2q do quadro D)


def _pt(r):
    return tuple(v * PT_U + PT_O[i % 2] for i, v in enumerate(r))


ELEVADOR_T = dict(poco=_pt((1153.1, 1398.5, 1246.6, 1489.2)), anel=_pt((1164.0, 1399.7, 1246.6, 1487.9)),
                  externo=_pt((1168.5, 1404.2, 1244.4, 1483.4)), interno=_pt((1173.0, 1408.7, 1239.9, 1478.9)),
                  vao=_pt((1239.9, 1424.0, 1244.4, 1463.6)),
                  folhas=[_pt(f) for f in ((1241.5, 1409.9, 1243.2, 1424.0), (1241.5, 1421.1, 1243.2, 1435.2),
                                           (1241.5, 1452.4, 1243.2, 1466.5), (1241.5, 1463.6, 1243.2, 1477.7))],
                  soleira=_pt((1246.6, 1424.0, 1255.2, 1463.7)), corrimaos=("cima", "esquerda", "baixo"),
                  parede=(184, 186, 189), piso=(198, 200, 203), poco_cor=(112, 115, 118), inox_folha=(206, 208, 211),
                  contorno=(70, 73, 76), quadro=(128, 131, 134), corrimao=(226, 228, 230), x=(160, 163, 166),
                  inox_soleira=(198, 199, 200), face=(128, 130, 132), escovado=2.2, brilho=14.0, semente=2660,
                  parede_cinza=(80.0, 80.0, 80.0), parede_x=(1440.05, 1449.1),
                  bracos=[((1449.95, 1257.6, 1461.0, 1263.2), (14.0, 0.0)),
                          ((1448.8, 1257.6, 1449.95, 1263.2), (0.0, -6.0)),
                          ((1449.95, 1299.4, 1461.0, 1306.4), (14.0, 0.0)),
                          ((1448.8, 1299.4, 1449.95, 1306.4), (0.0, 8.0))],
                  rotulo=(1361.0, 1265.0, 1427.0, 1288.0))


def _ret_arred(r, raio, n=10):
    """O polígono do retângulo de cantos redondos (raio em unidades)."""
    x0, y0, x1, y1 = r
    raio = min(raio, (x1 - x0) / 2, (y1 - y0) / 2)
    pts = []
    for cx, cy, a0 in ((x1 - raio, y0 + raio, -90), (x1 - raio, y1 - raio, 0), (x0 + raio, y1 - raio, 90),
                       (x0 + raio, y0 + raio, 180)):
        for k in range(n + 1):
            a = np.radians(a0 + 90 * k / n)
            pts.append((cx + raio * np.cos(a), cy + raio * np.sin(a)))
    return pts


def _sombra_m(m, s, dist, sig, forca):
    """O fator da sombra curta (luz do alto à direita) da máscara m (0..1), fora dela (`final3840_casaa.sombra_q`)."""
    h, w = m.shape
    Ms = np.float32([[1, 0, -dist * s], [0, 1, dist * s]])
    sh = cv2.GaussianBlur(cv2.warpAffine(m, Ms, (w, h)), (0, 0), max(sig * s, 0.4)) * (1 - m)
    return (1 - forca * sh)[..., None]


def _contorno_ret(jan, s, o, r, larg):
    x0, y0, x1, y1 = r
    dentro = V.cob([V.ret(x0 + larg, y0 + larg, x1 - larg, y1 - larg)], jan, s, o)
    return np.clip(V.cob([V.ret(*r)], jan, s, o) - dentro, 0, 1)


def elevador(img, s=1.0, o=(0.0, 0.0), q=ELEVADOR_T):
    px0, py0, px1, py1 = q["poco"]
    jan, reg = F._reg(img, s, o, (px0 - 2, py0 - 2, q["bracos"][0][0][2] + 1, py1 + 2), folga=2)
    X0, Y0, X1, Y1 = jan
    xs, ys = V.coords(jan, s, o)
    X, Y = np.meshgrid(xs, ys)
    antes = reg.copy()
    # o rótulo de antes: o alfa das letras (escuras) sobre a caixa clara, para voltar por cima no meio da cabine
    zr = V.cob([V.ret(*q["rotulo"])], jan, s, o) > 0.5
    a_rot, cor_rot = V.letras(antes, zr, dif=90.0, escala=s, area_min=0.5)
    I = q["interno"]
    O_ = q["externo"]

    def cob(r):
        return V.cob([V.ret(*r)], jan, s, o)

    def pintar(out, a, cor, forca=1.0):
        a = (a * forca)[..., None]
        return out * (1 - a) + np.asarray(cor, np.float32) * a
    out = pintar(reg, cob(q["poco"]), (255, 255, 255))
    out = pintar(out, cob(q["anel"]), q["poco_cor"])
    # o aço escovado (o fio em pé, de coluna a coluna) com o brilho largo no meio
    rng = np.random.default_rng(q["semente"])
    fio = cv2.GaussianBlur(rng.normal(0, 1, (1, X1 - X0)).astype(np.float32), (0, 0), max(1.2 * s, 0.6))
    fio = np.repeat(fio / max(float(fio.std()), 1e-6), Y1 - Y0, axis=0)
    cx, cy = (I[0] + I[2]) / 2, (I[1] + I[3]) / 2
    rr = np.hypot((X - cx) / (I[2] - I[0]), (Y - cy) / (I[3] - I[1]))
    luz = q["brilho"] * np.clip(1 - 2 * rr, 0, 1)

    def aco(base):
        return np.float32(base)[None, None] + (q["escovado"] * fio + luz)[..., None]
    mo = cob(O_)
    out = out * _sombra_m(mo, s, 1.15, 1.35, 0.22)
    out = out * (1 - mo[..., None]) + aco(q["parede"]) * mo[..., None]
    mi = cob(I)
    out = out * (1 - mi[..., None]) + aco(q["piso"]) * mi[..., None]
    k = 2.4 * PT_U
    out = pintar(out, _contorno_ret(jan, s, o, (I[0] + k, I[1] + k, I[2] - k, I[3] - k), 0.5), q["quadro"])
    xs_ = [V.seg((I[0] + k, I[1] + k), (I[2] - k, I[3] - k), 0.5),
           V.seg((I[0] + k, I[3] - k), (I[2] - k, I[1] + k), 0.5)]
    out = pintar(out, np.clip(V.cob(xs_[:1], jan, s, o) + V.cob(xs_[1:], jan, s, o), 0, 1), q["x"], 0.45)
    # os corrimãos nas paredes sem porta, a 1,2 pt da parede, de pontas redondas
    w = 1.5 * PT_U
    e, d12 = 1.2 * PT_U, 12 * PT_U
    lados = {"cima": (I[0] + d12, I[1] + e, I[2] - d12, I[1] + e + w),
             "baixo": (I[0] + d12, I[3] - e - w, I[2] - d12, I[3] - e),
             "esquerda": (I[0] + e, I[1] + d12, I[0] + e + w, I[3] - d12)}
    for lado in q["corrimaos"]:
        r = lados[lado]
        pol = _ret_arred(r, w / 2)
        mc = V.cob([pol], jan, s, o)
        r2 = (r[0] + 0.35, r[1] + 0.35, r[2] - 0.35, r[3] - 0.35)
        anel_c = np.clip(mc - V.cob([_ret_arred(r2, w / 2 - 0.35)], jan, s, o), 0, 1)
        out = out * _sombra_m(mc, s, 0.8, 0.7, 0.28)
        out = pintar(out, mc, q["corrimao"])
        out = pintar(out, anel_c, q["contorno"])
    # a porta: o vão escuro do poço e as folhas telescópicas em inox
    out = pintar(out, cob(q["vao"]), q["poco_cor"])
    for f in q["folhas"]:
        out = pintar(out, cob(f), q["inox_folha"])
        out = pintar(out, _contorno_ret(jan, s, o, f, 0.35), q["contorno"])
    out = pintar(out, _contorno_ret(jan, s, o, I, 0.45), q["quadro"])
    out = pintar(out, _contorno_ret(jan, s, o, O_, 0.5), q["contorno"])
    # a parede da direita, inteira acima e abaixo da soleira (sem a trava, os vãos e os braços sobre ela)
    sx0, sy0, sx1, sy1 = q["soleira"]
    wx0, wx1 = q["parede_x"]
    for r in ((wx0, py0 - 2, wx1, sy0), (wx0, sy1, wx1, py1 + 2)):
        out = pintar(out, cob(r), q["parede_cinza"])
    # a soleira em inox escovado, com as faces dos batentes (em cima e embaixo) em cinza fino
    ms = cob(q["soleira"])
    out = out * (1 - ms[..., None]) + (aco(q["inox_soleira"]) - luz[..., None]) * ms[..., None]
    for r in ((sx0, sy0, sx1, sy0 + 0.6), (sx0, sy1 - 0.6, sx1, sy1)):
        out = pintar(out, cob(r), q["face"])
    img = F._por(img, jan, out)
    # os braços sobre o vinílico: o piso da mesma linha, ao lado; a face da parede, em pé
    for r, (dx, dy) in q["bracos"]:
        jb, rb_ = F._reg(img, s, o, r, folga=1)
        DX, DY = int(round(dx * s)), int(round(dy * s))
        fon = img[jb[1] + DY:jb[3] + DY, jb[0] + DX:jb[2] + DX].astype(np.float32)
        a = G._pena(jb, s, o, r, "tb" if dx else "", 0.4)[..., None]
        img = F._por(img, jb, rb_ * (1 - a) + fon * a)
    # o rótulo por cima, no meio da cabine
    if a_rot.max() > 0:
        ys_, xs_i = np.nonzero(a_rot > 0.3)
        ccx = (xs[xs_i.min()] + xs[xs_i.max()]) / 2
        ccy = (ys[ys_.min()] + ys[ys_.max()]) / 2
        DX, DY = int(round((cx - ccx) * s)), int(round((cy - ccy) * s))
        a2 = np.roll(np.roll(a_rot, DY, axis=0), DX, axis=1)
        reg2 = img[Y0:Y1, X0:X1].astype(np.float32)
        img = F._por(img, jan, V.compor(reg2, a2, cor_rot))
    return img


# ----------------------------------------------------------------------------------------------------------------------
# R8 (tracejados cinza claro e finos, um X só) e R10-b: no jardim do lavabo, o X estava quebrado (as duas pernas de
# baixo num "V" invertido com o vértice em 2658 x 1271, as de cima interrompidas antes do meio), em traços brancos e
# grossos que passavam por cima das plantas, e sobravam cacos brancos em volta do rótulo JARDIM. Os traços brancos
# velhos e os cacos (os px claros e sem cor, fora das letras do rótulo, junto às diagonais ou em pedaços pequenos)
# saem: cada px recebe a grama (ou a planta) de logo ao lado, deslocada na perpendicular da diagonal (o primeiro
# deslocamento que cai fora dos traços e das letras), com a emenda macia. No lugar, um X só, de canto a canto da grama,
# cruzando no meio, no tracejado fino cinza claro dos outros jardins (`terreo_casac_2711j.X_TRACO`, como `x_jardim1`:
# 0,6 de largura, traço 6 e vão 4, um traço centrado no meio), só sobre a grama: fora das plantas (o verde mais vivo
# que a grama, com folga), do rótulo (as letras achadas na imagem, com 2 unidades de folga) e da moldura.
X_LAVABO = dict(sala=(2616.8, 1210.9, 2699.7, 1329.2), meia=2.2, claro=135.0, croma=45.0, caco=4.0,
                desl=(3.2, 4.4, 5.8, 7.2, 9.0), cor=(200.0, 200.0, 200.0), larg=0.6, traco=6.0, vao=4.0,
                planta=(6.0, 1.2), letra=(4.0, 2.0), rotulo=(2639.0, 1241.0, 2685.0, 1257.0))


def x_lavabo(img, s=1.0, o=(0.0, 0.0), q=X_LAVABO):
    x0, y0, x1, y1 = q["sala"]
    jan, reg = F._reg(img, s, o, (x0 - 2, y0 - 2, x1 + 2, y1 + 2), folga=2)
    h, w = reg.shape[:2]
    xs, ys = V.coords(jan, s, o)
    X, Y = np.meshgrid(xs, ys)
    dentro = (X > x0 + 0.3) & (X < x1 - 0.3) & (Y > y0 + 0.3) & (Y < y1 - 0.3)
    canto = (X > x0 - 2.5) & (X < x1 + 2.5) & (Y > y0 - 2.5) & (Y < y1 + 2.5)       # as pontas velhas nos cantos
    L = reg.mean(2)
    croma = reg.max(2) - reg.min(2)
    claro = (L > q["claro"]) & (croma < q["croma"]) & canto
    # as letras do rótulo: os pedaços claros altos com o centro na caixa do rótulo (o caco é baixo; o traço velho
    # fica fora da caixa)
    n, lab, st, cen = cv2.connectedComponentsWithStats(claro.astype(np.uint8), 8)
    rx0, ry0, rx1, ry1 = q["rotulo"]
    cxu, cyu = cen[:, 0] / s + o[0] + jan[0] / s, cen[:, 1] / s + o[1] + jan[1] / s
    eh = np.zeros(n, bool)
    eh[1:] = (st[1:, cv2.CC_STAT_HEIGHT] >= q["letra"][0] * s) & (cxu[1:] > rx0) & (cxu[1:] < rx1) & \
        (cyu[1:] > ry0) & (cyu[1:] < ry1)
    letras = eh[lab]
    diag = [((x0, y0), (x1, y1)), ((x1, y0), (x0, y1))]
    ds = [_dist_reta(X, Y, p0, p1) for p0, p1 in diag]
    perto = np.min(np.abs(ds), axis=0) < q["meia"]
    if letras.any():
        ly, lx = np.nonzero(letras)
        lb = (xs[lx.min()] - q["letra"][1], ys[ly.min()] - q["letra"][1], xs[lx.max()] + q["letra"][1],
              ys[ly.max()] + q["letra"][1])
        caixa_l = (X > lb[0]) & (X < lb[2]) & (Y > lb[1]) & (Y < lb[3])
    else:
        caixa_l = np.zeros((h, w), bool)
    pequeno = np.zeros(n, bool)
    pequeno[1:] = st[1:, cv2.CC_STAT_AREA] < (q["caco"] * s) ** 2
    sai = claro & ~letras & (perto | pequeno[lab] | ~caixa_l)
    sai = cv2.dilate(sai.astype(np.uint8), _disco(0.8, s)).astype(bool) & canto & (dentro | (claro & perto))
    proibido = sai | cv2.dilate(letras.astype(np.uint8), _disco(0.6, s)).astype(bool) | ~dentro
    # cada px que sai: dos deslocamentos na perpendicular da diagonal mais perto (e, para os cacos, em cruz), o que
    # cai fora dos traços e das letras e mais se parece com o entorno (o inpaint do traço, alisado): na planta, a
    # planta; na grama, a grama
    est = cv2.inpaint(np.clip(reg, 0, 255).astype(np.uint8), sai.astype(np.uint8), max(3, int(round(1.5 * s))),
                      cv2.INPAINT_TELEA).astype(np.float32)
    est = cv2.GaussianBlur(est, (0, 0), max(0.6 * s, 0.5))
    lado = np.argmin(np.abs(ds), axis=0)
    cands = []
    for u in q["desl"]:
        for k, (p0, p1) in enumerate(diag):
            p0, p1 = np.float64(p0), np.float64(p1)
            t_ = (p1 - p0) / np.hypot(*(p1 - p0))
            nrm = np.array([-t_[1], t_[0]])
            for sg in (1.0, -1.0):
                cands.append((k, int(round(sg * u * nrm[0] * s)), int(round(sg * u * nrm[1] * s))))
        for dx, dy in ((u, 0), (-u, 0), (0, u), (0, -u)):
            cands.append((-1, int(round(dx * s)), int(round(dy * s))))
    ii, jj = np.nonzero(sai)
    melhor = np.full(len(ii), np.inf, np.float32)
    novo = reg.copy()
    tem = np.zeros((h, w), bool)
    for k, DX, DY in cands:
        si, sj = ii + DY, jj + DX
        ok = (si >= 0) & (si < h) & (sj >= 0) & (sj < w) & ((lado[ii, jj] == k) | (k < 0))
        ok[ok] &= ~proibido[si[ok], sj[ok]]
        dif = np.full(len(ii), np.inf, np.float32)
        dif[ok] = np.abs(reg[si[ok], sj[ok]] - est[ii[ok], jj[ok]]).sum(1)
        m = dif < melhor
        melhor[m] = dif[m]
        novo[ii[m], jj[m]] = reg[si[m], sj[m]]
        tem[ii[m], jj[m]] = True
    # fora da grama (as pontas velhas sobre a parede e a moldura), o entorno do inpaint
    fora_g = cv2.dilate((sai & ~dentro).astype(np.uint8), _disco(1.0, s)).astype(bool) & canto & ~dentro
    if fora_g.any():
        est2 = cv2.inpaint(np.clip(reg, 0, 255).astype(np.uint8), (sai | fora_g).astype(np.uint8),
                           max(3, int(round(1.5 * s))), cv2.INPAINT_TELEA).astype(np.float32)
        novo[fora_g] = est2[fora_g]
    tem |= fora_g
    a = cv2.GaussianBlur(tem.astype(np.float32), (0, 0), max(0.35 * s, 0.4)) * tem
    a = np.maximum(a, tem * 0.85)
    reg = reg * (1 - a[..., None]) + novo * a[..., None]
    # o X novo: de canto a canto, tracejado fino, só sobre a grama (fora das plantas, do rótulo e da moldura)
    g = reg[..., 1] - reg[..., 2]
    planta = cv2.GaussianBlur(((g > q["planta"][0]) & ((reg[..., 1] - reg[..., 0]) > 25)).astype(np.float32), (0, 0),
                              max(0.8 * s, 0.6)) > 0.35
    planta = cv2.dilate(planta.astype(np.uint8), _disco(q["planta"][1], s)).astype(bool)
    e = max(1, int(round(0.6 * s)))
    pode = cv2.erode((dentro & ~planta & ~caixa_l).astype(np.uint8), np.ones((2 * e + 1,) * 2, np.uint8))
    polys = []
    for p0, p1 in diag:
        p0, p1 = np.float64(p0), np.float64(p1)
        comp = np.hypot(*(p1 - p0))
        t_ = (p1 - p0) / comp
        per = q["traco"] + q["vao"]
        t0 = (comp / 2 - q["traco"] / 2) % per - per
        while t0 < comp:
            a_, b_ = max(t0, 0.0), min(t0 + q["traco"], comp)
            if b_ > a_:
                polys.append(V.seg(tuple(p0 + t_ * a_), tuple(p0 + t_ * b_), q["larg"]))
            t0 += per
    a = np.clip(V.cob(polys, jan, s, o), 0, 1) * pode
    reg = reg * (1 - a[..., None]) + np.float32(q["cor"]) * a[..., None]
    return F._por(img, jan, reg)


def _dist_reta(X, Y, p0, p1):
    p0, p1 = np.float64(p0), np.float64(p1)
    d = (p1 - p0) / np.hypot(*(p1 - p0))
    return (X - p0[0]) * (-d[1]) + (Y - p0[1]) * d[0]


# ----------------------------------------------------------------------------------------------------------------------
# Item 56 (17/11, "CORRIJA OS LINKS ENTRE AS FOLHAS DE CORRER. ELAS PRECISAM ESTAR CONECTADAS, NÃO FLUTUANDO"): as 4
# folhas de vidro entre a varanda e o living (2 planos: as das pontas no de fora, x 1806,65 a 1810,35; as do meio no
# de dentro, 1804,4 a 1807,85) eram ligadas por peças cinza sem contorno nas juntas (y 809 a 821 e 1066 a 1076), com
# uma fresta de piso na junta do meio (942,5 a 943,3), e as das pontas não chegavam aos arremates (a de cima começava
# em 690, o arremate acaba em 684,9; a de baixo parava em 1196,7, o arremate começa em 1199,2). As folhas são
# redesenhadas: cada uma com o perfil da folha de antes do mesmo plano (o vidro e o contorno preto, a média de
# `amostra` linhas da própria imagem, coluna a coluna), o comprimento novo e os topos no preto fino do contorno; as do
# meio se encontram na junta do meio; as das pontas vão do arremate até passar `trespasse` unidades da do meio, por cima
# dela (o plano de fora). Antes, onde as peças cinza ficavam fora das folhas novas, o piso volta (a soleira em pé, da
# mesma coluna, `dy` unidades acima ou abaixo).
FOLHAS = dict(fora=(1806.65, 1810.35), dentro=(1804.4, 1807.85), amostra_fora=(720.0, 790.0),
              amostra_dentro=(850.0, 920.0), topo=0.55, preto=(35.0, 34.0, 35.0),
              folhas_dentro=[(812.0, 942.75), (942.75, 1073.5)], folhas_fora=[(684.9, 818.0), (1067.5, 1199.2)],
              piso=[((1806.5, 817.9, 1810.6, 823.5), 11.0), ((1802.9, 804.5, 1807.0, 812.2), -14.0),
                    ((1802.9, 1073.3, 1807.0, 1081.0), 14.0), ((1806.5, 1060.5, 1810.6, 1067.7), -12.0)])


def folhas_correr(img, s=1.0, o=(0.0, 0.0), q=FOLHAS):
    # o piso onde as peças cinza ficavam fora das folhas novas (a soleira em pé)
    for r, dy in q["piso"]:
        img = _copia_v(img, s, o, r, dy, lados="tb")
    fx0, fx1 = q["fora"]
    dx0, dx1 = q["dentro"]
    y0 = min(a for a, _ in q["folhas_fora"]) - 2
    y1 = max(b for _, b in q["folhas_fora"]) + 2
    jan, reg = F._reg(img, s, o, (dx0 - 1, y0, fx1 + 1, y1), folga=1)
    xs, ys = V.coords(jan, s, o)

    def perfil(ya, yb):
        rows = (ys > ya) & (ys < yb)
        return reg[rows].mean(0, keepdims=True)
    P_fora = perfil(*q["amostra_fora"])
    P_dentro = perfil(*q["amostra_dentro"])
    preto = np.float32(q["preto"])
    out = reg
    tp = max(q["topo"], 0.9 / s)                   # o topo com 1 px pelo menos (na final)
    for (ax0, ax1), P, folhas in (((dx0, dx1), P_dentro, q["folhas_dentro"]), ((fx0, fx1), P_fora, q["folhas_fora"])):
        # as colunas da folha (com as da beira, que o perfil já traz misturadas ao piso do lado) inteiras; em pé, a
        # cobertura do comprimento
        cols = ((xs + 0.5 / s > ax0) & (xs - 0.5 / s < ax1)).astype(np.float32)[None, :]
        for ya, yb in folhas:
            fy = np.clip(np.minimum(ys + 0.5 / s, yb) - np.maximum(ys - 0.5 / s, ya), 0, 1 / s) * s
            A = (fy[:, None] * cols)[..., None]
            out = out * (1 - A) + np.repeat(P, out.shape[0], axis=0) * A
            C = V.cob([V.ret(ax0, ya, ax1, ya + tp), V.ret(ax0, yb - tp, ax1, yb)], jan, s, o)[..., None]
            out = out * (1 - C) + preto * C
    return F._por(img, jan, out)


# ----------------------------------------------------------------------------------------------------------------------
ITENS = {"folhas_correr": (1760.0, 660.0, 1860.0, 1230.0), "linhas_living": (1790.0, 700.0, 1930.0, 790.0),
         "linhas_hall": (2240.0, 1000.0, 2430.0, 1100.0), "mesas_varanda": (1490.0, 1012.0, 1680.0, 1138.0),
         "banco_varanda": (1400.0, 990.0, 1520.0, 1160.0), "poltronas_terracota": (1860.0, 1045.0, 1960.0, 1295.0),
         "banco_b1": (2120.0, 1060.0, 2280.0, 1250.0), "poltronas_estar": (2085.0, 735.0, 2340.0, 962.0),
         "elevador": (1300.0, 1200.0, 1480.0, 1350.0), "vaso_lavabo": (2440.0, 1260.0, 2590.0, 1335.0),
         "bancada_lavabo": (2500.0, 1195.0, 2620.0, 1340.0), "x_lavabo": (2600.0, 1195.0, 2720.0, 1340.0)}
JANELA = {}
SO_B = set()


def item(img, nome, s=1.0, origem=(0.0, 0.0)):
    return globals()[nome](img, s, origem)


def main(so=None):
    c, pav = PLANTA.split("_")
    base = cv2.imread(str(EP.PROJ / EP.PLANTAS[PLANTA][0]))
    nomes = [n for n in ITENS if not so or n in so]
    novo = None
    for f in EP.PLANTAS[PLANTA]:
        im = cv2.imread(str(EP.PROJ / f))
        for nome in nomes:
            if f == EP.PLANTAS[PLANTA][1] or nome not in SO_B:
                im = item(im, nome)
        cv2.imwrite(str(EP.PROJ / f), im)
        if f == EP.PLANTAS[PLANTA][0]:
            novo = im
    pf = EP.PROJ / f"POE642_Casa{c}/entrega/POE642_Casa{c}_PH_{pav}_entrega.png"
    pr = cv2.imread(str(pf))
    pr[:2160] = novo
    cv2.imwrite(str(pf), pr)
    for op in os.environ.get("OPCOES", "AB"):
        nomes_op = [n for n in nomes if op == "B" or n not in SO_B]
        if not nomes_op:
            continue
        rel = EP.PROJ / f"POE642_Casa{c}/entrega/POE642_Casa{c}_PH_{pav}_12K_opcao_{op}.jpg"
        pil = Image.open(rel)
        dpi = pil.info.get("dpi", (743, 743))
        im = cv2.cvtColor(np.array(pil.convert("RGB")), cv2.COLOR_RGB2BGR)
        del pil
        cinza = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        for nome in nomes_op:
            sx, org, cc = DD._registro(base, cinza, DZ, ITENS[nome])
            im = item(im, nome, sx, org)
            print(f"   {op}: {nome} (registro {cc:.3f}, escala {sx:.3f})")
        Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).save(rel, quality=95, subsampling=0, dpi=dpi)
        del im, cinza


if __name__ == "__main__":
    main(sys.argv[1:] or None)
