"""Casa E 1º Pavimento, 02/12 (2): as respostas do usuário às perguntas da conferência de 02/12 (`um_pav_casae_0212`).

1. "sim, troque": os criados da suíte master, que eram caixas quadradas, viram os redondos do PDF (Ø 35, nos círculos
   do ARQ_LAYOUT HUMANIZAÇÃO), com o criado redondo da biblioteca da E (`suite-master/criado-redondo.png`).
2. "gire": a poltrona da sala íntima, reta (virada para a esquerda), vai para a pose do PDF: girada, de frente para o
   tapete e o sofá, no tamanho do PDF (a mesma peça da biblioteca, `sala-intima/poltrona-intima-e.png`).
3. "portas de madeira": as portas de giro dos banhos (vaso do banho master e banhos 1 a 4), que eram uma barra de
   bronze, recebem a folha de madeira clara com o fio escuro das suítes (o padrão da Casa D, `portas_casae_1711.folha`),
   no retângulo da folha do PDF.
4. "travertino veiado": a escada (DESCE PARA O TÉRREO) troca a textura escovada pelo travertino da opção 2 dos pisos
   (Navona marfim, `travertino_terreo_casaa_2511`), o veio ao comprido do degrau; o tom de cada degrau, as sombras dos
   espelhos, a diagonal do corte e o ▶ D ficam.
5. "iguala o tom": o Bege Bahia das varandas das suítes 2 e 1 no tom da varanda grande (o ganho por canal que leva a
   mediana de cada uma à da grande, na mesma imagem).

Final, prancha e 12K A e B (no 12K, pelo registro local de cada item, como em `um_pav_casae_0212`).

  python3 um_pav_casae_0212b.py [item ...]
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
import portas_casae_1711 as PO                   # noqa: E402
import travertino_terreo_casaa_2511 as TV        # noqa: E402

PLANTA = "E_1Pavimento"
DZ = json.loads((EP.PROJ / "POE642_Book/checklist/dados/doze_k.json").read_text())[PLANTA]
AQUI = Path(__file__).resolve().parent
BIB = EP.PROJ / "POE642_CasaE/biblioteca-objetos/03-primeiro-pavimento"
PX_M = 59.7059                                   # unidades (px da final) por metro
# a sombra dos móveis (`biblioteca_terreo_casaa_1211.SOMBRAS["movel"]`: em metros; a luz de cima, à direita)
SOMBRA = [{"dx": -0.05, "dy": 0.05, "sig": 0.06, "forca": 0.34}, {"dx": 0.0, "dy": 0.0, "sig": 0.025, "forca": 0.18}]


def _ler(rel):
    P = cv2.imread(str(BIB / f"{rel}.png"), cv2.IMREAD_UNCHANGED)
    if P.shape[2] == 3:
        P = np.dstack([P, np.full(P.shape[:2], 255, np.uint8)])
    P = P.astype(np.float32)
    ys, xs = np.nonzero(P[..., 3] > 8)
    return np.ascontiguousarray(P[ys.min():ys.max() + 1, xs.min():xs.max() + 1])


def _pousar(img, s, o, P, cx, cy, L, D, ang, sombra=SOMBRA, ss=2):
    """A peça P (BGRA) com L (largura, o eixo u do PNG) x D (o eixo v) unidades, o centro em (cx, cy), girada `ang`
    graus (o eixo v do PNG, a frente da peça, vai para (-sen, cos)), com a sombra dos móveis por baixo."""
    Wt, Ht = max(2, int(round(L * s * ss))), max(2, int(round(D * s * ss)))
    # o alfa 1 px para dentro (a franja clara do recorte do PNG) e a cor pré-multiplicada (sem o halo na borda)
    a0 = cv2.erode(P[..., 3], np.ones((3, 3), np.uint8)) / 255.0
    Pp = np.dstack([P[..., :3] * a0[..., None], a0 * 255.0]).astype(np.float32)
    Pt = cv2.resize(Pp, (Wt, Ht), interpolation=cv2.INTER_AREA)
    r = 0.5 * float(np.hypot(L, D)) + 8.0
    jan, reg = SC._reg(img, s, o, (cx - r, cy - r, cx + r, cy + r), folga=2)
    X0, Y0, X1, Y1 = jan
    c, sn = np.cos(np.radians(ang)), np.sin(np.radians(ang))
    xc, yc = (cx - o[0]) * s - X0, (cy - o[1]) * s - Y0
    # px do PNG reduzido (u, v) -> px da janela: o centro do PNG no centro da peça
    A = np.float64([[c, -sn], [sn, c]]) / ss
    t = np.float64([xc, yc]) - A @ np.float64([Wt / 2.0, Ht / 2.0]) - 0.5 + A @ np.float64([0.5, 0.5])
    M = np.hstack([A, t[:, None]]).astype(np.float32)
    W, H = X1 - X0, Y1 - Y0
    Pw = cv2.warpAffine(Pt, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    a = np.clip(Pw[..., 3] / 255.0, 0, 1)
    for q in sombra:
        dx, dy = q["dx"] * PX_M * s, q["dy"] * PX_M * s
        Ms = np.float32([[1, 0, dx], [0, 1, dy]])
        sb = cv2.GaussianBlur(cv2.warpAffine(a, Ms, (W, H)), (0, 0), max(0.5, q["sig"] * PX_M * s))
        reg = reg * (1 - q["forca"] * sb * (1 - a))[..., None]
    reg = reg * (1 - a[..., None]) + Pw[..., :3]
    return SC._por(img, jan, reg)


# ----------------------------------------------------------------------------------------------------------------------
# 1. Os criados da suíte master: as caixas quadradas (1465-1501 e 1632-1668 x 568-604) e a sombra delas saem (a madeira
# da mesma fiada, 37 unidades para fora: as réguas correm deitadas), e entra o criado redondo nos círculos do PDF,
# no carvalho claro dos criados de antes.
CRIADOS = [dict(limpa=(1462.5, 567.6, 1502.6, 608.0), d=(-37.0, 0.0), lados="ltb", centro=(1482.6, 586.0)),
           dict(limpa=(1631.0, 567.6, 1671.5, 608.0), d=(37.0, 0.0), lados="rtb", centro=(1650.0, 586.0))]
CRIADO_D = 35.0


CRIADO_COR = (114.0, 154.0, 195.0)              # BGR: o carvalho claro dos criados quadrados de antes (a mediana)


def criados(img, s=1.0, o=(0.0, 0.0)):
    import mobiliario_terreo_casae_1611 as MBE
    P = MBE.tingir_madeira(_ler("suite-master/criado-redondo"), CRIADO_COR)
    for q in CRIADOS:
        img = SC._copia(img, s, o, q["limpa"], q["d"], lados=q["lados"], pena=1.5)
        img = _pousar(img, s, o, P, *q["centro"], CRIADO_D, CRIADO_D, 0.0)
    return img


# ----------------------------------------------------------------------------------------------------------------------
# 2. A poltrona da sala íntima: a de antes (reta, 2088-2141 x 1281-1333) e a sombra saem; no tapete, na metade de cima
# a faixa limpa de logo acima (1240-1275, a partir de x 2079,5: à esquerda está o braço do sofá; a faixa estreita de
# 2073 a 2080,5, sob o braço, vem de 20 unidades à esquerda) e na de baixo a de logo
# abaixo (1348-1383), nas mesmas colunas (a borda dele segue reta); no piso, a madeira da mesma fiada, à direita. A
# borda do tapete (o px onde o piso começa) é medida em cada imagem, logo acima da poltrona. A poltrona entra na pose
# do PDF: o centro em (2114,4; 1303,1), 46,5 x 45,5 (a largura dos braços e a profundidade do PDF), a frente para
# (-0,873; 0,488): o eixo v do PNG (a frente) girado 60,8°.
POLTRONA = dict(x0=2079.5, x0b=2073.0, x1=2147.0, y0=1275.0, ym=1310.0, y1=1345.0, d_cima=-35.0, d_baixo=38.0,
                d_piso=36.0, faixa=(2073.0, 1279.0, 2080.5, 1310.0), d_faixa=-20.0,
                centro=(2114.4, 1303.1), L=46.5, D=45.5, ang=60.8, borda=(2104.0, 1262.0, 2128.0, 1274.0))


def _borda_tapete(img, s, o, r):
    jan, reg = SC._reg(img, s, o, r, folga=0)
    rb = (reg[..., 2] - reg[..., 0]).mean(0)
    lim = 0.5 * (np.percentile(rb, 10) + np.percentile(rb, 90))
    i = int(np.argmax(rb > lim))
    return (jan[0] + i) / s + o[0]


def poltrona(img, s=1.0, o=(0.0, 0.0), q=POLTRONA):
    xb = _borda_tapete(img, s, o, q["borda"])
    a0, b0, a1, b1 = q["faixa"]                     # (as de cima descem 2,5 sob a de baixo: a emenda entre duas limpas)
    img = SC._copia(img, s, o, (a0, b0, a1, b1 + 2.5), (q["d_faixa"], 0.0), lados="lt", pena=1.5)
    img = SC._copia(img, s, o, (q["x0"], q["y0"], xb, q["ym"] + 2.5), (0.0, q["d_cima"]), lados="lt", pena=2.5)
    img = SC._copia(img, s, o, (q["x0b"], q["ym"], xb, q["y1"]), (0.0, q["d_baixo"]), lados="ltb", pena=2.5)
    img = SC._copia(img, s, o, (xb, q["y0"], q["x1"], q["y1"]), (q["d_piso"], 0.0), lados="rtb", pena=1.5)
    return _pousar(img, s, o, _ler("sala-intima/poltrona-intima-e"), *q["centro"], q["L"], q["D"], q["ang"])


# ----------------------------------------------------------------------------------------------------------------------
# 3. As portas de giro dos banhos: a barra de bronze (e, no vaso do banho master, o fio cinza da folha antiga acima
# dela) vira o quartzito de logo ao lado, do lado do banho (`d`, longe da parede); a folha entra no retângulo do PDF
# (`portas_casae_1711.portas`, com o desvio do render), na madeira clara com o fio escuro das portas das suítes.
PORTAS_B = {
    "porta_b1": dict(limpa=(2355.0, 1032.9, 2417.0, 1038.0), d=(0.0, -5.0), folha=(2356.0, 1034.3, 2409.7, 1036.7)),
    "porta_b2": dict(limpa=(2359.0, 665.7, 2414.0, 670.8), d=(0.0, -5.0), folha=(2360.0, 667.1, 2413.7, 669.5)),
    "porta_b4": dict(limpa=(1554.2, 1118.6, 1603.2, 1123.9), d=(0.0, 5.0), folha=(1555.2, 1120.3, 1603.0, 1122.7)),
    "porta_b3": dict(limpa=(1553.4, 1298.8, 1604.2, 1303.8), d=(0.0, -5.0), folha=(1556.2, 1300.0, 1604.0, 1302.4)),
    "porta_vaso": dict(limpa=(1751.4, 712.2, 1756.0, 773.5), d=(5.0, 0.0), folha=(1752.4, 724.7, 1754.8, 772.5),
                       pinta=(1744.4, 716.0, 1747.7, 729.5)),
}


class _Mapa:
    def __init__(self, s, o):
        self.s, self.o = s, o

    def ret(self, r):
        return ((r[0] - self.o[0]) * self.s, (r[1] - self.o[1]) * self.s,
                (r[2] - self.o[0]) * self.s, (r[3] - self.o[1]) * self.s)


def _porta(nome):
    q = PORTAS_B[nome]

    def f(img, s=1.0, o=(0.0, 0.0)):
        if "pinta" in q:                            # os pontinhos (branco e bronze) na face da parede junto ao vão
            jan, reg = SC._reg(img, s, o, q["pinta"], folga=1)
            m = ((reg.mean(2) > 100) & (V.cob([V.ret(*q["pinta"])], jan, s, o) > 0.5)).astype(np.uint8)
            if m.any():
                m = cv2.dilate(m, np.ones((3, 3), np.uint8))
                reg = reg * (1 - m[..., None]) + np.float32((80, 80, 81)) * m[..., None]
                img = SC._por(img, jan, reg)
        img = SC._copia(img, s, o, q["limpa"], q["d"], lados="lrtb", pena=0.6)
        fx0, fy0, fx1, fy1 = q["folha"]
        out = img.copy()
        PO.folha(out, _Mapa(s, o), q["folha"], (fy1 - fy0) > (fx1 - fx0), 2120 + len(nome))
        return out
    f.__name__ = nome
    return f


for _n in PORTAS_B:
    globals()[_n] = _porta(_n)


# ----------------------------------------------------------------------------------------------------------------------
# 4. A escada: dentro de cada pedaço de degrau (os degraus partidos pelos fios escuros dos espelhos e pela diagonal do
# corte), o tom vem do próprio degrau (a mediana de cada coluna, alisada 1 unidade de lado, vezes o tom de cada linha,
# alisado 4 unidades): a sombra junto ao espelho fica, os riscos em pé saem; por cima, o travertino da opção 2 (o
# mesmo dos pisos: 1,2 m por quadro, espelhado, nas coordenadas da imagem), girado para o veio correr ao comprido do
# degrau. Os fios, a diagonal, o ▶ D e as bordas ficam como estão.
ESCADA = dict(r=(1879.5, 959.0, 2216.5, 1048.0), fio_px=1.2, fio_lim=9.0, fio_dil=0.35, L_min=140.0, area_min=60.0,
              col_sig=1.0, lin_sig=4.0, m=1.2)
_TEX = {}


def _tex(lado):
    if lado not in _TEX:
        T = cv2.imread(str(TV.TEX / TV.PISO["textura"])).astype(np.float32)
        T = cv2.rotate(T, cv2.ROTATE_90_CLOCKWISE)
        T = cv2.resize(T, (lado, lado), interpolation=cv2.INTER_AREA)
        T2 = np.concatenate([T, T[:, ::-1]], 1)
        T2 = np.concatenate([T2, T2[::-1]], 0)
        _TEX[lado] = T2 / T2.reshape(-1, 3).mean(0)[None, None]
    return _TEX[lado]


def escada(img, s=1.0, o=(0.0, 0.0), q=ESCADA):
    jan, reg = SC._reg(img, s, o, q["r"], folga=0)
    X0, Y0, X1, Y1 = jan
    L = reg.mean(2)
    k = max(1, int(round(q["fio_px"] * s)))
    Lmax = cv2.dilate(L, np.ones((1, 2 * k + 1), np.float32))
    Lmax = np.maximum(Lmax, cv2.dilate(L, np.ones((2 * k + 1, 1), np.float32)))
    fio = ((Lmax - L) > q["fio_lim"]) | (L < q["L_min"])
    kd = max(1, int(round(q["fio_dil"] * s)))
    fio = cv2.dilate(fio.astype(np.uint8), np.ones((2 * kd + 1, 2 * kd + 1), np.uint8)) > 0
    dentro = V.cob([V.ret(*q["r"])], jan, s, o) > 0.999
    miolo = (dentro & ~fio).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(miolo, 4)
    base = reg.copy()
    usado = np.zeros(L.shape, bool)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] < q["area_min"] * s * s:
            continue
        x, y, w, h = st[i, 0], st[i, 1], st[i, 2], st[i, 3]
        mk = lab[y:y + h, x:x + w] == i
        sub = reg[y:y + h, x:x + w]
        col = np.zeros((w, 3), np.float32)
        ok = np.zeros(w, bool)
        for j in range(w):
            v = sub[mk[:, j], j]
            if len(v) >= 3:
                col[j] = np.median(v, 0)
                ok[j] = True
        if ok.sum() < 2:
            continue
        idx = np.arange(w)
        for c in range(3):
            col[:, c] = np.interp(idx, idx[ok], col[ok, c])
        sg = max(0.6, q["col_sig"] * s)
        col = cv2.GaussianBlur(col[None], (0, 0), sigmaX=sg, sigmaY=0.01)[0] if w > 2 else col
        Lc = col.mean(1)
        rat = np.where(mk, sub.mean(2) / np.maximum(Lc[None, :], 1.0), np.nan)
        lin = np.nanmedian(np.where(mk, rat, np.nan), axis=1)
        okl = ~np.isnan(lin)
        if okl.sum() < 2:
            continue
        lin = np.interp(np.arange(h), np.arange(h)[okl], lin[okl]).astype(np.float32)
        lin = cv2.GaussianBlur(lin[:, None], (0, 0), sigmaX=0.01, sigmaY=max(0.6, q["lin_sig"] * s))[:, 0]
        b = col[None, :, :] * lin[:, None, None]
        base[y:y + h, x:x + w] = np.where(mk[..., None], b, base[y:y + h, x:x + w])
        usado[y:y + h, x:x + w] |= mk
    lado = max(8, int(round(q["m"] * PX_M * s)))
    T2 = _tex(lado)
    TT = TV.textura_em(T2, np.arange(X0, X1), np.arange(Y0, Y1))
    novo = base * TT
    a = cv2.GaussianBlur(usado.astype(np.float32), (0, 0), max(0.4, 0.3 * s)) * usado
    return SC._por(img, jan, reg * (1 - a[..., None]) + novo * a[..., None])


# ----------------------------------------------------------------------------------------------------------------------
# 5. O tom das varandas das suítes: na máscara do Bege das varandas (`bege_1pav_casae_0212.png`, em px da final), o
# ganho por canal que leva a mediana de cada varanda (a da suíte 2 e a da suíte 1) à da varanda grande, na mesma imagem.
BEGE_MASCARA = AQUI / "bege_1pav_casae_0212.png"
VARANDAS = dict(grande=(1170.0, 530.0, 1395.0, 1535.0), suites=[(2480.0, 680.0, 2566.0, 925.0),
                                                                 (2480.0, 1045.0, 2566.0, 1295.0)])
_MASC = {}


def _mascara_bege(jan, s, o):
    if "m" not in _MASC:
        _MASC["m"] = (cv2.imread(str(BEGE_MASCARA), 0) > 127).astype(np.float32)
    M = _MASC["m"]
    X0, Y0, X1, Y1 = jan
    u = ((np.arange(X0, X1) + 0.5) / s + o[0] - 0.5).astype(np.float32)
    v = ((np.arange(Y0, Y1) + 0.5) / s + o[1] - 0.5).astype(np.float32)
    mx, my = np.meshgrid(u, v)
    return cv2.remap(M, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)


def _mediana(img, s, o, r):
    jan, reg = SC._reg(img, s, o, r, folga=0)
    m = _mascara_bege(jan, s, o) > 0.99
    k = max(1, int(round(2 * s)))
    m = cv2.erode(m.astype(np.uint8), np.ones((2 * k + 1, 2 * k + 1), np.uint8)) > 0
    m &= reg.mean(2) > 150
    return np.median(reg[m], 0)


def varandas_tom(img, s=1.0, o=(0.0, 0.0), q=VARANDAS):
    alvo = _mediana(img, s, o, q["grande"])
    for r in q["suites"]:
        g = alvo / np.maximum(_mediana(img, s, o, r), 1.0)
        jan, reg = SC._reg(img, s, o, r, folga=2)
        m = _mascara_bege(jan, s, o)[..., None]
        img = SC._por(img, jan, reg * (1 + (g[None, None] - 1) * m))
        print(f"      varanda {r[:2]}: ganho {np.round(g[::-1], 3)}")
    return img


# ----------------------------------------------------------------------------------------------------------------------
ITENS = {"varandas_tom": (1160.0, 520.0, 2575.0, 1545.0), "criados": (1440.0, 550.0, 1700.0, 625.0),
         "poltrona": (2050.0, 1230.0, 2200.0, 1390.0),
         **{n: (q["limpa"][0] - 25.0, q["limpa"][1] - 25.0, q["limpa"][2] + 25.0, q["limpa"][3] + 25.0)
            for n, q in PORTAS_B.items()},
         "escada": (1860.0, 940.0, 2240.0, 1070.0)}
ORDEM = list(ITENS)
DZS = {PLANTA: DZ}


def _itens():
    return ITENS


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
