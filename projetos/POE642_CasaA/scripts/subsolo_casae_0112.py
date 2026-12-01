"""Casa E Subsolo, 01/12: a conferência dos pedidos e das regras no 12K B (lista mestra e Miro), item a item.

Corrige nas imagens finais (a final, a prancha e os 12K A e B) o que a conferência achou ainda errado ou com sobras:

- **chuveiros** (pedidos de 18/11 11:59 e 12:43: "MELHORE A REPRESENTAÇÃO DO CHUVEIRO E SEU ENTORNO NO PISO"; "Você não
  corrigiu o chuveiro que fica ali ao lado da sauna"): a cabeça quadrada da ducha e a do vestiário estavam vazadas (o
  travertino novo de 25/11 entrou no miolo claro delas) e o nicho do registro da ducha, sujo. O entorno é refeito com o
  travertino do box e o chuveiro da biblioteca volta inteiro: o braço cromado até a parede, a canopla e a cabeça.
- **bacia_vestiario** (regra das peças da biblioteca): a bacia Carrara do vestiário estava semitransparente e falhada (o
  mesmo travertino de 25/11): o piso em volta é limpo e a bacia da biblioteca volta inteira, a caixa contra a parede.
- **sauna** (18/11: "a borda da piscina é em travertino, igual ao restante do material da sauna", "piso contínuo até a
  piscina, sem marcação de borda", "o tom dos bancos deve ser preservado"): a faixa lisa e mais clara entre a água e o
  travertino da sauna vira o travertino dela, e o alto do banco de cima, com manchas e escorridos, recebe o banco.
- **piscina**: a borda de cima sem o remendo escuro e os tracinhos; o vidro piscina-academia um só, claro e com o fio
  fino (18/11: "remova os traços pretos para deixar limpo"; a passada das esquadrias de 19/11 tinha desenhado ao lado
  uma faixa com contorno preto); a água sem o remendo borrado com manchas turquesa; o pé do tanque sem o ressalto; a
  faixa de pastilha sob a parede da academia com a grade na direção certa (no 12K, riscos esticados).
- **sol_*** (regra das soleiras: espessura da parede, travertino um tom mais escuro, não Bege Bahia): as soleiras do
  depósito, do WC DCE 2, das duas casas de máquinas, do DCE, da sauna e do vestiário, de face a face da parede e de
  ponta a ponta do vão, na pedra das Casas A, C e D (`soleiras_casad_3011.soleira`).
- **restos_*** (as observações da conferência): halos, filetes e linhas técnicas na face da parede do vestiário, no
  vinílico da academia, junto às portas das casas de máquinas e na fresta branca junto ao batente de uma porta de correr, cada um com o piso
  ou a parede de logo ao lado.

Fica como está (para confirmar com o usuário): o elevador da Casa E (sem o X e os corrimãos da cabine das Casas A e D).

Final, prancha e 12K A e B (pelo registro local de cada item).

  python3 subsolo_casae_0112.py [itens]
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
import um_pav_casaa_2511d as DD                  # noqa: E402
import subsolo_casad_3011 as SC                  # noqa: E402
import biblioteca_terreo_casaa_1211 as BT        # noqa: E402

PLANTA = "E_Subsolo"
DZ = json.loads((EP.PROJ / "POE642_Book/checklist/dados/doze_k.json").read_text())[PLANTA]
BIB = EP.PROJ / "POE642_CasaE" / "biblioteca-objetos" / "01-subsolo"
PX_M = 59.70590031258779                          # px por metro na final (FE.QuadroE("Subsolo").px_m)


def _k(s):
    return 0 if s < 2.0 else 1


def _png(caminho):
    P = cv2.imread(str(caminho), cv2.IMREAD_UNCHANGED).astype(np.float32)
    ys, xs = np.nonzero(P[..., 3] > 0)
    return np.ascontiguousarray(P[ys.min():ys.max() + 1, xs.min():xs.max() + 1])


def _pousar(img, s, o, P, r, ang, sombra, troca=False):
    """A peça P (BGRA) no retângulo r (unidades da planta), girada `ang` graus, com a sombra de `BT.SOMBRAS`."""
    x0, y0, x1, y1 = r
    jan, reg = SC._reg(img, s, o, (x0 - 3, y0 - 3, x1 + 3, y1 + 3), folga=2)
    X0, Y0 = jan[0], jan[1]
    cx = ((x0 + x1) / 2 - o[0]) * s - X0 - 0.5
    cy = ((y0 + y1) / 2 - o[1]) * s - Y0 - 0.5
    wt, ht = ((y1 - y0), (x1 - x0)) if troca else ((x1 - x0), (y1 - y0))
    reg = BT.pousar(reg, P, cx, cy, wt * s, ht * s, ang, BT.SOMBRAS[sombra] if sombra else [], PX_M * s)
    return SC._por(img, jan, reg)


def _contorno(img, s, o, r, larg, cor):
    x0, y0, x1, y1 = r
    e = larg / 2
    return SC._pinta(img, s, o, [(x0 - e, y0 - e, x0 + e, y1 + e), (x1 - e, y0 - e, x1 + e, y1 + e),
                                 (x0 + e, y0 - e, x1 - e, y0 + e), (x0 + e, y1 - e, x1 - e, y1 + e)], cor)


def _copia_tom(img, s, o, r, d, tom, lados="", pena=0.5):
    """Como `SC._copia`, com a fonte num tom (multiplicada por `tom`)."""
    jan, reg = SC._reg(img, s, o, r, folga=2)
    a = SC.G._pena(jan, s, o, r, lados, pena) if lados else SC.V.cob([SC.V.ret(*r)], jan, s, o)
    return SC._por(img, jan, reg * (1 - a[..., None]) + SC._fonte(img, jan, s, d) * tom * a[..., None])


# ----------------------------------------------------------------------------------------------------------------------
# Os chuveiros (o desenho de `pedidos_subsolo_casae_1811.chuveiro`, que valia na final de 18/11): a cabeça quadrada da
# biblioteca no quadrado do PDF, o braço cromado até a parede e a canopla. Antes, o entorno: o travertino do box (a
# faixa de travertino limpo ao lado, deslocada), e o nicho do registro da ducha no travertino um tom abaixo.
CROMO = {"cromo": (206, 208, 211), "brilho": (238, 239, 241), "borda": (118, 121, 126),
         "png": BIB / "sauna/chuveiro-quadrado.png"}
CHUVEIROS = dict(
    ducha=dict(cab=(1212.9, 880.9, 1224.8, 892.8), lado="baixo", parede=914.6,
               limpa=[((1207.9, 877.6, 1228.0, 909.7), (20.0, 0.0))],
               nicho=((1207.7, 909.7, 1232.4, 915.6), (0.0, -32.0), 0.90)),
    vestiario=dict(cab=(1456.3, 870.7, 1468.2, 882.6), lado="dir", parede=1485.2,
                   limpa=[((1454.0, 868.0, 1485.2, 885.5), (0.0, -19.0))], nicho=None),
)


def _chuveiro(img, s, o, q, c=CROMO):
    for r, d in q["limpa"]:
        img = SC._copia(img, s, o, r, d, lados="lrtb", pena=0.8)
    if q["nicho"]:
        r, d, tom = q["nicho"]
        img = _copia_tom(img, s, o, r, d, tom)
    x0, y0, x1, y1 = q["cab"]
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    e, w2, p = 0.35, 0.75, q["parede"]
    if q["lado"] == "dir":
        braco, can = (cx, cy - w2, p, cy + w2), (p - 1.2, cy - 2.0, p, cy + 2.0)
        brilho = (cx, cy - w2 + 0.15, p, cy - w2 + 0.6)
        bb = (cx, cy - w2 - e, p, cy + w2 + e)
        cb = (can[0] - e, can[1] - e, can[2], can[3] + e)
    else:
        braco, can = (cx - w2, cy, cx + w2, p), (cx - 2.0, p - 1.2, cx + 2.0, p)
        brilho = (cx - w2 + 0.15, cy, cx - w2 + 0.6, p)
        bb = (cx - w2 - e, cy, cx + w2 + e, p)
        cb = (can[0] - e, can[1] - e, can[2] + e, can[3])
    for r, cor in ((bb, c["borda"]), (braco, c["cromo"]), (brilho, c["brilho"]), (cb, c["borda"]),
                   (can, c["cromo"])):
        img = SC._pinta(img, s, o, [r], cor)
    img = _pousar(img, s, o, _png(c["png"]), q["cab"], 0.0, None)
    return _contorno(img, s, o, q["cab"], 0.4, c["borda"])


def chuveiros(img, s=1.0, o=(0.0, 0.0), q=CHUVEIROS):
    for v in q.values():
        img = _chuveiro(img, s, o, v)
    return img


# ----------------------------------------------------------------------------------------------------------------------
# A bacia do vestiário (`pedidos_subsolo_casae_1811.VESTIARIO`): a Carrara da biblioteca no retângulo do PDF, a caixa
# contra a parede da esquerda; antes, o piso do próprio WC, logo à direita, por cima da bacia falhada.
BACIA = dict(ret=(1336.0, 874.5, 1366.6, 895.6), png=BIB / "vestiario/bacia-carrara.png",
             limpa=((1336.6, 872.0, 1369.0, 898.5), (34.0, 0.0)))


def bacia_vestiario(img, s=1.0, o=(0.0, 0.0), q=BACIA):
    r, d = q["limpa"]
    img = SC._copia(img, s, o, r, d, lados="rtb", pena=0.8)
    return _pousar(img, s, o, _png(q["png"]), q["ret"], 90.0, "baixa", troca=True)


# ----------------------------------------------------------------------------------------------------------------------
# A sauna (18/11 13:40, usuário: "a borda da piscina é em travertino, igual ao restante do material da sauna"; "piso
# contínuo até a piscina, sem marcação de borda"; "o tom dos bancos deve ser preservado"): a faixa lisa e rosada entre a
# água e o travertino da sauna (12K: 1051,3 a 1057,8 de 770 a 845, e até a face do banco, 1063,4, de 845 ao pé da parede
# de baixo) vira o travertino da sauna, com o veio dele: em cima, o da direita (o veio corre deitado); embaixo, o de
# cima (na final, de 1051 a 1063 de alto a baixo, a faixa mais clara inteira). O alto do banco de cima (837,3 a 845,8), com manchas bege e escorridos, recebe o banco logo abaixo.
SAUNA = dict(
    tiras=([((1051.0, 770.0, 1063.0, 837.0), (14.0, 0.0), "r"), ((1051.0, 837.0, 1063.0, 873.0), (0.0, -36.0), "t"),
            ((1051.0, 873.0, 1063.0, 909.0), (0.0, -72.0), "t")],
           [((1051.3, 770.0, 1057.8, 837.3), (12.0, 0.0), "r"), ((1051.3, 837.3, 1057.8, 845.0), (6.0, 0.0), "r"),
            ((1051.3, 845.0, 1063.4, 909.3), (0.0, -74.0), "t")]),
    banco=(((1063.0, 837.0, 1182.0, 846.0), (0.0, 9.0)), ((1063.4, 837.3, 1182.0, 845.8), (0.0, 8.5))))


def sauna(img, s=1.0, o=(0.0, 0.0), q=SAUNA):
    k = _k(s)
    for r, d, lados in q["tiras"][k]:
        img = SC._copia(img, s, o, r, d, lados=lados, pena=0.6)
    r, d = q["banco"][k]
    return SC._copia(img, s, o, r, d, lados="b", pena=0.6)


# ----------------------------------------------------------------------------------------------------------------------
# A piscina.
# - A borda de cima (Bege Bahia, de 858 à parede da academia, 977,5): de 473,5 à água (489) um remendo mais escuro, com
#   uma linha clara em cima e quatro tracinhos cinza na beira da água (x 880, 884,5, 943 e 956): recebe o Bege Bahia da
#   circulação logo acima (16 unidades), com a emenda suave em cima e à direita, acima da parede.
# - O vidro piscina-academia (18/11 13:44, usuário: "aqui tem um vidro de fora a fora. remova os traços pretos para
#   deixar limpo"): a passada das esquadrias de 19/11 desenhou ao lado do vidro claro (985,5 a 989,7) uma segunda faixa
#   (982,3 a 985,9) com contorno preto, que entrava na parede em cima (até 492) e embaixo (até 757,6). A faixa vira a
#   pastilha da borda (a mesma fiada, um módulo de 9 unidades à esquerda), as pontas dela viram parede, e o vidro fica um
#   só, claro e com o fio fino (`pedidos_subsolo_casae_1811.VIDRO`), das faces da parede de cima à de baixo.
# - A água: um remendo borrado com manchas turquesa saturadas (896 a 950, 614 a 653) recebe a água de 5 módulos abaixo
#   (43,5 unidades, a mesma posição na grade da pastilha), com a emenda suave.
# - A parede de baixo do tanque: um ressalto de 1,5 (977,3 a 990,7, de 907,7 a 909,3) subia na água onde o vidro termina:
#   a água e o vidro descem até a face da parede (a água pela mesma faixa ao lado, com o filete claro da beira).
# - A faixa de pastilha sob a parede da academia (975 a 1051, 770 a 781,6): no 12K, riscos esticados na vertical; recebe a
#   pastilha da borda junto ao vidro (966,5 a 978, de 500 em diante), girada, com a grade na direção certa.
VIDRO = {"vidro": (214, 219, 223), "fio": (150, 155, 160), "fio_px": 0.35}
PISCINA = dict(
    borda=(((858.0, 473.0, 990.0, 477.0), (0.0, -16.0), "tr"), ((858.0, 477.0, 977.5, 489.0), (0.0, -16.0), "")),
    visor=dict(faixa=(((982.0, 494.0, 986.0, 756.0), (-9.0, 0.0)), ((982.2, 493.9, 985.9, 756.0), (-9.0, 0.0))),
               parede=(((982.0, 490.5, 990.0, 494.0), (982.0, 756.0, 990.0, 758.5)),
                       ((982.0, 490.5, 989.7, 493.9), (982.0, 756.0, 990.0, 758.5))),
               vidro=((985.5, 494.0, 989.7, 756.0), (985.8, 493.9, 989.7, 756.0))),
    agua=((896.0, 614.0, 951.0, 653.0), (0.0, 43.5)),
    tanque=([((978.0, 907.0, 983.0, 909.0), (-10.0, 0.0)), ((983.0, 907.0, 986.0, 909.0), (0.0, -2.0)),
             ((986.0, 907.0, 990.0, 909.0), (10.0, 0.0))],
            [((977.3, 907.3, 983.0, 909.35), (-10.0, 0.0)), ((983.0, 907.3, 986.0, 909.35), (0.0, -2.5)),
             ((986.0, 907.3, 990.7, 909.35), (10.0, 0.0))]),
    faixa=dict(destino=(975.5, 770.0, 1051.0, 781.6), fonte=(966.6, 500.0, 978.0, 575.5)))
PAREDE = (80, 80, 80)


def _girada(img, s, o, fonte, destino, pena=0.6):
    """A janela `fonte` girada 90° (a coluna vira fiada) no retângulo `destino`, com a emenda suave nas pontas."""
    jf, rf = SC._reg(img, s, o, fonte, folga=0)
    g = np.ascontiguousarray(np.rot90(rf, 1))
    jd, rd = SC._reg(img, s, o, destino, folga=2)
    X0, Y0, X1, Y1 = jd
    dx0, dy0 = (destino[0] - o[0]) * s - X0, (destino[1] - o[1]) * s - Y0
    w, h = (destino[2] - destino[0]) * s, (destino[3] - destino[1]) * s
    M = np.float32([[w / g.shape[1], 0, dx0], [0, h / g.shape[0], dy0]])
    t = cv2.warpAffine(g, M, (X1 - X0, Y1 - Y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    a = SC.G._pena(jd, s, o, destino, "lr", pena)[..., None]
    return SC._por(img, jd, rd * (1 - a) + t * a)


def piscina(img, s=1.0, o=(0.0, 0.0), q=PISCINA):
    k = _k(s)
    for r, d, lados in q["borda"]:
        img = SC._copia(img, s, o, r, d, lados=lados, pena=1.5)
    v = q["visor"]
    r, d = v["faixa"][k]
    img = SC._copia(img, s, o, r, d)
    img = SC._pinta(img, s, o, list(v["parede"][k]), PAREDE)
    img = SC._pinta(img, s, o, [v["vidro"][k]], VIDRO["vidro"])
    img = _contorno(img, s, o, v["vidro"][k], VIDRO["fio_px"], VIDRO["fio"])
    r, d = q["agua"]
    img = SC._copia(img, s, o, r, d, lados="lrtb", pena=1.5)
    for r, d in q["tanque"][k]:
        img = SC._copia(img, s, o, r, d)
    f = q["faixa"]
    return _girada(img, s, o, f["fonte"], f["destino"])


# ----------------------------------------------------------------------------------------------------------------------
# Restos, halos e linhas técnicas (as observações da conferência), cada um com o piso ou a parede de logo ao lado:
# (retângulo, deslocamento da fonte, lados com a emenda suave); `parede`: os retângulos pintados no cinza da parede.
RESTOS = {
    # a face de cima da parede do vestiário (vista da academia): o filete escuro e a faixa clara acima dela, e o gancho de
    # bronze na quina; a faixa marrom junto à face da direita, com o traço escuro no vinílico (833 a 848); os tracinhos
    # cinza no travertino sob a bancada; as manchas cinza no pé da divisória do WC e da parede da porta do vestiário
    "restos_vestiario": ((1250.0, 700.0, 1500.0, 950.0), [
        ((1322.0, 753.6, 1495.45, 756.4), (0.0, -4.0), "tl"),
        ((1495.45, 753.6, 1500.0, 909.0), (5.0, 0.0), "rt"),
        ((1452.5, 844.6, 1485.0, 845.8), (0.0, 2.0), "tb"),
        ((1399.0, 902.5, 1406.9, 909.35), (-7.0, 0.0), "lt"),
        ((1319.5, 903.5, 1326.5, 909.35), (-7.0, 0.0), "lt"),
        ((1336.8, 904.5, 1341.0, 909.35), (5.0, 0.0), "rt")], []),
    # as manchas no vinílico da academia (o contorno de uma peça antiga)
    "restos_vinilico": ((1400.0, 600.0, 1700.0, 800.0), [((1563.0, 688.0, 1606.0, 704.0), (-45.0, 0.0), "lrtb")], []),
    # o risco e a mancha clara no vinílico junto à parede de cima da academia
    "restos_academia": ((880.0, 470.0, 1300.0, 700.0), [((1000.0, 492.9, 1019.8, 494.3), (0.0, 1.5), "tb"),
                                                         ((1151.5, 492.9, 1175.0, 494.3), (0.0, 1.5), "tb")], []),
    # a faixa cinza entre a parede e a folha da casa de máquinas da direita (o Bege Bahia do lado) e a risca clara sob o
    # toco de parede dela
    "restos_cmaq_dir": ((1800.0, 400.0, 2060.0, 600.0), [((1954.1, 492.5, 1957.9, 545.5), (8.0, 0.0), "b"),
                                                         ((2009.5, 492.25, 2035.0, 494.0), (0.0, 2.0), "rb")], []),
    # o remendo com contorno entre a folha e a parede da casa de máquinas de baixo, e a face da parede reta (o dente de
    # 0,5 em y 981)
    "restos_cmaq_baixo": ((1400.0, 850.0, 1700.0, 1050.0), [((1553.9, 931.0, 1558.6, 981.5), (-9.0, 0.0), "b")],
                          [(1558.6, 931.0, 1560.0, 981.5)]),
    # a fresta branca entre a parede e o batente da porta de correr da direita
    "restos_correr": ((1400.0, 400.0, 1700.0, 600.0), [], [((1502.0, 485.0, 1503.0, 492.0),
                                                            (1502.0, 483.3, 1503.15, 491.95))]),
}


def _restos(nome):
    def f(img, s=1.0, o=(0.0, 0.0)):
        _, copias, parede = RESTOS[nome]
        for r, d, lados in copias:
            img = SC._copia(img, s, o, r, d, lados=lados, pena=0.6)
        # um retângulo de parede pode vir em par (final, 12K), medido em cada uma
        rets = [r[_k(s)] if isinstance(r[0], tuple) else r for r in parede]
        return SC._pinta(img, s, o, rets, PAREDE) if rets else img
    f.__name__ = nome
    return f


for _n in RESTOS:
    globals()[_n] = _restos(_n)


# ----------------------------------------------------------------------------------------------------------------------
# As soleiras (regra das soleiras: "onde tiver soleira tem que colocar", "tem a espessura da parede", "um tom mais escuro
# do travertino, não é bege bahia"): a pedra das soleiras das Casas A, C e D (`soleiras_casad_3011.soleira`: o
# travertino do piso a 84%, ≈193,181,165, o veio ao comprido, sem contorno), de face a face da parede e de ponta a ponta
# do vão (entre os batentes de bronze). As do depósito, do WC DCE 2 e da casa de máquinas de baixo estavam claras; a do
# DCE era uma faixa borrada; a sauna, o vestiário e a casa de máquinas da direita não tinham. O vão de cada uma foi medido
# no 12K B (`r`); as folhas e os batentes ficam fora dele.
SOLEIRAS = {
    "sol_deposito": ((1765.9, 357.3, 1775.2, 435.4), (1700.0, 310.0, 2000.0, 500.0)),
    "sol_wc_dce2": ((1852.8, 497.5, 1861.8, 543.3), (1700.0, 450.0, 2050.0, 650.0)),
    "sol_cmaq_baixo": ((1507.3, 910.3, 1552.8, 928.0), (1400.0, 850.0, 1700.0, 1050.0)),
    "sol_dce": ((1649.3, 483.6, 1694.7, 492.0), (1500.0, 400.0, 1800.0, 600.0)),
    "sol_sauna": ((1180.6, 775.9, 1190.4, 815.0), (1000.0, 700.0, 1300.0, 950.0)),
    "sol_vestiario": ((1326.7, 778.8, 1336.3, 823.8), (1250.0, 700.0, 1500.0, 950.0)),
    "sol_cmaq_dir": ((1959.3, 483.2, 2005.3, 492.3), (1800.0, 400.0, 2060.0, 600.0)),
}


def _soleira(nome):
    def f(img, s=1.0, o=(0.0, 0.0)):
        import soleiras_casad_3011 as SL
        return SL.soleira(img, s, o, dict(r=SOLEIRAS[nome][0], tocos="", pontas="", lados_fio=""))
    f.__name__ = nome
    return f


for _n in SOLEIRAS:
    globals()[_n] = _soleira(_n)


# ----------------------------------------------------------------------------------------------------------------------
ITENS = {**{n: v[1] for n, v in SOLEIRAS.items()}, **{n: v[0] for n, v in RESTOS.items()}, "piscina": (880.0, 470.0, 1100.0, 950.0), "sauna": (1000.0, 760.0, 1300.0, 950.0), "chuveiros": (1150.0, 760.0, 1500.0, 950.0),
         "bacia_vestiario": (1150.0, 760.0, 1500.0, 950.0)}
JANELA = {**{n: (v[0][0] - 8, v[0][1] - 8, v[0][2] + 8, v[0][3] + 8.5) for n, v in SOLEIRAS.items()},
          "restos_vestiario": (1310.0, 748.0, 1505.0, 912.0), "restos_cmaq_dir": (1945.0, 480.0, 2040.0, 550.0),
          "restos_cmaq_baixo": (1495.0, 900.0, 1565.0, 990.0),
          "restos_vinilico": (1550.0, 680.0, 1620.0, 712.0), "restos_academia": (995.0, 484.0, 1180.0, 500.0),
          "restos_correr": (1490.0, 478.0, 1515.0, 500.0), "piscina": (855.0, 465.0, 1060.0, 915.0), "sauna": (1040.0, 765.0, 1195.0, 912.0), "chuveiros": (1195.0, 860.0, 1490.0, 920.0),
          "bacia_vestiario": (1325.0, 860.0, 1410.0, 910.0)}
ORDEM = ["chuveiros", "bacia_vestiario", "sauna", "piscina"] + list(SOLEIRAS) + list(RESTOS)
SO_A, SO_B = set(), set()


def item(img, nome, s=1.0, origem=(0.0, 0.0)):
    return globals()[nome](img, s, origem)


def main(so=None):
    c, pav = PLANTA.split("_")
    nomes = [n for n in ORDEM if not so or n in so]
    base = cv2.imread(str(EP.PROJ / EP.PLANTAS[PLANTA][0]))
    f = EP.PLANTAS[PLANTA][0]
    im = base.copy()
    for nome in nomes:
        im = item(im, nome)
    cv2.imwrite(str(EP.PROJ / f), im)
    pf = EP.PROJ / f"POE642_Casa{c}/entrega/POE642_Casa{c}_PH_{pav}_entrega.png"
    pr = cv2.imread(str(pf))
    pr[:2160] = im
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
