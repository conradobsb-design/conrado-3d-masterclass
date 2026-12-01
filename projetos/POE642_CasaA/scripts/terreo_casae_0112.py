"""Casa E Térreo, 01/12: a conferência dos pedidos, das regras e das notas do Miro no 12K B (lista mestra), item a item.

Corrige nas imagens finais (a final, a prancha e os 12K A e B) o que a conferência achou ainda errado:

- **elevador**, **elevador_tocos**, **elevador_shaft** (R25/R31; usuário, 01/12: "mesmo modelo das outras casa"): a
  cabine do Térreo era a mesma do Subsolo antes de 01/12 (o quadrado cinza liso com moldura branca), com os dois tocos
  pretos saindo da porta sobre o travertino e o shaft branco com fios. Entra o modelo das Casas A e D, o mesmo já posto
  no Subsolo da E (`subsolo_casae_0112b`): o poço cinza com a sombra da cabine, a cabine de aço escovado com o quadro e
  o X fino, os corrimãos nos três lados sem porta, a porta telescópica de inox embaixo e a soleira de inox entre os
  batentes de parede lisa; os tocos viram o travertino da mesma linha; o shaft no branco liso com o X tracejado fino. O
  rótulo ELEVADOR de cada imagem volta por cima. As medidas são as do 12K B do Térreo (o poço está na mesma posição da
  planta que o do Subsolo, a menos de um px).

Final, prancha e 12K A e B (pelo registro local).

  python3 terreo_casae_0112.py [itens]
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
import subsolo_casae_0112b as EL                 # noqa: E402
import subsolo_casae_0112c as EC                 # noqa: E402

PLANTA = "E_Terreo"
DZ = json.loads((EP.PROJ / "POE642_Book/checklist/dados/doze_k.json").read_text())[PLANTA]

# ----------------------------------------------------------------------------------------------------------------------
# O elevador (medidas no 12K B do Térreo): o poço 1954,8 a 2048,9 x 716,8 a 810,1; a parede de baixo até 820,8, com o
# vão da porta de 1979,2 a 2024,0; o shaft 2059,2 a 2073,2 x 716,6 a 810,8. O resto, nas proporções do Subsolo.
ELEV = dict(EL.ELEV,
            poco=(1954.8, 716.8, 2048.9, 810.1),
            externo=(1959.3, 721.3, 2044.4, 805.6),
            interno=(1964.3, 726.3, 2039.4, 800.6),
            vao=(1981.0, 800.6, 2022.5, 805.6),
            folhas=[(1965.4, 802.7, 1983.8, 804.4), (1980.7, 802.7, 1999.1, 804.4),
                    (2005.3, 802.7, 2023.6, 804.4), (2020.6, 802.7, 2039.0, 804.4)],
            soleira=(1979.2, 805.6, 2024.0, 820.8),
            rotulo=(1968.0, 750.0, 2035.5, 784.0))
# os tocos no 12K B: o escuro de 1978,8 a 1982,2 e de 2021,3 a 2025,8, da face da parede (820,8) a 829,5
TOCOS = [((1977.6, 820.8, 1983.4, 831.0), (7.0, 0.0)), ((2020.4, 820.8, 2026.8, 831.0), (-7.0, 0.0))]
SHAFT = dict(r=(2059.2, 716.6, 2073.2, 810.8), x=dict(EL.SHAFT["x"], busca=(2056.0, 713.0, 2076.0, 814.0)))


def elevador(img, s=1.0, o=(0.0, 0.0)):
    return EL.elevador(img, s, o, ELEV)


def elevador_tocos(img, s=1.0, o=(0.0, 0.0)):
    return EL.elevador_tocos(img, s, o, TOCOS)


def elevador_shaft(img, s=1.0, o=(0.0, 0.0)):
    return EL.elevador_shaft(img, s, o, SHAFT)


# ----------------------------------------------------------------------------------------------------------------------
# O Bege Bahia (R29; usuário, 01/12, sobre o Subsolo: "havíamos pedido para reduzir, não remover"): o da varanda, do deck,
# das bordas da piscina, da escada do deck e da faixa clara à esquerda do gourmet estava quase liso. O mesmo desenho das
# manchas do Subsolo (`subsolo_casae_0112c.bege_manchas`: a amostra do Bege Bahia aprovado das Casas A e D, tecida na
# mesma escala física, 59,7 px/m na final), multiplicado no piso de agora, só nos px perto do tom do Bege Bahia (a água,
# a grama, os móveis, os tapetes e o piso marrom ficam de fora pela cor).
BEGE = dict(EC.BEGE, R=(850.0, 290.0, 1590.0, 1650.0), ambientes=[(850.0, 290.0, 1590.0, 1650.0)], semente=10114)


def bege_manchas(img, s=1.0, o=(0.0, 0.0)):
    return EC.bege_manchas(img, s, o, BEGE)


# ----------------------------------------------------------------------------------------------------------------------
# A escada que sobe ao 1º pavimento (item 39; 17/11, usuário: "A parte que não for do nível desse pavimento, você tem que
# deixar transparente. O degrau não pode ficar branco"): à esquerda da diagonal do corte o lance sumiu (só o travertino).
# Os degraus voltam em transparência: o degrau visível de um espelho ao outro (2127,2 a 2145,2, o passo de 18,03 medido
# nos espelhos de 2091 a 2181) repetido no passo até a face da parede do louceiro (1875,8), a 42% sobre o travertino, da
# face de baixo do louceiro (960,5) à beira do jardim (1048,2); a diagonal (x = 2069,3 + 0,5 (y - 968)) fica nítida.
ESCADA = dict(x0=1875.8, y0=960.5, y1=1048.2, diag=(2069.3, 968.0, 0.5), passo=18.03, fonte_x=2127.2, alfa=0.42,
              caixa=(1870.0, 955.0, 2150.0, 1052.0))


def escada_transparente(img, s=1.0, o=(0.0, 0.0), q=ESCADA):
    import vetor_2511 as V
    import subsolo_casad_3011 as SC
    jan, reg = SC._reg(img, s, o, q["caixa"], folga=2)
    xs, ys = V.coords(jan, s, o)
    X, Y = np.meshgrid(xs, ys)
    xd = q["diag"][0] + q["diag"][2] * (Y - q["diag"][1])
    # a cobertura: dentro do lance, à esquerda da diagonal (meia unidade de passagem nela e nas beiras)
    a = (np.clip((xd - 0.25 - X) * s, 0, 1) * np.clip((X - q["x0"]) * s, 0, 1)
         * np.clip((Y - q["y0"]) * s, 0, 1) * np.clip((q["y1"] - Y) * s, 0, 1)).astype(np.float32)
    # o degrau visível, repetido no passo
    xf = q["fonte_x"] + np.mod(X - q["fonte_x"], q["passo"])
    mx = ((xf - o[0]) * s - jan[0] - 0.5).astype(np.float32)
    my = ((Y - o[1]) * s - jan[1] - 0.5).astype(np.float32)
    degrau = cv2.remap(reg, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    al = (q["alfa"] * a)[..., None]
    return SC._por(img, jan, reg * (1 - al) + degrau * al)



# ----------------------------------------------------------------------------------------------------------------------
# Auxiliares das correções da conferência (tudo em unidades da planta; os retângulos medidos no 12K B)
PAREDE = (80.0, 80.0, 80.0)
# as esquadrias de correr no padrão da cozinha (`janelas_esquadrias_casae_1711`, aprovado em 17/11): marcos e montantes
# em grafite com o fio escuro, vidros claros com o fio fino e a linha do meio, no vão cinza-claro (BGR)
JAN = dict(vao=(197.0, 200.0, 204.0), grafite=(64.0, 60.0, 58.0), fio=(38.0, 35.0, 34.0), fio_px=0.35,
           vidro=(232.0, 229.0, 226.0), vidro_fio=(128.0, 123.0, 120.0), vidro_fio_px=0.3, meio=(158.0, 153.0, 150.0),
           meio_px=0.3, marco=2.4, montante=4.8, folha=3.0)


def _contorno(img, s, o, r, cor, fio, cor_fio):
    """O retângulo r na cor, com o contorno de `fio` unidades na cor do fio (por dentro)."""
    img = SC_pinta(img, s, o, [r], cor_fio)
    return SC_pinta(img, s, o, [(r[0] + fio, r[1] + fio, r[2] - fio, r[3] - fio)], cor)


def SC_pinta(img, s, o, rets, cor):
    import subsolo_casad_3011 as SC
    return SC._pinta(img, s, o, rets, cor)


def _janela_correr(img, s, o, vao, y_folhas, c=JAN):
    """Uma janela de correr de duas folhas no padrão da cozinha: o vão (x0, y0, x1, y1, a espessura da parede) no
    cinza-claro, os marcos nas duas pontas (de face a face), as duas folhas (montante, vidro, montante) uma na linha
    y_folhas e a outra logo abaixo, cruzando-se num montante no meio."""
    x0, y0, x1, y1 = vao
    img = SC_pinta(img, s, o, [vao], c["vao"])
    m, mo, e = c["marco"], c["montante"], c["folha"]
    a, b = x0 + m, x1 - m
    meio = (a + b) / 2
    fa = (a, y_folhas, meio + mo / 2, y_folhas + e)
    fb = (meio - mo / 2, y_folhas + e, b, y_folhas + 2 * e)
    for f in (fb, fa):
        vid = (f[0] + mo, f[1], f[2] - mo, f[3])
        img = _contorno(img, s, o, vid, c["vidro"], c["vidro_fio_px"], c["vidro_fio"])
        ym = (vid[1] + vid[3]) / 2
        img = SC_pinta(img, s, o, [(vid[0], ym - c["meio_px"] / 2, vid[2], ym + c["meio_px"] / 2)], c["meio"])
        for mt in ((f[0], f[1], f[0] + mo, f[3]), (f[2] - mo, f[1], f[2], f[3])):
            img = _contorno(img, s, o, mt, c["grafite"], c["fio_px"], c["fio"])
    for mc in ((x0, y0, a, y1), (b, y0, x1, y1)):
        img = _contorno(img, s, o, mc, c["grafite"], c["fio_px"], c["fio"])
    return img


def _remap_h(img, s, o, destino, fonte):
    """O retângulo `destino` recebe o retângulo `fonte` (a mesma altura) esticado ou encolhido na horizontal."""
    import subsolo_casad_3011 as SC
    import vetor_2511 as V
    jan, reg = SC._reg(img, s, o, destino, folga=2)
    xs, ys = V.coords(jan, s, o)
    X, Y = np.meshgrid(xs, ys)
    xf = fonte[0] + (X - destino[0]) * (fonte[2] - fonte[0]) / (destino[2] - destino[0])
    yf = fonte[1] + (Y - destino[1]) * (fonte[3] - fonte[1]) / (destino[3] - destino[1])
    mx = ((xf - o[0]) * s - 0.5).astype(np.float32)
    my = ((yf - o[1]) * s - 0.5).astype(np.float32)
    src = cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    a = V.cob([V.ret(*destino)], jan, s, o)[..., None]
    return SC._por(img, jan, reg * (1 - a) + src * a)


def _retoques(q):
    """Uma correção feita de cópias (o piso ou a parede de logo ao lado, deslocados), retângulos de parede (no cinza da
    parede) e perfis de parede (`EC._parede_perfil`), nesta ordem: q = dict(copias=[(r, d, lados)], parede=[r],
    perfil=[(r, eixo, fontes)])."""
    def f(img, s=1.0, o=(0.0, 0.0)):
        import subsolo_casad_3011 as SC
        for r, d, lados in q.get("copias", []):
            img = SC._copia(img, s, o, r, d, lados=lados, pena=0.6)
        if q.get("parede"):
            img = SC._pinta(img, s, o, q["parede"], PAREDE)
        for r, eixo, fontes in q.get("perfil", []):
            img = EC._parede_perfil(img, s, o, r, eixo, fontes)
        return img
    return f


# ----------------------------------------------------------------------------------------------------------------------
# BH gourmet (itens 34 e 35, R1, R4, R5, R23, R26, R30)
# - a porta: o dente da parede de cima sobre o vão (1445,9 a 1456,3, o toco do batente) vira a parede reta até 495,4;
#   a faixa entre a parede e a folha aberta (com os riscos, a lasca clara e as manchas) vira o piso; o pontilhado sob
#   a folha (1389 a 1411 x 498,3 a 506,5) e as emendas do piso no vão (x 1445,5 e 1454, com o tracinho e o ponto) idem;
# - a janela da esquerda (1295,8 a 1335,2) no desenho da da direita (o caixilho com o contorno preto fino), sem os
#   calombos da parede entre as duas nem o círculo e o risco do piso de baixo;
# - o box: a barra branca opaca em três pedaços (x 1289,4 a 1292,1, de 492 a 564, com o fio fantasma até 587) vira um
#   vidro claro inteiro de fio fino, da face da parede de cima (491,8) à de baixo (586,9);
# - o chuveiro: o nicho claro na parede de baixo (1245,8 a 1270 x 587 a 594) e o fio escuro ao lado viram a parede
#   (o perfil dela, dos dois lados); o braço volta da ducha à face da parede, com a canopla encostada nela; o
#   quadradinho marrom ao lado sai.
BH_PORTA = dict(
    copias=[((1389.0, 498.3, 1411.5, 506.8), (25.0, 0.0), "lrtb"),
            ((1226.9, 492.6, 1290.0, 495.0), (0.0, 8.0), "b"),
            ((1294.0, 492.7, 1445.9, 496.25), (0.0, 10.0), "lb"),
            ((1294.0, 496.2, 1341.0, 500.8), (0.0, 10.0), "lrb"),
            ((1445.4, 495.5, 1456.4, 550.3), (-13.0, 10.0), ""),
            ((1439.0, 498.3, 1445.6, 550.3), (-13.0, 10.0), "l")],
    parede=[(1445.9, 482.8, 1456.3, 495.45)])


def bh_porta(img, s=1.0, o=(0.0, 0.0)):
    return _retoques(BH_PORTA)(img, s, o)


def bh_janela(img, s=1.0, o=(0.0, 0.0)):
    return _remap_h(img, s, o, (1295.8, 482.8, 1335.25, 491.8), (1342.3, 482.8, 1388.8, 491.8))


BH_BOX = dict(apaga=(1287.8, 491.9, 1293.6, 586.9), d=(5.8, 0.0), vidro=(1289.95, 491.8, 1291.15, 586.9))


def bh_box(img, s=1.0, o=(0.0, 0.0), q=BH_BOX):
    import subsolo_casad_3011 as SC
    img = SC._copia(img, s, o, q["apaga"], q["d"], lados="lr", pena=0.6)
    return _contorno(img, s, o, q["vidro"], (223.0, 219.0, 214.0), 0.3, (160.0, 155.0, 150.0))


BH_CHUV = dict(piso=[((1254.3, 582.4, 1263.6, 586.95), (-10.0, 0.0), "lrt")],
               nicho=(1245.6, 586.95, 1283.8, 594.2), fontes=[(1226.0, 1244.0), (1285.5, 1304.0)],
               cab=(1249.6, 553.0, 1267.6, 570.8), face=586.95)


def bh_chuveiro(img, s=1.0, o=(0.0, 0.0), q=BH_CHUV):
    import subsolo_casad_3011 as SC
    import subsolo_casae_0112 as E1
    for r, d, lados in q["piso"]:
        img = SC._copia(img, s, o, r, d, lados=lados, pena=0.6)
    img = EC._parede_perfil(img, s, o, q["nicho"], "h", q["fontes"])
    c = E1.CROMO
    x0, y0, x1, y1 = q["cab"]
    cx, p, e, w2 = (x0 + x1) / 2, q["face"], 0.35, 0.75
    braco, can = (cx - w2, y1, cx + w2, p), (cx - 2.0, p - 1.2, cx + 2.0, p)
    bb = (cx - w2 - e, y1, cx + w2 + e, p)
    brilho = (cx - w2 + 0.15, y1, cx - w2 + 0.6, p)
    cb = (can[0] - e, can[1] - e, can[2] + e, can[3])
    for r, cor in ((bb, c["borda"]), (braco, c["cromo"]), (brilho, c["brilho"]), (cb, c["borda"]), (can, c["cromo"])):
        img = SC._pinta(img, s, o, [r], cor)
    return img


# Lavabo gourmet (R4, R23, O2, O14, item 22): a janela borrada (a foto que entrava 3,7 no ambiente) vira a de correr
# no padrão da cozinha, dentro da parede (1103,8 a 1150,6 x 482,3 a 497,8), e o piso de baixo dela volta; os três
# pontinhos brancos e as manchinhas acima da folha da porta (1081 a 1143 x 571,5 a 579,3) e a lasca no pé da divisória
# (1089,3 a 1092 x 525,5 a 530,8) saem; o retalho mais claro da bancada (988,5 a 996 x 509 a 527) iguala.
def lavabo_g_janela(img, s=1.0, o=(0.0, 0.0)):
    import subsolo_casad_3011 as SC
    img = SC._copia(img, s, o, (1103.0, 497.8, 1151.4, 502.2), (0.0, 6.0), lados="lrb", pena=0.6)
    return _janela_correr(img, s, o, (1103.8, 482.3, 1150.6, 497.8), 486.4)


LAVABO_G = dict(
    copias=[((1081.0, 571.5, 1110.0, 579.3), (-30.0, 0.0), "lrtb"),
            ((1110.0, 571.5, 1143.5, 579.6), (-33.0, 0.0), "lrtb"),
            ((988.3, 508.5, 995.8, 527.0), (0.0, 40.0), "lrtb"),
            ((1092.1, 525.0, 1094.6, 529.0), (3.0, 0.0), "rtb")],
    perfil=[((1088.0, 524.0, 1092.05, 530.8), "v", [(512.0, 522.0)])])


def lavabo_g_restos(img, s=1.0, o=(0.0, 0.0)):
    return _retoques(LAVABO_G)(img, s, o)


# ----------------------------------------------------------------------------------------------------------------------
# As soleiras (R3; 25/11, usuário: "um tom mais escuro do travertino, não é bege bahia"): as 12 do Térreo estavam no tom
# do Bege Bahia (≈229,210,186). Passam à pedra das soleiras das Casas A, C e D (`soleiras_casad_3011.soleira`: o
# travertino do piso a 84%, ≈193,181,165, o veio ao comprido, sem contorno), de face a face da parede e de ponta a ponta
# do vão (medido na imagem a partir do retângulo do 12K B); a da cozinha/circulação vira uma peça só, a da circulação/
# garagem perde o pedaço amarelado e o tracejado da beira, a do lavabo as bordas borradas. As folhas que passavam sobre a
# soleira (WC DCE 1 e a da área descoberta para o serviço) ficam na face da parede. O GÁS e o BH e o lavabo gourmet
# continuam sem soleira (pedidos de 17/11).
SOLEIRAS = {
    "sol_coz_circ": (1878.4, 811.3, 1937.6, 819.6),
    "sol_coz_serv": (1946.0, 643.0, 1953.7, 702.6),
    "sol_desc_circ": (2030.4, 424.9, 2079.2, 434.8),
    "sol_desc_serv": (2167.0, 555.7, 2212.3, 562.8),
    "sol_dce": (2262.7, 630.7, 2309.6, 637.3),
    "sol_wcdce1": (2388.0, 580.7, 2395.7, 625.1),
    "sol_serv_gar": (2448.0, 645.7, 2454.9, 699.2),
    "sol_despensa": (2231.9, 708.2, 2278.8, 716.0),
    "sol_cpd": (2388.8, 708.0, 2436.0, 715.7),
    "sol_circ_gar": (2443.6, 833.6, 2452.7, 893.0),
    "sol_lavabo": (2283.8, 1212.3, 2296.3, 1277.0),
    "sol_pivot": (2476.9, 1373.8, 2488.1, 1486.6),
}
SOLEIRAS_Q = {"sol_lavabo": dict(tocos="", pontas="")}


def _soleira(nome):
    def f(img, s=1.0, o=(0.0, 0.0)):
        import soleiras_casad_3011 as SL
        return SL.soleira(img, s, o, dict(r=SOLEIRAS[nome], **SOLEIRAS_Q.get(nome, {})))
    f.__name__ = nome
    return f


for _n in SOLEIRAS:
    globals()[_n] = _soleira(_n)


def _limpa(img, s, o, r, d, modo="escuro", lim=22.0):
    """No retângulo r, só os px muito mais escuros (ou mais claros) que o piso deslocado d recebem esse piso: tira riscos e
    pontos sem mexer no resto (o tracejado, as folhas)."""
    import subsolo_casad_3011 as SC
    import vetor_2511 as V
    jan, reg = SC._reg(img, s, o, r, folga=2)
    src = SC._fonte(img, jan, s, d)
    dif = src.mean(2) - reg.mean(2)
    m = ((dif if modo == "escuro" else -dif) > lim).astype(np.uint8)
    k = max(1, int(round(0.6 * s)))
    m = cv2.dilate(m, np.ones((2 * k + 1, 2 * k + 1), np.uint8)).astype(np.float32)
    m = cv2.GaussianBlur(m, (0, 0), max(0.6, 0.3 * s))
    a = (np.clip(m * 1.5, 0, 1) * V.cob([V.ret(*r)], jan, s, o))[..., None]
    return SC._por(img, jan, reg * (1 - a) + src * a)


def _tom(img, s, o, r, ref):
    """O retângulo r passa ao tom (a mediana por canal) do retângulo ref, mantendo a textura."""
    import subsolo_casad_3011 as SC
    import vetor_2511 as V
    jan, reg = SC._reg(img, s, o, r, folga=2)
    k = (SC._cor_amostra(img, s, o, ref) + 1.0) / (np.median(reg.reshape(-1, 3), axis=0) + 1.0)
    a = V.cob([V.ret(*r)], jan, s, o)[..., None]
    return SC._por(img, jan, reg * (1 - a) + np.clip(reg * k, 0, 255) * a)


# ----------------------------------------------------------------------------------------------------------------------
# Cozinha (R1, R26, item 22, R19): a folha de vidro de correr para o gourmet (1583,2 a 1586,6) entrava 13 unidades na
# parede de cima e parava solta 10 antes da de baixo, fora do rasgo da parede (1584 a 1588,2), com uma mancha marrom no
# pé e uma lasca de madeira ao lado; os topos das duas paredes do rasgo estavam em alturas diferentes (645,6 e 647,2),
# com uma borda clara. A folha é redesenhada no rasgo, de 636 (dentro da parede) até a parede de baixo (744), no
# vidro com o fio preto fino; os topos ficam em 645,6; o rasgo volta ao cinza dele. E os riscos claros junto ao
# armário (x 1871,5 e 1873,5) e os pontinhos brancos na beira da soleira para a circulação saem.
COZ_FOLHA = dict(
    piso=[((1582.6, 645.6, 1588.6, 744.0), (-9.0, 0.0), "lr"), ((1587.9, 645.4, 1595.2, 647.8), (0.0, 6.0), "b")],
    rasgo=((1584.0, 612.0, 1588.2, 645.6), (0.0, -28.0)),
    perfil=[((1574.0, 644.0, 1584.0, 645.6), "v", [(625.0, 640.0)]), ((1582.5, 628.0, 1584.0, 644.0), "v", [(600.0, 620.0)])],
    folha=(1584.2, 636.0, 1588.0, 744.1))


def coz_folha(img, s=1.0, o=(0.0, 0.0), q=COZ_FOLHA):
    import subsolo_casad_3011 as SC
    for r, d, lados in q["piso"]:
        img = SC._copia(img, s, o, r, d, lados=lados, pena=0.6)
    img = SC._copia(img, s, o, q["rasgo"][0], q["rasgo"][1])
    for r, eixo, fontes in q["perfil"]:
        img = EC._parede_perfil(img, s, o, r, eixo, fontes)
    f = q["folha"]
    img = _contorno(img, s, o, f, (202.0, 202.0, 200.0), 0.6, (34.0, 34.0, 36.0))
    xm = (f[0] + f[2]) / 2
    return SC._pinta(img, s, o, [(xm - 0.3, f[1] + 0.4, xm + 0.3, f[3] - 0.4)], (236.0, 236.0, 234.0))


def coz_restos(img, s=1.0, o=(0.0, 0.0)):
    img = _limpa(img, s, o, (1870.5, 780.0, 1875.0, 810.5), (5.0, 0.0), "claro", 18.0)
    return _limpa(img, s, o, (1877.5, 808.4, 1940.0, 811.2), (0.0, -3.0), "claro", 25.0)


# Gás e área de serviço descoberta (R1, R3, R19, R23, itens 3 e 44, O8): o vão do gás (sem soleira) no mesmo concreto do
# piso do abrigo (era um retângulo mais claro), sem os dois pontos pretos; os riscos, o gancho claro e o tracinho dentro
# da parede da esquerda e o filete escuro na base saem (a parede lisa); o batente esquerdo da porta da circulação vira um
# toco de parede reto (2023 a 2030,4 x 424,8 a 436) e a soleira dele vai de batente a batente; as bolhas cinza junto à
# folha, o toco sob o batente direito, os pontinhos claros e os traços pretos sob o X saem; a quina de cima à direita
# fica reta (a face em 435,4) e a face da parede da direita reta em x 2216 (sem os blocos marrons nem o ponto azulado).
SOLEIRAS_Q["sol_desc_circ"] = dict(tocos="", pontas="", lados_fio="")
GAS = dict(
    tom=((1960.3, 422.5, 2006.5, 436.35), (1960.0, 451.5, 2006.0, 456.5)),
    copias=[((1981.2, 421.6, 1983.8, 424.2), (3.0, 0.0), "lrtb"), ((1981.2, 433.4, 1983.8, 436.0), (3.0, 0.0), "lrtb"),
            ((2032.6, 435.2, 2037.4, 442.2), (6.0, 0.0), "rb"), ((2027.4, 467.4, 2030.1, 471.2), (0.0, -6.0), "tb"),
            ((2076.3, 435.9, 2083.5, 437.8), (0.0, 3.0), "lrb"), ((2037.4, 421.7, 2040.3, 424.3), (4.0, 0.0), "lr"),
            ((2055.0, 421.7, 2057.6, 424.3), (4.0, 0.0), "lr"),
            ((2196.0, 435.4, 2216.0, 438.6), (0.0, 12.0), "lb"), ((2027.5, 436.0, 2030.2, 438.6), (-3.5, 0.0), "lb"),
            ((2211.7, 548.5, 2214.3, 554.5), (0.0, -8.0), "lrt"), ((2208.0, 548.5, 2209.75, 554.5), (0.0, -8.0), "lt"),
            ((2213.6, 437.2, 2216.0, 512.0), (-4.0, 0.0), "l"), ((2214.3, 512.0, 2216.0, 554.4), (-1.8, 0.0), "l")],
    parede=[(1945.0, 423.4, 1959.9, 436.2), (1947.0, 466.0, 2023.0, 467.5), (2023.0, 424.8, 2030.4, 436.0),
            (2203.0, 433.2, 2216.0, 435.4)],
    escuro=[((1963.0, 471.0, 1986.0, 475.0), (0.0, 4.0)), ((2004.5, 468.0, 2007.5, 472.0), (3.0, 0.0)),
            ((2157.0, 523.5, 2176.0, 528.0), (0.0, 4.5)), ((2195.5, 439.0, 2208.0, 442.0), (0.0, 4.0))])


def gas_descoberta(img, s=1.0, o=(0.0, 0.0), q=GAS):
    import subsolo_casad_3011 as SC
    img = _limpa(img, s, o, *q["escuro"][-1])
    img = _tom(img, s, o, *q["tom"])
    for r, d, lados in q["copias"]:
        img = SC._copia(img, s, o, r, d, lados=lados, pena=0.6)
    img = SC._pinta(img, s, o, q["parede"], PAREDE)
    for r, d in q["escuro"][:-1]:
        img = _limpa(img, s, o, r, d)
    return img


# DCE, WC DCE 1, despensa e CPD (itens 38 e 43, R1, R4, R15, R19, R23, O6, O7):
# - o armário de cabides do DCE: a coluna mais clara da esquerda (2225,9 a 2232,3) no tom do armário, sem os tracinhos
#   soltos dos cabides; o contorno da direita no fio fino de baixo (era mais grosso de 563 a 581);
# - o WC DCE 1: a parede atrás da porta reta (o toco e a lasca saem: a parede da porta desce até a de baixo, de 2386,1 a
#   2395,45), a soleira de face a face (a folha começa na face da parede, 2395,45), o ponto branco no piso do DCE sai;
# - os traços dentro das paredes (DCE embaixo, WC DCE à direita, despensa à esquerda) e os pontinhos brancos junto à
#   soleira do DCE saem; a janela do DCE e a do WC DCE sem o marco/borrão claro acima da face de fora da parede;
# - a face de baixo da parede da despensa e do CPD numa linha só (716), sem as manchas escuras, os dentes e a lasca dos
#   batentes; o L da despensa numa peça contínua (sem a emenda em x 2346,5).
SOLEIRAS["sol_wcdce1"] = (2386.1, 580.0, 2395.45, 625.2)
SOLEIRAS_Q["sol_wcdce1"] = dict(tocos="", pontas="", lados_fio="")
DCE = dict(
    tom=((2225.9, 564.7, 2232.3, 629.0), (2233.0, 576.6, 2242.0, 581.2)),
    copias=[((2254.9, 580.0, 2256.35, 628.0), (-1.6, 0.0), "tb"),
            ((2384.0, 625.2, 2386.1, 628.6), (-4.0, 0.0), "l"), ((2395.45, 625.25, 2397.6, 629.0), (3.0, 0.0), "r"),
            ((2244.5, 482.0, 2331.0, 485.55), (0.0, -4.0), "lrt"), ((2410.0, 481.5, 2431.0, 484.9), (0.0, -4.0), "lrt"),
            ((2278.8, 716.0, 2346.0, 718.4), (0.0, 4.0), "rb"), ((2380.4, 715.9, 2388.6, 717.6), (0.0, 3.0), "lb"),
            ((2434.4, 715.9, 2441.2, 717.8), (0.0, 3.0), "rb"), ((2344.5, 788.0, 2349.2, 809.5), (6.0, 0.0), "lr")],
    parede=[(2386.1, 625.2, 2395.45, 629.4), (2393.0, 628.8, 2396.6, 631.6), (2244.0, 636.2, 2261.6, 637.4),
            (2289.0, 714.8, 2346.0, 716.0)],
    perfil=[((2481.0, 541.4, 2488.2, 543.7), "v", [(533.0, 540.0), (545.0, 552.0)]),
            ((2218.5, 743.5, 2225.9, 745.6), "v", [(735.0, 742.0), (747.0, 754.0)])],
    escuro=[((2230.4, 566.0, 2232.6, 628.0), (-3.0, 0.0))],
    moldura_dir=(2256.3, 563.2, 2257.5, 628.9),
    claro=[((2384.0, 619.3, 2386.2, 622.0), (-3.0, 0.0)), ((2292.0, 626.5, 2310.0, 629.4), (0.0, -3.0)),
           ((2293.0, 638.8, 2296.2, 641.6), (3.0, 0.0))])


def dce_wcdce(img, s=1.0, o=(0.0, 0.0), q=DCE):
    import subsolo_casad_3011 as SC
    moldura = SC._cor_amostra(img, s, o, (2225.0, 590.0, 2225.8, 612.0))      # o fio de madeira da moldura do armário
    for r, d in q["escuro"]:
        img = _limpa(img, s, o, r, d, "escuro", 18.0)
    img = _tom(img, s, o, *q["tom"])
    for r, d, lados in q["copias"]:
        img = SC._copia(img, s, o, r, d, lados=lados, pena=0.6)
    img = SC._pinta(img, s, o, q["parede"], PAREDE)
    img = SC._pinta(img, s, o, [q["moldura_dir"]], moldura)
    for r, eixo, fontes in q["perfil"]:
        img = EC._parede_perfil(img, s, o, r, eixo, fontes)
    for r, d in q["claro"]:
        img = _limpa(img, s, o, r, d, "claro", 20.0)
    return img


def _copia_m(img, s, o, r, d, lados="lrtb", pena=1.2, fora=()):
    """Como `SC._copia`, mas sem mexer dentro dos polígonos `fora` (os móveis no meio do remendo)."""
    import subsolo_casad_3011 as SC
    import vetor_2511 as V
    import terreo_casaa_2511g as G
    jan, reg = SC._reg(img, s, o, r, folga=2)
    a = G._pena(jan, s, o, r, lados, pena) if lados else V.cob([V.ret(*r)], jan, s, o)
    if fora:
        a = a * (1 - V.cob(list(fora), jan, s, o))
    a = a[..., None]
    return SC._por(img, jan, reg * (1 - a) + SC._fonte(img, jan, s, d) * a)


def _copia_rotulo(img, s, o, r, d, rotulo, lados="", pena=0.6):
    """O retângulo r recebe o piso deslocado d, e o rótulo (as letras escuras em `rotulo`) volta por cima."""
    import subsolo_casad_3011 as SC
    import vetor_2511 as V
    import terreo_casaa_2511g as G
    jan, reg = SC._reg(img, s, o, r, folga=2)
    xs, ys = V.coords(jan, s, o)
    zona = ((xs[None, :] >= rotulo[0]) & (xs[None, :] <= rotulo[2]) & (ys[:, None] >= rotulo[1]) & (ys[:, None] <= rotulo[3]))
    a_rot, cor = V.letras(reg, zona, dif=60.0, escala=s, area_min=0.8, piso_dif=0.0)
    a = (G._pena(jan, s, o, r, lados, pena) if lados else V.cob([V.ret(*r)], jan, s, o))[..., None]
    novo = reg * (1 - a) + SC._fonte(img, jan, s, d) * a
    novo = novo * (1 - a_rot[..., None]) + cor * a_rot[..., None]
    return SC._por(img, jan, novo)


def _pintas(img, s, o, r, lim=28.0):
    """As pintas claras (px muito mais claros que a mediana em volta) do retângulo r saem (inpaint)."""
    import subsolo_casad_3011 as SC
    import vetor_2511 as V
    jan, reg = SC._reg(img, s, o, r, folga=2)
    u8 = np.clip(reg, 0, 255).astype(np.uint8)
    g = cv2.cvtColor(u8, cv2.COLOR_BGR2GRAY).astype(np.float32)
    k = max(3, int(round(2.5 * s)) | 1)
    m = ((g - cv2.medianBlur(g.astype(np.uint8), k).astype(np.float32)) > lim).astype(np.uint8)
    m = cv2.dilate(m, np.ones((3, 3), np.uint8)) * (V.cob([V.ret(*r)], jan, s, o) > 0.5).astype(np.uint8)
    if not m.any():
        return img
    out = cv2.inpaint(u8, m, max(2, int(round(1.0 * s))), cv2.INPAINT_TELEA).astype(np.float32)
    return SC._por(img, jan, out)


# Adega (itens 47 e 22, R4, R22, O4, M16): o piso entre as duas estantes de garrafas (com as bordas rasgadas e as faixas
# cinza) refeito inteiro no travertino da circulação, o rótulo por cima; a frente de vidro (fios azul-claros com a falha
# de 2175 a 2185) vira duas folhas de correr contínuas, de vidro claro com o fio preto fino; a bancada de granito marrom
# acima (e a peça bege ao lado) sem o contorno cinza (a parede encosta nelas) e sem as pintas brancas.
ADEGA = dict(piso=((2105.7, 775.1, 2192.7, 817.2), (0.0, 48.0), (2118.0, 779.0, 2182.0, 811.0)),
             faixa=((2081.0, 817.2, 2216.2, 820.6), (0.0, 8.0)),
             folhas=[(2081.6, 817.3, 2150.5, 818.9), (2147.0, 818.9, 2216.0, 820.5)],
             parede=[(2082.7, 742.0, 2216.8, 743.6), (2216.1, 706.5, 2216.8, 743.6)],
             topo=((2082.7, 707.3, 2127.6, 708.9), (0.0, 3.0)),
             granito=(2127.6, 708.8, 2216.1, 742.0))


def adega(img, s=1.0, o=(0.0, 0.0), q=ADEGA):
    import subsolo_casad_3011 as SC
    img = _copia_rotulo(img, s, o, *q["piso"])
    img = SC._copia(img, s, o, *q["faixa"])
    for f in q["folhas"]:
        img = _contorno(img, s, o, f, JAN["vidro"], 0.3, (38.0, 36.0, 36.0))
        ym = (f[1] + f[3]) / 2
        img = SC._pinta(img, s, o, [(f[0] + 0.3, ym - 0.15, f[2] - 0.3, ym + 0.15)], JAN["meio"])
    img = SC._copia(img, s, o, *q["topo"])
    img = SC._pinta(img, s, o, q["parede"], PAREDE)
    return _pintas(img, s, o, q["granito"])


# Escritório (itens 40, 5 e 22, R4, R23): as duas portas de correr de vidro para a circulação (fios cinza quase sumindo)
# redesenhadas no vidro claro com o fio preto fino, no vão da parede (982,8 a 1040,2 e 1062,5 a 1125,4); o travertino
# veiado volta nos retalhos lisos dos lados da poltrona (sem mexer nela) e na borda rasgada da sombra da cortina.
POLTRONA = [(2389.0, 1115.0), (2412.0, 1121.5), (2427.5, 1135.5), (2426.5, 1150.5), (2418.0, 1166.0), (2402.0, 1175.5),
            (2383.5, 1175.0), (2368.5, 1166.0), (2363.5, 1147.0), (2371.5, 1126.5)]
ESCRITORIO = dict(
    apaga=[((2279.8, 982.8, 2290.2, 1042.6), (12.0, 0.0)), ((2279.8, 1061.0, 2290.2, 1125.4), (12.0, 0.0)),
           ((2279.6, 1125.3, 2283.0, 1127.6), (-4.0, 0.0))],
    portas=[(2283.6, 982.8, 2286.6, 1040.2), (2283.6, 1062.5, 2286.6, 1125.4)],
    remendos=[((2418.0, 1119.0, 2451.0, 1163.0), (0.0, -42.0)), ((2349.0, 1142.0, 2365.0, 1179.0), (0.0, -32.0)),
              ((2365.0, 1160.0, 2390.0, 1180.0), (-22.0, 0.0))],
    cortina=((2453.5, 952.0, 2461.2, 1186.0), (-7.0, 0.0)))


def escritorio(img, s=1.0, o=(0.0, 0.0), q=ESCRITORIO):
    import subsolo_casad_3011 as SC
    for r, d in q["apaga"]:
        img = SC._copia(img, s, o, r, d, lados="tb", pena=0.6)
    for f in q["portas"]:
        img = _contorno(img, s, o, f, JAN["vidro"], 0.35, (38.0, 36.0, 36.0))
        xm = (f[0] + f[2]) / 2
        img = SC._pinta(img, s, o, [(xm - 0.15, f[1] + 0.35, xm + 0.15, f[3] - 0.35)], JAN["meio"])
    for r, d in q["remendos"]:
        img = _copia_m(img, s, o, r, d, fora=[POLTRONA])
    return SC._copia(img, s, o, *q["cortina"], lados="l", pena=0.8)


def _anel(img, s, o, c, r0, r1, dr, dy_max=1e9):
    """O anel em volta de um objeto redondo (raio r0 a r1 do centro c) recebe o piso de logo fora dele (o mesmo ângulo,
    dr unidades mais longe), com a emenda suave nas duas beiras."""
    import subsolo_casad_3011 as SC
    import vetor_2511 as V
    jan, reg = SC._reg(img, s, o, (c[0] - r1, c[1] - r1, c[0] + r1, c[1] + r1), folga=3)
    xs, ys = V.coords(jan, s, o)
    X, Y = np.meshgrid(xs, ys)
    dx, dy = X - c[0], Y - c[1]
    r = np.hypot(dx, dy) + 1e-6
    k = (r + dr) / r
    mx = ((c[0] + dx * k - o[0]) * s - 0.5).astype(np.float32)
    my = ((c[1] + dy * k - o[1]) * s - 0.5).astype(np.float32)
    src = cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    a = (np.clip((r - r0) / 0.6, 0, 1) * np.clip((r1 - r) / 1.5, 0, 1) * np.clip((dy_max - dy) / 2.0, 0, 1))
    a = a.astype(np.float32)[..., None]
    return SC._por(img, jan, reg * (1 - a) + src * a)


def _toalheiro(img, s, o, x_parede, y0, y1, c=None):
    """Um toalheiro de barra cromada em pé, junto à parede da direita (face em x_parede), de y0 a y1, com as duas hastes."""
    import subsolo_casad_3011 as SC
    import subsolo_casae_0112 as E1
    c = c or E1.CROMO
    xb0, xb1 = x_parede - 3.9, x_parede - 2.7
    for r0, r1 in (((xb0 - 0.3, y0 - 0.3, xb1 + 0.3, y1 + 0.3), (xb0, y0, xb1, y1)),
                   ((xb1, y0 + 0.6 - 0.3, x_parede, y0 + 2.0 + 0.3), (xb1, y0 + 0.6, x_parede, y0 + 2.0)),
                   ((xb1, y1 - 2.0 - 0.3, x_parede, y1 - 0.6 + 0.3), (xb1, y1 - 2.0, x_parede, y1 - 0.6))):
        img = SC._pinta(img, s, o, [r0], c["borda"])
        img = SC._pinta(img, s, o, [r1], c["cromo"])
    return SC._pinta(img, s, o, [(xb0 + 0.2, y0 + 0.4, xb0 + 0.55, y1 - 0.4)], c["brilho"])


# Hall de entrada (itens 49 e 22, R1, R4, R23, O9): a folha da pivotante aberta (2361,9 a 2520,2) num tom só (o de
# fora); o remendo cinza e a faixa clara em volta do banco, o pontinho sob a folha, o halo em volta do vaso com a planta e
# o remendo em volta da seta da entrada saem (o piso de logo ao lado, sem mexer nas peças); as lascas brancas nas pontas
# do X; o toco da pivotante reto (sem o calombo) e a folha de vidro de baixo encostada nele; o canto de vidro em L limpo.
SETA = [(2502.2, 1408.0), (2522.9, 1395.9), (2522.9, 1420.1)]
HALL = dict(
    folha=(2361.9, 1368.8, 2520.2, 1372.8), amostra=(2495.0, 1369.9, 2515.0, 1371.7),
    copias=[((2283.0, 1358.0, 2405.0, 1368.7), (0.0, 16.0), "lrb"), ((2265.5, 1358.0, 2283.5, 1368.7), (0.0, 30.0), "lb"),
            ((2404.5, 1358.0, 2422.5, 1368.7), (0.0, 45.0), "rb"), ((2265.5, 1328.6, 2271.6, 1358.2), (-6.0, 0.0), "l"),
            ((2414.0, 1373.2, 2418.5, 1375.4), (-5.0, 0.0), "lrtb"),
            ((2488.0, 1487.5, 2491.0, 1496.6), (4.0, 0.0), "r"),
            ((2475.4, 1496.3, 2479.65, 1498.9), (0.0, 4.0), "lb"), ((2484.15, 1496.3, 2490.5, 1498.9), (0.0, 4.0), "rb"),
            ((2479.65, 1496.3, 2484.15, 1499.6), (0.0, 6.0), ""),
            ((2479.8, 1576.0, 2484.1, 1583.3), (0.0, -8.0), ""), ((2477.0, 1579.4, 2484.1, 1583.3), (-8.0, 0.0), "")],
    parede=[(2476.1, 1486.8, 2488.0, 1496.4)],
    preto=[(2483.75, 1579.4, 2484.1, 1583.3), (2479.8, 1582.95, 2484.1, 1583.3)],
    claro=[((2222.0, 1326.8, 2234.0, 1333.0), (10.0, 4.0)), ((2222.0, 1544.0, 2234.0, 1551.0), (10.0, -4.0)),
           ((2484.1, 1575.5, 2488.2, 1585.6), (5.0, 0.0)), ((2476.5, 1583.3, 2488.2, 1587.8), (0.0, 5.0))],
    escuro=[((2472.8, 1559.5, 2478.0, 1567.0), (0.0, -8.0))],
    seta=((2495.5, 1390.5, 2532.0, 1426.0), (0.0, 40.0)),
    vaso=((2359.0, 1543.0), 23.6, 29.0, 6.0, 2.0),
    marca=((2344.5, 1572.6, 2372.5, 1577.4), (30.0, 0.0)))


def hall(img, s=1.0, o=(0.0, 0.0), q=HALL):
    import subsolo_casad_3011 as SC
    cor = SC._cor_amostra(img, s, o, q["amostra"])
    img = _contorno(img, s, o, q["folha"], cor, 0.35, (38.0, 36.0, 36.0))
    for r, d, lados in q["copias"]:
        img = SC._copia(img, s, o, r, d, lados=lados, pena=0.8)
    img = SC._pinta(img, s, o, q["parede"], PAREDE)
    img = SC._pinta(img, s, o, q["preto"], (38.0, 36.0, 36.0))
    for r, d in q["claro"]:
        img = _limpa(img, s, o, r, d, "claro", 14.0)
    for r, d in q["escuro"]:
        img = _limpa(img, s, o, r, d, "escuro", 18.0)
    img = _copia_m(img, s, o, *q["seta"], fora=[SETA])
    img = SC._copia(img, s, o, *q["marca"], lados="lrtb", pena=0.8)
    return _anel(img, s, o, *q["vaso"])


# Lavabo (item 26, R22, R23, O12): o toalheiro borrado vira uma barra cromada nítida; a emenda de tom da bancada (x 2355)
# sai; os tracinhos sobre a borda da bancada, a mancha cinza e a marca junto à parede da direita saem; o halo em volta da
# bacia sai (sem mexer nela); a face de baixo do toco de parede sobre a soleira reta, sem o halo branco.
BACIA = [(2432.6, 1318.8), (2432.6, 1297.0), (2434.7, 1291.2), (2438.8, 1288.3), (2443.9, 1287.5), (2449.2, 1288.3),
         (2453.3, 1291.2), (2455.4, 1297.0), (2455.4, 1318.8)]
LAVABO = dict(
    toalha=((2465.8, 1219.0, 2474.5, 1259.0), (-8.0, 0.0)), barra=(2474.5, 1222.5, 2256.0 + 0.0),
    tom=((2355.0, 1293.4, 2399.8, 1317.9), (2326.0, 1296.0, 2353.0, 1315.0)),
    escuro=[((2300.0, 1290.3, 2402.0, 1294.1), (0.0, -4.0)), ((2433.3, 1230.3, 2438.2, 1234.2), (5.0, 0.0)),
            ((2471.6, 1286.8, 2474.6, 1296.2), (-4.0, 0.0))],
    bacia=((2429.5, 1284.0, 2459.0, 1320.0), (-26.0, 0.0)),
    parede=[(2283.7, 1210.8, 2296.4, 1212.3)],
    halo=((2282.6, 1204.5, 2283.75, 1212.6), (-4.0, 0.0)))


def lavabo(img, s=1.0, o=(0.0, 0.0), q=LAVABO):
    import subsolo_casad_3011 as SC
    img = SC._copia(img, s, o, *q["toalha"], lados="l", pena=0.8)
    img = _toalheiro(img, s, o, 2474.5, 1222.5, 1256.0)
    img = _tom(img, s, o, *q["tom"])
    for r, d in q["escuro"]:
        img = _limpa(img, s, o, r, d, "escuro", 16.0)
    img = _copia_m(img, s, o, *q["bacia"], fora=[BACIA])
    img = SC._pinta(img, s, o, q["parede"], PAREDE)
    return SC._copia(img, s, o, *q["halo"], lados="l", pena=0.5)


def _cristas(img, s, o, r, larg=4.5, d=(0.0, -9.0)):
    """Na faixa r da cortina, os fiapos cinza finos que sobem das ondas (os restos do desenho antigo) viram o piso de logo
    acima: o cinza da cortina (pouco saturado) aberto por um elemento horizontal de `larg` unidades fica (as ondas, largas);
    o que a abertura tira (os fiapos estreitos) recebe o piso deslocado d."""
    import subsolo_casad_3011 as SC
    import vetor_2511 as V
    jan, reg = SC._reg(img, s, o, r, folga=2)
    sat = reg.max(2) - reg.min(2)
    L = reg.mean(2)
    m = ((sat < 22) & (L > 115) & (L < 228)).astype(np.uint8) * (V.cob([V.ret(*r)], jan, s, o) > 0.5).astype(np.uint8)
    k = max(3, int(round(larg * s)))
    aberto = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((1, k), np.uint8))
    tira = ((m > 0) & (aberto == 0)).astype(np.uint8)
    tira = cv2.dilate(tira, np.ones((3, 3), np.uint8)).astype(np.float32)
    a = (cv2.GaussianBlur(tira, (0, 0), 0.7) * V.cob([V.ret(*r)], jan, s, o))[..., None]
    return SC._por(img, jan, reg * (1 - a) + SC._fonte(img, jan, s, d) * a)


# Fachada de vidro de baixo do living e a cortina (itens 53 e 54, R23): as duas folhas da esquerda (1586,6 a 1707,3 e
# 1712,7 a 1835,5), só fios cinza, no estilo das duas da direita (o vidro claro com o fio preto fino e a linha do meio);
# o piso de fora (o Bege Bahia) a partir da folha mais baixa (1558,6) em toda a fachada, sem a mancha branca nem o
# travertino que passava do vidro; as manchas sob os montantes e no canto saem; os fiapos cinza que subiam das ondas da
# cortina (a crista serrilhada) e os halos sobre o tapete saem.
FACHADA = dict(
    folhas=[(1586.6, 1554.2, 1707.3, 1558.3), (1712.7, 1551.2, 1835.5, 1555.3)],
    fora=((1586.6, 1558.6, 2091.0, 1566.5), (0.0, 9.0)),
    copias=[((1577.5, 1556.7, 1586.6, 1562.2), (0.0, 8.0), "lrb"), ((1725.5, 1532.8, 1734.0, 1536.0), (0.0, -4.0), "lrt"),
            ((1743.0, 1532.8, 1751.0, 1536.0), (0.0, -4.0), "lrt")],
    limpa=[((1834.0, 1554.8, 1842.5, 1558.8), (7.0, 0.0)), ((1705.0, 1556.0, 1714.0, 1558.8), (9.0, 0.0))],
    cristas=(1588.0, 1530.5, 2091.0, 1544.0))


def fachada_living(img, s=1.0, o=(0.0, 0.0), q=FACHADA):
    import subsolo_casad_3011 as SC
    for r, d, lados in q["copias"]:
        img = SC._copia(img, s, o, r, d, lados=lados, pena=0.6)
    img = SC._copia(img, s, o, *q["fora"], lados="b", pena=1.0)
    for r, d in q["limpa"]:
        img = _limpa(img, s, o, r, d, "escuro", 18.0)
        img = _limpa(img, s, o, r, d, "claro", 18.0)
    for f in q["folhas"]:
        img = _contorno(img, s, o, f, (224.0, 224.0, 222.0), 0.4, (38.0, 36.0, 36.0))
        ym = (f[1] + f[3]) / 2
        img = SC._pinta(img, s, o, [(f[0] + 0.4, ym - 0.15, f[2] - 0.4, ym + 0.15)], (172.0, 170.0, 168.0))
    return img


# A varanda (item 14, R29): as caixas de Bege Bahia de outro tom em volta do mobiliário (os remendos das trocas de móveis:
# mesas redondas, poltronas, mesa gota, banco, faixas do sofá) apareciam como retângulos de borda reta. Antes das manchas
# (`bege_manchas`), o Bege de cada zona é nivelado: cada px do Bege (perto do tom dele, sem os móveis nem as sombras) é
# dividido pela média local do Bege em volta (σ 4 unidades, só sobre o Bege) e multiplicado pelo tom; o grão fica, a
# diferença de tom das caixas some; depois as manchas entram iguais em toda a varanda.
NIVEL = dict(zonas=[(1250.0, 1195.0, 1545.0, 1515.0), (1325.0, 865.0, 1505.0, 1000.0), (1325.0, 1040.0, 1505.0, 1180.0),
                    (1198.0, 1468.0, 1246.0, 1510.0)],
             de_max=6.5, sigma=4.0, beira=0.8)


def bege_nivel(img, s=1.0, o=(0.0, 0.0), q=NIVEL):
    import subsolo_casad_3011 as SC
    for z in q["zonas"]:
        jan, reg = SC._reg(img, s, o, z, folga=0)
        if reg.size == 0:
            continue
        lab = cv2.cvtColor(np.clip(reg / 255.0, 0, 1).astype(np.float32), cv2.COLOR_BGR2LAB)
        cand = (lab[..., 0] > 78) & (lab[..., 0] < 95)
        tom = np.median(lab[cand], axis=0) if cand.any() else np.median(lab.reshape(-1, 3), axis=0)
        m = (np.linalg.norm(lab - tom[None, None], axis=2) < q["de_max"]).astype(np.uint8)
        r = max(1, int(round(q["beira"] * s)))
        m = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))).astype(np.float32)
        sg = q["sigma"] * s
        num = cv2.GaussianBlur(reg * m[..., None], (0, 0), sg)
        den = cv2.GaussianBlur(m, (0, 0), sg)[..., None]
        media = num / np.maximum(den, 1e-3)
        tom_bgr = cv2.cvtColor(tom[None, None].astype(np.float32), cv2.COLOR_LAB2BGR)[0, 0] * 255.0
        novo = np.clip(reg * (tom_bgr / np.maximum(media, 1.0)), 0, 255)
        a = (cv2.GaussianBlur(m, (0, 0), max(0.5, 0.5 * q["beira"] * s)) * m)[..., None]
        img = SC._por(img, jan, reg * (1 - a) + novo * a)
    return img


# Restos soltos (R13/M17, M25, R24): os pontinhos brancos da chapa de Dekton da ilha gourmet (os dois lados do cooktop);
# o fio claro na beira das pastilhas do spa e o fio escuro em volta da borda de fora (fica só a troca de tom entre a
# borda e o deck); a lasca branca na grama junto à primeira ripa da entrada.
def restos(img, s=1.0, o=(0.0, 0.0)):
    import subsolo_casad_3011 as SC
    for r in ((1170.0, 703.0, 1346.5, 778.0), (1389.0, 703.0, 1445.0, 778.0)):
        img = _pintas(img, s, o, r, lim=16.0)
    img = _limpa(img, s, o, (978.0, 1275.4, 1133.0, 1277.6), (0.0, 2.5), "claro", 10.0)
    for r, d in (((959.4, 1110.0, 962.8, 1297.2), (3.2, 0.0)), ((1148.3, 1110.0, 1151.7, 1297.2), (-3.2, 0.0)),
                 ((959.4, 1294.0, 1151.7, 1297.2), (0.0, -3.2))):
        img = _limpa(img, s, o, r, d, "escuro", 25.0)
    return img


def grama_lasca(img, s=1.0, o=(0.0, 0.0)):
    import subsolo_casad_3011 as SC
    return SC._copia(img, s, o, (2487.8, 995.0, 2492.4, 998.0), (0.0, 6.0), lados="lrb", pena=0.6)



# A segunda passada nas pintas brancas do granito acima da adega (a primeira, com o limiar 28, deixou as pintas menores):
# limiar 12, a mediana em 4 unidades.
def granito_pintas(img, s=1.0, o=(0.0, 0.0)):
    import subsolo_casad_3011 as SC
    import vetor_2511 as V
    r = ADEGA["granito"]
    jan, reg = SC._reg(img, s, o, r, folga=2)
    u8 = np.clip(reg, 0, 255).astype(np.uint8)
    g = cv2.cvtColor(u8, cv2.COLOR_BGR2GRAY).astype(np.float32)
    k = max(3, int(round(4.0 * s)) | 1)
    m = ((g - cv2.medianBlur(g.astype(np.uint8), k).astype(np.float32)) > 12.0).astype(np.uint8)
    m = cv2.dilate(m, np.ones((3, 3), np.uint8)) * (V.cob([V.ret(*r)], jan, s, o) > 0.5).astype(np.uint8)
    if not m.any():
        return img
    out = cv2.inpaint(u8, m, max(2, int(round(1.0 * s))), cv2.INPAINT_TELEA).astype(np.float32)
    return SC._por(img, jan, out)

REG_ELEV = (1880.0, 680.0, 2060.0, 870.0)
ITENS = {"elevador": REG_ELEV, "elevador_tocos": REG_ELEV, "elevador_shaft": REG_ELEV,
         "bege_manchas": (900.0, 350.0, 1550.0, 1600.0), "escada_transparente": (1880.0, 900.0, 2200.0, 1100.0),
         "bh_porta": (1280.0, 470.0, 1470.0, 600.0), "bh_janela": (1260.0, 470.0, 1420.0, 560.0),
         "bh_box": (1240.0, 470.0, 1400.0, 610.0), "bh_chuveiro": (1200.0, 520.0, 1340.0, 610.0),
         "lavabo_g_janela": (1060.0, 470.0, 1220.0, 560.0), "lavabo_g_restos": (980.0, 490.0, 1160.0, 600.0),
         "coz_folha": (1540.0, 600.0, 1640.0, 780.0), "coz_restos": (1850.0, 760.0, 1960.0, 830.0),
         "gas_descoberta": (1930.0, 410.0, 2230.0, 570.0), "dce_wcdce": (2210.0, 470.0, 2500.0, 820.0),
         "adega": (2070.0, 700.0, 2230.0, 870.0), "granito_pintas": (2070.0, 700.0, 2230.0, 870.0), "escritorio": (2270.0, 940.0, 2480.0, 1200.0),
         "hall": (2210.0, 1320.0, 2540.0, 1600.0), "lavabo": (2270.0, 1190.0, 2490.0, 1330.0),
         "fachada_living": (1570.0, 1500.0, 2110.0, 1600.0), "bege_nivel": (1195.0, 860.0, 1550.0, 1520.0),
         "restos": (950.0, 690.0, 1460.0, 1310.0), "grama_lasca": (2440.0, 950.0, 2540.0, 1040.0),
         **{n: (r[0] - 40.0, r[1] - 40.0, r[2] + 40.0, r[3] + 40.0) for n, r in SOLEIRAS.items()}}
ORDEM = ["elevador", "elevador_tocos", "elevador_shaft", "bege_nivel", "bege_manchas", "escada_transparente",
         "bh_porta", "bh_janela", "bh_box", "bh_chuveiro", "lavabo_g_janela", "lavabo_g_restos",
         "coz_folha", "coz_restos", "gas_descoberta", "dce_wcdce",
         "adega", "granito_pintas", "escritorio", "hall", "lavabo", "fachada_living", "restos", "grama_lasca"] + list(SOLEIRAS)


def item(img, nome, s=1.0, origem=(0.0, 0.0)):
    return globals()[nome](img, s, origem)


def main(so=None):
    c, pav = PLANTA.split("_")
    nomes = [n for n in ORDEM if not so or n in so]
    base = cv2.imread(str(EP.PROJ / EP.PLANTAS[PLANTA][0]))
    for f in EP.PLANTAS[PLANTA]:
        im = cv2.imread(str(EP.PROJ / f))
        for nome in nomes:
            im = item(im, nome)
        cv2.imwrite(str(EP.PROJ / f), im)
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
