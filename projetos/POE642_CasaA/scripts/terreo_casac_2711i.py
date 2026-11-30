"""Casa C Térreo, 27/11 (9): os PARCIAIS da conferência dos itens 86 a 127 e das regras gerais (R) no 12K B.

A conferência (`conf_ct/resultado_086-127.md`) achou estes restos; cada função abaixo é um deles:

- **sofa_curvo** (itens 99-7 e 120, R23-c, "corrigir borda do sofá"): sob o sofá curvo do estar da direita havia uma
  sombra cinza de borda serrilhada (2165 a 2280 x 1575 a 1600) e um véu claro entre o tapete e a ponta do sofá. O piso
  em volta do sofá (até 8 unidades da beira) é refeito: fora do tapete, o travertino (a trama do próprio piso, por
  quilting, na luz do piso em volta); dentro do tapete, o próprio tapete ao lado. Por cima, a sombra curta e macia das
  peças (`BT.SOMBRAS["movel"]`, a mesma dos outros sofás) e a beira do sofá de novo, nítida (o PNG na mesma pose).
- **vao_almoco** (item 100, R4): o vão de baixo entre a sala de almoço e a garagem no padrão das janelas da casa.
- **tapete_sofa2** (item 109): a barra do tapete do estar da esquerda chega ao sofá de 2 lugares, sem o dente.
- **bancada_gourmet** (item 110, R19-d): sai a faixa com os 2 pedacinhos prateados na ponta da bancada de trás.
- **aneis_tv** e **aneis_estar** (item 115, R23-d): saem os anéis claros em volta das mesinhas redondas de nogueira.
- **poltronas_sombra** (item 119, R23-b): sai o bloco cinza de bordas retas à esquerda das poltronas greige.
- **pano_vidro** (item 121, R19-c): saem os perfis claros e prateados dentro dos tocos nas pontas do pano de vidro.
- **gourmet_leste** (R4, R19-b e c): o vão leste da gourmet no padrão das janelas; sai a linha clara da face leste.
- **x_servico** (R8): um X só, de canto a canto, tracejado fino em cinza claro, na área de serviço descoberta.
- **porta_servico** (R1, R19-g): a porta de correr da cozinha para o serviço sem o "T", o toco e os bits prateados.
- **cama_servico** (item 105, R23-f): sai o calombo branco fora da cama do quarto de serviço.

O detalhe de cada uma está no comentário junto dela.

Final, prancha e 12K A e B (pelo registro local).

  python3 terreo_casac_2711i.py [itens]
"""
import json
import os
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
sys.path.insert(0, str(Path(__file__).resolve().parent))
import esquadrias_pretas_1911 as EP              # noqa: E402
import vetor_2511 as V                           # noqa: E402
import terreo_casaa_2511g as G                   # noqa: E402
import um_pav_casaa_2511d as DD                  # noqa: E402
import biblioteca_terreo_casaa_1211 as BT        # noqa: E402
import terreo_casac_2611h as H                   # noqa: E402
import terreo_casac_2611i as I                   # noqa: E402
import terreo_casac_2611e as JE                  # noqa: E402
import um_pav_casaa_2511 as U                    # noqa: E402
import biblioteca_1pav_casaa_1211 as B1          # noqa: E402
import terreo_casac_2611c as TC                  # noqa: E402
import correcoes_terreo_casac_1711 as CC         # noqa: E402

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


def _verde(reg):
    hsv = cv2.cvtColor(np.clip(reg, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV)
    return (hsv[..., 0] >= 28) & (hsv[..., 0] <= 95) & (hsv[..., 1] > 60) & (hsv[..., 2] > 25)


def _luz(reg, TT, ok, s, sig=8.0, tol=0.06):
    """A luz do piso (a razão imagem/textura) medida nos px `ok`, alisada e estendida para os vizinhos."""
    r_ = reg.mean(2) / np.maximum(TT.mean(2), 1.0)
    h, e = np.histogram(r_[ok], bins=80, range=(0.6, 1.4))
    h = np.convolve(h, np.ones(5) / 5, mode="same")
    med = float(e[np.argmax(h)] + (e[1] - e[0]) / 2)
    ok = ok & (np.abs(r_ - med) < tol)
    num = cv2.GaussianBlur(np.where(ok, r_, 0).astype(np.float32), (0, 0), sig * s)
    den = cv2.GaussianBlur(ok.astype(np.float32), (0, 0), sig * s)
    return np.where(den > 1e-3, num / np.maximum(den, 1e-3), med).astype(np.float32)


def _sombra(al, s, sombras):
    """O fator (0..1) da sombra das peças (alfa `al`) no piso, como em `BT.pousar`."""
    f = np.ones(al.shape, np.float32)
    for sh in sombras:
        a_s = cv2.GaussianBlur(al, (0, 0), max(0.3, sh["sig"] * PX_M * s))
        Ms = np.float32([[1, 0, sh["dx"] * PX_M * s], [0, 1, sh["dy"] * PX_M * s]])
        a_s = cv2.warpAffine(a_s, Ms, (al.shape[1], al.shape[0]))
        f *= 1 - sh["forca"] * a_s
    return f


def _poli_cob(poli, jan, s, o, ss=4):
    """A cobertura (0..1) do polígono (unidades da planta) na janela."""
    X0, Y0, X1, Y1 = jan
    p = np.int32(np.round(((poli - np.float64(o)) * s - np.float64([X0, Y0])) * ss * 16))
    m = np.zeros(((Y1 - Y0) * ss, (X1 - X0) * ss), np.uint8)
    cv2.fillPoly(m, [p], 255, lineType=cv2.LINE_AA, shift=4)
    return cv2.resize(m.astype(np.float32) / 255, (X1 - X0, Y1 - Y0), interpolation=cv2.INTER_AREA)


def _pena_ret(jan, s, o, r, lados, pena):
    return G._pena(jan, s, o, r, lados, pena)


# ----------------------------------------------------------------------------------------------------------------------
# 1. O sofá curvo: o piso em volta da beira de baixo (fora: travertino; no tapete: o tapete ao lado) e a sombra curta
SOFA_CURVO = dict(caixa=(2156.0, 1544.0, 2302.0, 1603.0), lados="lbr", pena=1.2, dist=(7.5, 9.5),
                  fonte=(2180.0, 1604.0, 2290.0, 1634.0), tapete=(2160.0, 1546.0, 2180.0, 1570.0),
                  desloc_tapete=(-9.0, -6.2), pdf_tapete=53916)


def _alfa_sofa(jan, s, o, forma):
    P = BT.ler_png(H.CURVO["png"])
    cx, cy, wt, ht, g = H.CURVO["pose"]
    al = I._alfa_peca(P, jan, s, o, cx, cy, wt, ht, g, forma)
    X0, Y0 = jan[0], jan[1]
    px, py = (cx - o[0]) * s - X0, (cy - o[1]) * s - Y0
    cor = BT.pousar(np.zeros(forma + (3,), np.float32), P, px, py, wt * s, ht * s, g, [], PX_M * s)
    return np.clip(al, 0, 1).astype(np.float32), cor


def sofa_curvo(img, s=1.0, o=(0.0, 0.0), q=SOFA_CURVO):
    x0, y0, x1, y1 = q["caixa"]
    jan, reg = _reg(img, s, o, (x0 - 14, y0 - 14, x1 + 14, y1 + 14), folga=2)
    Hh, W = reg.shape[:2]
    al, cor = _alfa_sofa(jan, s, o, (Hh, W))
    # no tom do sofá de antes (como em `terreo_casac_2611h.curvo`)
    dentro = (al > 0.97) & (reg.mean(2) > 170) & (cor.mean(2) > 150)
    ganho = np.median(reg[dentro], axis=0) / np.maximum(np.median(cor[dentro], axis=0), 1.0)
    cor = cor * ganho[None, None, :]
    At = _poli_cob(I._poligono(q["pdf_tapete"]), jan, s, o)
    verde = cv2.dilate(_verde(reg).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32)
    # a zona: até `dist` unidades da beira do sofá, dentro da caixa (emenda suave nos lados abertos)
    fora = (al < 0.5).astype(np.uint8)
    d = cv2.distanceTransform(fora, cv2.DIST_L2, 5) / s
    d0, d1 = q["dist"]
    zona = np.clip((d1 - d) / (d1 - d0), 0, 1) * _pena_ret(jan, s, o, q["caixa"], q["lados"], q["pena"])
    # fora do tapete: o travertino (quilting do piso limpo de baixo) na luz do anel em volta
    TT = G._quilt(img, s, o, q["fonte"], Hh, W, semente=2711)
    ok = (d > d1) & (d < d1 + 8) & (At < 0.01) & (verde < 0.5)
    trav = TT * _luz(reg, TT, ok, s)[..., None]
    # no tapete: o próprio tapete ao lado (deslocado ao longo da beira)
    dx, dy = q["desloc_tapete"]
    M = np.float32([[1, 0, -dx * s], [0, 1, -dy * s]])
    tap = cv2.warpAffine(reg, M, (W, Hh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    zt = _pena_ret(jan, s, o, q["tapete"], "ltrb", 1.0)
    piso = trav * (1 - At[..., None]) + tap * At[..., None]
    piso *= _sombra(al, s, BT.SOMBRAS["movel"])[..., None]
    novo = piso * (1 - al[..., None]) + cor
    k = zona * ((1 - At) + At * zt) * (1 - verde) * (al < 0.995)
    out = reg * (1 - k[..., None]) + novo * k[..., None]
    return _por(img, jan, out)


# ----------------------------------------------------------------------------------------------------------------------
# 3. O tapete retangular do estar da esquerda junto ao canto de baixo do sofá de 2 lugares (item 109): sob a beira do
#    sofá sobrava um dente de tapete e de sombra cortada reta (2004 a 2013 x 1513,5 a 1518,5), e a barra do tapete parava
#    5 unidades antes do sofá. O trecho recebe o que está logo abaixo (o travertino, a barra e o travertino) e, por
#    cima, a sombra curta do sofá (`BT.SOMBRAS["movel"]`, a mesma em volta): a barra chega ao sofá
TAPETE_SOFA2 = dict(zona=(2004.2, 1513.0, 2013.4, 1521.8), lados="rb", d=(0.0, 8.0))


def tapete_sofa2(img, s=1.0, o=(0.0, 0.0), q=TAPETE_SOFA2):
    x0, y0, x1, y1 = q["zona"]
    jan, reg = _reg(img, s, o, (x0 - 30, y0 - 80, x1 + 30, y1 + 12), folga=2)
    Hh, W = reg.shape[:2]
    P, cx, cy, wt, ht = H._pose(H.SOFAS["sofa2"])
    al = np.clip(I._alfa_peca(P, jan, s, o, cx, cy, wt, ht, H.SOFAS["sofa2"]["giro"], (Hh, W)), 0, 1)
    dx, dy = q["d"]
    M = np.float32([[1, 0, -dx * s], [0, 1, -dy * s]])
    fonte = cv2.warpAffine(reg, M, (W, Hh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    fonte *= _sombra(al, s, BT.SOMBRAS["movel"])[..., None]
    k = _pena_ret(jan, s, o, q["zona"], q["lados"], 0.8) * (1 - al)
    out = reg * (1 - k[..., None]) + fonte * k[..., None]
    return _por(img, jan, out)


# ----------------------------------------------------------------------------------------------------------------------
# 4. A ponta da bancada de trás da gourmet, junto à geladeira (item 110 e R19-d): a faixa clara com o fio de perfil e os
#    2 pedacinhos prateados (1507 a 1516,8 x 931 a 975,6) vira a própria bancada (a pedra, o contorno de baixo e a
#    beira junto à parede, linha a linha, da bancada logo à esquerda), até a sombra escura junto à geladeira, que fica
BANCADA = dict(zona=(1503.0, 931.0, 1516.8, 975.6), lados="l", d=(-7.8, 0.0))


def bancada_gourmet(img, s=1.0, o=(0.0, 0.0), q=BANCADA):
    return U._copiar(img, s, o, q["zona"], q["d"], lados=q["lados"], pena=0.5)


# ----------------------------------------------------------------------------------------------------------------------
# 5. Os anéis claros em volta das mesinhas redondas de nogueira (item 115 e R23-d): ao pousar cada mesinha, um aro de
#    2,6 a 3 unidades em volta foi inpintado (liso, sem a trama do tapete nem o veio do travertino). O aro recebe o que
#    está logo fora dele, espelhado na beira de fora (o tapete continua com as manchas e a trama dele; o travertino com o
#    veio), sem tirar de nenhuma peça (sofás, poltronas, outras mesas) nem atravessar a beira do tapete; a beira da
#    mesa fica nítida e a sombra curta dela (a de `correcoes_terreo_casac_1711._tampo`) volta por cima
def _disco(rho, r, s):
    return np.clip((r - rho) * s + 0.5, 0, 1).astype(np.float32)


def _anel(img, s, o, cx, cy, r, w, objetos=None, regiao=None, fonte=None, sombra=None):
    """O aro (r a r + w) em volta da mesa (cx, cy, r), sem as peças (`objetos`): dentro da `regiao` (o tapete manchado),
    o que está fora do aro espelhado na beira de fora (no raio, ou um pouco de lado se ali houver peça); fora dela (ou em
    tudo, se não houver região), a trama de `fonte` por quilting, na luz do piso em volta do aro."""
    sombra = CC.SEIXOS["sombra"] if sombra is None else sombra
    m = r + 2 * w + 8
    jan, reg = _reg(img, s, o, (cx - m, cy - m, cx + m, cy + m), folga=2)
    X0, Y0, X1, Y1 = jan
    Hh, W = reg.shape[:2]
    xs, ys = V.coords(jan, s, o)
    X, Y = np.meshgrid(xs, ys)
    rho = np.hypot(X - cx, Y - cy)
    th = np.arctan2(Y - cy, X - cx)
    R2 = r + w
    obj = np.zeros((Hh, W), np.float32)
    if objetos is not None:                     # as peças (a madeira achada pela cor, fora a desta mesa)
        duro, cor = objetos(reg, jan)
        obj = np.maximum(duro, cor * (rho > R2 + 2.0))
    k_ = max(1, int(round(0.7 * s)))
    obj = cv2.dilate((obj > 0.25).astype(np.uint8), np.ones((2 * k_ + 1,) * 2, np.uint8)) > 0
    lab = regiao(jan) if regiao is not None else np.zeros((Hh, W), bool)
    alvo = (rho > r - 1.0) & (rho < R2 + 0.8) & ~obj
    # a sombra da mesa (o mesmo desenho de `_tampo`): tirada do que se copia, posta no aro
    a = _disco(rho, r, s)
    M = np.float32([[1, 0, -1.0 * s], [0, 1, 1.3 * s]])
    sb = cv2.GaussianBlur(cv2.warpAffine(a, M, (W, Hh)), (0, 0), 1.1 * s) * (1 - a)
    f = (1 - sombra * sb).astype(np.float32)
    novo = np.zeros_like(reg)
    tem = np.zeros((Hh, W), bool)
    if regiao is not None:                      # no tapete manchado: o espelho no raio
        mx = np.full((Hh, W), -1.0, np.float32)
        my = np.full((Hh, W), -1.0, np.float32)
        livre = alvo & lab
        rr = np.maximum(2 * R2 - rho + 0.4, R2 + 0.4)
        for dth in (0.0, 0.3, -0.3, 0.6, -0.6, 0.9, -0.9, 1.2, -1.2):
            u = ((cx + rr * np.cos(th + dth) - o[0]) * s - X0 - 0.5).astype(np.float32)
            v = ((cy + rr * np.sin(th + dth) - o[1]) * s - Y0 - 0.5).astype(np.float32)
            ui, vi = np.clip(np.round(u).astype(int), 0, W - 1), np.clip(np.round(v).astype(int), 0, Hh - 1)
            ok = livre & (u >= 0) & (u <= W - 1) & (v >= 0) & (v <= Hh - 1) & ~obj[vi, ui] & lab[vi, ui]
            mx[ok], my[ok] = u[ok], v[ok]
            livre &= ~ok
        t_ = mx >= 0
        fonte_e = cv2.remap(reg, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        f_src = cv2.remap(f, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        novo[t_] = (fonte_e / np.maximum(f_src, 0.3)[..., None])[t_]
        tem |= t_
    if fonte is not None:                       # a trama (quilting) na luz do piso em volta
        zona = alvo & ~lab
        TT = G._quilt(img, s, o, fonte, Hh, W, semente=2711)
        ok = (rho > R2 + 0.8) & (rho < R2 + 6.0) & ~obj & ~lab
        luz = _luz(reg / f[..., None], TT, ok, s, sig=3.0, tol=0.08)
        novo[zona] = (TT * luz[..., None])[zona]
        tem |= zona
    novo *= f[..., None]
    # a beira da mesa nítida: a madeira da borda (logo dentro) sobre o aro novo
    rb = r - 0.35
    u = ((cx + rb * np.cos(th) - o[0]) * s - X0 - 0.5).astype(np.float32)
    v = ((cy + rb * np.sin(th) - o[1]) * s - Y0 - 0.5).astype(np.float32)
    madeira = cv2.remap(reg, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    novo = madeira * a[..., None] + novo * (1 - a[..., None])
    k = np.clip((R2 + 0.8 - rho) / 0.8, 0, 1) * tem * (rho > r - 0.5 / s - 0.05)
    k = cv2.GaussianBlur(k.astype(np.float32), (0, 0), 0.35 * s) * tem
    out = reg * (1 - k[..., None]) + novo * k[..., None]
    return _por(img, jan, out)


def _madeira_cor(reg):
    b, g, r_ = reg[..., 0], reg[..., 1], reg[..., 2]
    return ((reg.mean(2) < 135) & (r_ > g + 8) & (g > b) & (r_ - b > 40)).astype(np.float32)


def _obj_tv(reg, jan, s, o):
    """As peças em volta das mesinhas da sala TV: o sofá (o encosto e o braço) e a poltrona bouclé; as madeiras."""
    sofa = np.clip(V.cob([V.ret(*r) for r in MESAS_TV["sofa"]], jan, s, o), 0, 1)
    q = TC.POLTRONA_TV
    P = BT.ler_png(q["png"]) if (BT.BIB / f"{q['png']}.png").exists() else B1.ler_png(q["png"])
    h, w = P.shape[:2]
    pol = I._alfa_peca(P, jan, s, o, q["centro"][0], q["centro"][1], q["alto"] * w / h, q["alto"], q["giro"],
                       reg.shape[:2])
    return np.maximum(sofa, np.clip(pol, 0, 1)), _madeira_cor(reg)


def _obj_estar(reg, jan, s, o):
    return I._pecas_estar(reg, jan, s, o, I.MANCHADO)


# as mesinhas laterais da sala TV (`terreo_casac_2611c.MESAS_TV`, aro de 2,6): a do tapete (a trama do tapete) e a do
# travertino; o encosto e o braço do sofá ficam
MESAS_TV = dict(mesas=[((1506.5, 844.7, 8.95), (1445.0, 805.0, 1485.0, 840.0)),
                       ((1600.9, 805.8, 8.95), (1565.0, 740.0, 1615.0, 790.0))], anel=3.2,
                sofa=[(1319.5, 845.0, 1515.3, 905.0), (1515.3, 848.9, 1543.0, 905.0)])
# as 3 mesinhas redondas do estar (`correcoes_terreo_casac_1711.REDONDAS`, aro de 3): no tapete manchado e, a de cima,
# em parte no travertino
MESAS_ESTAR = dict(mesas=list(CC.REDONDAS["circulos"]), anel=3.6, fonte=(2275.0, 1298.0, 2330.0, 1328.0))


def aneis_tv(img, s=1.0, o=(0.0, 0.0), q=MESAS_TV):
    for (cx, cy, r), fonte in q["mesas"]:
        img = _anel(img, s, o, cx, cy, r, q["anel"], objetos=lambda reg, jan: _obj_tv(reg, jan, s, o), fonte=fonte)
    return img


def aneis_estar(img, s=1.0, o=(0.0, 0.0), q=MESAS_ESTAR):
    poli = I._poligono(I.MANCHADO["pdf"])
    for cx, cy, r in q["mesas"]:
        img = _anel(img, s, o, cx, cy, r, q["anel"], objetos=lambda reg, jan: _obj_estar(reg, jan, s, o),
                    regiao=lambda jan: _poli_cob(poli, jan, s, o) > 0.5, fonte=q["fonte"])
    return img


# ----------------------------------------------------------------------------------------------------------------------
# 6. As poltronas de linho greige do estar da direita (item 119 e R23-b): a sombra delas fora pousada só no piso refeito
#    em 26/11 (`terreo_casac_2611h.poltronas`), cortada reta na beira dele: à esquerda de cada poltrona ficava um bloco
#    cinza de bordas retas (2152 a 2163 x 1318 a 1348 e 2218 a 2223 x 1318 a 1340). O travertino à esquerda delas (até
#    11 unidades, fora do tapete) é refeito (quilting do piso limpo ao lado, na luz em volta) e a sombra curta das
#    poltronas (`BT.SOMBRAS["movel"]`, a mesma) volta inteira, macia; a beira das poltronas de novo, nítida
POLTRONAS_G = dict(caixas=[(2146.0, 1308.0, 2166.0, 1356.0), (2209.6, 1308.0, 2228.6, 1356.0)], dist=(8.5, 11.0),
                   fonte=(2108.0, 1296.0, 2150.0, 1322.0))


def poltronas_sombra(img, s=1.0, o=(0.0, 0.0), q=POLTRONAS_G):
    xs0 = min(c[0] for c in q["caixas"]) - 6
    xs1 = max(c[2] for c in q["caixas"]) + 6
    ys0 = min(c[1] for c in q["caixas"]) - 6
    ys1 = max(c[3] for c in q["caixas"]) + 6
    jan, reg = _reg(img, s, o, (xs0, ys0, xs1, ys1), folga=2)
    X0, Y0 = jan[0], jan[1]
    Hh, W = reg.shape[:2]
    P = BT.ler_png(H.POLTRONAS["png"])
    al = np.zeros((Hh, W), np.float32)
    cor = np.zeros((Hh, W, 3), np.float32)
    for x0, y0, x1, y1 in H.POLTRONAS["caixas"]:
        hh = y1 - y0
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        wt = hh * P.shape[1] / P.shape[0]
        a = np.clip(I._alfa_peca(P, jan, s, o, cx, cy, wt, hh, 0.0, (Hh, W)), 0, 1)
        c = BT.pousar(np.zeros((Hh, W, 3), np.float32), P, (cx - o[0]) * s - X0, (cy - o[1]) * s - Y0, wt * s, hh * s,
                      0.0, [], PX_M * s)
        cor = cor * (1 - a[..., None]) + c
        al = np.maximum(al, a)
    dentro = (al > 0.97) & (reg.mean(2) > 150) & (cor.mean(2) > 130)
    ganho = np.median(reg[dentro], axis=0) / np.maximum(np.median(cor[dentro], axis=0), 1.0)
    cor = cor * ganho[None, None, :]
    At = _poli_cob(I._poligono(I.MANCHADO["pdf"]), jan, s, o)
    d = cv2.distanceTransform((al < 0.5).astype(np.uint8), cv2.DIST_L2, 5) / s
    d0, d1 = q["dist"]
    caixa = np.zeros((Hh, W), np.float32)
    for c in q["caixas"]:
        caixa = np.maximum(caixa, _pena_ret(jan, s, o, c, "ltb", 1.2))
    zona = np.clip((d1 - d) / (d1 - d0), 0, 1) * caixa * (1 - At)
    TT = G._quilt(img, s, o, q["fonte"], Hh, W, semente=1119)
    ok = (d > d1) & (d < d1 + 5) & (At < 0.01)
    trav = TT * _luz(reg, TT, ok, s, sig=3.0)[..., None]
    trav *= _sombra(al, s, BT.SOMBRAS["movel"])[..., None]
    novo = trav * (1 - al[..., None]) + cor
    k = zona * (al < 0.995)
    out = reg * (1 - k[..., None]) + novo * k[..., None]
    return _por(img, jan, out)


# ----------------------------------------------------------------------------------------------------------------------
# 9. O X da área de serviço descoberta (R8: "tracejados cinza claro e finos"; "FAÇA APENAS UM DE UMA DIAGONAL A OUTRA"):
#    os traços brancos grossos e o rastro escuro borrado ao longo deles saem (o piso ao lado, na mesma linha, ou na mesma
#    coluna junto às paredes de lado); no lugar, um X só, de canto a canto do piso, tracejado fino em cinza claro, só
#    sobre o piso (fora do rótulo, das janelas e das paredes)
SERV_X = dict(sala=(2475.0, 67.2, 2705.4, 244.8), velhas=[((2474.0, 65.76), (2706.0, 244.27)),
                                                          ((2474.0, 243.85), (2706.0, 65.52))], meia=6.4,
              rotulo=(2555.0, 155.0, 2631.0, 201.0), janelas=(2473.8, 101.7, 2706.0, 105.6),
              pecas=[(2473.8, 113.2, 2521.4, 117.3), (2658.0, 113.4, 2706.0, 117.3), (2519.0, 107.3, 2522.4, 110.8),
                     (2656.5, 107.6, 2660.8, 111.6)], friso=(100.15, 101.75),
              faixa_janela=(99.4, 112.4), desl=(6.0, 8.0, 10.0, 12.0, 14.0),
              fontes=((2535.0, 70.0, 2610.0, 96.0), (2560.0, 214.0, 2610.0, 240.0)), y_fonte=150.0,
              cor=(200.0, 200.0, 200.0), larg=0.6, traco=6.0, vao=4.0)


def _dist_reta(X, Y, p0, p1):
    p0, p1 = np.float64(p0), np.float64(p1)
    d = (p1 - p0) / np.hypot(*(p1 - p0))
    return (X - p0[0]) * (-d[1]) + (Y - p0[1]) * d[0]


def x_servico(img, s=1.0, o=(0.0, 0.0), q=SERV_X):
    x0, y0, x1, y1 = q["sala"]
    jan, reg = _reg(img, s, o, (x0 - 3, y0 - 3, x1 + 3, y1 + 3), folga=2)
    X0, Y0 = jan[0], jan[1]
    Hh, W = reg.shape[:2]
    xs, ys = V.coords(jan, s, o)
    X, Y = np.meshgrid(xs, ys)

    def fora(Xa, Ya, folga=0.0, parede=0.0):
        """Os pontos que não se mexem nem servem de fonte: além da beira do piso, as janelas, o rótulo e as peças."""
        f = (Xa < x0 + parede) | (Xa > x1 - parede) | (Ya < y0 + parede) | (Ya > y1 - parede)
        for a, b, c, d in [q["janelas"], q["rotulo"]] + list(q["pecas"]):
            f |= (Xa > a - folga) & (Xa < c + folga) & (Ya > b - folga) & (Ya < d + folga)
        return f

    def dist(Xa, Ya):
        return np.min([np.abs(_dist_reta(Xa, Ya, p0, p1)) for p0, p1 in q["velhas"]], axis=0)

    dmin = dist(X, Y)
    L = reg.mean(2)
    fj0, fj1 = q["faixa_janela"]
    nj = (Y > fj0) & (Y < fj1)
    # 1. a faixa dos traços velhos (o traço e o rastro escuro dos dois lados): a trama do piso (quilting) na luz do
    #    piso em volta (até a beira das paredes, com a sombra delas)
    alvo = (dmin < q["meia"]) & ~fora(X, Y) & ~nj
    T1 = G._quilt(img, s, o, q["fontes"][0], Hh, W, semente=8)
    T2 = G._quilt(img, s, o, q["fontes"][1], Hh, W, semente=9)
    wy = np.clip((Y - q["y_fonte"]) / 8.0 + 0.5, 0, 1)[..., None]
    TT = T1 * (1 - wy) + T2 * wy
    ok = (dmin > q["meia"] + 0.3) & (dmin < q["meia"] + 6.0) & ~fora(X, Y, 0.4) & ~nj & (L < 175) & (L > 50)
    novo = TT * _luz(reg, TT, ok, s, sig=2.0, tol=0.12)[..., None]
    a, b, c, d = q["rotulo"]
    dr = np.maximum(np.maximum(a - X, X - c), np.maximum(b - Y, Y - d))
    dj = np.maximum(fj0 - Y, Y - fj1)               # a beira da faixa das janelas, macia
    k = np.clip((q["meia"] - dmin) / 1.0, 0, 1) * alvo * np.clip(dr / 1.2, 0, 1) * np.clip(dj / 1.5, 0, 1)
    reg = reg * (1 - k[..., None]) + novo * k[..., None]
    # 2. o que sobra dos traços velhos claros junto às janelas (no piso de cima e na sombra de baixo; no friso claro
    #    da janela o traço claro não aparece): o piso da mesma linha, ao lado; na beira das paredes (os cantos), o que
    #    está em volta (inpintado)
    L = reg.mean(2)
    jl = (Y > q["janelas"][1]) & (Y < q["janelas"][3])
    fr = (Y > q["friso"][0]) & (Y < q["friso"][1])
    sombra_j = (Y > q["janelas"][3]) & (Y < fj1 + 1.5)
    claro = (dmin < 2.6) & (L > np.where(sombra_j, 112, 140)) & ((reg[..., 2] - reg[..., 0]) < 45)
    claro &= ~fora(X, Y, 0.0, -1.4)
    e_ = max(1, int(round(0.5 * s)))
    claro = cv2.dilate(claro.astype(np.uint8), np.ones((2 * e_ + 1,) * 2, np.uint8)) > 0
    junto_j = claro & (nj | sombra_j) & ~jl & ~fr & ~fora(X, Y)
    mx = np.full((Hh, W), -1.0, np.float32)
    my = np.full((Hh, W), -1.0, np.float32)
    livre = junto_j.copy()
    for dd in (3.5, 5.0, 7.0, 9.0):
        for sg in (1.0, -1.0):
            Xs = X + sg * dd
            u = ((Xs - o[0]) * s - X0 - 0.5).astype(np.float32)
            ui = np.clip(np.round(u).astype(int), 0, W - 1)
            Ls = L[np.arange(Hh)[:, None], ui]
            ok = livre & ~claro[np.arange(Hh)[:, None], ui] & (Ls < 150) & (Ls > 45) & ~fora(Xs, Y, 0.3)
            mx[ok], my[ok] = u[ok], ((Y[ok] - o[1]) * s - Y0 - 0.5)
            livre &= ~ok
    tem = mx >= 0
    lado = cv2.remap(reg, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    reg[tem] = lado[tem]
    canto = (claro & fora(X, Y, 0.0, 0.0) & ~jl).astype(np.uint8)
    if canto.any():
        u8 = np.clip(np.round(reg), 0, 255).astype(np.uint8)
        reg = cv2.inpaint(u8, canto, max(3, int(round(1.2 * s))), cv2.INPAINT_TELEA).astype(np.float32)
    # o X novo, de canto a canto, só sobre o piso (o marrom), longe das peças, das letras e das paredes
    b, r_ = reg[..., 0], reg[..., 2]
    L = reg.mean(2)
    piso = ((r_ - b > 18) & (L > 60) & (L < 190)).astype(np.uint8)
    e = max(1, int(round(0.6 * s)))
    piso = cv2.erode(piso, np.ones((2 * e + 1,) * 2, np.uint8)).astype(np.float32) * ~fora(X, Y, 2.0)
    polys = []
    for p0, p1 in (((x0, y0), (x1, y1)), ((x1, y0), (x0, y1))):
        p0, p1 = np.float64(p0), np.float64(p1)
        comp = np.hypot(*(p1 - p0))
        d = (p1 - p0) / comp
        per = q["traco"] + q["vao"]
        t0 = (comp / 2 - q["traco"] / 2) % per - per          # um traço centrado no meio do X
        while t0 < comp:
            a_, b_ = max(t0, 0.0), min(t0 + q["traco"], comp)
            if b_ > a_:
                polys.append(V.seg(tuple(p0 + d * a_), tuple(p0 + d * b_), q["larg"]))
            t0 += per
    a = np.clip(V.cob(polys, jan, s, o), 0, 1) * piso
    reg = reg * (1 - a[..., None]) + np.float32(q["cor"]) * a[..., None]
    return _por(img, jan, reg)


# ----------------------------------------------------------------------------------------------------------------------
# 10. A porta de correr entre a cozinha e a área de serviço (R1: "portas quina a quina, sem flutuar, sem batente"): a
#     folha (a do PDF, 2473,7 a 2476,1 x 348 a 419,6, no perfil claro com o contorno preto fino) fica; saem os batentes
#     (o braço em "T" sobre a ponta da parede de baixo e a barra clara na ponta da parede de cima, com a aba para o
#     serviço), o toco cinza claro da parede de baixo e os bits prateados no pé da folha: as pontas das paredes no
#     cinza delas (o perfil transversal da própria parede), retas, e o piso ao lado
PORTA_SERV = dict(paredes=[((2463.6, 370.34, 2473.14, 442.0), (452.0, 490.0), ""),
                           ((2463.6, 291.0, 2474.9, 298.69), (266.0, 288.0), "t")],
                  copias=[((2461.4, 366.4, 2473.14, 370.34), (0.0, -6.5), "lt"),
                          ((2473.2, 419.9, 2481.4, 427.4), (0.0, 8.5), "rb"),
                          ((2474.9, 293.0, 2481.6, 298.9), (0.0, -6.0), "rt"),
                          ((2462.8, 298.69, 2481.6, 302.2), (0.0, 5.5), "lrb")],
                  contorno=(2473.12, 367.4, 2473.66, 370.8))


def porta_servico(img, s=1.0, o=(0.0, 0.0), q=PORTA_SERV):
    for r, d, lados in q["copias"]:
        img = U._copiar(img, s, o, r, d, lados=lados, pena=0.6)
    for alvo, amostra, lados in q["paredes"]:
        img = _perfil_v(img, s, o, alvo, amostra, lados, pena=1.5)
    # o contorno preto da folha, inteiro junto à ponta da parede (onde o braço do "T" encostava)
    jan, reg = _reg(img, s, o, q["contorno"], folga=1)
    a = V.cob([V.ret(*q["contorno"])], jan, s, o)[..., None]
    reg = reg * (1 - a) + np.float32(JE.PERFIL) * a
    return _por(img, jan, reg)


# ----------------------------------------------------------------------------------------------------------------------
# 11. A cama do quarto de serviço (item 105 e R23-f): um calombo branco saía fora do contorno da cama, na beira de cima
#     (2580 a 2591 x 602,3 a 604,7): os px claros dele, acima da beira reta da cama, recebem o piso marrom de cada
#     linha (o de um lado ao outro do calombo, com a sombra rente da cama)
CAMA_SERV = dict(zona=(2579.0, 601.4, 2592.0, 604.62))


def cama_servico(img, s=1.0, o=(0.0, 0.0), q=CAMA_SERV):
    x0, y0, x1, y1 = q["zona"]
    jan, reg = _reg(img, s, o, (x0 - 4, y0 - 4, x1 + 4, y1 + 2), folga=2)
    xs, ys = V.coords(jan, s, o)
    X, Y = np.meshgrid(xs, ys)
    dentro = (X > x0) & (X < x1) & (Y > y0) & (Y < y1)
    m = (dentro & (reg.mean(2) > 152)).astype(np.uint8)
    e_ = max(1, int(round(0.4 * s)))
    m = (cv2.dilate(m, np.ones((2 * e_ + 1,) * 2, np.uint8)) & dentro.astype(np.uint8)) > 0
    out = reg.copy()
    for i in np.nonzero(m.any(1))[0]:
        js = np.nonzero(m[i])[0]
        a, b = max(js.min() - 1, 0), min(js.max() + 1, reg.shape[1] - 1)
        ca, cb = reg[i, max(a - 2, 0):a + 1].mean(0), reg[i, b:b + 3].mean(0)
        w = ((np.arange(a, b + 1) - a) / max(b - a, 1))[:, None]
        out[i, a:b + 1] = ca * (1 - w) + cb * w
    k = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.25 * s)[..., None]
    return _por(img, jan, reg * (1 - k) + out * k)


def _perfil_v(img, s, o, alvo, amostra_y, lados="", pena=1.0):
    """O trecho `alvo` (x0, y0, x1, y1) de uma parede em pé recebe, linha a linha, o perfil transversal mediano das
    linhas `amostra_y` (ya0, ya1) da mesma parede: o mesmo cinza e a mesma beira macia nas faces (emenda suave nos
    `lados` pedidos)."""
    x0, y0, x1, y1 = alvo
    jan, reg = _reg(img, s, o, alvo, folga=1)
    ja, ra = _reg(img, s, o, (x0, amostra_y[0], x1, amostra_y[1]), folga=1)
    perfil = np.median(ra, axis=0)
    a = (_pena_ret(jan, s, o, alvo, lados, pena) if lados else V.cob([V.ret(*alvo)], jan, s, o))[..., None]
    reg = reg * (1 - a) + perfil[None] * a
    return _por(img, jan, reg)


# ----------------------------------------------------------------------------------------------------------------------
# 2. O vão de baixo entre a sala de almoço e a garagem (item 100), no padrão das janelas da casa (`terreo_casac_2611e`:
#    a do JARDIM 1 e as da fachada): a soleira no travertino escuro de face a face, o vidro no meio da espessura, o
#    contorno preto fino e o montante no meio; o fio cinza solto no piso, junto à soleira, sai (o piso ao lado)
ALMOCO = dict(vao=(2702.9, 807.3, 2712.2, 918.0), vidro=(2706.75, 2708.35),
              fio=((2701.7, 860.0, 2702.95, 918.0), (-2.2, 0.0), "lt"))


def vao_almoco(img, s=1.0, o=(0.0, 0.0), q=ALMOCO):
    r, d, lados = q["fio"]
    img = U._copiar(img, s, o, r, d, lados=lados, pena=0.8)
    x0, y0, x1, y1 = q["vao"]
    va, vb = q["vidro"]
    return JE._janela(img, s, o, q["vao"], (va, y0, vb, y1), (y0 + y1) / 2, horizontal=False)


# ----------------------------------------------------------------------------------------------------------------------
# 8. A parede leste da gourmet (R4 e R19-b): o vão (984 a 1075) no padrão das janelas (sem o "U" grosso, o miolo branco
#    e os perfis prateados); os pedaços de perfil dentro dos tocos de parede voltam ao cinza da parede (o perfil
#    transversal dela); as pontas que saíam para a bancada e para o piso de fora saem; a faixa clara e o fio escuro ao
#    longo da face de fora (x 1644,7 a 1647,3, de 913 a 1202) voltam a ser o travertino ao lado
GOURMET = dict(vao=(1628.4, 984.4, 1644.5, 1075.0), vidro=(1635.65, 1637.25),
               tocos=[((1628.5, 975.5, 1644.7, 984.6), (935.0, 968.0)),
                      ((1628.5, 1074.8, 1644.7, 1084.0), (1095.0, 1130.0))],
               copias=[((1644.7, 981.4, 1651.0, 987.0), (6.0, 0.0), "rtb"),
                       ((1644.7, 1072.4, 1651.0, 1078.0), (6.0, 0.0), "rtb"),
                       ((1644.7, 911.0, 1648.8, 1202.5), (4.4, 0.0), "rtb"),
                       ((1623.4, 977.8, 1628.6, 989.4), (-5.0, 0.0), "ltb"),
                       ((1623.4, 1068.6, 1628.6, 1084.6), (-5.0, 0.0), "ltb")])


def gourmet_leste(img, s=1.0, o=(0.0, 0.0), q=GOURMET):
    for r, d, lados in q["copias"]:
        img = U._copiar(img, s, o, r, d, lados=lados, pena=0.8)
    for alvo, amostra in q["tocos"]:
        img = _perfil_v(img, s, o, alvo, amostra)
    x0, y0, x1, y1 = q["vao"]
    va, vb = q["vidro"]
    return JE._janela(img, s, o, q["vao"], (va, y0, vb, y1), (y0 + y1) / 2, horizontal=False)


# ----------------------------------------------------------------------------------------------------------------------
# 7. As pontas do pano de vidro entre a varanda gourmet e o estar (item 121): os pedaços claros e prateados de perfil
#    dentro dos tocos de parede (em cima 1631 a 1641 x 1191 a 1199, embaixo 1630 a 1642 x 1619 a 1625) e as pontinhas
#    que saíam para o piso voltam ao cinza da parede (o perfil transversal dela) e ao travertino; as folhas encostam
#    na parede, quina a quina
PANO = dict(tocos=[((1628.0, 1188.0, 1644.9, 1200.0), (1181.0, 1187.5)),
                   ((1628.0, 1617.8, 1644.9, 1627.5), (1628.5, 1639.0))],
            copias=[((1625.8, 1196.8, 1628.4, 1203.6), (-4.0, 0.0), "ltb"),
                    ((1625.8, 1616.6, 1628.4, 1622.6), (-4.0, 0.0), "ltb"),
                    ((1644.3, 1616.6, 1647.6, 1622.6), (4.0, 0.0), "rtb")])


def pano_vidro(img, s=1.0, o=(0.0, 0.0), q=PANO):
    for r, d, lados in q["copias"]:
        img = U._copiar(img, s, o, r, d, lados=lados, pena=0.8)
    for alvo, amostra in q["tocos"]:
        img = _perfil_v(img, s, o, alvo, amostra)
    return img


# o retângulo de registro de cada correção no 12K (a janela que se mexe pode ser maior)
ITENS = {"sofa_curvo": (2150.0, 1430.0, 2400.0, 1625.0), "vao_almoco": (2620.0, 650.0, 2780.0, 960.0),
         "gourmet_leste": (1560.0, 900.0, 1700.0, 1215.0), "pano_vidro": (1600.0, 1170.0, 1680.0, 1650.0), "tapete_sofa2": (1940.0, 1360.0, 2060.0, 1560.0),
         "bancada_gourmet": (1450.0, 900.0, 1640.0, 1060.0), "aneis_tv": (1240.0, 695.0, 1620.0, 905.0),
         "aneis_estar": (2090.0, 1320.0, 2385.0, 1595.0), "poltronas_sombra": (2140.0, 1295.0, 2300.0, 1380.0),
         "x_servico": (2440.0, 70.0, 2730.0, 270.0), "porta_servico": (2400.0, 250.0, 2540.0, 500.0),
         "cama_servico": (2500.0, 540.0, 2680.0, 700.0)}
JANELA = {"sofa_curvo": (2140.0, 1528.0, 2318.0, 1619.0), "x_servico": (2465.0, 58.0, 2715.0, 256.0)}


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
