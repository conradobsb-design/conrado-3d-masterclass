"""Casa E Subsolo, 01/12 (2): o elevador no modelo das outras casas (regra R25; usuário: "mesmo modelo das outras casa").

A cabine da Casa E era um quadrado cinza liso com moldura branca e uma barra só em cima; o shaft ao lado, uma faixa
branca com fios; e saíam da porta, sobre o vinílico da academia, dois tocos pretos com a base marrom. Agora, como no
Subsolo das Casas A e D (`final3840_casaa.elevador`, a cabine de 26/10, a mesma das Casas B e C, e o shaft da Casa D de
30/11, `subsolo_casad_3011.elevador_shaft`):

- **elevador**: o poço em cinza escuro em volta da cabine, com a sombra curta dela; a cabine em aço escovado (o fio em
  pé e o brilho largo no meio), o piso um tom mais claro, com o quadro do painel e o X fino em diagonal; os corrimãos
  nos três lados sem porta (em cima, à esquerda e à direita); a porta telescópica embaixo, as quatro folhas de inox no
  vão escuro; e a soleira de inox escovado entre os batentes, que ficam a parede cinza lisa (sem os caixilhos claros).
  O rótulo ELEVADOR de cada imagem (Inter na final e no 12K A, Kalam no 12K B) volta por cima, onde estava.
- **elevador_tocos**: os dois tocos pretos e as bases marrons sobre o vinílico, logo abaixo da porta, viram o vinílico
  da mesma linha (as réguas correm deitadas), 7 unidades para dentro.
- **elevador_shaft**: o shaft à direita do poço no fundo branco liso, com o X tracejado fino de canto a canto, no cinza
  claro dos tracejados (o mesmo da Casa D).

Final, prancha e 12K A e B (pelo registro local).

  python3 subsolo_casae_0112b.py [itens]
"""
import json
import os
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d

Image.MAX_IMAGE_PIXELS = None
sys.path.insert(0, str(Path(__file__).resolve().parent))
import esquadrias_pretas_1911 as EP              # noqa: E402
import um_pav_casaa_2511d as DD                  # noqa: E402
import vetor_2511 as V                           # noqa: E402
import subsolo_casad_3011 as SC                  # noqa: E402

PLANTA = "E_Subsolo"
DZ = json.loads((EP.PROJ / "POE642_Book/checklist/dados/doze_k.json").read_text())[PLANTA]

# ----------------------------------------------------------------------------------------------------------------------
# A cabine (medidas no 12K B, em unidades da planta): o poço entre as paredes, 1954,2 a 2049,25 x 716,1 a 811,3; a parede
# de baixo até 820,65, com o vão da porta de 1979,5 a 2024,0. As proporções são as da cabine da Casa A
# (`final3840_casaa.ELEVADOR`), na escala do poço da Casa E (1,12): a cabine 4,5 para dentro do poço, o piso 5 para dentro
# da cabine; o vão da porta e as folhas telescópicas na parede de baixo da cabine; a soleira da face de baixo da cabine à
# face de fora da parede, entre os batentes.
ELEV = dict(poco=(1954.2, 716.1, 2049.25, 811.3),
            externo=(1958.7, 720.6, 2044.75, 806.8),
            interno=(1963.7, 725.6, 2039.75, 801.8),
            vao=(1981.0, 801.8, 2022.5, 806.8),
            folhas=[(1965.0, 803.9, 1983.4, 805.6), (1980.3, 803.9, 1998.7, 805.6),
                    (2004.9, 803.9, 2023.2, 805.6), (2020.2, 803.9, 2038.6, 805.6)],
            soleira=(1979.5, 806.8, 2024.0, 820.65),
            corrimaos=("cima", "esquerda", "direita"),
            rotulo=(1968.0, 752.0, 2035.5, 782.0),
            parede=(184, 186, 189), piso=(198, 200, 203), poco_cor=(112, 115, 118), inox_folha=(206, 208, 211),
            contorno=(70, 73, 76), quadro=(128, 131, 134), corrimao=(226, 228, 230), x=(160, 163, 166),
            soleira_cor=(198, 199, 200), face_soleira=(128, 130, 132),
            escovado=2.2, fio_sigma=1.2, brilho=14.0, semente=2660)


def _capsula(r, n=10):
    """O retângulo r com as pontas redondas (o raio, metade do lado menor)."""
    x0, y0, x1, y1 = r
    w, h = x1 - x0, y1 - y0
    rr = min(w, h) / 2
    pts = []
    if w >= h:
        for c, a0 in (((x1 - rr, (y0 + y1) / 2), -np.pi / 2), ((x0 + rr, (y0 + y1) / 2), np.pi / 2)):
            for t in np.linspace(a0, a0 + np.pi, n):
                pts.append((c[0] + rr * np.cos(t), c[1] + rr * np.sin(t)))
    else:
        for c, a0 in ((((x0 + x1) / 2, y1 - rr), 0.0), (((x0 + x1) / 2, y0 + rr), np.pi)):
            for t in np.linspace(a0, a0 + np.pi, n):
                pts.append((c[0] + rr * np.cos(t), c[1] + rr * np.sin(t)))
    return pts


def _anel(r, w):
    """O contorno de dentro do retângulo r, com a largura w."""
    x0, y0, x1, y1 = r
    return [V.ret(x0, y0, x1, y0 + w), V.ret(x0, y1 - w, x1, y1), V.ret(x0, y0 + w, x0 + w, y1 - w),
            V.ret(x1 - w, y0 + w, x1, y1 - w)]


def elevador(img, s=1.0, o=(0.0, 0.0), q=ELEV):
    P, O, I, S = q["poco"], q["externo"], q["interno"], q["soleira"]
    caixa = (P[0] - 2.0, P[1] - 2.0, P[2] + 2.0, S[3] + 0.5)
    jan, reg = SC._reg(img, s, o, caixa, folga=3)
    cob = lambda polys: V.cob(polys, jan, s, o)                                   # noqa: E731
    # o rótulo de antes (as letras escuras sobre a cabine), para voltar por cima no fim
    xs, ys = V.coords(jan, s, o)
    R = q["rotulo"]
    zona = ((xs[None, :] >= R[0]) & (xs[None, :] <= R[2]) & (ys[:, None] >= R[1]) & (ys[:, None] <= R[3]))
    a_rot, cor_rot = V.letras(reg, zona, dif=60.0, escala=s, area_min=0.8, piso_dif=0.0)
    # o aço escovado: o fio em pé (em unidades da planta, igual em qualquer escala) e o brilho largo no meio
    rng = np.random.default_rng(q["semente"])
    u = np.arange(P[0] - 5, P[2] + 5, 0.1)
    fio = gaussian_filter1d(rng.normal(0, 1, u.size), q["fio_sigma"] / 0.1)
    fio = np.interp(xs, u, fio / max(fio.std(), 1e-6)).astype(np.float32)[None, :]
    cx, cy = (I[0] + I[2]) / 2, (I[1] + I[3]) / 2
    rr = np.hypot((xs[None, :] - cx) / (I[2] - I[0]), (ys[:, None] - cy) / (I[3] - I[1]))
    luz = (q["brilho"] * np.clip(1 - 2 * rr, 0, 1)).astype(np.float32)

    def aco(base, com_luz=True):
        return np.float32(base)[None, None] + (q["escovado"] * fio + (luz if com_luz else 0))[..., None]

    def sombra(polys, forca, dist, sigma):
        nonlocal reg
        a = V.cob(polys, jan, s, (o[0] + dist, o[1] - dist))         # deslocada para baixo e para a esquerda
        a = cv2.GaussianBlur(a, (0, 0), max(0.3, sigma * s))
        reg = reg * (1 - forca * a[..., None])

    def pinta(a, cor):
        nonlocal reg
        reg = V.compor(reg, a, cor)

    # o poço (o branco e os fios de antes saem), com a sombra curta da cabine
    pinta(cob([V.ret(*P)]), q["poco_cor"])
    sombra([V.ret(*O)], 0.22, 1.15, 1.35)
    # a cabine e o piso dela
    pinta(cob([V.ret(*O)]), aco(q["parede"]))
    pinta(cob([V.ret(*I)]), aco(q["piso"]))
    # o quadro do painel do piso e o X fino
    k = 2.6
    Qd = (I[0] + k, I[1] + k, I[2] - k, I[3] - k)
    pinta(cob(_anel(Qd, 0.5)), q["quadro"])
    xs_ = [V.seg((Qd[0], Qd[1]), (Qd[2], Qd[3]), 0.5), V.seg((Qd[0], Qd[3]), (Qd[2], Qd[1]), 0.5)]
    pinta(0.45 * cob(xs_), q["x"])
    # os corrimãos nos lados sem porta, a 1,3 da parede, com as pontas redondas
    w, d, ponta = 1.6, 1.3, 13.0
    lados = {"cima": (I[0] + ponta, I[1] + d, I[2] - ponta, I[1] + d + w),
             "direita": (I[2] - d - w, I[1] + ponta, I[2] - d, I[3] - ponta),
             "baixo": (I[0] + ponta, I[3] - d - w, I[2] - ponta, I[3] - d),
             "esquerda": (I[0] + d, I[1] + ponta, I[0] + d + w, I[3] - ponta)}
    for lado in q["corrimaos"]:
        pc = [_capsula(lados[lado])]
        sombra(pc, 0.28, 0.8, 0.7)
        a = cob(pc)
        pinta(a, q["corrimao"])
        nucleo = [_capsula((lados[lado][0] + 0.35, lados[lado][1] + 0.35, lados[lado][2] - 0.35,
                            lados[lado][3] - 0.35))]
        pinta(np.clip(a - cob(nucleo), 0, 1), q["contorno"])
    # a porta: o vão escuro e as folhas telescópicas em inox, com o contorno fino
    pinta(cob([V.ret(*q["vao"])]), q["poco_cor"])
    for f in q["folhas"]:
        pinta(cob([V.ret(*f)]), q["inox_folha"])
        pinta(cob(_anel(f, 0.35)), q["contorno"])
    pinta(cob(_anel(I, 0.45)), q["quadro"])
    pinta(cob(_anel(O, 0.5)), q["contorno"])
    # a soleira de inox escovado entre os batentes (a parede lisa), com as faces da parede em cinza fino
    pinta(cob([V.ret(*S)]), aco(q["soleira_cor"], com_luz=False))
    pinta(cob([V.ret(S[0], S[1], S[0] + 0.6, S[3]), V.ret(S[2] - 0.6, S[1], S[2], S[3])]), q["face_soleira"])
    # o rótulo de volta
    if a_rot.any():
        reg = V.compor(reg, a_rot, cor_rot)
    return SC._por(img, jan, reg)


# Os tocos pretos sob a porta (12K: 1979,6 a 1981,3 e 2022,7 a 2024,6, de 820 a 829,7, com a base marrom até 831): o
# vinílico da mesma linha, 7 unidades para dentro (as réguas correm deitadas), com a emenda suave dos lados e embaixo.
TOCOS = [((1978.4, 820.65, 1983.4, 831.9), (7.0, 0.0)), ((2021.3, 820.65, 2026.3, 831.9), (-7.0, 0.0))]


def elevador_tocos(img, s=1.0, o=(0.0, 0.0), q=TOCOS):
    for r, d in q:
        img = SC._copia(img, s, o, r, d, lados="lrb", pena=0.6)
    return img


# O shaft à direita do poço (12K: 2058,75 a 2073,05 x 716,1 a 811,3): o branco liso (os fios de antes saem) e o X dos
# shafts (`subsolo_casad_3011.elevador_shaft`: de canto a canto, recuo 1,8, traço 3,4, vão 2,2, 0,8 de largura, no cinza
# 172), só sobre o branco.
SHAFT = dict(r=(2058.75, 716.1, 2073.05, 811.3),
             x=dict(busca=(2056.0, 713.0, 2076.0, 814.0), cor=(172.0, 172.0, 172.0), larg=0.8, traco=3.4, vao=2.2,
                    recuo=1.8))


def elevador_shaft(img, s=1.0, o=(0.0, 0.0), q=SHAFT):
    img = SC._pinta(img, s, o, [q["r"]], (255, 255, 255))
    return SC.elevador_shaft(img, s, o, q["x"])


REG = (1880.0, 680.0, 2060.0, 870.0)            # o registro local (60 além da caixa, dentro do 12K)
ITENS = {"elevador": REG, "elevador_tocos": REG, "elevador_shaft": REG}
ORDEM = ["elevador", "elevador_tocos", "elevador_shaft"]


def item(img, nome, s=1.0, origem=(0.0, 0.0)):
    return globals()[nome](img, s, origem)


def main(so=None):
    c, pav = PLANTA.split("_")
    nomes = [n for n in ORDEM if not so or n in so]
    base = cv2.imread(str(EP.PROJ / EP.PLANTAS[PLANTA][0]))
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
