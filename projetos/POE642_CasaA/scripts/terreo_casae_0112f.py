"""Casa E Térreo, 02/12 (3): pedidos do 12K B depois de 0112e.

- **lavadoras_piso** ("corrija o entorno da máquina com o piso correto"): em volta das lavadoras grafite de 0112e
  ficou o retângulo cinza claro das máquinas antigas: a faixa entre as máquinas e a janela, a faixa da esquerda junto à
  bancada e o vão entre as duas. O retângulo inteiro (2067,3 a 2162 x 563,8 a 617; a bancada e a janela ficam) vira
  o piso marrom da área de serviço limpo, o de logo abaixo do rótulo ÁREA DE SERVIÇO (y 672 a 698; entre as máquinas e
  o rótulo fica a sombra delas): a metade de cima de 108 unidades abaixo, a de baixo de 81,5, com a emenda sob as
  máquinas. Vai até y 617, para levar junto a sombra das máquinas antigas. As lavadoras (as mesmas de
  0112e, `02-terreo/area-de-servico/lavadora-frontal-moderna.png`) voltam por cima, com a sombra delas no piso novo.
- **banquetas_emenda** ("corrija o piso aqui", o Bege embaixo das 5 banquetas da bancada gourmet): o remendo do piso
  de quando as banquetas foram refeitas terminava num fio mais escuro de ~1 unidade em y ≈ 800, de fora a fora da
  bancada (o tom acima e abaixo é o mesmo). A faixa de 798,4 a 801,6 recebe o Bege de 4 unidades abaixo, com a emenda
  suave em cima e embaixo.
- **bancada_gourmet** ("corrija a bancada aqui"): a ponta esquerda da bancada de granito marrom, entre a parede em L e
  a grelha da churrasqueira (1093,7 a 1110,7), tinha duas faixas esticadas e repetidas. Ela recebe o granito limpo
  entre a grelha e a cuba (75 unidades à direita, nas mesmas linhas: as bordas de cima e de baixo seguem).
- **garagem_borda** ("repita o efeito de baixo da garagem na parte de cima. E remova essa linha preta na vertical do
  piso"): o fio grafite da borda de baixo (o da linha do PDF em 909,7, entre o piso e a pedra portuguesa: 2,2
  unidades, a cor medida nele em cada imagem) agora também na borda de cima, na linha do limite do PDF (305,4, de
  1150,3 a 3037,1), entre a grama e o piso. A linha preta vertical na borda da direita (x 3037, de 486 a 641, junto
  à grama, ao lado das luminárias de piso) sai: o piso marrom até a grama.
- **mesa_jantar_adorno** ("melhore a representação desse arranjo sobre a mesa. na verdade, coloque outro adorno
  aqui"): o arranjo de folhagem borrado no meio da mesa de jantar sai (a nogueira de 46 unidades abaixo, ao longo do
  veio) e entra a tigela clara de cerâmica da biblioteca (a das mesas do tapete azul e da varanda), com 40 cm, no
  centro da mesa.
- **manchas_escritorio** ("remova essas manchas do piso, tanto no escritório quanto na área de circulação"): as
  manchinhas cinzas no travertino junto à parede da esquerda do escritório (duas na circulação, duas logo abaixo do
  armário) recebem o travertino das mesmas linhas, ao lado (os veios são horizontais).
- **brises_varanda** ("corrija o contorno desse brise na varanda"): as 4 lâminas diagonais do brise da varanda (a 45°,
  55,8 x 7,1 unidades) ficam no padrão das do deck (0112b). A 1ª tinha os pontinhos brancos na beira de cima e o
  corpo liso, a 2ª a ponta arredondada, a 4ª um vinco escuro no meio; todas tinham, embaixo e à esquerda, a face
  lateral clara e o halo cinza borrado. A franja de baixo (4,6 unidades além da face, das pontas) e a beira de cima
  (1,2 unidade) recebem o piso de logo além, na perpendicular; o corpo da 3ª (a de contorno limpo) vai nas outras
  três, no centro de cada uma.
- **x_servico** ("corrija esse tracejado conforme estamos fazendo nas demais casas", a área de serviço descoberta): os
  traços brancos de 16/11 (as 4 pontas do X, abertas longe do rótulo, e a linha de baixo) saem, com o piso de logo
  acima ou abaixo. No lugar, como na Casa C (a regra do X único), as mesmas linhas do PDF contínuas: o X do vazio de
  canto a canto (do canto sob o GÁS e do canto de cima à direita até a linha de projeção em 538) e a linha de projeção,
  tracejados finos (0,6 unidade, traços de 6 e vãos de 4, cheios nas pontas) em cinza claro (200), parando só na
  folha da porta e junto do rótulo ("prolongue os tracejados em X até o rótulo"): a 2 unidades de cada linha do texto
  (uma caixa por linha, com o acento e a cedilha, medida em cada imagem, e o vão entre as duas onde elas se
  sobrepõem).
- **x_hall** ("corrija o tracejado do hall no mesmo padrão"): o X do hall de 16/11 (cinza médio 112, grosso, aberto longe
  do rótulo) sai, com o travertino de logo ao lado (na horizontal, ao longo dos veios). Entram as mesmas linhas do PDF
  contínuas: o X do vazio de canto a canto (da parede de cima até o caixilho de baixo e o bloco escuro) e a linha de
  projeção da esquerda. O traço é o mesmo da área de serviço descoberta, no cinza claro dos tracejados no piso claro
  (172, o das outras plantas). As pontas vão até o rótulo (a 2 unidades de cada linha do texto) e as linhas param no
  aparador, no trilho de vidro e no vaso. Os restos dos traços velhos colados nas soleiras de baixo e da direita ("corrija
  e remova os tracejados que remanesceram, junto a soleira": a mancha cinza, o quadradinho e a ponta na quina) recebem
  o piso, ou a soleira, da mesma beira, ao longo dela.

Final, prancha e 12K A e B (pelo registro local).

  python3 terreo_casae_0112f.py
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
import terreo_casae_0112e as E                   # noqa: E402

PLANTA = "E_Terreo"
DZ = json.loads((EP.PROJ / "POE642_Book/checklist/dados/doze_k.json").read_text())[PLANTA]

PISO_LAV = dict(faixas=[((2067.3, 563.8, 2162.0, 590.5), (0.0, 108.0)),
                        ((2067.3, 590.0, 2162.0, 617.0), (0.0, 81.5))],
                pena=1.0)


def lavadoras_piso(img, s=1.0, o=(0.0, 0.0), q=PISO_LAV):
    (r1, d1), (r2, d2) = q["faixas"]
    # a de baixo primeiro, inteira; a de cima por cima dela, com a emenda suave só no lado de baixo (sob as máquinas)
    img = SC._copia(img, s, o, r2, d2)
    img = SC._copia(img, s, o, r1, d1, "b", q["pena"])
    return E.lavadoras(img, s, o)


BANQ = dict(r=(1162.0, 798.4, 1448.0, 801.6), d=(0.0, 4.0), pena=0.6)


def banquetas_emenda(img, s=1.0, o=(0.0, 0.0), q=BANQ):
    return SC._copia(img, s, o, q["r"], q["d"], "lrtb", q["pena"])


BANC_G = dict(r=(1093.7, 602.7, 1110.7, 646.3), d=(75.0, 0.0))


def bancada_gourmet(img, s=1.0, o=(0.0, 0.0), q=BANC_G):
    return SC._copia(img, s, o, q["r"], q["d"])


GAR = dict(cima=(1150.3, 3037.4, 305.4), amostra=(2550.0, 907.5, 2750.0, 912.5), meia=0.75, rampa=0.45,
           vertical=[((3036.3, 486.9, 3037.25, 640.6), (-2.5, 0.0)), ((3037.25, 486.9, 3038.0, 640.6), (2.5, 0.0))])


def garagem_borda(img, s=1.0, o=(0.0, 0.0), q=GAR):
    for r, d in q["vertical"]:
        img = SC._copia(img, s, o, r, d)
    # a cor do fio de baixo: a linha mais escura da faixa em volta dele (a mediana de cada linha)
    jan_a, reg_a = SC._reg(img, s, o, q["amostra"], folga=0)
    med = np.median(reg_a, axis=1)
    cor = med[int(np.argmin(med.mean(axis=1)))]
    x0, x1, yc = q["cima"]
    jan, reg = SC._reg(img, s, o, (x0, yc - 2.0, x1, yc + 2.0), folga=2)
    if reg.size == 0:
        return img
    import terreo_casae_0112b as TB
    U, W = TB._uv(jan, s, o)
    t = np.abs(W - yc)
    a = np.clip((q["meia"] + q["rampa"] - t) / q["rampa"], 0, 1)
    a *= np.clip((U - x0) * s + 0.5, 0, 1) * np.clip((x1 - U) * s + 0.5, 0, 1)
    reg = reg * (1 - a[..., None]) + np.float32(cor) * a[..., None]
    return SC._por(img, jan, reg)


MESA = dict(limpa=((1704.0, 1040.0, 1745.0, 1080.0), (0.0, 46.0)), pena=1.5,
            png="POE642_CasaA/biblioteca-objetos/02-terreo/sala-de-estar/adornos/tigela-clara-d.png",
            c=(1725.5, 1056.5), tam=(0.40, 0.406))


def mesa_jantar_adorno(img, s=1.0, o=(0.0, 0.0), q=MESA):
    import terreo_casae_0112b as TB
    r, d = q["limpa"]
    img = SC._copia(img, s, o, r, d, "lrtb", q["pena"])
    P = TB._png(q["png"])
    out = TB._pousa(img, P, q["c"][0], q["c"][1], q["tam"][0] * E.UM, q["tam"][1] * E.UM, 0.0, s, o, "baixa")
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


MANCHAS = [((2270.0, 944.5, 2282.8, 957.5), (-14.0, 0.0), "ltb"),
           ((2270.0, 962.0, 2282.8, 976.0), (-14.0, 0.0), "ltb"),
           ((2296.8, 945.8, 2318.0, 958.0), (24.0, 0.0), "rb"),
           ((2348.0, 945.8, 2370.0, 953.0), (24.0, 0.0), "lrb")]


def manchas_escritorio(img, s=1.0, o=(0.0, 0.0), q=MANCHAS):
    for r, d, lados in q:
        img = SC._copia(img, s, o, r, d, lados, 1.0)
    return img


# as lâminas do brise da varanda: o centro de cada uma (medido no 12K B), o comprimento ao longo de (1, 1)/√2 (de a0 a
# a1) e a meia largura ao longo de (1, -1)/√2; o molde é a 3ª (a de contorno limpo)
BRISES_V = dict(centros=[(1225.66, 1277.81), (1225.84, 1334.66), (1225.73, 1392.10), (1225.87, 1449.96)],
                molde=2, troca=(0, 1, 3), a=(-27.9, 27.9), k=3.55, margem=(0.1, 0.3),
                franja=4.6, desl=6.5, ponta=(2.0, 3.0), fora=1.2, desl_fora=2.6, pena=0.8)


def brises_varanda(img, s=1.0, o=(0.0, 0.0), q=BRISES_V):
    import terreo_casae_0112b as TB
    t = np.array([1.0, 1.0]) / np.sqrt(2)
    n = np.array([1.0, -1.0]) / np.sqrt(2)
    a0, a1 = q["a"]
    k, (m_b, m_c) = q["k"], q["margem"]
    F, D, pn = q["franja"], q["desl"], q["pena"]
    p0, p1 = q["ponta"]
    cm = np.array(q["centros"][q["molde"]])
    # a fonte: a região de todas as lâminas como estava antes (o molde e o piso de fora não mudam no caminho)
    cs = np.array(q["centros"])
    ext = max(a1 + p1, -a0 + p0) + k + F + D + 4.0
    jan_u, src = SC._reg(img, s, o, (cs[:, 0].min() - ext, cs[:, 1].min() - ext, cs[:, 0].max() + ext,
                                     cs[:, 1].max() + ext), folga=2)

    def dentro(v, lim, pena=None):                     # 1 com v < lim, a rampa de 1 px (ou `pena` unidades)
        return np.clip((lim - v) / (pena or 1.0 / s) + 0.5, 0, 1)

    for i, c in enumerate(q["centros"]):
        c = np.array(c)
        cantos = [c + A * t + K * n for A in (a0 - p0 - 1, a1 + p1 + 1) for K in (-k - F - 1, k + q["fora"] + 1)]
        r = (min(p[0] for p in cantos), min(p[1] for p in cantos), max(p[0] for p in cantos),
             max(p[1] for p in cantos))
        jan, reg = SC._reg(img, s, o, r, folga=2)
        X, Y = TB._uv(jan, s, o)
        A = (X - c[0]) * t[0] + (Y - c[1]) * t[1]
        K = (X - c[0]) * n[0] + (Y - c[1]) * n[1]

        def amostra(d):                                  # a imagem de antes em (X, Y) + d, com interpolação
            mx = ((X + d[0]) - o[0]) * s - 0.5 - jan_u[0]
            my = ((Y + d[1]) - o[1]) * s - 0.5 - jan_u[1]
            return cv2.remap(src, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR,
                             borderMode=cv2.BORDER_REFLECT)

        # 1. a franja de baixo e à esquerda (a face lateral clara e o halo cinza): o piso de logo além, na perpendicular
        fr = dentro(-K, k + F, pn) * dentro(np.maximum(a0 - p0 - A, A - a1 - p1), 0.0, pn) * (K < 0)
        out = reg * (1 - fr[..., None]) + amostra(-n * D) * fr[..., None]
        # 2. a beira de cima e à direita (os pontinhos brancos da 1ª): o piso de logo além
        fo = dentro(K, k + q["fora"], pn) * dentro(np.maximum(a0 - A, A - a1), 0.0, pn) * (K > 0)
        out = out * (1 - fo[..., None]) + amostra(n * q["desl_fora"]) * fo[..., None]
        # 3. o corpo: o da própria lâmina ou o do molde, no centro dela
        corpo = (dentro(-K, k + m_b) * dentro(K, k + m_c) * dentro(np.maximum(a0 - A, A - a1), m_c))[..., None]
        fonte = amostra(cm - c) if i in q["troca"] else reg
        out = out * (1 - corpo) + fonte * corpo
        img = SC._por(img, jan, out)
    return img


# o X da área de serviço descoberta ("corrija esse tracejado conforme estamos fazendo nas demais casas"; a regra do X
# único da Casa C, `terreo_casac_2711i.x_servico`): os traços brancos de 16/11 (as 4 pontas do X, abertas longe do
# rótulo, e a linha de baixo) saem; no lugar, as mesmas linhas do PDF (o X do vazio, de canto a canto, e a linha de
# projeção em 538) contínuas, tracejadas finas em cinza claro, parando só em volta do rótulo e da folha da porta
SERV_X = dict(linhas=[((1955.5, 469.8), (2215.7, 538.0)), ((2215.7, 436.6), (1955.5, 538.0)),
                      ((1955.5, 538.0), (2215.7, 538.0))],
              velhas=[((1954.0, 468.0), (2217.0, 538.0)), ((2217.0, 435.0), (1954.0, 538.0)),
                      ((1954.0, 538.0), (2217.0, 538.0))],
              piso=(1955.6, 436.7, 2215.6, 553.4), fora=[(1950.0, 430.0, 2023.0, 469.7)],
              objetos=[(2208.8, 510.0, 2212.6, 556.0), (2029.3, 432.0, 2033.2, 480.0)],
              rotulo=(1990.0, 484.0, 2182.0, 524.0), texto=(1994.0, 487.0, 2178.0, 521.0),
              traco_claro=True, lim_traco=150.0, texto_claro=True, lim_texto=150.0,
              meia=1.8, perto=5.0, desl=((0.0, 4.0), (0.0, -4.0), (0.0, 6.0), (0.0, -6.0), (0.0, 8.0), (0.0, -8.0)),
              folga_rot=2.0, cor=(200.0, 200.0, 200.0), larg=0.6, traco=6.0, vao=4.0)


def _dist_linha(X, Y, p0, p1):
    """A distância ao segmento p0-p1 (os trechos dos traços velhos que existem, não a reta inteira)."""
    p0, p1 = np.float64(p0), np.float64(p1)
    Lt = np.hypot(*(p1 - p0))
    d = (p1 - p0) / Lt
    t = np.clip((X - p0[0]) * d[0] + (Y - p0[1]) * d[1], 0.0, Lt)
    return np.hypot(X - (p0[0] + t * d[0]), Y - (p0[1] + t * d[1]))


def x_servico(img, s=1.0, o=(0.0, 0.0), q=SERV_X):
    return _x_unico(img, s, o, q)


def _x_unico(img, s, o, q):
    """Um X só, de canto a canto, tracejado fino (a regra do X único): os traços velhos saem (claros no piso escuro ou
    escuros no piso claro, `traco_claro`), com o piso de logo ao lado; as linhas novas param só nos `objetos` e junto
    do rótulo (claro ou escuro, `texto_claro`), uma caixa por linha do texto."""
    import terreo_casae_0112b as TB
    x0, y0, x1, y1 = q["piso"]
    jan, reg = SC._reg(img, s, o, (x0 - 4, y0 - 4, x1 + 4, y1 + 4), folga=12)
    X0, Y0, X1, Y1 = jan
    Hh, W = reg.shape[:2]
    X, Y = TB._uv(jan, s, o)

    def dentro_r(Xa, Ya, r, f=0.0):
        return (Xa > r[0] - f) & (Xa < r[2] + f) & (Ya > r[1] - f) & (Ya < r[3] + f)

    def no_piso(Xa, Ya, m=0.0):
        ok = dentro_r(Xa, Ya, q["piso"], -m)
        for r in list(q["fora"]) + list(q["objetos"]):
            ok &= ~dentro_r(Xa, Ya, r, m)
        return ok

    def traco(La, Ca=None):
        m = La > q["lim_traco"] if q["traco_claro"] else La < q["lim_traco"]
        # `cinza_max` (madeira): o traço velho é cinza (R - B pequeno); a tábua clara do 12K não conta como traço
        if q.get("cinza_max") is not None and Ca is not None:
            m &= Ca < q["cinza_max"]
        return m

    def dist(Xa, Ya):
        return np.min([_dist_linha(Xa, Ya, a, b) for a, b in q["velhas"]], axis=0)

    # 0. as beiras junto às soleiras ("corrija e remova os tracejados que remanesceram, junto a soleira"): os restos
    #    dos traços velhos colados na soleira (mais escuros que o piso) recebem o piso da mesma beira, ao longo dela
    for r, (dx, dy), lim, *lo in q.get("bordas", ()):
        L0 = reg.mean(2)
        alvo = dentro_r(X, Y, r) & (L0 < lim)
        if lo:
            # `lo`: as peças pretas por cima (as lâminas do brise) ficam, com 2 unidades em volta
            e2 = max(1, int(round(2.0 * s)))
            alvo &= ~(cv2.dilate((L0 < lo[0]).astype(np.uint8), cv2.getStructuringElement(
                cv2.MORPH_ELLIPSE, (2 * e2 + 1,) * 2)) > 0)
        e_ = max(1, int(round(0.3 * s)))
        alvo = cv2.dilate(alvo.astype(np.uint8), np.ones((2 * e_ + 1,) * 2, np.uint8)) > 0
        alvo &= dentro_r(X, Y, r)
        ui = np.clip(np.arange(W)[None, :] + int(round(dx * s)), 0, W - 1)
        vi = np.clip(np.arange(Hh)[:, None] + int(round(dy * s)), 0, Hh - 1)
        f = reg[vi, ui]
        reg = reg.copy()
        reg[alvo] = f[alvo]
    # 1. os traços velhos: a faixa das linhas velhas e o que for claro perto delas, fora do rótulo; o piso de logo
    #    ao lado (o primeiro deslocamento que cai no piso, longe das linhas, do rótulo e dos objetos)
    L = reg.mean(2)
    C = reg[..., 2] - reg[..., 0]
    dm = dist(X, Y)
    sem_txt = (-1e9, -1e9, -1e9 + 1, -1e9 + 1)
    tex, rot = q.get("texto") or sem_txt, q.get("rotulo") or sem_txt
    # `texto` pode ser uma caixa ou uma lista delas (uma por linha do texto)
    texs = list(tex) if isinstance(tex[0], (tuple, list)) else [tex]
    tex = texs[0]
    livre = no_piso(X, Y)
    for tx in texs:
        livre &= ~dentro_r(X, Y, tx)
    # `texto_px`: o traço velho passa por dentro do rótulo; ficam só os pixels das letras (claros ou escuros além de
    # `texto_px`), não a caixa inteira
    letras = np.zeros((Hh, W), bool)
    if q.get("texto_px") is not None:
        lp = q["texto_px"]
        letras = dentro_r(X, Y, rot) & ((L > lp) if q["texto_claro"] else (L < lp))
        letras = cv2.dilate(letras.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        if q.get("cinza_max") is not None and q["texto_claro"] != q["traco_claro"]:
            letras &= ~traco(L, C)            # o cinza do traço velho colado na letra não é letra
        livre &= ~letras
    # as plantas (`verde`: o verde das folhas sobre a grama, G - R acima de `lim`, manchas de `area` unidades² ou
    # mais): ficam como estão (menos os traços cinza velhos por cima delas) e as linhas novas param a `folga` delas
    verde = np.zeros((Hh, W), bool)
    borda = verde
    if q.get("verde"):
        v = q["verde"]
        dgr = cv2.GaussianBlur((reg[..., 1] - reg[..., 2]).astype(np.float32), (0, 0), max(0.6, 0.7 * s))
        m = ((dgr > v.get("lim", 6.0)) & dentro_r(X, Y, q["piso"])).astype(np.uint8)
        _n, lab, st, _c = cv2.connectedComponentsWithStats(m, connectivity=8)
        grande = st[:, cv2.CC_STAT_AREA] >= v.get("area", 40.0) * s * s
        grande[0] = False
        verde = grande[lab]
        cinza = np.abs(reg[..., 1] - reg[..., 2]) < 10.0
        # a planta com a borda (o verde mais fraco ligado a ela) fica como está, menos os traços cinza velhos por
        # cima dela; o piso de logo ao lado só vem do mesmo lado dela (grama para grama, planta para planta), sem
        # colar pedaços de folha na grama
        _n2, lab2 = cv2.connectedComponents((dgr > v.get("lim", 6.0) * 0.4).astype(np.uint8), connectivity=8)
        ids = np.unique(lab2[verde])
        borda = np.isin(lab2, ids[ids > 0]) | verde
        livre &= ~(borda & ~(traco(L) & cinza) & (dm >= q["meia"] + 0.5))   # na faixa do traço velho: folha por folha
        e_ = max(1, int(round(v.get("folga", 1.0) * s)))
        verde = cv2.dilate(verde.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * e_ + 1,) * 2)) > 0
    if q.get("obj_auto"):
        # `obj_auto`: os móveis sobre o piso (escuros e com cor, ou saturados, em manchas grandes, com o miolo claro
        # preenchido): as linhas novas param rente a eles
        oa = q["obj_auto"]
        Sx = reg.max(2) - reg.min(2)
        # (o traço velho é cinza, de saturação baixa: não conta como móvel)
        m = (((L < oa.get("lim", 185.0)) & (Sx > oa.get("cinza", 18.0))) | (Sx > oa.get("sat", 60.0))).astype(np.uint8)
        _n, lab, st, _c = cv2.connectedComponentsWithStats(m, connectivity=8)
        grande = st[:, cv2.CC_STAT_AREA] >= oa.get("area", 60.0) * s * s
        grande[0] = False
        om = grande[lab].astype(np.uint8)
        e_ = max(1, int(round(oa.get("fecha", 1.5) * s)))
        om = cv2.morphologyEx(om, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * e_ + 1,) * 2))
        cs, _h = cv2.findContours(om, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        om = np.zeros_like(om)
        cv2.drawContours(om, cs, -1, 1, -1)                 # o miolo claro (as almofadas) dentro
        e_ = max(1, int(round(oa.get("folga", 1.0) * s)))
        om = cv2.dilate(om, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * e_ + 1,) * 2)) > 0
        verde = verde | om
        livre &= ~om
        if os.environ.get("DEBUG_OBJ"):
            cv2.imwrite(os.environ["DEBUG_OBJ"], om.astype(np.uint8) * 255)
    claro = traco(L, C) & (dm < q["perto"]) & livre
    e_ = max(1, int(round(0.4 * s)))
    claro = cv2.dilate(claro.astype(np.uint8), np.ones((2 * e_ + 1,) * 2, np.uint8)) > 0
    a = np.maximum(np.clip((q["meia"] + 0.5 - dm) / 0.5, 0, 1), claro.astype(np.float32)) * livre
    out = reg.copy()
    feito = np.zeros((Hh, W), bool)
    if q.get("inpaint"):
        # pisos com veio (mármore): a faixa do traço velho é preenchida a partir das beiras dela, continuando os veios
        m8 = ((a > 0.01) | ~no_piso(X, Y)).astype(np.uint8) * 255     # só o piso de fora da faixa ensina
        pr = cv2.inpaint(np.clip(reg, 0, 255).astype(np.uint8), m8, max(2, int(round(q.get("inpaint_r", 2.0) * s))),
                         cv2.INPAINT_TELEA).astype(np.float32)
        out = reg * (1 - a[..., None]) + pr * a[..., None]
    if q.get("mesmo_lado"):
        # `mesmo_lado` (tábuas): o piso de logo ao lado vem do mesmo lado da linha velha mais próxima (não atravessa
        # a linha e não traz a tábua do outro lado)
        def lado(Xa, Ya):
            S = []
            for (ax, ay), (bx, by) in q["velhas"]:
                n = max(np.hypot(bx - ax, by - ay), 1e-6)
                S.append(((Xa - ax) * (by - ay) - (Ya - ay) * (bx - ax)) / n)
            return np.stack(S)
        kk = np.argmin(np.stack([_dist_linha(X, Y, a, b) for a, b in q["velhas"]]), axis=0)[None]
        Sp = np.take_along_axis(lado(X, Y), kk, 0)[0]
    # com `mesmo_lado`, uma segunda passada sem a restrição para o que não achou piso do mesmo lado (junto ao rótulo)
    passos = [(True, d) for d in q["desl"]] + [(False, d) for d in q["desl"]] if q.get("mesmo_lado") else \
        [(False, d) for d in q["desl"]]
    # `melhor` (tábuas): entre as fontes válidas, a de tom mais perto do piso em volta da faixa (não a primeira da
    # lista), para não trazer a junta de uma tábua vizinha
    melhor = bool(q.get("melhor"))
    if melhor:
        sg = max(1.0, 1.5 * s)
        w_ = ((a < 0.01) & no_piso(X, Y)).astype(np.float32)
        ref = cv2.GaussianBlur(reg * w_[..., None], (0, 0), sg) / np.maximum(
            cv2.GaussianBlur(w_, (0, 0), sg), 1e-3)[..., None]
        regb = cv2.GaussianBlur(reg, (0, 0), max(0.5, 0.6 * s))
        custo = np.full((Hh, W), np.inf, np.float32)
        fase = True
    for lado_ok, (dx, dy) in (() if q.get("inpaint") else passos):
        Xs, Ys = X + dx, Y + dy
        ok = no_piso(Xs, Ys, 0.8) & (dist(Xs, Ys) > q["meia"] + 0.6) & ~dentro_r(Xs, Ys, rot, 0.5)
        if lado_ok:
            Ss = np.take_along_axis(lado(Xs, Ys), kk, 0)[0]
            ok &= (np.sign(Ss) == np.sign(Sp)) | (np.abs(Sp) < 0.3)
        ui = np.clip(np.arange(W)[None, :] + int(round(dx * s)), 0, W - 1)
        vi = np.clip(np.arange(Hh)[:, None] + int(round(dy * s)), 0, Hh - 1)
        if not q.get("fonte_livre"):          # (`fonte_livre`: o rejunte escuro da prainha pode ser fonte)
            ok &= ~traco(L[vi, ui], C[vi, ui])
        if q.get("verde"):
            ok &= borda[vi, ui] == borda
        f = reg[vi, ui]
        if melhor:
            if lado_ok != fase:                   # a 2ª passada só para o que a 1ª não resolveu
                feito |= custo < np.inf
                fase = lado_ok
            c_ = np.abs(regb[vi, ui] - ref).sum(2)
            usa = ok & ~feito & (a > 0) & (c_ < custo)
            custo[usa] = c_[usa]
            out[usa] = reg[usa] * (1 - a[usa, None]) + f[usa] * a[usa, None]
            continue
        usa = ok & ~feito & (a > 0)
        out[usa] = reg[usa] * (1 - a[usa, None]) + f[usa] * a[usa, None]
        feito |= usa
    if melhor:
        feito |= custo < np.inf
    if q.get("inpaint_rot") and q.get("texto_px") is None:
        letras = np.zeros((Hh, W), bool)
        for tx in texs:
            letras |= dentro_r(X, Y, tx, 0.5)
    if q.get("texto_px") is not None or q.get("inpaint_rot"):
        # dentro do rótulo o piso de logo ao lado é rótulo também: a faixa que sobrou é preenchida pela grama em volta,
        # sem as letras ensinarem
        resto = (a > 0.01) & ~feito & dentro_r(X, Y, rot, 2.0) & livre
        if resto.any():
            m8 = (resto | letras | ~no_piso(X, Y)).astype(np.uint8) * 255
            pr = cv2.inpaint(np.clip(out, 0, 255).astype(np.uint8), m8, max(2, int(round(2.0 * s))),
                             cv2.INPAINT_TELEA).astype(np.float32)
            out[resto] = reg[resto] * (1 - a[resto, None]) + pr[resto] * a[resto, None]
    # 2. o rótulo de cada imagem (Inter na final e no A, Kalam no B): os px claros dentro da caixa dele, linha a linha
    #    ("prolongue os tracejados em X até o rótulo"): uma caixa para cada linha do texto e o vão entre as duas onde
    #    elas se sobrepõem; os traços chegam até `folga_rot` de cada caixa
    Lo = out.mean(2)
    t = ((Lo > q["lim_texto"]) if q["texto_claro"] else (Lo < q["lim_texto"])) & dentro_r(X, Y, rot)
    caixas = []
    if t.any():
        lin = np.where(t.any(axis=1))[0]
        cortes = np.where(np.diff(Y[lin, 0]) > 1.0)[0]
        todos = sorted(np.split(lin, cortes + 1), key=lambda g: -t[g].sum())
        # as linhas do texto (`linhas_rot`, 2 por padrão; 3 em "A. SERVIÇO / DESCOBERTA / A: 11,7 m²")
        nl = q.get("linhas_rot", 2)
        grupos = sorted(todos[:nl], key=lambda g: g[0])
        # os pedacinhos soltos (o acento, a cedilha) vão com a linha a menos de 2,5 unidades deles; o resto é ignorado
        for g in todos[nl:]:
            dy = [min(abs(Y[g[0], 0] - Y[h[-1], 0]), abs(Y[h[0], 0] - Y[g[-1], 0])) for h in grupos]
            k = int(np.argmin(dy))
            if dy[k] <= 2.5:
                grupos[k] = np.sort(np.concatenate([grupos[k], g]))
        for g in grupos:
            tg = np.zeros_like(t)
            tg[g] = t[g]
            caixas.append((X[tg].min(), Y[tg].min(), X[tg].max(), Y[tg].max()))
        # o vão entre duas linhas seguidas, onde elas se sobrepõem
        for (a0, b0, c0, d0), (a1, b1, c1, d1) in list(zip(caixas[:-1], caixas[1:])):
            caixas.append((max(a0, a1), d0, min(c0, c1), b1))
    if not caixas:
        caixas = list(texs)
    F = q["folga_rot"]
    drot = np.min([np.maximum(np.maximum(c[0] - X, X - c[2]), np.maximum(c[1] - Y, Y - c[3])) for c in caixas],
                  axis=0)
    # 3. o X e a linha de baixo, tracejados finos: cada linha com um número inteiro de traços, cheios nas duas pontas
    ss = 8
    can = np.zeros((Hh * ss, W * ss), np.uint8)
    esp = max(1, int(round(q["larg"] * s * ss)))
    for p0, p1 in q["linhas"]:
        p0, p1 = np.float64(p0), np.float64(p1)
        Lt = float(np.hypot(*(p1 - p0)))
        n = max(1, int(round((Lt + q["vao"]) / (q["traco"] + q["vao"]))))
        if q.get("n_impar") and n % 2 == 0:
            # o X dos shafts: um traço no meio, cheio no cruzamento
            n += 1 if (Lt + q["vao"]) / (q["traco"] + q["vao"]) >= n else -1
        k = Lt / (n * q["traco"] + (n - 1) * q["vao"])
        tr, va = q["traco"] * k, q["vao"] * k
        d = (p1 - p0) / Lt
        for i in range(n):
            a0 = p0 + d * i * (tr + va)
            a1 = a0 + d * tr
            u0 = (int(round(((a0[0] - o[0]) * s - X0) * ss)), int(round(((a0[1] - o[1]) * s - Y0) * ss)))
            u1 = (int(round(((a1[0] - o[0]) * s - X0) * ss)), int(round(((a1[1] - o[1]) * s - Y0) * ss)))
            cv2.line(can, u0, u1, 255, esp, cv2.LINE_8)
    al = cv2.resize(can.astype(np.float32) / 255.0, (W, Hh), interpolation=cv2.INTER_AREA)
    al *= np.clip((drot - F) * s + 0.5, 0, 1)
    al *= (no_piso(X, Y, 0.0) & ~verde).astype(np.float32)
    out = out * (1 - al[..., None]) + np.float32(q["cor"]) * al[..., None]
    return SC._por(img, jan, out)


# o X do hall ("corrija o tracejado do hall no mesmo padrão"): o X de 16/11 em cinza médio (112), grosso, aberto longe do
# rótulo, sai; entram as mesmas linhas do PDF (o X do vazio, de canto a canto, e a linha de projeção da esquerda)
# contínuas, tracejadas finas no cinza claro dos tracejados no piso claro (172, `pedidos_1pav_casae_1811`), até o
# rótulo; param no aparador, no trilho de vidro, no vaso e no bloco escuro de baixo
HALL_X = dict(SERV_X, linhas=[((2226.5, 1329.6), (2475.6, 1574.6)), ((2475.6, 1329.6), (2226.5, 1548.4)),
                              ((2226.5, 1329.6), (2226.5, 1548.4))],
              velhas=[((2227.0, 1328.0), (2476.0, 1576.0)), ((2476.0, 1328.0), (2227.0, 1549.0)),
                      ((2226.5, 1328.0), (2226.5, 1549.0))],
              piso=(2214.0, 1329.6, 2475.6, 1574.6), fora=[(2205.0, 1548.4, 2325.6, 1600.0)],
              objetos=[(2270.0, 1326.0, 2422.0, 1359.0), (2359.5, 1366.3, 2495.0, 1373.7),
                       (2333.0, 1516.0, 2386.0, 1571.0)],
              rotulo=(2290.0, 1436.0, 2412.0, 1477.0), texto=(2295.0, 1439.0, 2408.0, 1474.0),
              traco_claro=False, lim_traco=175.0, texto_claro=False, lim_texto=130.0,
              desl=((4.0, 0.0), (-4.0, 0.0), (6.0, 0.0), (-6.0, 0.0), (8.0, 0.0), (-8.0, 0.0), (0.0, 4.0),
                    (0.0, -4.0), (6.0, -1.5), (-6.0, -1.5), (10.0, -1.5)),
              cor=(172.0, 172.0, 172.0),
              bordas=[((2390.0, 1571.0, 2475.75, 1574.95), (-14.0, 0.0), 192.0),
                      ((2471.5, 1384.0, 2475.75, 1574.95), (0.0, -8.0), 192.0),
                      ((2390.0, 1574.95, 2476.4, 1575.4), (-14.0, 0.0), 165.0),
                      ((2475.75, 1384.0, 2476.4, 1575.4), (0.0, -8.0), 165.0)])


def x_hall(img, s=1.0, o=(0.0, 0.0), q=HALL_X):
    return _x_unico(img, s, o, q)


ITENS = {"lavadoras_piso": (2060.0, 556.0, 2170.0, 645.0),
         "banquetas_emenda": (1150.0, 770.0, 1460.0, 812.0),
         "bancada_gourmet": (1078.0, 590.0, 1195.0, 655.0),
         "garagem_borda": (1140.0, 280.0, 3060.0, 660.0),
         "mesa_jantar_adorno": (1688.0, 960.0, 1765.0, 1155.0),
         "manchas_escritorio": (2240.0, 900.0, 2420.0, 1000.0),
         "brises_varanda": (1180.0, 1240.0, 1270.0, 1490.0),
         "x_servico": (1940.0, 425.0, 2230.0, 565.0),
         "x_hall": (2205.0, 1318.0, 2495.0, 1592.0)}
ORDEM = list(ITENS)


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
        for nome in nomes:
            sx, org, cc = DD._registro(base, cinza, DZ, ITENS[nome])
            im = item(im, nome, sx, org)
            print(f"   {op}: {nome} (registro {cc:.3f}, escala {sx:.3f})")
        Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).save(rel, quality=95, subsampling=0, dpi=dpi)
        del im, cinza


if __name__ == "__main__":
    main(sys.argv[1:] or None)
