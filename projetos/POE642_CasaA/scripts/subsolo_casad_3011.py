"""Casa D Subsolo, 30/11: os pontos abertos da conferência do último 12K B (itens 009, 010, 012 e 013 e as regras R1,
R4, R10, R19, R23, R25 e R26).

A conferência (`conf_cd/resultado_S_001-018.md` e a parte do Subsolo de `conf_cd/resultado_D_regras.md`) achou estes
restos; cada função abaixo é um deles (o detalhe está no comentário junto dela):

- **wc_contorno** (item 009-a, R19-a): o fio preto do contorno do chuveiro antigo na face da parede de cima do WC DCE e
  na da esquerda, no trecho do chuveiro, sai: a parede encosta no granito sem filete, como no resto do banho.
- **dce1_contorno** (R19-a): o mesmo fio preto na face da parede de cima do DCE 1 (e no alto da parede da direita) e os
  risquinhos escuros junto ao armário.
- **wc_dce1_portas** (item 009-b e c, R1, R23-i, R26): no pé do vão da porta do WC DCE, os dois dentes de batente e o
  arremate claro saem (as faces da parede retas até a soleira); a tira clara da borda esquerda da soleira sai; atrás da
  folha aberta da porta do DCE 1, a faixa suja e o borrão preto viram granito.
- **dce1_cama** (item 013, R23-f): em volta da cama e do criado-mudo do DCE 1, o granito de novo, sem a borda do
  remendo antigo; a faixa cinza-lilás com o contorno escuro entre a cama e a parede da direita vira piso até a parede.
- **elevador_porta** (item 010, R19-d, R25): os dois braços pretos da porta sobre o vinílico da academia e os
  arremates e frisos dos batentes saem: os batentes ficam na parede cinza lisa, como no elevador do Subsolo da Casa A.
- **elevador_shaft** (item 010, R25): o shaft estreito à esquerda do poço ganha o X tracejado fino de canto a canto,
  como os shafts do Subsolo da Casa A.
- **vestiario_box** (item 012, R26): a faixa entre as duas folhas de correr do box fica no cinza da parede de ponta a
  ponta, sem o fio claro e sem o toco quase preto da ponta.
- **vestiario_porta** e **sauna_porta** (R1): os arremates prateados nas pontas dos vãos saem; a folha da sauna começa
  na quina do vão (x 955), e não sobre a soleira.
- **sauna_fachada** (R26): os dentes escuros nas duas pontas da fachada de vidro da sauna saem (paredes retas).
- **ducha_filetes** (R19-c): os filetes pretos nas faces das paredes da ducha saem.
- **ducha_janela** (R4): a janela da parede de baixo da ducha no desenho das outras janelas do Subsolo (contorno preto
  fino, caixilho claro e vidro cinza-claro), no lugar do retângulo branco liso.
- **deposito_folhas** (R23-g): as faixas sujas em volta das duas folhas da porta dupla do depósito e as peças cinza
  das pontas delas saem.
- **deposito_escada** (R19-b, R23-h, R26): atrás da folha da porta do depósito para a escada, a faixa lisa com a
  linha preta tracejada vira granito; sai o dentinho da face da parede junto à escada.
- **rotulo_sauna** e **rotulo_vestiario** (R10, só na opção B, `SO_B`): o Bege Bahia atrás de SAUNA e de VESTIÁRIO
  contínuo, sem o retângulo do remendo e sem as emendas; as letras da Kalam ficam como estão.

O tom das soleiras (R3) fica para outra rodada.

Tudo em unidades da planta (os px da final 3840 x 2160); no 12K (~10,5 px por unidade) pelo registro local.
Onde a final e o 12K diferem um pouco no desenho (o 12K foi refeito por IA sobre a final), a medida vem dos px da
própria imagem (a faixa entre as folhas do box, o vão do shaft).

Final A e B, prancha e 12K A e B (pelo registro local).

  python3 subsolo_casad_3011.py [itens]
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
import terreo_casac_2711f as F                   # noqa: E402
import terreo_casac_2711h as TH                  # noqa: E402

PLANTA = "D_Subsolo"
DZ = json.loads((EP.PROJ / "POE642_Book/checklist/dados/doze_k.json").read_text())[PLANTA]
PX_M = 59.7059


# ----------------------------------------------------------------------------------------------------------------------
# auxiliares (tudo em unidades da planta)
def _reg(img, s, o, r, folga=3):
    return F._reg(img, s, o, r, folga)


def _por(img, jan, reg):
    return F._por(img, jan, reg)


def _fonte(img, jan, s, d):
    """A janela `jan` da imagem deslocada d = (dx, dy) unidades (px inteiros), com a borda repetida fora da imagem."""
    X0, Y0, X1, Y1 = jan
    dx, dy = int(round(d[0] * s)), int(round(d[1] * s))
    H, W = img.shape[:2]
    ys = np.clip(np.arange(Y0, Y1) + dy, 0, H - 1)
    xs = np.clip(np.arange(X0, X1) + dx, 0, W - 1)
    return img[ys[:, None], xs[None, :]].astype(np.float32)


def _copia(img, s, o, r, d, lados="", pena=0.5):
    """O retângulo r recebe a imagem deslocada d unidades (o mesmo piso ou parede, ao longo dele), com a emenda suave
    (`pena` unidades) só nos lados abertos."""
    jan, reg = _reg(img, s, o, r, folga=2)
    a = G._pena(jan, s, o, r, lados, pena) if lados else V.cob([V.ret(*r)], jan, s, o)
    return _por(img, jan, reg * (1 - a[..., None]) + _fonte(img, jan, s, d) * a[..., None])


def _aresta(img, s, o, eixo, a0, a1, face, antes, depois, d_antes, d_depois, pontas="", pena=0.5, suave=""):
    """Uma face reta de parede: eixo 'h' (a face na linha y = face, de x = a0 a a1) ou 'v' (na coluna x = face, de
    y = a0 a a1). A faixa de `antes` unidades antes da face recebe a imagem deslocada `d_antes` (ao longo da
    perpendicular: a parede ou o piso daquele lado, sem o fio); a de `depois` unidades depois, `d_depois`; no px da face,
    a mistura pela cobertura (a borda nítida). `pontas`: as pontas da faixa com a emenda suave ('i' a0, 'f' a1);
    `suave`: as beiras de fora da faixa com a emenda suave ('a' a de antes, 'd' a de depois)."""
    if eixo == "h":
        r = (a0, face - antes, a1, face + depois)
        ra = (a0 - 5.0, face - antes - 5.0, a1 + 5.0, face)
        da, db = (0.0, d_antes), (0.0, d_depois)
        lados = ("l" if "i" in pontas else "") + ("r" if "f" in pontas else "") + \
            ("t" if "a" in suave else "") + ("b" if "d" in suave else "")
    else:
        r = (face - antes, a0, face + depois, a1)
        ra = (face - antes - 5.0, a0 - 5.0, face, a1 + 5.0)
        da, db = (d_antes, 0.0), (d_depois, 0.0)
        lados = ("t" if "i" in pontas else "") + ("b" if "f" in pontas else "") + \
            ("l" if "a" in suave else "") + ("r" if "d" in suave else "")
    jan, reg = _reg(img, s, o, r, folga=2)
    A, B = _fonte(img, jan, s, da), _fonte(img, jan, s, db)
    c = V.cob([V.ret(*ra)], jan, s, o)[..., None]           # o lado de antes da face
    a = (G._pena(jan, s, o, r, lados, pena) if lados else V.cob([V.ret(*r)], jan, s, o))[..., None]
    return _por(img, jan, reg * (1 - a) + (A * c + B * (1 - c)) * a)


def _pinta(img, s, o, rets, cor):
    """Os retângulos na cor chapada (a parede), com a borda pela cobertura."""
    x0 = min(r[0] for r in rets)
    y0 = min(r[1] for r in rets)
    x1 = max(r[2] for r in rets)
    y1 = max(r[3] for r in rets)
    jan, reg = _reg(img, s, o, (x0, y0, x1, y1), folga=2)
    a = V.cob([V.ret(*r) for r in rets], jan, s, o)[..., None]
    return _por(img, jan, reg * (1 - a) + np.float32(cor) * a)


def _cor_amostra(img, s, o, r):
    jan, reg = _reg(img, s, o, r, folga=0)
    return np.median(reg.reshape(-1, 3), axis=0)


def _sombra(al, s, sombras):
    """O fator (0..1) da sombra das peças (alfa `al`) no piso, como em `BT.pousar` (sombras em metros)."""
    f = np.ones(al.shape, np.float32)
    for sh in sombras:
        a_s = cv2.GaussianBlur(al, (0, 0), max(0.3, sh["sig"] * PX_M * s))
        Ms = np.float32([[1, 0, sh["dx"] * PX_M * s], [0, 1, sh["dy"] * PX_M * s]])
        a_s = cv2.warpAffine(a_s, Ms, (al.shape[1], al.shape[0]))
        f *= 1 - sh["forca"] * a_s
    return f


def _disco(u, s, minimo=1):
    k = max(minimo, int(round(u * s)))
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1, 2 * k + 1))


def _caixa_zonas(zonas, anel):
    rets = [z[0] for z in zonas]
    return (min(r[0] for r in rets) - anel, min(r[1] for r in rets) - anel,
            max(r[2] for r in rets) + anel, max(r[3] for r in rets) + anel)


def _piso(img, s, o, zonas, fonte, objeto=None, fora=(), sombras=None, anel=6.0, sig=4.0, pena=1.0,
          semente=3011, p=9.0, desvio=45.0):
    """O piso de novo nas zonas [(retângulo, lados abertos)]: a trama do piso tecida por image quilting da `fonte`
    (sem o gradiente lento, `terreo_casac_2711h._quilt_cru`), no tom do anel de piso em volta das zonas (o ganho lento
    do anel, levado para dentro; longe dele, a mediana), com a emenda suave (`pena`) só nos lados abertos. `objeto(reg)`
    -> alfa (0..1) das peças que ficam (a cama, o criado-mudo, a folha da porta); `fora`: retângulos que não entram
    (paredes, peças); `sombras`: a sombra das peças (`BT.SOMBRAS`) sobre o piso novo."""
    jan, reg = _reg(img, s, o, _caixa_zonas(zonas, anel), folga=2)
    Hh, W = reg.shape[:2]
    az = np.zeros((Hh, W), np.float32)
    dentro = np.zeros((Hh, W), np.float32)
    for r, lados in zonas:
        az = np.clip(az + (G._pena(jan, s, o, r, lados, pena) if lados else V.cob([V.ret(*r)], jan, s, o)), 0, 1)
        dentro = np.clip(dentro + V.cob([V.ret(*r)], jan, s, o), 0, 1)
    fm = V.cob([V.ret(*r) for r in fora], jan, s, o) if fora else np.zeros((Hh, W), np.float32)
    ob = objeto(reg, s) if objeto is not None else np.zeros((Hh, W), np.float32)
    T = TH._quilt_cru(img, s, o, fonte, Hh, W, semente=semente, p=p)
    livre = (dentro < 0.01) & (fm < 0.01) & (ob < 0.01)
    med = np.median(reg[livre], axis=0)
    ok = livre & (np.linalg.norm(reg - med[None, None], axis=2) < desvio)
    sg = sig * s
    Tl = cv2.GaussianBlur(T, (0, 0), sg)
    num = cv2.GaussianBlur(np.where(ok[..., None], reg, 0), (0, 0), sg)
    den = cv2.GaussianBlur(ok.astype(np.float32), (0, 0), sg)[..., None]
    razao = (num / np.maximum(den, 1e-4)) / np.maximum(Tl, 1.0)
    g_anel = np.median(razao[ok & (den[..., 0] > 0.3)], axis=0)
    c = 0.08
    novo = T * (razao * den + g_anel[None, None] * c) / (den + c)
    if sombras:
        novo = novo * _sombra(ob, s, sombras)[..., None]
    a = az * (1 - ob) * (1 - fm)
    return _por(img, jan, reg * (1 - a[..., None]) + novo * a[..., None])


# ----------------------------------------------------------------------------------------------------------------------
# Item 009-a e R19-a: o fio preto do contorno do chuveiro antigo na face das paredes do WC DCE. Na final, as linhas
# 1007 e 1008 (escura e quase preta) entre a parede (até 1006) e o granito (desde 1009); no 12K, o fio de 1007,4 a
# 1008,9 (com um traço claro de 868,7 a 898,7 colado na parede e os pontinhos escuros logo abaixo). A face passa a
# 1008,0: antes dela, a parede de 2,5 unidades acima; depois, o granito de 2,2 unidades abaixo. Na parede da esquerda,
# no chuveiro (de 1008 a 1052,4, a caixa de vidro do box), o fio de 1 px da final (coluna 849) e de 849,0 a 849,8 do
# 12K: a face em 849,5, como no resto do banho (a coluna 849 da final é a meia-tinta da beira, como abaixo do box);
# a canopla do chuveiro (de 1031,15 a 1034,35 no 12K; as linhas 1031 a 1033 da final) fica.
WC_CONTORNO = dict(topo=(848.0, 921.2, 1008.0), esq=[(1007.0, 1031.15), (1034.35, 1052.4)], face_esq=849.5,
                   canopla=(848.3, 1031.0, 849.35, 1034.5))


def wc_contorno(img, s=1.0, o=(0.0, 0.0), q=WC_CONTORNO):
    x0, x1, y = q["topo"]
    img = _aresta(img, s, o, "h", x0, x1, y, 1.0, 1.9, -2.5, 2.2)
    for a0, a1 in q["esq"]:
        img = _aresta(img, s, o, "v", a0, a1, q["face_esq"], 1.0, 1.6, -2.5, 2.4, suave="d", pena=0.8)
    if s > 2.0:                                    # no 12K, o fio ainda aparece à esquerda da canopla
        img = _copia(img, s, o, q["canopla"], (-2.5, 0.0))
    return img


# R19-a: o mesmo fio na face de cima do DCE 1, do armário (1000,6) à parede da direita (1079,05); no alto da parede da
# direita, acima da cama (até 1027), o fio escuro de 1078 a 1079 vira o granito de 3 unidades à esquerda (dali para
# baixo, o piso em volta da cama é refeito em `dce1_cama`); os risquinhos escuros junto ao armário (1000,8 a 1004 x 1009
# a 1026), o granito de 4 unidades à direita
DCE1_CONTORNO = dict(topo=(1000.7, 1080.5, 1008.0), dir=(1008.0, 1028.0, 1079.05),
                     riscos=[((1000.75, 1009.0, 1004.2, 1026.5), (4.5, 0.0))])


def dce1_contorno(img, s=1.0, o=(0.0, 0.0), q=DCE1_CONTORNO):
    for r, d in q["riscos"]:
        img = _copia(img, s, o, r, d, lados="trb", pena=0.6)
    x0, x1, y = q["topo"]
    img = _aresta(img, s, o, "h", x0, x1, y, 1.0, 1.9, -2.5, 2.2)
    a0, a1, x = q["dir"]
    return _aresta(img, s, o, "v", a0, a1, x, 4.0, 1.0, -4.5, 2.5, pontas="f", pena=1.5, suave="a")


# ----------------------------------------------------------------------------------------------------------------------
# Item 009-b e c, R1, R23-i e R26: as portas do WC DCE e do DCE 1, na parede entre os dois (de 920,8 a 929,35 no 12K;
# na final, as colunas 921 a 929). Onde a final e o 12K não coincidem (a face da direita da parede de baixo: a coluna
# 929 da final é parede, no 12K a face está em 929,35; a beira da folha do DCE 1: coluna 934 na final, 935,25 no 12K),
# a medida vai em par (final, 12K).
# 1. Atrás da folha aberta da porta do DCE 1 (que fica em pé junto à parede), a faixa entre a face da parede e a folha
#    (no 12K, 929,35 a 935,25 x 1101,6 a 1150,45: granito escuro e sujo, uma linha clara colada na parede e o borrão
#    preto no pé) recebe o granito limpo do outro lado da folha e da sombra dela, na mesma linha (11,2 unidades à
#    direita); também o dente escuro do pé do vão do WC DCE, desse lado (930 a 931,2 x 1104 a 1107,7). Acima do pé do
#    vão, ao lado da beira escura da soleira, a passagem suave para o granito de cima. A face da direita da parede de
#    baixo fica alinhada à beira da soleira e à parede de cima (sem degrau no canto): no 12K, de 929,35 a 929,85; na
#    final, a coluna 929 (abaixo de 1110 era a beira suja da faixa) volta a ser parede, como acima da porta.
# 2. No pé do vão do WC DCE (abaixo da soleira, de 1102 a 1109,6), o arremate claro na face esquerda (920,25 a 920,75 x
#    1101,75 a 1105) e o dente preto (920,25 a 921 x 1105 a 1108): a parede e o granito do WC de 8 unidades abaixo, onde
#    as faces são retas; a face esquerda segue reta até a soleira.
# 3. A tira clara com contorno na borda esquerda da soleira (920 a 921,5 x 1088 a 1100,7): a mesma borda (o granito do
#    WC, a beira e a soleira) de 14 unidades acima.
PORTAS_WC_DCE1 = dict(face=(930.0, 929.85), folha=(934.0, 935.25), atras=(1101.6, 1150.45), d_atras=(11.0, 11.2),
                      acima=(930.6, 1093.0, 938.0, 1112.6), pe=(919.3, 1102.0, 1109.6), d_pe=8.0, alinhar=929.0,
                      tira=(919.6, 1087.5, 922.4, 1101.6), d_tira=-14.0)


def wc_dce1_portas(img, s=1.0, o=(0.0, 0.0), q=PORTAS_WC_DCE1):
    k = 0 if s < 2.0 else 1                        # (final, 12K)
    face, folha, d = q["face"][k], q["folha"][k], q["d_atras"][k]
    y0, y1 = q["atras"]
    # acima da ponta da folha, a emenda suave com o granito de cima e o da direita
    img = _copia(img, s, o, q["acima"], (d, 0.0), lados="tr", pena=1.5)
    img = _copia(img, s, o, (face, y0, folha, y1), (d, 0.0))
    # a face da direita da parede de baixo alinhada à soleira e à parede de cima (a parede de 1,5 unidade à esquerda)
    img = _copia(img, s, o, (q["alinhar"], q["pe"][1], face, y1), (-1.5, 0.0), lados="l", pena=0.4)
    x0, yp0, yp1 = q["pe"]
    img = _copia(img, s, o, (x0, yp0, face, yp1), (0.0, q["d_pe"]), lados="l", pena=0.5)
    return _copia(img, s, o, q["tira"], (0.0, q["d_tira"]), lados="lt", pena=0.5)


# ----------------------------------------------------------------------------------------------------------------------
# Item 013 e R23-f: em volta da cama e do criado-mudo do DCE 1, o granito de um remendo antigo (mais liso e de outro tom,
# com a borda escura em x 1014 a 1017 e em y 1026 a 1028, e em volta do criado-mudo, em x 990,5 e y 1120,5), um halo
# claro rente à cama, a sombra azulada do criado-mudo e, entre a cama (até 1076,1) e a parede da direita (1079,05), a
# faixa cinza-lilás com o contorno escuro e o fio preto da face da parede. O granito é refeito em volta das peças, até
# rente a elas e às paredes, pela trama do granito limpo do próprio DCE 1 (acima da cama), no tom do granito em volta;
# por cima, a sombra curta e macia das peças (`BT.SOMBRAS["movel"]`). A cama, a cabeceira, o criado-mudo e o abajur
# ficam: são o que é claro ou de madeira (vermelho bem acima do azul), em peças grandes; no trecho reto da cama (a
# pezeira bege e a colcha) e no criado-mudo (`miolos`), a beira é a reta do desenho (a ponta da pezeira bege, mais
# escura, e o anel do abajur junto à beira do criado se perdiam).
DCE1_CAMA = dict(zonas=[((1012.0, 1023.5, 1023.5, 1150.45), "lt"), ((1012.0, 1023.5, 1079.05, 1035.0), "lt"),
                        ((1072.5, 1023.5, 1079.05, 1150.45), "lt"), ((1012.0, 1145.5, 1079.05, 1150.45), "t"),
                        ((989.0, 1119.0, 1023.5, 1150.45), "lt")],
                 fonte=(1004.0, 1010.5, 1072.0, 1023.5), sombras="movel",
                 miolos=[(1022.6, 1044.5, 1076.2, 1106.0), (995.2, 1124.2, 1016.0, 1148.0)])


def _obj_cama(reg, s, L_min=140.0, cor_min=75.0, area_min=6.0, folga=0.3):
    """O alfa das peças claras ou de madeira (a cama, a cabeceira, o criado-mudo, o abajur): sem os pontinhos claros do
    granito (peças de mais de `area_min` unidades²), fechadas e sem buracos, com `folga` unidade de beira."""
    L = reg.mean(2)
    rb = reg[..., 2] - reg[..., 0]
    m = ((L > L_min) | ((rb > cor_min) & (L > 95.0))).astype(np.uint8)
    if s > 2.0:                                    # na final, os filetes de 1 a 3 px (a madeira do criado) ficam
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, _disco(0.3, s))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, _disco(0.8, s))
    m = ndimage.binary_fill_holes(m).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    ok = np.zeros(n, bool)
    ok[1:] = st[1:, cv2.CC_STAT_AREA] >= area_min * s * s
    m = ok[lab].astype(np.uint8)
    a = cv2.dilate(m, _disco(folga, s, 0)).astype(np.float32)
    if s > 1.5:
        a = np.maximum(cv2.GaussianBlur(a, (0, 0), 0.25 * s), m)
    return a


def dce1_cama(img, s=1.0, o=(0.0, 0.0), q=DCE1_CAMA):
    def objeto(reg, s_):
        jan = V.janela(img, _caixa_zonas(q["zonas"], 6.0), s, o, folga=2)
        return np.maximum(_obj_cama(reg, s_), V.cob([V.ret(*r) for r in q["miolos"]], jan, s, o))
    return _piso(img, s, o, q["zonas"], q["fonte"], objeto=objeto, sombras=BT.SOMBRAS[q["sombras"]], pena=1.5)


# ----------------------------------------------------------------------------------------------------------------------
# Item 010, R19-d e R25: a porta do elevador. No elevador do Subsolo da Casa A (a referência do padrão), os batentes são
# a parede cinza lisa e a soleira fica entre eles, sem nada sobre o piso da frente. Aqui sobravam: os dois braços pretos
# sobre o vinílico da academia (1449,9 a 1458,4 x 1257 a 1263,6 e 1299,3 a 1306,6, com um pingo amarelo), os arremates
# claros na face da parede junto ao vão (1449 a 1450, de 1253,5 a 1263 e de 1301,5 a 1311) e os frisos dos batentes
# (a linha clara em 1447,5 e a escura em 1448), que fechavam os "vãos pretos" (1440,6 a 1447 x 1248 a 1259 e 1305 a 1315).
# Os braços e a beira dos arremates sobre o piso: o vinílico da mesma linha, 10,5 unidades à direita (as réguas deitadas
# continuam). Os batentes: a parede da mesma coluna, 7 (em cima) e 8 (embaixo) unidades para fora do vão (lisa, com a
# beira da face). Os arremates sobre as linhas da soleira: a
# beira da soleira e o piso de 10 unidades para dentro do vão. A cabine, o anel cinza, a soleira e as folhas ficam.
# (as bordas da soleira: na final, as linhas 1259 e 1304; no 12K, 1259,4 e 1304,9: o par (final, 12K))
ELEV_PORTA = dict(bracos=[((1449.9, 1252.0, 1460.0, 1263.6), "trb"), ((1449.9, 1299.3, 1460.0, 1312.0), "trb")],
                  d_bracos=10.5, x_batente=(1440.6, 1449.95), batente_cima=1247.0, batente_baixo=1317.0,
                  d_batente=(7.0, 8.0),
                  soleira=((1259.0, 1259.4), (1305.0, 1304.9)), arremate=(1448.9, 1450.0), arremate_y=(1264.5, 1299.5),
                  d_arremate=10.0)


def elevador_porta(img, s=1.0, o=(0.0, 0.0), q=ELEV_PORTA):
    k = 0 if s < 2.0 else 1
    for r, lados in q["bracos"]:
        img = _copia(img, s, o, r, (q["d_bracos"], 0.0), lados=lados, pena=0.6)
    xa, xb = q["arremate"]
    ys0, ys1 = q["soleira"][0][k], q["soleira"][1][k]
    img = _copia(img, s, o, (xa, ys0, xb, q["arremate_y"][0]), (0.0, q["d_arremate"]))
    img = _copia(img, s, o, (xa, q["arremate_y"][1], xb, ys1), (0.0, -q["d_arremate"]))
    x0, x1 = q["x_batente"]
    img = _copia(img, s, o, (x0, q["batente_cima"], x1, ys0), (0.0, -q["d_batente"][0]), lados="t", pena=0.5)
    return _copia(img, s, o, (x0, ys1, x1, q["batente_baixo"]), (0.0, q["d_batente"][1]), lados="b", pena=0.5)


# Item 010 e R25: o shaft estreito à esquerda do poço (entre duas paredes; no 12K, o branco de 1324,2 a 1332 x 1235,7 a
# 1329,4) ganha o X dos shafts do Subsolo da Casa A (`regras_1211_casaa.SHAFTS`: de canto a canto, com recuo de 1,8,
# traço 3,4 e vão 2,2, centrado no meio, 0,8 de largura), no cinza claro dos tracejados (R8, `TRACEJADO_CINZA` da
# Casa C, 27/11), só sobre o branco. O vão é medido na própria imagem (o branco dentro da caixa de busca). A faixa
# branca entre a parede e a cabine (1342 a 1353) é a folga do poço do elevador, e não um shaft: fica branca, como a
# folga do poço da Casa C (Subsolo aprovado).
SHAFT = dict(busca=(1321.0, 1231.0, 1335.0, 1333.0), cor=(172.0, 172.0, 172.0), larg=0.8, traco=3.4, vao=2.2,
             recuo=1.8)


def elevador_shaft(img, s=1.0, o=(0.0, 0.0), q=SHAFT):
    jan, reg = _reg(img, s, o, q["busca"], folga=0)
    L = reg.mean(2)
    branco = (L > 200).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(branco, 4)
    if n < 2:
        return img
    i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    bx, by, bw, bh = st[i, :4]
    x0, y0 = jan[0] / s + o[0] + bx / s, jan[1] / s + o[1] + by / s
    x1, y1 = x0 + bw / s, y0 + bh / s
    r = q["recuo"]
    passo = q["traco"] + q["vao"]
    polys = []
    for p0, p1 in (((x0 + r, y0 + r), (x1 - r, y1 - r)), ((x1 - r, y0 + r), (x0 + r, y1 - r))):
        p0, p1 = np.float64(p0), np.float64(p1)
        c = (p0 + p1) / 2
        meio = np.hypot(*(p1 - p0)) / 2
        u = (p1 - p0) / (2 * meio)
        kmax = int(np.ceil(meio / passo)) + 1
        for kk in range(-kmax, kmax + 1):
            t0, t1 = max(kk * passo - q["traco"] / 2, -meio), min(kk * passo + q["traco"] / 2, meio)
            if t1 - t0 > 0.4:
                polys.append(V.seg(tuple(c + u * t0), tuple(c + u * t1), q["larg"]))
    jx, rx = _reg(img, s, o, (x0, y0, x1, y1), folga=1)
    a = np.clip(V.cob(polys, jx, s, o), 0, 1)
    dentro = cv2.erode((rx.mean(2) > 200).astype(np.uint8), _disco(0.3, s, 0)).astype(np.float32)
    a *= dentro
    return _por(img, jx, rx * (1 - a[..., None]) + np.float32(q["cor"]) * a[..., None])


# ----------------------------------------------------------------------------------------------------------------------
# Item 012 e R26: a divisória entre os dois boxes do vestiário. Entre as duas folhas de correr, a faixa da parede tinha
# um fio claro no tom do piso (12K: y 1670,5 a 1671; final: a linha 1670), outro esverdeado (1667) e, na ponta da
# esquerda, um toco quase preto mais baixo que a faixa (12K: 1197,9 a 1201 x 1665,9 a 1673,6; final: colunas 1198 a 1200,
# linhas 1666 a 1673). A faixa, entre a beira de baixo da folha de cima e a de cima da folha de baixo, fica no cinza da
# parede ao lado (a mediana dela), lisa da ponta (1197,9) até a parede (1242,5: os fios iam até ali; entre as peças das
# pontas das folhas, que ficam); o pé do toco, abaixo da faixa e à esquerda da folha de baixo, vira Bege Bahia (a trama
# do piso limpo do vestiário, no tom do piso em volta). As beiras das folhas são as medidas em
# cada imagem (o 12K e a final não coincidem no px): o par (final, 12K).
VEST_BOX = dict(faixa=((1198.0, 1665.0, 1241.0, 1672.0), (1197.9, 1665.15, 1241.0, 1672.2)),
                fim=((1241.0, 1666.0, 1242.0, 1672.0), (1241.0, 1666.3, 1242.5, 1671.9)),
                pe=((1197.5, 1672.0, 1201.0, 1674.3), (1197.1, 1672.15, 1201.4, 1674.5)),
                fonte=(1140.0, 1703.0, 1188.0, 1732.0),
                amostra=(1246.0, 1667.0, 1262.0, 1671.5))


def vestiario_box(img, s=1.0, o=(0.0, 0.0), q=VEST_BOX):
    k = 0 if s < 2.0 else 1
    cor = _cor_amostra(img, s, o, q["amostra"])
    img = _piso(img, s, o, [(q["pe"][k], "lb")], q["fonte"], fora=[q["faixa"][k], (1201.4, 1660.0, 1250.0, 1680.0)],
                anel=3.0, sig=1.5, pena=0.6)
    return _pinta(img, s, o, [q["faixa"][k], q["fim"][k]], cor)


# ----------------------------------------------------------------------------------------------------------------------
# R1: as portas da sauna e do vestiário, quina a quina, sem os arremates prateados do batente antigo. Onde a final e o
# 12K diferem no px, o par (final, 12K).
# Vestiário (vão de 1092 a 1101,3): a bolinha prateada no canto de cima à esquerda (sobre o vinílico e o Bege Bahia, 1089,6
# a 1092,3 x 1604,6 a 1608,5) vira o piso da mesma linha, 3,5 unidades à esquerda; o tiquinho claro no canto de cima à
# direita (1100,4 a 1101,4 x 1604,3 a 1606,4) vira a parede e o fio da face, 2 unidades à esquerda; o "U" prateado no
# pé do vão (1090,2 a 1102,4 x 1655,7 a 1659,5): no meio, a soleira segue até o fio da face da parede de baixo, como em
# cima (a soleira de 4 unidades acima); nos lados, o Bege Bahia (à esquerda, o da mesma linha 3,5 unidades à esquerda;
# à direita, acima da bancada, 3 unidades à direita; no canto de cima da parede, a parede de 2,5 unidades à esquerda).
VEST_PORTA = [  # (retângulo, deslocamento, lados com a emenda suave), na final e no 12K
    ([((1089.5, 1603.5, 1092.0, 1609.0), (-4.0, 0.0), "ltb"), ((1101.0, 1605.0, 1102.0, 1606.0), (-2.0, 0.0), ""),
      ((1092.0, 1655.0, 1102.0, 1658.0), (0.0, -4.0), ""), ((1089.0, 1655.0, 1092.0, 1661.0), (-4.0, 0.0), "ltb"),
      ((1102.0, 1655.0, 1103.0, 1659.0), (3.0, 0.0), "rt")],
     [((1089.3, 1603.8, 1092.05, 1609.0), (-3.5, 0.0), "ltb"), ((1100.4, 1604.3, 1101.4, 1606.4), (-2.0, 0.0), "t"),
      ((1092.0, 1655.0, 1101.3, 1658.15), (0.0, -4.0), "t"), ((1088.7, 1655.0, 1092.05, 1661.6), (-4.5, 0.0), "ltb"),
      ((1101.3, 1655.5, 1102.9, 1659.4), (3.0, 0.0), "rt"), ((1100.2, 1657.9, 1101.35, 1659.4), (-2.5, 0.0), "")])]


def vestiario_porta(img, s=1.0, o=(0.0, 0.0), q=VEST_PORTA):
    k = 0 if s < 2.0 else 1
    for r, d, lados in q[0][k]:
        img = _copia(img, s, o, r, d, lados=lados, pena=0.6)
    return img


# Sauna (vão de 945,3 a 955, na parede de pé entre a sauna e a antessala): em cima do vão, a parede de cima acabava 1,3
# unidade mais alta que no resto (a face em 1603 contra 1604,4) e tinha o arremate prateado (946,7 a 949 x 1603,3 a
# 1604,3) e um traço claro sobre a parede: a parede e o fio da face de 9 unidades à esquerda, retos até a quina (955). A
# folha (o contorno preto com o vidro cinza, 42 unidades, deitada ao longo da borda de cima da antessala) começava sobre a
# soleira (x 951,4: o contorno passava por cima dela) e passa a começar na quina do vão (955): a soleira volta por baixo
# do pedaço velho (a de 5 unidades abaixo; na linha da beira de cima, a beira de 4 unidades à esquerda); a folha é
# redesenhada com os px dela: o contorno da ponta, o miolo (o vidro, esticado de leve para manter o comprimento) e a
# ponta de lá com as peças (a peça clara da ponta e o puxador em pé), 3,65 unidades à direita (4 px na final).
SAUNA_PORTA = dict(parede=((945.3, 1602.4, 955.0, 1605.0), (945.3, 1602.4, 955.0, 1605.85)), d_parede=-9.0,
                   soleira=(((951.0, 1606.0, 955.0, 1609.0), (0.0, 5.0)), ((951.2, 1606.2, 955.05, 1609.3), (0.0, 5.0))),
                   beira=(((951.0, 1605.0, 955.0, 1606.0), (-5.0, 0.0)), ((951.2, 1605.85, 955.05, 1606.6), (-4.0, 0.0))),
                   # (novo x0, novo x1, velho x0, velho x1) do contorno da ponta, do miolo e da ponta de lá; as linhas
                   # da folha e as do puxador
                   folha=(dict(pecas=[(955.0, 956.0, 951.0, 952.0), (956.0, 997.0, 956.0, 993.0),
                                      (997.0, 1001.5, 993.0, 997.5)], linhas=(1605.0, 1609.0), puxador=1613.0,
                               antes=(994.0, 997.0, 990.0, 993.0)),
                          dict(pecas=[(955.05, 955.45, 951.4, 951.8), (955.45, 996.9, 955.15, 993.25),
                                      (996.9, 1001.25, 993.25, 997.6)], linhas=(1605.95, 1609.3), puxador=1613.5,
                               antes=(994.8, 996.9, 991.15, 993.25))))


def _remap_x(img, s, o, caixa, pecas, lados="", pena=0.6, src=None):
    """Na caixa (x0, y0, x1, y1), cada coluna nova vem da coluna velha pelas peças [(novo x0, novo x1, velho x0,
    velho x1)] (linear em cada peça; fora delas, fica), na mesma linha; a fonte é `src` = (recorte, X0, Y0) da imagem de
    antes (ou a própria imagem); a emenda suave nos lados abertos."""
    jan, reg = _reg(img, s, o, caixa, folga=2)
    X0, Y0, X1, Y1 = jan
    xs, _ = V.coords(jan, s, o)
    xv = xs.copy()
    for n0, n1, v0, v1 in pecas:
        m = (xs >= n0) & (xs < n1)
        xv[m] = v0 + (xs[m] - n0) * (v1 - v0) / (n1 - n0)
    if src is None:
        src = (img, 0, 0)
    arr, sx0, sy0 = src
    mapx = np.tile(((xv - o[0]) * s - 0.5 - sx0).astype(np.float32)[None], (Y1 - Y0, 1))
    mapy = np.tile((np.arange(Y0, Y1) - sy0).astype(np.float32)[:, None], (1, X1 - X0))
    novo = cv2.remap(arr, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    a = (G._pena(jan, s, o, caixa, lados, pena) if lados else V.cob([V.ret(*caixa)], jan, s, o))[..., None]
    return _por(img, jan, reg * (1 - a) + novo * a)


def sauna_porta(img, s=1.0, o=(0.0, 0.0), q=SAUNA_PORTA):
    k = 0 if s < 2.0 else 1
    f = q["folha"][k]
    y0, y1 = f["linhas"]
    p0, p1, p2 = f["pecas"]
    # a folha e o puxador, os dois da imagem de antes (a soleira de volta apaga a ponta velha da folha)
    X0, Y0, X1, Y1 = V.janela(img, (p0[0] - 8.0, y0 - 2.0, p2[1] + 4.0, f["puxador"] + 2.0), s, o, folga=2)
    velha = (np.ascontiguousarray(img[Y0:Y1, X0:X1]).copy(), X0, Y0)
    img = _remap_x(img, s, o, (p0[0], y0, p2[1], y1), f["pecas"], lados="rb", pena=0.6, src=velha)
    img = _remap_x(img, s, o, (f["antes"][0], y1 - 0.6, p2[1], f["puxador"]), [f["antes"], p2], lados="lrb", pena=0.8,
                   src=velha)
    img = _copia(img, s, o, q["parede"][k], (q["d_parede"], 0.0), lados="l", pena=0.5)
    r, d = q["soleira"][k]
    img = _copia(img, s, o, r, d)
    r, d = q["beira"][k]
    return _copia(img, s, o, r, d, lados="b" if k else "", pena=0.4)


# ----------------------------------------------------------------------------------------------------------------------
# R26: as duas pontas da fachada de vidro da sauna (o vidro em pé de 759 a 763,4). Em cima, a face de baixo da parede
# descia 0,75 unidade (na final, 1 px) entre o vidro e x 771, num dente escuro com um calombo claro (763,4 a 771 x 1605
# a 1607); embaixo, a parede subia num dente (763,4 a 771 x 1733,4 a 1735,5); nas duas pontas, à esquerda do vidro, um
# bico escuro da parede saía para o pátio (757 a 759 x 1604,4 a 1605,8 e o toco curvo de 1735,6 a 1737,4). Os dentes:
# a parede e o fio da face da mesma linha, 10 unidades à direita, e o Bege Bahia da sauna da mesma coluna (o friso claro
# em pé junto ao vidro segue): a face reta até o vidro. Os bicos: o Bege Bahia do pátio da mesma linha, 4 unidades à
# esquerda. (A beira do vidro: coluna 763 na final, 763,4 no
# 12K: o par (final, 12K).)
SAUNA_FACHADA = dict(x_vidro=(764.0, 763.45), x_dente=771.0,
                     # em cima: a parede e o fio da face (10 unidades à direita) até a face, o piso (2,5 abaixo) depois
                     cima=[((1603.8, 1606.0), (10.0, 0.0), ""), ((1606.0, 1607.6), (0.0, 2.5), "b")],
                     # embaixo: o piso (3 acima) até a face de cima da parede (1735,7; na final, a linha 1736)
                     baixo=[((1732.6, 1735.7), (0.0, -3.0), "t")],
                     bicos=[((756.8, 1603.8, 759.0, 1606.1), "ltb"), ((756.3, 1735.0, 759.0, 1738.2), "ltb")], d_bico=-4.0)


def sauna_fachada(img, s=1.0, o=(0.0, 0.0), q=SAUNA_FACHADA):
    k = 0 if s < 2.0 else 1
    for (y0, y1), d, lados in q["cima"] + q["baixo"]:
        img = _copia(img, s, o, (q["x_vidro"][k], y0, q["x_dente"], y1), d, lados=lados + "r", pena=0.6)
    for r, lados in q["bicos"]:
        img = _copia(img, s, o, r, (q["d_bico"], 0.0), lados=lados, pena=0.6)
    return img


# ----------------------------------------------------------------------------------------------------------------------
# R19-c: os filetes pretos nas faces das paredes da ducha: na face direita da parede da esquerda (12K: 954,75 a 955,5 x
# 1661,4 a 1675; final: a coluna 955, linhas 1661 a 1674), em traços na face esquerda da parede da direita (1016,25 a 1017
# x 1662 a 1672,5; a coluna 1016) e na face direita dela (1026 a 1027 x 1656 a 1675; as colunas 1026 e 1027). Cada face
# recebe a mesma face mais abaixo (a parede, a beira e o piso da mesma coluna, limpos), em px inteiros; a caixa de vidro
# do box em cima fica.
DUCHA_FILETES = [((953.8, 1661.0, 956.6, 1676.5), 20.0), ((1015.6, 1661.0, 1017.9, 1673.5), 15.0),
                 ((1025.3, 1656.0, 1028.2, 1677.5), 20.0)]


def ducha_filetes(img, s=1.0, o=(0.0, 0.0), q=DUCHA_FILETES):
    for r, d in q:
        img = _copia(img, s, o, r, (0.0, d), lados="tb", pena=0.4)
    return img


# R4: a janela da parede de baixo da ducha (o vão de 974 a 999,75 x 1735,9 a 1742) era um retângulo branco liso. Ela
# passa a ter o desenho das outras janelas do Subsolo: a do WC DCE, na mesma posição (na parede de baixo, com o lado de
# dentro em cima), copiada com os px dela em cada imagem e esticada só no meio (as pontas e as beiras, com o contorno
# preto fino, o caixilho claro e o friso, ficam na medida; o vidro cinza-claro estica). Na final, a coluna 1000 (escura,
# junto ao vão) volta à parede.
DUCHA_JANELA = dict(fonte=((866.0, 1152.0, 901.0, 1157.0), (865.0, 1151.95, 901.95, 1156.75)),
                    vao=((974.0, 1736.0, 1000.0, 1742.0), (974.0, 1735.95, 999.75, 1742.0)),
                    margem=((2.0, 2.0, 2.0, 1.0), (2.3, 2.3, 1.85, 0.55)), parede=(1000.0, 1735.8, 1001.0, 1742.2))


def _nove(n, d0, d1, s0, s1, ma, mb):
    """A coordenada da fonte de cada ponto novo n (unidades) do intervalo [d0, d1] na fonte [s0, s1]: as beiras (ma no
    começo, mb no fim) na medida, o meio esticado."""
    out = s0 + (n - d0)
    fim = n > d1 - mb
    out[fim] = s1 - (d1 - n[fim])
    meio = (n >= d0 + ma) & ~fim
    out[meio] = (s0 + ma) + (n[meio] - (d0 + ma)) * ((s1 - mb) - (s0 + ma)) / max((d1 - mb) - (d0 + ma), 1e-6)
    return out


def ducha_janela(img, s=1.0, o=(0.0, 0.0), q=DUCHA_JANELA):
    k = 0 if s < 2.0 else 1
    fx0, fy0, fx1, fy1 = q["fonte"][k]
    dx0, dy0, dx1, dy1 = q["vao"][k]
    ml, mr, mt, mb = q["margem"][k]
    jf = V.janela(img, (fx0 - 1, fy0 - 1, fx1 + 1, fy1 + 1), s, o, folga=2)
    fonte = np.ascontiguousarray(img[jf[1]:jf[3], jf[0]:jf[2]]).astype(np.float32)
    jan, reg = _reg(img, s, o, q["vao"][k], folga=1)
    xs, ys = V.coords(jan, s, o)
    sx = _nove(xs, dx0, dx1, fx0, fx1, ml, mr)
    sy = _nove(ys, dy0, dy1, fy0, fy1, mt, mb)
    mapx = np.tile(((sx - o[0]) * s - 0.5 - jf[0]).astype(np.float32)[None], (len(ys), 1))
    mapy = np.tile(((sy - o[1]) * s - 0.5 - jf[1]).astype(np.float32)[:, None], (1, len(xs)))
    novo = cv2.remap(fonte, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    a = V.cob([V.ret(*q["vao"][k])], jan, s, o)[..., None]
    img = _por(img, jan, reg * (1 - a) + novo * a)
    if not k:
        img = _copia(img, s, o, q["parede"], (2.0, 0.0))
    return img


# ----------------------------------------------------------------------------------------------------------------------
# R23-g: as duas folhas da porta dupla do depósito para o pátio (abertas para dentro, deitadas a partir do vão em
# x 1088,6). Em volta da folha de cima havia faixas de granito mais escuro e manchado, com pintas brancas (12K: 1159,5 a
# 1161,9 e 1164,9 a 1167,6; final: as linhas 1159-1160 e 1165-1167) e uma peça cinza arredondada na ponta (1124,4 a
# 1128,5); acima da folha de baixo, a mesma faixa escura (12K: 1237,2 a 1239; final: a linha 1237) e a peça cinza da
# ponta (1126,6 a 1129). O granito em volta das folhas é refeito (a trama do granito limpo do depósito, no tom do granito
# em volta), com a sombra curta e baixa das folhas (`BT.SOMBRAS["baixa"]`); as folhas ficam (o contorno preto e o
# cinza, achados nos px dentro da caixa de cada folha), sem as peças das pontas. A caixa de cada folha: o par (final,
# 12K).
DEP_FOLHAS = dict(fonte=(1098.0, 1192.0, 1140.0, 1228.0),
                  paredes=[(1060.0, 1243.2, 1140.0, 1260.0), (1060.0, 1140.0, 1088.6, 1260.0)],
                  folhas=[(((1089.0, 1158.0, 1130.0, 1169.5), "trb"), ((1089.0, 1161.0, 1126.0, 1165.0),
                                                                        (1088.6, 1161.85, 1124.6, 1164.95))),
                          (((1089.0, 1235.0, 1130.5, 1243.0), "tr"), ((1089.0, 1238.0, 1126.0, 1243.0),
                                                                      (1088.6, 1238.9, 1126.75, 1243.2)))])


def _obj_folha(reg, jan, s, o, folha, folga=0.6):
    """O alfa da folha de porta: os px sem cor (o cinza do vidro ou da madeira clara e o contorno preto; o granito é
    marrom) dentro da caixa dela com `folga` unidade em cima e embaixo, nos pedaços que tocam o miolo da caixa (as pintas
    soltas do granito ficam de fora), fechados; na beira, um fio de 0,15 unidade."""
    x0, y0, x1, y1 = folha
    L = reg.mean(2)
    sem_cor = np.abs(reg[..., 2] - reg[..., 0]) < 22
    caixa = V.cob([V.ret(x0, y0 - folga, x1, y1 + folga)], jan, s, o) > 0.5
    m = (sem_cor & ((L < 90) | (L > 120)) & caixa).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, _disco(0.4, s))
    miolo = V.cob([V.ret(x0 + 1.0, y0 + 0.6, x1 - 1.0, y1 - 0.6)], jan, s, o) > 0.5
    n, lab, _, _ = cv2.connectedComponentsWithStats(m, 8)
    ks = np.unique(lab[miolo & (m > 0)])
    m = np.isin(lab, ks[ks > 0]).astype(np.uint8)
    m = ndimage.binary_fill_holes(m).astype(np.uint8)
    m = np.maximum(m, (V.cob([V.ret(*folha)], jan, s, o) > 0.5) & (caixa > 0)).astype(np.uint8)
    a = cv2.dilate(m, _disco(0.15, s, 0)).astype(np.float32)
    if s > 1.5:
        a = np.maximum(cv2.GaussianBlur(a, (0, 0), 0.15 * s), m)
    return a


def _piso_folha(img, s, o, zonas, folha, fonte, sombras="baixa", anel=6.0, fora=()):
    """O granito refeito nas zonas em volta de uma folha de porta, que fica (o contorno medido nos px), com a sombra;
    `fora`: as paredes em volta (fora do anel que dá o tom)."""
    jan = V.janela(img, _caixa_zonas(zonas, anel), s, o, folga=2)

    def objeto(reg, s_):
        return _obj_folha(reg, jan, s, o, folha)
    return _piso(img, s, o, zonas, fonte, objeto=objeto, fora=fora, sombras=BT.SOMBRAS[sombras], anel=anel, pena=1.0)


def deposito_folhas(img, s=1.0, o=(0.0, 0.0), q=DEP_FOLHAS):
    k = 0 if s < 2.0 else 1
    for zona, folha in q["folhas"]:
        img = _piso_folha(img, s, o, [zona], folha[k], q["fonte"], fora=q["paredes"])
    return img


# R19-b, R23-h e R26: a porta do depósito para a escada. Atrás da folha aberta (de madeira, deitada junto à parede de
# baixo; 12K: 1153 a 1190,3 x 1318,2 a 1320,6), entre ela e a face da parede (1330), sobrava uma faixa lisa com uma
# linha preta tracejada e falhada (y 1325) e, no canto, um toco escuro (1152,6 a 1154 x 1325 a 1330): o granito refeito
# até a parede, com a sombra curta da folha; na face da parede junto à escada, o dentinho escuro (1153 a 1155 x 1278 a
# 1280,5) vira a face reta de cima (a beira escura da face e o granito de 4 a 5 unidades acima). (O par (final, 12K).)
DEP_ESCADA = dict(fonte=(1158.0, 1284.0, 1205.0, 1314.0),
                  zonas=(((1153.0, 1321.0, 1190.0, 1330.0), (1190.0, 1318.0, 1199.0, 1330.0)),
                         ((1152.65, 1320.6, 1190.6, 1330.05), (1190.6, 1318.8, 1199.0, 1330.05))),
                  folha=((1153.0, 1318.0, 1190.0, 1321.0), (1153.0, 1318.2, 1190.6, 1320.6)),
                  paredes=[(1130.0, 1330.05, 1210.0, 1345.0), (1130.0, 1270.0, 1152.6, 1345.0)],
                  dente=(([((1153.0, 1277.0, 1156.0, 1280.0), (0.0, -4.0), "t"),
                           ((1154.0, 1280.0, 1156.0, 1281.0), (0.0, 3.0), "")]),
                         ([((1152.7, 1276.8, 1156.2, 1280.9), (0.0, -5.0), "trb")])))


def deposito_escada(img, s=1.0, o=(0.0, 0.0), q=DEP_ESCADA):
    k = 0 if s < 2.0 else 1
    za, zb = q["zonas"][k]
    img = _piso_folha(img, s, o, [(za, ""), (zb, "tr")], q["folha"][k], q["fonte"], fora=q["paredes"])
    for r, d, lados in q["dente"][k]:
        img = _copia(img, s, o, r, d, lados=lados, pena=0.5)
    return img


# ----------------------------------------------------------------------------------------------------------------------
# R10 (só na opção B, na Kalam): atrás de SAUNA, um retângulo de remendo (843,5 a 885 x 1620,5 a 1634,5, mais liso e
# acinzentado) e, atrás de VESTIÁRIO, duas emendas em pé (x 1165,7 e 1174,8, y 1618 a 1635) e a beira de baixo do remendo
# (y 1635). O Bege Bahia atrás de cada rótulo (as duas linhas) é refeito contínuo: a trama do Bege Bahia limpo do mesmo
# ambiente (image quilting, sem o gradiente lento), no tom do piso em volta (o ganho lento do anel de fora levado para
# dentro), com a emenda suave nos lados. As letras ficam como estão: separadas do piso pelo alfa de escuridão contra o
# piso local (a mediana em 5 unidades) e postas de volta por cima do piso novo (onde a letra é cheia, o px é o de
# antes). Na final A e no 12K A os rótulos são de outra fonte, sem esses remendos: não mudam (`SO_B`).
ROT_SAUNA = dict(zona=(831.0, 1616.5, 898.0, 1655.0), lados="ltrb", fonte=(784.0, 1611.0, 829.0, 1660.0))
ROT_VEST = dict(zona=(1128.0, 1614.0, 1195.5, 1655.5), lados="ltrb", fonte=(1140.0, 1703.0, 1188.0, 1732.0))


def _letras_escuras(reg, zona, s, dif=60.0, area_min=0.5, folga=0.9):
    """O alfa (0..1) das letras escuras da zona (bool) e o piso antigo estimado sob elas (inpaint): o px é
    piso * (1 - a) + letra * a (como `terreo_casac_2711h._letras`, com a mediana rápida do OpenCV como piso local)."""
    g = reg.mean(2)
    k = max(3, int(round(5.0 * s)) | 1)
    fundo = cv2.medianBlur(np.clip(g, 0, 255).astype(np.uint8), min(k, 255)).astype(np.float32)
    nucleo = ((fundo - g) > dif) & zona
    if s > 2.0:                                    # só o que tem a espessura do traço (as emendas finas não)
        nucleo = cv2.morphologyEx(nucleo.astype(np.uint8), cv2.MORPH_OPEN, _disco(0.3, s)) > 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(nucleo.astype(np.uint8), 8)
    ok = np.zeros(n, bool)
    ok[1:] = st[1:, cv2.CC_STAT_AREA] >= area_min * s * s
    nucleo = ok[lab]
    if not nucleo.any():
        return np.zeros(g.shape, np.float32), reg.copy()
    m = cv2.dilate(nucleo.astype(np.uint8), _disco(folga, s)) > 0
    u8 = np.clip(np.round(reg), 0, 255).astype(np.uint8)
    piso = cv2.inpaint(u8, m.astype(np.uint8), max(3, int(round(2 * folga * s))), cv2.INPAINT_TELEA).astype(np.float32)
    piso = np.where(m[..., None], piso, reg)
    Lp = np.maximum(np.maximum(piso.mean(2), fundo), 1.0)
    piso = np.where(m[..., None], piso * (Lp / np.maximum(piso.mean(2), 1.0))[..., None], reg)
    Lt = float(np.percentile(g[nucleo], 8))
    beira = cv2.dilate(nucleo.astype(np.uint8), _disco(0.3, s)) > 0       # a beira antisserrilhada da letra
    a = np.clip((Lp - g) / np.maximum(Lp - Lt, 1.0), 0, 1) * beira
    # onde não há letra (alfa quase 0), o piso antigo é o próprio px: as emendas junto às letras também saem
    t = np.clip(a / 0.15, 0, 1)[..., None]
    piso = reg * (1 - t) + piso * t
    return a.astype(np.float32), piso


def _rotulo(img, s, o, q, anel=8.0, sig=4.0, desvio=45.0):
    z = q["zona"]
    jan, reg = _reg(img, s, o, (z[0] - anel, z[1] - anel, z[2] + anel, z[3] + anel), folga=2)
    Hh, W = reg.shape[:2]
    dentro = V.cob([V.ret(*z)], jan, s, o)
    w = G._pena(jan, s, o, z, q["lados"], q.get("pena", 3.0))
    a, piso = _letras_escuras(reg, dentro > 0.01, s)
    T = TH._quilt_cru(img, s, o, q["fonte"], Hh, W, semente=q.get("semente", 3011))
    med = np.median(reg[(dentro > 0.99) & (a < 0.01)], axis=0)
    ok = (dentro < 0.01) & (np.linalg.norm(reg - med[None, None], axis=2) < desvio)
    sg = sig * s
    Tl = cv2.GaussianBlur(T, (0, 0), sg)
    num = cv2.GaussianBlur(np.where(ok[..., None], reg, 0), (0, 0), sg)
    den = cv2.GaussianBlur(ok.astype(np.float32), (0, 0), sg)[..., None]
    razao = (num / np.maximum(den, 1e-4)) / np.maximum(Tl, 1.0)
    g_anel = np.median(razao[ok & (den[..., 0] > 0.3)], axis=0)
    c = 0.08
    novo = T * (razao * den + g_anel[None, None] * c) / (den + c)
    out = reg + (w * (1 - a))[..., None] * (novo - piso)
    return _por(img, jan, out)


def rotulo_sauna(img, s=1.0, o=(0.0, 0.0), q=ROT_SAUNA):
    return _rotulo(img, s, o, q)


def rotulo_vestiario(img, s=1.0, o=(0.0, 0.0), q=ROT_VEST):
    return _rotulo(img, s, o, q)


# ======================================================================================================================
# o retângulo de registro de cada correção no 12K (dentro do 12K com folga de 60 unidades: x 534 a 1581, y 1021 a
# 1726); a janela que se mexe pode ser maior (JANELA)
ITENS = {"wc_contorno": (840.0, 1022.0, 960.0, 1170.0), "dce1_contorno": (980.0, 1022.0, 1100.0, 1170.0),
         "wc_dce1_portas": (880.0, 1040.0, 980.0, 1170.0), "dce1_cama": (980.0, 1022.0, 1100.0, 1170.0),
         "elevador_porta": (1380.0, 1220.0, 1480.0, 1340.0), "elevador_shaft": (1300.0, 1220.0, 1400.0, 1340.0),
         "vestiario_box": (1150.0, 1620.0, 1290.0, 1720.0), "vestiario_porta": (1050.0, 1590.0, 1150.0, 1700.0),
         "sauna_porta": (900.0, 1590.0, 1040.0, 1700.0), "sauna_fachada": (700.0, 1600.0, 830.0, 1726.0),
         "ducha_filetes": (930.0, 1620.0, 1050.0, 1726.0), "ducha_janela": (930.0, 1620.0, 1050.0, 1726.0),
         "deposito_folhas": (1060.0, 1140.0, 1180.0, 1260.0), "deposito_escada": (1120.0, 1250.0, 1220.0, 1345.0),
         "rotulo_sauna": (780.0, 1600.0, 950.0, 1700.0), "rotulo_vestiario": (1100.0, 1600.0, 1230.0, 1726.0)}
JANELA = {"wc_contorno": (845.0, 1003.0, 925.0, 1056.0), "dce1_contorno": (995.0, 1003.0, 1083.0, 1032.0),
          "wc_dce1_portas": (915.0, 1060.0, 950.0, 1155.0), "dce1_cama": (980.0, 1003.0, 1085.0, 1155.0),
          "sauna_fachada": (745.0, 1598.0, 790.0, 1745.0), "ducha_janela": (860.0, 1145.0, 1005.0, 1748.0)}
SO_B = {"rotulo_sauna", "rotulo_vestiario"}


def item(img, nome, s=1.0, origem=(0.0, 0.0)):
    return globals()[nome](img, s, origem)


def main(so=None):
    c, pav = PLANTA.split("_")
    base = cv2.imread(str(EP.PROJ / EP.PLANTAS[PLANTA][0]))
    nomes = [n for n in ITENS if not so or n in so]
    novo = None
    for f in EP.PLANTAS[PLANTA]:
        opcao_b = f == EP.PLANTAS[PLANTA][-1]
        im = cv2.imread(str(EP.PROJ / f))
        for nome in nomes:
            if nome not in SO_B or opcao_b:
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
