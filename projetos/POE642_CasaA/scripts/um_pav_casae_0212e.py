"""Casa E 1º Pavimento, 02/12 (5): a cortina, as folhas de vidro e a soleira das portas de vidro das suítes 1 a 4
(`um_pav_casae_0212d` antes).

Usuário, 02/12: "corrigir cortina e folha de vidro e soleira" (a porta da suíte 1 para a varanda), "na suite 2 também",
"na suite 3 e 4 também".

As 4 portas são de correr, de 3 folhas de vidro em 3 trilhos escalonados, sobre a soleira creme (o PDF e a porta da
suíte master, que está certa); a cortina C4 vai de parede a parede (os 2 panos do PDF na mesma linha unidos num trilho
só, como na master e em `cortinas_1pav_casae_1711`).
- Cortina: nas 4, a cortina e o trilho grafite paravam antes da parede (no terço de baixo das suítes 1, 2 e 4, no alto
  da suíte 3) e o vinílico ia por cima até a soleira. A C4 entra de novo no trecho inteiro, da face de uma parede à da
  outra (`CORTINA`, o mesmo desenho: `regras_terreo_casab_1311.cortina_desenho` com o pano de 0,22 m e o linho 0,82 de
  `cortinas_padrao_casad_1611`), na fase das ondas da cortina que já estava (procurada na final), na final e no 12K na
  resolução dele. A sombra de móvel só no trecho novo (no resto, a de antes fica).
- Folhas e soleira: nas suítes 3 e 4 estão inteiras. Nas suítes 1 e 2 a 3ª folha (no trilho de dentro) sumia sob o
  vinílico a partir de ~1/3 dela, sem o fim na parede; o terço de baixo da faixa da soleira (da soleira à linha da
  esquadria) vem do terço de cima da mesma porta girado 180° em torno do eixo da faixa: a 1ª folha (o trilho de fora,
  com o canto de bronze na parede) vira a 3ª (o trilho de dentro, com o canto na parede de baixo).

  python3 um_pav_casae_0212e.py          # final, prancha e 12K A e B
"""
import os
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
sys.path.insert(0, str(Path(__file__).resolve().parent))
import esquadrias_pretas_1911 as EP              # noqa: E402
import subsolo_casad_3011 as SC                  # noqa: E402
import um_pav_casae_0212b as B2                  # noqa: E402
import um_pav_casae_0212c as C                   # noqa: E402

# As portas (unidades da final; o centro do px X da final é a unidade X): o lado do vidro, a linha da cortina (`ex`,
# a do PDF: `final3840_casac.trechos_cortina_tc`), as faces das paredes na linha da cortina (`cort`) e na da soleira
# (`sol`); nas suítes 1 e 2, as colunas da faixa da soleira (da linha da esquadria à de dentro) e a 1ª linha refeita
# (logo abaixo do canto de bronze da 2ª emenda).
JANELAS = {
    "suite 4": dict(lado="esquerda", ex=1413.3, cort=(891.5, 1108.5), sol=(902.5, 1094.5)),
    "suite 3": dict(lado="esquerda", ex=1413.3, cort=(1313.5, 1532.5), sol=(1326.5, 1518.5)),
    "suite 2": dict(lado="direita", ex=2475.6, cort=(683.5, 921.5), sol=(693.5, 909.5), faixa=(2479, 2488), de=840),
    "suite 1": dict(lado="direita", ex=2475.6, cort=(1049.5, 1288.5), sol=(1061.5, 1277.5), faixa=(2479, 2488),
                    de=1208),
}
CORTINA = dict(tom=0.82, prof=13.0, rampa=4.0, busca=(0.0, 40.0, 0.25))


# ----------------------------------------------------------------------------------------------------------------------
# 1. A 3ª folha das suítes 1 e 2: o terço de cima girado 180°
def folha3(img, J, s=1.0, o=(0.0, 0.0)):
    a, b = J["faixa"]
    ya, yb = J["sol"]
    cx, cy = a + b, ya + yb                       # u' = cx - u, v' = cy - v
    r = (a - 0.5, J["de"] - 0.5, b + 0.5, yb)
    jan, reg = SC._reg(img, s, o, r, folga=0)
    X0, Y0, X1, Y1 = jan
    yy, xx = np.mgrid[Y0:Y1, X0:X1].astype(np.float32)
    u = (xx + 0.5) / s + o[0] - 0.5
    v = (yy + 0.5) / s + o[1] - 0.5
    us, vs = cx - u, cy - v
    mx = ((us - o[0] + 0.5) * s - 0.5).astype(np.float32)
    my = ((vs - o[1] + 0.5) * s - 0.5).astype(np.float32)
    fonte = cv2.remap(img, mx, my, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    # dentro da faixa (as colunas a..b) e das linhas de..yb; a emenda de cima em 2 unidades
    w = np.clip((v - (J["de"] - 0.5)) / 2.0, 0, 1) * ((u > a - 0.5) & (u < b + 0.5)) * (v < yb)
    reg = reg * (1 - w[..., None]) + fonte * w[..., None]
    return SC._por(img, jan, reg)


# ----------------------------------------------------------------------------------------------------------------------
# 2. A cortina C4 de parede a parede
def _desenho(J, d, q=CORTINA):
    """(P, cx, cy, larg, alt) da C4 no trecho de J, com o lado ancorado do desenho estendido d unidades (a fase)."""
    import regras_terreo_casab_1311 as RT
    t0, t1 = J["cort"]
    if J["lado"] == "direita":                    # o desenho começa em t0 (o PNG girado -90°)
        t0 = t0 - d
    else:                                         # começa em t1
        t1 = t1 + d
    qc = dict(RT.CORTINAS_TB, prof_px=q["prof"])
    P, cx, cy, wt, ht = RT.cortina_desenho({"o": "v", "v": J["lado"], "ex": J["ex"], "t0": t0, "t1": t1}, qc)
    P = P.copy()
    P[..., :3] *= q["tom"]
    return P, cx, cy, wt, ht


def _alfa_cor(P, cx, cy, L, D, jan, s, o, ss=2):
    """O PNG pré-multiplicado na janela (como `um_pav_casae_0212b._pousar`, sem giro): (cor, alfa)."""
    Wt, Ht = max(2, int(round(L * s * ss))), max(2, int(round(D * s * ss)))
    a0 = cv2.erode(P[..., 3], np.ones((3, 3), np.uint8)) / 255.0
    Pp = np.dstack([P[..., :3] * a0[..., None], a0 * 255.0]).astype(np.float32)
    Pt = cv2.resize(Pp, (Wt, Ht), interpolation=cv2.INTER_AREA)
    X0, Y0, X1, Y1 = jan
    xc, yc = (cx - o[0]) * s - X0, (cy - o[1]) * s - Y0
    A = np.float64([[1, 0], [0, 1]]) / ss
    t = np.float64([xc, yc]) - A @ np.float64([Wt / 2.0, Ht / 2.0]) - 0.5 + A @ np.float64([0.5, 0.5])
    M = np.hstack([A, t[:, None]]).astype(np.float32)
    Pw = cv2.warpAffine(Pt, M, (X1 - X0, Y1 - Y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT,
                        borderValue=0)
    return Pw[..., :3], np.clip(Pw[..., 3] / 255.0, 0, 1)


def _caixa(J, margem=12.0):
    c = J["ex"]
    t0, t1 = J["cort"]
    return (c - 16.0 - margem, t0 - 2.0, c + 16.0 + margem, t1 + 2.0)


def _parede(reg):
    """Os px de parede (o cinza escuro sem cor) da janela."""
    lum = reg.mean(axis=2)
    cro = reg.max(axis=2) - reg.min(axis=2)
    return (lum < 105) & (cro < 18)


def _curtina_velha(reg):
    """O quanto cada px é a cortina de antes (o linho e o trilho sem cor) e não o vinílico (R - B ~ 77)."""
    return np.clip(1 - ((reg[..., 2] - reg[..., 0]) - 30.0) / 30.0, 0, 1)


def fase(img, J, q=CORTINA):
    """A extensão d (unidades) do lado ancorado que põe as ondas da C4 nas da cortina de antes, na final: a maior
    correlação da luz do pano (a C4 sobre um fundo liso) com a de antes, linha a linha (sem a média de cada linha: o
    fundo das ondas é o vinílico ou, nas suítes 1 e 2, o tapete), nas linhas em que a cortina de antes está."""
    jan, reg = SC._reg(img, 1.0, (0.0, 0.0), _caixa(J), folga=0)
    X0, Y0, X1, Y1 = jan
    ex = J["ex"]
    c0 = ex - 4.5 if J["lado"] == "esquerda" else ex + 4.5 - q["prof"]
    xs, ys = np.arange(X0, X1), np.arange(Y0, Y1)
    zona = (xs >= c0 + 1) & (xs <= c0 + q["prof"] - 1)
    t0, t1 = J["cort"]
    linhas = (_curtina_velha(reg)[:, zona].mean(axis=1) > 0.25) & (ys > t0) & (ys < t1)
    uso = linhas & (ys > t0 + 2) & (ys < t1 - 2)
    alvo = reg.mean(axis=2)[:, zona][uso]
    alvo = alvo - alvo.mean(axis=1, keepdims=True)
    melhor = (-9.0, 0.0)
    for d in np.arange(*q["busca"]):
        P, cx, cy, wt, ht = _desenho(J, d, q)
        cor, a = _alfa_cor(P, cx, cy, wt, ht, jan, 1.0, (0.0, 0.0))
        m = (cor.mean(axis=2) + 150.0 * (1 - a))[:, zona][uso]
        m = m - m.mean(axis=1, keepdims=True)
        c = float((m * alvo).sum() / np.sqrt((m * m).sum() * (alvo * alvo).sum() + 1e-9))
        if c > melhor[0]:
            melhor = (c, float(d))
    return melhor[1], melhor[0], linhas, jan


def cortina(img, J, d, novas, s=1.0, o=(0.0, 0.0), q=CORTINA):
    """A C4 do trecho de J (fase d) por cima, de parede a parede; a sombra só nas linhas novas (`novas`: (v0, v1) em
    unidades, as linhas em que a cortina de antes não estava), com `rampa` unidades de emenda."""
    jan, reg = SC._reg(img, s, o, _caixa(J), folga=2)
    X0, Y0, X1, Y1 = jan
    par = _parede(reg)
    P, cx, cy, wt, ht = _desenho(J, d, q)
    cor, a = _alfa_cor(P, cx, cy, wt, ht, jan, s, o)
    yy = (np.arange(Y0, Y1) + 0.5) / s + o[1] - 0.5
    t0, t1 = J["cort"]
    dentro = ((yy > t0) & (yy < t1)).astype(np.float32)[:, None]
    a = a * dentro
    cor = cor * dentro[..., None]
    # a sombra de móvel (as 2 de `biblioteca_terreo_casaa_1211.SOMBRAS["movel"]`) só nas linhas novas
    w = np.zeros(len(yy), np.float32)
    for v0, v1 in novas:
        w = np.maximum(w, np.clip(np.minimum(yy - v0, v1 - yy) / q["rampa"] + 0.5, 0, 1))
    W, H = X1 - X0, Y1 - Y0
    for sq in B2.SOMBRA:
        dx, dy = sq["dx"] * B2.PX_M * s, sq["dy"] * B2.PX_M * s
        Ms = np.float32([[1, 0, dx], [0, 1, dy]])
        sb = cv2.GaussianBlur(cv2.warpAffine(a, Ms, (W, H)), (0, 0), max(0.5, sq["sig"] * B2.PX_M * s))
        reg = reg * (1 - sq["forca"] * sb * (1 - a) * w[:, None])[..., None]
    novo = reg * (1 - a[..., None]) + cor
    novo[par] = reg[par]                          # a parede fica (as pontas da cortina param na face)
    return SC._por(img, jan, novo)


def linhas_novas(J, linhas, jan):
    """(v0, v1) das linhas do trecho sem a cortina de antes (na final), em unidades."""
    X0, Y0, X1, Y1 = jan
    t0, t1 = J["cort"]
    ys = np.arange(Y0, Y1)
    sem = (~linhas) & (ys > t0) & (ys < t1)
    out, ini = [], None
    for y, f in zip(ys, sem):
        if f and ini is None:
            ini = y
        if not f and ini is not None:
            out.append((ini - 0.5, y - 0.5))
            ini = None
    if ini is not None:
        out.append((ini - 0.5, ys[-1] + 0.5))
    return [(a, b) for a, b in out if b - a >= 10]          # (os vãos curtos são o fundo claro entre as ondas)


# ----------------------------------------------------------------------------------------------------------------------
def aplicar(img, plano, s=1.0, o=(0.0, 0.0)):
    for nome, J in JANELAS.items():
        if "faixa" in J:
            img = folha3(img, J, s, o)
        d, novas = plano[nome]
        img = cortina(img, J, d, novas, s, o)
    return img


def main():
    fin = cv2.imread(str(C.FINAL))
    plano = {}
    for nome, J in JANELAS.items():
        d, c, linhas, jan = fase(fin, J)
        novas = linhas_novas(J, linhas, jan)
        plano[nome] = (d, novas)
        faixas = [(round(a), round(b)) for a, b in novas]
        print(f"[0212e] {nome}: fase {d:.2f} (correlação {c:.2f}); linhas novas {faixas}")
    fin = aplicar(fin, plano)
    cv2.imwrite(str(C.FINAL), fin)
    pf = EP.PROJ / "POE642_CasaE/entrega/POE642_CasaE_PH_1Pavimento_entrega.png"
    pr = cv2.imread(str(pf))
    pr[:2160] = fin
    cv2.imwrite(str(pf), pr)
    print("   final e prancha")
    for op in os.environ.get("OPCOES", "AB"):
        rel = EP.PROJ / f"POE642_CasaE/entrega/POE642_CasaE_PH_1Pavimento_12K_opcao_{op}.jpg"
        pil = Image.open(rel)
        dpi = pil.info.get("dpi", (743, 743))
        im = cv2.cvtColor(np.array(pil.convert("RGB")), cv2.COLOR_RGB2BGR)
        del pil
        im = aplicar(im, plano, C.S12, C.O12)
        Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).save(rel, quality=95, subsampling=0, dpi=dpi)
        print(f"   12K {op}")
        del im


if __name__ == "__main__":
    main()
