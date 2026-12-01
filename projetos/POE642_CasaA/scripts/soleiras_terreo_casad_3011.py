"""Casa D Térreo, 01/12: as soleiras no travertino escuro (regra R3), a parte do Térreo de `soleiras_casad_3011.py`.

Cada função é uma soleira (o vão de face a face da parede e de ponta a ponta, medido na imagem a partir de `r`, que
vem do 12K B); a pedra, a medida e os filetes estão em `soleiras_casad_3011.soleira`. As soleiras tinham ≈229,217,202,
chapadas, com os filetes cinza nas bordas:

- **suite_master**: a porta da circulação da esquerda para a suíte master (em pé, x ≈1120,5 a 1130).
- **circ_intima**: a porta da circulação da esquerda para a sala íntima (em pé, x ≈1440 a 1449,5).
- **suite1** e **suite2**: as portas das suítes 1 e 2 (deitadas, na parede de baixo das circulações). Na suíte 2, as
  faces vêm só do toco da direita (o da esquerda desce com a sombra até ≈1423).
- **banho1**, **banho2**: as portas dos banhos 1 e 2, vindas dos closets (deitadas); **banho3**: a do banho 3, vinda da
  suíte/escritório (em pé).
- **bm_esq** e **bm_dir**: as duas portas de correr do banho master (do closet de 12,31 m² e do de 6,32 m²): a parede
  com o bolso da folha tem ≈15 unidades (bm_esq, 760 a 775,5); a folha de correr corre junto da soleira e fica (do lado
  do closet no bm_esq; na bm_dir, por cima da beira direita, e abaixo da ponta dela o vinílico do closet encosta na
  pedra, sem o borrão da ponta antiga). Na bm_dir, as faces vêm do toco de baixo (o de cima tem o bolso da folha).
- **intima_circ**: a porta da sala íntima para a circulação da direita (em pé).
- **living_circ** e **living_escritorio**: as duas portas de correr do living para a circulação da direita e para a
  suíte/escritório (deitadas, na parede de cima da ala dos quartos; a folha fica no living, acima; do lado do living
  o fio cinza da parede segue como nos tocos).
- **circ_escritorio**: a porta da circulação da direita para a suíte/escritório (em pé).
- **lavabo**: a porta do lavabo (em pé; o travertino do piso dos dois lados, a pedra mais escura no vão).
- **cozinha**: a porta de correr da cozinha para o living (deitada): a pedra na espessura toda da parede (≈667,8 a
  686,4, onde antes o granito da cozinha entrava no vão acima da folha), a folha de correr por cima, e na ponta da
  direita a pedra vai até a parede, que ali tem um dente.
- **hall_garagem**: a porta do hall de entrada para a garagem (deitada): de ≈2515,9 (cobre o batente marrom da ponta
  da esquerda) a ≈2617,5; do lado da garagem sai o fio prateado de cima, do lado do hall a linha cinza de baixo; a
  ponta da folha pendurada na esquerda fica como está. Na final B, onde a soleira estava em madeira (o desenho antigo),
  a mesma pedra.
- **dce** e **wc_dce**: as portas do DCE (deitada) e do WC DCE (em pé).

Ficam como estão (sem soleira desenhada): a pivotante da entrada, a porta do living para a garagem, as do louceiro, da
despensa, da área de serviço e da área descoberta, as passagens dos closets, a porta interna do banho gourmet, o
elevador, os vidros e as janelas.

Final A e B, prancha e 12K A e B (pelo registro local de cada soleira).

  python3 soleiras_terreo_casad_3011.py [soleiras]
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

PLANTA = "D_Terreo"
DZ = json.loads((EP.PROJ / "POE642_Book/checklist/dados/doze_k.json").read_text())[PLANTA]

# r: o vão (x0, y0, x1, y1) de partida (12K B); tocos / pontas: as pontas em que se medem as faces (no toco de parede
# alinhado a elas) / as faces de topo (a: a de cima ou a da esquerda; b: a de baixo ou a da direita); lados_fio: os lados
# em que os filetes de fora viram o piso; folhas, intacto, trecho, fio_fixo, ate_parede: ver `soleiras_casad_3011`
SOLEIRAS = {
    "suite_master": dict(r=(1120.5, 1349.1, 1129.5, 1405.1)),
    "circ_intima": dict(r=(1440.5, 1347.3, 1449.5, 1406.6)),
    "suite1": dict(r=(1212.0, 1413.7, 1268.0, 1422.0)),
    "banho1": dict(r=(1142.5, 1542.3, 1193.5, 1550.8)),
    "bm_esq": dict(r=(760.0, 1605.4, 775.3, 1655.6), lados_fio="b", folhas=[(754.0, 1600.0, 760.3, 1660.0)]),
    "bm_dir": dict(r=(947.2, 1605.2, 956.9, 1655.4), tocos="b", trecho={"b": (1645.6, None)}, fio_fixo={"b": 4.0},
                   folhas=[(955.0, 1590.0, 959.2, 1645.8)]),
    "intima_circ": dict(r=(1760.0, 1346.2, 1768.0, 1403.0)),
    "living_circ": dict(r=(1842.0, 1329.6, 1909.5, 1340.0), lados_fio="b"),
    "suite2": dict(r=(1976.0, 1413.5, 2032.8, 1422.0), tocos="b"),
    "banho2": dict(r=(2050.4, 1542.0, 2100.8, 1551.0)),
    "circ_escritorio": dict(r=(2153.5, 1344.6, 2162.0, 1401.3)),
    "living_escritorio": dict(r=(2242.2, 1329.5, 2310.0, 1340.0), lados_fio="b"),
    "banho3": dict(r=(2269.5, 1555.3, 2279.0, 1606.0)),
    "lavabo": dict(r=(2452.5, 1214.9, 2461.2, 1271.3)),
    "cozinha": dict(r=(1977.6, 667.8, 2087.6, 686.4), folhas=[(1960.0, 672.4, 2080.0, 677.0)], ate_parede={"b": 1.6}),
    "hall_garagem": dict(r=(2515.9, 792.9, 2617.5, 801.2), tocos="a", pontas="b", fio_fixo={"a": 2.0, "b": 2.4},
                         intacto=[(2512.5, 801.0, 2518.7, 806.0)]),
    "dce": dict(r=(2489.0, 517.4, 2534.0, 527.0)),
    "wc_dce": dict(r=(2476.3, 569.8, 2485.5, 614.8)),
}


def _f(nome):
    def f(img, s=1.0, o=(0.0, 0.0)):
        return SC.soleira(img, s, o, SOLEIRAS[nome])
    f.__name__ = nome
    return f


for _n in SOLEIRAS:
    globals()[_n] = _f(_n)


def _caixa(r, m=40.0):
    return (r[0] - m, r[1] - m, r[2] + m, r[3] + m)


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
