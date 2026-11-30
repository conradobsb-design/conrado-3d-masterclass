"""Casa C Térreo, 27/11 (9): os PARCIAIS da conferência dos itens 86 a 127 e das regras gerais (R) no 12K B.

A conferência (`conf_ct/resultado_086-127.md`) achou estes restos; cada função abaixo é um deles:

- **sofa_curvo** (itens 99-7 e 120, R23-c, "corrigir borda do sofá"): sob o sofá curvo do estar da direita havia uma
  sombra cinza de borda serrilhada (2165 a 2280 x 1575 a 1600) e um véu claro entre o tapete e a ponta do sofá. O piso
  em volta do sofá (até 8 unidades da beira) é refeito: fora do tapete, o travertino (a trama do próprio piso, por
  quilting, na luz do piso em volta); dentro do tapete, o próprio tapete ao lado. Por cima, a sombra curta e macia das
  peças (`BT.SOMBRAS["movel"]`, a mesma dos outros sofás) e a beira do sofá de novo, nítida (o PNG na mesma pose).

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


def _perfil_v(img, s, o, alvo, amostra_y):
    """O trecho `alvo` (x0, y0, x1, y1) de uma parede em pé recebe, linha a linha, o perfil transversal mediano das
    linhas `amostra_y` (ya0, ya1) da mesma parede: o mesmo cinza e a mesma beira macia nas faces."""
    x0, y0, x1, y1 = alvo
    jan, reg = _reg(img, s, o, alvo, folga=1)
    ja, ra = _reg(img, s, o, (x0, amostra_y[0], x1, amostra_y[1]), folga=1)
    perfil = np.median(ra, axis=0)
    a = V.cob([V.ret(*alvo)], jan, s, o)[..., None]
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
         "bancada_gourmet": (1450.0, 900.0, 1640.0, 1060.0)}
JANELA = {"sofa_curvo": (2140.0, 1528.0, 2318.0, 1619.0)}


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
