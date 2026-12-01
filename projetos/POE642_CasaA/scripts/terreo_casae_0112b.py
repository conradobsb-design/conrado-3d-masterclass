"""Casa E Térreo, 01/12 (b): os pedidos do usuário sobre o 12K B depois da conferência (`terreo_casae_0112`).

- **raso_cinza** ("tons mais cinzas para parte rasas, conforme fizemos nas outras casas"): a prainha e o banco do spa
  estavam num verde-água claro (HSV 78/20/202), longe do fundo (88/36/135). Passam ao cinza do raso das Casas A, B e D:
  o matiz e a saturação do fundo e o claro 1,26 vez o dele (H +10, S x 1,8, V x 0,846), só no raso (fora o Bege Bahia
  das bordas e o fundo, pelo claro desfocado).
- **escada_desce** ("não deixar os degraus cortados no branco, mas sim no transparente"): os degraus antes da diagonal
  de corte da escada DESCE PARA O SUBSOLO estavam sob o véu claro (38% do 236, `escada_subsolo_terreo_casae_1811.veu`).
  O véu sai (a conta inversa, na mesma rampa) e esses degraus vão à transparência das escadas da Casa A
  (`escadas_terreo_casaa_2511`): o tom dos degraus cheios com o desenho deles por cima a 55%.
- **nivel_borda** ("me parece que tem um tapete nesse ambiente. remova a mancha de tapete e preserve o piso como ele
  é"): o nivelamento do Bege da varanda de 01/12 (`terreo_casae_0112.bege_nivel`) levou cada zona ao tom mediano dela,
  e a zona do estar da varanda (1250 a 1545 x 1195 a 1515) ficou 2% mais escura que o piso em volta, um retângulo
  como um tapete; a da mesa redonda de baixo, 1,5%; a da floreira, 1% mais clara. O mesmo Bege de cada zona (os mesmos
  px que o nivelamento mexeu) é multiplicado pela razão entre o piso de fora e o de dentro, junto de cada lado (σ 10
  unidades), e no miolo pela razão geral: o degrau na borda some, o grão e as manchas ficam.
- **soleira_hall** ("mantenha o mesmo tom mais escuro de ponta a ponta da soleira da porta principal do hall de
  entrada"): o trecho de cima da soleira (da parede até o caixilho de correr, 1329 a 1368) estava no bege claro, com
  dois fios; recebe a pedra escura do trecho de baixo, em espelho a partir do caixilho, e o fio da direita vira o piso.
- **parede_cozinha** ("corrija as falhas dessa parede da cozinha"): a parede de baixo da cozinha (da parede da esquerda
  até a soleira da circulação) tinha o fio claro e o escuro por dentro e a lasca branca no canto; vira o grafite liso
  (80) de face reta, e o piso do canto é refeito.
- **brises** ("corrija essas manchas fora do brise. preserve a cor dentro e corretamente"): as 4 lâminas da gourmet
  tinham uma franja cinza serrilhada do lado de baixo (até 2 unidades fora da lâmina). Cada lâmina é o retângulo
  girado a 45° (52 x 6,5 unidades); dentro dele nada muda; do lado de baixo, numa faixa de 4 unidades, entra o piso
  de logo além (na perpendicular).
- **guarda_corpo** ("representar o guarda corpo"; "vai até a letra T de Circulação Gourmet. Fica na mesma altura do
  que do outro lado da casa"): o guarda-corpo do PDF em volta da plataforma da gourmet (a linha dupla a 4 unidades da
  borda: em cima, de 862 a 1582,7, até o T; à esquerda, de 308 a 908,7, até a piscina), que a final não mostrava. A
  folha de vidro dos guarda-corpos da Casa A (`terreo_casaa_1011.vidro_laminas`): o vidro claro, as faces em linha
  fina, o brilho no meio e a sombra curta.

Final, prancha e 12K A e B (pelo registro local).

  python3 terreo_casae_0112b.py [itens]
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
import terreo_casae_0112 as T1                   # noqa: E402

PLANTA = "E_Terreo"
DZ = json.loads((EP.PROJ / "POE642_Book/checklist/dados/doze_k.json").read_text())[PLANTA]
PAREDE = (80.0, 80.0, 80.0)


def _uv(jan, s, o):
    xs, ys = V.coords(jan, s, o)
    return np.meshgrid(xs, ys)


# ----------------------------------------------------------------------------------------------------------------------
RASO = dict(rets=[(979.5, 928.0, 1133.0, 1108.0), (979.5, 1124.5, 1133.0, 1277.0)],
            dh=10.0, fs=1.8, fv=0.846, v_lim=(160.0, 180.0), sigma=2.5)


def raso_cinza(img, s=1.0, o=(0.0, 0.0), q=RASO):
    for r in q["rets"]:
        jan, reg = SC._reg(img, s, o, r, folga=0)
        if reg.size == 0:
            continue
        u8 = np.clip(reg, 0, 255).astype(np.uint8)
        hsv = cv2.cvtColor(u8, cv2.COLOR_BGR2HSV).astype(np.float32)
        bege = (hsv[..., 0] > 5) & (hsv[..., 0] < 35) & (hsv[..., 1] > 22)
        vb = cv2.GaussianBlur(hsv[..., 2], (0, 0), q["sigma"] * s)
        w = np.clip((vb - q["v_lim"][0]) / (q["v_lim"][1] - q["v_lim"][0]), 0, 1)
        w = w * (1 - cv2.GaussianBlur(bege.astype(np.float32), (0, 0), 0.4 * s))
        w *= V.cob([V.ret(*r)], jan, s, o)
        nv = hsv.copy()
        nv[..., 0] = hsv[..., 0] + q["dh"] * w
        nv[..., 1] = np.clip(hsv[..., 1] * (1 + (q["fs"] - 1) * w), 0, 255)
        nv[..., 2] = np.clip(hsv[..., 2] * (1 - (1 - q["fv"]) * w), 0, 255)
        out = cv2.cvtColor(np.clip(nv, 0, [180, 255, 255]).astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
        # o que a conversão HSV arredonda fora do raso fica como estava
        a = (w > 0.002)[..., None]
        img = SC._por(img, jan, np.where(a, out, reg))
    return img


# ----------------------------------------------------------------------------------------------------------------------
import escada_subsolo_terreo_casae_1811 as ES     # noqa: E402
ESC = dict(ES.ESCADA, vista=0.55, tom_x=(1300.0, 1435.0))


def escada_desce(img, s=1.0, o=(0.0, 0.0), q=ESC):
    (cx0, cy0), (cx1, cy1) = q["corte"]
    r = (q["x0"], q["y"][0], q["x_fim"], q["y"][1])
    jan, reg = SC._reg(img, s, o, r, folga=0)
    X, Y = _uv(jan, s, o)
    Xc = cx0 + (Y - cy0) * (cx1 - cx0) / (cy1 - cy0)
    rampa = np.clip((Xc - X) / q["rampa_px"] + 0.5, 0, 1)
    dentro = V.cob([V.ret(*r)], jan, s, o)
    v = (rampa * dentro * q["veu"])[..., None]
    orig = np.clip((reg - np.float32(q["veu_cor"]) * v) / (1 - v), 0, 255)
    # o tom dos degraus cheios: depois da diagonal, antes da seta
    cheio = (rampa == 0) & (X > Xc + 3.0) & (X >= q["tom_x"][0]) & (X <= q["tom_x"][1]) & (dentro > 0.99)
    med = np.median(orig[cheio], axis=0)
    novo = med[None, None] + q["vista"] * (orig - med[None, None])
    a = (rampa * dentro)[..., None]
    return SC._por(img, jan, reg * (1 - a) + novo * a)


# ----------------------------------------------------------------------------------------------------------------------
NIVEL = dict(zonas=T1.NIVEL["zonas"], de_max=8.0, beira=0.8, anel=24.0, sigma=10.0)


def nivel_borda(img, s=1.0, o=(0.0, 0.0), q=NIVEL):
    for z in q["zonas"]:
        jz, rz = SC._reg(img, s, o, z, folga=0)
        if rz.size == 0:
            continue
        A = q["anel"]
        ze = (z[0] - A, z[1] - A, z[2] + A, z[3] + A)
        je, re = SC._reg(img, s, o, ze, folga=0)
        lab = cv2.cvtColor(np.clip(re / 255.0, 0, 1).astype(np.float32), cv2.COLOR_BGR2LAB)
        dent = np.zeros(re.shape[:2], bool)
        dent[jz[1] - je[1]:jz[3] - je[1], jz[0] - je[0]:jz[2] - je[0]] = True
        cand = (lab[..., 0] > 78) & (lab[..., 0] < 95) & dent
        tom = np.median(lab[cand], axis=0)
        m = (np.linalg.norm(lab - tom[None, None], axis=2) < q["de_max"]).astype(np.uint8)
        rr = max(1, int(round(q["beira"] * s)))
        m = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * rr + 1, 2 * rr + 1))).astype(np.float32)
        # o piso de fora (o tom de logo além de cada lado) e o de dentro, cada um só sobre o Bege
        sg = q["sigma"] * s
        mo, mi = m * (~dent), m * dent
        num_o, den_o = cv2.GaussianBlur(re * mo[..., None], (0, 0), sg), cv2.GaussianBlur(mo, (0, 0), sg)[..., None]
        num_i, den_i = cv2.GaussianBlur(re * mi[..., None], (0, 0), sg), cv2.GaussianBlur(mi, (0, 0), sg)[..., None]
        fora = num_o / np.maximum(den_o, 1e-4)
        dentro = num_i / np.maximum(den_i, 1e-4)
        rg = np.median(re[mo > 0.5], axis=0) / np.median(re[mi > 0.5], axis=0)
        k = 0.05
        razao = (den_o * (fora / np.maximum(dentro, 1.0)) + k * rg) / (den_o + k)
        razao = np.clip(razao, 0.9, 1.1)
        a = (cv2.GaussianBlur(m, (0, 0), max(0.5, 0.5 * q["beira"] * s)) * m)[..., None]
        novo = np.clip(re * razao, 0, 255)
        sub = re * (1 - a) + novo * a
        out = rz.copy()
        out[:] = sub[jz[1] - je[1]:jz[3] - je[1], jz[0] - je[0]:jz[2] - je[0]]
        img = SC._por(img, jz, out)
        print(f"      nivel {z}: razão geral {np.round(rg, 4)}")
    return img


# ----------------------------------------------------------------------------------------------------------------------
SOLEIRA_HALL = dict(r=(2476.0, 1329.2, 2488.0, 1367.75), espelho=1370.8, fio=((2488.0, 1329.2, 2489.3, 1367.75), (2.2, 0.0)))


def soleira_hall(img, s=1.0, o=(0.0, 0.0), q=SOLEIRA_HALL):
    r = q["r"]
    jan, reg = SC._reg(img, s, o, r, folga=1)
    X0, Y0, X1, Y1 = jan
    _, ys = V.coords(jan, s, o)
    yf = 2 * q["espelho"] - ys                             # a linha de baixo do caixilho, em espelho
    Ys = np.clip(np.round((yf - o[1]) * s - 0.5).astype(int), 0, img.shape[0] - 1)
    fonte = img[Ys[:, None], np.arange(X0, X1)[None, :]].astype(np.float32)
    a = V.cob([V.ret(*r)], jan, s, o)[..., None]
    img = SC._por(img, jan, reg * (1 - a) + fonte * a)
    return SC._copia(img, s, o, *q["fio"], lados="", pena=0.5)


# ----------------------------------------------------------------------------------------------------------------------
PAREDE_COZ = dict(canto=((1595.85, 821.3, 1607.0, 824.2), (0.0, 3.5)),
                  faixas=[(1589.0, 811.0, 1878.0, 821.3), (1574.6, 809.0, 1595.85, 834.0)])


def parede_cozinha(img, s=1.0, o=(0.0, 0.0), q=PAREDE_COZ):
    img = SC._copia(img, s, o, *q["canto"], lados="rb", pena=0.8)
    return SC._pinta(img, s, o, q["faixas"], PAREDE)


# ----------------------------------------------------------------------------------------------------------------------
# as lâminas: o centro, o comprimento ao longo de (1, 1)/√2 (de a0 a a1) e a meia largura ao longo de (1, -1)/√2
BRISES = dict(centros=[(1001.0, 672.5), (1001.25, 723.25), (1000.75, 774.75), (1001.0, 826.0)],
              a=(-26.5, 25.5), k=3.25, faixa=4.0, desl=4.6, ponta=(3.0, 1.0))


def brises(img, s=1.0, o=(0.0, 0.0), q=BRISES):
    t = np.array([1.0, 1.0]) / np.sqrt(2)
    n = np.array([1.0, -1.0]) / np.sqrt(2)
    for c in q["centros"]:
        c = np.array(c)
        a0, a1 = q["a"]
        k, F = q["k"], q["faixa"]
        cantos = [c + a * t + kk * n for a, kk in ((a0 - F, -k - F), (a1 + F, -k - F), (a1 + F, k + F), (a0 - F, k + F))]
        xs_, ys_ = [p[0] for p in cantos], [p[1] for p in cantos]
        r = (min(xs_), min(ys_), max(xs_), max(ys_))
        jan, reg = SC._reg(img, s, o, r, folga=2)
        lam = V.cob([[tuple(c + a * t + kk * n) for a, kk in ((a0, -k), (a1, -k), (a1, k), (a0, k))]], jan, s, o)
        X, Y = _uv(jan, s, o)
        A = (X - c[0]) * t[0] + (Y - c[1]) * t[1]
        K = (X - c[0]) * n[0] + (Y - c[1]) * n[1]
        # só o lado de baixo (a franja): de logo antes da ponta de cima a logo depois da de baixo, até F fora da face;
        # a fonte é o piso de logo além, na perpendicular (para baixo e à esquerda)
        perto = (A > a0 - q["ponta"][0]) & (A < a1 + q["ponta"][1]) & (K > -k - F) & (K < -k + 0.5)
        D = q["desl"]
        dx = np.full(A.shape, -n[0] * D)
        dy = np.full(A.shape, -n[1] * D)
        H, W = img.shape[:2]
        Xs = np.clip(np.arange(jan[0], jan[2])[None, :] + np.round(dx * s).astype(int), 0, W - 1)
        Ys = np.clip(np.arange(jan[1], jan[3])[:, None] + np.round(dy * s).astype(int), 0, H - 1)
        fonte = img[Ys, Xs].astype(np.float32)
        al = (perto * (1 - lam))[..., None]
        img = SC._por(img, jan, reg * (1 - al) + fonte * al)
    return img


# ----------------------------------------------------------------------------------------------------------------------
GUARDA = dict(rets=[(861.35, 307.45, 1582.7, 309.85), (861.35, 309.85, 863.75, 908.7)],
              vidro=(226.0, 219.0, 206.0), alfa=0.95, contorno=(96.0, 100.0, 104.0), linha=0.6, brilho=0.5,
              sombra=0.18, sombra_d=(-0.7, 0.7))


def guarda_topo(img, s=1.0, o=(0.0, 0.0)):
    return guarda_corpo(img, s, o, dict(GUARDA, so=0))


def guarda_esq(img, s=1.0, o=(0.0, 0.0)):
    return guarda_corpo(img, s, o, dict(GUARDA, so=1))


def guarda_corpo(img, s=1.0, o=(0.0, 0.0), q=GUARDA):
    """Os dois trechos (`so`: só um deles); o de cima vai de ponta a ponta e o da esquerda encosta nele."""
    rets = q["rets"] if "so" not in q else [q["rets"][q["so"]]]
    R = (min(r[0] for r in rets) - 3, min(r[1] for r in rets) - 3, max(r[2] for r in rets) + 3,
         max(r[3] for r in rets) + 3)
    jan, reg = SC._reg(img, s, o, R, folga=1)
    av = np.clip(V.cob([V.ret(*r) for r in rets], jan, s, o), 0, 1)
    # a sombra curta, para baixo e à esquerda
    dx, dy = q["sombra_d"]
    sb = cv2.warpAffine(av, np.float32([[1, 0, dx * s], [0, 1, dy * s]]), (av.shape[1], av.shape[0]))
    sb = cv2.GaussianBlur(sb, (0, 0), 0.5 * s)
    out = reg * (1 - q["sombra"] * sb * (1 - av))[..., None]
    al = av[..., None] * q["alfa"]
    out = out * (1 - al) + np.float32(q["vidro"]) * al
    L = q["linha"]
    faces, meio = [], []
    for x0, y0, x1, y1 in rets:
        if x1 - x0 > y1 - y0:
            faces += [V.ret(x0, y0, x1, y0 + L), V.ret(x0, y1 - L, x1, y1)]
            ym = (y0 + y1) / 2
            meio.append(V.ret(x0 + L, ym - L / 2, x1 - L, ym + L / 2))
        else:
            faces += [V.ret(x0, y0, x0 + L, y1), V.ret(x1 - L, y0, x1, y1)]
            xm = (x0 + x1) / 2
            meio.append(V.ret(xm - L / 2, y0 + L, xm + L / 2, y1 - L))
    ab = np.clip(V.cob(faces, jan, s, o), 0, 1)[..., None]
    out = out * (1 - ab) + np.float32(q["contorno"]) * ab
    am = (np.clip(V.cob(meio, jan, s, o), 0, 1) * q["brilho"])[..., None]
    out = out * (1 - am) + 250.0 * am
    return SC._por(img, jan, out)


# ----------------------------------------------------------------------------------------------------------------------
# As cortinas e as esquadrias do living (usuário, sobre a fachada de baixo: "melhore a representação e remova as manchas
# em volta da cortina"; sobre a da esquerda: "melhore a representação das esquadrias e represente as cortinas
# perfeitamente"). As duas cortinas eram um desenho próprio (a crista recortada em cima de uma faixa cinza, com halos;
# na esquerda, duas senoides cruzadas sobre a faixa escura de antes). Entram:
# - na esquerda, as 4 folhas de correr do PDF, escalonadas (os centros em x 1576,65, 1579,75, 1582,5 e 1585,55; de
#   912 a 1552), no desenho das folhas de baixo (o vidro claro de 4,1 unidades, o fio preto fino e a linha do meio);
#   do lado de fora, o Bege de logo além (sem a faixa escura de antes nem a sombra junto da fachada); do lado de dentro,
#   o travertino de logo além, em espelho;
# - em baixo, o pano e os halos de antes saem (o piso de logo acima, em espelho; o tapete segue por baixo);
# - as duas cortinas na C4 das outras casas (`regras_terreo_casab_1311.cortina_desenho`: o linho em ondas do PNG da
#   biblioteca, o trilho grafite do lado do vidro), 0,20 m de pano, o linho 0,88 e a sombra dos móveis.
CORT = dict(png="02-terreo/cortinas/cortina-linho-onda.png", png_passo=148.2, png_corte=(300, 10), prof=12.0, tom=0.88,
            folhas_v=[(1576.65, 912.6, 1073.0), (1579.75, 1072.6, 1233.6), (1582.5, 1233.4, 1395.6),
                      (1585.55, 1395.4, 1552.0)],
            meia=2.05, fio=0.4, vidro=(224.0, 222.0, 220.0), cor_fio=(38.0, 36.0, 36.0), meio=(172.0, 170.0, 168.0),
            fora=(1568.0, 8.0, (1546.0, 920.0, 1566.0, 1240.0)), dentro=(1602.6, 7.0),
            v=dict(x=1590.6, y=(913.0, 1546.0)), h=dict(y=1545.2, x=(1602.6, 2092.6)),
            limpa_h=dict(y0=1528.5, y1=1540.0, d=11.0, x=(1588.0, 2092.6), b_lim=137.0,
                         trilho=(1588.0, 1544.6, 1966.0, 1546.7)))


def _peca(rel):
    import regras_terreo_casab_1311 as RT
    return RT.ler_peca(rel)


def _cortina(img, s, o, eixo, ex, t0, t1, q=CORT):
    """A C4: o PNG repetido no comprimento (t0 a t1), `prof` de pano; eixo "v" com o trilho em x = ex (à esquerda) e
    o pano para a direita; eixo "h" com o trilho em y = ex (embaixo) e o pano para cima."""
    import biblioteca_terreo_casaa_1211 as BT
    import biblioteca_1pav_casaa_1211 as B1
    P = _peca(q["png"])
    # um trecho de ondas inteiras (o passo do PNG é 148,2 px), para a repetição não ter emenda
    x0p, n = q["png_corte"]
    P = np.ascontiguousarray(P[:, x0p:x0p + int(round(n * q["png_passo"]))])
    comp, prof = t1 - t0, q["prof"]
    k = prof / P.shape[0]
    larg = comp / k
    rep = int(np.ceil(larg / P.shape[1]))
    T = np.concatenate([P] * max(rep, 1), axis=1)[:, :int(round(larg))]
    T = np.ascontiguousarray(T)
    T[..., :3] *= q["tom"]
    if eixo == "v":
        T = np.ascontiguousarray(np.rot90(T, 1))        # o trilho (em cima no PNG) à esquerda
        cx, cy, wt, ht = ex + prof / 2, (t0 + t1) / 2, prof, comp
    else:
        T = np.ascontiguousarray(T[::-1])                 # o trilho embaixo
        cx, cy, wt, ht = (t0 + t1) / 2, ex - prof / 2, comp, prof
    out = img.astype(np.float32)
    out = BT.pousar(out, T, (cx - o[0]) * s, (cy - o[1]) * s, wt * s, ht * s, 0.0, BT.SOMBRAS["movel"], B1.PX_M * s)
    return out


def _protege(reg):
    """Os móveis junto da fachada (a mesinha de madeira, os vasos com as folhas): o marrom saturado e o verde."""
    u8 = np.clip(reg, 0, 255).astype(np.uint8)
    hsv = cv2.cvtColor(u8, cv2.COLOR_BGR2HSV)
    H_, S_, V_ = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    madeira = (H_ <= 30) & (S_ > 80) & (V_ < 170)
    folha = (H_ > 30) & (H_ < 95) & (S_ > 60)
    return madeira | folha


def cortinas_living(img, s=1.0, o=(0.0, 0.0), q=CORT):
    H, W = img.shape[:2]
    # 1. em baixo: o pano e os halos de antes saem. Só os px cinza (o pano, os halos: o b* abaixo do do travertino) e
    #    não o tapete: o travertino de logo acima onde ele é travertino; senão, o que os vizinhos dão (inpaint). Do
    #    meio do pano novo para baixo (a parte cheia dele) nada aparece.
    lh = q["limpa_h"]
    r = (lh["x"][0], lh["y0"], lh["x"][1], lh["y1"])
    jan, reg = SC._reg(img, s, o, r, folga=2)
    u8 = np.clip(reg, 0, 255).astype(np.uint8)
    lab = cv2.cvtColor(u8, cv2.COLOR_BGR2LAB).astype(np.float32)
    tapete = (reg[..., 0] - reg[..., 2] > 25) & (reg[..., 0] > 60)
    cinza = (lab[..., 2] < lh["b_lim"]) & ~tapete
    cob = V.cob([V.ret(*r)], jan, s, o) > 0.5
    m = (cinza & cob).astype(np.uint8)
    m = cv2.dilate(m, np.ones((3, 3), np.uint8)) & cob.astype(np.uint8)
    inp = cv2.inpaint(u8, m, max(2, int(round(1.5 * s))), cv2.INPAINT_TELEA).astype(np.float32)
    dy = int(round(lh["d"] * s))
    Hh = reg.shape[0]
    jt, rt = SC._reg(img, s, o, (r[0], r[1] - lh["d"] - 1, r[2], r[3]), folga=2)
    off = jan[1] - jt[1]
    src = rt[off - dy: off - dy + Hh, (jan[0] - jt[0]):(jan[0] - jt[0]) + reg.shape[1]]
    labs = cv2.cvtColor(np.clip(src, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)
    bom = ((labs[..., 0] > 175) & (np.abs(labs[..., 1] - 130) < 8) & (labs[..., 2] >= lh["b_lim"])
           & (labs[..., 2] < 165))
    fill = np.where(bom[..., None], src, inp)
    a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.5)[..., None] * cob[..., None]
    img = SC._por(img, jan, reg * (1 - a) + fill * a)
    # o resto do trilho de antes, abaixo do novo (até a folha mais alta): o piso de logo abaixo, em espelho
    rt_ = lh["trilho"]
    jan, reg = SC._reg(img, s, o, rt_, folga=1)
    _, ys = V.coords(jan, s, o)
    Ys = np.clip(np.round((2 * rt_[3] - ys - o[1]) * s - 0.5).astype(int), 0, H - 1)
    fonte = img[Ys[:, None], np.arange(jan[0], jan[2])[None, :]].astype(np.float32)
    a = V.cob([V.ret(*rt_)], jan, s, o)[..., None]
    img = SC._por(img, jan, reg * (1 - a) + fonte * a)
    # 2. na esquerda, por dentro: o travertino de logo além, em espelho (repetido a cada `dentro[1]` unidades)
    y0v, y1v = q["folhas_v"][0][1], q["folhas_v"][-1][2]
    xin = [c + q["meia"] for c, _, _ in q["folhas_v"]]
    b, P2 = q["dentro"]
    r = (min(xin), y0v, b, y1v)
    jan, reg = SC._reg(img, s, o, r, folga=1)
    X, Y = _uv(jan, s, o)
    u = b - X
    tri = P2 - np.abs(np.mod(u, 2 * P2) - P2)
    xs = b + tri
    Xs = np.clip(np.round((xs - o[0]) * s - 0.5).astype(int), 0, W - 1)
    Yi = np.arange(jan[1], jan[3])[:, None].repeat(jan[2] - jan[0], 1)
    fonte = img[Yi, Xs].astype(np.float32)
    lim = np.zeros_like(X)
    for c, t0, t1 in q["folhas_v"]:
        lim = np.where((Y >= t0) & (Y < t1), c, lim)
    a = np.clip((X - lim) * s + 0.5, 0, 1) * (lim > 0) * np.clip((b - X) * s + 0.5, 0, 1)
    img = SC._por(img, jan, reg * (1 - a[..., None]) + fonte * a[..., None])
    # 3. na esquerda, por fora: o Bege refeito da fachada até `fora[0]` (sem a faixa escura de antes nem a sombra junto
    #    da fachada): o grão de uma faixa limpa da varanda (`fora[2]`, o grão = a faixa / a média local dela) no tom do
    #    Bege de logo antes, linha a linha (os móveis fora da conta; onde não há Bege na linha, o das linhas vizinhas)
    x0f, larg_ref, rtex = q["fora"]
    xout = [c - q["meia"] for c, _, _ in q["folhas_v"]]
    r = (x0f - larg_ref, y0v, max(xout) + 0.5, y1v)
    jan, reg = SC._reg(img, s, o, r, folga=1)
    X, Y = _uv(jan, s, o)
    prot = _protege(reg)
    L = reg.mean(2)
    val = ((X >= x0f - larg_ref) & (X < x0f) & ~prot & (L > 170)).astype(np.float32)
    num = (reg * val[..., None]).sum(1)
    den = val.sum(1)[:, None]
    sg = 12.0 * s
    tom = cv2.GaussianBlur(np.ascontiguousarray(num.astype(np.float32)), (0, 0), sigmaX=0.1, sigmaY=sg)
    pes = cv2.GaussianBlur(np.ascontiguousarray(den.astype(np.float32)), (0, 0), sigmaX=0.1, sigmaY=sg).reshape(-1, 1)
    tom = tom / np.maximum(pes, 1e-3)
    jt, rt = SC._reg(img, s, o, rtex, folga=0)
    grao = rt / np.maximum(cv2.GaussianBlur(rt, (0, 0), 6.0 * s), 1.0)
    ht, wt = grao.shape[:2]
    yy = np.arange(reg.shape[0]) % ht
    xx = np.arange(reg.shape[1])
    xx = wt - 1 - np.abs(np.mod(xx, 2 * wt - 2) - (wt - 1))
    novo = tom[:, None, :] * grao[yy[:, None], xx[None, :]]
    lim = np.zeros_like(X)
    for c, t0, t1 in q["folhas_v"]:
        lim = np.where((Y >= t0) & (Y < t1), c, lim)
    a = np.clip((X - x0f) / 1.5 + 0.5, 0, 1) * np.clip((lim - X) * s + 0.5, 0, 1) * (lim > 0)
    a = a * (1 - cv2.GaussianBlur(prot.astype(np.float32), (0, 0), 0.4 * s))
    img = SC._por(img, jan, reg * (1 - a[..., None]) + novo * a[..., None])
    # 4. as folhas da esquerda
    for c, t0, t1 in q["folhas_v"]:
        f = (c - q["meia"], t0, c + q["meia"], t1)
        img = T1._contorno(img, s, o, f, q["vidro"], q["fio"], q["cor_fio"])
        img = SC._pinta(img, s, o, [(c - 0.15, t0 + q["fio"], c + 0.15, t1 - q["fio"])], q["meio"])
    # 5. as cortinas
    img = _cortina(img, s, o, "v", q["v"]["x"], *q["v"]["y"])
    img = _cortina(img, s, o, "h", q["h"]["y"], *q["h"]["x"])
    return np.clip(img, 0, 255)


# ----------------------------------------------------------------------------------------------------------------------
# O banco junto do tapete azul ("aqui é um banco com textura estofada"): era o aparador de freijó deitado (a madeira
# lisa). Entra o banco estofado capitonê da biblioteca (Casa A, closet master), no tom caramelo de antes (o claro e o
# grão do linho dele, a cor do banco de antes), no mesmo retângulo, com a sombra dos móveis.
BANCO = dict(png="POE642_CasaA/biblioteca-objetos/03-primeiro-pavimento/closet-master/banco-estofado-capitone.png",
             r=(1832.3, 1339.3, 1858.7, 1428.7), cor=(70.0, 112.0, 160.0), ganho=1.08)


def _png(rel):
    P = cv2.imread(str(EP.PROJ / rel), cv2.IMREAD_UNCHANGED).astype(np.float32)
    if P.shape[2] == 3:
        P = np.dstack([P, np.full(P.shape[:2], 255.0, np.float32)])
    ys, xs = np.nonzero(P[..., 3] > 8)
    return np.ascontiguousarray(P[ys.min():ys.max() + 1, xs.min():xs.max() + 1])


def _pousa(img, P, cx, cy, wt, ht, ang, s, o, sombra="movel"):
    import biblioteca_terreo_casaa_1211 as BT
    import biblioteca_1pav_casaa_1211 as B1
    out = img.astype(np.float32)
    sb = BT.SOMBRAS[sombra] if sombra else []
    return BT.pousar(out, P, (cx - o[0]) * s, (cy - o[1]) * s, wt * s, ht * s, ang, sb, B1.PX_M * s)


def banco_estofado(img, s=1.0, o=(0.0, 0.0), q=BANCO):
    P = _png(q["png"])
    L = P[..., :3].mean(2)
    m = np.median(L[P[..., 3] > 200])
    P[..., :3] = np.clip((L / m)[..., None] * np.float32(q["cor"]) * q["ganho"], 0, 255)
    x0, y0, x1, y1 = q["r"]
    # o banco de antes sai por inteiro debaixo do novo (o novo é 0,3 unidade maior de cada lado)
    return _pousa(img, P, (x0 + x1) / 2, (y0 + y1) / 2, (y1 - y0) + 0.6, (x1 - x0) + 0.6, 90.0, s, o)


# ----------------------------------------------------------------------------------------------------------------------
# As 4 poltronas da mesa redonda do living ("remova as manchas do piso e melhore o contorno das poltronas"): o contorno
# serrilhado e as sombras irregulares em volta (os halos cinza no travertino). O piso em volta de cada uma é refeito (o
# travertino da mesma faixa de linhas mais acima, num disco de 33 unidades com a emenda suave) e a poltrona creme com o
# aro de madeira da biblioteca da E volta inteira, nítida, no lugar do PDF, virada para a mesa, com a sombra dos móveis.
POLTRONAS = dict(png="POE642_CasaE/biblioteca-objetos/02-terreo/living/poltrona-creme-madeira-render.png",
                 mesa=(2013.24, 1415.67),
                 itens=[(1959.61, 1373.14, -75.0), (2061.90, 1372.87, -75.0), (1959.61, 1460.60, -162.0),
                        (2061.90, 1460.87, -162.0)],
                 lado=51.8, raio=33.0, pena=4.0)


def _disco_copia(img, s, o, c, r, d, pena):
    R = (c[0] - r - 1, c[1] - r - 1, c[0] + r + 1, c[1] + r + 1)
    jan, reg = SC._reg(img, s, o, R, folga=1)
    X, Y = _uv(jan, s, o)
    a = np.clip((r - np.hypot(X - c[0], Y - c[1])) / pena, 0, 1)[..., None]
    return SC._por(img, jan, reg * (1 - a) + SC._fonte(img, jan, s, d) * a)


def poltronas_mesa(img, s=1.0, o=(0.0, 0.0), q=POLTRONAS):
    import mobiliario_terreo_casac_1311 as MB
    for cx, cy, dy in q["itens"]:
        img = _disco_copia(img, s, o, (cx, cy), q["raio"], (0.0, dy), q["pena"])
    P = _png(q["png"])
    mx, my = q["mesa"]
    for cx, cy, _ in q["itens"]:
        g = MB.frente((mx - cx, my - cy))
        img = _pousa(img, P, cx, cy, q["lado"] * P.shape[1] / P.shape[0], q["lado"], g, s, o)
    return np.clip(img, 0, 255)


# ----------------------------------------------------------------------------------------------------------------------
# A bancada do BH gourmet ("melhorar a representação do travertino aqui, tanto na bancada quanto na cuba esculpida.
# mantenha o modelo"): a pedra estava em riscos borrados na horizontal e a cuba era um retângulo chapado. Entra a bancada
# de travertino com a cuba esculpida da biblioteca da E (`cuba-travertino-gourmet`), girada 180° (a torneira do lado da
# parede de baixo, como antes), na escala em que a cuba tem o tamanho de antes (20,9 x 12 unidades, no mesmo lugar); a
# pedra da bancada segue de ponta a ponta com a pedra da própria peça (as faixas sem a cuba, em espelho), no tom de
# antes (a mediana da bancada).
BH_BANCADA = dict(png="POE642_CasaE/biblioteca-objetos/02-terreo/banho-gourmet/cuba-travertino-gourmet.png",
                  r=(1351.6, 561.6, 1446.0, 586.8), cuba_cx=1384.05, faixas=((12, 160), (420, 548)), pena_px=40)


def _bancada_bh(q):
    """A bancada inteira (BGRA, 11 px por unidade) e o tamanho dela em unidades."""
    P = _png(q["png"])[::-1, ::-1].copy()                  # girada 180°: a torneira embaixo
    x0, y0, x1, y1 = q["r"]
    k = P.shape[0] / (y1 - y0)
    W = int(round((x1 - x0) * k))
    Hh = P.shape[0]
    wp = P.shape[1]
    # a cuba (no PNG original de 170 a 400 px, girado: de wp - 400 a wp - 170)
    cuba_px = wp - (170 + 400) / 2.0
    off = int(round((q["cuba_cx"] - x0) * k - cuba_px))
    # a pedra de fundo: as faixas sem a cuba, em espelho, alternadas
    tiras = []
    for a, b in q["faixas"]:
        t = P[:, wp - b:wp - a]
        tiras += [t, t[:, ::-1]]
    fundo = np.concatenate(tiras * (W // sum(t.shape[1] for t in tiras) + 2), axis=1)[:, :W]
    out = fundo.copy()
    # a peça por cima, com a emenda suave nas pontas
    xa, xb = max(off, 0), min(off + wp, W)
    pa = xa - off
    sub = P[:, pa:pa + (xb - xa)]
    n = sub.shape[1]
    pena = q["pena_px"]
    w = np.ones(n, np.float32)
    if off > 0:
        w[:pena] = np.linspace(0, 1, pena)
    if off + wp < W:
        w[-pena:] = np.linspace(1, 0, pena)
    w = w[None, :, None]
    out[:, xa:xb, :3] = out[:, xa:xb, :3] * (1 - w) + sub[..., :3] * w
    out[..., 3] = 255.0
    return out, k


def bh_bancada(img, s=1.0, o=(0.0, 0.0), q=BH_BANCADA):
    B, k = _bancada_bh(q)
    x0, y0, x1, y1 = q["r"]
    jan, reg = SC._reg(img, s, o, q["r"], folga=0)
    X, Y = _uv(jan, s, o)
    # o tom de antes: a mediana da bancada fora da cuba
    fora = (X > 1400.0) & (X < x1 - 2) & (Y > y0 + 3) & (Y < y1 - 3)
    alvo = np.median(reg[fora], axis=0)
    pedra = B[:, int(0.6 * B.shape[1]):int(0.95 * B.shape[1]), :3].reshape(-1, 3)
    B[..., :3] = np.clip(B[..., :3] * (alvo / np.median(pedra, axis=0))[None, None], 0, 255)
    out = _pousa(img, B, (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, 0.0, s, o, sombra=None)
    return np.clip(out, 0, 255)


# ----------------------------------------------------------------------------------------------------------------------
# A ilha da área gourmet ("melhorar a representação da bancada da ilha e empurrar as cadeira sob a ilha. e preserve as
# 5 cadeiras central, removendo uma de cada extremidade"): o tampo era um claro liso com pintas e o cooktop um borrão
# escuro; as 7 banquetas estavam fora do tampo (e, depois, "distribua igualmente as cadeiras ao longo da bancada da
# ilha, de forma que cada uma esteja igualmente distante da outra"). O tampo vira a chapa do Dekton Danae da foto oficial
# (`danae_foto.textura`, na escala da planta, os veios no comprido), com a quina arredondada e a beira um pouco mais
# escura; o cooktop de 4 bocas da biblioteca da E no lugar do de antes; das 7 banquetas ficam 5 (a da ponta de cada
# lado sai), a banqueta da biblioteca da E (o assento de couro e o encosto de madeira, o encosto para fora), empurradas
# 55% para baixo do tampo e distribuídas por igual no comprimento dele (o vão de 54,6 entre elas e meio vão em cada
# ponta); o piso da faixa das banquetas é refeito (o Bege de logo abaixo).
ILHA = dict(r=(1171.3, 711.0, 1444.3, 777.3), raio=1.4, beira=0.9, beira_f=0.93, semente=7,
            cooktop=("POE642_CasaE/biblioteca-objetos/02-terreo/area-gourmet/cooktop-quatro-bocas.png",
                     (1350.7, 713.7, 1384.8, 743.6)),
            banqueta="POE642_CasaE/biblioteca-objetos/02-terreo/area-gourmet/banqueta-varanda-e.png",
            bancos_n=5, banco_larg=24.5, sob=0.55, volta=4.0,
            esquerda=((1150.0, 748.8, 1171.3, 777.3), (-21.5, 0.0)),
            piso=((1150.0, 777.0, 1450.0, 800.0), (0.0, 24.0)))


def _tampo_ilha(s, q):
    import danae_foto as DF
    x0, y0, x1, y1 = q["r"]
    k = max(4.0, s * 2.0)                                 # px por unidade do tampo (o dobro da imagem, para a beira)
    W, Hh = int(round((x1 - x0) * k)), int(round((y1 - y0) * k))
    T = DF.textura(Hh, W, DF.PX_M * k, deitada=True, semente=q["semente"]).astype(np.float32)
    yy, xx = np.mgrid[0:Hh, 0:W].astype(np.float32)
    xu, yu = (xx + 0.5) / k, (yy + 0.5) / k
    wu, hu = x1 - x0, y1 - y0
    r = q["raio"]
    # a distância até a borda do retângulo arredondado (positiva dentro)
    cx = np.clip(xu, r, wu - r)
    cy = np.clip(yu, r, hu - r)
    dent = r - np.hypot(xu - cx, yu - cy)
    borda = np.minimum(np.minimum(xu, wu - xu), np.minimum(yu, hu - yu))
    d = np.where((xu > r) & (xu < wu - r) | (yu > r) & (yu < hu - r), borda, dent)
    a = np.clip(d * k + 0.5, 0, 1)
    sombra = 1 - (1 - q["beira_f"]) * np.clip(1 - d / q["beira"], 0, 1)
    T *= sombra[..., None]
    return np.dstack([T, a * 255.0]), W / k, Hh / k


def ilha_gourmet(img, s=1.0, o=(0.0, 0.0), q=ILHA):
    import biblioteca_terreo_casaa_1211 as BT
    import biblioteca_1pav_casaa_1211 as B1
    # 1. a faixa das banquetas: o Bege de logo abaixo
    img = SC._copia(img, s, o, *q["piso"], lados="lrb", pena=1.0)
    # 2. as 5 banquetas do meio, o encosto para fora, 55% sob o tampo
    P = _png(q["banqueta"])
    w = q["banco_larg"]
    h = w * P.shape[0] / P.shape[1]
    yb = q["r"][3] + (1 - q["sob"]) * h - h / 2
    # distribuídas por igual no comprimento do tampo: o mesmo vão entre elas e meio vão em cada ponta
    x0_, x1_ = q["r"][0], q["r"][2]
    n = q["bancos_n"]
    for i in range(n):
        x = x0_ + (x1_ - x0_) * (i + 0.5) / n
        img = _pousa(img, P, x, yb, w, h, 180.0, s, o)
    # 3. em volta do tampo, uma faixa de `volta` unidades com o piso de logo além (a borda do tampo de antes, um
    #    pouco maior no 12K, sai); depois o tampo de Danae por cima, com a sombra só na faixa e na de baixo
    x0, y0, x1, y1 = q["r"]
    V_ = q["volta"]
    img = SC._copia(img, s, o, (x1, y0 - V_, x1 + V_, q["piso"][0][1]), (V_ + 0.5, 0.0), lados="t", pena=0.6)
    img = SC._copia(img, s, o, (x0 - V_, y0 - V_, x0, q["piso"][0][1]), (-V_ - 0.5, 0.0), lados="t", pena=0.6)
    img = SC._copia(img, s, o, (x0 - V_, y0 - V_, x1 + V_, y0), (0.0, -V_ - 0.5), lados="", pena=0.6)
    # o retângulo claro e o risco cinza antigos no Bege à esquerda da ilha: o Bege de logo além, na mesma linha
    img = SC._copia(img, s, o, *q["esquerda"], lados="lt", pena=1.0)
    T, wu, hu = _tampo_ilha(s, q)
    Hh, Ww = img.shape[:2]
    ylim = (q["piso"][0][1] - o[1]) * s

    def nao(xa, ya, xb, yb):
        yy = np.arange(ya, yb)[:, None] + 0.5
        xx = np.arange(xa, xb)[None, :] + 0.5
        dentro = ((xx >= (x0 - V_ - o[0]) * s) & (xx <= (x1 + V_ - o[0]) * s) & (yy >= (y0 - V_ - o[1]) * s)
                  & (yy <= (y1 - o[1]) * s + 1))
        return ~(dentro | (yy >= ylim))
    out = img.astype(np.float32)
    out = BT.pousar(out, T, ((x0 + x1) / 2 - o[0]) * s, ((y0 + y1) / 2 - o[1]) * s, wu * s, hu * s, 0.0,
                    BT.SOMBRAS["baixa"], B1.PX_M * s, nao=nao)
    # 4. o cooktop da biblioteca
    rel, (c0, c1, c2, c3) = q["cooktop"]
    out = _pousa(out, _png(rel), (c0 + c2) / 2, (c1 + c3) / 2, c2 - c0, c3 - c1, 0.0, s, o, sombra="baixa")
    return np.clip(out, 0, 255)


# ----------------------------------------------------------------------------------------------------------------------
ITENS = {"raso_cinza": (960.0, 910.0, 1150.0, 1295.0),
         "escada_desce": (1130.0, 395.0, 1480.0, 500.0),
         "nivel_borda": (1170.0, 840.0, 1580.0, 1545.0),
         "soleira_hall": (2440.0, 1300.0, 2530.0, 1510.0),
         "parede_cozinha": (1560.0, 780.0, 1960.0, 850.0),
         "brises": (960.0, 630.0, 1045.0, 870.0),
         "guarda_topo": (850.0, 290.0, 1600.0, 420.0), "guarda_esq": (845.0, 290.0, 1000.0, 920.0),
         "cortinas_living": (1540.0, 880.0, 2110.0, 1575.0),
         "banco_estofado": (1800.0, 1310.0, 1890.0, 1460.0), "poltronas_mesa": (1900.0, 1240.0, 2120.0, 1510.0),
         "bh_bancada": (1300.0, 470.0, 1470.0, 610.0), "ilha_gourmet": (1140.0, 690.0, 1470.0, 830.0)}
ORDEM = ["raso_cinza", "escada_desce", "nivel_borda", "soleira_hall", "parede_cozinha", "brises", "guarda_topo",
         "guarda_esq", "cortinas_living", "banco_estofado", "poltronas_mesa", "bh_bancada", "ilha_gourmet"]


def item(img, nome, s=1.0, origem=(0.0, 0.0)):
    return np.clip(np.round(globals()[nome](img, s, origem)), 0, 255).astype(np.uint8)


def main(so=None):
    c, pav = PLANTA.split("_")
    nomes = [n for n in ORDEM if not so or n in so]
    # a final de antes (para o registro dos 12K); SO_12K: só os 12K, com a final de antes em BASE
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


if __name__ == "__main__":
    main(sys.argv[1:] or None)
