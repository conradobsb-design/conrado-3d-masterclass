"""Casa D Térreo, 30/11 (c): a ala dos quartos (y > 1330) e as bordas do lote — os PARCIAIS e as Obs. da conferência
no 12K B.

A conferência (`conf_cd/resultado_T_001-040.md`, `resultado_T_041-079.md`, `resultado_D_regras.md`) achou estes restos
na suíte master (com o closet e o banho master), nas suítes 1, 2 e 3/escritório, nos banhos 1 a 3, na sala íntima, nas
circulações e no jardim, e o tracejado do lote nas bordas da esquerda e da direita; cada função abaixo é um deles (o
detalhe de cada uma está no comentário junto dela):

- **lote_esq**, **lote_dir** (item 29): sai o tracejado do lote nas bordas da esquerda e da direita (e a faixa branca da
  direita); a grama vai até a ponta dos muros (a divisa), e o canto do piso da garagem fica limpo.
- **abajures** (itens 19 e 54): sai o disco cinza-azulado da luminária antiga atrás das duas cúpulas L2 (só no 12K; nas
  finais não há disco); volta o tampo de nogueira do criado.
- **banho2_parede** (item 31): a parede esquerda do banho 2 fica reta (face em x≈2046, sem o dente em y≈1603,5) e sai o
  tracinho escuro da ponta da soleira.
- **borda_s3**, **glifo_s3** (item 57, Obs. do 20, R19-h, R26): a beira entre a pedra e a grama da suíte 3 fica reta,
  sem os dentes nem os pontinhos brancos; sai o sinal "ß"/"B" da parede.
- **cortina_geladeira** (item 17): a cortina e o trilho acabam na face esquerda do refrigerador, que fica inteiro.
- **fantasma_sm** (R10): sai o fantasma do rótulo antigo no vinílico da suíte master.
- **cama_master** (itens 35 e 47): saem as manchas e fitas laranja em volta das almofadas; travesseiros brancos limpos,
  almofadas com a beira nítida.
- **rotulo_intima** (item 49): o rótulo da sala íntima sobe para o piso livre acima da poltrona (as duas versões).
- **mesa_escritorio** (item 74, Obs. do 20): saem os remendos de borda reta em volta da mesa do escritório.
- **folhas_s3** (Obs. do 20): saem as manchas em forma de folha do vinílico da suíte 3.
- **tracejado_bm** (Obs. do 33, R8, R19): o tracejado da claraboia do banho master em cinza claro e fino, sem os
  suportes escuros das pontas.
- **tapete_s3** (Obs. do 34, R23-d): o tapete da suíte 3 sem os remendos de "texto", as faixas lisas e as sombras
  azuladas, com a sombra curta do sofá e da mesa; o tampo da mesa sem as marcas fantasma.
- **cunha_sm** (Obs. do 8): sai a cunha clara do vinílico da suíte master.

Final (A e B), prancha e 12K A e B (pelo registro local). As correções só da versão B (rótulos na Kalam) ficariam em
`SO_B` (só na final B e no 12K B); aqui não há nenhuma: o rótulo da sala íntima sobe nas duas versões (cada uma com a
sua fonte).

  python3 terreo_casad_3011c.py [itens]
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
import biblioteca_terreo_casaa_1211 as BT        # noqa: E402
import terreo_casaa_2511g as G                   # noqa: E402
import terreo_casac_2711f as F                   # noqa: E402

PLANTA = "D_Terreo"
DZ = json.loads((EP.PROJ / "POE642_Book/checklist/dados/doze_k.json").read_text())[PLANTA]
PX_M = 59.7059
BRANCO = 255.0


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


def _rampa(v, a, b):
    """0 antes de a, 1 depois de b, linear entre eles (a > b inverte)."""
    if a == b:
        return (v >= a).astype(np.float32)
    return np.clip((v - a) / (b - a), 0, 1).astype(np.float32)


def _copia(img, s, o, r, d, lados="ltrb", pena=0.5, ganho=None, col=None):
    """O retângulo r recebe a imagem `d` = (dx, dy) unidades ao lado (px inteiros), com a emenda macia (pena) nos
    `lados`; `ganho`: o anel (largura em unidades) em volta de r onde o tom da cópia é casado com o do lugar; `col`:
    (y0, y1), as linhas limpas acima ou abaixo onde se mede, coluna a coluna, o tom do lugar contra o da cópia (o
    sombreado de lado a lado de uma peça lisa segue)."""
    m = pena + 3.0 + (ganho or 0.0)
    jan, reg = _reg(img, s, o, (r[0] - m, r[1] - m, r[2] + m, r[3] + m), folga=2)
    X0, Y0, X1, Y1 = jan
    DX, DY = int(round(d[0] * s)), int(round(d[1] * s))
    H, W = img.shape[:2]
    if X0 + DX < 0 or Y0 + DY < 0 or X1 + DX > W or Y1 + DY > H:
        return img
    fon = img[Y0 + DY:Y1 + DY, X0 + DX:X1 + DX].astype(np.float32)
    a = G._pena(jan, s, o, r, lados, pena) if lados else V.cob([V.ret(*r)], jan, s, o)
    if ganho:
        dentro = V.cob([V.ret(*r)], jan, s, o) > 0.01
        anel = V.cob([V.ret(r[0] - ganho, r[1] - ganho, r[2] + ganho, r[3] + ganho)], jan, s, o) > 0.99
        anel &= ~dentro
        g = np.median(reg[anel], 0) / np.maximum(np.median(fon[anel], 0), 1.0)
        fon = fon * g[None, None, :]
    if col:
        xs, ys = V.coords(jan, s, o)
        ln = (ys >= col[0]) & (ys < col[1])
        g = reg[ln].mean(0) / np.maximum(fon[ln].mean(0), 1.0)        # (W, 3)
        g = cv2.GaussianBlur(g[None].astype(np.float32), (0, 0), sigmaX=max(0.7 * s, 0.5), sigmaY=0.1)[0]
        fon = fon * g[None]
    reg = reg * (1 - a[..., None]) + fon * a[..., None]
    return _por(img, jan, reg)


def _tabuas_x(img, s, o, zona, dx, pena=1.2, faixa=1.5, objetos=(), lados="ltrb", peca=None, ganho="lr"):
    """A `zona` do vinílico (réguas deitadas) recebe as mesmas linhas `dx` unidades ao lado (as juntas deitadas casam),
    com o tom de cada linha casado com o do lugar nas duas pontas (a razão nas faixas de `faixa` u logo fora da zona, à
    esquerda e à direita, em rampa de uma ponta à outra) e a emenda macia; os `objetos` (retângulos) e a `peca` (função
    do recorte: 0..1, a peça que fica) ficam."""
    x0, y0, x1, y1 = zona
    m = pena + faixa + 1.0
    jan, reg = _reg(img, s, o, (x0 - m, y0 - m, x1 + m, y1 + m), folga=2)
    X0, Y0, X1, Y1 = jan
    D = int(round(dx * s))
    if X0 + D < 0 or X1 + D > img.shape[1]:
        return img
    fon = img[Y0:Y1, X0 + D:X1 + D].astype(np.float32)
    xs, ys = V.coords(jan, s, o)
    obj = np.clip(V.cob([V.ret(*r) for r in objetos], jan, s, o), 0, 1) if objetos else np.zeros(reg.shape[:2])
    if peca is not None:
        obj = np.maximum(obj, peca(reg, s))
    esq = (xs >= x0 - faixa) & (xs < x0)
    dir_ = (xs >= x1) & (xs < x1 + faixa)

    def razao(cols):
        ok = (obj[:, cols] < 0.01)
        a = (reg[:, cols] * ok[..., None]).sum(1) / np.maximum(ok.sum(1), 1)[:, None]
        b = (fon[:, cols] * ok[..., None]).sum(1) / np.maximum(ok.sum(1), 1)[:, None]
        g = a / np.maximum(b, 1.0)
        return np.where(ok.sum(1)[:, None] > 0, np.clip(g, 0.8, 1.25), 1.0)
    gE = razao(esq) if "l" in ganho else None
    gD = razao(dir_) if "r" in ganho else None
    # (ganho vazio: a cópia no tom dela)
    gE = gE if gE is not None else (gD if gD is not None else np.ones((reg.shape[0], 3)))
    gD = gD if gD is not None else gE
    t_ = np.clip((xs - x0) / max(x1 - x0, 1e-3), 0, 1)
    g = gE[:, None, :] * (1 - t_)[None, :, None] + gD[:, None, :] * t_[None, :, None]
    novo = fon * g
    a = G._pena(jan, s, o, zona, lados, pena) * (1 - obj)
    reg = reg * (1 - a[..., None]) + novo * a[..., None]
    return _por(img, jan, reg)


def _cruza_x(img, s, o, y, xa, xb, nivel):
    """O x (unidades) em que a luminância da linha y, indo de xa para xb, cruza `nivel` (subpixel); None se não cruza."""
    jan, reg = _reg(img, s, o, (min(xa, xb), y - 0.5, max(xa, xb), y + 0.5), folga=1)
    xs, ys = V.coords(jan, s, o)
    L = reg[int(np.argmin(np.abs(ys - y)))].mean(1)
    idx = np.arange(len(xs)) if xb > xa else np.arange(len(xs))[::-1]
    lado = L[idx[0]] > nivel
    for a, b in zip(idx[:-1], idx[1:]):
        if (L[b] > nivel) != lado:
            t = (L[a] - nivel) / (L[a] - L[b])
            return float(xs[a] + t * (xs[b] - xs[a]))
    return None


# ----------------------------------------------------------------------------------------------------------------------
# Item 29 (o tracejado do lote): o usuário (16/11 17:16) pediu "remova esse tracejado em volta da planta e corrija essa
# falha no final do muro, removendo esse final que sobra". Em cima e embaixo já saiu; sobram a linha tracejada cinza na
# borda da esquerda (x≈362,5 a 363,2, de y 150 a 1925) e na da direita (x≈3372,8 a 3373,2), com a faixa branca entre a
# grama e o traço (3370,4 a 3372,5), e os muros de cima e de baixo (e o piso da garagem, à direita) indo ≈3 unidades além
# da grama (o muro começa em x≈362 e a grama em ≈364,2; à direita a grama acaba em ≈3370,3 e o muro em ≈3372,6). A
# divisa é a ponta dos muros: a grama vai até ela, nas duas bordas, e tudo o que fica além (o traço, a faixa branca, os
# pontinhos) é fundo branco. A grama nova é a própria grama de `dx` unidades para dentro, nas mesmas linhas (a emenda
# macia do lado de dentro, sobre a grama boa); a beira dela, rente à ponta do muro medida em cada imagem (a luminância
# cruzando o meio entre o fundo e o muro), antisserrilhada contra o branco. Só as linhas da grama (entre os muros; à
# direita, fora do piso da garagem, que já chega à divisa com o fio escuro dele) mudam: as pontas dos muros ficam.
LOTE_ESQ = dict(linhas=[(147.4, 1926.9)], muros=(141.0, 1932.5), busca=(355.0, 372.0), dentro=(365.2, 366.2), dx=5.0)
LOTE_DIR = dict(linhas=[(147.4, 176.2), (458.0, 1926.9)], muros=(141.0, 1932.5), busca=(3380.0, 3364.0),
                dentro=(3369.2, 3368.3), dx=-5.0, cantos=[((3368.0, 449.0, 3375.0, 457.25), (0.0, -10.0)),
                                                                ((3370.5, 457.25, 3372.3, 457.9), (-4.0, 0.0)),
                                                                ((3372.3, 457.25, 3375.0, 457.9), (0.0, -3.0))])


def _lote(img, s, o, q):
    xa, xb = q["busca"]
    pontas = [_cruza_x(img, s, o, y, xa, xb, 165.0) for y in q["muros"]]
    pontas = [p for p in pontas if p is not None]
    xm = float(np.mean(pontas)) if pontas else None
    d0, d1 = q["dentro"]
    if xm is None:
        return img
    esq = xb > xa
    caixa = (min(xa, d1), min(a for a, _ in q["linhas"]), max(xa, d1), max(b for _, b in q["linhas"]))
    jan, reg = _reg(img, s, o, caixa, folga=2)
    X0, Y0, X1, Y1 = jan
    xs, ys = V.coords(jan, s, o)
    D = int(round(q["dx"] * s))
    fon = img[Y0:Y1, max(X0 + D, 0):X1 + D].astype(np.float32)
    if fon.shape[1] < reg.shape[1]:
        return img
    # a cobertura de cada coluna pela grama (da ponta do muro para dentro, antisserrilhada) e a emenda com a grama boa
    px = 1.0 / s
    if esq:
        cob = np.clip((xs + px / 2 - xm) / px, 0, 1)
        emenda = _rampa(xs, d1, d0)                # 1 do lado de fora, 0 sobre a grama boa
    else:
        cob = np.clip((xm - (xs - px / 2)) / px, 0, 1)
        emenda = _rampa(xs, d1, d0)
    lin = np.zeros(len(ys), np.float32)
    for a, b in q["linhas"]:
        lin = np.maximum(lin, _rampa(ys, a - 0.3, a + 0.3) * _rampa(ys, b + 0.3, b - 0.3))
    novo = fon * cob[None, :, None] + BRANCO * (1 - cob[None, :, None])
    w = (lin[:, None] * emenda[None, :])[..., None]
    reg = reg * (1 - w) + novo * w
    img = _por(img, jan, reg)
    # a ponta do piso da garagem: o canto de baixo, com um caco claro da faixa velha, volta da beira do piso logo acima
    # (e o fio de baixo, do fio logo à esquerda)
    for (x0, y0, x1, y1), (dx, dy) in q.get("cantos", ()):
        jan, reg = _reg(img, s, o, (x0, y0, x1, y1), folga=0)
        X0, Y0, X1, Y1 = jan
        DX, DY = int(round(dx * s)), int(round(dy * s))
        reg = img[Y0 + DY:Y1 + DY, X0 + DX:X1 + DX].astype(np.float32)
        img = _por(img, jan, reg)
    return img


def lote_esq(img, s=1.0, o=(0.0, 0.0), q=LOTE_ESQ):
    return _lote(img, s, o, q)


def lote_dir(img, s=1.0, o=(0.0, 0.0), q=LOTE_DIR):
    return _lote(img, s, o, q)


# ----------------------------------------------------------------------------------------------------------------------
# Itens 19 e 54 (as luminárias da suíte master): as L2 (cúpula de linho de 15,5 u, braço e placa de latão) entraram em
# 17/11 (`instalacao_terreo_casad_1711.arandelas_l2`) no centro de cada criado. Na final a arandela preta de antes saiu,
# mas no 12K ficou atrás de cada cúpula a cúpula velha: um disco cinza com o reflexo azul e o aro escuro serrilhado
# (centro ≈0,5 u à esquerda e 4,4 u acima do da cúpula nova, raio ≈7,4; o crescente à vista acima da cúpula nova, ≈769 a 784 x 1521 a 1532 e 935 a 950 x 1521 a 1531). Onde ele está (há
# px frios: (R - B) / R bem abaixo do da nogueira, ou escuros), o disco velho inteiro (com folga para o aro e o halo
# claro de fora), fora da cúpula nova, volta a ser o tampo do criado: cada linha, com os veios deitados, recebe a madeira da própria linha dos
# dois lados do disco, refletida em vaivém a partir da beira (a da esquerda e a da direita, misturadas pela distância);
# a beira da cúpula sobre esse trecho é refeita pelo círculo dela (centro e diâmetro da instalação), com a cor do linho
# logo para dentro. Na final A não há disco (nenhum px frio fora da cúpula): nada muda; na final B ainda está a arandela
# preta antiga, sem a L2 (a cúpula de linho não está no círculo): também fica como está.
ABAJURES = dict(criados=[((760.3, 1517.9, 793.1, 1551.0), (-0.45, -4.35)), ((926.4, 1517.9, 959.3, 1551.0), (-0.75, -4.4))],
                raio=7.75, disco=(7.4, 1.2), borda=2.3, frio=0.36, escuro=95.0)


def _circulo(cx, cy, r, n=180):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return list(zip(cx + r * np.cos(t), cy + r * np.sin(t)))


def _vaivem_linha(lin, j0, j1, b0, b1, esq):
    """Os px j0..j1 da linha com a faixa b0..b1 refletida em vaivém a partir da beira comum (b1 = j0 se esq; senão,
    b0 = j1)."""
    w = b1 - b0
    t = (np.arange(j0, j1) - j0) if esq else (j1 - 1 - np.arange(j0, j1))
    m = t % (2 * w)
    m = np.where(m < w, m, 2 * w - 1 - m)
    return lin[b1 - 1 - m] if esq else lin[b0 + m]

def abajures(img, s=1.0, o=(0.0, 0.0), q=ABAJURES):
    for c, (ddx, ddy) in q["criados"]:
        cx, cy = (c[0] + c[2]) / 2, (c[1] + c[3]) / 2
        rd, folga = q["disco"]
        dcx, dcy = cx + ddx, cy + ddy
        jan, reg = _reg(img, s, o, (c[0], c[1], c[2], cy + 4), folga=2)
        xs, ys = V.coords(jan, s, o)
        X, Y = np.meshgrid(xs, ys)
        a_sh = V.cob([_circulo(cx, cy, q["raio"])], jan, s, o)
        dentro = (X > c[0] + q["borda"]) & (X < c[2] - q["borda"]) & (Y > c[1] + q["borda"])
        Z = (np.hypot(X - dcx, Y - dcy) <= rd + folga) & (a_sh < 0.999) & dentro
        b, r = reg[..., 0], reg[..., 2]
        frio = ((r - b) / np.maximum(r, 1.0) < q["frio"]) | (reg.mean(2) < q["escuro"])
        if (frio & Z & (a_sh < 0.01)).sum() < 6.0 * s * s:     # sem disco velho (a final): nada a fazer
            continue
        linho_ok = (a_sh > 0.99) & (reg.mean(2) > 150) & ((r - b) / np.maximum(r, 1.0) < 0.3)
        if linho_ok.sum() < 0.5 * (a_sh > 0.99).sum():            # sem a cúpula L2 (a final B antiga): fica
            continue
        M = Z.copy()
        valido = dentro & ~M & (a_sh < 0.01)
        novo = reg.copy()
        lim = int(round(7.0 * s))
        for i in np.nonzero(M.any(1))[0]:
            lin, mi, vi = reg[i], M[i], valido[i]
            j = 0
            W = len(mi)
            while j < W:
                if not mi[j]:
                    j += 1
                    continue
                j0 = j
                while j < W and mi[j]:
                    j += 1
                j1 = j
                e = j0
                while e > 0 and vi[e - 1] and j0 - e < lim:
                    e -= 1
                d = j1
                while d < W and vi[d] and d - j1 < lim:
                    d += 1
                we, wd = j0 - e, d - j1
                if we < 2 and wd < 2:
                    continue
                fe = _vaivem_linha(lin, j0, j1, e, j0, True) if we >= 2 else None
                fd = _vaivem_linha(lin, j0, j1, j1, d, False) if wd >= 2 else None
                if fe is not None and fd is not None:
                    t_ = ((np.arange(j0, j1) - j0 + 0.5) / max(j1 - j0, 1))[:, None]
                    novo[i, j0:j1] = fe * (1 - t_) + fd * t_
                else:
                    novo[i, j0:j1] = fe if fe is not None else fd
        # a beira da cúpula sobre o trecho refeito: o linho logo para dentro (1,2 u no raio), no alfa do círculo
        beira = (a_sh > 0.001) & (a_sh < 0.999) & M
        if beira.any():
            ang = np.arctan2(Y - cy, X - cx)
            rr = q["raio"] - 1.2
            mx = ((cx + rr * np.cos(ang) - o[0]) * s - jan[0] - 0.5).astype(np.float32)
            my = ((cy + rr * np.sin(ang) - o[1]) * s - jan[1] - 0.5).astype(np.float32)
            linho = cv2.remap(reg, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            a3 = a_sh[..., None]
            novo = np.where(beira[..., None], linho * a3 + novo * (1 - a3), novo)
        img = _por(img, jan, novo)
    return img


# ----------------------------------------------------------------------------------------------------------------------
# Item 31 (as paredes atrás das portas, banho 2): a parede da esquerda do banho 2 tinha um dente. Atrás da folha aberta
# (y 1550 a 1603) a face está em x≈2046,0; logo abaixo (y 1603,5 a 1637, até o nicho) ela ganhava uma faixa escura
# (2046,0 a 2047,9), um degrau de ≈1,9 em y≈1603,5. A face fica reta em x≈2046,0 de y 1550 até o nicho, como no banho 1
# (a face reta de ponta a ponta, o nicho saindo dela) e no banho 3 (o vão de ≈4 entre a parede e a folha aberta): a
# faixa escura vira o mármore do piso: a face, da própria parede logo acima (a mesma coluna, 34 u acima: a face é a
# mesma em pé), e o mármore, do mármore logo à direita, nas mesmas linhas, com a emenda macia em volta; o mármore entre a
# face e a folha aberta (y 1550 a 1603, uma faixa mais clara de um remendo antigo) também, do mármore à direita da folha. O suporte
# marrom no topo do nicho (y 1636 a 1641) fica: o banho 1 tem o mesmo. Obs.: o tracinho
# escuro na ponta direita da soleira (2101,2 a 2102,6 x 1550,3 a 1552,6) vira o mármore logo abaixo.
BANHO2 = [((2046.1, 1550.8, 2050.15, 1603.4), (9.2, 0.0), "lb", 0.5),          # o mármore atrás da folha
          ((2044.6, 1603.0, 2046.25, 1638.0), (0.0, -34.0), "t", 0.6),         # a face, da parede logo acima
          ((2046.2, 1602.6, 2050.6, 1637.2), (3.6, 0.0), "tb", 0.9),           # o mármore, do lado (as mesmas linhas)
          ((2050.0, 1602.6, 2051.6, 1637.2), (3.6, 0.0), "rtb", 0.9),
          ((2100.75, 1550.3, 2103.2, 1553.2), (3.0, 0.0), "lb", 0.5)]           # o tracinho da soleira


def banho2_parede(img, s=1.0, o=(0.0, 0.0), q=BANHO2):
    for r, d, lados, pena in q:
        img = _copia(img, s, o, r, d, lados, pena)
    return img


# ----------------------------------------------------------------------------------------------------------------------
# Item 57 (a lateral da suíte 3/escritório, "remova esses pontos tracejados e corrija a grama"; R19-h e R26) e Obs. do
# item 20: os pontos saíram, mas a beira entre a faixa de pedra e a grama (x≈2532) ficou com dentes brancos serrilhados
# (y 1512 a 1555) e pontinhos brancos até y≈1690 (na final B, ainda a linha clara dupla de antes, 2532 a 2534); e sobre a
# parede escura da quina, um sinal cinza ("ß"/"B", 2511,7 a 2515 x 1494,6 a 1500,6).
# - **borda_s3**: a faixa de pedra (y 1494,6 a 1758,5) acaba numa beira reta em x = 2532,05 (a da final A); da beira até
#   2,8 u para fora, a grama vem da própria grama 4 u à direita, nas mesmas linhas, antisserrilhada na beira e com a
#   emenda macia sobre a grama boa.
# - **glifo_s3**: o sinal vira a parede, da própria parede logo à direita (6,2 u), nas mesmas linhas (a parede é lisa;
#   a beira de cima, junto ao caixilho, segue).
BORDA_S3 = dict(beira=2532.05, linhas=(1494.6, 1758.5), largura=2.8, dx=4.0, pena=0.6)
GLIFO_S3 = ((2510.2, 1494.3, 2516.2, 1502.0), (6.2, 0.0), "lrb", 0.7)


def borda_s3(img, s=1.0, o=(0.0, 0.0), q=BORDA_S3):
    xe = q["beira"]
    y0, y1 = q["linhas"]
    jan, reg = _reg(img, s, o, (xe - 1.0, y0, xe + q["largura"] + 1.0, y1), folga=2)
    X0, Y0, X1, Y1 = jan
    D = int(round(q["dx"] * s))
    if X1 + D > img.shape[1]:
        return img
    fon = img[Y0:Y1, X0 + D:X1 + D].astype(np.float32)
    xs, ys = V.coords(jan, s, o)
    px = 1.0 / s
    cob = np.clip((xs + px / 2 - xe) / px, 0, 1) * _rampa(xs, xe + q["largura"], xe + q["largura"] - q["pena"])
    lin = _rampa(ys, y0 - 0.2, y0 + 0.2) * _rampa(ys, y1 + 0.3, y1 - 0.3)
    w = (lin[:, None] * cob[None, :])[..., None]
    reg = reg * (1 - w) + fon * w
    return _por(img, jan, reg)


def glifo_s3(img, s=1.0, o=(0.0, 0.0), q=GLIFO_S3):
    r, d, lados, pena = q
    return _copia(img, s, o, r, d, lados, pena)


# ----------------------------------------------------------------------------------------------------------------------
# Item 17 (a sala íntima: a cuba e o refrigerador sob a bancada): o refrigerador inox (1758,5 a 1795 x 1645,5 a 1681,5)
# entrou, mas a cortina ganhou uma onda a mais, solta (1752 a 1768), com um pedaço de trilho (1750,5 a 1767,5), por
# cima do canto de baixo à esquerda dele (e a sombra borrada dela no inox). A cortina e o trilho acabam na face
# esquerda do refrigerador (x≈1758,45), e ele fica inteiro:
# - o inox de baixo à esquerda (1760,4 a 1770 x 1660 a 1681,6) volta do inox logo à direita (11 u), nas mesmas linhas
#   (o refrigerador é liso; a beira de baixo fica), com o sombreado de lado a lado de cada coluna (medido em 1650 a
#   1658, acima da onda);
# - a faixa da face esquerda (1758,3 a 1760,6) desce da própria faixa logo acima (cada coluna com a mediana dela em
#   1654 a 1660,5: é lisa em pé);
# - a cortina, do fim dela (o vale em x≈1749) até a face, é a própria cortina um vão antes (14,7 u à esquerda: do vale
#   à crista e um pouco além), com o trilho, nas mesmas linhas: a onda sobe do vale e encosta na face do refrigerador
#   na crista. Só o linho e o trilho (o px frio da cópia) vão por cima do vinílico do lugar; onde estava a onda solta,
#   o vinílico também vem da cópia (as réguas são deitadas: as mesmas linhas); a emenda macia no vale e em cima.
CORTINA = dict(inox=[((1760.4, 1660.0, 1770.0, 1681.6), (11.0, 0.0), "tr", 1.5, (1650.0, 1658.0))],
               face=((1758.3, 1660.5, 1760.6, 1681.6), (1654.0, 1660.5)),
               cortina=((1749.0, 1664.5, 1758.3, 1681.6), -14.7, 0.6), velha=(1751.0, 1669.0, 1758.3, 1681.6),
               quente=(0.38, 0.20))


def cortina_geladeira(img, s=1.0, o=(0.0, 0.0), q=CORTINA):
    for r, d, lados, pena, col in q["inox"]:
        img = _copia(img, s, o, r, d, lados, pena, col=col)
    # a faixa da face: cada coluna com a mediana da própria coluna logo acima (a faixa é lisa em pé)
    r, (a0, a1) = q["face"]
    jan, reg = _reg(img, s, o, r, folga=0)
    ja, ra = _reg(img, s, o, (r[0], a0, r[2], a1), folga=0)
    if ra.shape[1] == reg.shape[1]:
        reg[:] = np.median(ra, axis=0)[None]
        img = _por(img, jan, reg)
    # a cortina e o trilho (o px frio da cópia: o linho e o trilho cinza) sobre o vinílico do próprio lugar; onde
    # estava a onda solta (que a nova cobre inteira) e fora da cortina nova, o vinílico também vem da cópia
    r, dx, pena = q["cortina"]
    jan, reg = _reg(img, s, o, r, folga=3)
    X0, Y0, X1, Y1 = jan
    D = int(round(dx * s))
    fon = img[Y0:Y1, X0 + D:X1 + D].astype(np.float32)
    k0, k1 = q["quente"]
    morno = (fon[..., 2] - fon[..., 0]) / np.maximum(fon[..., 2], 1.0)
    a_c = np.clip((k0 - morno) / k1, 0, 1)
    velha = V.cob([V.ret(*q["velha"])], jan, s, o)
    a = np.maximum(a_c, velha) * G._pena(jan, s, o, r, "lt", pena)
    reg = reg * (1 - a[..., None]) + fon * a[..., None]
    return _por(img, jan, reg)


# ----------------------------------------------------------------------------------------------------------------------
# R10 (rótulos discretos) e Obs.: o fantasma de um rótulo antigo no vinílico da suíte master, à direita de SUÍTE
# MASTER: letras claras borradas e o retângulo mais claro em volta (1062 a 1098,6 x 1375,4 a 1382,4, a régua inteira
# até a junta de topo em x≈1098,6), uma mancha clara em 1104 a 1117 x 1360,5 a 1368 e pintas claras em 1086 a 1105 x
# 1384 a 1389. As réguas são faixas deitadas de ≈7,05 u (juntas em 1368,3, 1375,4 e 1382,45): cada trecho recebe o
# mesmo trecho de duas réguas acima ou abaixo (as juntas casam; a régua de logo acima não se repete ao lado), com a
# emenda macia nas pontas e nas juntas; a mancha de cima, a régua vizinha da mesma linha (depois da junta de topo).
FANTASMA_SM = [((1061.9, 1375.4, 1098.9, 1382.45), (0.0, 14.1), "lrtb", 0.5),
               ((1103.6, 1361.3, 1120.1, 1368.35), (-19.9, 0.0), "ltb", 0.5),
               ((1083.0, 1382.45, 1106.5, 1389.5), (0.0, 14.1), "lrtb", 0.6),
               ((1061.9, 1382.45, 1071.5, 1389.5), (0.0, 14.1), "rtb", 0.6)]


def fantasma_sm(img, s=1.0, o=(0.0, 0.0), q=FANTASMA_SM):
    for zona, d, lados, pena in q:
        img = _copia(img, s, o, zona, d, lados, pena)
    return img


# ----------------------------------------------------------------------------------------------------------------------
# Itens 35 e 47 (a cama da suíte master): a cama ficou com a pezeira e as almofadas em terracota (816 a 857,3 e 861,4
# a 904 x 1499,3 a 1516,4), mas em volta das almofadas sobram manchas e fitas laranja do terracota antigo: à esquerda
# (805 a 822 x 1500 a 1529, a maior), entre as duas (o "T" laranja no vão e a fita que desce sobre os travesseiros até o
# vinco, 857 a 866 x 1503 a 1526) e à direita (904 a 910 x 1504 a 1514, um calombo na beira da almofada, e um fio
# alaranjado na linha do travesseiro, x≈906,8). A cama é simétrica em torno de x = 860 (a beira, a cabeceira, o lençol
# e os travesseiros batem px a px dos dois lados):
# - à direita, o calombo vira o lençol pela interpolação em pé de cada coluna (de 1503 a 1515,2), com a linha deitada
#   do travesseiro (y≈1508) de volta (o perfil em pé dela logo ao lado, em x≈908, com o sombreado de cada coluna medido
#   logo acima); o fio alaranjado fica cinza-claro
#   como o resto da linha (o px quente perde a cor e fica com a luz);
# - à esquerda, o lado inteiro (da beira da cama até 822, de 1499 a 1532, menos a almofada) é o espelho do lado direito
#   já limpo;
# - no meio, a metade esquerda do vão entre as almofadas (857,3 a 859,75) vira o lençol pela interpolação em pé, do
#   lençol limpo em cima (y 1502) até o vinco dos travesseiros (y 1526,8): o vinco sobe macio entre as almofadas; as
#   pintas claras na ponta do travesseiro da esquerda (853,6 a 857,3 x 1518,6 a 1522,2) também; a metade direita
#   (859,75 a 867) é o espelho da esquerda (a fita sai);
# - as almofadas ficam com a beira reta e nítida onde as manchas encostavam (a faixa de 0,45 u junto às beiras em pé, com a
#   trama da almofada 0,6 u para dentro, no alfa do retângulo).
CAMA = dict(almofadas=[(815.8, 1499.3, 857.3, 1516.4), (861.4, 1499.3, 904.1, 1516.4)], eixo=860.0, eixo_meio=859.75,
            calombo=((903.9, 906.45), (1504.4, 1514.6)), linha=(908.0, 1504.4, 1510.2), fio=(904.0, 1509.0, 912.0, 1532.0),
            esq=(805.7, 1499.0, 822.0, 1532.0), meio=((857.3, 859.75), (1502.0, 1526.8)), meio_esp=(859.75, 1497.6, 867.0,
            1533.5), quente=0.13, beira=0.45, desloc=0.6, pontas=((853.6, 857.3), (1518.6, 1522.2)), neutros=[], zonas_beira=[(813.0, 1499.8, 818.0, 1516.0), (855.0, 1499.8, 864.0, 1516.0),
                                                           (901.0, 1499.8, 908.0, 1516.0)])


def _interp_pe(reg, xs, ys, cols, y0, y1):
    """As colunas cols (máscara em x) recebem, de y0 a y1, a interpolação linear entre as linhas logo fora."""
    i0, i1 = int(np.searchsorted(ys, y0)), int(np.searchsorted(ys, y1))
    i0, i1 = max(i0, 1), min(i1, len(ys) - 1)
    a, b = reg[i0 - 1, cols], reg[i1, cols]
    t_ = ((np.arange(i0, i1) - (i0 - 1)) / (i1 - (i0 - 1)))[:, None, None]
    reg[i0:i1, cols] = a[None] * (1 - t_) + b[None] * t_
    return reg


def _espelho_x(reg, xs, eixo, s, o, jan):
    """O índice da coluna espelhada em torno de x = eixo (unidades), para cada coluna da janela."""
    xm = 2 * eixo - xs
    return np.clip(np.round((xm - o[0]) * s - jan[0] - 0.5).astype(int), 0, len(xs) - 1)


def cama_master(img, s=1.0, o=(0.0, 0.0), q=CAMA):
    jan, reg = _reg(img, s, o, (800.0, 1494.0, 920.0, 1536.0), folga=4)
    orig = reg.copy()
    xs, ys = V.coords(jan, s, o)
    X, Y = np.meshgrid(xs, ys)
    a_c = np.clip(V.cob([V.ret(*r) for r in q["almofadas"]], jan, s, o), 0, 1)
    # 1. o lado direito: o calombo, a linha deitada de volta, o fio sem a cor
    (cx0, cx1), (cy0, cy1) = q["calombo"]
    cols = (xs >= cx0) & (xs < cx1)
    reg = _interp_pe(reg, xs, ys, cols, cy0, cy1)
    lx, ly0, ly1 = q["linha"]
    j = int(np.argmin(np.abs(xs - lx)))
    rows = (ys >= ly0) & (ys < ly1)
    perfil = orig[rows][:, j]
    acima = (ys >= ly0 - 3.4) & (ys < ly0 - 0.6)                 # o sombreado de lado a lado (a sombra da almofada)
    g = orig[acima][:, cols].mean(0) / np.maximum(orig[acima][:, j].mean(0), 1.0)[None]      # (n, 3)
    reg[np.ix_(rows, cols)] = perfil[:, None, :] * g[None]
    fx0, fy0, fx1, fy1 = q["fio"]
    zf = (X >= fx0) & (X < fx1) & (Y >= fy0) & (Y < fy1) & (a_c < 0.01)
    b, r_ = reg[..., 0], reg[..., 2]
    quente = ((r_ - b) / np.maximum(r_, 1.0) > q["quente"]) & zf
    L = reg.mean(2, keepdims=True)
    branco = zf & ~quente & (L[..., 0] > 200)                     # o branco do lençol ali: a cor dele, na luz do px
    neutro = (reg[branco].mean(0) / max(float(L[branco].mean()), 1.0)) if branco.sum() > 10 else np.ones(3)
    reg = np.where(quente[..., None], L * neutro[None, None, :], reg)
    # 2. o lado esquerdo: o espelho do direito limpo
    ex0, ey0, ex1, ey1 = q["esq"]
    jm = _espelho_x(reg, xs, q["eixo"], s, o, jan)
    esp = reg[:, jm]
    w = G._pena(jan, s, o, q["esq"], "ltbr", 0.6) * (1 - a_c)
    reg = reg * (1 - w[..., None]) + esp * w[..., None]
    # 3. o meio: a metade esquerda do vão em pé, a direita espelhada
    (mx0, mx1), (my0, my1) = q["meio"]
    cols = (xs >= mx0) & (xs < mx1)
    reg = _interp_pe(reg, xs, ys, cols, my0, my1)
    (px0, px1), (py0, py1) = q["pontas"]                          # as pintas claras na ponta do travesseiro
    reg = _interp_pe(reg, xs, ys, (xs >= px0) & (xs < px1), py0, py1)
    jm = _espelho_x(reg, xs, q["eixo_meio"], s, o, jan)
    esp = reg[:, jm]
    w = G._pena(jan, s, o, q["meio_esp"], "rtb", 0.6) * (1 - a_c)
    reg = reg * (1 - w[..., None]) + esp * w[..., None]
    # 4. a beira das almofadas: nítida, a trama de 1,2 u para dentro (deslocada para dentro, da beira mais perto), no
    #    alfa do retângulo
    zb = np.zeros(a_c.shape, bool)
    for r in q["zonas_beira"]:
        zb |= (X >= r[0]) & (X < r[2]) & (Y >= r[1]) & (Y < r[3])
    H, W = a_c.shape
    k = max(1, int(round(q["desloc"] * s)))
    cor = orig.copy()
    perto = np.zeros(a_c.shape, bool)
    for (x0, y0, x1, y1) in q["almofadas"]:
        d4 = np.stack([X - x0, x1 - X, Y - y0, y1 - Y])
        dd = d4.min(0)
        borda = (dd > -0.6) & (dd < q["beira"]) & (X > x0 - 0.6) & (X < x1 + 0.6) & (Y > y0 - 0.6) & (Y < y1 + 0.6)
        perto |= borda
        lado = d4[:2].argmin(0)                    # só as beiras em pé (a de cima e a de baixo ficam)
        borda &= np.minimum(d4[2], d4[3]) > 0.3
        for li, (di, dj) in enumerate(((0, k), (0, -k))):
            m = borda & (lado == li)
            if m.any():
                ii, jj = np.nonzero(m)
                cor[ii, jj] = orig[np.clip(ii + di, 0, H - 1), np.clip(jj + dj, 0, W - 1)]
    sel = (perto & zb)[..., None]
    a3 = a_c[..., None]
    reg = np.where(sel, cor * a3 + reg * (1 - a3), reg)
    # 5. o resto de tom alaranjado nas pontas dos travesseiros, sob as almofadas do meio: a cor do lençol, na luz do px
    for (x0, y0, x1, y1) in q["neutros"]:
        zn = (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1) & (a_c < 0.01)
        b, r_ = reg[..., 0], reg[..., 2]
        qn = ((r_ - b) / np.maximum(r_, 1.0) > q["quente"]) & zn
        L = reg.mean(2, keepdims=True)
        reg = np.where(qn[..., None], L * neutro[None, None, :], reg)
    return _por(img, jan, reg)


# ----------------------------------------------------------------------------------------------------------------------
# Item 49 (o rótulo da sala íntima): o rótulo ficou centrado na largura livre (x≈1623), mas colado na poltrona verde (a
# base do texto em y≈1381 e o topo da poltrona em ≈1383,5), na ponta de baixo do piso livre acima do tapete (1228 a
# 1405). Ele sobe 54 u e vai 5 u para a esquerda: o centro do bloco de ≈(1623, 1369) para (1618, 1315), no meio do piso
# livre, com folga clara da poltrona. As letras (as de cada versão: a fonte da A na final A e no 12K A, a Kalam na final B
# e no 12K B) saem do lugar pelo alfa de escuridão contra o piso (`V.letras`) e vão inteiras para o lugar novo
# (deslocadas em px fracionários, na cor delas); no lugar antigo, o vinílico de 92 u à esquerda, nas mesmas linhas (as
# juntas deitadas casam), no tom de cada linha do lugar nas duas pontas (`_tabuas_x`); a poltrona (o px verde, com a
# sombra curta) fica.
def _verde(reg, s):
    """A poltrona verde (o px verde), com 0,8 u de folga macia em volta (a sombra curta dela)."""
    b, g, r = reg[..., 0], reg[..., 1], reg[..., 2]
    m = ((g > r + 8) & (g > b + 8)).astype(np.float32)
    k = max(1, int(round(0.8 * s)))
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1, 2 * k + 1)))
    return cv2.GaussianBlur(m, (0, 0), max(0.4 * s, 0.5))


ROTULO_INTIMA = dict(caixa=(1576.0, 1351.0, 1670.0, 1386.0),
                     zonas=[((1574.0, 1350.5, 1672.0, 1385.5), -92.0, "ltrb", "lr")],
                     desloc=(-5.0, -54.0), dif=45.0)


def rotulo_intima(img, s=1.0, o=(0.0, 0.0), q=ROTULO_INTIMA):
    # 1. as letras: o alfa e a cor
    jan, reg = _reg(img, s, o, q["caixa"], folga=2)
    zona = _verde(reg, s) < 0.01
    a, cor = V.letras(reg, zona, dif=q["dif"], escala=s, area_min=0.3, folga=0.8)
    if a.max() < 0.5:
        return img
    # 2. o piso do lugar antigo
    for zona, dx, lados, ganho in q["zonas"]:
        img = _tabuas_x(img, s, o, zona, dx, 1.2, 1.5, lados=lados, peca=_verde, ganho=ganho)
    # 3. as letras no lugar novo (o mesmo recorte, deslocado)
    ddx, ddy = q["desloc"]
    c0 = q["caixa"]
    nova = (c0[0] + ddx, c0[1] + ddy, c0[2] + ddx, c0[3] + ddy)
    jn, rn = _reg(img, s, o, nova, folga=2)
    # o deslocamento em px da imagem entre as duas janelas (fracionário)
    sx_ = (jan[0] + ddx * s) - jn[0]
    sy_ = (jan[1] + ddy * s) - jn[1]
    M = np.float32([[1, 0, sx_], [0, 1, sy_]])
    an = cv2.warpAffine(a, M, (rn.shape[1], rn.shape[0]), flags=cv2.INTER_LINEAR)
    rn = rn * (1 - an[..., None]) + cor[None, None, :] * an[..., None]
    return _por(img, jn, rn)


# ----------------------------------------------------------------------------------------------------------------------
# Item 74 (a mesa do escritório) e Obs. do item 20: o tampo de nogueira (2362,15 a 2410,5 x 1553,5 a 1673,3) tem o
# contorno escuro limpo, mas o piso em volta ficou com remendos de borda reta, mais claros, que cortam as réguas e a
# sombra do tampo: à esquerda (2359,5 a 2362,15, entre as cadeiras, y 1604 a 1623 — refeito de cadeira a cadeira —, e
# abaixo da de baixo, 1663 a 1673,3), embaixo (2357,6 a 2415 x 1673,3 a 1680) e à direita, abaixo da cadeira executiva (2410,5 a 2414 x 1632,5 a
# 1673,3). Cada remendo volta do vinílico das mesmas linhas ao lado (as juntas deitadas casam), no tom de cada linha do
# lugar nas pontas (`_tabuas_x`); por cima, a sombra macia do tampo no piso refeito (1 u à esquerda e 1,3 abaixo, como
# as peças pousadas em 17/11, na força da sombra que sobrou fora dos remendos). As cadeiras e o tampo ficam.
MESA = dict(tampo=(2362.15, 1553.5, 2410.5, 1673.3),
            # (zona, dx, lados, onde casar o tom: "l" só à esquerda, já na sombra do tampo, "lr" nas duas pontas)
            zonas=[((2359.4, 1603.8, 2362.2, 1630.8), -14.0, "tb", "l"),
                   ((2359.4, 1662.8, 2362.2, 1673.4), -22.0, "t", "l"),
                   ((2358.6, 1673.35, 2417.5, 1680.4), -60.0, "lrb", "lr"),
                   ((2410.45, 1632.5, 2415.2, 1673.4), 12.0, "rt", "lr")],
            # à esquerda, a sombra larga do tampo segue escurecendo até a beira (medida fora dos remendos, em y 1625 a
            # 1628: de ≈0,74 em x 2359,4 a ≈0,58 junto à beira, relativa ao piso de longe): a rampa a mais na faixa
            rampa=(2359.4, 2362.15, 0.78), curta=dict(forca=0.22, d=(-1.0, 1.3), sig=1.2),
            caixa=(2340.0, 1598.0, 2425.0, 1690.0))


def mesa_escritorio(img, s=1.0, o=(0.0, 0.0), q=MESA):
    for zona, dx, lados, ganho in q["zonas"]:
        img = _tabuas_x(img, s, o, zona, dx, 0.6, 1.5, lados=lados, ganho=ganho)
    jan, reg = _reg(img, s, o, q["caixa"], folga=3)
    xs, ys = V.coords(jan, s, o)
    a = V.cob([V.ret(*q["tampo"])], jan, s, o)
    h, w = a.shape
    # à esquerda: a rampa da sombra larga, só nas faixas refeitas
    r0, r1, f1 = q["rampa"]
    zl = np.clip(V.cob([V.ret(*zz[0]) for zz in q["zonas"] if zz[3] == "l"], jan, s, o), 0, 1) * (1 - a)
    rampa = 1 - (1 - f1) * np.clip((xs - r0) / (r1 - r0), 0, 1)
    # abaixo da quina do tampo, a mesma rampa, sumindo em 4 u para baixo (a faixa de baixo, refeita)
    zb = np.clip(V.cob([V.ret(*q["zonas"][2][0])], jan, s, o), 0, 1) * (1 - a)
    queda = np.clip(1 - (ys - q["tampo"][3]) / 4.0, 0, 1)
    zl = np.maximum(zl, zb * queda[:, None] * (xs[None, :] < r1 + 0.5))
    fator = 1 - (1 - rampa[None, :]) * zl
    # embaixo e à direita: a sombra curta das peças pousadas
    sh = q["curta"]
    Ms = np.float32([[1, 0, sh["d"][0] * s], [0, 1, sh["d"][1] * s]])
    sb = cv2.GaussianBlur(cv2.warpAffine(a, Ms, (w, h)), (0, 0), max(sh["sig"] * s, 0.6)) * (1 - a)
    z = np.clip(V.cob([V.ret(*zz[0]) for zz in q["zonas"] if zz[3] == "lr"], jan, s, o), 0, 1)
    z = cv2.GaussianBlur(z, (0, 0), max(0.3 * s, 0.5)) * (1 - a)
    fator *= 1 - sh["forca"] * sb * z
    reg *= fator[..., None]
    return _por(img, jan, reg)


# Obs. do item 20: manchas em forma de folha (feitas pela IA) no vinílico da suíte 3/escritório, à direita da cadeira
# executiva: 2441,7 a 2472,7 x 1552,4 a 1565,2 (uma régua inteira, de junta a junta), 2447,5 a 2481 x 1581,6 a 1587,6,
# 2455 a 2481 x 1652,6 a 1658,8 e uns riscos em 2431,5 a 2440 x 1639 a 1643,7. As três primeiras são réguas inteiras
# (de junta a junta, ou da junta até o armário): cada uma vira outra régua inteira das mesmas linhas, à esquerda (entre
# a mesa e as manchas), no tom dela; os riscos, o vinílico das mesmas linhas ao lado, no tom do lugar (`_tabuas_x`).
FOLHAS_S3 = [((2442.0, 1552.2, 2472.6, 1565.4), -30.4, "ltrb", ""),
             ((2447.2, 1581.2, 2481.9, 1588.0), -34.0, "ltb", ""),
             ((2455.2, 1652.2, 2481.9, 1659.2), -28.0, "ltb", ""),
             ((2430.8, 1638.6, 2441.0, 1644.2), 12.0, "ltrb", "lr")]


def folhas_s3(img, s=1.0, o=(0.0, 0.0), q=FOLHAS_S3):
    for zona, dx, lados, ganho in q:
        img = _tabuas_x(img, s, o, zona, dx, 0.5, 1.2, lados=lados, ganho=ganho)
    return img


# ----------------------------------------------------------------------------------------------------------------------
# Obs. do item 33, R8 e R19 (o banho master): duas linhas tracejadas cinza-escuras atravessam o chuveiro duplo e o
# compartimento do vaso (y≈1702,7 e ≈1726,5, de parede a parede), com "bolinhas" escuras
# (suportes) nas pontas, junto às paredes. No PDF da arquitetura (a base `POE642_CasaD_BASE_Terreo_v1`) a faixa é um
# retângulo tracejado com X nos dois compartimentos (faces: 774,85, 879,35, 888,05 e 947,35), o mesmo símbolo da área descoberta e dos jardins: um vão na laje
# (a claraboia sobre os chuveiros e o vaso), um elemento real e não uma projeção. Pela regra das claraboias (12/11, 13/11
# e 14/11: "na claraboia não precisa do X, apenas os traços na horizontal"; só o tracejado sinaliza, piso normal dentro)
# e pela dos tracejados (19/11: "clareie todos os tracejados para cinza claro", finos), as duas linhas ficam, mas no
# padrão das claraboias das Casas C e E: cinza claro (172), finas (0,6 u), traços de 6 u e vãos de 4 u. As linhas
# escuras saem (o mármore de 3,2 u acima ou abaixo, nas mesmas colunas) e os suportes das pontas também (o mármore de
# 7,5 u ao lado, nas mesmas linhas, já sem a linha velha), menos o vaso; as linhas novas param no vaso.
TRACEJADO_BM = dict(linhas=(1702.7, 1726.5), meia=1.25, dy=3.2,
                    pontas=[((774.95, 781.5), 7.5), ((872.5, 879.3), -7.5), ((888.1, 894.0), 7.5), ((940.5, 947.3), -7.5)],
                    meia_ponta=3.0, vaos=[(774.85, 879.35), (888.05, 947.35)], vaso=(900.6, 1716.0, 936.4, 1748.0),
                    traco=dict(cor=(172.0, 172.0, 172.0), larg=0.6, traco=6.0, vao=4.0))


def tracejado_bm(img, s=1.0, o=(0.0, 0.0), q=TRACEJADO_BM):
    vaso = [q["vaso"]]
    for k, y in enumerate(q["linhas"]):
        d = -q["dy"] if k == 0 else q["dy"]
        for x0, x1 in q["vaos"]:
            img = _copia_fora(img, s, o, (x0, y - q["meia"], x1, y + q["meia"]), (0.0, d), vaso)
        for (x0, x1), dxp in q["pontas"]:
            img = _copia_fora(img, s, o, (x0, y - q["meia_ponta"], x1, y + q["meia_ponta"]), (dxp, 0.0), vaso)
    for x0, x1 in q["vaos"]:
        img = F._tracejar(img, s, o, (x0, q["linhas"][0], x1, q["linhas"][1]), evitar=vaso, q=q["traco"], lados="tb")
    return img


def _copia_fora(img, s, o, r, d, objetos, pena=0.4):
    """`_copia` (todos os lados macios) menos os objetos (retângulos), que ficam."""
    m = pena + 3.0
    jan, reg = _reg(img, s, o, (r[0] - m, r[1] - m, r[2] + m, r[3] + m), folga=2)
    X0, Y0, X1, Y1 = jan
    DX, DY = int(round(d[0] * s)), int(round(d[1] * s))
    if Y0 + DY < 0 or Y1 + DY > img.shape[0]:
        return img
    fon = img[Y0 + DY:Y1 + DY, X0 + DX:X1 + DX].astype(np.float32)
    a = G._pena(jan, s, o, r, "ltrb", pena)
    if objetos:
        a *= 1 - np.clip(V.cob([V.ret(*b) for b in objetos], jan, s, o), 0, 1)
    reg = reg * (1 - a[..., None]) + fon * a[..., None]
    return _por(img, jan, reg)


# ----------------------------------------------------------------------------------------------------------------------
# Obs. do item 34 e R23-d (o tapete da suíte 3/escritório, 2307 a 2486,6 x 1366,3 a 1484,6): a trama ganhou remendos
# com textura de "texto de jornal" (2440 a 2488 x 1418 a 1480 e 2302 a 2340 x 1440 a 1470), faixas lisas em pé (2430 a
# 2444 e a beira esquerda, 2307 a 2330) e sombras azuladas largas e borradas sob o sofá (2340 a 2459 x 1398 a 1407) e à
# esquerda e abaixo da mesa de centro (2357 a 2430 x 1437 a 1468); a mesa tem duas marcas escuras fantasma no tampo
# (2390,5 a 2402,8 x 1438 a 1447). O miolo do tapete (2,2 u para dentro da beira, que fica) é tecido de novo por image
# quilting de um trecho limpo da trama (logo abaixo da sombra do sofá), na luz do tapete em volta (`G.refazer`: a razão
# imagem/trama alisada; as sombras e os remendos, fora da tolerância, não entram na luz), menos o sofá e a mesa e o
# canto de cima à direita, sob a mesinha redonda (fica como está); por cima, a sombra curta e macia do sofá e da mesa, neutra (`BT.SOMBRAS["movel"]`, a das peças da
# biblioteca), no lugar das azuladas. As marcas do tampo viram a nogueira de 14 u ao lado, nas mesmas linhas (os veios
# são em pé).
TAPETE_S3 = dict(zonas=[((2309.3, 1399.0, 2484.4, 1482.4), "ltrb"), ((2309.3, 1368.5, 2458.8, 1399.6), "lt")],
                 zona=(2309.3, 1368.5, 2484.4, 1482.4), fonte=(2392.0, 1409.0, 2440.0, 1425.0),
                 sofa=(2340.2, 1330.0, 2458.8, 1397.9), mesa=(2368.2, 1427.4, 2430.1, 1457.5),
                 tampo=((2390.5, 1438.0, 2402.8, 1447.0), (14.0, 0.0)))


def tapete_s3(img, s=1.0, o=(0.0, 0.0), q=TAPETE_S3):
    r, d = q["tampo"]
    img = _copia(img, s, o, r, d, "ltrb", 0.6)
    img = G.refazer(img, s, o, q["zonas"], objetos=[q["sofa"], q["mesa"]], textura=("quilt", q["fonte"]), sombra=0.0,
                    tol=0.05, luz_sig=7.0, pena=1.0)
    # a sombra curta e macia do sofá e da mesa no tapete novo
    jan, reg = _reg(img, s, o, (q["zona"][0] - 4, q["sofa"][1], q["zona"][2] + 4, q["zona"][3] + 4), folga=3)
    a = np.clip(V.cob([V.ret(*q["sofa"]), V.ret(*q["mesa"])], jan, s, o), 0, 1)
    f = np.ones(a.shape, np.float32)
    for sh in BT.SOMBRAS["movel"]:
        a_s = cv2.GaussianBlur(a, (0, 0), max(0.3, sh["sig"] * PX_M * s))
        Ms = np.float32([[1, 0, sh["dx"] * PX_M * s], [0, 1, sh["dy"] * PX_M * s]])
        a_s = cv2.warpAffine(a_s, Ms, (a.shape[1], a.shape[0]))
        f *= 1 - sh["forca"] * a_s
    z = np.clip(sum(G._pena(jan, s, o, r, lados, 1.0) for r, lados in q["zonas"]), 0, 1) * (1 - a)
    reg *= (1 - (1 - f) * z)[..., None]
    return _por(img, jan, reg)

# ----------------------------------------------------------------------------------------------------------------------
# Obs. do item 8 (o vinílico da suíte master em volta da poltrona e da mesinha): a cunha clara de um remendo antigo
# (680 a 690,8 x 1440,3 a 1451,2, o "V" mais claro junto à poltrona de cima) volta do vinílico das mesmas linhas 17 u à
# esquerda, no tom de cada linha do lugar nas pontas (`_tabuas_x`).
CUNHA_SM = ((679.8, 1440.3, 690.8, 1451.2), -17.0)


def cunha_sm(img, s=1.0, o=(0.0, 0.0), q=CUNHA_SM):
    zona, dx = q
    return _tabuas_x(img, s, o, zona, dx, 0.8, 1.5)


# ----------------------------------------------------------------------------------------------------------------------
# o retângulo de registro de cada correção no 12K (a janela que se mexe pode ser maior)
ITENS = {"lote_esq": (362.0, 100.0, 640.0, 1960.0), "lote_dir": (3100.0, 100.0, 3372.0, 1960.0),
         "abajures": (740.0, 1440.0, 980.0, 1570.0), "banho2_parede": (1990.0, 1520.0, 2150.0, 1700.0),
         "borda_s3": (2440.0, 1480.0, 2600.0, 1770.0), "glifo_s3": (2440.0, 1440.0, 2580.0, 1560.0),
         "cortina_geladeira": (1680.0, 1600.0, 1820.0, 1700.0), "fantasma_sm": (960.0, 1330.0, 1125.0, 1420.0),
         "cama_master": (760.0, 1330.0, 960.0, 1570.0), "rotulo_intima": (1470.0, 1240.0, 1770.0, 1430.0),
         "mesa_escritorio": (2300.0, 1540.0, 2480.0, 1720.0), "folhas_s3": (2340.0, 1540.0, 2500.0, 1680.0),
         "tracejado_bm": (740.0, 1580.0, 980.0, 1760.0), "tapete_s3": (2290.0, 1330.0, 2500.0, 1500.0),
         "cunha_sm": (620.0, 1400.0, 780.0, 1540.0)}
JANELA = {"lote_esq": (352.0, 140.0, 372.0, 1935.0), "lote_dir": (3362.0, 140.0, 3382.0, 1935.0),
          "borda_s3": (2525.0, 1490.0, 2540.0, 1762.0)}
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
