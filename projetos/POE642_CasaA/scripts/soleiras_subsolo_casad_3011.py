"""Casa D Subsolo, 01/12: as soleiras no travertino escuro (regra R3), a parte do Subsolo de `soleiras_casad_3011.py`.

Cada função é uma soleira (o vão de face a face da parede e de ponta a ponta, medido na imagem a partir de `r`, que
vem do 12K B); a pedra, a medida e os filetes estão em `soleiras_casad_3011.soleira`. As soleiras estavam no Bege Bahia
(≈228,208,181), que o usuário recusou para soleira, com os filetes cinza nas bordas:

- **wc_dce**: a porta do WC DCE, vinda do DCE 1 (em pé; o rótulo do WC DCE, logo à esquerda, não é copiado para o
  lugar do filete).
- **dce1**: a porta do DCE 1, vinda da circulação de Bege Bahia (deitada).
- **deposito_escada**: a porta do depósito/casa de máquinas para o patamar da escada (em pé; as faces vêm do toco de
  baixo, o de cima tem o batente marrom; a folha de madeira do depósito encosta na pedra).
- **sauna** e **vestiario**: as portas da sauna e do vestiário, vindas da antessala (em pé). Na sauna, o toco de baixo
  é mais estreito que o vão (o caixilho do box ocupa a ponta da direita) e no vestiário o da direita encosta na
  bancada: as faces vêm de `r` (`tocos=""`).

Ficam como estão (sem soleira desenhada): a porta dupla do depósito (o granito encosta no Bege Bahia na linha da
parede), a ligação da academia com a antessala ("aqui não tem soleira, somente o vinílico"), as portas internas do
vestiário e do box da ducha, o elevador, os vidros e as janelas.

Final A e B, prancha e 12K A e B (pelo registro local de cada soleira).

  python3 soleiras_subsolo_casad_3011.py [soleiras]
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
import soleiras_casad_3011 as SC                 # noqa: E402

PLANTA = "D_Subsolo"
DZ = json.loads((EP.PROJ / "POE642_Book/checklist/dados/doze_k.json").read_text())[PLANTA]

# r: o vão (x0, y0, x1, y1) de partida (12K B); tocos: as pontas em que se medem as faces (no toco de parede alinhado a
# elas; a: a de cima ou a da esquerda; b: a de baixo ou a da direita); "" = as faces de `r`
SOLEIRAS = {
    "wc_dce": dict(r=(920.4, 1065.8, 929.4, 1101.9)),
    "dce1": dict(r=(934.5, 1150.3, 974.5, 1159.9)),
    "deposito_escada": dict(r=(1144.6, 1280.0, 1152.6, 1320.0), tocos="b"),
    "sauna": dict(r=(945.2, 1605.0, 955.0, 1655.2), tocos=""),
    "vestiario": dict(r=(1092.1, 1605.4, 1100.9, 1657.2), tocos=""),
}


def _f(nome):
    def f(img, s=1.0, o=(0.0, 0.0)):
        return SC.soleira(img, s, o, SOLEIRAS[nome])
    f.__name__ = nome
    return f


for _n in SOLEIRAS:
    globals()[_n] = _f(_n)


def _caixa(r, m=40.0):
    """A soleira com m unidades em volta, sem passar do alto do 12K do Subsolo (o registro olha 60 além da caixa)."""
    return (r[0] - m, max(r[1] - m, 1025.0), r[2] + m, r[3] + m)


# o retângulo de registro de cada correção no 12K (a soleira com 40 unidades em volta)
ITENS = {n: _caixa(q["r"]) for n, q in SOLEIRAS.items()}
JANELA = {}
SO_B = set()                                     # só na final B e no 12K B (rótulos da versão B, na Kalam)


def item(img, nome, s=1.0, origem=(0.0, 0.0)):
    return globals()[nome](img, s, origem)


def main(so=None):
    c, pav = PLANTA.split("_")
    base = cv2.imread(str(EP.PROJ / EP.PLANTAS[PLANTA][0]))
    nomes = [n for n in ITENS if not so or n in so]
    novo = None
    for i, f in enumerate(EP.PLANTAS[PLANTA]):            # [final A, final B]
        im = cv2.imread(str(EP.PROJ / f))
        for nome in nomes:
            if i == 1 or nome not in SO_B:
                im = item(im, nome)
        cv2.imwrite(str(EP.PROJ / f), im)
        if i == 0:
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
