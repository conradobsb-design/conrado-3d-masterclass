"""Casa D Térreo, 01/12 (d): os restos que sobraram no 12K B depois das correções de 30/11 (a, b, c) — remendos atrás
de rótulos, emendas de remendos antigos no vinílico e no tapete, halos e marquinhas soltas.

Conferidos um a um no 12K B atual (já com as correções de 30/11) e nas duas finais; cada função abaixo é um deles (o
detalhe de cada uma está no comentário junto dela):

- **rotulo_banho2** (item 1): o piso atrás de BANHO 2 contínuo, sem o retângulo do remendo do rótulo antigo.
- **vinilico_sm** (item 2): o vinílico da suíte master em volta das poltronas refeito fileira por fileira de réguas,
  sem as emendas curvas do remendo redondo antigo.
- **tapete_s3_canto** (item 3): na suíte 3, a beira de cima do tapete junto do sofá sem o cinza azulado, e o canto
  sob a mesinha redonda no tapete de verdade (sem o remendo cinza, a linha em pé e a emenda de baixo).
- **descoberta** (item 4): o piso marrom atrás de ÁREA DESCOBERTA sem a caixa mais clara; o X fica.
- **tapete_estar** (item 5 e Obs. do 45): a beira de cima do tapete do living na cor do tapete, sem o fio verde.
- **poltronas_estar** (Obs. do 45): o travertino e a beira do tapete em volta das duas poltronas de cima sem o
  contorno cinza serrilhado, o calombo e os tracinhos.
- **mesinha_estar** (Obs. do 45): a mesinha redonda de freijó sem a emenda deitada no meio.
- **jantar** (Obs. do 41): o travertino em volta da mesa e das 10 cadeiras sem o halo cinza chapado e serrilhado.
- **folha_intima** (Obs. do 43): a folha de vidro da esquerda da sala íntima com o contorno preto fino das vizinhas.
- **tique_geladeira** (Obs. do 44): sai o tiquinho branco da moldura do refrigerador do gourmet.
- **junta_l_master** (Obs. dos itens 58 e 78): saem os tracinhos cinza da junta do ripado com a faixa creme.
- **aparador** (Obs. do 62): a faixa cinza serrilhada e as 4 bolinhas brancas à esquerda do aparador saem.
- **fantasma_hall** (Obs. do 63): sai a marca cinza fantasma sob a folha da porta de correr do hall.
- **vasos_hall** (Obs. do 66 e varredura): o halo claro chapado em volta dos dois vasos do hall e a mancha cinza sob a
  ponta da parede de ripado saem.
- **tracos_adega** (Obs. do 68): saem os tracinhos cinza na beira do travertino junto ao vão da adega.
- **parede_gourmet** (Obs. do 77): a beira de baixo da parede de cima do banho gourmet reta, sem os dentes.

Final (A e B), prancha e 12K A e B (pelo registro local). Os rótulos são de fontes diferentes na versão A e na B: as
funções de rótulo acham as letras em cada imagem e as deixam como estão (só o piso atrás delas muda), e por isso valem
para as duas versões.

  python3 terreo_casad_3011d.py [itens]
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
import terreo_casaa_2511g as G                   # noqa: E402
import terreo_casac_2711f as F                   # noqa: E402
import terreo_casac_2711h as TH                  # noqa: E402
import biblioteca_terreo_casaa_1211 as BT        # noqa: E402
import travertino_terreo_casaa_2511 as TV        # noqa: E402
import travertino_casas_2511 as TRC              # noqa: E402

PLANTA = "D_Terreo"
DZ = json.loads((EP.PROJ / "POE642_Book/checklist/dados/doze_k.json").read_text())[PLANTA]
PX_M = 59.7059
PX_M_Q = 59.70590031258779                        # o px/m do quadro (o do travertino de `travertino_casad_3011`)


# ----------------------------------------------------------------------------------------------------------------------
# auxiliares (tudo em unidades da planta)
def _reg(img, s, o, r, folga=3):
    return F._reg(img, s, o, r, folga)


def _por(img, jan, reg):
    return F._por(img, jan, reg)


def _copia(img, s, o, r, d, lados="", pena=0.5):
    """O retângulo r recebe a imagem `d` = (dx, dy) unidades ao lado (px inteiros: o mesmo material, ao longo dele),
    com a emenda suave (`pena` unidades) só nos `lados` abertos."""
    jan, reg = _reg(img, s, o, r, folga=2)
    fon = _desloc(img, jan, s, d)
    a = G._pena(jan, s, o, r, lados, pena) if lados else V.cob([V.ret(*r)], jan, s, o)
    return _por(img, jan, reg * (1 - a[..., None]) + fon * a[..., None])


def _desloc(img, jan, s, d):
    """A janela `jan` da imagem deslocada d = (dx, dy) unidades (px inteiros), com a borda repetida fora da imagem."""
    X0, Y0, X1, Y1 = jan
    H, W = img.shape[:2]
    ys = np.clip(np.arange(Y0, Y1) + int(round(d[1] * s)), 0, H - 1)
    xs = np.clip(np.arange(X0, X1) + int(round(d[0] * s)), 0, W - 1)
    return img[ys[:, None], xs[None, :]].astype(np.float32)


def _disco(u, s, minimo=1):
    k = max(minimo, int(u * s + 0.5))
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1, 2 * k + 1))


def _sombra(al, s, sombras):
    """O fator (0..1) da sombra das peças (alfa `al`) no piso, como em `BT.pousar` (sombras em metros)."""
    f = np.ones(al.shape, np.float32)
    for sh in sombras:
        a_s = cv2.GaussianBlur(al, (0, 0), max(0.3, sh["sig"] * PX_M * s))
        Ms = np.float32([[1, 0, sh["dx"] * PX_M * s], [0, 1, sh["dy"] * PX_M * s]])
        a_s = cv2.warpAffine(a_s, Ms, (al.shape[1], al.shape[0]), borderMode=cv2.BORDER_REPLICATE)
        f *= 1 - sh["forca"] * a_s
    return f


_TEX = {}


def _trav(img, s, o, jan, limpo):
    """O travertino do piso (o Navona marfim de `travertino_casad_3011`: a textura espelhada nos px da imagem inteira,
    `TV.textura_em`) na janela, na fase do piso de verdade: a posição da janela na imagem inteira vem do registro
    (o mapa de `doze_k.json` no 12K; na final, a própria origem) e é acertada pela correlação dos detalhes finos com
    o piso limpo em volta (`limpo`, bool), a ±4 px; a luz é a do lugar (a razão lenta piso/textura, por canal)."""
    X0, Y0, X1, Y1 = jan
    doze = s > 2.0
    lado = int(round(TV.PISO["m"] * PX_M_Q * (DZ["s"] if doze else 1.0)))
    if lado not in _TEX:
        _TEX[lado] = TRC.tex(lado)
    T2 = _TEX[lado]
    if doze:
        gx, gy = (o[0] - DZ["x0"]) * DZ["s"], (o[1] - DZ["y0"]) * DZ["s"]
    else:
        gx, gy = o
    gx, gy = int(round(gx)) + X0, int(round(gy)) + Y0
    reg = img[Y0:Y1, X0:X1].astype(np.float32)
    H, W = reg.shape[:2]
    L = reg.mean(2)
    sg = 1.5 * max(s, 1.0)
    hp = L - cv2.GaussianBlur(L, (0, 0), sg)
    ok = limpo & (np.abs(hp) < 40)
    melhor, fase = -2.0, (gx, gy)
    r = 4 if doze else 1
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            t = TV.textura_em(T2, np.arange(gx + dx, gx + dx + W), np.arange(gy + dy, gy + dy + H)).mean(2)
            th = (t - cv2.GaussianBlur(t, (0, 0), sg))[ok]
            c = float((hp[ok] * th).sum() / np.sqrt((hp[ok] ** 2).sum() * (th ** 2).sum() + 1e-6))
            if c > melhor:
                melhor, fase = c, (gx + dx, gy + dy)
    TT = TV.textura_em(T2, np.arange(fase[0], fase[0] + W), np.arange(fase[1], fase[1] + H)).astype(np.float32)
    sgl = 4.0 * s
    num = cv2.GaussianBlur(np.where(limpo[..., None], reg, 0), (0, 0), sgl)
    tnum = cv2.GaussianBlur(np.where(limpo[..., None], TT, 0), (0, 0), sgl)
    den = cv2.GaussianBlur(limpo.astype(np.float32), (0, 0), sgl)[..., None]
    razao = num / np.maximum(tnum, 1e-3)
    g_med = np.median((reg / np.maximum(TT, 1.0))[limpo], axis=0)
    c = 0.05
    ganho = (razao * den + g_med[None, None] * c) / (den + c)
    return TT * ganho, melhor


def _peca(reg, s, sat_min, dentro, alisa=0.5, buracos=True, abre=0.0, fecha=0.6, miolo_u=0.35, extra=None,
          verde=False):
    """O alfa (0..1) das peças coloridas (móveis) sobre o piso claro e a cor delas até a beira: o núcleo pela
    saturação (R - B acima de `sat_min`: o travertino fica em ~34, os halos cinza abaixo), só dentro de `dentro`, sem
    buracos (os vãos fechados entre o encosto e o assento ficam com a peça), com a beira alisada (`alisa` u: os dentes
    do recorte velho saem) e antisserrilhada; a cor da peça na beira é a do miolo, estendida (a média ponderada do miolo em volta)."""
    sat = (reg[..., 1] - reg[..., 2]) if verde else (reg[..., 2] - reg[..., 0])     # (as folhas: G acima de R)
    nucleo = ((sat > sat_min) & dentro).astype(np.uint8)
    if extra is not None:                          # outra parte da peça (um disco desenhado: o vaso)
        nucleo = np.maximum(nucleo, (extra > 0.5).astype(np.uint8))
        sat = np.where(extra > 0.5, np.maximum(sat, 2 * sat_min), sat)
    if abre:
        nucleo = cv2.morphologyEx(nucleo, cv2.MORPH_OPEN, _disco(abre, s))
    nucleo = cv2.morphologyEx(nucleo, cv2.MORPH_CLOSE, _disco(fecha, s))
    if buracos:
        from scipy import ndimage
        nucleo = ndimage.binary_fill_holes(nucleo).astype(np.uint8)
    if s < 2.0:
        return _peca_fina(reg, sat, nucleo)
    lisa = cv2.GaussianBlur(nucleo.astype(np.float32), (0, 0), max(0.6, alisa * s))
    nucleo = (lisa > 0.5).astype(np.uint8)
    a = cv2.GaussianBlur(nucleo.astype(np.float32), (0, 0), max(0.45, 0.28 * s))
    a = np.clip((a - 0.5) * 1.15 + 0.5, 0, 1) * (cv2.dilate(nucleo, _disco(1.0, s)) > 0)
    miolo = cv2.erode(nucleo, _disco(miolo_u, s, 0)) if miolo_u * s >= 0.5 else nucleo
    mf = miolo.astype(np.float32)
    sg = max(0.8, 0.45 * s)
    cor = cv2.GaussianBlur(reg * mf[..., None], (0, 0), sg) / np.maximum(cv2.GaussianBlur(mf, (0, 0), sg), 1e-3)[..., None]
    m2 = (cv2.GaussianBlur(mf, (0, 0), max(0.6, 0.3 * s)) * mf)[..., None]
    cor = reg * m2 + cor * (1 - m2)
    return a.astype(np.float32), cor


def _peca_fina(reg, sat, nucleo):
    """Na final (1 px ~ 1 unidade, a beira é de 1 px): o alfa da beira pela saturação entre a do fundo em volta e a da
    peça logo dentro, e a cor da peça na beira desmisturada do fundo (o recorte e a antisserrilha da peça ficam os dela;
    só o fundo cinza sai)."""
    k3 = np.ones((3, 3), np.uint8)
    miolo = cv2.erode(nucleo, k3)
    perto = cv2.dilate(nucleo, k3)
    fundo = (cv2.dilate(nucleo, np.ones((5, 5), np.uint8)) == 0).astype(np.float32)
    mf = miolo.astype(np.float32)

    def media(v, m, sg):
        num = cv2.GaussianBlur(v * (m[..., None] if v.ndim == 3 else m), (0, 0), sg)
        den = cv2.GaussianBlur(m, (0, 0), sg)
        return num / np.maximum(den[..., None] if v.ndim == 3 else den, 1e-3)
    s_fg = media(sat, mf, 1.5)
    s_bg = media(sat, fundo, 2.0)
    c_bg = media(reg, fundo, 2.0)
    c_fg = media(reg, mf, 1.2)
    a = np.clip((sat - s_bg) / np.maximum(s_fg - s_bg, 8.0), 0, 1)
    a = np.where(miolo > 0, 1.0, np.where(perto > 0, a, 0.0)).astype(np.float32)
    cor = (reg - (1 - a[..., None]) * c_bg) / np.maximum(a[..., None], 1e-3)
    t = np.clip((a - 0.15) / 0.35, 0, 1)[..., None]
    cor = np.clip(cor * t + c_fg * (1 - t), 0, 255)
    cor = np.where(miolo[..., None] > 0, reg, cor)
    return a, cor.astype(np.float32)


def _pecas_trav(img, s, o, q):
    """O travertino em volta de peças (móveis) de novo, sem halo: na `zona` (os `lados` com a emenda suave), o que não é
    peça vira o travertino do piso (`_trav`), com a sombra curta e macia das peças (`BT.SOMBRAS`); as peças (`_peca`)
    ficam por cima, com a beira lisa. `fora`: retângulos que ficam como estão (paredes, outras peças)."""
    z = q["zona"]
    anel = q.get("anel", 8.0)
    jan, reg = _reg(img, s, o, (z[0] - anel, z[1] - anel, z[2] + anel, z[3] + anel), folga=2)
    Hh, W = reg.shape[:2]
    dentro = V.cob([V.ret(*z)], jan, s, o)
    fora = V.cob([V.ret(*r) for r in q["fora"]], jan, s, o) if q.get("fora") else np.zeros((Hh, W), np.float32)
    if q.get("ret_peca"):                          # a peça é um retângulo conhecido (fica como está)
        a, cor = V.cob([V.ret(*r) for r in q["ret_peca"]], jan, s, o), reg
    else:
        busca = V.cob([V.ret(*r) for r in q.get("pecas", [z])], jan, s, o) > 0.5
        extra = None
        if q.get("disco"):                         # o vaso redondo: o disco medido (a borda dele, antisserrilhada)
            cx, cy, rr = q["disco"]
            ang = np.linspace(0, 2 * np.pi, 240, endpoint=False)
            extra = V.cob([list(zip(cx + rr * np.cos(ang), cy + rr * np.sin(ang)))], jan, s, o)
        a, cor = _peca(reg, s, q["sat"], busca & (fora < 0.5), q.get("alisa", 0.5), q.get("buracos", True),
                       q.get("abre", 0.0), q.get("fecha", 0.6), q.get("miolo", 0.35), extra, q.get("verde", False))
        if extra is not None:
            a = np.maximum(a, extra)
            cor = cor * (1 - extra[..., None]) + reg * extra[..., None]
    ref = np.float32(q.get("ref", (194.4, 213.2, 228.2)))
    limpo = (dentro < 0.01) & (fora < 0.01) & (a < 0.01) & (np.linalg.norm(reg - ref, axis=2) < q.get("desvio", 30.0))
    piso, _ = _trav(img, s, o, jan, limpo)
    if q.get("sombras"):
        a_s = a
        if q.get("sombra_ret"):                    # peças que ficam (fora) mas fazem sombra: as pontas de parede
            a_s = np.maximum(a, V.cob([V.ret(*r) for r in q["sombra_ret"]], jan, s, o))
        piso = piso * _sombra(a_s, s, q["sombras"])[..., None]
    novo = cor * a[..., None] + piso * (1 - a[..., None])
    w = G._pena(jan, s, o, z, q.get("lados", "ltrb"), q.get("pena", 2.0)) * (1 - fora)
    return _por(img, jan, reg * (1 - w[..., None]) + novo * w[..., None])


def _rotulo(img, s, o, q):
    """O piso atrás de um rótulo de novo (`terreo_casac_2711h._granito`, com letra clara ou escura e peças em volta):
    a trama do piso tecida por image quilting da `fonte` limpa do mesmo ambiente, no tom do anel de piso em volta da
    zona (o ganho lento do anel levado para dentro), com a emenda suave nos `lados`; as letras (o alfa delas contra o
    piso local) voltam por cima, e onde a letra é cheia o px é o de antes; o que está em `fora` (paredes, portas) fica."""
    z = q["zona"]
    anel = q.get("anel", 8.0)
    jan, reg = _reg(img, s, o, (z[0] - anel, z[1] - anel, z[2] + anel, z[3] + anel), folga=2)
    Hh, W = reg.shape[:2]
    dentro = V.cob([V.ret(*z)], jan, s, o)
    w = G._pena(jan, s, o, z, q["lados"], q.get("pena", 3.0))
    fora = V.cob([V.ret(*r) for r in q["fora"]], jan, s, o) if q.get("fora") else np.zeros((Hh, W), np.float32)
    a, piso = TH._letras(reg, (dentro > 0.01) & (fora < 0.99), s, q["clara"], q.get("dif", 40.0))
    T = TH._quilt_cru(img, s, o, q["fonte"], Hh, W, semente=q.get("semente", 3011), p=q.get("p", 11.0))
    med = np.median(reg[(dentro > 0.99) & (a < 0.01) & (fora < 0.01)], axis=0)
    perto = np.linalg.norm(reg - med[None, None], axis=2) < q.get("desvio", 40.0)
    ok = (dentro < 0.01) & (fora < 0.01) & perto
    sg = q.get("sig", 4.0) * s
    Tl = cv2.GaussianBlur(T, (0, 0), sg)
    num = cv2.GaussianBlur(np.where(ok[..., None], reg, 0), (0, 0), sg)
    den = cv2.GaussianBlur(ok.astype(np.float32), (0, 0), sg)[..., None]
    razao = (num / np.maximum(den, 1e-4)) / np.maximum(Tl, 1.0)
    g_anel = np.median(razao[ok & (den[..., 0] > 0.3)], axis=0)
    c = 0.08
    novo = T * (razao * den + g_anel[None, None] * c) / (den + c)
    w = w * (1 - fora)
    return _por(img, jan, TH._compor(reg, w, a, novo, piso))


# ----------------------------------------------------------------------------------------------------------------------
# 1. BANHO 2 (o rótulo, 2058 a 2116 x 1626 a 1656): atrás das letras, o remendo retangular do rótulo antigo (na final A,
# a caixa mais clara de 2048 a 2117 x 1621 a 1661; no 12K B, o bloco cinza de 2046,2 a 2058 x 1624 a 1650, com a beira
# em pé em x≈2058 e a de cima em y≈1624). O porcelanato claro de veios deitados é tecido de novo da parte limpa do
# mesmo banho (acima, entre o toalheiro e o gabinete), no tom do piso em volta; as letras de cada versão ficam como
# estão. A parede (até 2046,2), o batente da porta de correr (de 1635,5 para baixo, até 2050,4) e o trinco ficam.
BANHO2 = dict(zona=(2046.3, 1621.9, 2120.5, 1664.0), lados="trb", clara=False, dif=45.0,
              fonte=(2054.0, 1575.0, 2083.0, 1619.0), p=9.0, sig=5.0,
              fora=[(2030.0, 1590.0, 2046.3, 1700.0), (2040.0, 1635.5, 2050.4, 1700.0),
                    (2049.0, 1656.3, 2052.0, 1662.0), (2084.0, 1590.0, 2140.0, 1621.9)])


def rotulo_banho2(img, s=1.0, o=(0.0, 0.0), q=BANHO2):
    return _rotulo(img, s, o, q)


# ----------------------------------------------------------------------------------------------------------------------
# 4. ÁREA DESCOBERTA (o rótulo claro no piso marrom, 2230 a 2335 x 616 a 636): a caixa um pouco mais clara do remendo
# antigo atrás das letras (≈2228 a 2338 x 613 a 638, com a beira em pé à direita e a de baixo visíveis) sai: o piso
# marrom tecido de novo do trecho limpo à esquerda do rótulo (fora do X), no tom do piso em volta. As letras claras ficam
# como estão; o X tracejado fino cinza-claro não entra na zona (as pontas dos traços junto da zona, claras, ficam como
# letra).
DESCOBERTA = dict(zona=(2222.0, 610.0, 2343.0, 645.5), lados="ltrb", clara=True, dif=40.0,
                  fonte=(2196.0, 615.0, 2225.0, 652.0), p=9.0, sig=5.0)


def descoberta(img, s=1.0, o=(0.0, 0.0), q=DESCOBERTA):
    return _rotulo(img, s, o, q)


# ----------------------------------------------------------------------------------------------------------------------
# Obs. do item 41 (o jantar): em volta da mesa e das 10 cadeiras, um halo cinza-claro chapado de 3 a 8 unidades, com a
# beira serrilhada e tracinhos cinza soltos (bem à vista à esquerda, x 1886 a 1915; também à direita, em cima e
# embaixo; nas finais também). O travertino em volta do conjunto é refeito na própria textura do piso (a do
# `travertino_casad_3011`, na mesma fase e na luz do lugar): os veios e os poros continuam os de fora. A mesa e as
# cadeiras (o couro, a madeira e as juntas: tudo o que tem cor, com os vãos fechados entre encosto e assento) ficam por
# cima, com a beira alisada, e ganham só a sombra curta e macia dos móveis (`BT.SOMBRAS["movel"]`).
JANTAR = dict(zona=(1883.0, 733.0, 2016.0, 979.0), lados="ltrb", pena=2.5, sat=60.0, alisa=0.8, fecha=1.8, miolo=0.6,
              sombras=BT.SOMBRAS["movel"])


def jantar(img, s=1.0, o=(0.0, 0.0), q=JANTAR):
    return _pecas_trav(img, s, o, q)


# ----------------------------------------------------------------------------------------------------------------------
# Obs. do item 62 (o aparador do jantar, 2058 a 2093,5 x 801 a 920,4): à esquerda dele, uma faixa cinza de 3 unidades
# (2055 a 2057,55) com a beira serrilhada, tracinhos cinza deitados e 4 bolinhas brancas soltas na beira (x≈2057; y≈823,
# 840, 846 e 883). A faixa vira o travertino do piso (`_trav`), até o filete escuro da beira do móvel (no 12K de
# 2057,6; na final, a coluna 2058), com só a sombra curta e macia do móvel (`BT.SOMBRAS["movel"]`, a do retângulo
# dele). O móvel, o filete e a base clara embaixo (até 924) ficam.
# As bolinhas ficam sobre o filete: cada uma (o filete e a beira do móvel, 2057 a 2059,4) recebe o mesmo filete de
# 4 a 5 unidades acima ou abaixo, onde ele é limpo (o filete é reto em pé).
APARADOR = dict(zona=(2044.0, 797.0, 2093.5, 927.5), lados="ltb", pena=2.5, fora=[(2093.5, 780.0, 2110.0, 940.0)],
                ret_peca=((2058.0, 801.0, 2093.5, 924.0), (2057.55, 801.5, 2093.5, 924.0)), sombras=BT.SOMBRAS["movel"],
                bolinhas=[(824.3, 4.0), (841.3, -5.0), (846.9, 5.0), (883.8, 5.0)], filete=(2057.0, 2059.4), meia=1.8)


def aparador(img, s=1.0, o=(0.0, 0.0), q=APARADOR):
    x0, x1 = q["filete"]
    for y, dy in q["bolinhas"]:
        img = _copia(img, s, o, (x0, y - q["meia"], x1, y + q["meia"]), (0.0, dy), "tb", 0.6)
    k = 0 if s < 2.0 else 1
    return _pecas_trav(img, s, o, dict(q, ret_peca=[q["ret_peca"][k]]))


# ----------------------------------------------------------------------------------------------------------------------
# Item 5 e Obs. do item 45 (o tapete do living, 1921,6 a 2242,4 x 1050 para baixo): a beira de cima do tapete é um
# fio esverdeado (as linhas 1049,6 a 1052: o verde ~3 % acima do tapete; nas finais também), da ponta esquerda à direita
# (bem à vista de x≈1960 em diante). A beira fica na cor do próprio tapete: em cada px da faixa, a mesma luminância (o
# desenho das fibras e a passagem para o travertino ficam) com a cor do tapete logo abaixo (a mediana da proporção
# B:G:R das linhas 1053,5 a 1057, alisada ao longo da beira), passando para a do travertino em cima pela claridade
# do px. As poltronas (em cima da beira) ficam fora; junto delas a beira é a de `poltronas_estar`.
TAPETE_ESTAR = dict(faixa=(1921.6, 1048.6, 2242.4, 1053.2), tapete=(1053.5, 1057.0), trav=(1043.0, 1047.5),
                    poltronas=[(2019.5, 2052.5), (2090.5, 2124.5)])


def tapete_estar(img, s=1.0, o=(0.0, 0.0), q=TAPETE_ESTAR):
    x0, y0, x1, y1 = q["faixa"]
    jan, reg = _reg(img, s, o, (x0, q["trav"][0], x1, q["tapete"][1]), folga=2)
    xs, ys = V.coords(jan, s, o)
    L = np.maximum(reg.mean(2), 1.0)
    cr = reg / L[..., None]

    def cor_linhas(a, b):
        ln = (ys >= a) & (ys < b)
        c = np.median(cr[ln], axis=0)                              # (W, 3)
        l = np.median(L[ln], axis=0)
        sg = max(1.0, 12.0 * s)
        return cv2.GaussianBlur(c[None].astype(np.float32), (0, 0), sigmaX=sg, sigmaY=0.1)[0], float(np.median(l))
    c_tap, L_tap = cor_linhas(*q["tapete"])
    c_tra, L_tra = cor_linhas(*q["trav"])
    L_beira = 0.88 * L_tap
    t = np.clip((L_tra - L) / max(L_tra - L_beira, 1.0), 0, 1)[..., None]
    alvo = L[..., None] * (t * c_tap[None] + (1 - t) * c_tra[None])
    w = G._pena(jan, s, o, q["faixa"], "tb", 0.6)
    for a, b in q["poltronas"]:
        w = w * (1 - V.cob([V.ret(a, y0 - 1, b, y1 + 1)], jan, s, o))
    w = cv2.GaussianBlur(w, (0, 0), max(0.5, 0.4 * s))
    return _por(img, jan, reg * (1 - w[..., None]) + alvo * w[..., None])


# ----------------------------------------------------------------------------------------------------------------------
# Obs. do item 45 (as duas poltronas de cima do living, sobre a beira de cima do tapete): em volta do encosto, no
# travertino, um contorno cinza serrilhado, um calombo cinza no alto da poltrona da esquerda (2036,3 a 2039,8 x 1042,5
# a 1044,4) e tracinhos cinza deitados (y≈1046,5: 2020 a 2025 e 2045 a 2048; 2093 a 2097); na beira do tapete, junto
# dos lados das poltronas, manchas cinza. Em volta de cada poltrona, o travertino é refeito na textura do piso
# (`_trav`) até a beira do tapete (y 1048,8) e, dali para baixo, a beira do tapete é a das mesmas linhas `dx` unidades
# ao lado (limpa); a poltrona (o couro: R - B acima de 44) fica por cima, com a beira alisada, e só a sombra de
# contato curta e macia (`BT.SOMBRAS["baixa"]`, a do assento baixo).
POLTRONAS = [dict(zona=(2013.0, 1038.0, 2059.0, 1053.5), dx=-50.0), dict(zona=(2085.0, 1038.0, 2130.0, 1053.5), dx=50.0)]
POLTRONA = dict(sat=44.0, beira=1048.8, lados="ltr", pena=2.0, alisa=0.6, sombras=BT.SOMBRAS["baixa"])


def poltronas_estar(img, s=1.0, o=(0.0, 0.0), q=POLTRONAS, p=POLTRONA):
    for pq in q:
        z = pq["zona"]
        jan, reg = _reg(img, s, o, (z[0] - 8, z[1] - 8, z[2] + 8, z[3] + 10), folga=2)
        xs, ys = V.coords(jan, s, o)
        dentro = V.cob([V.ret(*z)], jan, s, o)
        busca = V.cob([V.ret(z[0], z[1], z[2], z[3] + 10)], jan, s, o) > 0.5
        a, cor = _peca(reg, s, p["sat"], busca, p["alisa"], True, 0.0, 0.6, 0.35)
        limpo = (dentro < 0.01) & (ys[:, None] < p["beira"] - 0.5) & (np.linalg.norm(
            reg - np.float32((194.4, 213.2, 228.2)), axis=2) < 30.0)
        trav, _ = _trav(img, s, o, jan, limpo)
        fon = _desloc(img, jan, s, (pq["dx"], 0.0))
        t = np.clip((ys - p["beira"]) * s / max(0.6 * s, 1.0) + 0.5, 0, 1)[:, None, None]
        fundo = trav * (1 - t) + fon * t
        fundo = fundo * _sombra(a, s, p["sombras"])[..., None]
        novo = cor * a[..., None] + fundo * (1 - a[..., None])
        w = G._pena(jan, s, o, z, p["lados"], p["pena"])
        img = _por(img, jan, reg * (1 - w[..., None]) + novo * w[..., None])
    return img


# ----------------------------------------------------------------------------------------------------------------------
# Obs. do item 45 (a mesinha redonda de freijó entre as poltronas de cima, 2061,8 a 2082,9 x 1054,8 a 1075,4): uma
# emenda deitada no meio do tampo (a linha escura em y≈1064,2 com a clara logo abaixo; nas finais, a linha 1064), que
# passa para o tapete à direita (2083 a 2089). No tampo, as linhas 1063,2 a 1065,4 (por dentro da beira do círculo)
# recebem as do próprio tampo 2,6 unidades acima (os veios são deitados); no tapete, a trama 3 unidades abaixo; na
# beira, o tampo girado (o degrau do contorno sai).
MESINHA = dict(centro=(2072.32, 1065.3), raio=10.45, faixa=(1062.9, 1065.6), giro=17.0, anel=1.8,
               miolo=((2063.0, 1062.9, 2081.7, 1065.6), (0.0, -2.6)), tapete=((2084.0, 1062.9, 2090.0, 1065.6), (0.0, 3.0)))


def mesinha_estar(img, s=1.0, o=(0.0, 0.0), q=MESINHA):
    """No miolo do tampo, as linhas 2,6 u acima; no tapete à direita, a trama 3 u abaixo; junto da beira do círculo (o
    filete e o tapete rente a ele), o próprio tampo girado `giro` graus em volta do centro para o lado de cima (a mesma
    distância do centro: o filete e a beira redonda continuam os de cima da emenda)."""
    r, d = q["tapete"]
    img = _copia(img, s, o, r, d, "trb", 0.7)
    r, d = q["miolo"]
    img = _copia(img, s, o, r, d, "lrtb", 0.8)
    cx, cy = q["centro"]
    R, A = q["raio"], q["anel"]
    y0, y1 = q["faixa"]
    jan, reg = _reg(img, s, o, (cx - R - A - 1, y0 - 1, cx + R + A + 1, y1 + 1), folga=2)
    X0, Y0, X1, Y1 = jan
    xs, ys = V.coords(jan, s, o)
    XX, YY = np.meshgrid(xs, ys)
    dx, dy = XX - cx, YY - cy
    rr = np.hypot(dx, dy)
    f = np.radians(q["giro"])
    sg = np.where(dx < 0, 1.0, -1.0)                 # à esquerda gira no sentido que sobe; à direita, no outro
    c, sn = np.cos(f), np.sin(f) * sg
    sx_ = cx + dx * c - dy * sn
    sy_ = cy + dx * sn + dy * c
    mx = ((sx_ - o[0]) * s - 0.5).astype(np.float32)
    my = ((sy_ - o[1]) * s - 0.5).astype(np.float32)
    fon = cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    perto = np.clip(1 - (np.abs(rr - R) - A) / 0.6, 0, 1)
    w = perto * G._pena(jan, s, o, (cx - R - A - 1, y0, cx + R + A + 1, y1), "tb", 0.7)
    return _por(img, jan, reg * (1 - w[..., None]) + fon * w[..., None])


# ----------------------------------------------------------------------------------------------------------------------
# Obs. do item 43 (as portas de vidro da sala íntima, na parede de cima): a folha da esquerda (1453,2 a 1552,1 x 1222,3 a
# 1224,6 no 12K; na final, as colunas 1453 a 1551 e as linhas 1223 e 1224) está azul, mas sem o contorno preto fino das
# folhas vizinhas (a da direita: o fio preto de 0,7 unidade em volta, e na final uma linha preta inteira em cima e
# embaixo). A folha ganha o mesmo contorno, por fora do vidro (o vidro fica inteiro), no preto medido no fio da folha
# vizinha: no 12K, de 0,7 unidade; na final, de 1 px (as linhas 1222 e 1225 e as colunas das pontas).
FOLHA_INTIMA = dict(caixa=((1453.0, 1222.0, 1552.0, 1226.0), (1453.2, 1222.75, 1552.1, 1225.8)), larg=(1.0, 0.7),
                    vizinha=(1570.0, 1218.6, 1600.0, 1221.0))


def folha_intima(img, s=1.0, o=(0.0, 0.0), q=FOLHA_INTIMA):
    k = 0 if s < 2.0 else 1
    x0, y0, x1, y1 = q["caixa"][k]
    e = q["larg"][k]
    jan, reg = _reg(img, s, o, q["vizinha"], folga=0)
    L = reg.mean(2)
    preto = np.median(reg[L <= np.percentile(L, 8)], axis=0)
    jan, reg = _reg(img, s, o, (x0, y0, x1, y1), folga=2)
    a = np.clip(V.cob([V.ret(x0, y0, x1, y1)], jan, s, o) - V.cob([V.ret(x0 + e, y0 + e, x1 - e, y1 - e)], jan, s, o),
                0, 1)
    return _por(img, jan, reg * (1 - a[..., None]) + preto[None, None] * a[..., None])


# ----------------------------------------------------------------------------------------------------------------------
# Os dois vasos do hall (Obs. do item 66 e a varredura): em volta de cada vaso, um halo claro chapado (sem os veios do
# travertino), com a beira serrilhada e um tracinho escuro solto (à esquerda do vaso de baixo, x≈2369), da parede até a
# ponta de parede com o ripado; embaixo da ponta de parede de cima, a mancha cinza sob o ripado da esquerda (2426,6 a
# 2431 x 977,8 a 980,8) e o dentinho escuro sob o da direita. O travertino em volta é refeito na textura do piso
# (`_trav`); o vaso (o disco medido, de raio 23,3 e 23,6) e as folhas (o verde, também as que passam da borda) ficam
# por cima, com a sombra curta e macia dos móveis (`BT.SOMBRAS["movel"]`); as paredes, o ripado e a faixa clara da ponta
# da parede ficam como estão (e fazem a mesma sombra curta).
VASOS = [dict(zona=(2349.0, 912.5, 2452.0, 993.0), lados="lrb", disco=(2396.3, 940.6, 23.3),
              fora=([(2330.0, 880.0, 2470.0, 912.5), (2426.15, 900.0, 2445.45, 978.1), (2430.2, 977.0, 2440.7, 980.0)],
                    [(2330.0, 880.0, 2470.0, 912.5), (2426.7, 900.0, 2444.85, 978.3), (2430.2, 977.0, 2440.7, 979.4)]),
              sombra_ret=[(2426.4, 912.5, 2445.0, 978.2)]),
         dict(zona=(2362.0, 1122.0, 2452.0, 1200.6), lados="ltr", disco=(2397.2, 1170.7, 23.6),
              fora=([(2330.0, 1200.6, 2470.0, 1230.0), (2426.15, 1129.0, 2445.45, 1215.0), (2430.2, 1127.9, 2440.7, 1130.0)],
                    [(2330.0, 1200.6, 2470.0, 1230.0), (2426.7, 1129.2, 2444.85, 1215.0), (2430.2, 1128.3, 2440.7, 1130.0)]),
              sombra_ret=[(2426.4, 1129.1, 2445.0, 1215.0)])]
VASO = dict(sat=6.0, verde=True, alisa=0.5, fecha=0.8, pena=3.0, sombras=BT.SOMBRAS["movel"])


def vasos_hall(img, s=1.0, o=(0.0, 0.0), q=VASOS):
    for v in q:                                    # (as faces das paredes, em par: final, 12K)
        img = _pecas_trav(img, s, o, dict(VASO, **dict(v, fora=v["fora"][0 if s < 2.0 else 1])))
    return img


# ----------------------------------------------------------------------------------------------------------------------
# Restos pequenos no travertino junto a portas (refeito na textura do piso, `_trav`, no retângulo, com a beira do lado
# da peça fechada e as outras macias):
# - Obs. do item 63 (a porta de correr do hall, folha 2314 a 2463 x 1095,5 a 1100,2): logo abaixo do meio da folha, a
#   marca cinza fantasma (2391 a 2396 x 1100,3 a 1101,8; na final, a linha 1101).
# - Obs. do item 68 (o vão da adega, 2431 a 2441 x 703,6 a 766,6): na beira do travertino junto ao vão (x 2429,3 a
#   2430,7), os tracinhos cinza deitados (y≈727, 740, 747, 753 a 764). O vão e a soleira (com as manchinhas claras) não
#   entram (outra correção cuida das soleiras).
# Os retângulos vão em par (final, 12K): a beira da peça difere um pouco entre os dois.
TRAV_RESTOS = {"fantasma_hall": (((2388.5, 1101.0, 2399.5, 1105.0), (2388.5, 1100.8, 2399.5, 1105.0)), "lrb"),
               "tracos_adega": (((2424.5, 697.0, 2431.0, 766.4), (2424.5, 697.0, 2430.45, 766.6)), "lt")}


def _trav_ret(img, s, o, nome, q=TRAV_RESTOS):
    zs, lados = q[nome]
    z = zs[0 if s < 2.0 else 1]
    return _pecas_trav(img, s, o, dict(zona=z, lados=lados, pena=2.0, sat=999.0))


def fantasma_hall(img, s=1.0, o=(0.0, 0.0)):
    return _trav_ret(img, s, o, "fantasma_hall")


def tracos_adega(img, s=1.0, o=(0.0, 0.0)):
    return _trav_ret(img, s, o, "tracos_adega")


# ----------------------------------------------------------------------------------------------------------------------
# Obs. do item 44 (o refrigerador inox da biblioteca do gourmet): o tiquinho branco na moldura de cima (1648,6 a 1649,6
# x 476,3 a 478): a moldura (deitada) de 4 unidades à direita, nas mesmas linhas.
TIQUE_GELADEIRA = ((1646.8, 475.2, 1651.4, 478.8), (4.6, 0.0))


def tique_geladeira(img, s=1.0, o=(0.0, 0.0), q=TIQUE_GELADEIRA):
    r, d = q
    return _copia(img, s, o, r, d, "lr", 0.5)


# ----------------------------------------------------------------------------------------------------------------------
# Obs. do item 77 (a parede de cima do banho gourmet, 1556 a 1591,5): a beira de baixo da parede (y≈372,9 no 12K e
# 373,3 na final A) tem dentes e pontinhos escuros serrilhados para dentro do granito. A beira fica reta: até ela, a
# parede de 2,5 unidades acima; depois dela, o granito de 2,2 unidades abaixo (a face nítida pela cobertura). Onde a
# folha preta da porta está desenhada junto da parede (a final B), nada muda (a porta é de outra correção).
PAREDE_GOURMET = dict(x=(1556.2, 1591.4), face=(373.3, 372.9))


def _aresta_h(img, s, o, x0, x1, y, antes, depois, d_antes, d_depois, pena=0.5):
    """A face reta de parede na linha y (de x0 a x1): a faixa de `antes` unidades acima recebe a imagem `d_antes`
    unidades acima (a parede), a de `depois` abaixo a de `d_depois` abaixo (o piso), com a borda nítida pela
    cobertura; as pontas com a emenda suave."""
    r = (x0, y - antes, x1, y + depois)
    jan, reg = _reg(img, s, o, r, folga=2)
    A, B = _desloc(img, jan, s, (0.0, d_antes)), _desloc(img, jan, s, (0.0, d_depois))
    c = V.cob([V.ret(x0 - 5, y - antes - 5, x1 + 5, y)], jan, s, o)[..., None]
    a = G._pena(jan, s, o, r, "lr", pena)[..., None]
    return _por(img, jan, reg * (1 - a) + (A * c + B * (1 - c)) * a)


def parede_gourmet(img, s=1.0, o=(0.0, 0.0), q=PAREDE_GOURMET):
    x0, x1 = q["x"]
    y = q["face"][0 if s < 2.0 else 1]
    jan, reg = _reg(img, s, o, (x0 + 6, y - 1.5, x1 - 2, y + 0.5), folga=0)
    if reg.mean(2).min() < 45:                     # a folha preta da porta (final B): fica
        return img
    return _aresta_h(img, s, o, x0, x1, y, 1.0, 1.6, -2.5, 2.2)


# ----------------------------------------------------------------------------------------------------------------------
# Item 3 (a suíte 3/escritório, o tapete de 2307,3 a 2486,6 x 1366,3 a 1484,6, com a beira creme de ~2,2 unidades;
# o miolo já refeito em `terreo_casad_3011c.tapete_s3`, menos o canto sob a mesinha redonda):
# 1. A beira de cima, junto do braço esquerdo do sofá (2318 a 2340,5, as linhas 1366 a 1369): escurece até um cinza
#    azulado colado no sofá (como uma sombra que só pega a beira). Recebe a própria beira limpa logo à esquerda (2310,8
#    a 2318,6, longe da beira em pé da ponta), nas mesmas linhas, refletida em vaivém (a beira é deitada).
# 2. O canto entre o braço direito do sofá (2458,8) e a beira da direita do tapete (2484,45), de 1366,3 a 1400: em vez
#    do tapete, um remendo cinza azulado chapado com uma linha escura em pé (x≈2462) e a emenda mole embaixo (y≈1399,5),
#    e uma tira clara em pé junto ao sofá. O miolo do tapete é tecido de novo (image quilting da trama limpa do mesmo
#    tapete, a mesma fonte de `tapete_s3`) no tom do tapete logo abaixo; a beira de cima é a mesma beira limpa (146
#    unidades à esquerda, nas mesmas linhas). A mesinha redonda de nogueira (o tampo escuro e o friso claro em volta)
#    fica por cima, como está, com a sombra curta e macia dos móveis (`BT.SOMBRAS["movel"]`) no tapete novo.
TAPETE_S3_BEIRA = dict(faixa=(2318.0, 1365.6, 2340.5, 1369.4), fonte=(2310.8, 2318.6))
CANTO_S3 = dict(zona=(2458.8, 1366.3, 2484.45, 1401.5), lados="b", pena=1.5, fonte=(2392.0, 1409.0, 2440.0, 1425.0),
                beira=((2458.8, 1365.6, 2470.0, 1369.4), (-146.0, 0.0)), anel=(2440.0, 1401.5, 2484.0, 1412.0),
                mesa=(2481.9, 1371.3, 18.6), friso=0.9)


def _vaivem_x(img, s, o, r, fonte, pena=0.5):
    """A faixa r (deitada) recebe as mesmas linhas da `fonte` (x0, x1) refletidas em vaivém ao longo dela (sem emenda:
    o material deitado continua), com a emenda suave na ponta da esquerda."""
    jan, reg = _reg(img, s, o, r, folga=2)
    X0, Y0, X1, Y1 = jan
    xs, _ = V.coords(jan, s, o)
    f0, f1 = fonte
    L = f1 - f0
    u = np.mod(xs - f0, 2 * L)
    xf = f0 + np.where(u < L, u, 2 * L - u)
    cols = np.clip(np.round((xf - o[0]) * s - 0.5).astype(int), 0, img.shape[1] - 1)
    fon = img[Y0:Y1][:, cols].astype(np.float32)
    a = G._pena(jan, s, o, r, "l", pena)
    return _por(img, jan, reg * (1 - a[..., None]) + fon * a[..., None])


def tapete_s3_canto(img, s=1.0, o=(0.0, 0.0), q=CANTO_S3):
    img = _vaivem_x(img, s, o, TAPETE_S3_BEIRA["faixa"], TAPETE_S3_BEIRA["fonte"])
    z = q["zona"]
    jan, reg = _reg(img, s, o, (z[0] - 3, z[1] - 8, z[2] + 15, z[3] + 12), folga=2)
    Hh, W = reg.shape[:2]
    xs, ys = V.coords(jan, s, o)
    # a mesinha: o tampo escuro (dentro do círculo medido: a linha escura em pé ao lado fica de fora) e o friso claro
    # em volta (`friso` u)
    cx, cy, rmax = q["mesa"]
    perto = (np.hypot(xs[None, :] - cx, ys[:, None] - cy) < rmax)
    L, sat = reg.mean(2), reg[..., 2] - reg[..., 0]
    tampo = ((L < 115) & (sat > 30) & perto).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(tampo, 8)
    if n > 1:
        tampo = (lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
    from scipy import ndimage
    tampo = ndimage.binary_fill_holes(tampo).astype(np.uint8)
    mesa = cv2.dilate(tampo, _disco(q["friso"], s))
    lisa = cv2.GaussianBlur(mesa.astype(np.float32), (0, 0), max(0.8, 0.5 * s))
    a = cv2.GaussianBlur((lisa > 0.5).astype(np.float32), (0, 0), max(0.5, 0.28 * s))
    # o tapete novo: a trama tecida, no tom do tapete logo abaixo (o anel); a beira de cima, a mesma beira limpa
    T = TH._quilt_cru(img, s, o, q["fonte"], Hh, W, semente=3012, p=9.0)
    anel = V.cob([V.ret(*q["anel"])], jan, s, o) > 0.99
    sg = 4.0 * s
    Tl = cv2.GaussianBlur(T, (0, 0), sg)
    num = cv2.GaussianBlur(np.where(anel[..., None], reg, 0), (0, 0), sg)
    den = cv2.GaussianBlur(anel.astype(np.float32), (0, 0), sg)[..., None]
    razao = (num / np.maximum(den, 1e-4)) / np.maximum(Tl, 1.0)
    g_anel = np.median(razao[anel & (den[..., 0] > 0.3)], axis=0)
    c = 0.08
    novo = T * (razao * den + g_anel[None, None] * c) / (den + c)
    rb, db = q["beira"]
    b = V.cob([V.ret(*rb)], jan, s, o)[..., None]
    novo = novo * (1 - b) + _desloc(img, jan, s, db) * b
    novo = novo * _sombra(a, s, BT.SOMBRAS["movel"])[..., None]
    w = np.maximum(G._pena(jan, s, o, z, q["lados"], q["pena"]), b[..., 0]) * (1 - a)
    return _por(img, jan, reg * (1 - w[..., None]) + novo * w[..., None])


# ----------------------------------------------------------------------------------------------------------------------
# Obs. dos itens 58 e 78 (o L de ripado de nogueira por fora das folhas de vidro da suíte master): na junta entre o fio
# escuro do ripado em pé (até x≈628) e a faixa creme ao lado, tracinhos cinza e pontinhos brancos soltos, um a cada 2 a
# 3 unidades (x 628 a 628,6, y 1334 a 1468). A junta é reta e igual de alto a baixo: as colunas dela recebem, px a px,
# a mediana da própria coluna em 7 unidades em pé (os tracinhos, curtos e esparsos, saem; o fio e a beira do creme
# ficam). A faixa creme (é a soleira do vão) e o canto de cima dela ficam para a correção das soleiras.
JUNTA_L = dict(faixa=(627.75, 1334.5, 628.75, 1468.5), altura=7.0)


def junta_l_master(img, s=1.0, o=(0.0, 0.0), q=JUNTA_L):
    x0, y0, x1, y1 = q["faixa"]
    jan, reg = _reg(img, s, o, (x0, y0 - q["altura"], x1, y1 + q["altura"]), folga=1)
    k = max(3, int(q["altura"] * s) | 1)
    med = np.stack([_mediana_y(reg[..., c], k) for c in range(3)], 2).astype(np.float32)
    a = G._pena(jan, s, o, q["faixa"], "tb", 1.0)
    return _por(img, jan, reg * (1 - a[..., None]) + med * a[..., None])


def _mediana_y(canal, k):
    """A mediana de cada px na própria coluna, numa janela de k px em pé."""
    from scipy import ndimage
    return ndimage.median_filter(canal, size=(k, 1), mode="nearest")


# ----------------------------------------------------------------------------------------------------------------------
# Item 2 (o vinílico da suíte master em volta das poltronas e da mesinha): as emendas curvas de um remendo redondo
# antigo — à direita das poltronas, em x≈745 a 754 de y 1430 a 1500 (e a curva de baixo, até 737 x 1500), e à esquerda,
# junto da cortina, em 650 a 670 x 1470 a 1510 —, onde as réguas de dentro e as de fora não casam. O vinílico é refeito
# régua por régua, na faixa inteira entre a cortina e o tapete (649 a 769), das juntas deitadas de ~1445 às de ~1513
# (as beiras da faixa nas juntas das réguas, medidas em cada imagem): cada linha recebe a mesma fileira de réguas de
# um múltiplo inteiro do passo das réguas acima (o deslocamento achado pela correlação das juntas na faixa limpa à
# direita, entre a emenda e o tapete), no tom do lugar (a razão lenta); as peças (as poltronas, a mesinha de nogueira,
# a cortina e o tapete: o que não tem a cor do vinílico) ficam como estão; junto dos móveis fica o px de antes até
# 0,7 unidade (o contorno e a sombra macia deles), passando para o piso novo em 2 unidades; junto da cortina, só a
# beira dela (onde a fileira de cima tem a onda da cortina, as mesmas linhas já refeitas 9, 15 ou 21 unidades à
# direita, onde ali não há peça).
VINIL_SM = dict(zona=(649.0, 1445.0, 769.0, 1513.0), faixa=(757.0, 768.0), busca=(-95.0, -55.0), sigma=6.0,
                dx_cortina=(9.0, 15.0, 21.0))


def _juntas(reg, cols, s):
    """O perfil das juntas deitadas (a variação vertical média da luminância nas colunas `cols`), linha a linha."""
    L = reg[:, cols].mean(2)
    g = np.abs(np.diff(L, axis=0)).mean(1)
    return np.concatenate([g, g[-1:]])


def vinilico_sm(img, s=1.0, o=(0.0, 0.0), q=VINIL_SM):
    z = q["zona"]
    b0, b1 = q["busca"]
    jan, reg = _reg(img, s, o, (z[0], z[1] + b0 - 4, z[2], z[3] + 4), folga=2)
    X0, Y0, X1, Y1 = jan
    xs, ys = V.coords(jan, s, o)
    cols = (xs >= q["faixa"][0]) & (xs < q["faixa"][1])
    g = _juntas(reg, cols, s)
    gz = g - cv2.GaussianBlur(g[:, None], (0, 0), sigmaX=0.1, sigmaY=3.0 * s)[:, 0]
    # as beiras de cima e de baixo nas juntas mais perto das pedidas
    def junta(y, r=3.0):
        sel = np.where(np.abs(ys - y) <= r)[0]
        return float(ys[sel[np.argmax(gz[sel])]] + 0.5 / s)
    yt, yb = junta(z[1]), junta(z[3])
    # o deslocamento (múltiplo do passo das réguas): a correlação das juntas da faixa limpa
    lin = (ys >= yt) & (ys < yb)
    a = gz[lin] - gz[lin].mean()
    melhor, D = -2.0, int(round(-70.0 * s))
    for d in range(int(b0 * s), int(b1 * s) + 1):
        idx = np.where(lin)[0] + d
        if idx.min() < 0:
            continue
        bb = gz[idx] - gz[idx].mean()
        c = float((a * bb).sum() / np.sqrt((a * a).sum() * (bb * bb).sum() + 1e-9))
        if c > melhor:
            melhor, D = c, d
    fon = _desloc(img, jan, s, (0.0, D / s))
    # as peças: o que não tem a cor do vinílico (o couro claro, a nogueira escura, a cortina, o tapete)
    L, sat = reg.mean(2), reg[..., 2] - reg[..., 0]
    vin = (sat > 58) & (L > 100) & (L < 185)
    nao = (~vin).astype(np.uint8)
    nao = cv2.morphologyEx(nao, cv2.MORPH_OPEN, _disco(0.5, s))
    from scipy import ndimage
    nao = ndimage.binary_fill_holes(cv2.morphologyEx(nao, cv2.MORPH_CLOSE, _disco(0.8, s))).astype(np.uint8)
    # perto dos móveis fica o px de antes (o contorno e a sombra macia deles), passando para o piso novo em 2 unidades;
    # junto da cortina (cinza, sem cor), só a beira dela
    nao = (cv2.GaussianBlur(nao.astype(np.float32), (0, 0), max(0.6, 0.5 * s)) > 0.5).astype(np.uint8)
    cortina = nao * ((cv2.GaussianBlur(sat, (0, 0), max(0.6, 0.5 * s)) < 30) | (xs[None, :] < z[0] + 6)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(nao, 8)
    cort_ids = np.unique(lab[cortina > 0])
    cort = np.isin(lab, cort_ids[cort_ids > 0]).astype(np.uint8)
    movel = nao * (1 - cort)
    d_mov = cv2.distanceTransform((1 - movel).astype(np.uint8), cv2.DIST_L2, 5) / s
    d_cor = cv2.distanceTransform((1 - cort).astype(np.uint8), cv2.DIST_L2, 5) / s
    perto = np.minimum(np.clip((d_mov - 0.7) / 2.0, 0, 1), np.clip((d_cor - 0.3) / 0.8, 0, 1)).astype(np.float32)
    # o tom do lugar: a razão lenta entre o vinílico daqui e o da fonte
    vf = (fon[..., 2] - fon[..., 0] > 58) & (fon.mean(2) > 100) & (fon.mean(2) < 185)
    ok = (vin & vf).astype(np.float32)
    sg = q["sigma"] * s
    ganho = cv2.GaussianBlur(reg * ok[..., None], (0, 0), sg) / np.maximum(
        cv2.GaussianBlur(fon * ok[..., None], (0, 0), sg), 1e-3)
    ganho = np.clip(ganho, 0.8, 1.25)
    novo = fon * ganho
    fonte_ok = cv2.GaussianBlur(cv2.erode(vf.astype(np.uint8), _disco(0.6, s)).astype(np.float32), (0, 0),
                                max(0.5, 0.4 * s))          # (onde a fonte tem peça, a cortina de cima, fica o de antes)
    zona = G._pena(jan, s, o, (z[0], yt, z[2], yb), "tb", 0.8) * perto
    w = zona * fonte_ok
    out = reg * (1 - w[..., None]) + novo * w[..., None]
    # onde a fonte tem a cortina (as ondas dela não casam), as mesmas linhas já refeitas à direita (a primeira das
    # distâncias `dx_cortina` em que ali é vinílico, sem peça)
    falta = zona * (1 - fonte_ok)
    for dxc in q["dx_cortina"]:
        D2 = int(round(dxc * s))
        lado = np.concatenate([out[:, D2:], np.repeat(out[:, -1:], D2, axis=1)], 1)
        nao_l = np.concatenate([nao[:, D2:], np.repeat(nao[:, -1:], D2, axis=1)], 1)
        ok_l = cv2.GaussianBlur((1 - cv2.dilate(nao_l, _disco(0.8, s))).astype(np.float32), (0, 0), max(0.5, 0.4 * s))
        w2 = falta * ok_l
        out = out * (1 - w2[..., None]) + lado * w2[..., None]
        falta = falta * (1 - ok_l)
    return _por(img, jan, out)


# ======================================================================================================================
# o retângulo de registro de cada correção no 12K (a janela que se mexe pode ser maior)
ITENS = {"rotulo_banho2": (1990.0, 1540.0, 2160.0, 1720.0), "descoberta": (2150.0, 560.0, 2400.0, 700.0),
         "jantar": (1850.0, 700.0, 2050.0, 1000.0), "aparador": (1990.0, 760.0, 2130.0, 960.0),
         "tapete_estar": (1900.0, 990.0, 2260.0, 1110.0), "poltronas_estar": (1940.0, 1000.0, 2200.0, 1110.0),
         "mesinha_estar": (2000.0, 1020.0, 2140.0, 1110.0), "folha_intima": (1420.0, 1180.0, 1620.0, 1260.0),
         "vasos_hall": (2330.0, 890.0, 2480.0, 1230.0), "fantasma_hall": (2300.0, 1040.0, 2480.0, 1160.0),
         "tracos_adega": (2360.0, 650.0, 2480.0, 800.0), "tique_geladeira": (1580.0, 420.0, 1720.0, 540.0),
         "parede_gourmet": (1490.0, 330.0, 1640.0, 420.0), "tapete_s3_canto": (2290.0, 1330.0, 2500.0, 1490.0),
         "junta_l_master": (580.0, 1300.0, 700.0, 1500.0), "vinilico_sm": (620.0, 1340.0, 800.0, 1540.0)}
JANELA = {}
SO_B = set()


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
