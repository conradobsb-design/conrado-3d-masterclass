"""Casa D Térreo (30/11): a água rasa (a prainha e o degrau em volta do spa) no cinza equilibrado das Casas A, B e C.

Usuário, perguntado se a Casa D levava o mesmo tom da prainha e do spa das outras casas: "aplique o mesmo cinza na casa
D". O raso, que estava no turquesa claro, vai ao cinza equilibrado do fundo, pela mesma regra das Casas A, B e C
(`prainha_cinza_casaa_2511.RASO`: o matiz +34°, a saturação a 85%, a luminosidade a 80%; a parte funda pelos
retângulos de `piscinas_sobrias_1911.FUNDO["D"]`, que já estava no azul-ardósia sóbrio). O pastilhado, os reflexos, as
bordas, o vidro e os rótulos ficam. A Casa D não tem degraus entre o raso e o fundo (a prainha encosta direto na
piscina funda), então não há degradê de degraus como na Casa C.

Final A e B, prancha e 12K A e B (pelo registro local).

  python3 piscina_casad_3011.py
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
import esquadrias_pretas_1911 as EP      # noqa: E402
import vetor_2511 as V                   # noqa: E402
import um_pav_casaa_2511d as DD          # noqa: E402
import piscinas_sobrias_1911 as PS       # noqa: E402
import prainha_cinza_casaa_2511 as P     # noqa: E402

PLANTA = "D_Terreo"
DZ = json.loads((EP.PROJ / "POE642_Book/checklist/dados/doze_k.json").read_text())[PLANTA]
CAIXA = (880.0, 480.0, 1290.0, 1000.0)       # a piscina inteira, a prainha e o spa, com folga de deck


def piscina(img, s, origem):
    jan = V.janela(img, CAIXA, s, origem, folga=0)
    X0, Y0, X1, Y1 = jan
    sub = img[Y0:Y1, X0:X1].copy()
    rets = []
    for x0, y0, x1, y1, lados in PS.FUNDO["D"]:
        r = ((x0 - origem[0]) * s - X0, (y0 - origem[1]) * s - Y0, (x1 - origem[0]) * s - X0, (y1 - origem[1]) * s - Y0)
        rets.append(tuple(int(round(v)) for v in r) + (lados,))
    wr, _ = P.peso_raso(sub, rets, s)
    novo = PS.aplicar(sub, wr, P.RASO)
    img[Y0:Y1, X0:X1] = np.clip(np.round(np.asarray(novo, np.float32)), 0, 255).astype(np.uint8)
    return img


FUNC = {"piscina": piscina}
ITENS = {"piscina": CAIXA}


def item(img, nome, escala=1.0, origem=(0.0, 0.0)):
    return FUNC[nome](img, escala, origem)


def main(so=None):
    c, pav = PLANTA.split("_")
    base = cv2.imread(str(EP.PROJ / EP.PLANTAS[PLANTA][0]))
    nomes = [n for n in ITENS if not so or n in so]
    for f in EP.PLANTAS[PLANTA]:
        im = cv2.imread(str(EP.PROJ / f))
        for nome in nomes:
            im = item(im, nome)
        cv2.imwrite(str(EP.PROJ / f), im)
        if f == EP.PLANTAS[PLANTA][0]:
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
