"""Casa E Térreo, 02/12 (2): pedidos do 12K B (os recortes do usuário).

- **parede_living** ("corrija as pontas dessa parede, deixando os 90° corretos nas quinas"): a parede da esquerda do
  living, junto à área gourmet (1574,2 a 1592,8/1596,2 x 744 a 912,4), tinha a ponta de cima arredondada, com um friso
  claro e um dente escuro à direita, e a de baixo com um pé torto e claro. A parede vira o retângulo exato, na cor
  sólida dela; fora dele, o piso de cada lado (o marrom da área gourmet em cima, com o vidro que chega na face; o Bege
  Bahia e o travertino embaixo). O vidro e o trilho da cortina embaixo começam na face de baixo.
- **pilares** ("corrija esse círculo e revise os demais"): os 4 pilares redondos (2 no deck, 2 na varanda/living)
  tinham o contorno torto (um quase quadrado, junto ao tapete azul) e halos claros. O piso em volta é refeito (o mesmo
  piso logo ao lado, num disco com a emenda suave, sem tocar no tapete) e o pilar volta como um círculo exato de 23
  unidades (o PDF dá 23,9), na cor dele, no centro de antes.
- **bancada_servico** ("corrija a bancada, removendo essas manchas abaixo das cubas"): a faixa marrom com pontinhos
  brancos logo abaixo das cubas (603,9 a 605,8) vira a pedra da bancada (o tom das linhas limpas de logo abaixo, coluna
  a coluna).
- **escada_desce** ("aplique a mesma divisão da escada que sobe para a escada que desce. eu me refiro a forma, não ao
  lugar"): a divisão da escada que sobe (medida no 12K B) é uma diagonal escura com a sombra para a direita, e os
  degraus antes dela clareados (a mistura de 46,5% com o bege claro (212, 231, 247), os espelhos fracos). A escada que
  desce tinha só um fio claro na diagonal dela (de 1258,2 x 410,5 a 1294,1 x 483); a mesma forma vai nela, no lugar
  dela.
- **prainha_rotulo** ("corrija o rótulo para não ter preenchimento em volta das letras"): em volta de PRAINHA / A:
  7,61 m², os ladrilhos estavam apagados (um fundo liso, mais claro). O fundo volta com os ladrilhos de 5 fiadas abaixo
  (o passo de 8,6 unidades, a grade casa) e as letras de cada imagem por cima (o alfa delas medido em cada uma).
- **adega** ("melhore a representação das garrafas da adega"): as garrafas eram borrões (as de cima em pé, as dos
  lados sem forma). Todas são redesenhadas deitadas, vistas de cima, na mesma escala (2,84 unidades de diâmetro, 15,4
  de comprimento): o fundo para a parede, o rótulo, o ombro, o gargalo e a cápsula para o lado de dentro da adega, com
  o brilho do vidro; vidros verde-escuro, âmbar e quase preto, cápsulas variadas. As 35 de cima (passo 3,685) e as 13
  fileiras de cada coluna, com as prateleiras de madeira.
- **geladeiras** ("substitua os refrigeradores pelos da biblioteca"): a geladeira inox G2 da biblioteca (a das Casas
  A a D), nos 2 módulos do PDF, a frente com os puxadores para a cozinha, com o contorno fino do corpo.
- **lavadoras** ("subsitua essas maquinas de lavar roupa por de outro modelo, mais moderna"): a lavadora de abertura
  frontal (gerada no Higgsfield, grafite com o painel de vidro preto e o visor de toque; a escolhida pelo usuário: "quero essa"), guardada na biblioteca da E
  (`02-terreo/area-de-servico/lavadora-frontal-moderna.png`), nos 2 vãos do PDF, o painel para o lado da área.
- **macbook** ("adicione um macbook sobre a mesa, com respectiva escala"): o notebook prateado aberto (gerado no
  Higgsfield, `02-terreo/escritorio/macbook-aberto.png`), 31 x 22 cm (o MacBook Pro de 14"), na frente da cadeira do
  escritório, o teclado para ela.

Final, prancha e 12K A e B (pelo registro local).

  python3 terreo_casae_0112e.py [itens]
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
import vetor_2511 as V                           # noqa: E402
import subsolo_casad_3011 as SC                  # noqa: E402
import terreo_casae_0112b as TB                  # noqa: E402

PLANTA = "E_Terreo"
DZ = json.loads((EP.PROJ / "POE642_Book/checklist/dados/doze_k.json").read_text())[PLANTA]
UM = 59.7059
BIB = "POE642_CasaE/biblioteca-objetos/02-terreo"


def _copias(img, s, o, lista):
    for c in lista:
        r, d = c[0], c[1]
        lados = c[2] if len(c) > 2 else ""
        pena = c[3] if len(c) > 3 else 0.5
        img = SC._copia(img, s, o, r, d, lados, pena)
    return img


def _pinta(img, s, o, rets, cor):
    caixa = (min(r[0] for r in rets), min(r[1] for r in rets), max(r[2] for r in rets), max(r[3] for r in rets))
    jan, reg = SC._reg(img, s, o, caixa, folga=2)
    if reg.size == 0:
        return img
    a = V.cob([V.ret(*r) for r in rets], jan, s, o)
    reg = reg * (1 - a[..., None]) + np.float32(cor) * a[..., None]
    return SC._por(img, jan, reg)


def _mediana(img, s, o, r):
    jan, reg = SC._reg(img, s, o, r, folga=0)
    return np.median(reg.reshape(-1, 3), axis=0)


# ----------------------------------------------------------------------------------------------------------------------
PAREDE_LIV = dict(
    rets=[(1574.2, 744.0, 1592.8, 821.8), (1574.2, 808.8, 1596.2, 912.4)],
    amostra=(1577.0, 830.0, 1590.0, 900.0),
    # fora do retângulo: o piso de logo ao lado (em cima o marrom com o vidro, que segue na vertical; à direita, acima
    # do armário, o marrom; embaixo o Bege Bahia/filete e o travertino)
    fora=[((1570.5, 737.5, 1599.0, 744.0), (0.0, -6.5)),
          ((1592.8, 744.0, 1599.0, 764.3), (6.5, 0.0)),
          ((1569.5, 904.0, 1574.2, 913.0), (0.0, -9.5)),
          ((1596.2, 904.0, 1598.2, 912.4), (0.0, -9.5)),
          ((1598.2, 904.0, 1601.0, 912.4), (4.5, 0.0))])


def parede_living(img, s=1.0, o=(0.0, 0.0), q=PAREDE_LIV):
    cor = _mediana(img, s, o, q["amostra"])
    img = _copias(img, s, o, q["fora"])
    return _pinta(img, s, o, q["rets"], cor)


# ----------------------------------------------------------------------------------------------------------------------
# os centros (o centroide do pilar de antes na final), a fonte do piso de cada um e o raio do disco refeito. O pilar
# junto ao tapete azul ("corrija a falha no tapete azul"; "o pilar não fica por cima do tapete"): a borda do tapete
# (o círculo de centro 1731,32 x 1418,0 e raio 117,83, ajustado na borda da final) tinha um corte reto e um entalhe
# branco onde o pilar de antes a invadia. A faixa da borda (5,5 unidades para dentro, a beira, a barra e o halo claro
# de fora) é refeita no arco de 138° a 154° pela própria borda limpa 15° acima, girada em torno do centro do tapete, e
# o pilar fica fora do tapete, com 1,5 unidade de folga (o centro 0,5 unidade para fora, na direção do raio).
TAPETE = dict(c=(1731.32, 1418.0), R=117.83, alvo_ang=(138.0, 154.0), giro=15.0, pena_ang=2.0, dentro=5.5, fora=2.8)
PILARES = dict(
    pecas=[dict(c=(999.3, 863.9), d=(42.0, 0.0), rr=17.0), dict(c=(1223.1, 863.9), d=(-42.0, 0.0), rr=17.0),
           dict(c=(1222.9, 1491.2), d=(42.0, 0.0), rr=19.0),
           dict(c=(1623.36, 1491.9), d=(0.0, 30.0), d_baixo=(0.0, 16.0), rr=14.5, tapete=TAPETE, jan=(1596.0, 1424.0, 1652.0, 1512.0))],
    d=23.0, cor=(16, 13, 12), pena=1.2)


def _tapete_borda(img, reg, jan, s, o, U, W, t):
    """A faixa da borda do tapete no arco `alvo_ang` refeita pela própria borda girada `giro` graus em torno do centro
    do tapete (a beira, a barra e o halo seguem o círculo); devolve a região e o peso da faixa."""
    cx, cy = t["c"]
    R = t["R"]
    rr = np.hypot(U - cx, W - cy)
    th = np.degrees(np.arctan2(W - cy, U - cx))
    g = np.radians(t["giro"])
    qx = cx + np.cos(g) * (U - cx) - np.sin(g) * (W - cy)
    qy = cy + np.sin(g) * (U - cx) + np.cos(g) * (W - cy)
    X0, Y0 = jan[0], jan[1]
    mx = ((qx - o[0]) * s - 0.5 - X0).astype(np.float32)
    my = ((qy - o[1]) * s - 0.5 - Y0).astype(np.float32)
    novo = cv2.remap(np.ascontiguousarray(reg, np.float32), mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    a0, a1 = t["alvo_ang"]
    p = t["pena_ang"]
    wa = np.clip(np.minimum(th - a0, a1 - th) / p + 0.5, 0, 1)
    wr = np.clip((rr - (R - t["dentro"])) / 1.0 + 0.5, 0, 1) * np.clip(((R + t["fora"]) - rr) / 1.0 + 0.5, 0, 1)
    w = (wa * wr).astype(np.float32)
    return reg * (1 - w[..., None]) + novo * w[..., None], w


def pilares(img, s=1.0, o=(0.0, 0.0), q=PILARES):
    for p in q["pecas"]:
        (cx, cy), d, rr = p["c"], p["d"], p["rr"]
        r = p.get("jan") or (cx - rr - 2, cy - rr - 2, cx + rr + 2, cy + rr + 2)
        jan, reg = SC._reg(img, s, o, r, folga=2)
        if reg.size == 0:
            continue
        U, W = TB._uv(jan, s, o)
        dist = np.hypot(U - cx, W - cy)
        fonte = SC._fonte(img, jan, s, d)
        if "d_baixo" in p:
            # a metade de baixo de outra fonte (a de cima, 30 unidades abaixo, chegaria à sombra da cortina)
            kb = np.clip((W - cy) / 1.5 + 0.5, 0, 1)[..., None]
            fonte = fonte * (1 - kb) + SC._fonte(img, jan, s, p["d_baixo"]) * kb
        a = np.clip((rr - dist) / q["pena"] + 0.5, 0, 1)
        if "tapete" in p:
            t = p["tapete"]
            reg, wt = _tapete_borda(img, reg, jan, s, o, U, W, t)
            # o piso de fora só além da faixa da borda
            rt = np.hypot(U - t["c"][0], W - t["c"][1])
            a = a * np.clip((rt - (t["R"] + t["fora"] - 0.5)) * s + 0.5, 0, 1)
        f8 = np.clip(reg, 0, 255).astype(np.uint8)
        hsv = cv2.cvtColor(f8, cv2.COLOR_BGR2HSV)
        azul = (hsv[..., 0] > 95) & (hsv[..., 0] < 130) & (hsv[..., 1] > 90)
        azul = cv2.dilate(azul.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        a = a * (~azul)
        reg = reg * (1 - a[..., None]) + fonte * a[..., None]
        # o pilar: o círculo exato (a cobertura pela distância ao centro, 1 px de borda)
        c = np.clip((q["d"] / 2 - dist) * s + 0.5, 0, 1)
        reg = reg * (1 - c[..., None]) + np.float32(q["cor"]) * c[..., None]
        img = SC._por(img, jan, reg)
    return img


# ----------------------------------------------------------------------------------------------------------------------
BANC = dict(r=(1974.6, 603.85, 2050.8, 605.8), limpo=(605.95, 607.0))


def bancada_servico(img, s=1.0, o=(0.0, 0.0), q=BANC):
    x0, y0, x1, y1 = q["r"]
    jan, reg = SC._reg(img, s, o, (x0, y0, x1, q["limpo"][1]), folga=2)
    if reg.size == 0:
        return img
    U, W = TB._uv(jan, s, o)
    ys = W[:, 0]
    lin = (ys >= q["limpo"][0]) & (ys <= q["limpo"][1])
    if not lin.any():
        lin = np.abs(ys - (q["limpo"][0] + q["limpo"][1]) / 2) == np.abs(ys - (q["limpo"][0] + q["limpo"][1]) / 2).min()
    col = np.median(reg[lin], axis=0)                       # o tom de cada coluna
    col = cv2.GaussianBlur(col[None], (0, 0), max(0.6, 0.8 * s))[0] if col.shape[0] > 3 else col
    a = V.cob([V.ret(x0, y0, x1, y1)], jan, s, o)
    reg = reg * (1 - a[..., None]) + col[None] * a[..., None]
    return SC._por(img, jan, reg)


# ----------------------------------------------------------------------------------------------------------------------
# A divisão: a reta x = x0 + k (y - y_top) (a da escada que desce, como está nela), dentro da escada (r). À esquerda,
# a mistura `alfa` com o bege claro `w`; na reta, o fio escuro e a sombra para a direita (f(t), t em unidades à
# direita da reta), medidos na escada que sobe do 12K B.
ESCADA = dict(r=(1148.8, 410.6, 1440.0, 482.8), x_top=1258.2, y_top=410.5, k=0.4955, busca=3.0,
              alfa=0.465, w=(212.0, 231.0, 247.0),
              f=[(-1.25, 1.0), (-0.85, 0.80), (0.3, 0.80), (1.0, 0.87), (2.0, 0.915), (3.0, 0.945), (4.0, 0.97),
                 (5.0, 0.99), (6.0, 1.0)])


def _reta_escada(reg, U, W, q):
    """A reta clara de agora (a divisão fraca), achada na imagem: o máximo de luz por linha perto da reta do PDF."""
    L = reg.mean(axis=2)
    xs, ys = U[0], W[:, 0]
    pts = []
    for j, y in enumerate(ys):
        if y < q["r"][1] + 2 or y > q["r"][3] - 2:
            continue
        xn = q["x_top"] + q["k"] * (y - q["y_top"])
        m = np.abs(xs - xn) < q["busca"]
        if m.sum() < 3:
            continue
        lin = cv2.GaussianBlur(L[j][m][None], (0, 0), 1.0)[0] if m.sum() > 5 else L[j][m]
        pts.append((y, xs[m][int(np.argmax(lin))]))
    if len(pts) < 10:
        return q["x_top"], q["k"]
    p = np.array(pts)
    kk, b = np.polyfit(p[:, 0], p[:, 1], 1)
    res = p[:, 1] - (kk * p[:, 0] + b)
    ok = np.abs(res) < 1.0
    if ok.sum() > 10:
        kk, b = np.polyfit(p[ok, 0], p[ok, 1], 1)
    if abs(kk - q["k"]) > 0.08:
        return q["x_top"], q["k"]
    return kk * q["y_top"] + b, kk


def escada_desce(img, s=1.0, o=(0.0, 0.0), q=ESCADA):
    jan, reg = SC._reg(img, s, o, q["r"], folga=0)
    if reg.size == 0:
        return img
    U, W = TB._uv(jan, s, o)
    x_top, k = _reta_escada(reg, U, W, q)
    t = U - (x_top + k * (W - q["y_top"]))
    # a cobertura em x do px (para a borda nítida da mistura e do fio)
    tp = np.float32([p[0] for p in q["f"]])
    fp = np.float32([p[1] for p in q["f"]])
    f = np.interp(t, tp, fp).astype(np.float32)
    wl = np.clip((-0.55 - t) * s + 0.5, 0, 1).astype(np.float32)     # a parte antes da divisão
    a = q["alfa"] * wl
    novo = reg * (1 - a[..., None]) + np.float32(q["w"]) * a[..., None]
    novo = novo * f[..., None]
    m = V.cob([V.ret(*q["r"])], jan, s, o)
    reg = reg * (1 - m[..., None]) + novo * m[..., None]
    return SC._por(img, jan, reg)


# ----------------------------------------------------------------------------------------------------------------------
PRAINHA = dict(r=(1016.0, 992.0, 1096.0, 1038.0), d=(0.0, 43.0), pena=3.0, texto=(1024.0, 996.0, 1090.0, 1034.0),
               dif=45.0)


def prainha_rotulo(img, s=1.0, o=(0.0, 0.0), q=PRAINHA):
    jan, reg = SC._reg(img, s, o, q["r"], folga=2)
    if reg.size == 0:
        return img
    zona = V.cob([V.ret(*q["texto"])], jan, s, o) > 0.5
    a_l, cor = V.letras(reg, zona, dif=q["dif"], escala=s, area_min=0.3, folga=0.7)
    fonte = SC._fonte(img, jan, s, q["d"])
    U, W = TB._uv(jan, s, o)
    x0, y0, x1, y1 = q["r"]
    p = q["pena"]
    ax = np.clip(np.minimum(U - x0, x1 - U) / p, 0, 1)
    ay = np.clip(np.minimum(W - y0, y1 - W) / p, 0, 1)
    a = (ax * ay).astype(np.float32)
    fundo = reg * (1 - a[..., None]) + fonte * a[..., None]
    reg = fundo * (1 - a_l[..., None]) + cor[None, None] * a_l[..., None]
    return SC._por(img, jan, reg)


# ----------------------------------------------------------------------------------------------------------------------
# A adega: o desenho de cada garrafa deitada (o eixo ao longo de `dir`), vista de cima.
VIDROS = [(28, 38, 24), (18, 30, 46), (20, 22, 26), (30, 44, 30), (16, 26, 40)]       # verde, âmbar, preto (BGR)
CAPSULAS = [(40, 28, 118), (32, 30, 34), (70, 150, 196), (36, 24, 92), (200, 214, 222), (44, 34, 140),
            (26, 26, 30), (60, 120, 170)]
ROTULOS = [(168, 190, 206), (150, 172, 192), (184, 200, 212), (120, 150, 182), (140, 166, 188), None, None]
ADEGA = dict(
    topo=dict(xs=[2084.7 + 3.685 * i for i in range(35)], y_fundo=755.7, dir=(0.0, 1.0),
              fundo=(2082.4, 754.7, 2212.4, 771.9), divisoes=True),
    esq=dict(ys=[776.3 + 3.077 * (i + 0.5) for i in range(13)], x_fundo=2085.2, dir=(1.0, 0.0),
             fundo=(2084.0, 776.3, 2102.8, 816.3)),
    dir_=dict(ys=[776.3 + 3.077 * (i + 0.5) for i in range(13)], x_fundo=2213.2, dir=(-1.0, 0.0),
              fundo=(2194.8, 776.3, 2213.6, 816.3)),
    raio=1.42, comp=15.4, cela=(20, 26, 36), madeira=(42, 60, 84), passo_topo=3.685, passo_lado=3.077,
    divisao=0.42, semente=642)


def _garrafa(U, W, base, d, raio, comp, vidro, capsula, rotulo):
    """A cor (BGR) e o alfa de uma garrafa deitada: `base` o centro do fundo, `d` a direção (unitária) do fundo para o
    gargalo. Perfil: corpo até 0,60 do comprimento, ombro até 0,71, gargalo; cápsula nos 0,19 finais."""
    dx, dy = d
    a_ = (U - base[0]) * dx + (W - base[1]) * dy            # ao longo do eixo
    b_ = -(U - base[0]) * dy + (W - base[1]) * dx           # através
    u = a_ / comp
    rn = 0.34 * raio
    r = np.where(u < 0.60, raio, np.where(u < 0.71, rn + (raio - rn) * 0.5 * (1 + np.cos(np.pi * (u - 0.60) / 0.11)),
                                          rn * 1.05))
    r = np.where(u > 0.965, rn * 1.18, r)                   # o lábio
    dentro = (u >= 0) & (u <= 1)
    al = np.clip((r - np.abs(b_)) * 6 + 0.5, 0, 1) * np.clip(np.minimum(a_, comp - a_) * 6 + 0.5, 0, 1) * dentro
    v = np.clip(b_ / np.maximum(r, 1e-3), -1, 1)
    som = 0.42 + 0.58 * np.sqrt(np.clip(1 - v * v, 0, 1))  # o cilindro
    brilho = np.exp(-((v + 0.38) / 0.16) ** 2)              # o brilho do vidro, fora do centro
    cor = np.float32(vidro)[None, None] * som[..., None] + 115.0 * brilho[..., None] * (u < 0.80)[..., None]
    if rotulo is not None:                                  # o rótulo (nem todas o mostram por cima)
        rot = (u > 0.16) & (u < 0.40)
        cor = np.where(rot[..., None], np.float32(rotulo)[None, None] * (0.55 + 0.45 * som)[..., None]
                       + 12.0 * brilho[..., None], cor)
    cap = u > 0.80
    cor = np.where(cap[..., None], np.float32(capsula)[None, None] * (0.55 + 0.5 * som)[..., None]
                   + 60.0 * brilho[..., None], cor)
    return np.clip(cor, 0, 255), al.astype(np.float32)


def _adega_parte(img, s, o, p, q, rng, eixo):
    jan, reg = SC._reg(img, s, o, p["fundo"], folga=2)
    if reg.size == 0:
        return img
    U, W = TB._uv(jan, s, o)
    m = V.cob([V.ret(*p["fundo"])], jan, s, o)
    x0, y0, x1, y1 = p["fundo"]
    # o fundo das celas (madeira escura na sombra), com a luz caindo do lado de dentro
    if eixo == "v":
        g = np.clip((W - y0) / (y1 - y0), 0, 1)
    else:
        g = np.clip((U - x0) / (x1 - x0), 0, 1) if p["dir"][0] > 0 else np.clip((x1 - U) / (x1 - x0), 0, 1)
    fundo = np.float32(q["cela"])[None, None] * (0.8 + 0.45 * g)[..., None]
    novo = fundo.copy()
    # as divisórias (em cima, as ripas entre as garrafas; nos lados, as prateleiras)
    if eixo == "v":
        for i in range(len(p["xs"]) + 1):
            xd = p["xs"][0] - q["passo_topo"] / 2 + i * q["passo_topo"]
            a = np.clip((q["divisao"] / 2 - np.abs(U - xd)) * s + 0.5, 0, 1)
            novo = novo * (1 - a[..., None]) + np.float32(q["madeira"]) * a[..., None]
        bases = [((x, p["y_fundo"]), p["dir"]) for x in p["xs"]]
    else:
        for i in range(len(p["ys"]) + 1):
            yd = p["ys"][0] - q["passo_lado"] / 2 + i * q["passo_lado"]
            a = np.clip((q["divisao"] / 2 - np.abs(W - yd)) * s + 0.5, 0, 1)
            novo = novo * (1 - a[..., None]) + np.float32(q["madeira"]) * a[..., None]
        bases = [((p["x_fundo"], y), p["dir"]) for y in p["ys"]]
    for base, d in bases:
        vidro = VIDROS[rng.integers(len(VIDROS))]
        cap = CAPSULAS[rng.integers(len(CAPSULAS))]
        rot = ROTULOS[rng.integers(len(ROTULOS))]
        cor, al = _garrafa(U, W, base, d, q["raio"], q["comp"], vidro, cap, rot)
        # a sombra da garrafa na cela (para o lado de baixo/esquerda, curta)
        sh = cv2.GaussianBlur(al, (0, 0), max(0.5, 0.45 * s))
        sh = cv2.warpAffine(sh, np.float32([[1, 0, -0.25 * s], [0, 1, 0.3 * s]]), (sh.shape[1], sh.shape[0]))
        novo = novo * (1 - 0.45 * sh[..., None])
        novo = novo * (1 - al[..., None]) + cor * al[..., None]
    reg = reg * (1 - m[..., None]) + novo * m[..., None]
    return SC._por(img, jan, reg)


def adega(img, s=1.0, o=(0.0, 0.0), q=ADEGA):
    rng = np.random.default_rng(q["semente"])
    img = _adega_parte(img, s, o, q["topo"], q, rng, "v")
    img = _adega_parte(img, s, o, q["esq"], q, rng, "h")
    img = _adega_parte(img, s, o, q["dir_"], q, rng, "h")
    return img


# ----------------------------------------------------------------------------------------------------------------------
GEL = dict(png="POE642_CasaA/biblioteca-objetos/02-terreo/cozinha/geladeira-inox.png",
           rets=[(1688.58, 760.59, 1736.42, 808.33), (1740.03, 760.59, 1787.87, 808.33)],
           contorno=(78, 80, 84), larg=0.35)


def geladeiras(img, s=1.0, o=(0.0, 0.0), q=GEL):
    P = TB._png(q["png"])
    asp = P.shape[0] / P.shape[1]
    out = img
    for x0, y0, x1, y1 in q["rets"]:
        w = x1 - x0
        h = w * asp
        # o corpo no retângulo do PDF; os puxadores (embaixo no PNG) para a cozinha, em cima
        cy = y1 - h / 2
        out = TB._pousa(out, P, (x0 + x1) / 2, cy, w, h, 180.0, s, o, "movel")
        out = np.clip(np.round(out), 0, 255).astype(np.uint8)
        jan, reg = SC._reg(out, s, o, (x0, y0, x1, y1), folga=2)
        a = V.cob([V.ret(x0, y0, x1, y1)], jan, s, o)
        ad = V.cob([V.ret(x0 + q["larg"], y0 + q["larg"], x1 - q["larg"], y1 - q["larg"])], jan, s, o)
        k = np.clip(a - ad, 0, 1)
        reg = reg * (1 - k[..., None]) + np.float32(q["contorno"]) * k[..., None]
        out = SC._por(out, jan, reg)
    return out


LAV = dict(png=BIB + "/area-de-servico/lavadora-frontal-moderna.png",
           rets=[(2072.85, 566.12, 2114.71, 607.89), (2118.00, 566.12, 2159.85, 607.89)], folga=0.3)


def lavadoras(img, s=1.0, o=(0.0, 0.0), q=LAV):
    P = TB._png("POE642_CasaE/biblioteca-objetos/02-terreo/area-de-servico/lavadora-frontal-moderna.png")
    out = img
    for x0, y0, x1, y1 in q["rets"]:
        f = q["folga"]
        out = TB._pousa(out, P, (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0 + 2 * f, y1 - y0 + 2 * f, 180.0, s, o, "movel")
        out = np.clip(np.round(out), 0, 255).astype(np.uint8)
    return out


MAC = dict(png="POE642_CasaE/biblioteca-objetos/02-terreo/escritorio/macbook-aberto.png",
           c=(2385.0, 1006.5), w=0.3126 * UM, h=0.2212 * UM, ang=177.0)


def macbook(img, s=1.0, o=(0.0, 0.0), q=MAC):
    P = TB._png(q["png"])
    out = TB._pousa(img, P, q["c"][0], q["c"][1], q["w"], q["h"], q["ang"], s, o, "baixa")
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


# ----------------------------------------------------------------------------------------------------------------------
# O Bege Bahia igual ao das outras casas ("corrigir as manchas do bege bahia"; "o bege bahia deve ficar igual ao das
# outras casas"). O da E tinha ficado com as manchas a 35% (17/11): manchas largas e borradas (a baixa frequência
# inteira) e quase sem o grão da pedra; o das outras casas é o da D (o deck do Térreo da D no 12K). As amostras limpas
# do deck da D (guardadas em `02-terreo/bege-bahia/`) divididas pela luz larga delas (o desenho em torno de 1, por
# canal) e tecidas (image quilting) do tamanho do Bege do Térreo da E, na metade da escala do 12K da D (as casas têm a
# mesma escala, 59,7 unidades por metro). Em cada imagem, nos px do Bege (a máscara do piso da legenda 232, sem o
# mobiliário, `bege_terreo_casae_0112e.png`, e o tom de Bege em volta, sem as letras, as setas e a grama): as manchas
# largas da E saem (os px perto da luz larga, a média de 60 unidades no Bege, vão a ela; ficam as sombras, as quinas,
# os filetes, os degraus e as letras: o que se afasta mais de 7,5% da luz ou tem aresta perto) e o desenho da D é
# multiplicado por cima. O tom continua o da E (igual ao da D).
AQUI = Path(__file__).resolve().parent
BEGE = dict(amostras=[EP.PROJ / BIB / "bege-bahia" / f"bege-bahia-manchas-casa-d-terreo-12k-{k}.jpg" for k in "ab"],
            mascara=AQUI / "bege_terreo_casae_0112e.png",
            R=(236.0, 270.0, 3592.0, 2090.0), S12=3.833, s_amostra=0.5, luz_px=200.0, p=48, sobra=12,
            semente=20112, lado=360.0, margem=120.0, luz=60.0, plano=(0.035, 0.075), croma=(0.012, 0.024),
            lum=(0.55, 0.68, 1.10, 1.18), aresta=2.5, aresta_px=2.5, forca=1.0,
            sem_plano=[(455.0, 985.0, 790.0, 1527.0)])
_DESENHO = {}


def _mascara_bege(q=BEGE):
    if "M" not in _DESENHO:
        m = cv2.imread(str(q["mascara"]), cv2.IMREAD_GRAYSCALE) > 127
        m = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8))
        _DESENHO["M"] = m.astype(np.float32)
    return _DESENHO["M"]


def desenho_bege(q=BEGE):
    """O desenho das manchas (BGR, em torno de 1) na caixa R, a S12 * s_amostra px por unidade."""
    if "D" in _DESENHO:
        return _DESENHO["D"]
    cache = os.environ.get("BEGE_CACHE")
    if cache and os.path.exists(cache):
        D = np.load(cache).astype(np.float32)
        D /= D.reshape(-1, 3).mean(axis=0, dtype=np.float64).astype(np.float32)
        _DESENHO["D"] = D
        return D
    sys.path.insert(0, str(EP.PROJ / "_texturas"))
    from texturas import quilting
    fontes = []
    for f in q["amostras"]:
        am = cv2.imread(str(f)).astype(np.float32)
        am = cv2.resize(am, None, fx=q["s_amostra"], fy=q["s_amostra"], interpolation=cv2.INTER_AREA)
        luz = cv2.GaussianBlur(am, (0, 0), q["luz_px"] * q["s_amostra"])
        rat = np.clip(am / np.maximum(luz, 1.0), 0.6, 1.3)
        fontes += [np.ascontiguousarray(v) for v in (rat, rat[:, ::-1], rat[::-1, :], rat[::-1, ::-1])]
    k = q["S12"] * q["s_amostra"]
    R = q["R"]
    alto, largo = int(np.ceil((R[3] - R[1]) * k)) + 2, int(np.ceil((R[2] - R[0]) * k)) + 2
    D = quilting(fontes, alto, largo, p=q["p"], sobra=q["sobra"], rng=np.random.default_rng(q["semente"]))
    D = D[:alto, :largo].astype(np.float32)
    D /= D.reshape(-1, 3).mean(axis=0, dtype=np.float64).astype(np.float32)     # a média em float64 (22 M px)
    if cache:
        np.save(cache, D.astype(np.float16))
    _DESENHO["D"] = D
    return D


def _desenho_na(jan, s, o, q=BEGE):
    D = desenho_bege(q)
    k = q["S12"] * q["s_amostra"]
    R = q["R"]
    xs, ys = V.coords(jan, s, o)
    if s < 0.8 * k:                                         # a final: o desenho reduzido por área (só o trecho)
        x0 = max(int((xs[0] - R[0]) * k) - 4, 0)
        x1 = min(int((xs[-1] - R[0]) * k) + 5, D.shape[1])
        y0 = max(int((ys[0] - R[1]) * k) - 4, 0)
        y1 = min(int((ys[-1] - R[1]) * k) + 5, D.shape[0])
        f = s / k
        Dp = cv2.resize(D[y0:y1, x0:x1], (max(1, int(round((x1 - x0) * f))), max(1, int(round((y1 - y0) * f)))),
                        interpolation=cv2.INTER_AREA)
        mx = ((xs - R[0]) * k - x0) * (Dp.shape[1] / (x1 - x0)) - 0.5
        my = ((ys - R[1]) * k - y0) * (Dp.shape[0] / (y1 - y0)) - 0.5
        D = Dp
    else:
        mx = (xs - R[0]) * k - 0.5
        my = (ys - R[1]) * k - 0.5
    MX, MY = np.meshgrid(mx.astype(np.float32), my.astype(np.float32))
    return cv2.remap(D, MX, MY, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def _bege_bloco(img, s, o, r, q=BEGE):
    x0, y0, x1, y1 = r
    m = q["margem"]
    jan, reg = SC._reg(img, s, o, (x0 - m, y0 - m, x1 + m, y1 + m), folga=0)
    if reg.size == 0:
        return img
    xs, ys = V.coords(jan, s, o)
    MX, MY = np.meshgrid((xs - 0.5).astype(np.float32), (ys - 0.5).astype(np.float32))
    grosso = cv2.remap(_mascara_bege(q), MX, MY, cv2.INTER_LINEAR, borderValue=0)
    if grosso.max() < 0.5:
        return img
    soma = reg.sum(axis=2) + 1e-3
    cr, cg = reg[..., 2] / soma, reg[..., 1] / soma
    sel = grosso > 0.99
    if sel.sum() < 50:
        return img
    r0, g0 = np.median(cr[sel]), np.median(cg[sel])
    dc = np.hypot(cr - r0, cg - g0)
    wc = np.clip((q["croma"][1] - dc) / (q["croma"][1] - q["croma"][0]), 0, 1)
    L = reg.mean(axis=2)
    # a luz larga (a média normalizada nos px do Bege), na resolução da final
    w0 = (grosso * wc).astype(np.float32)
    tam = (max(1, int(round(reg.shape[1] / s))), max(1, int(round(reg.shape[0] / s))))
    Ls = cv2.resize(L * w0, tam, interpolation=cv2.INTER_AREA)
    ws = cv2.resize(w0, tam, interpolation=cv2.INTER_AREA)
    sig = q["luz"]
    luz = cv2.GaussianBlur(Ls, (0, 0), sig) / np.maximum(cv2.GaussianBlur(ws, (0, 0), sig), 1e-3)
    # as arestas (filetes, quinas, degraus, letras, bordas do Bege), na escala da final
    Lf = cv2.resize(L, tam, interpolation=cv2.INTER_AREA)
    Lf = cv2.GaussianBlur(Lf, (0, 0), 0.7)
    gm = np.hypot(cv2.Sobel(Lf, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(Lf, cv2.CV_32F, 0, 1, ksize=3)) / 8.0
    ar = (gm > q["aresta"]).astype(np.uint8)
    rk = int(np.ceil(q["aresta_px"]))
    ar = cv2.dilate(ar, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * rk + 1, 2 * rk + 1))).astype(np.float32)
    ar = cv2.GaussianBlur(ar, (0, 0), 0.8)
    luz = cv2.resize(luz, (reg.shape[1], reg.shape[0]), interpolation=cv2.INTER_LINEAR)
    ar = np.clip(cv2.resize(ar, (reg.shape[1], reg.shape[0]), interpolation=cv2.INTER_LINEAR), 0, 1)
    razao = L / np.maximum(luz, 1.0)
    lo1, lo2, hi1, hi2 = q["lum"]
    wl = np.clip((razao - lo1) / (lo2 - lo1), 0, 1) * np.clip((hi2 - razao) / (hi2 - hi1), 0, 1)
    wb = (grosso * wc * wl).astype(np.float32)
    # achatar as manchas largas da E
    dev = np.abs(razao - 1)
    fw = np.clip((q["plano"][1] - dev) / (q["plano"][1] - q["plano"][0]), 0, 1) * (1 - ar)
    U, W = np.meshgrid(xs, ys)
    for a0, b0, a1, b1 in q["sem_plano"]:
        fw[(U >= a0) & (U < a1) & (W >= b0) & (W < b1)] = 0
    ganho = np.power(luz / np.maximum(L, 1.0), fw)
    base = reg * ganho[..., None]
    Dw = _desenho_na(jan, s, o, q)
    novo = base * (1 + q["forca"] * (Dw - 1))
    out = reg * (1 - wb[..., None]) + novo * wb[..., None]
    miolo = V.cob([V.ret(x0, y0, x1, y1)], jan, s, o)
    reg = reg * (1 - miolo[..., None]) + out * miolo[..., None]
    return SC._por(img, jan, reg)


def _blocos_bege(q=BEGE):
    m = cv2.imread(str(q["mascara"]), cv2.IMREAD_GRAYSCALE) > 127
    ys, xs = np.nonzero(m)
    x0, y0 = float(xs.min()) - 2, float(ys.min()) - 2
    x1, y1 = float(xs.max()) + 3, float(ys.max()) + 3
    L = q["lado"]
    out = {}
    nx, ny = int(np.ceil((x1 - x0) / L)), int(np.ceil((y1 - y0) / L))
    for j in range(ny):
        for i in range(nx):
            bx0, by0 = x0 + i * L, y0 + j * L
            bx1, by1 = min(bx0 + L, x1), min(by0 + L, y1)
            if m[int(by0):int(np.ceil(by1)), int(bx0):int(np.ceil(bx1))].any():
                out[f"bege_{j}{i:02d}"] = (bx0, by0, bx1, by1)
    return out


BLOCOS_BEGE = _blocos_bege()


def _bege_item(nome):
    def f(img, s=1.0, o=(0.0, 0.0)):
        return _bege_bloco(img, s, o, BLOCOS_BEGE[nome])
    f.__name__ = nome
    return f


for _n in BLOCOS_BEGE:
    globals()[_n] = _bege_item(_n)


# ----------------------------------------------------------------------------------------------------------------------
ITENS = {"parede_living": (1566.0, 735.0, 1602.0, 918.0),
         "pilares_deck": (975.0, 840.0, 1245.0, 888.0),
         "pilares_varanda": (1200.0, 1424.0, 1652.0, 1515.0),
         "bancada_servico": (1970.0, 598.0, 2055.0, 610.0),
         "escada_desce": (1146.0, 405.0, 1445.0, 488.0),
         "prainha_rotulo": (1010.0, 985.0, 1100.0, 1085.0),
         "adega": (2080.0, 750.0, 2216.0, 818.0),
         "geladeiras": (1680.0, 750.0, 1795.0, 815.0),
         "lavadoras": (2068.0, 560.0, 2164.0, 612.0),
         "macbook": (2335.0, 990.0, 2440.0, 1040.0)}
ITENS.update(BLOCOS_BEGE)
ORDEM = list(ITENS)


def pilares_deck(img, s=1.0, o=(0.0, 0.0)):
    return pilares(img, s, o, dict(PILARES, pecas=PILARES["pecas"][:2]))


def pilares_varanda(img, s=1.0, o=(0.0, 0.0)):
    return pilares(img, s, o, dict(PILARES, pecas=PILARES["pecas"][2:]))


def item(img, nome, s=1.0, origem=(0.0, 0.0)):
    return globals()[nome](img, s, origem)


def main(so=None):
    c, pav = PLANTA.split("_")
    nomes = [n for n in ORDEM if not so or n in so]
    base = cv2.imread(os.environ.get("BASE") or str(EP.PROJ / EP.PLANTAS[PLANTA][0]))
    if not os.environ.get("SO_12K"):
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
        regs = {nome: DD._registro(base, cinza, DZ, ITENS[nome]) for nome in nomes}
        # o Bege num registro só (o 12K é a final ampliada por igual): a mediana dos blocos bem registrados. Os blocos
        # quase sem desenho (grama e pisantes na ponta direita, a fileira de baixo) erram a escala em até 7%, e
        # registros diferentes por bloco cortariam o desenho nas emendas.
        boas = [r for n, r in regs.items() if n.startswith("bege_") and r[2] >= 0.99 and abs(r[0] / DZ["s"] - 1) < 0.003]
        if boas:
            sg = float(np.median([r[0] for r in boas]))
            og = (float(np.median([r[1][0] for r in boas])), float(np.median([r[1][1] for r in boas])))
        else:
            sg, og = DZ["s"], (DZ["x0"], DZ["y0"])
        print(f"   {op}: Bege em {len(boas)} blocos bem registrados: escala {sg:.4f}, origem ({og[0]:.2f}, {og[1]:.2f})")
        for nome in nomes:
            sx, org, cc = regs[nome]
            if nome.startswith("bege_"):
                sx, org = sg, og
            im = item(im, nome, sx, org)
            print(f"   {op}: {nome} (registro {cc:.3f}, escala {sx:.3f})")
        Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).save(rel, quality=95, subsampling=0, dpi=dpi)
        del im, cinza


if __name__ == "__main__":
    main(sys.argv[1:] or None)
