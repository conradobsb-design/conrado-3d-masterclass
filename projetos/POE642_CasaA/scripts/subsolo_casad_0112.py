"""Casa D Subsolo, 01/12 (pedidos do cliente no 12K B): as portas quina a quina, os boxes, as bancadas e o piso junto às
janelas e às portas da sauna, da antessala da ducha, do vestiário, do WC DCE e do DCE 1.

- **porta_sauna** ("revise essa porta - deixe-a quina a quina com a parede"): a folha da porta da sauna (aberta, deitada
  ao longo da borda de cima da antessala) começa na quina da parede (a face do vão e a face de baixo da parede de cima);
  saem a lasca clara na quina, o arremate prateado e o puxador em pé da ponta de lá e a faixa manchada do piso logo
  abaixo da folha.
- **porta_vestiario**: a folha da porta do vestiário começa na face do vão (sem a peça prateada antes do contorno) e
  encosta na face da parede de cima; a ponta clara de dentro sai; o fio do contorno velho abaixo dela vira piso.
- **portas_box** ("revise essas portas também deixando-as quina a quina"): as duas folhas da divisória do vestiário
  (WC em cima, ducha embaixo) vão da quina da divisória até a parede, encostadas nas faces dela, no desenho das outras
  portas (o vidro cinza com o contorno preto fino), sem os arremates prateados e os tiques em pé; a divisória fica na
  espessura da parede que segue à direita (a face de cima e a de baixo alinhadas, sem o degrau).
- **wc_box** ("revise a bancada e o piso - principalmente rente as folhas de box"): as duas folhas de correr do box do
  WC DCE redesenhadas lisas (o vidro claro, sem esquadria), de parede a parede (a da esquerda desde a face da esquerda,
  a da direita até a face da direita, uma colada na outra), e o piso em volta delas e entre o box e a bancada refeito
  (sem a faixa de outro tom, o retângulo antigo e os riscos).
- **wc_bancada** e **vest_bancada** ("revise essa bancada também"): o granito marrom das duas bancadas limpo (sem os
  pontinhos brancos e os riscos claros), de parede a parede; as faixas de outro tom nas bordas (o contorno antigo duplo:
  embaixo no WC, à direita no vestiário) viram o mesmo granito, com a borda escura fina só nos lados livres; a cuba e a
  torneira ficam.
- **janelas_dce** ("revise o piso em frente as janelas"): nas janelas do WC DCE e do DCE 1, o vão abaixo do caixilho
  (até a face de fora da parede) era o travertino de fora manchado, com as pontas das paredes arredondadas: o vão recebe
  a soleira (a pedra da soleira da porta do DCE, de face a face), as pontas das paredes ficam retas e o travertino em
  frente às janelas é refeito limpo.
- **sauna_vidro**, **ducha_piso**, **pontinhos** ("revise essas falhas no piso, principalmente próximo as janelas e
  portas"): na sauna, a faixa junto à fachada de vidro (o fio rosado em pé e as manchas) e, na final, a linha rosada
  junto à parede de cima; na antessala, o fio escuro na face da parede da ducha, a faixa sob o trilho do box, a faixa
  acima dele, a face direita da parede da ducha (o fio claro), o pé da ducha junto à janela (a emenda em pé e a faixa
  clara); os pontinhos brancos e escuros soltos no Bege Bahia da sauna, da antessala e do vestiário (só no 12K).

Tudo em unidades da planta (os px da final 3840 x 2160); no 12K (~10,5 px por unidade) pelo registro local de cada
correção (ITENS). Onde a final e o 12K diferem no px, o par (final, 12K).

Final A e B, prancha e 12K A e B (pelo registro local).

  python3 subsolo_casad_0112.py [itens]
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
import um_pav_casaa_2511d as DD                  # noqa: E402
import terreo_casac_2711h as TH                  # noqa: E402
import subsolo_casad_3011 as SC                  # noqa: E402

PLANTA = "D_Subsolo"
DZ = json.loads((EP.PROJ / "POE642_Book/checklist/dados/doze_k.json").read_text())[PLANTA]


def _k(s):
    return 0 if s < 2.0 else 1


# ----------------------------------------------------------------------------------------------------------------------
# auxiliares
def _cor(img, s, o, r):
    return SC._cor_amostra(img, s, o, r)


def _perfil(img, s, o, r):
    """As cores de cima a baixo do retângulo r (a mediana de cada linha de px)."""
    jan, reg = SC._reg(img, s, o, r, folga=0)
    return np.median(reg, axis=1)


def _folha(img, s, o, r, perfil, w, borda, lados="ltrb"):
    """A folha deitada r = (x0, y0, x1, y1): o miolo pelo `perfil` (cores de cima a baixo, reamostradas na altura do
    miolo), o contorno de `w` unidades na cor `borda` nos `lados`; as beiras pela cobertura (nítidas)."""
    x0, y0, x1, y1 = r
    jan, reg = SC._reg(img, s, o, r, folga=2)
    _, ys = V.coords(jan, s, o)
    a0 = y0 + (w if "t" in lados else 0.0)
    a1 = y1 - (w if "b" in lados else 0.0)
    P = np.float32(perfil)
    n = len(P)
    t = np.clip((ys - a0) / max(a1 - a0, 1e-6), 0, 1)
    idx = np.clip(t * n - 0.5, 0, n - 1)
    i0 = np.floor(idx).astype(int)
    i1 = np.minimum(i0 + 1, n - 1)
    f = (idx - i0)[:, None]
    col = P[i0] * (1 - f) + P[i1] * f
    novo = np.repeat(col[:, None, :], reg.shape[1], axis=1)
    bs = []
    if "t" in lados:
        bs.append(V.ret(x0, y0, x1, y0 + w))
    if "b" in lados:
        bs.append(V.ret(x0, y1 - w, x1, y1))
    if "l" in lados:
        bs.append(V.ret(x0, y0 + (w if "t" in lados else 0), x0 + w, y1 - (w if "b" in lados else 0)))
    if "r" in lados:
        bs.append(V.ret(x1 - w, y0 + (w if "t" in lados else 0), x1, y1 - (w if "b" in lados else 0)))
    if bs:
        b = np.clip(V.cob(bs, jan, s, o), 0, 1)[..., None]
        novo = novo * (1 - b) + np.float32(borda) * b
    a = V.cob([V.ret(*r)], jan, s, o)[..., None]
    return SC._por(img, jan, reg * (1 - a) + novo * a)


def _quilt_em(img, s, o, r, fonte, lados="", pena=0.5, semente=112, p=4.0, cor=None):
    """O retângulo r recebe a trama tecida (image quilting) da `fonte`, no tom dela (ou no tom `cor`), com a emenda suave
    só nos lados abertos."""
    jan, reg = SC._reg(img, s, o, r, folga=2)
    H, W = reg.shape[:2]
    T = TH._quilt_cru(img, s, o, fonte, H, W, semente=semente, p=p)
    if cor is not None:
        T = T * (np.float32(cor) / np.maximum(T.reshape(-1, 3).mean(0), 1.0))[None, None]
    a = (SC.G._pena(jan, s, o, r, lados, pena) if lados else V.cob([V.ret(*r)], jan, s, o))[..., None]
    return SC._por(img, jan, reg * (1 - a) + T * a)


def _pontos(img, s, o, zona, fora=(), claro=24.0, escuro=48.0, area=2.2, larg=0.9):
    """Os pontinhos soltos (claros ou escuros, menores que `area` unidades², ou riscos mais finos que `larg`) no piso da
    zona, longe dos retângulos `fora` (rótulos, peças, paredes), refeitos pelo piso em volta (inpaint) com o grão fino
    do piso de volta."""
    jan, reg = SC._reg(img, s, o, zona, folga=0)
    u8 = np.clip(reg, 0, 255).astype(np.uint8)
    lum = reg.mean(2)
    k = max(3, int(round(2.5 * s)) | 1)
    med = cv2.medianBlur(u8, k).astype(np.float32).mean(2)
    d = lum - med
    cand = ((d > claro) | (d < -escuro)).astype(np.uint8)
    if fora:
        fm = V.cob([V.ret(*r) for r in fora], jan, s, o) > 0.01
        fm = cv2.dilate(fm.astype(np.uint8), SC._disco(0.8, s)).astype(bool)
        cand[fm] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(cand, 8)
    m = np.zeros(cand.shape, np.uint8)
    a_px = area * s * s
    for i in range(1, n):
        x, y, w, h, ar = st[i]
        if ar <= a_px or min(w, h) <= larg * s:
            m[lab == i] = 1
    if not m.any():
        return img
    m = cv2.dilate(m, SC._disco(0.35, s, 1))
    novo = cv2.inpaint(u8, m, max(2, int(round(0.8 * s))), cv2.INPAINT_TELEA).astype(np.float32)
    # o grão fino do piso de volta no que foi refeito
    rng = np.random.default_rng(112)
    ruido = cv2.GaussianBlur(rng.normal(0, 1, lum.shape).astype(np.float32), (0, 0), max(0.4, 0.15 * s))
    ruido *= (np.std(lum[m == 0] - med[m == 0]) * 0.8) / max(float(np.std(ruido)), 1e-3)
    novo = novo + ruido[..., None]
    a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), max(0.5, 0.15 * s))[..., None]
    return SC._por(img, jan, reg * (1 - a) + novo * a)


# ----------------------------------------------------------------------------------------------------------------------
# A porta da sauna (a folha aberta, deitada ao longo da borda de cima da antessala; o vão é o da parede de pé entre a
# sauna e a antessala, de 945,3 a 955). A quina da parede: na final, x 955 e a face de baixo em 1605; no 12K, x 955,0 e
# 1605,7. A folha (contorno preto e o vidro cinza, de 955,5 a 997,3 x 1606,1 a 1608,8 no 12K; colunas 956 a 997, linhas
# 1605 a 1608 na final) passa a começar na quina: de 955 a 997,3 (12K) / 998 (final), com o topo na face da parede.
# Antes dela, a quina limpa (a lasca clara de 954 a 955,6: a parede da mesma linha 3 unidades à esquerda, o vinílico da
# academia 3 unidades à direita), o arremate e o puxador da ponta de lá (997,3 a 1001,5 x 1604,6 a 1613: a mesma faixa
# 5 unidades à direita) e a faixa manchada logo abaixo da folha (até 1612,8: o Bege Bahia da antessala refeito).
PORTA_SAUNA = dict(
    parede=(((953.0, 1601.5, 955.0, 1605.0), (-3.0, 0.0)), ((953.0, 1602.5, 955.0, 1605.7), (-3.0, 0.0))),
    vinilico=(((955.0, 1600.0, 956.0, 1605.0), (2.0, 0.0)), ((955.0, 1602.5, 956.6, 1605.7), (3.0, 0.0))),
    ponta=(((998.0, 1604.0, 1001.0, 1612.0), (4.0, 0.0)), ((997.3, 1604.4, 1001.6, 1613.0), (5.0, 0.0))),
    piso=((955.0, 1609.0, 1001.0, 1612.0), (955.0, 1608.8, 1001.6, 1612.8)),
    folha=((955.0, 1605.0, 998.0, 1609.0), (955.0, 1605.7, 997.3, 1608.8)),
    miolo=((965.0, 1606.0, 990.0, 1608.0), (965.0, 1606.45, 990.0, 1608.5)),
    w=(1.0, 0.2), borda=((52.0, 56.0, 60.0), (34.0, 33.0, 36.0)),
    fora=((944.0, 1590.0, 955.0, 1660.0), (955.0, 1590.0, 1010.0, 1608.8)),
    fonte=(1028.0, 1612.0, 1060.0, 1638.0))


def porta_sauna(img, s=1.0, o=(0.0, 0.0), q=PORTA_SAUNA):
    k = _k(s)
    perfil = _perfil(img, s, o, q["miolo"][k])
    for nome, lados in (("parede", "l"), ("vinilico", "r"), ("ponta", "rtb")):
        r, d = q[nome][k]
        img = SC._copia(img, s, o, r, d, lados=lados, pena=0.5)
    img = SC._piso(img, s, o, [(q["piso"][k], "rb")], q["fonte"], fora=list(q["fora"]), anel=4.0, sig=2.0, pena=0.8)
    return _folha(img, s, o, q["folha"][k], perfil, q["w"][k], q["borda"][k])


# A porta do vestiário (o vão de 1092 a 1101 na parede de pé; a folha aberta deitada ao longo da parede de cima do
# vestiário). A quina: no 12K, a face do vão em 1100,9 e a face de baixo da parede em 1606,1; na final, x 1101 e 1606
# (a linha 1605 é o fio da face, como no resto da parede). A folha passa a ir de 1100,9 a 1143 (12K; antes, a peça
# prateada de 1101,8 a 1106,8 e o contorno desde 1106,7) e de 1101 a 1143 x 1606 a 1610 na final (antes, um contorno de
# 1103 a 1142 com o miolo meio cinza, meio bege, e a faixa clara na linha 1606). O miolo é o da própria folha no 12K e
# o da folha da sauna na final; o fio do contorno velho abaixo dela (a linha 1610 da final) e o fio claro sob a peça
# prateada (12K) viram o Bege Bahia do vestiário.
PORTA_VEST = dict(
    piso=((1101.0, 1610.0, 1145.0, 1612.0), (1100.9, 1609.1, 1145.0, 1611.2)),
    folha=((1101.0, 1606.0, 1143.0, 1610.0), (1100.9, 1606.1, 1143.0, 1609.1)),
    miolo=((965.0, 1606.0, 990.0, 1608.0), (1112.0, 1606.75, 1135.0, 1608.7)),
    w=(1.0, 0.2), borda=((52.0, 56.0, 60.0), (34.0, 33.0, 36.0)),
    fora=((1088.0, 1590.0, 1100.9, 1660.0), (1088.0, 1590.0, 1150.0, 1609.1)),
    fonte=(1140.0, 1703.0, 1188.0, 1732.0))


def porta_vestiario(img, s=1.0, o=(0.0, 0.0), q=PORTA_VEST):
    k = _k(s)
    perfil = _perfil(img, s, o, q["miolo"][k])
    img = SC._piso(img, s, o, [(q["piso"][k], "rb")], q["fonte"], fora=list(q["fora"]), anel=4.0, sig=2.0, pena=0.8)
    return _folha(img, s, o, q["folha"][k], perfil, q["w"][k], q["borda"][k])


# As duas folhas da divisória do vestiário (o WC em cima, a ducha embaixo; o vão de cada um na ponta da esquerda da
# divisória). No 12K, a divisória lisa ia de 1197,9 a 1242,5 x 1665,3 a 1672,3 e a parede à direita (até a parede do
# fundo, 1279,8) de 1665,9 a 1673,3; as folhas (prateadas, sem contorno) começavam em 1201,4, 3,5 unidades depois da
# quina, e acabavam em arremates e tiques em pé (até 1243,6 e 1678). Na final, a divisória nas linhas 1665 a 1671 e a
# parede nas 1666 a 1672; as folhas nas linhas 1663-1664 e 1672-1674, das colunas 1201 a 1241, com as peças da coluna
# 1242. Agora: o piso em volta refeito (o Bege Bahia do vestiário), a divisória na espessura da parede (12K: 1665,9 a
# 1673,3; final: 1666 a 1673), na cor da parede ao lado, e as folhas de 1197,9 (a quina) a 1242,5 (a parede), uma
# encostada em cada face: em cima, de 1663,9 a 1665,9 (12K) / 1663 a 1666 (final); embaixo, de 1673,3 a 1675,3 / 1673
# a 1676, no vidro cinza das portas com o contorno preto fino.
PORTAS_BOX = dict(
    pisos=(((1197.0, 1660.5, 1246.0, 1666.0), "ltr"), ((1197.0, 1672.0, 1246.0, 1679.0), "lrb")),
    pisos_k=(((1197.4, 1660.5, 1246.0, 1665.9), "ltr"), ((1197.4, 1672.3, 1246.0, 1679.0), "lrb")),
    divisoria=((1198.0, 1666.0, 1242.0, 1673.0), (1197.9, 1665.9, 1242.5, 1673.3)),
    parede=((1242.0, 1666.0, 1280.0, 1673.0), (1242.5, 1665.9, 1279.8, 1673.3)),
    amostra=(1246.0, 1667.5, 1262.0, 1671.5),
    cima=((1198.0, 1663.0, 1242.0, 1666.0), (1197.9, 1663.9, 1242.5, 1665.9)),
    baixo=((1198.0, 1673.0, 1242.0, 1676.0), (1197.9, 1673.3, 1242.5, 1675.3)),
    miolo=((965.0, 1606.0, 990.0, 1608.0), (1112.0, 1606.75, 1135.0, 1608.7)),
    w=(1.0, 0.2), borda=((52.0, 56.0, 60.0), (34.0, 33.0, 36.0)),
    fonte=(1140.0, 1703.0, 1188.0, 1732.0))


def portas_box(img, s=1.0, o=(0.0, 0.0), q=PORTAS_BOX):
    k = _k(s)
    perfil = _perfil(img, s, o, q["miolo"][k])
    cor = _cor(img, s, o, q["amostra"])
    zonas = list(q["pisos"] if k == 0 else q["pisos_k"])
    img = SC._piso(img, s, o, zonas, q["fonte"], fora=[q["divisoria"][k], q["parede"][k]], anel=4.0, sig=2.0,
                   pena=0.8)
    img = SC._pinta(img, s, o, [q["divisoria"][k]], cor)
    for nome, lados in (("cima", "ltrb"), ("baixo", "ltrb")):
        img = _folha(img, s, o, q[nome][k], perfil, q["w"][k], q["borda"][k], lados)
    return img


# ----------------------------------------------------------------------------------------------------------------------
# O box do WC DCE (as duas folhas de correr na linha y≈1053, de parede a parede: as faces em 849,5 e 920,8). No 12K a
# folha da esquerda ia de 849,3 a 888 x 1052,6 a 1054,25 (com um arremate escuro de 881 a 888 por cima) e a da direita
# de 881 a 920,6 x 1053,5 a 1055, com uma faixa escura acima dela; abaixo da folha da esquerda, até a bancada, um
# retângulo de outro tom com fios claros. Na final, a da esquerda nas linhas 1052-1053 e a da direita nas 1053-1054.
# Agora o piso (o vinílico do WC) é refeito de 1048,5 até a bancada e até 1062 do resto, e as folhas são redesenhadas
# lisas, no vidro claro do próprio box (o perfil dele), sem esquadria: a da esquerda da face da esquerda até 888 e a da
# direita, colada abaixo dela, de 881 até a face da direita.
WC_BOX = dict(
    zonas=([((849.5, 1048.0, 920.0, 1052.0), "t"), ((849.5, 1054.0, 870.0, 1059.5), ""),
            ((869.0, 1054.0, 920.0, 1061.0), "b"), ((887.5, 1051.5, 920.0, 1054.0), "")],
           [((849.5, 1048.5, 920.8, 1052.6), "t"), ((849.5, 1054.2, 870.0, 1059.8), ""),
            ((869.0, 1054.2, 920.8, 1062.0), "b"), ((887.5, 1052.2, 920.8, 1054.2), "")]),
    fora=(((838.0, 1040.0, 849.5, 1070.0), (920.0, 1040.0, 932.0, 1070.0), (849.5, 1059.5, 870.0, 1110.0)),
          ((838.0, 1040.0, 849.5, 1070.0), (920.8, 1040.0, 932.0, 1070.0), (849.5, 1059.8, 870.0, 1110.0))),
    esq=((849.5, 1052.0, 888.0, 1054.0), (849.5, 1052.6, 888.0, 1054.2)),
    dir=((881.0, 1054.0, 920.0, 1056.0), (881.0, 1054.2, 920.8, 1055.8)),
    vidro=((855.0, 1052.0, 876.0, 1054.0), (855.0, 1052.65, 876.0, 1054.2)),
    fonte=(882.0, 1104.0, 918.0, 1148.0))


def wc_box(img, s=1.0, o=(0.0, 0.0), q=WC_BOX):
    k = _k(s)
    perfil = _perfil(img, s, o, q["vidro"][k])
    img = SC._piso(img, s, o, q["zonas"][k], q["fonte"], fora=list(q["fora"][k]), anel=4.0, sig=2.5, pena=0.8)
    img = _folha(img, s, o, q["esq"][k], perfil, 0.0, (0, 0, 0), lados="")
    return _folha(img, s, o, q["dir"][k], perfil, 0.0, (0, 0, 0), lados="")


# ----------------------------------------------------------------------------------------------------------------------
# As bancadas de granito marrom (o WC DCE e o vestiário). Dentro da pedra: os pontinhos brancos, os riscos claros e os
# fios do contorno antigo (o duplo: no WC, a faixa de 1105,4 a 1108 embaixo; no vestiário, a de 1130,8 a 1133,4 à
# direita e o fio claro em 1660,2 em cima) saem pelo granito em volta (inpaint, com o grão fino do granito de volta);
# a pedra vai de parede a parede (o fio claro entre a parede e a pedra, à esquerda, vira granito); a borda escura fina
# (o tom do contorno das bancadas) fica só nos lados livres. A cuba e a torneira (as peças claras de 6 unidades² ou
# mais) ficam.
# WC: a faixa de baixo (1104 a 1107,7) recebe o granito de 5 unidades acima (abaixo da cuba); o fim do contorno velho
# que passava da pedra (869,85 a 871,5 embaixo) vira o vinílico de 2 unidades à direita. Vestiário: a pedra acaba no
# contorno (1130,9 no 12K, a coluna 1130 na final) e a faixa de outro tom à direita dele, até o Bege Bahia (1133,6),
# vira o Bege Bahia de 3,5 unidades à direita.
WC_BANCADA = dict(pedra=((849.5, 1060.0, 870.0, 1108.0), (849.5, 1059.9, 869.85, 1107.9)), livres="trb",
                  faixas=([((850.0, 1104.0, 869.0, 1107.0), (0.0, -5.0))], [((849.9, 1104.0, 869.6, 1107.7), (0.0, -5.0))]),
                  pisos=([((870.0, 1103.0, 872.0, 1109.0), (2.0, 0.0), "rtb")],
                         [((869.85, 1103.0, 872.0, 1109.5), (2.2, 0.0), "rtb")]))
VEST_BANCADA = dict(pedra=((1101.0, 1659.0, 1131.0, 1736.0), (1101.3, 1658.9, 1130.9, 1736.2)), livres="tr",
                    faixas=([], []),
                    pisos=([((1131.0, 1658.0, 1134.5, 1736.0), (3.0, 0.0), "rt")],
                           [((1130.9, 1657.8, 1134.6, 1736.2), (3.5, 0.0), "rt")]))
BORDA_GRANITO = (48.0, 62.0, 83.0)


def _bancada(img, s, o, q, dif=11.0):
    k = _k(s)
    R = q["pedra"][k]
    for r, d in q["faixas"][k]:
        img = SC._copia(img, s, o, r, d)
    for r, d, lados in q["pisos"][k]:
        img = SC._copia(img, s, o, r, d, lados=lados, pena=0.6)
    jan, reg = SC._reg(img, s, o, R, folga=3)
    dentro = V.cob([V.ret(*R)], jan, s, o)
    m_in = dentro > 0.5
    lum = reg.mean(2)
    g_med = np.median(reg[m_in & (lum < 110)], axis=0)
    g_lum = float(g_med.mean())
    # as peças (cuba, torneira): claras, grandes e não finas
    claro = ((lum > g_lum + 35) & m_in).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(claro, 8)
    pecas = np.zeros(claro.shape, np.uint8)
    for i in range(1, n):
        x, y, w, h, ar = st[i]
        if ar >= 6.0 * s * s and min(w, h) >= 0.9 * s:
            pecas[lab == i] = 1
    pecas = cv2.dilate(pecas, SC._disco(0.6, s, 1)).astype(bool)
    # o granito, com fora da pedra a cor dele (o inpaint só puxa granito)
    base = reg.copy()
    base[~m_in] = g_med
    u8 = np.clip(base, 0, 255).astype(np.uint8)
    kk = max(3, int(round(2.5 * s)) | 1)
    med = cv2.medianBlur(u8, kk).astype(np.float32).mean(2)
    dev = np.abs(base.mean(2) - med) > dif
    m = (dev & m_in & ~pecas).astype(np.uint8)
    m = cv2.dilate(m, SC._disco(0.3, s, 1))
    m[pecas] = 0
    novo = cv2.inpaint(u8, m, max(2, int(round(0.8 * s))), cv2.INPAINT_TELEA).astype(np.float32)
    rng = np.random.default_rng(112)
    ruido = cv2.GaussianBlur(rng.normal(0, 1, lum.shape).astype(np.float32), (0, 0), max(0.4, 0.12 * s))
    ok = m_in & (m == 0) & ~pecas
    alvo = float(np.std((base.mean(2) - med)[ok])) if ok.any() else 2.0
    ruido *= alvo / max(float(np.std(ruido)), 1e-3)
    novo = novo + ruido[..., None] * m[..., None]
    # a borda escura fina nos lados livres (não sobre as peças)
    x0, y0, x1, y1 = R
    e = 1.0 if s < 2.0 else 0.32
    bs = []
    if "t" in q["livres"]:
        bs.append(V.ret(x0, y0, x1, y0 + e))
    if "b" in q["livres"]:
        bs.append(V.ret(x0, y1 - e, x1, y1))
    if "r" in q["livres"]:
        bs.append(V.ret(x1 - e, y0, x1, y1))
    if "l" in q["livres"]:
        bs.append(V.ret(x0, y0, x0 + e, y1))
    b = np.clip(V.cob(bs, jan, s, o), 0, 1) * (~pecas)
    novo = novo * (1 - b[..., None]) + np.float32(BORDA_GRANITO) * b[..., None]
    a = dentro[..., None]
    return SC._por(img, jan, reg * (1 - a) + novo * a)


def wc_bancada(img, s=1.0, o=(0.0, 0.0), q=WC_BANCADA):
    return _bancada(img, s, o, q)


def vest_bancada(img, s=1.0, o=(0.0, 0.0), q=VEST_BANCADA):
    return _bancada(img, s, o, q)


# ----------------------------------------------------------------------------------------------------------------------
# As janelas da parede de baixo do WC DCE e do DCE 1 (de frente para o hall do Subsolo). Abaixo do caixilho (o contorno
# preto), até a face de fora da parede, o vão mostrava o travertino de fora, manchado (uma mancha esbranquiçada que
# passava para fora da parede), e as pontas das paredes dos dois lados arredondadas para dentro do vão. Agora: as pontas
# retas na face do vão (a parede da mesma linha 6 unidades para fora), o vão de face a face e do caixilho à face de fora
# na soleira (a trama da soleira da porta do DCE, no tom dela) e o travertino em frente refeito (o do hall, no tom do
# piso em volta). WC DCE: o vão de 865,5 a 901,5 (12K) / 866 a 901 (final), o caixilho até 1156,7 / 1157, a face de fora
# em 1161. DCE 1: o vão de 998,25 a 1058 / 998 a 1057, o caixilho até 1156,5 / 1157, a face em 1160,75 / 1161.
JANELAS = dict(
    vaos=(((866.0, 901.0, 1157.0, 1161.0), (998.0, 1057.0, 1157.0, 1161.0)),
          ((865.5, 901.5, 1156.7, 1161.0), (998.25, 1058.0, 1156.5, 1160.75))),
    soleira=((936.0, 1151.0, 973.0, 1160.0), (936.0, 1152.0, 973.0, 1159.5)),
    fonte=(870.0, 1170.0, 930.0, 1194.0))


def janelas_dce(img, s=1.0, o=(0.0, 0.0), q=JANELAS):
    k = _k(s)
    for (x0, x1, y0, y1) in q["vaos"][k]:
        img = SC._copia(img, s, o, (x0 - 6.0, y0 - 1.5, x0, y1), (-6.0, 0.0), lados="l", pena=0.6)
        img = SC._copia(img, s, o, (x1, y0 - 1.5, x1 + 6.0, y1), (6.0, 0.0), lados="r", pena=0.6)
        img = SC._piso(img, s, o, [((x0 - 8.0, y1, x1 + 8.0, y1 + 4.5), "lrb")], q["fonte"],
                       fora=[(x0 - 20.0, y0 - 12.0, x1 + 20.0, y1)], anel=4.0, sig=2.5, pena=1.0)
        img = _quilt_em(img, s, o, (x0, y0, x1, y1), q["soleira"][k], p=3.0)
    return img


# ----------------------------------------------------------------------------------------------------------------------
# A sauna junto à fachada de vidro (o vidro em pé até 763,2 no 12K / a coluna 763 na final): até 771,8, um fio rosado em
# pé (769,5 a 770,3 / a coluna 769) e manchas de um remendo antigo, de cima a baixo; na final, também a linha rosada 1606
# junto à parede de cima, de 764 a 945. O Bege Bahia da sauna é refeito (o da própria sauna, no tom do piso em volta).
SAUNA_VIDRO = dict(
    zonas=([((764.0, 1606.0, 772.0, 1736.0), "r"), ((772.0, 1606.0, 945.0, 1607.0), "b")],
           [((763.2, 1605.9, 771.8, 1736.0), "r")]),
    fora=((740.0, 1590.0, 763.2, 1745.0), (740.0, 1590.0, 960.0, 1605.9), (740.0, 1736.0, 960.0, 1750.0),
          (777.0, 1663.5, 945.0, 1736.0), (945.0, 1590.0, 960.0, 1750.0), (836.0, 1614.0, 896.0, 1658.0)),
    fonte=(778.0, 1608.0, 832.0, 1660.0))


def sauna_vidro(img, s=1.0, o=(0.0, 0.0), q=SAUNA_VIDRO):
    k = _k(s)
    return SC._piso(img, s, o, q["zonas"][k], q["fonte"], fora=list(q["fora"]), anel=4.0, sig=2.5, pena=1.0)


# A antessala da ducha (entre a sauna e o vestiário; a ducha de 955 a 1016,4 x 1656,4 a 1736,2 no 12K, com o box: o
# trilho de cima e a folha em pé em 973,4 a 975,4). Na face da parede da esquerda, o fio escuro (955 a 956,4, de 1659,7
# a 1707,5) e o degrau que ele deixava: a face reta em 955,55 (12K) de cima a baixo, a parede antes e o piso depois. Sob
# o trilho (até 1664) e acima dele (de 1650,5), as faixas de remendo; embaixo, junto à janela (de 1726 a 1736,2), a
# faixa clara e, de 1704,5 a 1726, a emenda em pé em x≈978,6: o Bege Bahia refeito (o da ducha) em volta do registro,
# do cano e da base do chuveiro (as peças cinzas, `_cinzas`, ficam). A face direita da parede da ducha (1026,8, com o
# fio claro de 1659 a 1690) e a de cima (1655,3, com a lasca na quina): retas.
DUCHA = dict(
    face_esq=((955.0, 1660.0, 1736.0), (955.55, 1659.7, 1736.2)),
    face_dir=((1027.0, 1655.0, 1736.0), (1026.8, 1655.3, 1736.2)),
    topo=((1016.0, 1027.0, 1655.0), (1016.4, 1026.8, 1655.3)),
    zonas_in=([((956.0, 1659.0, 1016.0, 1662.0), "b"), ((956.0, 1727.0, 1016.0, 1736.0), "t"),
               ((976.0, 1705.0, 980.0, 1727.0), "lrt")],
              [((955.6, 1659.7, 1016.0, 1664.0), "b"), ((955.6, 1726.0, 1016.0, 1736.2), "t"),
               ((976.0, 1704.5, 980.3, 1726.0), "lrt")]),
    zonas_fora=([((955.0, 1651.0, 1027.0, 1655.0), "tr"), ((955.0, 1655.0, 1016.0, 1656.0), "")],
                [((955.0, 1650.5, 1027.5, 1655.3), "tr"), ((955.0, 1655.3, 1016.4, 1656.4), "")]),
    fora_in=((940.0, 1640.0, 955.6, 1750.0), (1016.0, 1640.0, 1030.0, 1750.0), (940.0, 1736.0, 1030.0, 1750.0),
             (940.0, 1640.0, 1030.0, 1659.7), (973.2, 1659.7, 975.6, 1704.2)),
    fora_fora=((940.0, 1590.0, 955.0, 1660.0), (955.0, 1655.3, 1030.0, 1700.0), (954.0, 1656.4, 1017.0, 1662.0),
               (940.0, 1590.0, 1030.0, 1609.0)),
    fonte_in=(996.0, 1665.0, 1015.0, 1700.0),
    fonte_fora=(1028.0, 1612.0, 1060.0, 1638.0))


def _cinzas(reg, s):
    """As peças cinzas (o registro, o cano e a base do chuveiro) sobre o Bege Bahia: pouca cor e não claras."""
    sat = reg.max(2) - reg.min(2)
    m = ((sat < 16) & (reg.mean(2) < 190)).astype(np.uint8)
    if s >= 2.0:
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, SC._disco(0.25, s, 1))
    m = cv2.dilate(m, SC._disco(0.35, s, 1)).astype(np.float32)
    return np.clip(cv2.GaussianBlur(m, (0, 0), max(0.5, 0.12 * s)) * 1.5, 0, 1)


def ducha_piso(img, s=1.0, o=(0.0, 0.0), q=DUCHA):
    k = _k(s)
    img = SC._piso(img, s, o, q["zonas_in"][k], q["fonte_in"], objeto=_cinzas, fora=list(q["fora_in"]), anel=4.0,
                   sig=2.5, pena=1.0)
    img = SC._piso(img, s, o, q["zonas_fora"][k], q["fonte_fora"], fora=list(q["fora_fora"]), anel=4.0, sig=2.5,
                   pena=1.0)
    x, a0, a1 = q["face_esq"][k]
    img = SC._aresta(img, s, o, "v", a0, a1, x, 1.2, 1.4, -2.5, 3.0, pontas="i", pena=0.6)
    x, a0, a1 = q["face_dir"][k]
    img = SC._aresta(img, s, o, "v", a0, a1, x, 1.2, 1.3, -3.0, 3.0, pontas="", pena=0.6)
    a0, a1, y = q["topo"][k]
    return SC._aresta(img, s, o, "h", a0, a1, y, 1.0, 1.0, -2.5, 3.0, pontas="", pena=0.6)


# Os pontinhos soltos no Bege Bahia (só no 12K; na final eles não aparecem): a sauna (acima do banco), a antessala e o
# vestiário, longe dos rótulos, das peças e das paredes.
PONTOS = [((772.0, 1608.0, 944.0, 1662.0), [(836.0, 1614.0, 896.0, 1658.0)]),
          ((1027.5, 1608.5, 1091.0, 1734.0), []),
          ((957.0, 1609.0, 1015.0, 1655.0), []),
          ((1134.5, 1611.5, 1195.5, 1734.0), [(1126.0, 1612.0, 1198.0, 1658.0), (1194.0, 1604.0, 1203.5, 1620.0),
                                              (1194.0, 1709.0, 1203.5, 1737.0)]),
          ((1204.0, 1609.0, 1278.0, 1661.0), [(1246.0, 1622.0, 1281.0, 1650.0), (1194.0, 1604.0, 1203.5, 1620.0)]),
          ((1204.0, 1677.0, 1278.0, 1734.0), [(1225.0, 1690.0, 1281.0, 1716.0), (1194.0, 1709.0, 1203.5, 1737.0),
                                              (1211.5, 1714.0, 1217.5, 1737.0)])]


def pontinhos(img, s=1.0, o=(0.0, 0.0), q=PONTOS):
    if s < 2.0:
        return img
    for zona, fora in q:
        img = _pontos(img, s, o, zona, fora=fora)
    return img


# ======================================================================================================================
# o retângulo de registro de cada correção no 12K (dentro do 12K com folga: x 534 a 1581, y 1021 a 1726)
ITENS = {"porta_sauna": (900.0, 1560.0, 1060.0, 1680.0), "porta_vestiario": (1060.0, 1590.0, 1300.0, 1726.0),
         "portas_box": (1060.0, 1590.0, 1300.0, 1726.0), "wc_box": (840.0, 1022.0, 960.0, 1170.0),
         "wc_bancada": (840.0, 1022.0, 960.0, 1170.0), "vest_bancada": (1060.0, 1590.0, 1300.0, 1726.0),
         "janelas_dce": (840.0, 1022.0, 1100.0, 1170.0), "sauna_vidro": (740.0, 1590.0, 960.0, 1726.0),
         "ducha_piso": (940.0, 1590.0, 1100.0, 1726.0), "pontinhos": (740.0, 1590.0, 1300.0, 1726.0)}
JANELA = {"porta_sauna": (940.0, 1595.0, 1070.0, 1650.0), "porta_vestiario": (960.0, 1595.0, 1150.0, 1700.0),
          "portas_box": (950.0, 1595.0, 1290.0, 1690.0), "wc_box": (838.0, 1035.0, 935.0, 1115.0),
          "wc_bancada": (838.0, 1050.0, 880.0, 1115.0), "vest_bancada": (1090.0, 1650.0, 1145.0, 1745.0),
          "janelas_dce": (840.0, 1140.0, 1080.0, 1200.0), "sauna_vidro": (740.0, 1595.0, 960.0, 1745.0),
          "ducha_piso": (940.0, 1595.0, 1100.0, 1745.0), "pontinhos": (760.0, 1600.0, 1285.0, 1740.0)}
SO_B = set()
ORDEM = ["porta_sauna", "porta_vestiario", "portas_box", "wc_box", "wc_bancada", "vest_bancada", "janelas_dce",
         "sauna_vidro", "ducha_piso", "pontinhos"]


def item(img, nome, s=1.0, origem=(0.0, 0.0)):
    return globals()[nome](img, s, origem)


def main(so=None):
    c, pav = PLANTA.split("_")
    base = cv2.imread(str(EP.PROJ / EP.PLANTAS[PLANTA][0]))
    nomes = [n for n in ORDEM if not so or n in so]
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
