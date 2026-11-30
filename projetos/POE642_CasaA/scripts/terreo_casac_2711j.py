"""Casa C Térreo, 27/11 (10): as cadeiras de escritório sob o tampo (R18) e os tracejados em cinza claro e finos (R8).

Ainda abertos no 12K B:

- **R18** (usuário, 18/11: "as cadeiras de escritório devem estar parcialmente sob as mesas"; a solução aceita na Casa E,
  1º Pavimento, `pedidos_1pav_casae_1811.MESA_SOMBRA`): no escritório, na suíte master e nos quartos 1 e 3 a cadeira só
  encostava na borda da escrivaninha (a peça já tinha 1/3 por baixo, mas a parte de baixo é só a base de rodízios: o
  assento e os braços apareciam inteiros). Cada cadeira vai 11 unidades (0,18 m) para dentro da mesa, com os seus
  próprios px (deslocada em px inteiros, também no 12K): os braços ficam cortados pela metade e o assento mais da metade
  sob o tampo. O piso de onde a cadeira saiu é refeito ao longo das réguas (cada linha com o vinílico da mesma linha, da
  faixa limpa ao lado, refletida em vaivém: as réguas deitadas continuam sem emenda; as bordas de cima e de baixo nas
  juntas das réguas); a sombra da mesa no piso, quando há, volta pelo perfil medido nas linhas limpas ao longo da borda.
  A cadeira ganha a sombra curta de contato dos móveis (`BT.SOMBRAS["movel"]`), o tampo de antes volta por cima dela e,
  sobre a parte que fica de fora, a sombra curta e macia da borda do tampo (a de `MESA_SOMBRA`; ao lado da mesa com
  sombra no piso, o mesmo perfil dela). As 2 cadeiras de visitante do escritório ficam: já estão cortadas rente ao
  tampo (o assento entra sob a mesa).
- **R8** (usuário, 19/11: "clareie todos os tracejados para cinza claro"; antes, "tracejados cinza claro e finos"): os
  5 retângulos de claraboia (varanda master, closet master 1 e 2, BH master 1 e o box do BH master 2) passam do cinza
  médio para o cinza claro `TRACEJADO_CINZA` (172) da Casa E, no mesmo lugar e no mesmo desenho dos traços: cada px do
  traço recebe a fração dele (a cobertura, medida contra o piso em volta) do cinza novo no lugar do velho, e o piso
  por baixo e em volta fica como está (sem o halo do traço escuro). O X dos dois jardins de inverno (traços claros e
  grossos) sai (a grama refeita da grama ao lado, de um lado do traço) e volta como um X só, de canto a canto, em
  tracejado fino cinza claro, como o da área de serviço (`terreo_casac_2711i.x_servico`); os rótulos e as plantas
  ficam.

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
# linhas (x0, x1), de onde vem o vinílico refletido em vaivém; `lados` as bordas da zona com a emenda suave; `perfil`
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
    escuro = np.clip((165.0 - L) / 30.0, 0, 1) * np.clip((0.30 - cr) / 0.10, 0, 1)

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


# o retângulo de registro de cada correção no 12K (a janela que se mexe pode ser maior)
ITENS = {"cadeira_escritorio": (2600.0, 960.0, 2800.0, 1170.0), "cadeira_master": (1100.0, 560.0, 1240.0, 740.0),
         "cadeira_q1": (2030.0, 520.0, 2170.0, 670.0), "cadeira_q3": (1270.0, 470.0, 1440.0, 575.0)}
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
