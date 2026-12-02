"""Casa E Térreo, 02/12 (4): o Bege em volta dos vasos da varanda.

- **vasos_varanda** ("corrija o piso nessa região. note que ficou acinzentado o bege bahia"): em volta dos 2 vasos de
  folhagem junto ao vidro do living (`varanda/vaso-folhagem-b`, 44 unidades, em 1550,5 x 1473,5 e 1524,5) o Bege ficou
  o antigo, mais escuro e acinzentado (no 12K B, 180 a 194 contra 208 a 215 do Bege em volta, menos quente): a máscara
  da troca do Bege de 0112e (`bege_terreo_casae_0112e.png`) deixou um buraco em volta de cada vaso e termina em x 1575,
  antes do caixilho (1583,3). A caixa dos vasos (1514 a 1583,2 x 1441 a 1557) recebe o Bege tratado: a luz lisa (um
  plano por canal, ajustado no anel de Bege em volta, fora do banco e do caixilho, dividido pelo desenho da pedra)
  vezes o mesmo desenho da pedra de 0112e, nas mesmas coordenadas (emenda sem marca). Os 2 vasos voltam por cima, com
  a sombra de móvel.

Final, prancha e 12K A e B (pelo registro local).

  python3 terreo_casae_0112g.py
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
import terreo_casae_0112b as TB                  # noqa: E402
import terreo_casae_0112e as E                   # noqa: E402

PLANTA = "E_Terreo"
DZ = json.loads((EP.PROJ / "POE642_Book/checklist/dados/doze_k.json").read_text())[PLANTA]

VASOS = dict(caixa=(1514.0, 1441.0, 1583.2, 1557.0), anel=12.0, frente=1583.3,
             fora=[(1330.0, 1415.0, 1505.0, 1512.0)],
             png="POE642_CasaE/biblioteca-objetos/02-terreo/varanda/vaso-folhagem-b.png",
             centros=[(1550.5, 1473.5), (1550.5, 1524.5)], lado=44.0, pena=2.5, croma=0.015, lum=0.07)


def vasos_varanda(img, s=1.0, o=(0.0, 0.0), q=VASOS):
    x0, y0, x1, y1 = q["caixa"]
    a = q["anel"]
    jan, reg = SC._reg(img, s, o, (x0 - a, y0 - a, x1 + a, y1 + a), folga=2)
    X, Y = TB._uv(jan, s, o)
    D = E._desenho_na(jan, s, o)
    dentro = (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1)
    # o anel de Bege tratado em volta (fora do banco e do caixilho), no tom do Bege
    anel = ~dentro & (X < q["frente"])
    for r in q["fora"]:
        anel &= ~((X >= r[0]) & (X < r[2]) & (Y >= r[1]) & (Y < r[3]))
    L = reg.mean(2)
    soma = reg.sum(2) + 1e-3
    cr, cg = reg[..., 2] / soma, reg[..., 1] / soma
    r0, g0, L0 = np.median(cr[anel]), np.median(cg[anel]), np.median(L[anel])
    anel &= (np.hypot(cr - r0, cg - g0) < q["croma"]) & (np.abs(L / L0 - 1) < q["lum"])
    # a luz lisa: um plano por canal no anel, do Bege dividido pelo desenho
    base = reg / np.maximum(D, 0.3)
    A = np.stack([np.ones(anel.sum()), X[anel] - x0, Y[anel] - y0], 1)
    liso = np.zeros_like(reg)
    for c in range(3):
        coef, *_ = np.linalg.lstsq(A, base[..., c][anel], rcond=None)
        liso[..., c] = coef[0] + coef[1] * (X - x0) + coef[2] * (Y - y0)
    novo = liso * D
    # a caixa, com a emenda suave em cima, embaixo e à esquerda (à direita, o caixilho)
    pn = q["pena"]
    al = np.clip((X - x0) / pn, 0, 1) * np.clip((Y - y0) / pn, 0, 1) * np.clip((y1 - Y) / pn, 0, 1)
    al *= np.clip((q["frente"] - X) * s + 0.5, 0, 1) * (X >= x0 - 0.01)
    out = reg * (1 - al[..., None]) + novo * al[..., None]
    img = SC._por(img, jan, out)
    P = TB._png(q["png"])
    for cx, cy in q["centros"]:
        img = np.clip(np.round(TB._pousa(img, P, cx, cy, q["lado"], q["lado"], 0.0, s, o, "movel")), 0, 255)
        img = img.astype(np.uint8)
    return img


ITENS = {"vasos_varanda": (1490.0, 1425.0, 1600.0, 1570.0)}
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
