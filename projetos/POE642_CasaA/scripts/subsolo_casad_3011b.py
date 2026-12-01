"""Casa D Subsolo, 01/12 (b): os restos que sobraram no 12K B depois das correções de 30/11 (`subsolo_casad_3011.py`) —
o fio escuro nas faces das paredes do depósito, a emenda no piso do vestiário, o trinco no vão do depósito, o dente de
serra na diagonal da escada e o pontinho amarelo junto ao pilar da academia.

Conferidos um a um no 12K B atual e nas duas finais; cada função abaixo é um deles (o detalhe de cada uma está no
comentário junto dela):

- **deposito_parede** (item 6): o fio escuro na face de cima do depósito/casa de máquinas e nas faces da esquerda e da
  direita sai; a parede encosta no piso sem filete, como no WC DCE e no DCE 1 (`subsolo_casad_3011.wc_contorno`).
- **vestiario_emenda** (item 7): a emenda deitada no Bege Bahia do vestiário (y≈1698, x 1134 a 1198) sai.
- **deposito_trinco** (item 8): a marquinha clara e escura no encontro das duas folhas da porta dupla do depósito sai.
- **escada_diagonal** (Obs. do item 5): a divisão em diagonal entre os degraus de baixo e os de cima (em
  transparência) fica uma reta só, sem o dente de serra, a lasca no alto e o degrau na quina do espelho.
- **ponto_academia** (Obs. do item 17): sai o pontinho amarelo solto junto ao pilar de cima das portas da academia.
- **rotulo_sobe** (varredura, só no 12K B): sai o retângulo do remendo antigo atrás de "SOBE PARA O TÉRREO"; as
  letras ficam.

As soleiras (o tom delas) ficam para a outra correção: nada aqui mexe nelas.

Tudo em unidades da planta (os px da final 3840 x 2160); no 12K (~10,5 px por unidade) pelo registro local. As
medidas vêm da final A (o registro local do 12K casa com ela).

Final A e B, prancha e 12K A e B (pelo registro local).

  python3 subsolo_casad_3011b.py [itens]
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
import subsolo_casad_3011 as SC                  # noqa: E402

PLANTA = "D_Subsolo"
DZ = json.loads((EP.PROJ / "POE642_Book/checklist/dados/doze_k.json").read_text())[PLANTA]


# ----------------------------------------------------------------------------------------------------------------------
# Item 6 (o depósito/casa de máquinas, de 1088,5 a 1332,5 x 1008 para baixo): nas faces das paredes, o fio escuro do
# contorno antigo (na final, as linhas 1007 e 1008 em cima, a coluna 1088 à esquerda e a 1332 à direita; no 12K o
# mesmo fio, mais forte em cima). Como no WC DCE e no DCE 1 (`subsolo_casad_3011.wc_contorno`, `dce1_contorno`), cada
# face fica reta e sem filete: até ela, a parede de 2,5 unidades para dentro da parede; depois dela, o piso de 2,2 a
# 2,5 unidades para dentro do depósito (a borda nítida pela cobertura). Em cima, de ponta a ponta (1088,5 a 1332,5); à
# esquerda, até a ponta da parede no vão da porta dupla (1160,5); à direita, até a parede de baixo (1225).
DEP_PAREDE = dict(topo=(1088.0, 1333.0, 1008.0), esq=(1008.0, 1160.4, 1088.5), dir=(1008.0, 1225.0, 1332.5))


def deposito_parede(img, s=1.0, o=(0.0, 0.0), q=DEP_PAREDE):
    x0, x1, y = q["topo"]
    img = SC._aresta(img, s, o, "h", x0, x1, y, 1.0, 1.9, -2.5, 2.2)
    a0, a1, x = q["esq"]
    img = SC._aresta(img, s, o, "v", a0, a1, x, 1.0, 1.9, -2.5, 2.4, pontas="f", pena=0.6)
    a0, a1, x = q["dir"]
    return SC._aresta(img, s, o, "v", a0, a1, x, 1.9, 1.0, -2.4, 2.5)


# ----------------------------------------------------------------------------------------------------------------------
# Item 7 (o vestiário): no Bege Bahia, uma emenda deitada de um remendo antigo (o fio claro em y≈1698, de x 1134 a
# 1198; no 12K, y≈1698,4). A faixa da emenda recebe o mesmo piso de 3 unidades abaixo, com a emenda suave em volta.
VEST_EMENDA = ((1134.5, 1696.6, 1199.0, 1699.6), (0.0, 3.0))


def vestiario_emenda(img, s=1.0, o=(0.0, 0.0), q=VEST_EMENDA):
    r, d = q
    return SC._copia(img, s, o, r, d, lados="ltrb", pena=0.6)


# ----------------------------------------------------------------------------------------------------------------------
# Item 8 (a porta dupla do depósito, fechada, na face x≈1087,5): no encontro das duas folhas (y≈1200 a 1204), uma
# marquinha clara e escura (um trinco) que sai do desenho das folhas. A faixa das folhas e do piso dos dois lados
# (1086,9 a 1090,6) recebe a mesma faixa de 6,5 unidades abaixo (as folhas são retas em pé).
DEP_TRINCO = ((1086.9, 1199.6, 1090.6, 1205.2), (0.0, 6.5))


def deposito_trinco(img, s=1.0, o=(0.0, 0.0), q=DEP_TRINCO):
    r, d = q
    return SC._copia(img, s, o, r, d, lados="tb", pena=0.6)


# ----------------------------------------------------------------------------------------------------------------------
# Obs. do item 5 (a escada, de 949,5 a 992 x 1252,4 a 1321,8): os degraus de cima estão em transparência (o mesmo
# mármore com ~40 % de branco por cima) e a divisão com os de baixo é uma diagonal; no 12K ela é um dente de serra, com
# uma lasca solta no alto e um degrau na quina do espelho (x≈972). A reta é medida em cada imagem (na final A,
# x = 957,5 + 0,538 (y - 1266); no 12K, ~1,5 unidade à esquerda): o ajuste da passagem do escuro para o claro, linha
# a linha, sem os dentes. Junto da reta (até 2,2 unidades de cada lado), cada lado recebe o mesmo lado da escada 7
# unidades em pé para longe da reta (o claro de cima, o escuro de baixo: os espelhos, que são em pé, continuam; no pé
# da escada, o escuro de 7 unidades à esquerda; no alto, onde não há claro acima, a pedra desmisturada do branco de
# ~40 %), e a divisão entre os dois é a cobertura do lado de cima da reta, nítida e antisserrilhada.
ESCADA = dict(caixa=(948.6, 1252.4, 995.0, 1321.8), p0=(957.5, 1266.0), inclinacao=0.538, faixa=2.2, busca=6.0,
              passo=7.0)


def _reta_escada(L, xs, ys, q):
    """A reta da divisão medida na própria imagem: em cada linha, onde a luminância (alisada) passa do escuro para o
    claro perto da reta da final; o ajuste x = a + b y com os pontos fora (os dentes, os espelhos) descartados."""
    x0, y0 = q["p0"]
    k = q["inclinacao"]
    pts = []
    for i, y in enumerate(ys):
        if y < q["caixa"][1] + 3 or y > q["caixa"][3] - 3:
            continue
        xc = x0 + k * (y - y0)
        sel = np.abs(xs - xc) < q["busca"]
        if sel.sum() < 6:
            continue
        lin = np.convolve(L[i, sel], np.ones(5) / 5, mode="same")
        xx = xs[sel]
        esq, dir_ = np.median(lin[:len(lin) // 4]), np.median(lin[-len(lin) // 4:])
        if dir_ - esq < 8:
            continue
        meio = (esq + dir_) / 2
        cr = np.where((lin[:-1] < meio) & (lin[1:] >= meio))[0]
        cr = cr[(cr > 2) & (cr < len(lin) - 3)]
        if len(cr):
            j = cr[np.argmin(np.abs(xx[cr] - xc))]
            pts.append((y, xx[j]))
    if len(pts) < 10:
        return x0, k, y0
    P = np.array(pts)
    b, a = np.polyfit(P[:, 0], P[:, 1], 1)
    for _ in range(3):
        r = np.abs(P[:, 1] - (a + b * P[:, 0]))
        P = P[r < max(0.6, 2.0 * np.median(r))]
        b, a = np.polyfit(P[:, 0], P[:, 1], 1)
    return a + b * y0, b, y0


def escada_diagonal(img, s=1.0, o=(0.0, 0.0), q=ESCADA):
    jan, reg = SC._reg(img, s, o, q["caixa"], folga=0)
    xs, ys = V.coords(jan, s, o)
    L = reg.mean(2)
    x0, k, y0 = _reta_escada(L, xs, ys, q)
    X, Y = np.meshgrid(xs, ys)
    # a distância (em unidades) de cada px à reta x = x0 + k (y - y0), positiva do lado de cima (à direita)
    d = (X - (x0 + k * (Y - y0))) / np.hypot(1.0, k)
    claro = d > 0
    longe = np.abs(d) > q["faixa"] + 1.0
    escuro_m = np.median(reg[(~claro) & longe], axis=0)
    claro_m = np.median(reg[claro & longe], axis=0)
    alfa = float(np.clip(np.median((claro_m - escuro_m) / np.maximum(255.0 - escuro_m, 1.0)), 0.05, 0.9))
    # o px tem o branco por cima quando está mais perto do tom claro do lugar que do escuro (os dois medidos de cada
    # lado, longe da reta, alisados)
    sg = 3.0 * s
    def local(m):
        return cv2.GaussianBlur(np.where(m, L, 0).astype(np.float32), (0, 0), sg) / np.maximum(
            cv2.GaussianBlur(m.astype(np.float32), (0, 0), sg), 1e-3)
    Lc, Le = local(claro & longe), local((~claro) & longe)
    tem = np.clip((L - Le) / np.maximum(Lc - Le, 5.0) * 2.0 - 0.5, 0, 1)[..., None]
    pedra = reg * (1 - tem) + (reg - 255.0 * alfa) / (1 - alfa) * tem
    cob = np.clip(d * s + 0.5, 0, 1)[..., None]                # a cobertura do lado de cima, no px
    desm = pedra + alfa * (255.0 - pedra) * cob                # (a pedra desmisturada, onde não há de onde copiar)
    # cada lado, de preferência, é o mesmo lado da escada `passo` unidades em pé para longe da reta (os espelhos em pé
    # continuam): o claro de cima, o escuro de baixo; no pé da escada, o escuro de `passo` à esquerda
    pa = q["passo"]
    y0c, y1c = q["caixa"][1] + 0.3, q["caixa"][3] - 0.3
    cima = SC._fonte(img, jan, s, (0.0, -pa))
    baixo = SC._fonte(img, jan, s, (0.0, pa))
    esq = SC._fonte(img, jan, s, (-pa, 0.0))
    tem_cima = np.clip((Y - pa - y0c) / 1.5, 0, 1)[..., None]
    tem_baixo = np.clip((y1c - Y - pa) / 1.5, 0, 1)[..., None]
    claro_f = cima * tem_cima + desm * (1 - tem_cima)
    escuro_f = baixo * tem_baixo + esq * (1 - tem_baixo)
    novo = escuro_f * (1 - cob) + claro_f * cob
    w = np.clip((q["faixa"] - np.abs(d)) / 0.8, 0, 1)[..., None]
    return SC._por(img, jan, reg * (1 - w) + novo * w)


# ----------------------------------------------------------------------------------------------------------------------
# Obs. do item 17 (as portas de vidro da academia): o pontinho amarelo solto no canto do pilar de cima com o vinílico
# (768 a 770 x 1342,7 a 1344,1). O fio escuro sob a parede e o vinílico das mesmas linhas, 3,5 unidades à direita;
# a soleira (à esquerda de 767,6) não entra.
PONTO_ACADEMIA = ((767.7, 1341.6, 770.8, 1344.6), (3.5, 0.0))


def ponto_academia(img, s=1.0, o=(0.0, 0.0), q=PONTO_ACADEMIA):
    r, d = q
    return SC._copia(img, s, o, r, d, lados="rtb", pena=0.5)


# ----------------------------------------------------------------------------------------------------------------------
# Varredura: atrás de "SOBE PARA O TÉRREO" (no hall da escada), o retângulo de um remendo antigo no Bege Bahia, com a
# beira de baixo reta em y≈1297,5 (de 700 a 800) e a da direita em x≈800. O Bege Bahia atrás do rótulo é refeito
# contínuo como em `subsolo_casad_3011.rotulo_sauna` (a trama do Bege Bahia limpo do mesmo hall, no tom do piso em
# volta); as letras da Kalam ficam como estão. Só no 12K B (`SO_B`; nas finais não há o remendo, e no 12K A, com as
# letras grossas da outra fonte, também não).
ROT_SOBE = dict(zona=(692.0, 1248.5, 806.0, 1302.0), lados="ltrb", fonte=(600.0, 1320.0, 680.0, 1390.0))


def rotulo_sobe(img, s=1.0, o=(0.0, 0.0), q=ROT_SOBE):
    if s < 2.0:                                    # nas finais não há o remendo (e as letras grossas da A são da final)
        return img
    return SC._rotulo(img, s, o, q)


# ======================================================================================================================
# o retângulo de registro de cada correção no 12K (dentro do 12K com folga: x 534 a 1581, y 1021 a 1726); a janela que
# se mexe pode ser maior (JANELA)
ITENS = {"deposito_parede": (1060.0, 1021.0, 1360.0, 1240.0), "vestiario_emenda": (1100.0, 1640.0, 1230.0, 1726.0),
         "deposito_trinco": (1040.0, 1150.0, 1140.0, 1250.0), "escada_diagonal": (900.0, 1230.0, 1040.0, 1340.0),
         "ponto_academia": (720.0, 1300.0, 820.0, 1390.0), "rotulo_sobe": (600.0, 1230.0, 840.0, 1400.0)}
JANELA = {"deposito_parede": (1080.0, 1000.0, 1340.0, 1230.0)}
SO_B = {"rotulo_sobe"}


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
