"""Casa E Térreo, 01/12 (c): os pedidos do usuário sobre o 12K B depois da rodada 0112b.

- **piscina_tom** ("esse é o tom da piscina da casa D, façamos o mesmo na casa E"): a água da E (fundo HSV 88/36/135,
  raso 88/36/171) passa ao tom da D (fundo 108/46/127, raso 108/45/165): o matiz +20 (40°), a saturação x 1,27 e o
  claro x 0,95, em todos os px de água da piscina, da prainha e do spa (o Bege Bahia das bordas, os vidros e o rótulo
  ficam).
- **bancada_gourmet** ("corrija a bancada e o seu entorno. remova linha cinza que circunda. melhore a aparência"): a
  linha cinza-clara em volta do granito sai (as faixas das 4 bordas recebem o granito de logo para dentro; junto da
  churrasqueira e da cuba, o de mais adiante na mesma linha), o granito vai até a geladeira (o vão cinza sai), a borda da
  frente ganha o fio escuro do tampo e a sombra curta no piso.
- **jardim_contorno** ("corrija o contorno e remova as falhas em volta do jardim"): o retângulo do PDF (1876,8 a 2217,2
  x 1048,3 a 1121,9); por fora, os halos e as barras escuras saem (o travertino de logo ao lado); por dentro, a grama de
  logo para dentro nas bordas, com a sombra interna curta (a borda nítida do canteiro).
- **portas_escritorio** ("corrija essas portas do escritório. elas precisam se encontrar"): as duas folhas de correr da
  parede esquerda se encontram no meio do vão (y 1054,3), cada uma com o próprio trecho do meio, e o fio da junta.
- **piso_escritorio** ("corrija essas manchas no piso e na frente do armário do escritório"): a faixa clara com pontinhos
  logo abaixo do armário sai (o travertino de logo abaixo; atrás da cadeira, o da mesma linha mais à esquerda).
- **canto_escritorio** ("corrija a poltrona e o vaso do escritório"; "corrija a cortina e o vaso do escritório"): o piso
  do canto (a poltrona de antes, o vaso cortado pela cortina e as sombras) é refeito com o travertino limpo do living
  (no tom do escritório); entra a poltrona creme com o aro de madeira da biblioteca (a das poltronas do living), no
  lugar e no giro de antes, e o vaso de folhagem do hall, inteiro, fora da cortina.
- **cortina_escritorio**: a cortina da fachada direita na C4, como no living (o PNG de linho em ondas, 12 de pano, o
  trilho junto ao vidro), de 919,5 a 1189,5; a sobra da de antes, à esquerda, o piso (e o armário) de logo ao lado.
- **folhas_living** ("mantenha o mesmo material das folhas de vidro para as quatro"): as folhas 3 e 4 da fachada de
  baixo (sem o vidro, só os fios) recebem o vidro da folha 2 (o perfil dela, linha a linha, no centro de cada uma).
- **degraus** ("mantenha o mesmo tom para todos os degraus. um pouco mais escurecido. corrija as duas peças maiores"):
  os 10 degraus da escada do jardim (os patamares 1 e 4, os maiores, eram mais claros) num tom só, um pouco mais escuro
  que o dos degraus estreitos (173/196/214): o ganho de cada nível (a parte visível dele) até esse tom; as sombras e os
  fios de cada degrau ficam.
- **parede_garagem** ("remova essa linha preta vertical da parede"): o fio escuro a 3 unidades da face, ao longo da parede
  da direita da garagem, sai (o cinza da parede).
- **paredes_lavabo** ("corrija essas falhas nas paredes, mantendo a cor sólida e a geometria perfeita"): o mesmo fio na
  parede do escritório e do lavabo (x 2486) sai, e o bloco à direita do lavabo (2488 a 2638 x 1288,7 a 1328,4) vira um
  retângulo cinza chapado (sem o disco claro embaixo nem a grama no canto).
- **soleiras_hall** ("corrija os desenhos dessas soleiras e seus contornos"): a fachada de baixo do hall pelo PDF: as
  soleiras (a da esquerda, 2114 a 2213,6 x 1548,5 a 1560; a de baixo, 2328 a 2488 x 1575 a 1587,5; a da direita, 2476
  a 2488 x 1497 a 1587,5) no travertino mais escuro da porta principal (o grão dela), sem os halos e tracejados em volta;
  o bloco e os batentes no cinza chapado; as folhas no vidro das folhas do living.

Final, prancha e 12K A e B (pelo registro local).

  python3 terreo_casae_0112c.py [itens]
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
import vetor_2511 as V                           # noqa: E402
import terreo_casae_0112b as TB                  # noqa: E402

PLANTA = "E_Terreo"
DZ = json.loads((EP.PROJ / "POE642_Book/checklist/dados/doze_k.json").read_text())[PLANTA]
PAREDE = (80.0, 80.0, 80.0)
_uv = TB._uv


def _copias(img, s, o, lista, pena=0.0):
    """Várias cópias (retângulo, deslocamento) em sequência (a de depois já vê a de antes)."""
    for c in lista:
        r, d = c[0], c[1]
        lados, pn = (c[2], c[3]) if len(c) > 2 else ("", 0.5)
        img = SC._copia(img, s, o, r, d, lados=lados, pena=pn)
    return img


# ----------------------------------------------------------------------------------------------------------------------
PISC = dict(r=(640.0, 895.0, 1150.0, 1290.0), dh=40.0, fs=1.27, fv=0.95, h=(140.0, 215.0), smin=0.04, vmin=0.2,
            fecha=4.0, v_reflexo=0.55, s_reflexo=0.3, h_reflexo=214.0)


def piscina_tom(img, s=1.0, o=(0.0, 0.0), q=PISC):
    jan, reg = SC._reg(img, s, o, q["r"], folga=1)
    hsv = cv2.cvtColor(reg / 255.0, cv2.COLOR_BGR2HSV)
    H_, S_, V_ = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    agua = (H_ >= q["h"][0]) & (H_ <= q["h"][1]) & (S_ >= q["smin"]) & (V_ >= q["vmin"])
    # os reflexos claros (as linhas brancas, levemente amareladas) no meio da água: o matiz novo da água, o resto igual
    k = max(3, int(round(q["fecha"] * s)) | 1)
    fechada = cv2.morphologyEx(agua.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((k, k), np.uint8)) > 0
    reflexo = fechada & ~agua & (V_ >= q["v_reflexo"]) & (S_ < q["s_reflexo"])
    m = agua | reflexo
    w = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.5 * max(s, 1.0)) * (m | (S_ >= q["smin"]))
    n = hsv.copy()
    n[..., 0] = np.where(reflexo, q["h_reflexo"], np.mod(H_ + q["dh"], 360.0))
    n[..., 1] = np.clip(S_ * q["fs"], 0, 1)
    n[..., 2] = np.clip(V_ * q["fv"], 0, 1)
    novo = cv2.cvtColor(n.astype(np.float32), cv2.COLOR_HSV2BGR) * 255.0
    a = w[..., None]
    return SC._por(img, jan, reg * (1 - a) + novo * a)


# ----------------------------------------------------------------------------------------------------------------------
# a bancada (PDF 1094 a 1342,4 x 602,5 a 645,35); a geladeira a 1344,7; a churrasqueira 1104-1168, a cuba e a torneira
# 1234-1290: ali as faixas de cima e de baixo vêm de mais adiante na mesma linha
GOURMET = dict(r=(1094.0, 602.5, 1344.7, 646.2),
               faixas=[((1094.0, 602.5, 1100.0, 646.2), (7.0, 0.0)),
                       ((1335.5, 602.5, 1344.7, 646.2), (-10.0, 0.0)),
                       ((1094.0, 602.5, 1104.0, 607.0), (0.0, 6.0)), ((1104.0, 602.5, 1168.0, 607.0), (70.0, 6.0)),
                       ((1168.0, 602.5, 1234.0, 607.0), (0.0, 6.0)), ((1234.0, 602.5, 1290.0, 607.0), (50.0, 6.0)),
                       ((1290.0, 602.5, 1344.7, 607.0), (0.0, 6.0)),
                       ((1094.0, 641.3, 1104.0, 646.2), (0.0, -6.0)), ((1104.0, 641.3, 1168.0, 646.2), (70.0, -6.0)),
                       ((1168.0, 641.3, 1234.0, 646.2), (0.0, -6.0)), ((1234.0, 641.3, 1290.0, 646.2), (50.0, -6.0)),
                       ((1290.0, 641.3, 1344.7, 646.2), (0.0, -6.0))],
               fio=1.0, fio_k=0.78, sombra=(3.5, 0.22, 1.3))


def bancada_gourmet(img, s=1.0, o=(0.0, 0.0), q=GOURMET):
    img = _copias(img, s, o, q["faixas"])
    x0, y0, x1, y1 = q["r"]
    # o fio da frente do tampo e a sombra curta no piso logo abaixo
    larg, forca, dec = q["sombra"]
    r = (x0, y1 - q["fio"], x1, y1 + larg)
    jan, reg = SC._reg(img, s, o, r, folga=1)
    X, Y = _uv(jan, s, o)
    dentro = V.cob([V.ret(x0, y1 - q["fio"], x1, y1)], jan, s, o)
    fora = V.cob([V.ret(x0, y1, x1, y1 + larg)], jan, s, o)
    f = 1 - dentro * (1 - q["fio_k"]) - fora * forca * np.exp(-np.maximum(Y - y1, 0) / dec)
    return SC._por(img, jan, reg * f[..., None])


# ----------------------------------------------------------------------------------------------------------------------
JARDIM = dict(r=(1876.8, 1048.3, 2217.2, 1121.9),
              fora=[((1864.0, 1048.3, 1876.8, 1121.9), (-13.0, 0.0)), ((2217.2, 1048.3, 2230.0, 1121.9), (13.0, 0.0)),
                    ((1864.0, 1121.9, 2230.0, 1127.0), (0.0, 6.0))],
              dentro=[((1876.8, 1048.3, 1883.0, 1121.9), (7.0, 0.0)), ((2211.0, 1048.3, 2217.2, 1121.9), (-7.0, 0.0)),
                      ((1876.8, 1048.3, 2217.2, 1052.0), (0.0, 5.0)), ((1876.8, 1118.0, 2217.2, 1121.9), (0.0, -5.0))],
              sombra=(0.28, 1.4))


def jardim_contorno(img, s=1.0, o=(0.0, 0.0), q=JARDIM):
    img = _copias(img, s, o, q["fora"])
    img = _copias(img, s, o, q["dentro"])
    x0, y0, x1, y1 = q["r"]
    jan, reg = SC._reg(img, s, o, q["r"], folga=1)
    X, Y = _uv(jan, s, o)
    d = np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Y - y0, y1 - Y))
    forca, dec = q["sombra"]
    a = V.cob([V.ret(*q["r"])], jan, s, o)
    f = 1 - a * forca * np.exp(-np.maximum(d, 0) / dec)
    return SC._por(img, jan, reg * f[..., None])


# ----------------------------------------------------------------------------------------------------------------------
PORTAS_ESC = dict(cima=((2282.4, 1036.0, 2286.8, 1054.3), (0.0, -24.0)),
                  baixo=((2282.4, 1054.3, 2286.8, 1066.0), (0.0, 24.0)),
                  junta=(2283.4, 1054.0, 2286.0, 1054.6), cor=(128.0, 134.0, 140.0))


def portas_escritorio(img, s=1.0, o=(0.0, 0.0), q=PORTAS_ESC):
    img = _copias(img, s, o, [q["cima"], q["baixo"]])
    return SC._pinta(img, s, o, [q["junta"]], q["cor"])


# ----------------------------------------------------------------------------------------------------------------------
PISO_ESC = dict(faixas=[((2297.0, 948.9, 2356.0, 952.6), (0.0, 4.0)), ((2404.0, 948.9, 2461.0, 952.6), (0.0, 4.0)),
                        ((2356.0, 948.9, 2404.0, 952.6), (-58.0, 0.0))])


def piso_escritorio(img, s=1.0, o=(0.0, 0.0), q=PISO_ESC):
    return _copias(img, s, o, q["faixas"])


# ----------------------------------------------------------------------------------------------------------------------
# o canto de baixo do escritório: o piso refeito com o travertino do living (2095-2215 x 1180-1258), no tom de logo em
# volta; a poltrona (a das poltronas do living) e o vaso do hall
CANTO = dict(r=(2335.0, 1113.0, 2463.6, 1187.2), d=(-240.0, 67.0), pena=5.0, anel=6.0,
             poltrona=("POE642_CasaE/biblioteca-objetos/02-terreo/living/poltrona-creme-madeira-render.png",
                       (2394.0, 1147.0), 50.0, (-1.0, -1.0)),
             vaso=("POE642_CasaE/biblioteca-objetos/02-terreo/hall-de-entrada/vaso-folhagem-a.png",
                   (2446.0, 1171.5), 27.0))


def _piso_de(img, s, o, r, d, pena, anel, lados="lrt"):
    """O retângulo r recebe o piso deslocado d (outro trecho do mesmo travertino), no tom do anel em volta (o ganho por
    canal), com a emenda suave (`pena`) nos lados abertos."""
    x0, y0, x1, y1 = r
    jan, reg = SC._reg(img, s, o, (x0 - anel, y0 - anel, x1 + anel, y1 + anel), folga=1)
    X, Y = _uv(jan, s, o)
    fonte = SC._fonte(img, jan, s, d)
    dentro = (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1)
    em_volta = ~dentro & (np.abs(fonte - reg).sum(2) < 1e9)
    L = reg.mean(2)
    ok = em_volta & (L > 150)
    ganho = np.median(reg[ok], 0) / np.maximum(np.median(fonte[dentro], 0), 1.0) if ok.any() else np.ones(3)
    fonte = fonte * ganho.astype(np.float32)
    dx = np.minimum(X - x0 if "l" in lados else 1e9, x1 - X if "r" in lados else 1e9)
    dy = np.minimum(Y - y0 if "t" in lados else 1e9, y1 - Y if "b" in lados else 1e9)
    a = np.clip(np.minimum(dx, dy) / pena + 0.5, 0, 1) * dentro
    a = np.maximum(a, V.cob([V.ret(*r)], jan, s, o) * (np.minimum(dx, dy) > pena))
    return SC._por(img, jan, reg * (1 - a[..., None]) + fonte * a[..., None])


def canto_escritorio(img, s=1.0, o=(0.0, 0.0), q=CANTO):
    import mobiliario_terreo_casac_1311 as MB
    img = _piso_de(img, s, o, q["r"], q["d"], q["pena"], q["anel"])
    rel, (cx, cy), lado, fr = q["poltrona"]
    P = TB._png(rel)
    img = TB._pousa(img, P, cx, cy, lado * P.shape[1] / P.shape[0], lado, MB.frente(fr), s, o)
    rel, (cx, cy), ld = q["vaso"]
    P = TB._png(rel)
    img = TB._pousa(img, P, cx, cy, ld * P.shape[1] / max(P.shape), ld * P.shape[0] / max(P.shape), 0.0, s, o)
    return np.clip(img, 0, 255)


# ----------------------------------------------------------------------------------------------------------------------
CORT_ESC = dict(x=2475.6, y=(919.5, 1187.3), armario=((2452.0, 920.6, 2463.8, 946.6), (2444.0, 924.0, 2451.0, 944.0)),
                # o piso da sobra: o de logo à esquerda, menos na altura da mesa (988 a 1045), onde vem o de logo abaixo
                sobras=[((2452.0, 946.6, 2463.8, 948.9), (-14.0, 0.0)),
                        ((2449.0, 1045.0, 2463.8, 1113.0), (-15.0, 0.0), "l", 2.5),
                        ((2449.0, 948.9, 2463.8, 988.0), (-15.0, 0.0), "l", 2.5),
                        ((2449.0, 988.0, 2463.8, 1045.0), (0.0, 58.0), "l", 2.5)])


def _cortina_dir(img, s, o, ex, t0, t1, q=TB.CORT):
    """A C4 na vertical com o trilho à direita (em x = ex, junto do vidro) e o pano para a esquerda."""
    import biblioteca_terreo_casaa_1211 as BT
    import biblioteca_1pav_casaa_1211 as B1
    P = TB._peca(q["png"])
    x0p, n = q["png_corte"]
    P = np.ascontiguousarray(P[:, x0p:x0p + int(round(n * q["png_passo"]))])
    comp, prof = t1 - t0, q["prof"]
    k = prof / P.shape[0]
    larg = comp / k
    rep = int(np.ceil(larg / P.shape[1]))
    T = np.ascontiguousarray(np.concatenate([P] * max(rep, 1), axis=1)[:, :int(round(larg))])
    T[..., :3] *= q["tom"]
    T = np.ascontiguousarray(np.rot90(T, -1))           # o trilho (em cima no PNG) à direita
    cx, cy = ex - prof / 2, (t0 + t1) / 2
    out = img.astype(np.float32)
    return BT.pousar(out, T, (cx - o[0]) * s, (cy - o[1]) * s, prof * s, comp * s, 0.0, BT.SOMBRAS["movel"],
                     B1.PX_M * s)


def cortina_escritorio(img, s=1.0, o=(0.0, 0.0), q=CORT_ESC):
    r, amostra = q["armario"]
    img = SC._pinta(img, s, o, [r], SC._cor_amostra(img, s, o, amostra))
    img = _copias(img, s, o, q["sobras"])
    return np.clip(_cortina_dir(img, s, o, q["x"], *q["y"]), 0, 255)


# ----------------------------------------------------------------------------------------------------------------------
# o vidro da folha 2 (o perfil dela, linha a linha, em 1718-1828 x 1549-1558; o centro a 1553,5, a meia altura 2,5)
VIDRO = dict(molde=(1718.0, 1548.5, 1828.0, 1558.5), c=1553.5, meia=2.5, borda=0.35)
FOLHAS = dict(acima=((1840.5, 1545.3, 1963.75, 1548.8), (-124.0, 0.0)),
              folhas=[("h", 1551.2, 1840.5, 1963.75), ("h", 1548.15, 1968.75, 2092.0)])


def _perfil(img, s, o, q=VIDRO):
    jan, reg = SC._reg(img, s, o, q["molde"], folga=0)
    _, ys = V.coords(jan, s, o)
    return ys, reg.mean(1)


def _vidro(img, s, o, perfil, eixo, c, t0, t1, q=VIDRO):
    """A folha no vidro do molde: eixo 'h' (o centro na linha y = c, de x = t0 a t1) ou 'v' (na coluna x = c, de y = t0
    a t1); o perfil do molde, deslocado para o centro, na faixa de ±meia (+ borda) em volta dele."""
    ys, P = perfil
    m = q["meia"] + q["borda"]
    r = (t0, c - m, t1, c + m) if eixo == "h" else (c - m, t0, c + m, t1)
    jan, reg = SC._reg(img, s, o, r, folga=1)
    X, Y = _uv(jan, s, o)
    u = (Y if eixo == "h" else X) - c
    novo = np.stack([np.interp(u + q["c"], ys, P[:, k]) for k in range(3)], -1).astype(np.float32)
    a = np.clip((m - np.abs(u)) * s + 0.5, 0, 1) * (V.cob([V.ret(*r)], jan, s, o) > 0) * \
        np.clip(np.minimum((X - t0) if eixo == "h" else (Y - t0), (t1 - X) if eixo == "h" else (t1 - Y)) * s + 0.5, 0, 1)
    return SC._por(img, jan, reg * (1 - a[..., None]) + novo * a[..., None])


def folhas_living(img, s=1.0, o=(0.0, 0.0), q=FOLHAS):
    perfil = _perfil(img, s, o)
    img = _copias(img, s, o, [q["acima"]])
    for eixo, c, t0, t1 in q["folhas"]:
        img = _vidro(img, s, o, perfil, eixo, c, t0, t1)
    return img


# ----------------------------------------------------------------------------------------------------------------------
# os degraus (as bordas do render; o 1 embaixo, o 10 em cima); o tom de todos
DEGRAUS = dict(niveis=[(459.5, 990.0, 603.4, 1374.2), (515.0, 1102.2, 579.2, 1332.0), (539.0, 1120.5, 603.2, 1349.8),
                       (562.9, 1139.6, 706.3, 1521.8), (634.2, 1220.5, 698.6, 1450.1), (658.0, 1238.4, 722.5, 1468.1),
                       (682.6, 1256.5, 746.4, 1485.7), (706.2, 1274.3, 754.3, 1503.4), (730.2, 1291.9, 766.2, 1522.3),
                       (754.2, 1256.3, 784.6, 1485.8)],
               tom=(173.0, 196.0, 214.0), s_max=90, v_min=110, sigma=18.0, sem_sombra=0.94)


def degraus(img, s=1.0, o=(0.0, 0.0), q=DEGRAUS):
    rs = q["niveis"]
    caixa = (min(r[0] for r in rs), min(r[1] for r in rs), max(r[2] for r in rs), max(r[3] for r in rs))
    jan, reg = SC._reg(img, s, o, caixa, folga=1)
    X, Y = _uv(jan, s, o)
    nivel = np.zeros(X.shape, np.int32)
    for k, (x0, y0, x1, y1) in enumerate(rs, 1):
        nivel[(X >= x0) & (X < x1) & (Y >= y0) & (Y < y1)] = k
    hsv = cv2.cvtColor(np.clip(reg, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV)
    pedra = (hsv[..., 1] < q["s_max"]) & (hsv[..., 2] > q["v_min"]) & (nivel > 0)
    ganho = np.ones(reg.shape, np.float32)
    tom = np.float32(q["tom"])
    L = reg.mean(2)
    sg = q["sigma"] * s
    for k in range(1, len(rs) + 1):
        mk = (nivel == k) & pedra
        if mk.sum() < 20:
            continue
        # o tom local do nível (sem as sombras e os fios, mais escuros), pela média ponderada numa janela larga: o
        # degradê dos patamares grandes sai junto, o grão e as sombras ficam
        ok = (mk & (L > q["sem_sombra"] * np.median(L[mk]))).astype(np.float32)
        num = cv2.GaussianBlur(reg * ok[..., None], (0, 0), sg)
        den = cv2.GaussianBlur(ok, (0, 0), sg)[..., None]
        local = np.where(den > 0.02, num / np.maximum(den, 1e-3), np.median(reg[mk], 0))
        ganho[mk] = (tom / np.maximum(local, 1.0))[mk]
    return SC._por(img, jan, reg * ganho)


# ----------------------------------------------------------------------------------------------------------------------
PAREDE_GAR = dict(rets=[(3033.7, 641.5, 3035.3, 909.6)])


def parede_garagem(img, s=1.0, o=(0.0, 0.0), q=PAREDE_GAR):
    return SC._pinta(img, s, o, q["rets"], PAREDE)


PAREDES_LAV = dict(rets=[(2485.7, 909.8, 2487.3, 983.2), (2485.7, 1126.8, 2487.3, 1288.7),
                         (2485.7, 1288.7, 2638.0, 1328.4)])


def paredes_lavabo(img, s=1.0, o=(0.0, 0.0), q=PAREDES_LAV):
    return SC._pinta(img, s, o, q["rets"], PAREDE)


# ----------------------------------------------------------------------------------------------------------------------
# a fachada de baixo do hall pelo PDF; a soleira da porta principal (2476-2488 x 1335-1485) é o molde do grão
HALL = dict(limpa=[((2114.0, 1560.0, 2213.6, 1565.0), (0.0, 6.0)),
                   ((2203.0, 1560.0, 2217.0, 1594.0), (-14.0, 0.0)),
                   ((2203.0, 1587.5, 2497.0, 1594.0), (0.0, 7.0)),
                   ((2488.0, 1490.0, 2497.0, 1594.0), (9.0, 0.0)),
                   ((2114.0, 1544.5, 2213.6, 1548.5), (0.0, -5.0)),
                   ((2230.0, 1544.5, 2325.0, 1548.5), (0.0, -5.0)),
                   ((2392.0, 1569.0, 2462.0, 1575.0), (0.0, -7.0)),
                   ((2328.0, 1571.0, 2392.0, 1575.0), (70.0, 0.0)),
                   ((2469.0, 1497.0, 2476.0, 1540.0), (-8.0, 0.0))],
            paredes=[(2217.0, 1548.5, 2325.0, 1587.5), (2213.6, 1548.5, 2217.0, 1560.0), (2325.0, 1575.0, 2328.0, 1587.5)],
            molde=(2476.0, 1377.0, 2488.0, 1485.0),
            soleiras=[("h", (2114.0, 1548.5, 2213.6, 1560.0)), ("h", (2328.0, 1575.0, 2488.0, 1587.5)),
                      ("v", (2476.0, 1497.0, 2488.0, 1587.5))],
            folhas=[("h", 1554.25, 2114.0, 2213.6), ("h", 1581.25, 2328.0, 2484.5), ("v", 2482.0, 1497.0, 1583.75)])


def _soleira(img, s, o, eixo, r, molde):
    """A soleira r no grão da soleira da porta principal (o molde, 12 x 150 em pé): em pé, a cópia direta; deitada, o
    molde girado (o comprimento dele ao longo da soleira), em espelho para cobrir o comprimento todo."""
    jm, M = SC._reg(img, s, o, molde, folga=0)
    hm, wm = M.shape[:2]
    jan, reg = SC._reg(img, s, o, r, folga=1)
    X, Y = _uv(jan, s, o)
    if eixo == "v":
        u = (X - r[0]) / (r[2] - r[0]) * (molde[2] - molde[0])
        t = Y - r[1]
    else:
        u = (Y - r[1]) / (r[3] - r[1]) * (molde[2] - molde[0])
        t = X - r[0]
    L = molde[3] - molde[1]
    t = L - np.abs(np.mod(t, 2 * L) - L)
    ci = np.clip(np.floor(u * s).astype(int), 0, wm - 1)
    li = np.clip(np.floor(t * s).astype(int), 0, hm - 1)
    novo = M[li, ci]
    a = V.cob([V.ret(*r)], jan, s, o)[..., None]
    return SC._por(img, jan, reg * (1 - a) + novo * a)


def soleiras_hall(img, s=1.0, o=(0.0, 0.0), q=HALL):
    perfil = _perfil(img, s, o)
    img = _copias(img, s, o, q["limpa"])
    img = SC._pinta(img, s, o, q["paredes"], PAREDE)
    for eixo, r in q["soleiras"]:
        img = _soleira(img, s, o, eixo, r, q["molde"])
    for eixo, c, t0, t1 in q["folhas"]:
        img = _vidro(img, s, o, perfil, eixo, c, t0, t1)
    return img


# ----------------------------------------------------------------------------------------------------------------------
ITENS = {"piscina_tom": (620.0, 880.0, 1170.0, 1310.0),
         "bancada_gourmet": (1060.0, 570.0, 1380.0, 680.0),
         "jardim_contorno": (1840.0, 1020.0, 2260.0, 1150.0),
         "portas_escritorio": (2240.0, 960.0, 2340.0, 1150.0),
         "piso_escritorio": (2280.0, 900.0, 2480.0, 1000.0),
         "canto_escritorio": (2060.0, 1090.0, 2500.0, 1280.0),
         "cortina_escritorio": (2400.0, 890.0, 2510.0, 1220.0),
         "folhas_living": (1690.0, 1520.0, 2120.0, 1580.0),
         "degraus": (430.0, 960.0, 820.0, 1550.0),
         "parede_garagem": (2980.0, 600.0, 3080.0, 940.0),
         "paredes_lavabo": (2440.0, 880.0, 2680.0, 1350.0),
         "soleiras_hall": (1690.0, 1320.0, 2530.0, 1620.0)}
ORDEM = ["piscina_tom", "bancada_gourmet", "jardim_contorno", "portas_escritorio", "piso_escritorio",
         "canto_escritorio", "cortina_escritorio", "folhas_living", "degraus", "parede_garagem", "paredes_lavabo",
         "soleiras_hall"]


def item(img, nome, s=1.0, origem=(0.0, 0.0)):
    return np.clip(np.round(globals()[nome](img, s, origem)), 0, 255).astype(np.uint8)


main = None


def _main(so=None):
    c, pav = PLANTA.split("_")
    nomes = [n for n in ORDEM if not so or n in so]
    base = cv2.imread(os.environ.get("BASE", str(EP.PROJ / EP.PLANTAS[PLANTA][0])))
    for f in ([] if os.environ.get("SO_12K") else EP.PLANTAS[PLANTA]):
        im = cv2.imread(str(EP.PROJ / f))
        for nome in nomes:
            im = item(im, nome)
        cv2.imwrite(str(EP.PROJ / f), im)
        novo = im
    if not os.environ.get("SO_12K"):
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


main = _main

if __name__ == "__main__":
    main(sys.argv[1:] or None)
