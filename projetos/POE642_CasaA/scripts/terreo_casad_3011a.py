"""Casa D Térreo, 30/11 (a): a ala norte e de serviço (y < 740) — os PARCIAIS e as Obs. da conferência no 12K B.

A conferência (`conf_cd/resultado_T_001-040.md`, `resultado_T_041-079.md`, `resultado_D_regras.md`) achou estes restos
no banho gourmet, no gourmet, na cozinha, no louceiro e na despensa, na área de serviço, na área descoberta, no WC DCE,
no DCE, no abrigo de GÁS, nas floreiras do norte e na garagem; cada função abaixo é um deles (o detalhe de cada uma
está no comentário junto dela):

- **wc_dce** (itens 5 e 70-2): o fantasma da bacia antiga sob o rótulo do WC DCE e a mancha bege no pé do batente.
- **dce** (item 70-3): o risco solto da folha antiga, o pontinho, a mancha marrom junto à parede e a emenda deitada
  do piso de madeira do DCE.
- **trilho_dce** (item 39, obs.): o trilho dos cabides do DCE, de azul para o metálico dos outros closets.
- **cama_dce** (item 40): o contorno da cama do DCE (o pé reto, sem bolinhas; o lado direito igual ao esquerdo).
- **piso_banho_gourmet** (itens 55 e 73; item 26, obs.): a faixa de piso clonado do banho gourmet.
- **banho_gourmet** (R22; itens 26 e 75, obs.): a bacia Carrara da biblioteca, as faixas dos dois lados do armário e a
  placa do chuveiro sobre a parede.
- **banquetas_gourmet** (item 38, R17, R23-c): o deck contínuo sob as banquetas, cada uma com a sombra curta.
- **cooktop_gourmet** (item 60): o fantasma do retângulo técnico em volta do cooktop.
- **parede_cozinha** (item 27, obs.; R26): a ponta da parede de baixo da cozinha, reta, com a folha encostada.
- **aparador** (item 36, obs.): os fios do desenho antigo e o halo da peça de nogueira junto à área descoberta.
- **x_descoberta** (R8, R19-f, item 70-4): o X da área descoberta (um só, fino, cinza claro), sem a linha em pé, sem as
  pontas brancas e sem o fio escuro na entrada.
- **louceiro_despensa** (itens 61 e 70-1): a face da parede atrás das folhas, a folha da despensa e o piso.
- **maquinas_servico** (R22): as lavadoras da biblioteca, como na Casa A Térreo.
- **bancada_servico** (item 52): a faixa mosqueada na frente da bancada dos tanques.
- **porta_garagem** (itens 64 e 70-5; item 22, obs.): a folha da porta da área de serviço para a garagem, as pontas
  da parede no vão (com a quina do abrigo de GÁS) e o piso.
- **painel_garagem** (item 69): o painel amadeirado da garagem, sem o toco claro, o filete e os dentes.
- **rotulo_garagem** (R10): o rótulo GARAGEM no piso livre e os lados do tracejado da laje de volta.
- **floreiras_norte** (item 25): as floreiras do norte sem as linhas pretas duplas; as duas folhas das janelas logo
  abaixo com o mesmo contorno fino.

Final (A e B), prancha e 12K A e B (pelo registro local). A final B (`final_rotulos_B.png`) não recebeu, na época, várias
correções que foram à final A e aos 12K: no banho gourmet, no louceiro e na despensa, na porta da área de serviço para a
garagem e no painel da garagem ela ainda tem o desenho antigo (a folha branca em pé, as soleiras brancas, o painel
claro); as correções dali (`SEM_FINAL_B`) não vão à final B (vão à final A, à prancha e aos dois 12K). O rótulo da
garagem é movido inteiro, com as próprias letras, e serve às duas versões; `SO_A` e `SO_B` (só de uma versão) ficam
vazios.

  python3 terreo_casad_3011a.py [itens]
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
import terreo_casaa_2511g as G                   # noqa: E402
import um_pav_casaa_2511d as DD                  # noqa: E402
import biblioteca_terreo_casaa_1211 as BT        # noqa: E402
import terreo_casac_2711g as TG                  # noqa: E402

PLANTA = "D_Terreo"
DZ = json.loads((EP.PROJ / "POE642_Book/checklist/dados/doze_k.json").read_text())[PLANTA]
PX_M = 59.70590031258779


# ----------------------------------------------------------------------------------------------------------------------
# auxiliares (tudo em unidades da planta)
def _reg(img, s, o, r, folga=3):
    jan = V.janela(img, r, s, o, folga=folga)
    X0, Y0, X1, Y1 = jan
    return jan, img[Y0:Y1, X0:X1].astype(np.float32)


def _por(img, jan, reg):
    X0, Y0, X1, Y1 = jan
    img[Y0:Y1, X0:X1] = np.clip(np.round(reg), 0, 255).astype(np.uint8)
    return img


def _xy(jan, s, o):
    xs, ys = V.coords(jan, s, o)
    return np.meshgrid(xs, ys)


def _luz(reg, TT, ok, s, sig=6.0, tol=0.08):
    """A luz do piso (a razão imagem/textura) medida nos px `ok`, alisada e estendida para os vizinhos."""
    r_ = reg.mean(2) / np.maximum(TT.mean(2), 1.0)
    h, e = np.histogram(r_[ok], bins=80, range=(0.6, 1.4))
    h = np.convolve(h, np.ones(5) / 5, mode="same")
    med = float(e[np.argmax(h)] + (e[1] - e[0]) / 2)
    ok = ok & (np.abs(r_ - med) < tol)
    num = cv2.GaussianBlur(np.where(ok, r_, 0).astype(np.float32), (0, 0), sig * s)
    den = cv2.GaussianBlur(ok.astype(np.float32), (0, 0), sig * s)
    return np.where(den > 1e-3, num / np.maximum(den, 1e-3), med).astype(np.float32)


def _sombra(al, s, sombras):
    """O fator (0..1) da sombra das peças (alfa `al`) no piso, como em `BT.pousar`."""
    f = np.ones(al.shape, np.float32)
    for sh in sombras:
        a_s = cv2.GaussianBlur(al, (0, 0), max(0.3, sh["sig"] * PX_M * s))
        Ms = np.float32([[1, 0, sh["dx"] * PX_M * s], [0, 1, sh["dy"] * PX_M * s]])
        a_s = cv2.warpAffine(a_s, Ms, (al.shape[1], al.shape[0]))
        f *= 1 - sh["forca"] * a_s
    return f


def _rets(jan, s, o, rets):
    return np.clip(V.cob([V.ret(*r) for r in rets], jan, s, o), 0, 1) if rets else 0.0


def _copias(img, s, o, lista, pena=0.5):
    """Cada (retângulo, (dx, dy), lados): o retângulo recebe os px a (dx, dy) unidades, com a emenda suave nos lados."""
    for r, d, lados in lista:
        img = TG._desloc(img, s, o, [(r, lados)], d) if pena == 0.5 else _desloc_p(img, s, o, r, d, lados, pena)
    return img


def _desloc_p(img, s, o, r, d, lados, pena):
    jan = V.janela(img, r, s, o, folga=2)
    X0, Y0, X1, Y1 = jan
    dx, dy = int(round(d[0] * s)), int(round(d[1] * s))
    reg = img[Y0:Y1, X0:X1].astype(np.float32)
    fon = img[Y0 + dy:Y1 + dy, X0 + dx:X1 + dx].astype(np.float32)
    a = G._pena(jan, s, o, r, lados, pena)[..., None]
    return _por(img, jan, reg * (1 - a) + fon * a)


def _piso(img, s, o, zona, fonte, ok_fn, alvo_fn=None, sig=4.0, tol=0.08, semente=3011, folga=6.0):
    """O piso de novo onde alvo_fn(X, Y, reg) (0..1; padrão: o retângulo `zona`): a trama da amostra `fonte`
    (quilting) na luz medida nos px ok_fn(X, Y, reg) em volta (alisada em `sig` unidades)."""
    x0, y0, x1, y1 = zona
    jan, reg = _reg(img, s, o, (x0 - folga, y0 - folga, x1 + folga, y1 + folga), folga=2)
    Hh, W = reg.shape[:2]
    X, Y = _xy(jan, s, o)
    TT = G._quilt(img, s, o, fonte, Hh, W, semente=semente)
    ok = ok_fn(X, Y, reg)
    novo = TT * _luz(reg, TT, ok, s, sig=sig, tol=tol)[..., None]
    k = alvo_fn(X, Y, reg) if alvo_fn is not None else G._pena(jan, s, o, zona, "ltrb", 0.8)
    out = reg * (1 - k[..., None]) + novo * k[..., None]
    return _por(img, jan, out)


def _linhas(img, s, o, zona, colunas, lados="lr", pena=1.0):
    """Cada linha da zona recebe a mediana da própria linha nas colunas limpas [(x0, x1), ...] (uma parede, uma
    faixa ou uma aresta que corre deitada: o mesmo perfil de ponta a ponta)."""
    x0, y0, x1, y1 = zona
    xa = min([x0] + [c[0] for c in colunas])
    xb = max([x1] + [c[1] for c in colunas])
    jan, reg = _reg(img, s, o, (xa, y0, xb, y1), folga=2)
    X, Y = _xy(jan, s, o)
    col = np.zeros(X.shape[1], bool)
    for c0, c1 in colunas:
        col |= (X[0] > c0) & (X[0] < c1)
    med = np.median(reg[:, col], axis=1)
    k = G._pena(jan, s, o, zona, lados, pena)[..., None]
    return _por(img, jan, reg * (1 - k) + med[:, None, :] * k)


def _colunas(img, s, o, zona, linhas, lados="tb", pena=1.0):
    """Cada coluna da zona recebe a mediana da própria coluna nas linhas limpas [(y0, y1), ...] (o mesmo, em pé)."""
    x0, y0, x1, y1 = zona
    ya = min([y0] + [c[0] for c in linhas])
    yb = max([y1] + [c[1] for c in linhas])
    jan, reg = _reg(img, s, o, (x0, ya, x1, yb), folga=2)
    X, Y = _xy(jan, s, o)
    lin = np.zeros(Y.shape[0], bool)
    for c0, c1 in linhas:
        lin |= (Y[:, 0] > c0) & (Y[:, 0] < c1)
    med = np.median(reg[lin], axis=0)
    k = G._pena(jan, s, o, zona, lados, pena)[..., None]
    return _por(img, jan, reg * (1 - k) + med[None, :, :] * k)


def _letras(reg, z, s=1.0, limiar=130.0, alcance=0.7):
    """As letras escuras (os rótulos) dentro da máscara `z` sobre um piso claro: o alfa (pela luz do piso em volta,
    preenchida por baixo das letras) e a cor delas. Letra: o px mais escuro que `limiar` e a borda até `alcance`
    unidades dele."""
    L = reg.mean(2)
    nucleo = z & (L < limiar)
    e = max(1, int(round(alcance * s)))
    cand = cv2.dilate(nucleo.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * e + 1, 2 * e + 1)))
    Lf = cv2.inpaint(np.clip(L, 0, 255).astype(np.uint8), cand, max(3, int(round(1.5 * s))), cv2.INPAINT_TELEA)
    Lf = cv2.GaussianBlur(Lf.astype(np.float32), (0, 0), max(0.6, 0.8 * s))
    forte = z & (L < 0.5 * limiar)
    cor = np.median(reg[forte], axis=0) if forte.sum() > 10 else np.float32([25, 25, 25])
    Lk = float(cor.mean())
    a = np.clip((Lf - L) / np.maximum(Lf - Lk, 20.0), 0, 1) * (cand > 0) * z
    return a.astype(np.float32), cor.astype(np.float32)


# ----------------------------------------------------------------------------------------------------------------------
# 1. WC DCE (itens 5 e 70-2): sob o rótulo "WC DCE / TÉRREO" sobrava o fantasma da bacia antiga (o trapézio branco e os
#    arcos, a marca e o traço cinza, 2434 a 2462 x 561 a 601). O mármore volta ali (a trama do próprio piso do banho, por quilting de um
#    trecho limpo, na luz do piso em volta) e as letras voltam por cima, nítidas (o alfa medido contra o piso de antes,
#    a cor delas). A mancha bege no pé do batente da porta para o DCE (2473,6 a 2476,2 x 566,8 a 574,3) vira o mármore
#    das linhas de cima, na mesma coluna (a beira da parede segue reta).
WC_DCE = dict(zona=(2434.0, 561.0, 2462.5, 601.0), piso=(2411.5, 527.5, 2476.0, 620.5),
              evitar=[(2438.0, 525.0, 2462.0, 557.5)], fonte=(2416.0, 529.0, 2437.0, 560.0),
              batente=[((2473.4, 566.5, 2476.25, 574.7), (0.0, -8.4), "ltb")])


def wc_dce(img, s=1.0, o=(0.0, 0.0), q=WC_DCE):
    x0, y0, x1, y1 = q["zona"]
    jan, reg = _reg(img, s, o, (x0 - 7, y0 - 7, x1 + 7, y1 + 7), folga=2)
    Hh, W = reg.shape[:2]
    X, Y = _xy(jan, s, o)
    px0, py0, px1, py1 = q["piso"]
    piso = (X > px0) & (X < px1) & (Y > py0) & (Y < py1)
    for a_, b_, c_, d_ in q["evitar"]:
        piso &= ~((X > a_) & (X < c_) & (Y > b_) & (Y < d_))
    al, cor = _letras(reg, piso, s=s)
    TT = G._quilt(img, s, o, q["fonte"], Hh, W, semente=3005)
    dentro = (X > x0) & (X < x1) & (Y > y0) & (Y < y1)
    ok = piso & ~dentro & (al < 0.02)
    novo = TT * _luz(reg, TT, ok, s, sig=4.0, tol=0.05)[..., None]
    novo = novo * (1 - al[..., None]) + cor * al[..., None]
    k = G._pena(jan, s, o, q["zona"], "ltrb", 1.0) * piso
    reg = reg * (1 - k[..., None]) + novo * k[..., None]
    img = _por(img, jan, reg)
    return _copias(img, s, o, q["batente"])



# ----------------------------------------------------------------------------------------------------------------------
# 2. DCE (item 70-3): o risco solto da folha antiga (2489 a 2491,6 x 574,7 a 589,4) e o pontinho escuro ao lado dele viram o
#    piso de madeira da mesma linha, à esquerda (as réguas deitadas seguem; à direita está o rótulo); a mancha marrom no pé da parede de cima, do lado da
#    área de serviço (2483,3 a 2490,3 x 513,9 a 517,4), vira o piso das linhas de cima (a beira da parede fica). A
#    emenda deitada do piso em y ≈ 571,5 (a fileira de réguas de 565,1 a 571,9, de 2487 a 2551, mais escura que as de
#    cima e de baixo, com a junta escura e comprida embaixo) volta ao tom das fileiras vizinhas: cada linha recebe o
#    ganho que leva a média dela à média das vizinhas (a trama e as pontas das réguas ficam; a junta fica um tom abaixo,
#    como as outras).
DCE = dict(copias=[((2489.0, 574.7, 2491.65, 589.4), (-2.7, 0.0), "lrtb"),
                   ((2491.3, 575.1, 2493.0, 577.7), (-2.4, 0.0), "lrtb"),
                   ((2483.3, 513.9, 2490.3, 517.4), (0.0, -4.5), "lrt")],
           faixa=(2487.0, 565.1, 2551.0, 571.9), junta=(570.9, 571.9), viz=((560.1, 564.5), (572.3, 576.5)),
           medir=(2490.0, 2546.0), junta_tom=0.94)


def dce(img, s=1.0, o=(0.0, 0.0), q=DCE):
    img = _copias(img, s, o, q["copias"])
    x0, y0, x1, y1 = q["faixa"]
    (a0, a1), (b0, b1) = q["viz"]
    jan, reg = _reg(img, s, o, (x0 - 1, a0, x1 + 1, b1), folga=1)
    X, Y = _xy(jan, s, o)
    L = reg.mean(2)
    m0, m1 = q["medir"]
    col = (X[0] > m0) & (X[0] < m1)
    alvo = 0.5 * (L[(Y[:, 0] > a0) & (Y[:, 0] < a1)][:, col].mean() + L[(Y[:, 0] > b0) & (Y[:, 0] < b1)][:, col].mean())
    linha = L[:, col].mean(1)
    j0, j1 = q["junta"]
    alvo_l = np.where((Y[:, 0] > j0) & (Y[:, 0] < j1), alvo * q["junta_tom"], alvo)
    g = np.clip(alvo_l / np.maximum(linha, 1.0), 0.8, 1.3)
    k = G._pena(jan, s, o, q["faixa"], "lr", 4.0) * np.clip((Y - y0) * s, 0, 1) * np.clip((y1 - Y) * s, 0, 1)
    ganho = 1 + (g[:, None] - 1) * k
    return _por(img, jan, reg * ganho[..., None])


# ----------------------------------------------------------------------------------------------------------------------
# 3. O trilho dos cabides do armário de baixo do DCE (item 39, obs.): era um fio azul (y ≈ 657); vira o trilho
#    metálico dos outros closets (o tubo claro entre dois fios cinza, 1,9 unidade, medido no closet da suíte 1), de
#    ponta a ponta do armário, por cima dos cabides, como lá.
TRILHO_DCE = dict(x=(2486.4, 2543.4), y=657.5, limpa=(2485.6, 656.75, 2544.3, 658.35), d_limpa=-2.4, ponta=0.35,
                  fios=((-0.95, -0.55), (0.45, 0.85)), tubo=(-0.55, 0.45),
                  cor_fio=(104.0, 113.0, 120.0), cor_tubo=(190.0, 197.0, 203.0))


def trilho_dce(img, s=1.0, o=(0.0, 0.0), q=TRILHO_DCE):
    xa, xb = q["x"]
    c = q["y"]
    img = _copias(img, s, o, [(q["limpa"], (0.0, q["d_limpa"]), "")])
    jan, reg = _reg(img, s, o, (xa, c - 2, xb, c + 2), folga=1)
    a = _rets(jan, s, o, [(xa, c + q["tubo"][0], xb, c + q["tubo"][1])])
    reg = reg * (1 - a[..., None]) + np.float32(q["cor_tubo"]) * a[..., None]
    f0, f1 = q["fios"][0][0], q["fios"][1][1]
    a = _rets(jan, s, o, [(xa, c + a_, xb, c + b_) for a_, b_ in q["fios"]] +
              [(xa, c + f0, xa + q["ponta"], c + f1), (xb - q["ponta"], c + f0, xb, c + f1)])
    reg = reg * (1 - a[..., None]) + np.float32(q["cor_fio"]) * a[..., None]
    return _por(img, jan, reg)


# ----------------------------------------------------------------------------------------------------------------------
# 4. A cama do DCE (item 40): o contorno tinha bolinhas brancas e uma aresta prateada irregular no pé, uma bolota branca
#    no canto de baixo à esquerda, um risco branco na lateral esquerda e, na direita, a faixa clara irregular com o toco
#    branco e o canto em diagonal. A cama é simétrica (o corpo branco de 2569,2 a 2624,2): a bolota e o risco da
#    esquerda viram o branco do colchão e a beira dele ao lado; o trecho reto do pé recebe, linha a linha, a mediana do
#    próprio pé (a aresta reta e contínua, sem bolinhas); o lado direito (da beira do corpo à parede, o canto de baixo
#    inclusive) recebe o lado esquerdo espelhado no eixo da cama, linha a linha (a mesma beira fina e a mesma faixa de
#    piso até a parede nos dois lados); junto à cabeceira, onde à esquerda está o criado-mudo, a faixa da direita vem
#    das linhas de baixo.
CAMA_DCE = dict(copias=[((2572.6, 642.3, 2575.4, 645.4), (3.0, 0.0), "ltr"),
                        ((2566.3, 580.9, 2568.3, 587.5), (0.0, -7.0), "tb")],
                pe=(2575.5, 640.8, 2619.5, 647.4), pe_med=(2577.0, 2616.0), eixo=2596.75,
                espelhos=[((2615.5, 631.0, 2627.7, 650.5), 0.0, "lt", 1.0), ((2623.8, 562.0, 2627.7, 631.0), 0.0, "l", 0.5),
                          ((2623.8, 527.5, 2627.7, 562.0), 31.5, "l", 0.5)])


def cama_dce(img, s=1.0, o=(0.0, 0.0), q=CAMA_DCE):
    img = _copias(img, s, o, q["copias"])
    # o pé: cada linha com a mediana dela no trecho reto
    jan, reg = _reg(img, s, o, q["pe"], folga=2)
    X, Y = _xy(jan, s, o)
    m0, m1 = q["pe_med"]
    col = (X[0] > m0) & (X[0] < m1)
    med = np.median(reg[:, col], axis=1)
    k = G._pena(jan, s, o, q["pe"], "lr", 1.0)[..., None]
    img = _por(img, jan, reg * (1 - k) + med[:, None, :] * k)
    # o lado direito: o esquerdo espelhado no eixo, linha a linha (junto à cabeceira, das linhas de baixo)
    e = q["eixo"]
    for r, dy, lados, pena in q["espelhos"]:
        jan, reg = _reg(img, s, o, r, folga=2)
        X, Y = _xy(jan, s, o)
        mx = ((2 * e - X - o[0]) * s - 0.5).astype(np.float32)
        my = ((Y + dy - o[1]) * s - 0.5).astype(np.float32)
        esp = cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
        k = G._pena(jan, s, o, r, lados, pena)[..., None]
        img = _por(img, jan, reg * (1 - k) + esp * k)
    return img



def _refaz(img, s, o, zonas, fonte, evitar=(), folga=6.0, sig=4.0, tol=0.08, desvio=28.0, semente=3011, pena=0.8,
           anel=None):
    """O piso de novo nas zonas [(retângulo, lados com emenda suave)], menos `evitar` (retângulos): a trama da amostra
    `fonte` (quilting) na luz do piso em volta (o anel de `folga` unidades fora das zonas, só os px no tom do piso e,
    com `anel` (retângulo), só dentro dele)."""
    rets = [z[0] for z in zonas]
    x0, y0 = min(r[0] for r in rets), min(r[1] for r in rets)
    x1, y1 = max(r[2] for r in rets), max(r[3] for r in rets)
    jan, reg = _reg(img, s, o, (x0 - folga, y0 - folga, x1 + folga, y1 + folga), folga=2)
    Hh, W = reg.shape[:2]
    k = np.zeros((Hh, W), np.float32)
    dentro = np.zeros((Hh, W), np.float32)
    for r, lados in zonas:
        k = np.clip(k + G._pena(jan, s, o, r, lados, pena), 0, 1)
        dentro = np.clip(dentro + _rets(jan, s, o, [r]), 0, 1)
    fora = _rets(jan, s, o, list(evitar)) if evitar else np.zeros((Hh, W), np.float32)
    k *= 1 - fora
    TT = G._quilt(img, s, o, fonte, Hh, W, semente=semente)
    L = reg.mean(2)
    lim = _rets(jan, s, o, [anel]) > 0.99 if anel else True
    anel = (dentro < 0.01) & (fora < 0.01) & lim
    medL = float(np.median(L[anel])) if anel.any() else float(np.median(L))
    ok = anel & (np.abs(L - medL) < desvio)
    novo = TT * _luz(reg, TT, ok, s, sig=sig, tol=tol)[..., None]
    return _por(img, jan, reg * (1 - k[..., None]) + novo * k[..., None])


# ----------------------------------------------------------------------------------------------------------------------
# 5. O banho gourmet (itens 26, 55, 73 e 75, obs.; R22):
#    - **piso_banho_gourmet**: a faixa em pé do piso clonado (o pontilhado repetido, 1547,5 a 1567 x 374 a 427,5, com as
#      marquinhas e os 3 pontinhos escuros) e os riscos deitados que saem dela para a esquerda junto à parede de cima
#      (até 1503): o piso do banho de novo (a trama do próprio piso, por quilting de um trecho limpo, na luz do piso em
#      volta). Não vai à final B, que ali ainda tem o desenho antigo (a folha branca em pé, o box creme).
#    - **banho_gourmet**: a bacia (o "D" marrom chapado, 1466 a 1490 x 435 a 467) vira a bacia Carrara da biblioteca, a
#      mesma dos banhos 1, 2 e 3 (`biblioteca_terreo_casad_1511.PECAS`: 21,1 x 30,7, encostada na parede de baixo),
#      sobre o piso refeito; à esquerda do armário liso, a faixa marrom escura com o toco cinza (1507,6 a 1511,3) vira
#      o piso da mesma linha, com a sombra curta do armário; à direita, a faixa azulada entre ele e o pilar (1550,85 a
#      1553) vira o piso de cima; a placa branca do chuveiro desenhada sobre a parede de baixo (1405,4 a 1430,2 x 466,85
#      a 473,6) vira a parede (a mesma faixa da parede ao lado); o entalhe escuro e o leque cinza na base do braço,
#      sobre o piso, viram piso; o braço do chuveiro fica e chega à face da parede.
BANHO_G = dict(fonte=(1456.0, 404.0, 1540.0, 431.0),
               clone=[((1547.5, 373.9, 1567.0, 427.6), "lrb"), ((1503.0, 373.9, 1548.0, 385.6), "lb")],
               bacia_zona=[((1463.0, 432.0, 1493.0, 466.85), "ltr")],
               bacia=("banho-1/bacia-carrara", 1478.1, 451.5, 21.1, 30.7, 180.0, "baixa"),
               armario=(1511.3, 437.0, 1550.8, 466.9),
               copias=[((1507.4, 436.4, 1511.35, 466.9), (-6.0, 0.0), "lt"),
                       ((1550.85, 437.2, 1553.05, 466.9), (0.0, -30.0), "t")],
               placa=((1402.8, 466.6, 1432.6, 476.0), [(1388.0, 1401.5), (1434.0, 1445.0)]),
               braco=(1416.15, 440.0, 1418.15, 466.9),
               entalhe=[((1404.5, 459.0, 1432.0, 466.85), "ltr")], anel_ch=(1395.0, 448.0, 1442.0, 466.6),
               fonte_ch=(1390.0, 398.0, 1440.0, 432.0))


def piso_banho_gourmet(img, s=1.0, o=(0.0, 0.0), q=BANHO_G):
    return _refaz(img, s, o, q["clone"], q["fonte"], semente=3055)


def banho_gourmet(img, s=1.0, o=(0.0, 0.0), q=BANHO_G):
    import um_pav_casaa_2511 as U
    img = _refaz(img, s, o, q["bacia_zona"], q["fonte"], semente=3022)
    nome, cx, cy, w, h, g, sombra = q["bacia"]
    img = U._pousar(img, s, o, nome, cx, cy, w, h, g, sombra)
    img = _copias(img, s, o, q["copias"], pena=1.0)
    img = _linhas(img, s, o, *q["placa"], lados="lr", pena=1.0)
    # a sombra curta do armário sobre a faixa refeita à esquerda
    x0, y0, x1, y1 = q["armario"]
    jan, reg = _reg(img, s, o, (x0 - 5, y0, x0 + 1, y1), folga=2)
    al = _rets(jan, s, o, [q["armario"]])
    f = _sombra(al, s, BT.SOMBRAS["baixa"])
    reg = reg * np.where(al < 0.5, f, 1.0)[..., None]
    img = _por(img, jan, reg)
    return _refaz(img, s, o, q["entalhe"], q["fonte_ch"], evitar=[q["braco"]], semente=3075, folga=4.0, anel=q["anel_ch"])



# ----------------------------------------------------------------------------------------------------------------------
# 6. As banquetas da ilha do gourmet (item 38, R17 e R23-c): sob as 4 banquetas sobrava o retângulo cinza da "caixa das
#    banquetas" (1475 a 1636,7 x 684 a 712, mais escuro que o deck, com as bordas retas em pé e os tracinhos brancos), e
#    ali o retângulo tinha comido a última unidade do tampo da ilha (a beira dele em 683,9, e não em 685 como no resto).
#    O deck volta contínuo, em Bege Bahia (a trama do próprio deck, por quilting do trecho limpo logo abaixo, na luz do
#    deck em volta); as 4 banquetas voltam da biblioteca da Casa D (`gourmet/banqueta-gourmet-d`, a pose de
#    `biblioteca_terreo_casad_1511.gourmet`: 25 de largura, o encosto para o deck, 10% da altura sob o tampo), cada uma
#    só com uma sombra curta e macia; o tampo da ilha volta à beira dele (685), por cima delas.
BANQUETAS = dict(deck=(1469.0, 685.0, 1644.0, 714.5), fonte=(1470.0, 719.0, 1650.0, 750.0),
                 png="gourmet/banqueta-gourmet-d", cx=(1493.4, 1535.15, 1576.95, 1618.75), larg=25.0, ilha_y=685.0,
                 sombra=[{"dx": -0.015, "dy": 0.02, "sig": 0.018, "forca": 0.28}],
                 tampo=((1472.0, 683.3, 1641.0, 685.0), (9.0, -2.6), "lr"))


def banquetas_gourmet(img, s=1.0, o=(0.0, 0.0), q=BANQUETAS):
    import alternativa1_terreo_casad_1611 as A1
    x0, y0, x1, y1 = q["deck"]
    jan, reg = _reg(img, s, o, (x0 - 8, y0 - 1, x1 + 8, y1 + 8), folga=2)
    Hh, W = reg.shape[:2]
    X, Y = _xy(jan, s, o)
    TT = G._quilt(img, s, o, q["fonte"], Hh, W, semente=3038)
    dentro = _rets(jan, s, o, [q["deck"]])
    ok = (dentro < 0.01) & (Y > y0 + 0.6)
    novo = TT * _luz(reg, TT, ok, s, sig=5.0, tol=0.06)[..., None]
    k = G._pena(jan, s, o, q["deck"], "lrb", 3.0) * (Y > y0 - 0.5)
    # a borda de cima: a cobertura exata da linha y0 (o tampo fica)
    k = k * np.clip((Y - y0) * s + 0.5, 0, 1)
    reg = reg * (1 - k[..., None]) + novo * k[..., None]
    P = A1.ler(q["png"])
    wt = q["larg"]
    ht = wt * P.shape[0] / P.shape[1]
    cy = q["ilha_y"] + 0.1 * ht
    novo = reg.copy()
    for cx in q["cx"]:
        novo = BT.pousar(novo, P, (cx - o[0]) * s - jan[0], (cy - o[1]) * s - jan[1], wt * s, ht * s, 180.0,
                         q["sombra"], PX_M * s)
    m = np.clip((Y - q["ilha_y"]) * s + 0.5, 0, 1)[..., None]          # sob o tampo, a banqueta não aparece
    img = _por(img, jan, reg * (1 - m) + novo * m)
    r, d, lados = q["tampo"]
    return _copias(img, s, o, [(r, d, lados)], pena=1.5)


# ----------------------------------------------------------------------------------------------------------------------
# 7. O cooktop da ilha do gourmet (item 60): em volta do cooktop sobrava o fantasma do retângulo técnico (os filetes
#    claros em pé em 1527 a 1531, o contorno 1531,5 a 1582,5 x 617 a 651, a borda de baixo em 650 a 652 e o granito liso,
#    sem os pontinhos, dentro dele) e um pontinho azulado (1574, 633,5). O granito Marrom Tabaco volta ali (a trama do
#    resto da ilha, com os pontinhos, por quilting, na luz do granito em volta), até a beira de cima da ilha; o cooktop
#    fica, com a sombra curta de contato.
COOKTOP = dict(zona=(1525.0, 613.55, 1586.5, 654.5), cooktop=(1540.9, 618.4, 1572.4, 647.4),
               fonte=(1590.0, 617.0, 1648.0, 680.0), ilha=(1458.0, 613.55, 1652.0, 684.0))


def cooktop_gourmet(img, s=1.0, o=(0.0, 0.0), q=COOKTOP):
    x0, y0, x1, y1 = q["zona"]
    jan, reg = _reg(img, s, o, (x0 - 8, y0, x1 + 8, y1 + 8), folga=2)
    Hh, W = reg.shape[:2]
    TT = G._quilt(img, s, o, q["fonte"], Hh, W, semente=3060)
    dentro = _rets(jan, s, o, [q["zona"]])
    ilha = _rets(jan, s, o, [q["ilha"]])
    ct = _rets(jan, s, o, [q["cooktop"]])
    ok = (dentro < 0.01) & (ilha > 0.99)
    novo = TT * _luz(reg, TT, ok, s, sig=5.0, tol=0.10)[..., None]
    novo = novo * _sombra(ct, s, BT.SOMBRAS["baixa"])[..., None]
    k = G._pena(jan, s, o, q["zona"], "lrb", 1.5) * ilha * (1 - ct)
    return _por(img, jan, reg * (1 - k[..., None]) + novo * k[..., None])



# ----------------------------------------------------------------------------------------------------------------------
# 8. A ponta da parede de baixo da cozinha, junto ao vão para o living (item 27, obs.; R26): a parede do recolhimento da
#    porta de correr acabava desmanchada, em duas lâminas de ponta arredondada (a de cima em 1972,5, a de baixo em
#    1977,5) com um filete de madeira entre elas, e a folha de vidro sem o fio de baixo até 1976,5. Agora a parede é
#    reta e acaba numa ponta só, em esquadro, em x = 1977,6 (as duas lâminas com o perfil da própria parede, linha a
#    linha, da parte limpa à esquerda); a folha de vidro sai do recolhimento encostada nas duas lâminas, com o contorno
#    preto completo (o perfil da própria folha no vão); o recolhimento atrás dela fica escuro, como o começo dele (sem o
#    filete de madeira); a soleira e o travertino junto à ponta voltam retos.
PAREDE_COZ = dict(linhas=[((1856.0, 672.8, 1963.3, 675.6), [(1818.0, 1853.0)], "l", 1.5),
                          ((1961.5, 667.3, 1977.6, 672.95), [(1954.5, 1960.5)], "l", 1.0),
                          ((1948.0, 675.45, 1977.6, 687.6), [(1925.0, 1946.0)], "l", 1.5),
                          ((1963.45, 672.8, 1992.0, 676.45), [(1996.0, 2060.0)], "r", 1.5)],
                  ponta=(1963.0, 672.8, 1963.5, 676.45), cor_ponta=(37.0, 35.0, 35.0),
                  copias=[((1977.6, 675.9, 1981.8, 688.5), (5.5, 0.0), "r")])


def parede_cozinha(img, s=1.0, o=(0.0, 0.0), q=PAREDE_COZ):
    img = _copias(img, s, o, q["copias"], pena=1.0)
    for zona, colunas, lados, pena in q["linhas"]:
        img = _linhas(img, s, o, zona, colunas, lados=lados, pena=pena)
    jan, reg = _reg(img, s, o, q["ponta"], folga=1)
    a = _rets(jan, s, o, [q["ponta"]])[..., None]
    return _por(img, jan, reg * (1 - a) + np.float32(q["cor_ponta"]) * a)



# ----------------------------------------------------------------------------------------------------------------------
# 9. A peça de nogueira escura junto à área descoberta, no topo do jantar (item 36, obs.): a peça e o tom ficam; saem os
#    fios do desenho antigo dentro dela (os fios cinza em cima, em 686,3 e 688,4, e embaixo, em 725,3, a linha escura
#    reta de ponta a ponta em 720 a 721,7, o tracinho em pé em 2211, os cantos em colchete e o fio da lateral direita):
#    cada trecho recebe a nogueira das linhas (ou das colunas) vizinhas, ao longo do veio; o contorno escuro da peça
#    fica. Fora dela, o halo cinza serrilhado da esquerda e o da direita e os riscos cinza e brancos no travertino à
#    esquerda (2083 a 2168 x 686 a 701) viram o travertino (a trama do próprio piso, por quilting de um trecho limpo,
#    na luz do piso em volta), com a sombra curta da peça.
APARADOR = dict(peca=(2175.5, 685.0, 2247.8, 726.5),
                copias=[((2175.9, 685.95, 2246.95, 689.0), (0.0, 4.7), ""),
                        ((2175.9, 719.6, 2246.95, 725.65), (0.0, -6.4), ""),
                        ((2245.4, 685.95, 2247.0, 725.65), (-3.2, 0.0), ""),
                        ((2175.2, 719.0, 2176.6, 725.9), (0.0, -8.0), ""),
                        ((2246.9, 685.9, 2247.9, 690.5), (0.0, 10.0), ""),
                        ((2246.9, 719.5, 2247.9, 725.7), (0.0, -10.0), "")],
                copias_baixo=[((2206.5, 725.7, 2219.0, 729.0), (-13.0, 0.0), "lr")],
                esq=dict(zonas=[((2139.0, 686.85, 2175.45, 701.2), "lb"), ((2168.6, 686.85, 2175.45, 729.0), "lb"),
                                ((2083.0, 698.0, 2140.0, 701.2), "ltb")],
                         fonte=(2112.0, 703.0, 2167.0, 727.0), anel=(2075.0, 686.9, 2175.4, 738.0)),
                dir=dict(zonas=[((2247.85, 686.85, 2251.6, 729.0), "rb")], fonte=(2252.0, 694.0, 2290.0, 727.0),
                         anel=(2247.9, 685.5, 2262.0, 738.0)),
                sombra=[{"dx": 0.0, "dy": 0.0, "sig": 0.016, "forca": 0.75}])


def aparador(img, s=1.0, o=(0.0, 0.0), q=APARADOR):
    img = _copias(img, s, o, q["copias"])
    img = _copias(img, s, o, q["copias_baixo"], pena=1.0)
    for lado in ("esq", "dir"):
        z = q[lado]
        img = _refaz(img, s, o, z["zonas"], z["fonte"], semente=3036, anel=z["anel"], folga=8.0, sig=6.0)
    # a sombra curta da peça no travertino refeito
    x0, y0, x1, y1 = q["peca"]
    jan, reg = _reg(img, s, o, (x0 - 7, y0, x1 + 4, y1 + 3), folga=2)
    X, Y = _xy(jan, s, o)
    al = _rets(jan, s, o, [q["peca"]])
    f = _sombra(al, s, q["sombra"])
    k = ((X < x0 + 0.6) | (X > x1 - 0.6)) & (Y < y1)
    reg = reg * np.where(k, f, 1.0)[..., None]
    return _por(img, jan, reg)



# ----------------------------------------------------------------------------------------------------------------------
# 10. A área descoberta (R8, R19-f e item 70-4): o X tinha traços brancos e grossos, pontas brancas sobre as paredes,
#     uma mancha no cruzamento e, à direita, uma linha branca contínua em pé (x ≈ 2347); na entrada, um fio escuro
#     atravessava o vão (y ≈ 567, de 2206 a 2290). Os traços velhos, a linha em pé e o fio da entrada viram o piso (a
#     trama do próprio piso, por quilting de um trecho limpo, na luz do piso em volta; as folhas das portas e o rótulo
#     ficam), assim como a mancha do cruzamento, junto ao rótulo, e dois pontinhos brancos; as pontas brancas sobre as
#     paredes viram parede. No lugar, um X só, de canto a canto do vazio
#     (2193,6 x 566,7 a 2346,9 x 675,7), tracejado fino em cinza claro, como o da área de serviço da Casa C
#     (`terreo_casac_2711i.x_servico`: traço 6, vão 4, 0,6 de largura, cinza 200), só sobre o piso (fora das folhas e
#     do rótulo).
X_DESC = dict(piso=(2193.6, 566.75, 2377.4, 675.6), cantos=((2193.6, 566.7), (2346.9, 675.7), (2346.9, 566.7),
                                                           (2193.6, 675.7)),
              velhas=[((2193.43, 566.32), (2346.93, 676.48)), ((2346.93, 566.09), (2193.43, 676.24))], meia=1.7,
              vertical=(2346.95, 1.75), entrada=(2205.8, 565.4, 2290.2, 568.6),
              pontos=[(2306.0, 619.2, 2309.6, 621.6), (2223.4, 623.7, 2226.4, 626.1)],
              folhas=[(2200.8, 565.0, 2205.8, 610.0), (2290.2, 565.0, 2296.0, 611.0)],
              rotulo=[(2226.8, 623.6, 2335.5, 637.0), (2228.5, 619.8, 2237.5, 623.6)],
              rotulo_x=(2225.0, 617.5, 2338.0, 639.5), fonte=(2228.0, 569.5, 2285.0, 588.0),
              cor=(200.0, 200.0, 200.0), larg=0.6, traco=6.0, vao=4.0)


def _dist_reta(X, Y, p0, p1):
    p0, p1 = np.float64(p0), np.float64(p1)
    d = (p1 - p0) / np.hypot(*(p1 - p0))
    return (X - p0[0]) * (-d[1]) + (Y - p0[1]) * d[0]


def x_descoberta(img, s=1.0, o=(0.0, 0.0), q=X_DESC):
    x0, y0, x1, y1 = q["piso"]
    jan, reg = _reg(img, s, o, (x0 - 6, y0 - 6, x1 + 4, y1 + 6), folga=2)
    Hh, W = reg.shape[:2]
    X, Y = _xy(jan, s, o)
    piso = (X > x0) & (X < x1) & (Y > y0) & (Y < y1)
    fora = np.zeros((Hh, W), bool)
    for a_, b_, c_, d_ in q["folhas"] + q["rotulo"]:
        fora |= (X > a_) & (X < c_) & (Y > b_) & (Y < d_)
    dmin = np.min([np.abs(_dist_reta(X, Y, p0, p1)) for p0, p1 in q["velhas"]], axis=0)
    xv, mv = q["vertical"]
    ea, eb, ec, ed = q["entrada"]
    velho = (dmin < q["meia"]) | (np.abs(X - xv) < mv)
    entrada = (X > ea) & (X < ec) & (Y > eb) & (Y < ed)
    for a_, b_, c_, d_ in q["pontos"]:
        entrada |= (X > a_) & (X < c_) & (Y > b_) & (Y < d_)
    # 1. os traços velhos, a linha em pé e o fio da entrada: o piso de novo, na luz do piso em volta
    alvo = ((velho & piso) | entrada) & ~fora
    k = cv2.GaussianBlur(alvo.astype(np.float32), (0, 0), max(0.35 * s, 0.4))
    k = np.maximum(k, alvo.astype(np.float32)) * ~fora
    TT = G._quilt(img, s, o, q["fonte"], Hh, W, semente=3008)
    ok = (piso | entrada) & ~fora & (dmin > q["meia"] + 0.4) & (np.abs(X - xv) > mv + 0.4) & ~entrada
    ok &= (reg.mean(2) > 70) & (reg.mean(2) < 175)
    novo = TT * _luz(reg, TT, ok, s, sig=2.5, tol=0.12)[..., None]
    reg = reg * (1 - k[..., None]) + novo * k[..., None]
    # 2. as pontas brancas sobre as paredes: a parede em volta (inpaint)
    perto = ~piso & ~entrada & (X > x0 - 4) & (X < x1 + 4) & (Y > y0 - 4) & (Y < y1 + 4)
    claro = perto & (dmin < q["meia"] + 0.8) | (perto & (np.abs(X - xv) < mv + 0.6))
    claro &= reg.mean(2) > 100
    e_ = max(1, int(round(0.4 * s)))
    claro = cv2.dilate(claro.astype(np.uint8), np.ones((2 * e_ + 1,) * 2, np.uint8))
    if claro.any():
        u8 = np.clip(np.round(reg), 0, 255).astype(np.uint8)
        reg = cv2.inpaint(u8, claro, max(3, int(round(1.5 * s))), cv2.INPAINT_TELEA).astype(np.float32)
    # 3. o X novo, de canto a canto, só sobre o piso, fora das folhas e do rótulo
    polys = []
    tl, br, tr, bl = q["cantos"]
    for p0, p1 in ((tl, br), (tr, bl)):
        p0, p1 = np.float64(p0), np.float64(p1)
        comp = np.hypot(*(p1 - p0))
        d = (p1 - p0) / comp
        per = q["traco"] + q["vao"]
        t0 = (comp / 2 - q["traco"] / 2) % per - per          # um traço centrado no meio do X
        while t0 < comp:
            a_, b_ = max(t0, 0.0), min(t0 + q["traco"], comp)
            if b_ > a_:
                polys.append(V.seg(tuple(p0 + d * a_), tuple(p0 + d * b_), q["larg"]))
            t0 += per
    fora2 = np.zeros((Hh, W), bool)
    for a_, b_, c_, d_ in q["folhas"] + [q["rotulo_x"]]:
        fora2 |= (X > a_ - 1.2) & (X < c_ + 1.2) & (Y > b_ - 1.2) & (Y < d_ + 1.2)
    a = np.clip(V.cob(polys, jan, s, o), 0, 1) * (piso & ~fora2)
    reg = reg * (1 - a[..., None]) + np.float32(q["cor"]) * a[..., None]
    return _por(img, jan, reg)



# ----------------------------------------------------------------------------------------------------------------------
# 11. As portas do louceiro e da despensa (itens 61 e 70-1): na face da parede da esquerda dos dois, atrás das folhas
#     abertas e ao longo de toda a parede, corria uma faixa marrom escura chapada de 1,8 unidade (2100 a 2101,85), no
#     lugar da parede cinza com o fio da face das outras paredes; no piso, as emendas dos remendos (a faixa entre a
#     parede e a folha, a faixa clara à direita da folha da despensa, a emenda deitada sob o vão da despensa, o
#     retângulo claro e a emenda sob o vão do louceiro) e um pontinho escuro. A parede fica com a mesma espessura de
#     ponta a ponta, na face de sempre (2101,85): o cinza da própria parede e o fio escuro fino da face (0,9 unidade,
#     como nas outras paredes); o vão de batente entre a parede e a folha fica no piso. As folhas e as pontas das
#     paredes de baixo e de cima (onde as folhas giram, quina a quina) ficam; a folha da despensa, que começava 3,5
#     unidades abaixo da quina (com um toco claro solto acima), vai até a quina, como a do louceiro. O piso é refeito
#     nas faixas (a trama do próprio piso, por quilting, na luz do piso em volta), fora das folhas e dos rótulos; o fio
#     claro em pé nas duas pontas de parede da direita (x ≈ 2149) vira a parede ao lado.
LOU_DES = dict(paredes=[(2099.6, 397.8, 488.2), (2099.6, 563.0, 651.6)], face=(2100.95, 2101.85), d_parede=-3.5,
               cor_face=(38.0, 45.0, 60.0),
               louceiro=dict(zonas=[((2101.85, 440.5, 2104.65, 488.2), "t"), ((2104.65, 487.9, 2140.0, 497.4), "rb")],
                             evitar=[(2104.6, 446.0, 2106.9, 488.0)], fonte=(2110.0, 455.0, 2142.0, 484.0)),
               despensa=dict(zonas=[((2101.85, 563.2, 2104.65, 613.0), "b"), ((2106.85, 563.2, 2110.95, 612.5), "rb"),
                                    ((2104.65, 559.0, 2146.0, 569.0), "rt")],
                             evitar=[(2104.6, 563.2, 2106.9, 605.8), (2110.6, 597.0, 2165.0, 625.0)],
                             fonte=(2112.0, 572.0, 2140.0, 597.0)),
               copias=[((2104.55, 562.95, 2106.95, 566.6), (0.0, 6.0), ""),
                       ((2148.0, 487.9, 2150.8, 497.4), (3.6, 0.0), "lr"), ((2148.0, 553.6, 2150.8, 563.3), (3.6, 0.0), "lr")])


def louceiro_despensa(img, s=1.0, o=(0.0, 0.0), q=LOU_DES):
    f0, f1 = q["face"]
    for x0, y0, y1 in q["paredes"]:
        img = _copias(img, s, o, [((x0, y0, f0, y1), (q["d_parede"], 0.0), "")])
        jan, reg = _reg(img, s, o, (f0, y0, f1, y1), folga=1)
        a = _rets(jan, s, o, [(f0, y0, f1, y1)])[..., None]
        img = _por(img, jan, reg * (1 - a) + np.float32(q["cor_face"]) * a)
    for nome, sem in (("louceiro", 3061), ("despensa", 3062)):
        z = q[nome]
        img = _refaz(img, s, o, z["zonas"], z["fonte"], evitar=z["evitar"], semente=sem, folga=5.0, sig=3.0, pena=1.0)
    return _copias(img, s, o, q["copias"])



# ----------------------------------------------------------------------------------------------------------------------
# 12. A área de serviço (R22 e item 52):
#     - **maquinas_servico**: os dois quadrados cinza lisos junto à parede de cima (2197,3 a 2238,7 e 2242,5 a 2284,2 x
#       375,4 a 417,3) viram as lavadoras de tampa superior da biblioteca da Casa D, como na área de serviço da Casa A
#       Térreo (`terreo_casaa_2511d.eletros`: o PNG no retângulo de cada uma, o painel contra a parede, a sombra curta),
#       sobre o piso refeito (a trama do próprio piso, por quilting, na luz do piso em volta; sai também a peça cinza
#       entre os dois quadrados);
#     - **bancada_servico**: na frente da bancada dos tanques corria uma faixa de pedra antiga mosqueada (2287 a 2458,3 x
#       410,85 a 413,5) e um fio escuro grosso (1,4 unidade) embaixo: a faixa vira o Dekton liso do tampo (a trama do
#       próprio tampo, por quilting do trecho sem cubas, na luz do tampo logo acima) e o fio fica só como contorno fino
#       (0,6), com o piso logo abaixo.
MAQUINAS = dict(zona=[((2194.6, 372.9, 2286.7, 419.2), "b")], fonte=(2200.0, 424.0, 2300.0, 468.0),
                anel=(2188.0, 417.6, 2300.0, 428.0),
                png=EP.PROJ / "POE642_CasaD/biblioteca-objetos/02-terreo/area-de-servico/lavadora-tampa-superior.png",
                lavadoras=[(2197.3, 375.4, 2238.7, 417.3), (2242.5, 375.4, 2284.2, 417.3)], sombra=0.28)
BANCADA_S = dict(faixa=[((2287.2, 410.85, 2458.3, 413.5), "lr")], fonte=(2390.0, 376.0, 2455.0, 409.5),
                 anel=(2287.2, 400.0, 2458.3, 410.8), fio=((2287.0, 414.1, 2458.6, 415.4), (0.0, 2.2), "lr"))


def maquinas_servico(img, s=1.0, o=(0.0, 0.0), q=MAQUINAS):
    import terreo_casaa_2511d as AD
    img = _refaz(img, s, o, q["zona"], q["fonte"], semente=3022, anel=q["anel"], folga=6.0, sig=5.0)
    rgb, a = AD._png(q["png"])
    for r in q["lavadoras"]:
        img = AD.pousar(img, s, o, rgb, a, r, q["sombra"])
    return img


def bancada_servico(img, s=1.0, o=(0.0, 0.0), q=BANCADA_S):
    img = _refaz(img, s, o, q["faixa"], q["fonte"], semente=3052, anel=q["anel"], folga=4.0, sig=4.0, pena=1.0)
    return _copias(img, s, o, [q["fio"]], pena=1.0)



# ----------------------------------------------------------------------------------------------------------------------
# 13. A porta da área de serviço para a garagem (itens 64 e 70-5): sob a tira clara da folha corria uma faixa marrom
#     escura cheia de pontinhos brancos (2500 a 2557 x 429 a 432,7, o resíduo que o usuário marcou); as pontas da parede
#     no vão eram serrilhadas (com um dente em 2561 a 2562,4 x 425,8 a 428,3) e o piso do vão era um remendo com as
#     emendas em pé em x ≈ 2552,7 e 2563,7. O piso volta inteiro (a trama do próprio piso, por quilting, na luz do piso
#     em volta), as duas pontas da parede ficam retas (o próprio perfil da parede, de cima e de baixo) e a folha é uma
#     tira só de madeira, na cor das folhas do louceiro e da despensa, no lugar dela. A ponta de cima é a quina do abrigo
#     de GÁS (item 22, obs.: "a ponta da parede embaixo à esquerda tem a borda serrilhada"): o dente cinza sob a parede
#     do abrigo, junto à quina, vira o piso e o fio da face dela, da mesma linha, ao lado.
PORTA_G = dict(zonas=[((2499.0, 428.9, 2557.6, 433.7), "lrb"), ((2550.0, 425.0, 2566.6, 485.0), "lr")],
               fonte=(2505.0, 440.0, 2545.0, 480.0), anel=(2490.0, 420.0, 2585.0, 495.0),
               paredes=[((2553.4, 420.5, 2562.45, 425.8), (0.0, -4.5), ""), ((2553.4, 483.9, 2562.45, 490.5), (0.0, 6.5), ""),
                        ((2562.45, 422.2, 2566.8, 428.8), (5.0, 0.0), "rb")],
               folha=(2500.2, 427.15, 2556.3, 428.85), cor_folha=(126.0, 159.0, 198.0))


def porta_garagem(img, s=1.0, o=(0.0, 0.0), q=PORTA_G):
    img = _refaz(img, s, o, q["zonas"], q["fonte"], semente=3064, anel=q["anel"], folga=6.0, sig=4.0, pena=1.0)
    img = _copias(img, s, o, q["paredes"])
    jan, reg = _reg(img, s, o, q["folha"], folga=1)
    a = _rets(jan, s, o, [q["folha"]])[..., None]
    return _por(img, jan, reg * (1 - a) + np.float32(q["cor_folha"]) * a)



# ----------------------------------------------------------------------------------------------------------------------
# 14. O painel amadeirado da garagem (item 69): na ponta de cima sobrava um toco claro do revestimento antigo (3180,2 a
#     3184,4 x 461,5 a 467,6); embaixo, entre o painel e a parede, um filete creme (630,8 a 631,5), à esquerda dele uma
#     faixa serrilhada com dentes brancos (3178,5 a 3180) e, à direita, junto à parede, uma mancha escura. O ripado de
#     nogueira continua até a ponta de cima do revestimento (o mesmo ripado, duas réguas acima, com o contorno escuro
#     da ponta); o filete vira a beira do piso junto à parede; a mancha da direita vira o piso de cima e a faixa da
#     esquerda recebe a da direita espelhada no eixo do painel (o mesmo contorno fino e a mesma sombra curta dos dois
#     lados).
PAINEL_G = dict(ponta=((3179.8, 460.9, 3184.75, 461.65), (0.0, 6.6), ""),
                ripado=((3179.8, 461.6, 3184.75, 468.3), (0.0, 7.2), ""),
                baixo=[((3184.3, 627.0, 3186.6, 631.0), (0.0, -4.5), "rt"), ((3179.8, 630.75, 3184.75, 631.6), (-6.5, 0.0), "")],
                eixo=3182.1, esquerda=(3177.6, 461.0, 3179.95, 630.8))


def painel_garagem(img, s=1.0, o=(0.0, 0.0), q=PAINEL_G):
    img = _copias(img, s, o, [q["ponta"]])
    img = _copias(img, s, o, [q["ripado"]])
    img = _copias(img, s, o, q["baixo"])
    r = q["esquerda"]
    jan, reg = _reg(img, s, o, r, folga=2)
    X, Y = _xy(jan, s, o)
    mx = ((2 * q["eixo"] - X - o[0]) * s - 0.5).astype(np.float32)
    my = ((Y - o[1]) * s - 0.5).astype(np.float32)
    esp = cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    k = G._pena(jan, s, o, r, "lt", 0.8)[..., None]
    return _por(img, jan, reg * (1 - k) + esp * k)



# ----------------------------------------------------------------------------------------------------------------------
# 15. O rótulo GARAGEM (R10): estava sobre os vãos tracejados da laje, e o tracejado tinha sido apagado embaixo dele (o
#     retângulo de 2846 a 2942 x 417 a 454 de `biblioteca_terreo_casad_1511.PERGOLADOS`: os lados de 2878,6, 2890,4 e
#     2932,4 sem os traços). O rótulo vai para o piso livre da garagem, entre os vãos e os carros, no vão entre o carro
#     do meio e o da direita (deslocado de 87,5 e 34 unidades, inteiro, com as próprias letras: na final A, na Inter;
#     na final B e no 12K B, na Kalam); onde ele estava, o piso de novo (a trama do próprio piso, por quilting, na luz do
#     piso em volta), e os três lados voltam tracejados, com os traços do próprio lado 40 unidades acima (o mesmo passo,
#     a mesma largura e o mesmo cinza).
ROT_GAR = dict(caixa=(2858.6, 424.2, 2928.8, 455.6), d=(87.5, 34.0), fonte=(2788.0, 459.5, 2832.0, 478.0),
               anel=(2846.0, 418.0, 2945.0, 456.0), lados=(2878.6, 2890.4, 2932.4), meia=1.35, trechos=(416.4, 454.4),
               d_traco=-40.0)


def rotulo_garagem(img, s=1.0, o=(0.0, 0.0), q=ROT_GAR):
    x0, y0, x1, y1 = q["caixa"]
    dx, dy = q["d"]
    jan, reg = _reg(img, s, o, (x0 - 3, y0 - 3, x1 + dx + 3, y1 + dy + 3), folga=2)
    X, Y = _xy(jan, s, o)
    L = reg.mean(2)
    cx = (X > x0) & (X < x1) & (Y > y0) & (Y < y1)
    medL = float(np.median(L[cx]))
    letra = cx & (L > medL + 30)
    e = max(1, int(round(0.5 * s)))
    cand = cv2.dilate(letra.astype(np.uint8), np.ones((2 * e + 1,) * 2, np.uint8)) > 0
    Lf = cv2.inpaint(np.clip(L, 0, 255).astype(np.uint8), cand.astype(np.uint8), max(3, int(round(1.5 * s))),
                     cv2.INPAINT_TELEA).astype(np.float32)
    forte = cx & (L > medL + 70)
    cor = np.median(reg[forte], axis=0) if forte.sum() > 5 else np.float32([236, 236, 236])
    Lk = float(cor.mean())
    al = (np.clip((L - Lf) / np.maximum(Lk - Lf, 20.0), 0, 1) * cand * cx).astype(np.float32)
    img = _por(img, jan, reg)
    # 1. onde ele estava: o piso
    img = _refaz(img, s, o, [((x0 - 0.6, y0 - 0.6, x1 + 0.6, y1), "lrt")], q["fonte"], semente=3010, anel=q["anel"],
                 folga=4.0, sig=4.0, pena=1.0)
    # 2. os três lados de volta, com os traços do próprio lado mais acima
    t0, t1 = q["trechos"]
    m = q["meia"]
    img = _copias(img, s, o, [((xl - m, t0, xl + m, t1), (0.0, q["d_traco"]), "lr") for xl in q["lados"]], pena=0.6)
    # 3. o rótulo no lugar novo (os px inteiros: a mesma letra)
    jan2, reg2 = _reg(img, s, o, (x0 - 3, y0 - 3, x1 + dx + 3, y1 + dy + 3), folga=2)
    ddx, ddy = int(round(dx * s)), int(round(dy * s))
    a2 = np.zeros_like(al)
    a2[ddy:, ddx:] = al[:al.shape[0] - ddy, :al.shape[1] - ddx]
    reg2 = reg2 * (1 - a2[..., None]) + cor[None, None] * a2[..., None]
    return _por(img, jan2, reg2)



# ----------------------------------------------------------------------------------------------------------------------
# 16. As duas floreiras do norte (item 25) e as janelas logo abaixo delas: em volta de cada floreira corriam linhas
#     pretas duplas, de cara de desenho técnico (por fora da borda de concreto e em volta da folhagem). Saem as quatro
#     linhas de cada lado: cada faixa recebe o concreto claro da própria borda, ao lado (na mesma linha ou na mesma
#     coluna); ficam a borda de concreto, os montantes e a folhagem, como a floreira baixa da biblioteca. Nas janelas de
#     correr sob as floreiras, só a folha da direita tinha o contorno preto fino (R4: "só contorno preto fino nas
#     folhas"); a da esquerda recebe o mesmo contorno, no retângulo dela.
def _linhas_floreira(x0, x1, ol, or_, il, ir, xi0, xi1):
    """As cópias que tiram as linhas duplas de uma floreira: (x0, x1) a caixa de fora; as faixas das linhas de fora
    (x0 a ol, or_ a x1) e de dentro (xi0 a il, ir a xi1), cobrindo os px inteiros da final; o concreto ao lado."""
    return [((x0, 343.0, x1, 345.5), (0.0, 2.6), ""),
            ((x0, 343.0, ol, 363.0), (3.0, 0.0), ""),
            ((or_, 343.0, x1, 363.0), (-3.0, 0.0), ""),
            ((xi0, 349.0, xi1, 352.0), (0.0, -3.0), ""),
            ((xi0, 349.0, il, 363.3), (-3.0, 0.0), ""),
            ((ir, 349.0, xi1, 363.3), (3.0, 0.0), "")]


FLOREIRAS = dict(copias=_linhas_floreira(1865.8, 2038.0, 1869.0, 2035.9, 1875.0, 2029.0, 1871.9, 2032.0) +
                 _linhas_floreira(2286.0, 2458.2, 2289.0, 2456.0, 2295.0, 2449.9, 2292.9, 2452.0),
                 folhas=[(1873.05, 367.8, 1950.65, 372.7), (2292.9, 367.85, 2371.75, 372.7)], larg=0.5,
                 cor=(35.0, 35.0, 35.0))


def floreiras_norte(img, s=1.0, o=(0.0, 0.0), q=FLOREIRAS):
    img = _copias(img, s, o, q["copias"])
    w = q["larg"]
    for x0, y0, x1, y1 in q["folhas"]:
        jan, reg = _reg(img, s, o, (x0, y0, x1, y1), folga=2)
        fora = _rets(jan, s, o, [(x0, y0, x1, y1)])
        dentro = _rets(jan, s, o, [(x0 + w, y0 + w, x1 - w, y1 - w)])
        a = np.clip(fora - dentro, 0, 1)[..., None]
        img = _por(img, jan, reg * (1 - a) + np.float32(q["cor"]) * a)
    return img


# ======================================================================================================================
# o retângulo de registro de cada correção no 12K (a janela que se mexe pode ser maior)
ITENS = {"wc_dce": (2380.0, 510.0, 2500.0, 690.0), "dce": (2470.0, 505.0, 2640.0, 690.0),
         "trilho_dce": (2470.0, 600.0, 2640.0, 700.0), "cama_dce": (2480.0, 505.0, 2650.0, 690.0),
         "banho_gourmet": (1385.0, 360.0, 1600.0, 480.0), "piso_banho_gourmet": (1385.0, 360.0, 1600.0, 480.0),
         "banquetas_gourmet": (1440.0, 600.0, 1700.0, 740.0), "cooktop_gourmet": (1440.0, 595.0, 1680.0, 700.0),
         "parede_cozinha": (1800.0, 640.0, 2100.0, 720.0),
         "aparador": (2100.0, 660.0, 2300.0, 760.0),
         "x_descoberta": (2160.0, 540.0, 2400.0, 700.0),
         "louceiro_despensa": (2040.0, 380.0, 2200.0, 700.0),
         "maquinas_servico": (2160.0, 360.0, 2320.0, 470.0), "bancada_servico": (2260.0, 360.0, 2480.0, 470.0),
         "porta_garagem": (2470.0, 395.0, 2620.0, 520.0),
         "painel_garagem": (3080.0, 420.0, 3240.0, 680.0),
         "rotulo_garagem": (2780.0, 380.0, 3060.0, 520.0),
         "floreiras_norte": (1840.0, 320.0, 2480.0, 400.0)}
JANELA = {}
SO_A = set()                                     # só na final A, na prancha e no 12K A (rótulos da versão A)
SO_B = set()                                     # só na final B e no 12K B (rótulos da versão B, na Kalam)
SEM_FINAL_B = {"piso_banho_gourmet", "louceiro_despensa", "porta_garagem", "painel_garagem"}  # final B antiga ali


def item(img, nome, s=1.0, origem=(0.0, 0.0)):
    return globals()[nome](img, s, origem)


def main(so=None):
    c, pav = PLANTA.split("_")
    base = cv2.imread(str(EP.PROJ / EP.PLANTAS[PLANTA][0]))
    nomes = [n for n in ITENS if not so or n in so]
    novo = None
    for i, f in enumerate(EP.PLANTAS[PLANTA]):            # [final A, final B]
        fora = SO_B if i == 0 else SO_A | SEM_FINAL_B
        im = cv2.imread(str(EP.PROJ / f))
        for nome in nomes:
            if nome not in fora:
                im = item(im, nome)
        cv2.imwrite(str(EP.PROJ / f), im)
        if i == 0:
            novo = im
    pf = EP.PROJ / f"POE642_Casa{c}/entrega/POE642_Casa{c}_PH_{pav}_entrega.png"
    pr = cv2.imread(str(pf))
    pr[:2160] = novo
    cv2.imwrite(str(pf), pr)
    for op in os.environ.get("OPCOES", "AB"):
        fora = SO_B if op == "A" else SO_A
        nomes_op = [n for n in nomes if n not in fora]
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
