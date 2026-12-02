"""Os tracejados das outras plantas no padrão da Casa E Térreo (02/12, "corrija os tracejados das outras plantas no
mesmo padrão").

O padrão (`terreo_casae_0112f._x_unico`, o X único da Casa C e da área descoberta e do hall da Casa E):
- o X dos vazios de canto a canto do piso (um só), as linhas de projeção e os retângulos de claraboia e de pergolado;
- traço fino (0,6 unidade), traços de 6 e vãos de 4, cheios nas pontas;
- cinza claro: 172 no piso claro, 200 no piso escuro (grama, granito, madeira escura, pavimento);
- as linhas param só junto ao rótulo (2 unidades de cada linha do texto) e nos objetos (vasos, plantas, móveis,
  vidros, guarda-corpos);
- os traços velhos (claros no piso escuro ou escuros no piso claro, grossos, longos, em pedaços) saem com o piso de
  logo ao lado, e os restos deles (nas soleiras, nas paredes, nos cantos) também.

Cada planta tem a sua lista em `PLANOS`; cada tracejado é um dicionário com a geometria (as linhas novas e as velhas, o
piso, o que fica fora, os objetos, o rótulo) e o tom, e opcionalmente `copias` (os restos fora do piso: r, d, lados,
pena), feitas antes. Final(is), prancha e 12K A e B, pelo registro local de cada tracejado.

  python3 tracejados_0212.py D_Terreo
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
import terreo_casae_0112f as XU                  # noqa: E402

DZS = json.loads((EP.PROJ / "POE642_Book/checklist/dados/doze_k.json").read_text())

# o traço do padrão; os tons por fundo
BASE = dict(meia=1.8, perto=5.0, folga_rot=2.0, larg=0.6, traco=6.0, vao=4.0, fora=[], objetos=[], bordas=[],
            desl=((0.0, 4.0), (0.0, -4.0), (4.0, 0.0), (-4.0, 0.0), (0.0, 6.0), (0.0, -6.0), (6.0, 0.0), (-6.0, 0.0),
                  (0.0, 8.0), (0.0, -8.0), (8.0, 0.0), (-8.0, 0.0)))
CLARO = dict(cor=(172.0, 172.0, 172.0), traco_claro=False, lim_traco=175.0, texto_claro=False, lim_texto=130.0)
ESCURO = dict(cor=(200.0, 200.0, 200.0), traco_claro=True, lim_traco=145.0, texto_claro=True, lim_texto=150.0)


# piso de tábuas horizontais: o piso de logo ao lado vem primeiro do lado (a mesma tábua), depois de cima/baixo;
# as diagonais por último (o canto encostado no rótulo)
DESL_TABUA = ((4.0, 0.0), (-4.0, 0.0), (6.0, 0.0), (-6.0, 0.0), (0.0, 4.0), (0.0, -4.0), (8.0, 0.0), (-8.0, 0.0),
              (0.0, 6.0), (0.0, -6.0), (0.0, 8.0), (0.0, -8.0), (-4.0, -4.0), (4.0, -4.0))


# o pergolado da Casa A (Térreo, entre a prainha e a varanda): a moldura (topo em y 878,5 e o lado esquerdo em x 1219,5)
# e os 12 retângulos das vigas (4 colunas x 3 fileiras); embaixo (y 1206) e à direita (x 1512) a grade termina na borda
# sólida do piso, sem linha tracejada
_PA_X = ((1231.5, 1293.5), (1305.5, 1366.5), (1378.5, 1439.5), (1451.5, 1512.5))
_PA_Y = ((890.5, 988.5), (1000.5, 1097.5), (1109.5, 1206.0))
_PA_LIN = [((1219.5, 878.5), (1512.5, 878.5)), ((1219.5, 878.5), (1219.5, 1206.0))]
for _xa, _xb in _PA_X:
    for _ya, _yb in _PA_Y:
        _PA_LIN.append(((_xa, _ya), (_xb, _ya)))
        if _yb < 1206.0:
            _PA_LIN.append(((_xa, _yb), (_xb, _yb)))
        _PA_LIN.append(((_xa, _ya), (_xa, _yb)))
        if _xb < 1512.5:
            _PA_LIN.append(((_xb, _ya), (_xb, _yb)))
_PA_REJ = 8.7       # o rejunte da prainha: o piso de logo ao lado vem um rejunte inteiro adiante


def _perp(linhas, dists):
    """Os deslocamentos na perpendicular de cada linha (para cada distância, dos dois lados)."""
    out = []
    for d in dists:
        for (ax, ay), (bx, by) in linhas:
            n = float(np.hypot(bx - ax, by - ay))
            nx, ny = -(by - ay) / n, (bx - ax) / n
            out += [(nx * d, ny * d), (-nx * d, -ny * d)]
    return tuple(out)


def ret_linhas(x0, y0, x1, y1, lados="tblr"):
    """As linhas de um retângulo tracejado (t: topo, b: base, l: esquerda, r: direita)."""
    L = {"t": ((x0, y0), (x1, y0)), "b": ((x0, y1), (x1, y1)), "l": ((x0, y0), (x0, y1)), "r": ((x1, y0), (x1, y1))}
    return [L[k] for k in lados]


def x_linhas(x0, y0, x1, y1):
    return [((x0, y0), (x1, y1)), ((x1, y0), (x0, y1))]


def grade(xs, y0, y1):
    """As linhas de uma fileira de retângulos (pares de x) entre y0 e y1."""
    return [ln for a, b in xs for ln in ret_linhas(a, y0, b, y1)]


# D Térreo: as 9 vagas (projeções) da garagem e do gramado, pelos centros medidos das linhas velhas
_DT3_X = [(2676.09, 2717.81), (2729.83, 2771.61), (2783.38, 2825.27), (2837.17, 2878.92), (2890.74, 2932.66),
          (2944.56, 2986.28), (2998.23, 3040.09), (3051.95, 3093.83), (3105.72, 3147.39)]
_DT4_X = [(2676.04, 2717.80), (2729.79, 2771.65), (2783.40, 2825.32), (2837.15, 2878.95), (2890.85, 2932.70),
          (2944.55, 2986.30), (2998.22, 3040.04), (3051.76, 3093.68), (3105.67, 3147.45)]
_DT5A = [((775.0, 1702.5), (879.0, 1702.5)), ((775.0, 1726.5), (879.0, 1726.5))]
_DT5B = [((888.0, 1702.5), (947.0, 1702.5)), ((888.0, 1726.5), (947.0, 1726.5))]

# B Térreo: o pergolado (as vigas tracejadas): a de cima, as 6 verticais entre as de cima e de baixo, a de baixo sobre a
# borda; e as 4 verticais sobre o jardim (pares de linhas a 12 unidades)
_PB_LIN = ([((2540.0, 1182.5), (2849.5, 1182.5)), ((2849.5, 1182.5), (2849.5, 1194.5))]
           + [((a, 1194.5), (b, 1194.5)) for a, b in ((2542.0, 2591.5), (2603.5, 2677.0), (2689.0, 2762.5),
                                                       (2774.5, 2849.5))]
           + [((x, 1194.5), (x, 1278.0)) for x in (2591.5, 2603.5, 2677.0, 2689.0, 2762.5, 2774.5)]
           + [((a, 1278.0), (b, 1278.0)) for a, b in ((2542.0, 2591.5), (2603.5, 2677.0), (2689.0, 2700.0))]
           + [((2530.0, 1290.0), (2700.0, 1290.0))])
_PB_JARDIM = [((x, 1190.0), (x, 1278.0)) for x in (2420.5, 2432.5, 2506.5, 2518.5)]

PLANOS = {
    "D_Terreo": {
        # a área descoberta: o X de canto a canto do piso (o velho parava em x 2347, a 30 de parede da direita), até o
        # rótulo; para nas duas folhas de vidro de cima; os restos do X velho na parede de cima e na de baixo e os
        # pontinhos junto às folhas saem
        "area_descoberta": dict(
            ESCURO, linhas=x_linhas(2194.0, 567.0, 2377.0, 676.0),
            velhas=[((2194.0, 567.0), (2347.3, 676.0)), ((2346.5, 567.0), (2193.2, 676.0))],
            piso=(2194.0, 567.0, 2377.0, 676.0),
            objetos=[(2200.0, 566.0, 2207.0, 611.0), (2290.0, 566.0, 2296.5, 611.0)],
            rotulo=(2224.0, 619.0, 2337.0, 639.0), texto=(2227.0, 621.0, 2334.0, 636.0),
            copias=[((2340.0, 562.0, 2354.0, 567.0), (-12.0, 0.0), "lr", 1.0),
                    ((2340.0, 676.0, 2354.0, 680.0), (-12.0, 0.0), "lr", 1.0),
                    ((2206.4, 588.4, 2208.6, 590.6), (4.0, 0.0), "", 0.5),
                    ((2200.4, 611.4, 2202.6, 613.6), (0.0, 4.0), "", 0.5)]),
        # o jardim: o X inteiro (o velho sumia sob a planta de cima e parava longe dela), parando nas plantas e no
        # rótulo; os pontinhos à esquerda do rótulo saem
        "jardim": dict(
            ESCURO, lim_traco=105.0, linhas=x_linhas(2617.0, 1212.0, 2699.5, 1329.0),
            velhas=[((2617.5, 1212.0), (2625.5, 1223.5)), ((2636.0, 1238.5), (2678.5, 1299.0)),
                    ((2695.3, 1323.0), (2699.6, 1329.0)), ((2698.1, 1212.0), (2616.2, 1329.0))],
            piso=(2617.0, 1212.0, 2699.5, 1329.0), verde=dict(lim=6.0, area=40.0, folga=1.0),
            rotulo=(2636.0, 1240.0, 2687.0, 1257.0), texto=(2638.6, 1242.0, 2684.0, 1252.8),
            copias=[((2634.2, 1245.2, 2636.2, 1247.2), (0.0, 4.0), "", 0.5),
                    ((2635.2, 1253.2, 2637.2, 1255.2), (-4.0, 0.0), "", 0.5)]),
        # as 9 vagas da garagem e as 9 do gramado: os mesmos retângulos, no traço fino
        "garagem": dict(
            ESCURO, lim_traco=130.0, linhas=grade(_DT3_X, 362.69, 458.23), velhas=grade(_DT3_X, 362.69, 458.23),
            piso=(2668.0, 354.0, 3156.0, 467.0),
            rotulo=(2945.0, 460.0, 3034.0, 497.0), texto=(2948.0, 461.5, 3031.0, 495.0)),
        "gramado": dict(
            ESCURO, lim_traco=122.0, linhas=grade(_DT4_X, 810.38, 900.02), velhas=grade(_DT4_X, 810.38, 900.02),
            piso=(2668.0, 802.0, 3156.0, 908.0)),
        # o banho master: só as duas linhas de cada retângulo que ficam no piso (os lados ficavam na face das
        # paredes, clareando-as: as paredes voltam inteiras); a de baixo do vaso para nele e na sombra dele
        "banho_master_a": dict(
            CLARO, lim_traco=208.0, perto=3.0, linhas=_DT5A, velhas=_DT5A, piso=(775.0, 1694.0, 879.0, 1736.0),
            objetos=[(788.5, 1706.5, 805.5, 1723.5), (847.5, 1706.5, 865.5, 1723.5), (774.0, 1710.5, 792.0, 1718.5),
                     (862.0, 1710.5, 879.0, 1718.5)],
            copias=[((772.4, 1700.4, 775.0, 1728.6), (0.0, -30.0), "tb", 1.0),
                    ((879.0, 1700.4, 881.2, 1728.6), (0.0, -30.0), "tb", 1.0)]),
        "banho_master_b": dict(
            CLARO, lim_traco=208.0, perto=3.0, linhas=_DT5B, velhas=_DT5B, piso=(888.0, 1694.0, 947.0, 1736.0),
            objetos=[(902.0, 1709.0, 928.6, 1760.0)],
            copias=[((885.0, 1700.4, 888.0, 1728.6), (0.0, -30.0), "tb", 1.0),
                    ((947.0, 1700.4, 949.2, 1728.6), (0.0, -30.0), "tb", 1.0),
                    ((900.0, 1724.6, 906.3, 1728.4), (0.0, -5.0), "", 0.5)]),
    },
    "B_Subsolo": {
        # o shaft: o X velho, escuro e grosso, sai com o fundo branco liso; o X novo de canto a canto
        "shaft": dict(CLARO, fundo="auto", n_impar=True, linhas=x_linhas(1734.0, 534.0, 1821.0, 551.0),
                      velhas=x_linhas(1734.0, 534.0, 1821.0, 551.0), piso=(1734.0, 534.0, 1821.0, 551.0)),
    },
    "B_Terreo": {
        # o jardim de inverno: o X de canto a canto do gramado (o velho, branco e grosso, passava por cima das plantas e
        # começava 7 unidades para dentro à esquerda), parando nas plantas e no rótulo
        "jardim_inverno": dict(
            ESCURO, lim_traco=120.0, meia=2.2, linhas=x_linhas(2035.0, 736.5, 2240.0, 935.0),
            velhas=[((2042.0, 736.0), (2237.1, 934.0)), ((2237.05, 736.0), (2042.2, 934.0))],
            piso=(2035.0, 736.5, 2240.0, 935.0), verde=dict(lim=6.0, area=40.0, folga=1.0),
            rotulo=(2076.0, 811.0, 2196.0, 841.0), texto=(2079.0, 813.5, 2193.0, 838.8)),
        # os 3 shafts: fundo branco liso e o X novo
        "shaft_elevador": dict(CLARO, fundo="auto", n_impar=True, linhas=x_linhas(1734.0, 533.0, 1821.0, 552.0),
                               velhas=x_linhas(1734.0, 533.0, 1821.0, 552.0), piso=(1734.0, 533.0, 1821.0, 552.0)),
        "shaft_sala": dict(CLARO, fundo="auto", n_impar=True, linhas=x_linhas(1564.0, 742.0, 1591.0, 770.0),
                           velhas=x_linhas(1564.0, 742.0, 1591.0, 770.0), piso=(1564.0, 742.0, 1591.0, 770.0)),
        "shaft_living": dict(CLARO, fundo="auto", n_impar=True, linhas=x_linhas(1563.0, 1252.0, 1591.0, 1277.0),
                             velhas=x_linhas(1563.0, 1252.0, 1591.0, 1277.0), piso=(1563.0, 1252.0, 1591.0, 1277.0)),
        # o pergolado: as mesmas linhas, no traço fino; 172 no Bege, 200 na grama (o mesmo desenho dos traços nas duas)
        # (a linha de baixo fica na divisa do Bege com as pedrinhas: o traço velho sai copiando cada lado da divisa
        # do próprio lado, Bege de cima e pedrinha de baixo; para nas lâminas do brise e no pilar)
        "pergolado_bege": dict(CLARO, lim_traco=200.0, perto=2.5, linhas=_PB_LIN, velhas=_PB_LIN[:-1],
                               piso=(2530.0, 1176.0, 2700.0, 1292.0),
                               objetos=[(2512.0, 1178.0, 2541.0, 1196.5), (2349.0, 1189.0, 2541.8, 1278.0),
                                        (2545.0, 1279.5, 2567.0, 1296.0), (2528.0, 1279.5, 2544.5, 1296.0)],
                               bordas=[((2567.0, 1288.3, 2700.0, 1289.95), (0.0, -3.0), 205.0),
                                       ((2567.0, 1289.95, 2700.0, 1291.7), (0.0, 3.0), 180.0)]),
        "pergolado_grama": dict(ESCURO, lim_traco=120.0, perto=3.0, linhas=_PB_LIN, velhas=_PB_LIN,
                                piso=(2700.0, 1176.0, 2856.0, 1278.0)),
        "pergolado_jardim": dict(ESCURO, lim_traco=115.0, perto=3.0, linhas=_PB_JARDIM, velhas=_PB_JARDIM,
                                 piso=(2349.0, 1190.0, 2541.5, 1278.0), verde=dict(lim=6.0, area=40.0, folga=1.0),
                                 rotulo=(2440.0, 1240.0, 2504.0, 1277.0), texto=(2444.0, 1244.0, 2500.0, 1275.0)),
    },
    "C_Terreo": {
        # os jardins de inverno: o X de canto a canto (o do 1 não tinha o canto de cima à direita), até as 3 linhas do
        # rótulo; os pedaços do X velho que passavam por dentro do rótulo saem, ficando só as letras
        "jardim_inverno_2": dict(
            ESCURO, lim_traco=105.0, linhas=x_linhas(1892.0, 820.0, 2024.0, 919.5),
            velhas=[((1890.75, 818.0), (2024.77, 919.0)), ((2025.73, 818.0), (1889.19, 919.0))],
            piso=(1892.0, 820.0, 2024.0, 919.5), rotulo=(1920.0, 842.0, 2000.0, 893.0),
            texto=[(1925.0, 845.5, 1997.0, 860.0), (1928.0, 861.0, 1997.0, 874.5), (1930.0, 876.0, 1997.0, 889.5)],
            inpaint_rot=True, lim_texto=118.0, linhas_rot=3),
        "jardim_inverno": dict(
            ESCURO, lim_traco=105.0, linhas=x_linhas(1775.0, 934.0, 2024.5, 1193.0),
            velhas=[((1773.58, 934.0), (2025.76, 1192.0)), ((2025.05, 934.0), (1772.5, 1192.0))],
            piso=(1775.0, 934.0, 2024.5, 1193.0), rotulo=(1840.0, 988.0, 1972.0, 1024.0),
            texto=[(1846.0, 991.5, 1967.0, 1005.0), (1866.0, 1006.5, 1940.0, 1021.0)],
            inpaint_rot=True, lim_texto=125.0),
        # a área de serviço descoberta: o mesmo X, de canto a canto, agora até as 3 linhas do rótulo (parava a 9-12
        # unidades dele); para na fileira das portas de vidro
        "servico_descoberta": dict(
            ESCURO, lim_traco=140.0, linhas=x_linhas(2475.0, 67.0, 2705.5, 246.5),
            velhas=[((2474.92, 67.0), (2703.06, 243.0)), ((2705.72, 67.0), (2477.37, 243.0))],
            piso=(2475.0, 67.0, 2705.5, 246.5), objetos=[(2470.0, 99.5, 2710.0, 105.0)],
            rotulo=(2549.0, 154.0, 2637.0, 200.0), texto=(2553.0, 157.0, 2633.0, 197.5), linhas_rot=3),
        # os retângulos dos closets (sobre a madeira): o traço fino claro; o do master 1 encosta no rótulo embaixo
        "closet_master_1": dict(
            ESCURO, desl=DESL_TABUA, cinza_max=50.0, mesmo_lado=True, melhor=True, lim_traco=150.0, perto=2.5, linhas=ret_linhas(950.5, 410.5, 979.5, 488.2),
            velhas=ret_linhas(950.5, 410.5, 979.5, 488.2), piso=(944.0, 404.0, 986.0, 488.8),
            rotulo=(925.0, 488.8, 1005.0, 520.0), texto=(928.0, 488.9, 1002.0, 518.0),
            texto_claro=False, lim_texto=100.0, texto_px=100.0),
        "closet_master_2": dict(
            ESCURO, desl=DESL_TABUA, cinza_max=50.0, mesmo_lado=True, melhor=True, lim_traco=152.0, perto=2.5, linhas=ret_linhas(967.5, 867.5, 1039.5, 898.2),
            velhas=ret_linhas(967.5, 867.5, 1039.5, 898.2), piso=(961.0, 861.0, 1046.0, 902.5)),
        # o banho master 1: só a linha de baixo, no piso, parando no vidro e no vaso; os lados de cima e dos lados
        # ficavam na beira do piso, junto às paredes, e saem
        "banho_master_1": dict(
            CLARO, lim_traco=205.0, perto=2.5,
            linhas=[((750.0, 355.0), (895.0, 355.0))],
            velhas=[((750.0, 355.0), (895.0, 355.0))] + ret_linhas(750.5, 327.5, 894.5, 355.0, "tlr"),
            piso=(750.0, 327.0, 895.0, 358.5),
            objetos=[(829.0, 320.0, 831.8, 360.0), (852.5, 326.0, 873.0, 359.5), (758.0, 324.0, 773.0, 334.0)]),
        # o deck: os restos de traço cinza sobre as tábuas
        "deck": dict(
            CLARO, piso=(945.0, 1027.0, 1015.0, 1045.0), so_final=True,
            copias=[((993.5, 1029.3, 997.5, 1031.2), (-8.0, 0.0), "", 0.5),
                    ((947.5, 1040.6, 1013.5, 1043.0), (0.0, -2.6), "lr", 1.0)]),
    },
    "E_1Pavimento": {
        # o vazio sobre o hall: o X de canto a canto (o canto de baixo à esquerda no topo do bloco escuro), parando no
        # guarda-corpo de vidro; o trecho do guarda-corpo clareado pelo traço velho volta inteiro (copiado ao longo dele)
        "vazio_hall": dict(
            CLARO, lim_traco=200.0,
            linhas=[((2221.0, 1327.0), (2474.3, 1575.0)), ((2474.3, 1327.0), (2221.0, 1551.0))],
            velhas=[((2221.0, 1323.8), (2474.0, 1573.0)), ((2474.0, 1330.1), (2221.0, 1552.8))],
            piso=(2221.0, 1327.0, 2474.3, 1575.0), fora=[(2205.0, 1551.0, 2326.0, 1600.0)],
            objetos=[(2355.0, 1366.6, 2500.0, 1373.6)], faixa=6.0, faixa_borda=(2.0, 3.5, 1.0, 2.0),
            desl=((4.0, 0.0), (-4.0, 0.0), (0.0, 4.0), (0.0, -4.0), (6.0, 0.0), (-6.0, 0.0), (0.0, 6.0), (0.0, -6.0),
                  (8.0, 0.0), (-8.0, 0.0), (0.0, 8.0), (0.0, -8.0)),
            copias=[((2410.0, 1365.8, 2442.0, 1373.6), (-30.0, 0.0), "lr", 1.0)]),
        # o vazio sobre o jardim: o X de canto a canto do vão (as cunhas cinza junto à borda de cima eram o X velho,
        # 3 unidades acima)
        "vazio_jardim": dict(
            CLARO, lim_traco=185.0, perto=6.0, linhas=x_linhas(1876.0, 1051.0, 2218.5, 1122.0),
            velhas=[((1876.0, 1048.05), (2218.0, 1120.8)), ((2218.0, 1047.8), (1876.0, 1120.8))],
            piso=(1876.0, 1051.0, 2218.5, 1122.0)),
        # o banho master: a linha de projeção, nos dois cômodos, parando no vaso
        "banho_master": dict(
            CLARO, lim_traco=195.0, perto=2.0, meia=1.2, inpaint=True,
            linhas=[((1748.0, 788.3), (1819.5, 788.3)), ((1828.6, 788.3), (1945.0, 788.3))],
            velhas=[((1748.0, 788.3), (1945.0, 788.3))],
            piso=(1748.0, 779.0, 1945.0, 798.0), fora=[(1819.5, 770.0, 1828.6, 800.0)],
            objetos=[(1774.0, 780.0, 1796.5, 812.0)]),
        # a rouparia: o retângulo no traço fino, claro sobre a madeira, até o rótulo
        "rouparia": dict(
            ESCURO, lim_traco=160.0, perto=3.0,
            linhas=ret_linhas(2114.5, 755.5, 2162.5, 803.5), velhas=ret_linhas(2114.5, 755.5, 2162.5, 803.5),
            piso=(2106.0, 748.0, 2170.0, 806.5),
            rotulo=(2104.0, 764.0, 2166.0, 793.0), texto=(2106.0, 765.5, 2164.0, 791.5),
            texto_claro=False, lim_texto=110.0),
        # o shaft estreito: o X velho, quebrado, sai com o fundo branco liso; o X novo de canto a canto
        "shaft": dict(
            CLARO, fundo="auto", linhas=x_linhas(2059.0, 716.0, 2072.0, 810.0),
            velhas=[((2058.3, 716.0), (2073.3, 810.0)), ((2073.3, 716.0), (2058.9, 810.0))],
            piso=(2059.0, 716.0, 2072.0, 810.0)),
        # a área descoberta do Térreo, vista esmaecida: o mesmo X único do Térreo (0112f), no tom esmaecido (o 200 do
        # Térreo sobre o piso esmaecido a 0,31), contínuo (aqui sem rótulo)
        "descoberta_terreo": dict(
            XU.SERV_X, rotulo=None, texto=None, lim_traco=216.0, cor=(238.0, 238.0, 238.0)),
    },
    "A_Terreo": {
        # a varanda e a sala de estar (a projeção do 1º Pav): o retângulo e o X de canto a canto, no traço fino 172;
        # param rente às poltronas e às mesinhas (`obj_auto`) e na viga entre as duas salas (x 1872,5-1877,5)
        "varanda": dict(
            CLARO, lim_traco=185.0, obj_auto=dict(lim=185.0, sat=60.0, area=60.0, folga=1.0),
            linhas=x_linhas(1512.5, 610.0, 1872.5, 878.5) + ret_linhas(1512.5, 610.0, 1872.5, 878.5, "tbl"),
            velhas=x_linhas(1512.5, 610.0, 1872.5, 878.5) + ret_linhas(1512.5, 610.0, 1872.5, 878.5, "tbl"),
            piso=(1512.0, 609.0, 1872.5, 879.5)),
        "sala_estar": dict(
            CLARO, lim_traco=185.0, obj_auto=dict(lim=185.0, sat=60.0, area=60.0, folga=1.0),
            linhas=x_linhas(1877.5, 610.0, 2150.8, 878.5) + ret_linhas(1877.5, 610.0, 2150.8, 878.5, "tbr"),
            velhas=x_linhas(1877.5, 610.0, 2150.8, 878.5) + ret_linhas(1877.5, 610.0, 2150.8, 878.5, "tbr"),
            piso=(1877.5, 609.0, 2151.5, 879.5)),
        # o pergolado: as mesmas linhas no traço fino, 172 sobre o Bege e 200 sobre a prainha (lá o traço velho é mais
        # escuro que a água e o rejunte, e o piso de logo ao lado vem um rejunte inteiro adiante, também no friso da
        # borda dela; as duas áreas se sobrepõem 0,8 unidade na divisa, onde a fonte de cada uma não chega); o vidro
        # da borda da prainha (y 1059,5-1062,5) fica
        "pergolado_bege": dict(
            CLARO, lim_traco=170.0, perto=2.5, linhas=_PA_LIN, velhas=_PA_LIN, piso=(1215.0, 874.0, 1511.6, 1205.6),
            fora=[(1190.0, 850.0, 1332.2, 1048.2)], objetos=[(1190.0, 1059.0, 1347.5, 1063.0)],
            # as pontas do traço velho coladas na borda sólida da direita (x 1512): copiadas ao longo dela
            bordas=[((1509.0, _y - 2.2, 1513.3, _y + 2.2), (0.0, 4.5), 150.0)
                    for _y in (890.5, 988.5, 1000.5, 1097.5, 1109.5)]),
        "pergolado_prainha": dict(
            ESCURO, traco_claro=False, lim_traco=118.0, perto=2.5, linhas=_PA_LIN, velhas=_PA_LIN,
            piso=(1215.0, 874.0, 1333.8, 1049.8), fonte_livre=True,
            desl=((0.0, _PA_REJ), (0.0, -_PA_REJ), (_PA_REJ, 0.0), (-_PA_REJ, 0.0), (0.0, 2 * _PA_REJ),
                  (0.0, -2 * _PA_REJ), (2 * _PA_REJ, 0.0), (-2 * _PA_REJ, 0.0))),
        # a área de serviço descoberta: o X de canto a canto do piso (a parede da esquerda tem um dente no alto), até o
        # rótulo de 3 linhas; na pedra portuguesa (média, ~178) o cinza é 135, o mesmo contraste do 172 sobre o Bege
        "servico_descoberta": dict(
            CLARO, cor=(135.0, 135.0, 135.0), lim_traco=135.0, perto=3.0,
            # (o X do 12K, de canto a canto, nas duas imagens; o traço velho de cada uma medido nela: na final a
            # diagonal que desce para a direita termina 6 unidades antes do canto; o piso de logo ao lado vem na
            # perpendicular de cada diagonal)
            linhas=[((1703.7, 1642.2), (1914.6, 1932.0)), ((1914.5, 1644.0), (1702.3, 1933.9))],
            velhas=[((1705.3, 1641.5), (1909.2, 1929.2)), ((1915.97, 1642.9), (1702.08, 1933.14))],
            velhas_12k=[((1703.7, 1642.2), (1914.6, 1932.0)), ((1914.5, 1644.0), (1702.3, 1933.9))], meia_12k=2.4,
            desl=_perp([((1703.7, 1642.2), (1914.6, 1932.0)), ((1914.5, 1644.0), (1702.3, 1933.9))], (5.0, 7.0, 9.0)),
            piso=(1703.0, 1641.5, 1915.0, 1928.8), fora=[(1690.0, 1630.0, 1710.8, 1725.0)],
            rotulo=(1745.0, 1760.0, 1875.0, 1815.0), linhas_rot=3, lim_texto=120.0,
            texto=[(1756.0, 1765.5, 1862.0, 1780.0), (1756.0, 1780.5, 1862.0, 1794.5), (1756.0, 1795.0, 1862.0, 1810.0)]),
        # a claraboia do lavabo: o retângulo fino sem X (os outros lados são as paredes): só a linha de baixo, da
        # parede até o vaso
        "claraboia_lavabo": dict(
            CLARO, lim_traco=185.0, perto=2.5, linhas=[((2256.5, 382.8), (2314.5, 382.8))],
            velhas=[((2256.5, 382.8), (2314.5, 382.8))], piso=(2256.5, 374.0, 2314.5, 392.0),
            objetos=[(2314.5, 369.0, 2350.0, 391.5)]),
        # o shaft e a faixa (junto ao vazio): o fundo liso e o X novo de canto a canto
        "shaft": dict(CLARO, fundo="auto", n_impar=True, linhas=x_linhas(2353.0, 1117.0, 2385.0, 1208.0),
                      velhas=x_linhas(2353.0, 1117.0, 2385.0, 1208.0), piso=(2353.0, 1117.0, 2385.0, 1208.0)),
        "faixa": dict(CLARO, fundo="auto", n_impar=True, linhas=x_linhas(2545.0, 891.0, 2761.0, 903.0),
                      velhas=x_linhas(2545.0, 891.0, 2761.0, 903.0), piso=(2545.0, 891.0, 2761.0, 903.0)),
    },
    "A_Subsolo": {
        # (o 12K do Subsolo termina em x ~2448: a janela do registro, mais 60 em volta, fica antes disso)
        "shaft_1": dict(CLARO, fundo="auto", n_impar=True, janela=(2246.0, 1047.0, 2386.0, 1118.0),
                        linhas=x_linhas(2258.0, 1059.0, 2384.0, 1106.0),
                        velhas=x_linhas(2258.0, 1059.0, 2384.0, 1106.0), piso=(2258.0, 1059.0, 2384.0, 1106.0)),
        "shaft_2": dict(CLARO, fundo="auto", n_impar=True, janela=(2300.0, 1105.0, 2386.0, 1219.0),
                        linhas=x_linhas(2355.0, 1117.0, 2385.0, 1207.0),
                        velhas=x_linhas(2355.0, 1117.0, 2385.0, 1207.0), piso=(2355.0, 1117.0, 2385.0, 1207.0)),
    },
    "A_1Pavimento": {
        # os vazios da varanda e da sala de estar: o X de canto a canto, fino 172 (passa sobre os móveis esmaecidos
        # do Térreo, vistos lá embaixo)
        "vazio_varanda": dict(
            CLARO, lim_traco=190.0, linhas=x_linhas(1514.0, 611.0, 1871.0, 878.0),
            velhas=[((1509.99, 608.85), (1873.31, 880.63)), ((1873.33, 607.4), (1510.66, 880.31))],
            piso=(1514.0, 611.0, 1871.0, 878.0)),
        "vazio_estar": dict(
            CLARO, lim_traco=190.0, linhas=x_linhas(1883.0, 611.0, 2153.0, 878.0),
            velhas=[((1879.24, 606.76), (2153.78, 880.81)), ((2154.24, 607.62), (1879.3, 881.31))],
            piso=(1883.0, 611.0, 2153.0, 878.0)),
        "claraboia": dict(CLARO, fundo="auto", n_impar=True, linhas=x_linhas(2256.0, 354.0, 2346.0, 402.0),
                          velhas=x_linhas(2256.0, 354.0, 2346.0, 402.0), piso=(2256.0, 354.0, 2346.0, 402.0)),
        "shaft_a": dict(CLARO, fundo="auto", n_impar=True, linhas=x_linhas(1660.0, 1438.0, 1712.0, 1455.0),
                        velhas=x_linhas(1660.0, 1438.0, 1712.0, 1455.0), piso=(1660.0, 1438.0, 1712.0, 1455.0)),
        "shaft_b": dict(CLARO, fundo="auto", n_impar=True, linhas=x_linhas(1722.0, 1435.0, 1738.0, 1455.0),
                        velhas=x_linhas(1722.0, 1435.0, 1738.0, 1455.0), piso=(1722.0, 1435.0, 1738.0, 1455.0)),
        "shaft_c": dict(CLARO, fundo="auto", n_impar=True, linhas=x_linhas(2355.0, 1118.0, 2384.0, 1207.0),
                        velhas=x_linhas(2355.0, 1118.0, 2384.0, 1207.0), piso=(2355.0, 1118.0, 2384.0, 1207.0)),
        "faixa": dict(CLARO, fundo="auto", n_impar=True, linhas=x_linhas(2546.0, 891.0, 2760.0, 902.0),
                      velhas=x_linhas(2546.0, 891.0, 2760.0, 902.0), piso=(2546.0, 891.0, 2760.0, 902.0)),
    },
}


def _janela(q):
    if q.get("janela"):                           # (perto da borda do 12K: o registro só vê o que está dentro dele)
        return q["janela"]
    x0, y0, x1, y1 = q["piso"]                    # (o registro pega mais 60 em volta: fica dentro da prancha)
    return (max(x0 - 12.0, 61.0), max(y0 - 12.0, 61.0), min(x1 + 12.0, 3779.0), min(y1 + 12.0, 2099.0))


def item_q(planta, nome):
    return dict(BASE, **PLANOS[planta][nome])


def _faixa(img, s, o, q):
    """Os restos em faixa ao longo das linhas velhas (as listras claras de uma limpeza antiga, num piso liso): a faixa
    de `faixa` unidades em volta delas recebe o fundo do próprio piso, alisado (a média gaussiana do piso fora da
    faixa e dos objetos), com `faixa_borda` unidades das beiras do piso intactas."""
    import terreo_casae_0112b as TB
    x0, y0, x1, y1 = q["piso"]
    R, m = q["faixa"], q.get("faixa_borda", 1.5)
    jan, reg = SC._reg(img, s, o, (x0 - 2, y0 - 2, x1 + 2, y1 + 2), folga=12)
    X, Y = TB._uv(jan, s, o)

    def dentro(r, f=0.0):
        return (X > r[0] - f) & (X < r[2] + f) & (Y > r[1] - f) & (Y < r[3] + f)

    d = np.min([XU._dist_linha(X, Y, a, b) for a, b in q["velhas"]], axis=0)
    me, mt, md, mb = m if isinstance(m, (tuple, list)) else (m, m, m, m)
    miolo = (X > x0 + me) & (X < x1 - md) & (Y > y0 + mt) & (Y < y1 - mb)
    ok = miolo.copy()
    for r in list(q.get("fora", [])) + list(q.get("objetos", [])):
        ok &= ~dentro(r, 0.3)
    w = (miolo & (d >= R)).astype(np.float32)
    for r in list(q.get("fora", [])) + list(q.get("objetos", [])):
        w[dentro(r, 1.0)] = 0.0
    sig = q.get("faixa_sigma", 5.0) * s
    num = cv2.GaussianBlur(reg * w[..., None], (0, 0), sig)
    den = cv2.GaussianBlur(w, (0, 0), sig)[..., None]
    fundo = num / np.maximum(den, 1e-3)
    a = (np.clip((R + 0.5 - d) / 1.0, 0, 1) * ok * (den[..., 0] > 0.03)).astype(np.float32)
    return SC._por(img, jan, reg * (1 - a[..., None]) + fundo * a[..., None])


def aplicar(img, planta, nome, s=1.0, o=(0.0, 0.0)):
    q = item_q(planta, nome)
    if q.get("so_final") and s > 1.5:             # o 12K já está limpo ali (o Topaz apagou o resto): nada a fazer
        return img
    if q.get("velhas_12k") and s > 1.5:           # no 12K o traço velho está noutro lugar (medido nele)
        q = dict(q, velhas=q["velhas_12k"], meia=q.get("meia_12k", q["meia"]), linhas=q.get("linhas_12k", q["linhas"]))
    if q.get("fundo"):
        # o piso inteiro num tom só (vazios e shafts brancos lisos): o desenho velho sai todo
        r = q["piso"]
        jan, reg = SC._reg(img, s, o, r, folga=2)
        a = SC.V.cob([SC.V.ret(*r)], jan, s, o)
        cor = (np.percentile(reg[a > 0.99].reshape(-1, 3), 85, axis=0) if q["fundo"] == "auto"
               else np.float32(q["fundo"]))
        img = SC._por(img, jan, reg * (1 - a[..., None]) + cor * a[..., None])
    for r, d, lados, pena in q.get("copias", []):
        img = SC._copia(img, s, o, r, d, lados, pena)
    if q.get("faixa"):
        img = _faixa(img, s, o, q)
    if q.get("linhas"):
        img = XU._x_unico(img, s, o, q)
    return img


# para os testes (ttr2.py): a planta do ambiente
PLANTA = os.environ.get("PLANTA", "D_Terreo")


def _itens():
    return {n: _janela(item_q(PLANTA, n)) for n in PLANOS.get(PLANTA, {})}


def item(img, nome, s=1.0, origem=(0.0, 0.0)):
    return aplicar(img, PLANTA, nome, s, origem)


def main(planta, so=None):
    c, pav = planta.split("_")
    nomes = [n for n in PLANOS[planta] if not so or n in so]
    jan = {n: _janela(item_q(planta, n)) for n in nomes}
    fs = EP.PLANTAS[planta]
    base = cv2.imread(os.environ.get("BASE") or str(EP.PROJ / fs[0]))
    if not os.environ.get("SO_12K"):
        novo = None
        for f in fs:
            im = cv2.imread(str(EP.PROJ / f))
            for n in nomes:
                im = aplicar(im, planta, n)
            cv2.imwrite(str(EP.PROJ / f), im)
            novo = im if novo is None else novo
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
        for n in nomes:
            sx, org, cc = DD._registro(base, cinza, DZS[planta], jan[n])
            im = aplicar(im, planta, n, sx, org)
            print(f"   {planta} {op}: {n} (registro {cc:.3f}, escala {sx:.3f})")
        Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).save(rel, quality=95, subsampling=0, dpi=dpi)
        del im, cinza


ITENS = {}


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:] or None)
