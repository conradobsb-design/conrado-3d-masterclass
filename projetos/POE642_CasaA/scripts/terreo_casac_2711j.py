"""Casa C Térreo, 27/11 (10): as cadeiras de escritório sob o tampo (R18), os tracejados em cinza claro e finos (R8) e
três sujeiras da conferência (itens 24, 28 e 32).

Ainda abertos no 12K B:

- **R18** (usuário, 18/11: "as cadeiras de escritório devem estar parcialmente sob as mesas"; a solução aceita na Casa E,
  1º Pavimento, `pedidos_1pav_casae_1811.MESA_SOMBRA`): no escritório, na suíte master e nos quartos 1 e 3 a cadeira só
  encostava na borda da escrivaninha (a peça já tinha 1/3 por baixo, mas a parte de baixo é só a base de rodízios: o
  assento e os braços apareciam inteiros). **cadeira_escritorio, cadeira_master, cadeira_q1, cadeira_q3**: cada cadeira
  vai 11 unidades (0,18 m) para dentro da mesa, com os seus próprios px (deslocada em px inteiros, também no 12K): os
  braços ficam cortados pela metade e o assento mais da metade sob o tampo. O piso de onde a cadeira saiu é refeito ao
  longo das réguas (cada linha com o vinílico da mesma linha, da faixa limpa ao lado, refletida em vaivém ou repetida:
  as réguas deitadas continuam; as bordas de cima e de baixo nas juntas das réguas; no quarto 3, o tapete e a beira
  dele continuam da mesma forma); a sombra da mesa no piso, quando há, volta pelo perfil medido nas linhas limpas ao
  longo da borda. A cadeira ganha a sombra curta de contato dos móveis (`BT.SOMBRAS["movel"]`), o tampo de antes volta
  por cima dela e, sobre a parte que fica de fora, a sombra curta e macia da borda do tampo (a de `MESA_SOMBRA`; ao
  lado da mesa com sombra no piso, o mesmo perfil dela). As 2 cadeiras de visitante do escritório ficam como estão:
  encostadas na frente da mesa (o lado do painel de fechamento), viradas para quem está na cadeira de escritório.
- **R8** (usuário, 19/11: "clareie todos os tracejados para cinza claro"; antes, "tracejados cinza claro e finos"):
  **claraboia_varanda, claraboia_closet1, claraboia_closet2, claraboia_bhm1, claraboia_box2**: os 5 retângulos de
  claraboia passam do cinza médio para o cinza claro `TRACEJADO_CINZA` (172) da Casa E, no mesmo lugar e no mesmo
  desenho dos traços: cada px do traço recebe a fração dele (a cobertura, medida contra o piso em volta) do cinza novo
  no lugar do velho, e o piso por baixo e em volta fica como está (sem o halo do traço escuro); nos lados rentes à
  parede, o traço sai do desenho dele (eixo, largura, presença). Na varanda, o retângulo claro de um traço antigo
  apagado, por dentro do tracejado, e o pontinho junto à parede saem. **x_jardim1, x_jardim2**: o X dos dois jardins de
  inverno (traços claros e grossos) sai (a grama refeita da grama ao lado, de um lado do traço) e volta como um X só,
  de canto a canto, em tracejado fino cinza claro, como o da área de serviço (`terreo_casac_2711i.x_servico`); os
  rótulos e as plantas ficam. Os outros tracejados da planta já estão assim (o X da área de serviço, de 2711i); o X do
  ELEVADOR é o símbolo da cabine, em linha fina contínua clara, e fica.
- **manchas_garagem** (item 24, obs.): as manchinhas escuras no piso da garagem junto à parede da direita.
- **bh_servico** (item 28, obs.): o retângulo mais escuro do granito em volta da bacia e os pontinhos brancos ao longo
  da parede da esquerda do BH SERVIÇO.
- **encontro_q3q2** (item 32, obs.): o encontro do quarto 3 com o quarto 2 na faixa das portas de correr da varanda,
  no desenho das outras pontas da faixa.

O detalhe de cada uma está no comentário junto dela.

Final, prancha e 12K A e B (pelo registro local).

  python3 terreo_casac_2711j.py [itens]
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
import biblioteca_terreo_casaa_1211 as BT        # noqa: E402
import um_pav_casaa_2511 as U                    # noqa: E402
import terreo_casac_2711g as TG                  # noqa: E402

PLANTA = "C_Terreo"
DZ = json.loads((EP.PROJ / "POE642_Book/checklist/dados/doze_k.json").read_text())[PLANTA]
PX_M = 59.7059


def _reg(img, s, o, r, folga=3):
    jan = V.janela(img, r, s, o, folga=folga)
    X0, Y0, X1, Y1 = jan
    return jan, img[Y0:Y1, X0:X1].astype(np.float32)


def _por(img, jan, reg):
    X0, Y0, X1, Y1 = jan
    img[Y0:Y1, X0:X1] = np.clip(np.round(reg), 0, 255).astype(np.uint8)
    return img


def _sombra(al, s, sombras):
    """O fator (0..1) da sombra das peças (alfa `al`) no piso, como em `BT.pousar`."""
    f = np.ones(al.shape, np.float32)
    for sh in sombras:
        a_s = cv2.GaussianBlur(al, (0, 0), max(0.3, sh["sig"] * PX_M * s))
        Ms = np.float32([[1, 0, sh["dx"] * PX_M * s], [0, 1, sh["dy"] * PX_M * s]])
        a_s = cv2.warpAffine(a_s, Ms, (al.shape[1], al.shape[0]))
        f *= 1 - sh["forca"] * a_s
    return f


def _col(v, jan, s, o, eixo):
    """O índice (px da janela) da borda `v` (unidades da planta) no eixo 0 (x) ou 1 (y)."""
    return int(round((v - o[eixo]) * s - jan[eixo]))


# ----------------------------------------------------------------------------------------------------------------------
# R18. As cadeiras de escritório sob o tampo
# a sombra curta da borda do tampo sobre a cadeira (a da Casa E, `pedidos_1pav_casae_1811.MESA_SOMBRA`), sem o desvio
# para baixo: só para o lado da cadeira (a borda de cima do tampo do quarto 3 também a faz)
MESA_SOMBRA = {"forca": 0.26, "sigma": 1.0, "d": 1.2}
# cada cadeira: `mesa` o tampo (as bordas medidas na final: a linha escura da borda é do tampo); `caixa` onde a cadeira
# de antes está (fora do tampo); `d` o deslocamento (unidades); `zona` o piso refeito (as bordas de cima e de baixo nas
# juntas das réguas; ao lado da mesa, a própria borda dela); `faixa` a faixa de piso limpo ao lado da zona, nas mesmas
# linhas (x0, x1), de onde vem o vinílico refletido em vaivém (`espelho=False`: repetido, no quarto 1, onde o reflexo
# fazia as réguas da faixa voltarem em espelho bem à vista); `lados` as bordas da zona com a emenda suave; `perfil`
# as linhas limpas ao longo da borda da mesa onde se mede a sombra dela no piso (None: sem sombra no piso) e até quantas
# unidades da borda; `ao` a sombra curta da borda do tampo sobre a cadeira (None: a cadeira recebe o perfil medido)
CAD_ESCRITORIO = dict(mesa=(2670.0, 1035.0, 2724.0, 1161.0), caixa=(2724.0, 1079.0, 2764.0, 1122.0), d=(-11.0, 0.0),
                      zona=(2724.0, 1080.0, 2763.0, 1132.0), faixa=(2763.0, 2779.0), lados="tb",
                      perfil=([(1040.0, 1075.0), (1136.0, 1155.0)], 6.0), ao=MESA_SOMBRA)
CAD_MASTER = dict(mesa=(1202.0, 579.0, 1232.0, 728.0), caixa=(1160.0, 632.0, 1202.0, 684.0), d=(11.0, 0.0),
                  zona=(1158.0, 635.0, 1202.0, 685.0), faixa=(1118.0, 1158.0), lados="ltb",
                  perfil=([(590.0, 630.0), (688.0, 722.0)], 12.0), ao=None)
CAD_Q1 = dict(mesa=(2133.0, 531.0, 2163.0, 662.4), caixa=(2090.0, 584.0, 2133.0, 634.0), d=(11.0, 0.0),
              zona=(2092.0, 585.0, 2133.0, 634.0), faixa=(2072.0, 2092.0), espelho=False, lados="ltb",
              perfil=([(567.0, 583.0), (636.0, 656.0)], 12.0), ao=None)
CAD_Q3 = dict(mesa=(1315.0, 540.0, 1434.0, 570.0), caixa=(1330.0, 500.0, 1384.0, 540.0), d=(0.0, 11.0),
              zona=(1333.0, 498.0, 1381.0, 540.0), faixa=(1285.0, 1333.0), lados="tr",
              perfil=None, ao=MESA_SOMBRA)


def _alfa_cadeira(reg, caixa_m, s):
    """A cadeira (alfa 0..1) dentro da caixa (bool): o couro caramelo (vermelho bem acima do azul, em proporção: a
    sombra não muda a proporção; o piso de vinílico fica em ~0,43) e o cinza neutro ou azulado dos braços e do encosto
    (sem os fios finos, como a beira do tapete: abertura de 1,6 unidade); o maior pedaço e os que estão junto dele (os
    braços), as frestas entre os braços e o assento fechadas (1,5 unidade: vão com a cadeira, com a sombra delas) e sem
    buracos; na beira (até 1 unidade para fora), a medida macia, alisada de leve (a beira borrada do 12K inteira)."""
    b, r = reg[..., 0], reg[..., 2]
    L = reg.mean(2)
    cr = (r - b) / np.maximum(r, 1.0)
    couro = np.clip((cr - 0.50) / 0.12, 0, 1)
    escuro = np.clip((140.0 - L) / 30.0, 0, 1) * np.clip((0.30 - cr) / 0.10, 0, 1)

    def disco(u):
        k = max(1, int(round(u * s)))
        return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1, 2 * k + 1))
    ab = max(2, int(round(1.6 * s)))
    aberto = cv2.morphologyEx((escuro > 0.5).astype(np.uint8), cv2.MORPH_OPEN, np.ones((ab, ab), np.uint8))
    escuro *= cv2.dilate(aberto, disco(1.0))
    sc = np.maximum(couro, escuro) * caixa_m
    n, lab, st, _ = cv2.connectedComponentsWithStats((sc > 0.5).astype(np.uint8), 8)
    if n < 2:
        return np.zeros(sc.shape, np.float32)
    k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    perto_k = cv2.dilate((lab == k).astype(np.uint8), disco(2.0)) > 0
    ks = [i for i in range(1, n) if i == k or (st[i, cv2.CC_STAT_AREA] >= 2.0 * s * s and perto_k[lab == i].any())]
    nucleo = cv2.morphologyEx(np.isin(lab, ks).astype(np.uint8), cv2.MORPH_CLOSE, disco(1.5))
    nucleo = ndimage.binary_fill_holes(nucleo & caixa_m.astype(np.uint8)).astype(np.uint8)
    dentro = cv2.erode(nucleo, disco(0.3)) > 0
    perto = (cv2.dilate(nucleo, disco(1.0)) > 0) & caixa_m
    a = np.where(dentro, 1.0, np.where(perto, sc, 0.0)).astype(np.float32)
    if s > 1.5:
        a = np.maximum(cv2.GaussianBlur(a, (0, 0), 0.25 * s) * perto, dentro)
    return a.astype(np.float32)


def _vaivem(reg, J0, J1, B0, B1, espelho=True):
    """As colunas J0..J1 (px da janela) com as colunas da faixa B0..B1 (ao lado, à esquerda ou à direita), na mesma
    linha (as réguas deitadas continuam): refletidas em vaivém a partir da beira comum (sem emenda nessa beira) ou,
    com `espelho=False`, repetidas em translação (a emenda na beira fica como a ponta de uma régua)."""
    w = B1 - B0
    fonte = np.zeros(J1 - J0, int)
    for i, j in enumerate(range(J0, J1)):
        esq = B1 <= J0                             # a faixa à esquerda da zona
        t = j - J0 if esq else J1 - 1 - j
        if espelho:
            k = t % (2 * w)
            k = k if k < w else 2 * w - 1 - k
            fonte[i] = B1 - 1 - k if esq else B0 + k
        else:
            fonte[i] = B0 + t % w if esq else B1 - 1 - t % w
    return reg[:, fonte]


def _perfil(reg, jan, s, o, q, vert):
    """A sombra da mesa no piso: a razão (por canal) entre a média de cada coluna (ou linha) junto à borda e a do piso
    logo além, nas linhas limpas ao longo dela; 1 fora do alcance."""
    H, W = reg.shape[:2]
    g = np.ones((W if not vert else H, 3), np.float32)
    if q["perfil"] is None:
        return g
    faixas, alc = q["perfil"]
    mx0, my0, mx1, my1 = q["mesa"]
    xs, ys = V.coords(jan, s, o)
    linhas = np.zeros(H if not vert else W, bool)
    for a, b in faixas:
        linhas |= ((ys if not vert else xs) > a) & ((ys if not vert else xs) < b)
    eixo = xs if not vert else ys
    if q["d"][0] > 0:                              # a mesa à direita da cadeira
        dist = mx0 - eixo
    elif q["d"][0] < 0:
        dist = eixo - mx1
    else:
        dist = my0 - eixo
    sub = reg[linhas] if not vert else reg[:, linhas].transpose(1, 0, 2)
    media = sub.mean(0)                            # (W, 3)
    longe = (dist > alc) & (dist < alc + 8)
    ref = media[longe].mean(0)
    perto = (dist > 0) & (dist <= alc)
    g[perto] = media[perto] / np.maximum(ref, 1.0)
    return np.clip(g, 0.3, 1.0)


def _cadeira(img, s, o, q):
    mx0, my0, mx1, my1 = q["mesa"]
    zx0, zy0, zx1, zy1 = q["zona"]
    cx0, cy0, cx1, cy1 = q["caixa"]
    dx, dy = q["d"]
    fx0, fx1 = q["faixa"]
    caixa = (min(zx0, cx0 + min(dx, 0), fx0) - 4, min(zy0, cy0 + min(dy, 0)) - 4,
             max(zx1, cx1 + max(dx, 0), fx1) + 4, max(zy1, cy1 + max(dy, 0)) + 4)
    jan, reg = _reg(img, s, o, caixa, folga=3)
    Hh, W = reg.shape[:2]
    am = V.cob([V.ret(*q["mesa"])], jan, s, o)
    # 1. a cadeira de antes (fora do tampo)
    cm = V.cob([V.ret(*q["caixa"])], jan, s, o) * (1 - am)
    a0 = _alfa_cadeira(reg, cm > 0.5, s)
    # 2. o piso da zona: o vinílico da faixa limpa ao lado, nas mesmas linhas, refletido em vaivém; a sombra da mesa no
    #    piso (o perfil medido) por cima
    J0, J1 = _col(zx0, jan, s, o, 0), _col(zx1, jan, s, o, 0)
    B0, B1 = _col(fx0, jan, s, o, 0), _col(fx1, jan, s, o, 0)
    piso = reg.copy()
    piso[:, J0:J1] = _vaivem(reg, J0, J1, B0, B1, q.get("espelho", True))
    vert = dx == 0
    g = _perfil(reg, jan, s, o, q, vert)
    if not vert:
        piso[:, J0:J1] *= g[None, J0:J1]
    else:
        piso *= g[:, None]
    kz = G._pena(jan, s, o, q["zona"], q["lados"], 0.6) * (1 - am)
    # 3. a cadeira deslocada (px inteiros), com a sombra curta de contato no piso novo
    DX, DY = int(round(dx * s)), int(round(dy * s))
    M = np.float32([[1, 0, DX], [0, 1, DY]])
    a1 = cv2.warpAffine(a0, M, (W, Hh), flags=cv2.INTER_NEAREST)
    c1 = cv2.warpAffine(reg, M, (W, Hh), flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)
    base = reg * (1 - kz[..., None]) + piso * kz[..., None]
    sb = _sombra(a1, s, BT.SOMBRAS["movel"])
    base *= (1 - kz * (1 - sb))[..., None]
    novo = c1 * a1[..., None] + base * (1 - a1[..., None])
    # 4. a sombra da borda do tampo sobre a cadeira: o perfil da sombra da mesa no piso, ou a sombra curta da Casa E
    if q["ao"] is None:
        gc = g[None, :] if not vert else g[:, None]
        novo = novo * (1 - a1[..., None] * (1 - gc))
    else:
        ms = q["ao"]
        sx = np.sign(dx) * -1 if dx else 0
        sy = np.sign(dy) * -1 if dy else 0
        Ms = np.float32([[1, 0, sx * ms["d"] * s], [0, 1, sy * ms["d"] * s]])
        sm = cv2.GaussianBlur(cv2.warpAffine(am, Ms, (W, Hh)), (0, 0), ms["sigma"] * s) * (1 - am)
        novo = novo * (1 - ms["forca"] * sm * a1)[..., None]
    # 5. o tampo de antes por cima
    novo = novo * (1 - am[..., None]) + reg * am[..., None]
    return _por(img, jan, novo)


def cadeira_escritorio(img, s=1.0, o=(0.0, 0.0), q=CAD_ESCRITORIO):
    return _cadeira(img, s, o, q)


def cadeira_master(img, s=1.0, o=(0.0, 0.0), q=CAD_MASTER):
    return _cadeira(img, s, o, q)


def cadeira_q1(img, s=1.0, o=(0.0, 0.0), q=CAD_Q1):
    return _cadeira(img, s, o, q)


def cadeira_q3(img, s=1.0, o=(0.0, 0.0), q=CAD_Q3):
    return _cadeira(img, s, o, q)


# ----------------------------------------------------------------------------------------------------------------------
# R8. Os tracejados das claraboias em cinza claro: no mesmo lugar e no mesmo desenho dos traços de hoje. Em cada px junto
# à linha (até `meia` unidade do eixo), a fração do traço velho é medida contra o piso em volta (a média dos px longe do
# traço, sem as paredes, as letras e as peças): a projeção da cor do px na reta piso -> cinza do traço; o px recebe essa
# fração do cinza claro no lugar do cinza velho (o piso que aparece pela beira do traço fica). O cinza velho de cada
# retângulo é o do miolo dos traços (128 nos de `terreo_casac_2711f.TRACO`)
TRACEJADO_CINZA = 172.0                          # o cinza claro dos tracejados da Casa E (19/11)
CLARA = dict(cinza=128.0, meia=1.1, escuro=22.0)
# os eixos dos lados de cada retângulo (unidades, medidos na final e no 12K B); `fantasma`: o retângulo claro de um
# traço antigo apagado, por dentro do da varanda (1 a 2 px na final, mais claro e azulado que o travertino)
CLARA_VARANDA = dict(ret=(736.1, 255.5, 950.8, 294.6), evitar=[], fantasma=(740.5, 260.5, 946.8, 290.8),
                     ciscos=[((764.5, 250.5, 766.5, 252.5), (3.0, 0.0))])
CLARA_CLOSET1 = dict(ret=(950.8, 410.5, 980.0, 488.4), evitar=[])
CLARA_CLOSET2 = dict(ret=(967.5, 867.8, 1039.5, 898.5), evitar=[])
# `paredes`: os lados rentes a uma parede (a face dela, `terreo_casac_2711f.CLARA_BHM1/BOX2`): ali a beira da parede
# confunde a medida, e o traço sai do desenho dele (o eixo e a largura medidos longe da parede, a presença do traço em
# cada ponto pelo miolo)
CLARA_BHM1 = dict(ret=(750.9, 327.3, 894.3, 355.1),
                  evitar=[(853.0, 326.0, 876.2, 361.5), (827.4, 326.0, 831.8, 361.5), (757.5, 326.0, 772.0, 334.0)],
                  paredes={"t": 326.4, "l": 750.0, "r": 895.2})
CLARA_BOX2 = dict(ret=(868.4, 907.7, 888.9, 966.6), evitar=[], paredes={"t": 907.1, "r": 889.5, "b": 967.2})


def _disco_px(u, s, minimo=1):
    k = max(minimo, int(round(u * s)))
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1, 2 * k + 1))


def _dist_ret(X, Y, ret, m):
    """A distância (unidades) de cada px ao contorno do retângulo (os 4 eixos dos lados, até `m` além das pontas)."""
    x0, y0, x1, y1 = ret
    dx = (X > x0 - m) & (X < x1 + m)
    dy = (Y > y0 - m) & (Y < y1 + m)
    d = np.full(X.shape, 99.0, np.float32)
    for v, eixo in ((y0, Y), (y1, Y)):
        d = np.minimum(d, np.where(dx, np.abs(eixo - v), 99.0))
    for v, eixo in ((x0, X), (x1, X)):
        d = np.minimum(d, np.where(dy, np.abs(eixo - v), 99.0))
    return d


def _fantasma(reg, X, Y, s, ret):
    """O contorno claro e azulado de um traço antigo apagado (1 a 2 px na final; no 12K B não há): se a faixa de 0,6
    unidade em volta do eixo é mais azulada que o travertino em volta (a mediana), cada lado recebe o travertino de 2
    unidades para dentro (ao longo dos veios nos lados em pé; a linha de cima, nos deitados), emenda macia."""
    L = reg.mean(2)
    az = reg[..., 0] - reg[..., 2]
    k = max(3, int(round(4 * s)) | 1)
    azm = cv2.medianBlur(np.clip(az + 128, 0, 255).astype(np.uint8), k).astype(np.float32) - 128
    d = _dist_ret(X, Y, ret, 0.5)
    if d.min() > 0.6 or float((az - azm)[d < 0.6].mean()) < 2.5:
        return reg
    x0, y0, x1, y1 = ret
    H, W = L.shape
    out = reg.copy()
    for v, eixo, sg in ((y0, Y, 1), (y1, Y, -1), (x0, X, 1), (x1, X, -1)):
        horiz = eixo is Y
        perto = (np.abs(eixo - v) < 0.9) & (d < 0.9)
        if horiz:
            perto &= (X > x0 - 0.9) & (X < x1 + 0.9)
        else:
            perto &= (Y > y0 - 0.9) & (Y < y1 + 0.9)
        ii, jj = np.nonzero(perto)
        D = sg * int(round(2.0 * s))
        si, sj = (ii + D, jj) if horiz else (ii, jj + D)
        ok = (si >= 0) & (si < H) & (sj >= 0) & (sj < W)
        out[ii[ok], jj[ok]] = reg[si[ok], sj[ok]]
    k_ = np.clip((1.0 - d) / 0.3, 0, 1)
    return reg * (1 - k_[..., None]) + out * k_[..., None]


def _clarear(img, s, o, q, c=CLARA, novo=TRACEJADO_CINZA):
    x0, y0, x1, y1 = q["ret"]
    m = c["meia"]
    jan, reg = _reg(img, s, o, (x0 - 4, y0 - 4, x1 + 4, y1 + 4), folga=2)
    xs, ys = V.coords(jan, s, o)
    X, Y = np.meshgrid(xs, ys)
    if q.get("fantasma"):
        reg = _fantasma(reg, X, Y, s, q["fantasma"])
    d = _dist_ret(X, Y, q["ret"], m)
    L = reg.mean(2)
    ev = V.cob([V.ret(*r) for r in q["evitar"]], jan, s, o) if q["evitar"] else np.zeros(L.shape, np.float32)

    def fracao(cinza):
        """A fração do traço (sem limite em cima: a beira mais escura do traço no 12K passa de 1) e o piso em volta.
        As paredes e as letras (o escuro largo, de mais de 0,8 unidade) ficam; a beira escura fina do traço, não."""
        esc = (L < cinza - c["escuro"]).astype(np.uint8)
        esc = cv2.morphologyEx(esc, cv2.MORPH_OPEN, _disco_px(0.45, s))
        escuro = cv2.dilate(esc, _disco_px(0.4, s, 0)) > 0
        w = ((d > 0.95) & (d < 3.5) & ~escuro & (ev < 0.5)).astype(np.float32)
        sg = 1.2 * s
        F = cv2.GaussianBlur(reg * w[..., None], (0, 0), sg) / np.maximum(cv2.GaussianBlur(w, (0, 0), sg), 1e-3)[..., None]
        dv = cinza - F
        a = ((reg - F) * dv).sum(2) / np.maximum((dv * dv).sum(2), 100.0)
        return np.clip(a, 0, None) * ((d < m) & ~escuro & (ev < 0.5)), F
    a, F = fracao(c["cinza"])
    nucleo = (a > 0.9) & (a < 1.1)                 # o cinza do miolo dos traços deste retângulo
    cinza = float(np.clip(np.median(L[nucleo]), 100.0, 140.0)) if nucleo.sum() > 12 * s * s else c["cinza"]
    if abs(cinza - c["cinza"]) > 1.0:
        a, F = fracao(cinza)
    # os caquinhos soltos entre os traços (do 12K: menos de 2,2 unidades ao longo do lado, longe dos cantos) saem: o
    # piso de 2,4 unidades para dentro do retângulo
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > 0.4).astype(np.uint8), 8)
    caco = np.zeros(L.shape, bool)
    for i in range(1, n):
        cx, cy = xs[min(st[i, 0] + st[i, 2] // 2, len(xs) - 1)], ys[min(st[i, 1] + st[i, 3] // 2, len(ys) - 1)]
        comp = max(st[i, 2], st[i, 3]) / s
        canto = min(abs(cx - x0), abs(cx - x1)) < 3.0 and min(abs(cy - y0), abs(cy - y1)) < 3.0
        ponta = (min(abs(cx - x0), abs(cx - x1)) < 3.0) or (min(abs(cy - y0), abs(cy - y1)) < 3.0)
        horiz = min(abs(cy - y0), abs(cy - y1)) < min(abs(cx - x0), abs(cx - x1))
        perto_ponta = (abs(cx - x0) < 3.0 or abs(cx - x1) < 3.0) if horiz else (abs(cy - y0) < 3.0 or abs(cy - y1) < 3.0)
        if comp < 2.2 and not canto and not perto_ponta and ponta is not None:
            caco |= lab == i
    if caco.any():
        caco = cv2.dilate(caco.astype(np.uint8), _disco_px(0.5, s)) > 0
        for horiz in (True, False):
            dh = np.minimum(np.abs(Y - y0), np.abs(Y - y1)) < np.minimum(np.abs(X - x0), np.abs(X - x1))
            sel = caco & (dh if horiz else ~dh)
            if not sel.any():
                continue
            ii, jj = np.nonzero(sel)
            if horiz:
                sgn = np.where(np.abs(ys[ii] - y0) < np.abs(ys[ii] - y1), 1, -1)
                si, sj = ii + sgn * int(round(2.4 * s)), jj
            else:
                sgn = np.where(np.abs(xs[jj] - x0) < np.abs(xs[jj] - x1), 1, -1)
                si, sj = ii, jj + sgn * int(round(2.4 * s))
            ok = (si >= 0) & (si < reg.shape[0]) & (sj >= 0) & (sj < reg.shape[1])
            reg[ii[ok], jj[ok]] = reg[si[ok], sj[ok]]
        a[caco] = 0.0
    # o cinza claro no lugar do velho, na mesma fração; onde o px é mais escuro que o cinza velho (a beira do traço no
    # 12K), o cinza claro inteiro
    for lado, face in q.get("paredes", {}).items():
        a = _lado_modelo(a, X, Y, s, q["ret"], lado, face, m)
    novo_reg = reg + np.minimum(a, 1.0)[..., None] * (novo - cinza)
    escuro_t = a > 1.0
    novo_reg[escuro_t] = novo
    return _por(img, jan, novo_reg)


def _lado_modelo(a, X, Y, s, ret, lado, face, m, larg=(0.5, 1.1), larg_final=0.8):
    """O traço de um lado rente à parede pelo desenho dele: o eixo e a largura (a mediana dos pontos com traço) e a
    presença em cada ponto, medidos só nos px longe da face da parede (na final, 1 px, o eixo e a largura são os do
    desenho); a fração de cada px é a cobertura dele pela faixa do traço vezes a presença ali."""
    x0, y0, x1, y1 = ret
    horiz = lado in "tb"
    c = {"t": y0, "b": y1, "l": x0, "r": x1}[lado]
    P = Y if horiz else X                          # a coordenada perpendicular ao lado
    T = X if horiz else Y
    t0, t1 = (x0, x1) if horiz else (y0, y1)
    faixa = (np.abs(P - c) < m) & (T > t0 - 0.5) & (T < t1 + 0.5)
    medir = faixa & (np.abs(P - face) > (0.6 if s < 1.5 else 0.25))
    eixo = 0 if horiz else 1                       # somar ao longo da perpendicular (as linhas, se o lado é horizontal)
    am = np.where(medir, np.minimum(a, 1.2), 0.0)
    soma = am.sum(axis=eixo) / s                   # a largura do traço em cada ponto (unidades)
    pc = (np.where(medir, P, 0.0) * am).sum(axis=eixo) / np.maximum(am.sum(axis=eixo), 1e-6)
    com = soma > 0.35
    if com.sum() < 3:
        return a
    if s < 1.5:                                    # na final, 1 px: o eixo e a largura do desenho (`TRACO` de 2711f)
        w, cm = larg_final, c
    else:
        w = float(np.clip(np.median(soma[com]), *larg))
        cm = float(np.median(pc[com]))
    pres = np.clip(soma / w, 0, 1)
    # a cobertura de cada px pela faixa [cm - w/2, cm + w/2] (as bordas do px a +-0,5/s do centro)
    cob = np.clip(np.minimum(P + 0.5 / s, cm + w / 2) - np.maximum(P - 0.5 / s, cm - w / 2), 0, None) * s
    novo = cob * (pres[None, :] if horiz else pres[:, None])
    return np.where(faixa, novo, a)


def claraboia_varanda(img, s=1.0, o=(0.0, 0.0), q=CLARA_VARANDA):
    for r, d in q["ciscos"]:                       # o pontinho cinza junto à parede (o travertino ao lado, nos veios)
        img = U._copiar(img, s, o, r, d, lados="ltrb", pena=0.6)
    return _clarear(img, s, o, q)


def claraboia_closet1(img, s=1.0, o=(0.0, 0.0), q=CLARA_CLOSET1):
    return _clarear(img, s, o, q)


def claraboia_closet2(img, s=1.0, o=(0.0, 0.0), q=CLARA_CLOSET2):
    return _clarear(img, s, o, q)


def claraboia_bhm1(img, s=1.0, o=(0.0, 0.0), q=CLARA_BHM1):
    return _clarear(img, s, o, q)


def claraboia_box2(img, s=1.0, o=(0.0, 0.0), q=CLARA_BOX2):
    return _clarear(img, s, o, q)


# ----------------------------------------------------------------------------------------------------------------------
# R8. O X dos jardins de inverno: os traços claros e grossos saem (a faixa de `meia` unidade em volta de cada traço
# velho recebe a grama de um lado dele, deslocada na perpendicular em px inteiros: a primeira distância, de um lado ou
# do outro, em que a fonte está fora das duas faixas e das letras; emenda macia na beira da faixa); no lugar, um X só,
# de canto a canto da grama, tracejado fino em cinza claro (o desenho do X da área de serviço, `terreo_casac_2711i.SERV_X`:
# 0,6 de largura, traço 6 e vão 4, um traço centrado no meio), só sobre a grama e as plantas, fora do rótulo (a caixa
# das linhas de texto `letras`, da final e da opção B, na Kalam, com 2 unidades de folga) e da moldura das janelas; na
# limpeza, só as linhas de texto ficam de fora (os restos do traço velho entre elas saem)
X_TRACO = dict(cor=(200.0, 200.0, 200.0), larg=0.6, traco=6.0, vao=4.0, meia=1.5, desl=(3.2, 4.4, 5.8, 7.2))
X_JARDIM1 = dict(sala=(1771.0, 931.5, 2027.5, 1193.5),
                 velhas=[((1770.5, 929.4), (2027.5, 1192.7)), ((1770.5, 1192.6), (2027.5, 929.2))],
                 letras=[(1846.0, 992.5, 1963.0, 1005.0), (1868.0, 1005.0, 1936.0, 1021.0)])
X_JARDIM2 = dict(sala=(1889.5, 818.5, 2025.0, 918.8),
                 velhas=[((1886.5, 818.5), (2026.5, 919.8)), ((1888.5, 919.5), (2027.5, 818.6))],
                 letras=[(1926.0, 845.0, 1993.0, 859.5), (1928.0, 860.5, 1993.0, 874.0), (1934.0, 875.0, 1993.0, 890.0)])


def _grama(reg, s):
    """A grama e as plantas do jardim (verde, mesmo o cinza-esverdeado das palmeiras)."""
    hsv = cv2.cvtColor(np.clip(reg, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV)
    return (hsv[..., 0] >= 22) & (hsv[..., 0] <= 95) & (hsv[..., 1] > 30) & (hsv[..., 2] > 20) & (hsv[..., 2] < 200)


def _x_jardim(img, s, o, q, c=X_TRACO):
    x0, y0, x1, y1 = q["sala"]
    jan, reg = _reg(img, s, o, (x0 - 3, y0 - 3, x1 + 3, y1 + 3), folga=2)
    Hh, W = reg.shape[:2]
    xs, ys = V.coords(jan, s, o)
    X, Y = np.meshgrid(xs, ys)
    letras = V.cob([V.ret(*r) for r in q["letras"]], jan, s, o) > 0.01
    dentro = (X > x0) & (X < x1) & (Y > y0) & (Y < y1)
    ds = [_dist_reta(X, Y, p0, p1) for p0, p1 in q["velhas"]]
    faixa = np.min(np.abs(ds), axis=0) < c["meia"]
    # 1. os traços velhos saem: a grama de um lado, deslocada na perpendicular (px inteiros)
    alvo = faixa & dentro & ~letras
    proibido = faixa | letras | ~dentro
    novo = reg.copy()
    tem = np.zeros((Hh, W), bool)
    for (p0, p1), dd in zip(q["velhas"], ds):
        meu = alvo & (np.abs(dd) < c["meia"]) & ~tem
        p0, p1 = np.float64(p0), np.float64(p1)
        t = (p1 - p0) / np.hypot(*(p1 - p0))
        n = np.array([-t[1], t[0]])
        for u in c["desl"]:
            for sg in (1.0, -1.0):
                DX, DY = int(round(sg * u * n[0] * s)), int(round(sg * u * n[1] * s))
                ii, jj = np.nonzero(meu)
                si, sj = ii + DY, jj + DX
                ok = (si >= 0) & (si < Hh) & (sj >= 0) & (sj < W)
                ok[ok] &= ~proibido[si[ok], sj[ok]]
                novo[ii[ok], jj[ok]] = reg[si[ok], sj[ok]]
                tem[ii[ok], jj[ok]] = True
                meu[ii[ok], jj[ok]] = False
    dmin = np.min(np.abs(ds), axis=0)
    k = np.clip((c["meia"] - dmin) / 0.5, 0, 1) * tem
    reg = reg * (1 - k[..., None]) + novo * k[..., None]
    # 2. o X novo, de canto a canto, tracejado fino, só sobre a grama (longe das letras e das molduras)
    e = max(1, int(round(0.6 * s)))
    pode = cv2.erode((_grama(reg, s) & dentro & ~letras).astype(np.uint8), np.ones((2 * e + 1,) * 2, np.uint8))
    xs_l = [r[0] for r in q["letras"]] + [r[2] for r in q["letras"]]
    ys_l = [r[1] for r in q["letras"]] + [r[3] for r in q["letras"]]
    rot = (X > min(xs_l) - 2.0) & (X < max(xs_l) + 2.0) & (Y > min(ys_l) - 2.0) & (Y < max(ys_l) + 2.0)
    pode = pode.astype(np.float32) * ~rot
    polys = []
    for p0, p1 in (((x0, y0), (x1, y1)), ((x1, y0), (x0, y1))):
        p0, p1 = np.float64(p0), np.float64(p1)
        comp = np.hypot(*(p1 - p0))
        t = (p1 - p0) / comp
        per = c["traco"] + c["vao"]
        t0 = (comp / 2 - c["traco"] / 2) % per - per          # um traço centrado no meio do X
        while t0 < comp:
            a_, b_ = max(t0, 0.0), min(t0 + c["traco"], comp)
            if b_ > a_:
                polys.append(V.seg(tuple(p0 + t * a_), tuple(p0 + t * b_), c["larg"]))
            t0 += per
    a = np.clip(V.cob(polys, jan, s, o), 0, 1) * pode
    reg = reg * (1 - a[..., None]) + np.float32(c["cor"]) * a[..., None]
    return _por(img, jan, reg)


def _dist_reta(X, Y, p0, p1):
    p0, p1 = np.float64(p0), np.float64(p1)
    d = (p1 - p0) / np.hypot(*(p1 - p0))
    return (X - p0[0]) * (-d[1]) + (Y - p0[1]) * d[0]


def x_jardim1(img, s=1.0, o=(0.0, 0.0), q=X_JARDIM1):
    return _x_jardim(img, s, o, q)


def x_jardim2(img, s=1.0, o=(0.0, 0.0), q=X_JARDIM2):
    return _x_jardim(img, s, o, q)


# ----------------------------------------------------------------------------------------------------------------------
# Item 24 (obs.): as manchinhas escuras (as "bitucas") no piso da garagem junto à parede da direita: o concreto marrom de
# volta (`terreo_casac_2711g._mancha`: o tom de fundo do entorno preenchido para dentro e a textura fina do concreto
# limpo ao lado; sem retângulo mais claro ou mais escuro). A de baixo, junto à parede, com o concreto logo acima, copiado
# (o tom de fundo preenchido puxaria o cinza da parede; a sombra dela, que depende de x, continua)
GARAGEM = dict(manchas=[((3244.5, 353.5, 3256.5, 373.0), (-14.0, 0.0))],
               parede=[((3261.0, 380.5, 3266.8, 388.0), (0.0, -10.0))])


def manchas_garagem(img, s=1.0, o=(0.0, 0.0), q=GARAGEM):
    for r, d in q["manchas"]:
        img = TG._mancha(img, s, o, [(r, "ltrb")], d, sig=1.0)
    for r, d in q["parede"]:                       # junto à parede: o concreto logo acima, com a sombra dela
        img = TG._desloc(img, s, o, [(r, "ltb")], d)
    return img


# ----------------------------------------------------------------------------------------------------------------------
# Item 28 (obs.): o BH SERVIÇO. Em volta da bacia (o piso de 2664 a 2700,6 x 556 a 599,6, entre a bancada e o vidro do
# box) o granito estava ~10% mais escuro, num retângulo: cada coluna volta ao tom da mesma coluna logo abaixo do vidro
# (o piso do box, com a mesma sombra da parede da direita), na proporção que o piso aberto da esquerda tem entre as duas
# faixas; o ganho alisado ao longo da coluna e com a passagem macia para a esquerda; só o granito muda (a louça, o
# contorno dela, a bancada, o vidro e o rótulo ficam). Os pontinhos brancos ao longo da parede da esquerda (até 4
# unidades da face dela, fora da folha de correr, do vidro e da caixa do rótulo `rotulo`: na opção B o "A:" da Kalam
# começa junto à parede) recebem a mediana do granito em volta
BH_SERV = dict(zona=(2664.0, 556.4, 2700.6, 599.6), ref=(608.0, 626.0), esq=(2636.0, 2660.0), passagem=4.0,
               ganho_max=1.16, faixa=(2626.9, 2631.0), linhas=[(511.6, 599.5), (606.6, 663.4)],
               rotulo=(2625.0, 562.0, 2668.0, 598.0))


def _granito(reg):
    b, r = reg[..., 0], reg[..., 2]
    L = reg.mean(2)
    return (L > 84) & (L < 175) & (r - b > 12)


def bh_servico(img, s=1.0, o=(0.0, 0.0), q=BH_SERV):
    x0, y0, x1, y1 = q["zona"]
    r0, r1 = q["ref"]
    e0, e1 = q["esq"]
    jan, reg = _reg(img, s, o, (e0 - 12, y0 - 2, x1 + 1, r1 + 2), folga=2)
    xs, ys = V.coords(jan, s, o)
    L = reg.mean(2)
    gr = _granito(reg)
    louca = cv2.dilate((L > 180).astype(np.uint8), _disco_px(0.8, s)) > 0
    pode = gr & ~louca
    zl = (ys > y0) & (ys < y1)
    rl = (ys > r0) & (ys < r1)

    def mediana_col(sel_l):
        """A mediana do granito de cada coluna nas linhas `sel_l` (nan onde a coluna não tem granito)."""
        sub = np.ma.masked_array(L[sel_l], ~pode[sel_l])
        return np.ma.median(sub, axis=0).filled(np.nan)
    zona_c, ref_c = mediana_col(zl), mediana_col(rl)
    esq = (xs > e0) & (xs < e1)
    prop = float(np.nanmedian(ref_c[esq] / zona_c[esq]))    # o piso aberto: a faixa de baixo / a de cima
    g = ref_c / np.maximum(zona_c, 1.0) / prop
    g = np.where(np.isfinite(g), g, 1.0)
    k = max(3, int(round(6 * s)) | 1)
    g = ndimage.median_filter(g, size=k, mode="nearest")
    g = cv2.GaussianBlur(g.reshape(1, -1).astype(np.float32), (0, 0), 1.5 * s).ravel()
    g = np.clip(g, 1.0, q["ganho_max"])
    rampa = np.clip((xs - x0) / q["passagem"], 0, 1) * (xs < x1)
    g = 1 + (g - 1) * rampa
    G = np.where(zl[:, None] & pode, g[None, :], 1.0).astype(np.float32)
    G = np.where(zl[:, None], cv2.GaussianBlur(G, (0, 0), 0.4 * s), 1.0)
    reg = reg * np.where(pode, G, 1.0)[..., None]
    img = _por(img, jan, reg)
    # os pontinhos brancos junto à parede da esquerda
    fx0, fx1 = q["faixa"]
    for a, b in q["linhas"]:
        jan, reg = _reg(img, s, o, (fx0 - 3, a - 3, fx1 + 4, b + 3), folga=1)
        xs, ys = V.coords(jan, s, o)
        L = reg.mean(2)
        kk = max(3, int(round(5 * s)) | 1)
        med = np.stack([cv2.medianBlur(np.clip(reg[..., c], 0, 255).astype(np.uint8), kk) for c in range(3)], -1)
        dentro = ((xs > fx0) & (xs < fx1))[None, :] & ((ys > a) & (ys < b))[:, None]
        dentro &= V.cob([V.ret(*q["rotulo"])], jan, s, o) < 0.01
        m = dentro & ((L - med.astype(np.float32).mean(2)) > 12)
        m = cv2.dilate(m.astype(np.uint8), _disco_px(0.4, s, 0)) > 0
        m &= dentro
        reg[m] = med[m]
        img = _por(img, jan, reg)
    return img


# ----------------------------------------------------------------------------------------------------------------------
# Item 32 (obs.): o encontro do QUARTO 3 com o QUARTO 2 na faixa das portas de correr para a VARANDA. O desenho das outras
# pontas da faixa (x 1250 do quarto 3, x 1625 do quarto 2 e o encontro do BH 1 com o quarto 1 de
# `terreo_casac_2711g.folha_bh1_q1`): a faixa (a folha de brise, o vidro) acaba num filete cinza-claro (o marco), a folha
# emoldurada (o vidro claro com o contorno preto fino) encosta na parede e a parede segue em cinza escuro de borda reta
# até a cortina. No encontro, o lado do quarto 2 já está assim; o do quarto 3 tinha os blocos brancos e cinza dos
# caixilhos velhos no lugar do marco e da folha, e o pilar entre os quartos tinha restos claros por dentro. O pilar (a
# parede de baixo, 1435 a 1443) volta inteiro ao cinza da parede, de 318 (o topo da faixa) a 341 (a cortina); o lado do
# quarto 3 recebe o do quarto 2 espelhado no eixo do pilar (o marco e a folha emoldurada), linha a linha, em px inteiros;
# acima do topo da faixa (318), o travertino da varanda (no 12K B as folhas subiam nele); a cortina e o piso dos dois
# lados ficam
ENCONTRO = dict(pilar=(1435.0, 318.0, 1443.0, 341.0), eixo=1439.0, espelho=(1428.0, 317.0, 1435.0, 341.0),
                amostra=(1436.0, 342.0, 1442.0, 352.0), travertino=((1428.0, 311.0, 1450.0, 318.0), (0.0, -7.0)),
                folhas=[(1431.4, 318.0, 1435.0, 318.6), (1443.0, 318.0, 1446.6, 318.6)], perfil=(34.0, 34.0, 36.0))


def encontro_q3q2(img, s=1.0, o=(0.0, 0.0), q=ENCONTRO):
    x0, y0, x1, y1 = q["espelho"]
    jan, reg = _reg(img, s, o, (x0 - 2, y0 - 2, 2 * q["eixo"] - x0 + 2, y1 + 2), folga=2)
    X0 = jan[0]
    xs, ys = V.coords(jan, s, o)
    ex = (q["eixo"] - o[0]) * s - X0               # o eixo em px da janela (borda)
    fonte = np.clip(np.round(2 * ex - (np.arange(reg.shape[1]) + 0.5) - 0.5).astype(int), 0, reg.shape[1] - 1)
    espelhado = reg[:, fonte]
    a = V.cob([V.ret(*q["espelho"])], jan, s, o)[..., None]
    reg = reg * (1 - a) + espelhado * a
    ja, ra = _reg(img, s, o, q["amostra"], folga=0)
    cor = np.median(ra.reshape(-1, 3), axis=0)
    ap = V.cob([V.ret(*q["pilar"])], jan, s, o)[..., None]
    reg = reg * (1 - ap) + cor[None, None] * ap
    img = _por(img, jan, reg)
    # acima da faixa, só o travertino da varanda (no 12K B as folhas emolduradas subiam 1,5 unidade nele)
    r, d = q["travertino"]
    img = TG._desloc(img, s, o, [(r, "tlr")], d)
    # o contorno de cima das folhas emolduradas, no topo da faixa (o preto fino dos perfis, `terreo_casac_2611e.PERFIL`)
    jan, reg = _reg(img, s, o, (q["folhas"][0][0], 317.0, q["folhas"][-1][2], 320.0), folga=1)
    a = V.cob([V.ret(*f) for f in q["folhas"]], jan, s, o)[..., None]
    reg = reg * (1 - a) + np.float32(q["perfil"]) * a
    return _por(img, jan, reg)


# o retângulo de registro de cada correção no 12K (a janela que se mexe pode ser maior)
ITENS = {"cadeira_escritorio": (2600.0, 960.0, 2800.0, 1170.0), "cadeira_master": (1100.0, 560.0, 1240.0, 740.0),
         "cadeira_q1": (2030.0, 520.0, 2170.0, 670.0), "cadeira_q3": (1270.0, 470.0, 1440.0, 575.0),
         "claraboia_varanda": (700.0, 230.0, 990.0, 320.0), "claraboia_closet1": (900.0, 380.0, 1030.0, 520.0),
         "claraboia_closet2": (930.0, 840.0, 1080.0, 930.0), "claraboia_bhm1": (735.0, 300.0, 910.0, 400.0),
         "claraboia_box2": (800.0, 880.0, 910.0, 990.0), "x_jardim1": (1740.0, 900.0, 2060.0, 1225.0),
         "x_jardim2": (1860.0, 790.0, 2055.0, 945.0), "manchas_garagem": (3180.0, 320.0, 3300.0, 420.0),
         "bh_servico": (2590.0, 480.0, 2730.0, 700.0), "encontro_q3q2": (1380.0, 280.0, 1500.0, 380.0)}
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
