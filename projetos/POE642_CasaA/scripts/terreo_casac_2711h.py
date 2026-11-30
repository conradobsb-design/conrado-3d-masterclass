"""Casa C Térreo, 27/11 (8): o fundo dos rótulos da opção B e o halo das poltronas azuis e das cadeiras do jantar.

A conferência item a item dos pedidos no último 12K B achou:

- **Item 39 (rótulos da versão B, na Kalam)** e o R10 da conferência 086-127 ("rótulos padronizados e discretos"): o
  apagamento dos textos antigos deixou retângulos e emendas atrás dos rótulos. Cada fundo é refeito contínuo com o piso
  em volta, e as letras da Kalam ficam exatamente como estão (separadas do piso pelo alfa de claridade ou de escuridão
  contra o piso local e postas de volta por cima do piso novo: onde a letra é cheia o px é o mesmo de antes):
  - granito marrom (**rotulo_area_servico**, **rotulo_cozinha**, **rotulo_qto_servico**, **rotulo_descoberta**): o
    piso tecido por image quilting de um trecho limpo do mesmo cômodo, no tom do piso em volta (o ganho lento medido no
    anel de fora, que dentro tende ao do anel), com a emenda suave só nos lados abertos (nas bordas das peças, a ilha,
    o armário, a cama, a bancada, a emenda é reta). Na A. SERVIÇO DESCOBERTA os traços claros do X ficam como estão
    (saem pelo mesmo alfa das letras);
  - deck (**rotulo_deck**, **rotulo_desce**): as tábuas são fileiras horizontais (~12 u, juntas medidas no 12K);
    cada fileira do remendo, de junta a junta, recebe uma fileira inteira do deck limpo mais abaixo (em ordem trocada,
    para não repetir duas fileiras vizinhas), com as pontas novas (as juntas de topo, desenhadas como as do deck)
    desencontradas de fileira a fileira além da emenda antiga; os tracinhos escuros do texto antigo saem (a letra da
    Kalam é reconhecida pela espessura do traço), e as letras ficam;
  - jardins de inverno (**rotulo_jardins**): as manchas e os risquinhos brancos junto a JARDIM DE INVERNO e JARDIM DE
    INVERNO 2 viram grama (a grama do lado, deslocada); os traços do X e as letras ficam.
  Só na opção B (`SO_B`): a final, a prancha e o 12K A têm outras fontes nos rótulos.
- **Itens 59 e 60 (cadeiras do jantar e poltronas azuis do estar)**: em volta das peças havia um halo cinza-claro
  chapado com a borda em degrau (e traços cinza soltos: junto à poltrona de cima e à direita da cadeira da cabeceira).
  O halo (achado pela cor de cada piso e por uma faixa rente às peças; no jantar, os vãos entre as cadeiras junto à
  mesa inteiros) vira piso: cada linha do trecho recebe o piso limpo da própria linha espelhado a partir da beira (os
  estratos do travertino são horizontais: os veios seguem), com a passagem suave para o piso de fora. Nas poltronas, o
  travertino, a faixa de travertino entre a barra do tapete e o tapete, o tapete (o cinza que escurecia a beira dele) e
  a barra do tapete (pelo perfil dos trechos limpos) são refeitos onde o halo passava. Por cima, só uma sombra de
  contato curta e macia. As peças (com a base de nogueira e o contorno fino da mesa) ficam intactas; as mesinhas e os
  sofás em volta não são tocados. Final, prancha e 12K A e B.

  python3 terreo_casac_2711h.py [itens]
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

PLANTA = "C_Terreo"
DZ = json.loads((EP.PROJ / "POE642_Book/checklist/dados/doze_k.json").read_text())[PLANTA]


def _impar(n):
    return max(3, int(round(n)) | 1)


def _disco(r):
    r = max(1, int(round(r)))
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


# ----------------------------------------------------------------------------------------------------------------------
# As letras (claras no granito e na grama, escuras no deck): o alfa e o piso que estava embaixo delas
def _letras(reg, zona, s, clara, dif, area_min=0.5, folga=0.9, fino=0.0, traco=0.0):
    """O alfa (0..1) das letras da zona (bool) e o piso antigo estimado sob elas (inpaint): o px é
    piso * (1 - a) + letra * a; trocando o piso, out = px + (1 - a) * (novo - piso) deixa a letra cheia intacta."""
    g = reg.mean(2)
    # o piso de referência: um percentil alto (letra escura) ou baixo (letra clara) em 5 u, que a letra não puxa
    fundo0 = ndimage.percentile_filter(g, 25 if clara else 75, size=_impar(5.0 * s))
    nucleo = ((g - fundo0) if clara else (fundo0 - g)) > dif
    nucleo &= zona
    if traco:                                        # só o que tem a espessura do traço da Kalam (sem os fios velhos)
        nucleo = cv2.morphologyEx(nucleo.astype(np.uint8), cv2.MORPH_OPEN,
                                  cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (max(2, int(round(traco * s))),) * 2)) > 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(nucleo.astype(np.uint8), 8)
    ok = np.zeros(n, bool)
    ok[1:] = st[1:, cv2.CC_STAT_AREA] >= area_min * s * s
    if fino:                                         # os tracinhos finos e deitados (restos de linha) não são letra
        hh, ww = st[1:, cv2.CC_STAT_HEIGHT], st[1:, cv2.CC_STAT_WIDTH]
        ok[1:] &= ~((hh < fino * s) & (ww > 1.8 * hh))
    nucleo = ok[lab]
    if not nucleo.any():
        return np.zeros(g.shape, np.float32), reg.copy()
    m = cv2.dilate(nucleo.astype(np.uint8), _disco(folga * s)) > 0
    u8 = np.clip(np.round(reg), 0, 255).astype(np.uint8)
    piso = cv2.inpaint(u8, m.astype(np.uint8), max(3, int(round(2 * folga * s))), cv2.INPAINT_TELEA).astype(np.float32)
    piso = np.where(m[..., None], piso, reg)
    # o piso sob a beira das letras: o do inpaint, sem ficar abaixo (letra escura) ou acima (letra clara) do percentil
    # do piso em volta (um traço velho junto à letra puxava o inpaint e comia a beira da letra)
    kp = _impar(3.0 * s)
    perc = ndimage.percentile_filter(g, 25 if clara else 75, size=kp)
    Li = np.maximum(piso.mean(2), 1.0)
    Lp = np.minimum(Li, perc) if clara else np.maximum(Li, perc)
    piso = np.where(m[..., None], piso * (Lp / Li)[..., None], reg)
    Lt = float(np.percentile(g[nucleo], 92 if clara else 8))
    if clara:
        a = (g - Lp) / np.maximum(Lt - Lp, 1.0)
    else:
        a = (Lp - g) / np.maximum(Lp - Lt, 1.0)
    a = np.clip(a, 0, 1) * m
    return a.astype(np.float32), piso


def _compor(reg, w, a, novo, piso):
    """O piso novo no peso w, por baixo das letras (alfa a): a letra cheia fica o px de antes."""
    return reg + (w * (1 - a))[..., None] * (novo - piso)


# ----------------------------------------------------------------------------------------------------------------------
# Granito marrom: o piso tecido (image quilting) no tom do anel em volta
def _quilt_cru(img, s, o, fonte, H, W, semente=2711, p=11.0):
    sys.path.insert(0, str(EP.PROJ / "_texturas"))
    import texturas
    X0, Y0, X1, Y1 = V.janela(img, fonte, s, o, folga=0)
    Fo = img[Y0:Y1, X0:X1].astype(np.float32)
    lento = cv2.GaussianBlur(Fo, (0, 0), 14.0 * s)          # só o gradiente grande sai; as manchas ficam
    Fd = np.clip(Fo / np.maximum(lento, 1) * Fo.reshape(-1, 3).mean(0), 0, 255)
    pp = max(6, int(round(p * s)))
    fontes = [Fd, np.ascontiguousarray(Fd[:, ::-1]), np.ascontiguousarray(Fd[::-1]),
              np.ascontiguousarray(Fd[::-1, ::-1])]
    return texturas.quilting(fontes, H, W, p=pp, sobra=max(3, pp // 3),
                             rng=np.random.default_rng(semente))[:H, :W].astype(np.float32)


def _granito(img, s, o, q):
    """A zona (retângulo) refeita no granito: o quilting da `fonte`, o ganho do anel de fora (sig curto junto à beira,
    o do anel inteiro no meio), a emenda suave (`pena`) nos `lados` abertos; as letras claras ficam."""
    z = q["zona"]
    anel = q.get("anel", 8.0)
    jan = V.janela(img, (z[0] - anel, z[1] - anel, z[2] + anel, z[3] + anel), s, o, folga=2)
    X0, Y0, X1, Y1 = jan
    reg = img[Y0:Y1, X0:X1].astype(np.float32)
    H, W = reg.shape[:2]
    dentro = V.cob([V.ret(*z)], jan, s, o)
    w = G._pena(jan, s, o, z, q["lados"], q.get("pena", 3.0))
    if q.get("fora"):                                # peças e paredes em volta: fora do anel e do piso novo
        fora = V.cob([V.ret(*r) for r in q["fora"]], jan, s, o)
    else:
        fora = np.zeros((H, W), np.float32)
    a, piso = _letras(reg, dentro > 0.01, s, True, q.get("dif", 40.0))
    T = _quilt_cru(img, s, o, q["fonte"], H, W, semente=q.get("semente", 2711))
    # o anel: o piso de fora da zona (sem as peças, sem as letras, sem o que foge muito da cor do piso)
    med = np.median(reg[(dentro > 0.99) & (a < 0.01)], axis=0)
    perto = np.linalg.norm(reg - med[None, None], axis=2) < q.get("desvio", 45.0)
    ok = (dentro < 0.01) & (fora < 0.01) & perto
    sig = q.get("sig", 4.0) * s
    Tl = cv2.GaussianBlur(T, (0, 0), sig)
    num = cv2.GaussianBlur(np.where(ok[..., None], reg, 0), (0, 0), sig)
    den = cv2.GaussianBlur(ok.astype(np.float32), (0, 0), sig)[..., None]
    alvo = num / np.maximum(den, 1e-4)
    razao = alvo / np.maximum(Tl, 1.0)
    g_anel = np.median(razao[ok & (den[..., 0] > 0.3)], axis=0)
    c = 0.08
    ganho = (razao * den + g_anel[None, None] * c) / (den + c)
    novo = T * ganho
    w = w * (1 - fora)
    out = _compor(reg, w, a, novo, piso)
    img[Y0:Y1, X0:X1] = np.clip(np.round(out), 0, 255).astype(np.uint8)
    return img


# (zona, lados abertos, fonte do quilting, peças em volta)
AREA_SERVICO = dict(zona=(2506.0, 353.0, 2652.4, 416.0), lados="ltb", fonte=(2490.0, 268.0, 2600.0, 340.0),
                    fora=[(2652.4, 330.0, 2700.0, 440.0)])
COZINHA = dict(zona=(2331.8, 505.0, 2404.0, 549.0), lados="trb", fonte=(2340.0, 452.0, 2400.0, 500.0),
               fora=[(2300.0, 390.0, 2331.8, 560.0)])
QTO_SERVICO = dict(zona=(2509.9, 548.0, 2614.2, 603.8), lados="t", fonte=(2515.0, 503.0, 2600.0, 544.0),
                   fora=[(2480.0, 520.0, 2509.9, 620.0), (2614.2, 520.0, 2640.0, 620.0), (2480.0, 603.8, 2640.0, 620.0)])
DESCOBERTA = dict(zona=(2548.0, 149.0, 2640.0, 203.0), lados="ltrb", fonte=(2648.0, 135.0, 2700.0, 178.0))


def rotulo_area_servico(img, s=1.0, o=(0.0, 0.0), q=AREA_SERVICO):
    return _granito(img, s, o, q)


def rotulo_cozinha(img, s=1.0, o=(0.0, 0.0), q=COZINHA):
    return _granito(img, s, o, q)


def rotulo_qto_servico(img, s=1.0, o=(0.0, 0.0), q=QTO_SERVICO):
    return _granito(img, s, o, q)


def rotulo_descoberta(img, s=1.0, o=(0.0, 0.0), q=DESCOBERTA):
    return _granito(img, s, o, q)


# ----------------------------------------------------------------------------------------------------------------------
# Deck: cada fileira de tábuas do remendo recebe outra fileira inteira do deck (de junta a junta), com as pontas
# (as juntas de topo) desencontradas de fileira a fileira
JUNTA = dict(prof=0.14, sig=0.28)                # a junta de topo do deck (medida: ~0,75 u, 13% mais escura)


def _tabuas(img, s, o, q):
    """`tabuas`: [(y0, y1, ys0, ys1)], a fileira do remendo (entre as juntas y0 e y1) e a fileira que entra (ys0 a
    ys1, esticada de leve se a altura difere); de x0 a x1 (`x`), ou de um corte sorteado em `corte_l` / `corte_r` (a
    ponta da tábua nova, com a junta de topo desenhada); as letras escuras ficam (sem os tracinhos finos do texto
    antigo)."""
    x0, x1 = q["x"]
    cl_, cr_ = q.get("corte_l"), q.get("corte_r")
    xa = cl_[0] if cl_ else x0
    xb = cr_[1] if cr_ else x1
    ys = [v for t in q["tabuas"] for v in t]
    jan = V.janela(img, (xa - 1, min(ys) - 1, xb + 1 + max(q.get("hx", 0.0), 0.0), max(ys) + 1), s, o, folga=2)
    X0, Y0, X1, Y1 = jan
    reg = img[Y0:Y1, X0:X1].astype(np.float32)
    H, W = reg.shape[:2]
    xs, yc = V.coords(jan, s, o)
    rng = np.random.default_rng(q.get("semente", 2711))
    piso = reg.copy()
    zona = np.zeros((H, W), bool)
    for y0, y1, ys0, ys1 in q["tabuas"]:
        cl = float(rng.uniform(*cl_)) if cl_ else x0
        cr = float(rng.uniform(*cr_)) if cr_ else x1
        ysrc = ys0 + (yc - y0) * (ys1 - ys0) / (y1 - y0)
        my = np.repeat(((ysrc - o[1]) * s - 0.5 - Y0)[:, None], W, 1).astype(np.float32)
        mx = np.repeat((np.arange(W) + q.get("hx", 0.0) * s)[None], H, 0).astype(np.float32)
        F_ = cv2.remap(reg, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        jt = np.ones(W, np.float32)
        for c, sim in ((cl, cl_), (cr, cr_)):
            if sim:
                jt *= 1 - JUNTA["prof"] * np.exp(-0.5 * ((xs - c) / JUNTA["sig"]) ** 2)
        F_ = F_ * jt[None, :, None]
        a = V.cob([V.ret(cl, y0, cr, y1)], jan, s, o)
        piso = piso * (1 - a[..., None]) + F_ * a[..., None]
        zona |= a > 0.01
    a, velho = _letras(reg, zona, s, False, q.get("dif", 55.0), area_min=0.6, folga=0.55, fino=1.1, traco=0.75)
    out = _compor(reg, np.ones((H, W), np.float32), a, piso, velho)
    img[Y0:Y1, X0:X1] = np.clip(np.round(out), 0, 255).astype(np.uint8)
    return img


# DECK: o remendo (817 a 910 x 1160,7 a 1201,4) cobre 4 fileiras (juntas em 1153,6, 1165,7, 1177,7, 1189,7 e 1201,7)
DECK = dict(x=(816.0, 911.0), corte_l=(803.0, 815.5), corte_r=(911.5, 924.0), semente=39,
            tabuas=[(1153.6, 1165.7, 1225.2, 1237.5), (1165.7, 1177.7, 1271.0, 1282.7),
                    (1177.7, 1189.7, 1213.7, 1225.2), (1189.7, 1201.7, 1237.5, 1248.7)])
# DESCE PARA O JARDIM: o remendo (873,7 a 1008, da parede em 980,4 até a junta de 1054,6, com a beira da esquerda até
# 1057); as fileiras de baixo (de 1054,6 a 1141,7, sem a do degrau do banco), desencontradas; a beira da esquerda (o
# patamar da escada) fica
DESCE = dict(x=(873.8, 1009.0), corte_r=(1010.0, 1024.0), semente=40, hx=7.0,
             tabuas=[(980.45, 994.9, 1078.6, 1093.7), (994.9, 1006.6, 1117.7, 1129.7),
                     (1006.6, 1018.6, 1054.6, 1066.6), (1018.6, 1030.6, 1129.7, 1141.7),
                     (1030.6, 1042.6, 1066.6, 1078.6), (1042.6, 1054.6, 1105.7, 1117.7)])


def rotulo_deck(img, s=1.0, o=(0.0, 0.0), q=DECK):
    return _tabuas(img, s, o, q)


def rotulo_desce(img, s=1.0, o=(0.0, 0.0), q=DESCE):
    return _tabuas(img, s, o, q)


# ----------------------------------------------------------------------------------------------------------------------
# Jardins de inverno: as manchas brancas viram a grama do lado
JARDINS = [  # (caixa da mancha, deslocamento da grama que entra, em unidades)
    ((1920.5, 850.5, 1931.0, 863.0), (-10.0, 0.0)),     # à esquerda de JARDIM DE INVERNO 2
    ((1927.0, 873.0, 1932.0, 877.5), (-8.0, 0.0)),      # os pontinhos abaixo
    ((1844.0, 983.5, 1856.0, 992.0), (0.0, -9.0)),      # à esquerda de JARDIM DE INVERNO
    ((1838.5, 1008.5, 1846.0, 1013.0), (-7.0, 0.0)),    # os pontinhos junto ao X
    ((1945.5, 984.5, 1952.0, 991.0), (0.0, -8.0)),      # à direita de JARDIM DE INVERNO
    ((1955.5, 983.5, 1966.5, 989.0), (0.0, -8.0))]


def rotulo_jardins(img, s=1.0, o=(0.0, 0.0), q=JARDINS):
    for caixa, (dx, dy) in q:
        jan = V.janela(img, caixa, s, o, folga=int(2 * s) + 2)
        X0, Y0, X1, Y1 = jan
        reg = img[Y0:Y1, X0:X1].astype(np.float32)
        DX, DY = int(round(dx * s)), int(round(dy * s))
        fonte = img[Y0 + DY:Y1 + DY, X0 + DX:X1 + DX].astype(np.float32)
        g = reg.mean(2)
        fundo = cv2.medianBlur(np.clip(g, 0, 255).astype(np.uint8), _impar(4.0 * s)).astype(np.float32)
        m = ((g - fundo) > 14.0) & (V.cob([V.ret(*caixa)], jan, s, o) > 0.5)
        m = cv2.dilate(m.astype(np.uint8), _disco(0.7 * s)).astype(np.float32)
        m = cv2.GaussianBlur(m, (0, 0), 0.4 * s) * V.cob([V.ret(*caixa)], jan, s, o)
        # o tom da grama que entra, casado com o da volta
        anel = (V.cob([V.ret(*caixa)], jan, s, o) < 0.01)
        ganho = np.median(reg[anel], axis=0) / np.maximum(np.median(fonte[anel], axis=0), 1.0)
        out = reg * (1 - m[..., None]) + fonte * ganho * m[..., None]
        img[Y0:Y1, X0:X1] = np.clip(np.round(out), 0, 255).astype(np.uint8)
    return img


# ----------------------------------------------------------------------------------------------------------------------
# Halo das poltronas e das cadeiras: o travertino espelhado na própria linha, a sombra de contato curta
def _pecas(reg, s, madeira):
    """As peças (bool): o azul das poltronas e cadeiras, o escuro (a base de nogueira, o contorno) e, no jantar, a
    madeira da mesa; sem os pontinhos, com os furos (os frisos claros das cadeiras) cheios."""
    b, r = reg[..., 0], reg[..., 2]
    L = reg.mean(2)
    m = ((r - b) < -6) | (L < 120)
    if madeira:
        m |= ((r - b) > 55) & (L < 185)
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, _disco(0.35 * s))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    ok = np.zeros(n, bool)
    ok[1:] = st[1:, cv2.CC_STAT_AREA] >= 40.0 * s * s
    m = ok[lab]
    if madeira:                                      # o contorno fino e escuro da mesa (o halo, mais claro, não)
        mad = (((r - b) > 55) & (L < 185) & m).astype(np.uint8)
        m |= (cv2.dilate(mad, _disco(0.7 * s)) > 0) & (L < 160)
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, _disco(0.6 * s)) > 0
    return ndimage.binary_fill_holes(m)


def _espelhar(reg, buraco, limpo, salto):
    """Cada linha: os trechos do buraco recebem o piso limpo da própria linha espelhado a partir da beira (dos dois
    lados, misturados pela posição, quando os dois lados são piso limpo); entre duas peças, o da faixa limpa mais perto
    na linha; sem piso limpo na linha (a faixa estreita entre a barra e o tapete), o piso `salto` px à esquerda (já
    refeito)."""
    H, W = buraco.shape
    out = reg.copy()
    sem = []
    for y in range(H):
        b = buraco[y]
        if not b.any():
            continue
        d = np.diff(np.concatenate([[0], b.astype(np.int8), [0]]))
        ini, fim = np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]
        lim = limpo[y]
        for x1, x2 in zip(ini, fim):
            n = x2 - x1
            cands, pesos = [], []
            if x1 > 0 and lim[x1 - 1]:
                c0 = x1 - 1
                while c0 > 0 and lim[c0 - 1]:
                    c0 -= 1
                Lc = x1 - c0
                t = np.arange(n) % (2 * Lc)
                src = np.where(t < Lc, x1 - 1 - t, c0 + (t - Lc))
                cands.append(reg[y, src])
                pesos.append(np.linspace(1.0, 0.0, n + 2)[1:-1])
            if x2 < W and lim[x2]:
                c1 = x2
                while c1 < W - 1 and lim[c1 + 1]:
                    c1 += 1
                Lc = c1 - x2 + 1
                t = (n - 1 - np.arange(n)) % (2 * Lc)
                src = np.where(t < Lc, x2 + t, c1 - (t - Lc))
                cands.append(reg[y, src])
                pesos.append(np.linspace(0.0, 1.0, n + 2)[1:-1])
            if not cands:                            # sem beira limpa: a faixa limpa mais perto na linha
                idx = np.nonzero(lim)[0]
                esq, dir_ = idx[idx < x1], idx[idx >= x2]
                if len(esq) or len(dir_):
                    if len(esq) and (not len(dir_) or x1 - esq[-1] <= dir_[0] - x2 + 1):
                        c1 = esq[-1]
                        c0 = c1
                        while c0 > 0 and lim[c0 - 1]:
                            c0 -= 1
                        Lc = c1 - c0 + 1
                        t = np.arange(n) % (2 * Lc)
                        src = np.where(t < Lc, c1 - t, c0 + (t - Lc))
                    else:
                        c0 = dir_[0]
                        c1 = c0
                        while c1 < W - 1 and lim[c1 + 1]:
                            c1 += 1
                        Lc = c1 - c0 + 1
                        t = (n - 1 - np.arange(n)) % (2 * Lc)
                        src = np.where(t < Lc, c0 + t, c1 - (t - Lc))
                    out[y, x1:x2] = reg[y, src]
                else:
                    sem.append((y, x1, x2))
                continue
            if len(cands) == 1:
                out[y, x1:x2] = cands[0]
            else:
                p = pesos[0] / np.maximum(pesos[0] + pesos[1], 1e-6)
                out[y, x1:x2] = cands[0] * p[:, None] + cands[1] * (1 - p[:, None])
    for y, x1, x2 in sem:                            # a faixa estreita entre duas peças: o piso refeito ao lado
        src = np.clip(np.arange(x1, x2) - salto, 0, W - 1)
        out[y, x1:x2] = out[y, src]
    return out


def _halo(img, s, o, q):
    """As peças ficam; em cada região de piso (`regioes`, na ordem: o travertino, a faixa estreita, o tapete), o halo
    (o cinza perto das peças, pela cor da região, mais uma faixa rente) vira o piso da própria linha espelhado da beira
    limpa, com a passagem suave para o piso de fora; a barra do tapete volta pelo perfil dela; por cima, a sombra de
    contato curta."""
    cx = q["caixa"]
    jan = V.janela(img, cx, s, o, folga=2)
    X0, Y0, X1, Y1 = jan
    reg = img[Y0:Y1, X0:X1].astype(np.float32)
    H, W = reg.shape[:2]
    pec = _pecas(reg, s, q.get("madeira", False))
    # só as peças pedidas (as poltronas, a mesa e as cadeiras): o resto da janela (mesinhas, sofás) não é tocado
    n, lab = cv2.connectedComponents(pec.astype(np.uint8), connectivity=8)
    caixas = V.cob([V.ret(*r) for r in q["pecas"]], jan, s, o) > 0.5
    ok = np.zeros(n, bool)
    ok[np.unique(lab[caixas & pec])] = True
    ok[0] = False
    pec = ok[lab]
    L = reg.mean(2)
    rb = reg[..., 2] - reg[..., 0]
    fech = pec.copy()
    for k in q.get("fecho", ()):                     # os vãos entre as cadeiras e a mesa contam como peça
        ker = np.ones((max(1, int(round(k[1] * s))), max(1, int(round(k[0] * s)))), np.uint8)
        fech |= cv2.morphologyEx(pec.astype(np.uint8), cv2.MORPH_CLOSE, ker) > 0
    dist = cv2.distanceTransform((~fech).astype(np.uint8), cv2.DIST_L2, 5) / s
    m = q.get("passagem", 2.5)
    novo = reg.copy()
    w = np.zeros((H, W), np.float32)
    piso_area = np.zeros((H, W), bool)
    for rg in q["regioes"]:
        area = V.cob([V.ret(*r) for r in rg["rets"]], jan, s, o) > 0.5
        piso_area |= area
        # o halo pela cor: cinza (pouco croma) ou escuro demais para o piso da região, perto das peças
        cinza = ((L < rg["L_min"]) | (rb < rg.get("rb_min", -999.0))) & (dist < rg["raio_cor"]) & ~pec & area
        cinza = cv2.dilate(cinza.astype(np.uint8), _disco(0.8 * s)) > 0
        nucleo = (cinza | (dist < q["raio"])) & area & ~pec
        nucleo = cv2.morphologyEx(nucleo.astype(np.uint8), cv2.MORPH_CLOSE, _disco(1.2 * s)) > 0
        nucleo = (cv2.GaussianBlur(nucleo.astype(np.float32), (0, 0), 0.8 * s) > 0.4) & area & ~pec
        dn = cv2.distanceTransform((~nucleo).astype(np.uint8), cv2.DIST_L2, 5) / s
        buraco = (dn < m) & area & ~pec
        wr = np.clip(1 - dn / m, 0, 1)
        w = np.maximum(w, (wr * wr * (3 - 2 * wr)) * buraco)
        limpo = area & ~pec & ~buraco
        novo = _espelhar(novo, buraco, limpo, int(round(q.get("salto", 7.0) * s)))
    piso = reg * (1 - w[..., None]) + novo * w[..., None]
    # a barra do tapete: o perfil (coluna a coluna) dos trechos limpos, de volta onde o halo passava
    if q.get("barra"):
        bx0, bx1, by0, by1 = q["barra"]
        ja = V.janela(img, (bx0, by0, bx1, by1), s, o, folga=0)
        perfil = np.median(img[ja[1]:ja[3], X0:X1].astype(np.float32), axis=0)
        ab = V.cob([V.ret(bx0 - 0.4, cx[1], bx1 + 0.4, cx[3])], jan, s, o)
        piso = piso * (1 - ab[..., None]) + perfil[None] * ab[..., None]
        piso_area |= ab > 0.01
    # a sombra de contato: curta, macia, para baixo e à esquerda
    ao = cv2.GaussianBlur(pec.astype(np.float32), (0, 0), 0.35 * s)
    dx, dy = q.get("sombra_d", (-0.3, 0.5))
    M = np.float32([[1, 0, dx * s], [0, 1, dy * s]])
    sb = cv2.GaussianBlur(cv2.warpAffine(pec.astype(np.float32), M, (W, H)), (0, 0), q.get("sombra_sig", 1.0) * s)
    sb = sb * (1 - pec) * piso_area
    piso *= (1 - q.get("sombra", 0.32) * sb)[..., None]
    out = reg * ao[..., None] + piso * (1 - ao[..., None])
    out = np.where(pec[..., None] & (ao[..., None] > 0.97), reg, out)
    img[Y0:Y1, X0:X1] = np.clip(np.round(out), 0, 255).astype(np.uint8)
    return img


TRAV = dict(L_min=192.0, rb_min=25.0)            # o travertino: o halo é mais escuro ou mais cinza que ele
# as 2 poltronas azuis do estar: o travertino até a barra do tapete (1713,3), a faixa de travertino entre a barra e o
# tapete (1716,3 a 1720,3; sem beira limpa na linha: o travertino refeito 7 u à esquerda) e o tapete (o halo: mais
# escuro que ele); a barra refeita pelo perfil dos trechos limpos entre as poltronas
POLTRONAS = dict(caixa=(1652.0, 1346.0, 1768.0, 1550.0), barra=(1713.3, 1716.3, 1440.5, 1447.5), raio=1.6,
                 pecas=[(1684.0, 1362.0, 1744.0, 1432.0), (1684.0, 1450.0, 1744.0, 1520.0)],
                 passagem=2.5, salto=7.0,
                 regioes=[dict(TRAV, rets=[(1649.0, 1340.0, 1713.3, 1552.0)], raio_cor=14.0),
                          dict(TRAV, rets=[(1716.3, 1340.0, 1720.3, 1552.0)], raio_cor=14.0),
                          dict(L_min=207.0, rets=[(1720.3, 1349.0, 1770.0, 1536.0)], raio_cor=9.0)])
# o jantar: a mesa comprida e as 10 cadeiras; os vãos entre as cadeiras (junto à mesa) entram no halo
JANTAR = dict(caixa=(2040.0, 918.0, 2262.0, 1222.0), madeira=True, fecho=[(1.0, 30.0), (12.0, 12.0)], raio=1.8,
              pecas=[(2095.0, 935.0, 2212.0, 1205.0)],
              passagem=2.5, salto=12.0, regioes=[dict(TRAV, rets=[(2034.0, 912.0, 2268.0, 1228.0)], raio_cor=10.0)])


def halo_poltronas(img, s=1.0, o=(0.0, 0.0), q=POLTRONAS):
    return _halo(img, s, o, q)


def halo_jantar(img, s=1.0, o=(0.0, 0.0), q=JANTAR):
    return _halo(img, s, o, q)


# ----------------------------------------------------------------------------------------------------------------------
# o retângulo de registro de cada correção no 12K (a janela que se mexe pode ser maior)
ITENS = {"rotulo_area_servico": (2460.0, 250.0, 2700.0, 470.0), "rotulo_cozinha": (2290.0, 470.0, 2440.0, 590.0),
         "rotulo_qto_servico": (2480.0, 500.0, 2660.0, 640.0), "rotulo_descoberta": (2470.0, 60.0, 2720.0, 240.0),
         "rotulo_deck": (760.0, 1100.0, 980.0, 1290.0), "rotulo_desce": (840.0, 960.0, 1110.0, 1150.0),
         "rotulo_jardins": (1760.0, 820.0, 2030.0, 1060.0),
         "halo_poltronas": (1630.0, 1330.0, 1800.0, 1565.0), "halo_jantar": (2030.0, 900.0, 2270.0, 1230.0)}
JANELA = {"rotulo_deck": (800.0, 1140.0, 930.0, 1290.0), "rotulo_desce": (860.0, 975.0, 1025.0, 1145.0),
          "rotulo_jardins": (1820.0, 830.0, 1975.0, 1020.0)}
SO_B = {"rotulo_area_servico", "rotulo_cozinha", "rotulo_qto_servico", "rotulo_descoberta", "rotulo_deck",
        "rotulo_desce", "rotulo_jardins"}


def item(img, nome, s=1.0, origem=(0.0, 0.0)):
    return globals()[nome](img, s, origem)


def main(so=None):
    c, pav = PLANTA.split("_")
    base = cv2.imread(str(EP.PROJ / EP.PLANTAS[PLANTA][0]))
    nomes = [n for n in ITENS if not so or n in so]
    novo = None
    for f in EP.PLANTAS[PLANTA]:
        im = cv2.imread(str(EP.PROJ / f))
        for nome in nomes:
            if nome not in SO_B:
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
