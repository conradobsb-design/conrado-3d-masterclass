"""Casa E Subsolo, 01/12 (3): o Bege Bahia com as manchas de volta, reduzidas, e os chuveiros encostados na parede.

- **bege_manchas** (usuário: "o piso em marmore bege bahia do subsolo da casa E está sem manchas. havíamos pedido para
  reduzir, não remover."): o Bege Bahia da circulação, do depósito e da casa de máquinas de 5,83 m² estava liso, sem as
  nuvens da pedra (o pedido de 18/11 era reduzi-las, como nas outras casas). Volta o desenho das manchas do Bege Bahia
  aprovado das outras casas: a amostra limpa do corredor do Subsolo da Casa D no 12K (o Bege Bahia do Subsolo da Casa A,
  `BEGE_A`, com as manchas a 45%), guardada na biblioteca da Casa E (`01-subsolo/bege-bahia/`), dividida pela luz larga
  dela (o desenho em torno de 1, por canal) e tecida (image quilting) do tamanho do Subsolo da E, na escala do 12K. O
  piso de agora é multiplicado por esse desenho: o tom, a luz e as sombras ficam os da E. Só nos px do Bege Bahia (os
  perto do tom dele em cada ambiente; as letras, as portas, as soleiras, a escada e as paredes ficam de fora), com a
  beira suave. Na final, o mesmo desenho reduzido à escala dela.
- **chuveiros_parede** (usuário: "mantenha os chuveiros encostados na parede cinza."): os dois nichos claros na parede,
  onde terminavam os braços (o da ducha, embaixo; o do vestiário, à direita), viram a parede cinza; os braços acabam na
  face da parede, com a canopla encostada nela. Na ducha, a mancha cinza no piso logo acima da face do nicho vira o
  travertino dos lados.

Final, prancha e 12K A e B (pelo registro local).

  python3 subsolo_casae_0112c.py [itens]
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
import subsolo_casae_0112 as E1                  # noqa: E402

PLANTA = "E_Subsolo"
DZ = json.loads((EP.PROJ / "POE642_Book/checklist/dados/doze_k.json").read_text())[PLANTA]
BIB = EP.PROJ / "POE642_CasaE" / "biblioteca-objetos" / "01-subsolo"
PAREDE = (80, 80, 80)

# ----------------------------------------------------------------------------------------------------------------------
# O Bege Bahia. R: a caixa do desenho (unidades da planta); AMBIENTES: os ambientes de Bege Bahia (a circulação com a
# borda de cima da piscina, o depósito e a casa de máquinas de 5,83 m²); o desenho é tecido na metade da escala do 12K
# (`S_DESENHO`) e levado a cada imagem.
BEGE = dict(R=(855.0, 300.0, 2065.0, 712.0),
            ambientes=[(856.0, 301.0, 1772.5, 486.0), (1772.5, 301.0, 2064.0, 486.0), (1950.0, 486.0, 2052.0, 712.0)],
            amostra=BIB / "bege-bahia" / "bege-bahia-manchas-casa-d-12k.jpg", s_amostra=0.5, luz_px=200.0,
            S12=9.4014, p=48, sobra=12, semente=10113, de_max=9.0, beira=0.6, forca=1.0)
_DESENHO = {}


def desenho(q=BEGE):
    """O desenho das manchas (BGR, em torno de 1) na caixa R, a S12 * s_amostra px por unidade."""
    chave = (tuple(q["R"]), q["semente"])
    if chave in _DESENHO:
        return _DESENHO[chave]
    sys.path.insert(0, str(EP.PROJ / "_texturas"))
    from texturas import quilting
    am = cv2.imread(str(q["amostra"])).astype(np.float32)
    am = cv2.resize(am, None, fx=q["s_amostra"], fy=q["s_amostra"], interpolation=cv2.INTER_AREA)
    luz = cv2.GaussianBlur(am, (0, 0), q["luz_px"] * q["s_amostra"])
    rat = np.clip(am / np.maximum(luz, 1.0), 0.6, 1.3)
    fontes = [np.ascontiguousarray(v) for v in (rat, rat[:, ::-1], rat[::-1, :], rat[::-1, ::-1])]
    k = q["S12"] * q["s_amostra"]
    R = q["R"]
    alto, largo = int(np.ceil((R[3] - R[1]) * k)) + 2, int(np.ceil((R[2] - R[0]) * k)) + 2
    D = quilting(fontes, alto, largo, p=q["p"], sobra=q["sobra"], rng=np.random.default_rng(q["semente"]))
    D = D[:alto, :largo].astype(np.float32)
    D /= D.reshape(-1, 3).mean(axis=0)
    _DESENHO[chave] = D
    return D


def _desenho_na(jan, s, o, q=BEGE):
    """O desenho levado à janela da imagem (escala s, origem o)."""
    D = desenho(q)
    k = q["S12"] * q["s_amostra"]
    R = q["R"]
    if s < 0.8 * k:                                     # a final: o desenho reduzido por área antes
        f = s / k
        D = cv2.resize(D, (max(1, int(round(D.shape[1] * f))), max(1, int(round(D.shape[0] * f)))),
                       interpolation=cv2.INTER_AREA)
        k = s
    xs, ys = V.coords(jan, s, o)
    mx = ((xs - R[0]) * k - 0.5).astype(np.float32)
    my = ((ys - R[1]) * k - 0.5).astype(np.float32)
    MX, MY = np.meshgrid(mx, my)
    return cv2.remap(D, MX, MY, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def bege_manchas(img, s=1.0, o=(0.0, 0.0), q=BEGE):
    for amb in q["ambientes"]:
        jan, reg = SC._reg(img, s, o, amb, folga=0)
        if reg.size == 0:
            continue
        lab = cv2.cvtColor(np.clip(reg / 255.0, 0, 1).astype(np.float32), cv2.COLOR_BGR2LAB)
        cand = (lab[..., 0] > 78) & (lab[..., 0] < 95)
        tom = np.median(lab[cand], axis=0) if cand.any() else np.median(lab.reshape(-1, 3), axis=0)
        de = np.linalg.norm(lab - tom[None, None], axis=2)
        m = (de < q["de_max"]).astype(np.uint8)
        r = max(1, int(round(q["beira"] * s)))
        m = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
        a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), max(0.5, 0.5 * q["beira"] * s)) * m
        Dw = _desenho_na(jan, s, o, q)
        reg = reg * (1 + q["forca"] * a[..., None] * (Dw - 1))
        img = SC._por(img, jan, reg)
    return img


# ----------------------------------------------------------------------------------------------------------------------
# Os chuveiros encostados na parede cinza (medidas no 12K B): na ducha, a face da parede de baixo em 909,4 e o nicho de
# 1207,4 a 1232,2 x 909,7 a 915,6; no vestiário, a face da parede da direita em 1484,9 e o nicho de 1485 a 1491,2 x 865,4
# a 888,5. Os nichos viram parede; a canopla vai para a face (o braço já chega nela). Na ducha, o piso logo acima da face
# do nicho (a mancha cinza) recebe o travertino dos lados (as duas metades, com a emenda suave). O nicho recebe a parede
# de logo ao lado com o perfil dela (`_parede_perfil`), medida em cada imagem.
CHUV = dict(
    ducha=dict(nicho=(1206.8, 909.4, 1233.0, 918.5), face=909.4, eixo="h", fontes=[(1200.0, 1206.4), (1233.6, 1240.0)],
               piso=[((1209.0, 907.0, 1220.5, 909.4), (-12.0, 0.0)), ((1218.5, 907.0, 1231.0, 909.4), (11.0, 0.0))]),
    vestiario=dict(nicho=(1484.9, 863.8, 1493.6, 890.2), face=1484.9, eixo="v", fontes=[(856.0, 863.2), (890.8, 898.0)],
                   piso=[]),
)


def _parede_perfil(img, s, o, r, eixo, fontes):
    """O retângulo r vira a parede de logo ao lado: na parede deitada ("h"), cada linha recebe a mediana da mesma linha
    nos trechos de parede dos dois lados (`fontes`, em x); na de pé ("v"), cada coluna a da mesma coluna acima e abaixo
    (`fontes`, em y). O perfil da parede (a beira mais clara junto à face, no 12K) continua sem emenda."""
    jan, reg = SC._reg(img, s, o, r, folga=2)
    X0, Y0, X1, Y1 = jan
    idx = np.concatenate([np.arange(int(np.floor((a - o[i]) * s)), int(np.ceil((b - o[i]) * s)))
                          for a, b in fontes for i in [0 if eixo == "h" else 1]])
    if eixo == "h":
        perfil = np.median(img[Y0:Y1][:, idx].astype(np.float32), axis=1)             # (H, 3)
        fill = np.broadcast_to(perfil[:, None, :], reg.shape)
    else:
        perfil = np.median(img[idx][:, X0:X1].astype(np.float32), axis=0)             # (W, 3)
        fill = np.broadcast_to(perfil[None, :, :], reg.shape)
    a = V.cob([V.ret(*r)], jan, s, o)[..., None]
    return SC._por(img, jan, reg * (1 - a) + fill * a)


def chuveiros_parede(img, s=1.0, o=(0.0, 0.0), q=CHUV):
    c = E1.CROMO
    for nome, v in q.items():
        for r, d in v["piso"]:
            img = SC._copia(img, s, o, r, d, lados="lrt", pena=0.6)
        img = _parede_perfil(img, s, o, v["nicho"], v["eixo"], v["fontes"])
        ch = E1.CHUVEIROS[nome]
        x0, y0, x1, y1 = ch["cab"]
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        e, w2, p = 0.35, 0.75, v["face"]
        if ch["lado"] == "dir":
            braco, can = (x1, cy - w2, p, cy + w2), (p - 1.2, cy - 2.0, p, cy + 2.0)
            bb = (x1, cy - w2 - e, p, cy + w2 + e)
            brilho = (x1, cy - w2 + 0.15, p, cy - w2 + 0.6)
            cb = (can[0] - e, can[1] - e, can[2], can[3] + e)
        else:
            braco, can = (cx - w2, y1, cx + w2, p), (cx - 2.0, p - 1.2, cx + 2.0, p)
            bb = (cx - w2 - e, y1, cx + w2 + e, p)
            brilho = (cx - w2 + 0.15, y1, cx - w2 + 0.6, p)
            cb = (can[0] - e, can[1] - e, can[2] + e, can[3])
        for r, cor in ((bb, c["borda"]), (braco, c["cromo"]), (brilho, c["brilho"]), (cb, c["borda"]),
                       (can, c["cromo"])):
            img = SC._pinta(img, s, o, [r], cor)
    return img


REG = {"bege_manchas": (900.0, 320.0, 2060.0, 700.0), "chuveiros_parede": (1150.0, 760.0, 1500.0, 950.0)}
ITENS = dict(REG)
ORDEM = ["chuveiros_parede", "bege_manchas"]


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
