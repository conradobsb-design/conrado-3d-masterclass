"""Casa D Subsolo, 01/12 (3): o entorno da escada SOBE PARA O TÉRREO, o rótulo dela e o piso em frente à janela da
academia (pedidos do cliente no 12K B: "corrija as falhas no piso no entorno da escada e o rótulo" e "e em frente a
janela da academia também, corrija o piso").

- **escada_piso**: o Bege Bahia do hall em volta da escada tinha faixas de remendo: acima da parede de cima da escada
  (uma faixa esbranquiçada e manchada de x 826 a 1076, até a face da parede), à esquerda do primeiro degrau (a faixa
  estreita junto à escada e o canto acima dele) e acima do trilho da porta de correr da academia (a faixa amarelada de
  778 a 836). As três são refeitas com a trama do Bege Bahia limpo do hall, no tom do piso em volta, nítidas nas faces
  da escada, das paredes e do trilho.
- **escada_faixa** ("tem uma extensão do material da escada no piso. preciso que remova-o."): a faixa do material da
  escada que saía do primeiro degrau para o piso do hall (à esquerda da seta e do S, de cima a baixo) vira o Bege Bahia
  do hall; a escada começa na face da parede dela.
- **contorno_hall** ("corrija esse contorno, deixando-o reto"): no canto da borda da planta acima do rótulo, a linha
  em pé dava um dente para a esquerda antes do canto, o canto era arredondado e a linha deitada tinha a beira de baixo
  ondulada, com pontinhos claros: as duas são pintadas retas, com o canto em esquadro.
- **rotulo_escada_b** (só nas imagens B): as letras de SOBE PARA O / TÉRREO na Kalam estavam serrilhadas (com dentes
  das emendas do remendo antigo) e havia pontinhos escuros à direita delas. O piso atrás do rótulo é refeito inteiro e
  as duas linhas voltam na Kalam, desenhadas de novo pelos dados do rótulo
  (`POE642_CasaD/renders/POE642_CasaD_PH_Subsolo_rotulos_kalam.json`), no mesmo corpo de todos os rótulos (o fator
  único de `rotulos_kalam_casac.desenhar`), no mesmo meio e na mesma linha de base.
- **rotulo_escada_a** (só no 12K A): atrás das letras da Inter, o retângulo claro do remendo antigo. O Bege Bahia da
  zona é refeito inteiro e as letras (os px escuros, com a beira) voltam por cima, intactas.
- **academia_janela**: entre o caixilho da fachada de vidro da academia e o vinílico (de 762 ou 764,8, conforme a
  folha, até 767,7 no 12K; das colunas 762 ou 765 até a 767 na final), uma faixa clara com o degradê de um piso antigo,
  de cima a baixo da janela. O vinílico da academia vai até o caixilho: em cada linha, a faixa recebe o vinílico da
  mesma linha 8 unidades à direita (as tábuas seguem), começando logo depois do último traço escuro do caixilho.

Tudo em unidades da planta (os px da final 3840 x 2160); no 12K (~10,5 px por unidade) pelo registro local de cada
correção (ITENS). Onde a final e o 12K diferem no px (a escada do 12K está 2 unidades mais alta que a da final), o par
(final, 12K).

Final A e B, prancha e 12K A e B (pelo registro local).

  python3 subsolo_casad_0112b.py [itens]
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

PLANTA = "D_Subsolo"
DZ = json.loads((EP.PROJ / "POE642_Book/checklist/dados/doze_k.json").read_text())[PLANTA]
FONTE_HALL = (600.0, 1320.0, 680.0, 1390.0)       # o Bege Bahia limpo do hall, à esquerda


def _k(s):
    return 0 if s < 2.0 else 1


# ----------------------------------------------------------------------------------------------------------------------
# O entorno da escada (no 12K, a face de cima da parede de cima da escada em 1243,0, a face esquerda dela em 839,8; a
# faixa do primeiro degrau começa em 836 e desce de 1250,5 a 1324; o trilho da porta da academia de 777,4 a 835,4, com
# a beira de cima em 1333,7; na final, 1245, 840, 836, 1253 a 1326 e 1334,9).
ESCADA = dict(
    zonas=([((826.0, 1232.0, 1076.0, 1245.0), "tl"), ((826.0, 1245.0, 840.0, 1253.0), "l"),
            ((830.0, 1253.0, 836.0, 1326.0), "l"), ((778.0, 1326.0, 836.0, 1334.9), "t")],
           [((826.0, 1231.0, 1076.0, 1243.0), "tl"), ((826.0, 1243.0, 839.8, 1250.5), "l"),
            ((828.0, 1250.5, 836.0, 1324.5), "l"), ((777.4, 1325.5, 836.3, 1333.7), "t")]),
    fora=([(840.0, 1245.0, 1110.0, 1350.0), (836.0, 1253.0, 845.0, 1350.0), (740.0, 1326.0, 778.0, 1350.0),
           (776.0, 1334.9, 840.0, 1350.0), (1078.0, 1190.0, 1110.0, 1250.0), (686.0, 1244.0, 824.0, 1306.0)],
          [(839.8, 1243.0, 1110.0, 1350.0), (836.0, 1250.5, 845.0, 1350.0), (740.0, 1325.5, 777.4, 1350.0),
           (776.0, 1333.7, 840.0, 1350.0), (1078.0, 1190.0, 1110.0, 1250.0), (686.0, 1244.0, 824.0, 1306.0)]),
    fonte=FONTE_HALL)


def escada_piso(img, s=1.0, o=(0.0, 0.0), q=ESCADA):
    k = _k(s)
    return SC._piso(img, s, o, q["zonas"][k], q["fonte"], fora=list(q["fora"][k]), anel=5.0, sig=3.0, pena=1.2)


# A faixa do material da escada para fora do primeiro degrau ("tem uma extensão do material da escada no piso"): de
# 835,5 a 839,3 no 12K (com o fio escuro em 838,9), de 1250,6 até o batente da porta da academia (1329,3); na final, as
# colunas 836 a 839, das linhas 1253 a 1328. Ela vira o Bege Bahia do hall e a escada começa na face esquerda da parede
# dela (839,35 no 12K, 840 na final), alinhada com as paredes de cima e de baixo. (Medido no 12K já com `escada_piso`.)
ESCADA_FAIXA = dict(
    zona=((830.0, 1252.5, 840.0, 1329.0), (828.0, 1249.5, 839.35, 1329.3)),
    fora=([(840.0, 1240.0, 1110.0, 1350.0), (836.0, 1329.0, 845.0, 1350.0), (776.0, 1334.9, 840.0, 1350.0)],
          [(839.35, 1240.0, 1110.0, 1350.0), (835.5, 1329.3, 845.0, 1350.0), (776.0, 1333.7, 840.0, 1350.0)]),
    fonte=FONTE_HALL)


def escada_faixa(img, s=1.0, o=(0.0, 0.0), q=ESCADA_FAIXA):
    k = _k(s)
    return SC._piso(img, s, o, [(q["zona"][k], "l")], q["fonte"], fora=list(q["fora"][k]), anel=5.0, sig=3.0, pena=1.2)


# O contorno do canto do hall acima do rótulo ("corrija esse contorno, deixando-o reto"): a linha em pé da borda da
# planta (12K: 762,5 a 764,7; final: as colunas 762 a 764) dava um dente para a esquerda de 1189,6 até o canto (1200) e
# o canto era arredondado; a linha deitada (12K: 1200,3 a 1202,6, com a beira de baixo ondulada e pontinhos claros)
# vai da parede da esquerda (face em 558) ao canto. Refeito por pintura: o piso por baixo e à direita (a faixa vizinha
# do mesmo piso), o branco de fora (a faixa vizinha à esquerda) e as duas linhas retas numa cobertura só, na cor medida
# no trecho reto de cada uma, o canto em esquadro; a borda do remendo some aos poucos sobre a linha que já estava reta
# (em cima e à esquerda). No 12K a linha deitada é refeita de ponta a ponta (a beira de baixo reta); na final, que já é
# reta, só o trecho do canto.
CONTORNO = dict(
    em_pe=((762.46, 764.74), (762.48, 764.73)),          # x da linha em pé (as faces)
    deitada=((1200.46, 1202.86), (1200.27, 1202.60)),    # y da linha deitada (as faces)
    de=((1185.0, 735.0), (1185.0, 557.0)),               # de onde refazer: y da linha em pé, x da deitada
    cor_pe=(763.0, 1172.0, 764.0, 1184.0),               # a amostra da cor de cada linha (o trecho reto)
    cor_deitada=(640.0, 1201.0, 700.0, 1202.0))


def contorno_hall(img, s=1.0, o=(0.0, 0.0), q=CONTORNO):
    k = _k(s)
    xe, xd = q["em_pe"][k]
    ya, yb = q["deitada"][k]
    y0, x0 = q["de"][k]
    xm, ym = (xe + xd) / 2, (ya + yb) / 2
    caixa = (x0, y0, xd + 1.5, yb + 1.5)
    jan, reg = SC._reg(img, s, o, caixa, folga=2)
    novo = reg.copy()
    for r, d in (((x0, yb - 0.3, xd + 1.5, yb + 1.5), (0.0, 2.0)),     # o piso por baixo da linha deitada
                 ((xm, y0, xd + 1.5, yb + 1.5), (2.5, 0.0)),           # o piso à direita da linha em pé
                 ((xe - 3.5, y0, xm, ym), (-5.0, 0.0))):              # o branco de fora, à esquerda da linha em pé
        a = SC.V.cob([SC.V.ret(*r)], jan, s, o)[..., None]
        novo = novo * (1 - a) + SC._fonte(img, jan, s, d) * a
    a = SC.V.cob([SC.V.ret(xe, y0, xd, ya), SC.V.ret(x0, ya, xd, yb)], jan, s, o)   # as duas linhas numa cobertura só
    if s >= 2:                                                         # a borda macia do 12K
        a = cv2.GaussianBlur(a, (0, 0), 0.13 * s)
    _, ys = SC.V.coords(jan, s, o)
    t = np.clip((ys - ya + 1.0) / 2.0, 0, 1)[:, None, None]           # a cor passa de uma linha à outra no canto
    c0, c1 = (np.float32(SC._cor_amostra(img, s, o, q[n])) for n in ("cor_pe", "cor_deitada"))
    cor = (1 - t) * c0 + t * c1
    novo = novo * (1 - a[..., None]) + cor * a[..., None]
    al = SC.G._pena(jan, s, o, caixa, "tlrb", 1.2)[..., None]
    return SC._por(img, jan, reg * (1 - al) + novo * al)


# ----------------------------------------------------------------------------------------------------------------------
# O rótulo da escada (SOBE PARA O / TÉRREO, de 703 a 815 x 1258 a 1292). B: o piso da zona refeito inteiro e as linhas
# de novo na Kalam; A (12K): o piso em volta das letras refeito.
ROT_ZONA = (688.0, 1246.0, 822.0, 1304.0)
ROT_NOME = "escada: escada"


def _kalam(img, s, o, nome=ROT_NOME):
    """As linhas do rótulo `nome` na Kalam, como `rotulos_kalam_casac.desenhar` (o mesmo fator único do corpo, calculado
    sobre todos os rótulos da planta), na imagem de escala s e origem o."""
    import rotulos_kalam_casac as KC
    import rotulos_kalam_casad as KD
    import rotulos_manuscritos_casaa as RM
    from PIL import ImageDraw, ImageFont
    rots = json.loads(KD.dados("Subsolo").read_text())
    k_altura = RM._altura_maiuscula(RM.FONTE)
    ref = ImageFont.truetype(str(RM.FONTE), 200)

    def corpo_para(cap):
        return cap * KC.ALTURA / (k_altura / 200)

    tetos = [larg / max(ref.getlength(t) * corpo_para(cap) / 200, 1e-6)
             for b in rots for t, mx, base, cap, larg in (b["linhas"] or [])]
    f_glob = min(1.0, max(KC.TETO_MIN, min(tetos) if tetos else 1.0))
    ss = 4
    for b in rots:
        if b["nome"] != nome or not b["linhas"]:
            continue
        cor = tuple(float(v) for v in b["cor"])
        for t, mx, base, cap, larg in b["linhas"]:
            c = corpo_para(cap)
            c *= min(f_glob, larg / max(ref.getlength(t) * c / 200, 1e-6))
            cs = c * s
            f = ImageFont.truetype(str(RM.FONTE), max(4, int(round(cs * ss))))
            u, v = (mx - o[0]) * s, (base - o[1]) * s
            lw = f.getlength(t) / ss
            bx, by = int(u - lw / 2) - 12, int(v - cs * 1.4) - 8
            w_, h_ = int(lw) + 24, int(cs * 2.2) + 16
            tela = Image.new("L", (w_ * ss, h_ * ss), 0)
            ImageDraw.Draw(tela).text(((u - bx) * ss, (v - by) * ss), t, font=f, fill=255, anchor="ms")
            a = np.asarray(tela.resize((w_, h_), Image.LANCZOS), np.float32)[..., None] / 255
            ya, yb, xa, xb = max(0, by), min(img.shape[0], by + h_), max(0, bx), min(img.shape[1], bx + w_)
            if yb <= ya or xb <= xa:
                continue
            reg = img[ya:yb, xa:xb].astype(np.float32)
            aa = a[ya - by:yb - by, xa - bx:xb - bx]
            img[ya:yb, xa:xb] = np.clip(np.round(reg * (1 - aa) + np.float32(cor) * aa), 0, 255).astype(np.uint8)
    return img


def rotulo_escada_b(img, s=1.0, o=(0.0, 0.0)):
    img = SC._piso(img, s, o, [(ROT_ZONA, "ltrb")], FONTE_HALL, anel=6.0, sig=3.0, pena=2.0)
    return _kalam(img, s, o)


def rotulo_escada_a(img, s=1.0, o=(0.0, 0.0)):
    """As letras da Inter (os px escuros, com a beira antisserrilhada) ficam; o resto da zona recebe o piso refeito."""
    if s < 2.0:                                    # na final A não há o retângulo
        return img
    jan, reg = SC._reg(img, s, o, ROT_ZONA, folga=0)
    m = (reg.mean(2) < 160).astype(np.uint8)
    m = cv2.dilate(m, SC._disco(0.3, s, 1)).astype(np.float32)
    a = np.clip(cv2.GaussianBlur(m, (0, 0), max(0.5, 0.1 * s)) * 1.4, 0, 1)[..., None]
    novo = SC._piso(img.copy(), s, o, [(ROT_ZONA, "ltrb")], FONTE_HALL, anel=6.0, sig=3.0, pena=2.0)
    X0, Y0, X1, Y1 = jan
    fundo = novo[Y0:Y1, X0:X1].astype(np.float32)
    img = novo
    return SC._por(img, jan, fundo * (1 - a) + reg * a)


# ----------------------------------------------------------------------------------------------------------------------
# A janela da academia (a fachada de vidro na face esquerda da academia, de 1344 a 1592). Em cada linha da faixa (de
# 761,5 a 768,3 no 12K, com a beira clara da faixa velha; de 761 a 768 na final), o começo é logo depois do último
# traço escuro do caixilho e da folha (o px mais escuro que 115 de 761,5 a 765,5); dali até a face (768,3 / 768), o
# vinílico da mesma linha 8 unidades à direita. As linhas da parede de cima e da de baixo (o meio da faixa escuro)
# ficam.
JANELA_ACAD = dict(faixa=((761.0, 1344.0, 768.0, 1593.0), (761.5, 1343.5, 768.3, 1593.0)), busca=(761.0, 765.6),
                   d=8.0)


def academia_janela(img, s=1.0, o=(0.0, 0.0), q=JANELA_ACAD):
    k = _k(s)
    x0, y0, x1, y1 = q["faixa"][k]
    jan, reg = SC._reg(img, s, o, (x0, y0, x1 + 1.0, y1), folga=0)
    xs, ys = SC.V.coords(jan, s, o)
    fon = SC._fonte(img, jan, s, (q["d"], 0.0))
    lum = reg.mean(2)
    b0, b1 = q["busca"]
    dentro_b = (xs >= b0) & (xs <= b1)
    meio = np.argmin(np.abs(xs - (x1 - 1.6)))
    a = np.zeros(lum.shape, np.float32)
    for i in range(lum.shape[0]):
        if lum[i, meio] < 120:                       # a parede (em cima e embaixo)
            continue
        esc = np.nonzero(dentro_b & (lum[i] < 115))[0]
        if not len(esc):
            continue
        ini = xs[esc.max()] + 0.6 / s + (0.12 if s >= 2.0 else 0.0)
        a[i] = np.clip(np.minimum((xs - ini) * s + 0.5, (x1 - xs) * s + 0.5), 0, 1)
    a[:, xs > x1] = 0
    a = a[..., None]
    return SC._por(img, jan, reg * (1 - a) + fon * a)


# ======================================================================================================================
ITENS = {"escada_piso": (600.0, 1230.0, 1010.0, 1400.0), "escada_faixa": (600.0, 1230.0, 1010.0, 1400.0),
         "contorno_hall": (600.0, 1100.0, 900.0, 1300.0),
         "rotulo_escada_b": (600.0, 1230.0, 1010.0, 1400.0), "rotulo_escada_a": (600.0, 1230.0, 1010.0, 1400.0),
         "academia_janela": (700.0, 1330.0, 900.0, 1620.0)}
JANELA = {"escada_piso": (600.0, 1225.0, 1085.0, 1395.0), "escada_faixa": (600.0, 1240.0, 860.0, 1395.0),
          "contorno_hall": (550.0, 1170.0, 790.0, 1215.0),
          "rotulo_escada_b": (600.0, 1240.0, 830.0, 1395.0), "rotulo_escada_a": (600.0, 1240.0, 830.0, 1395.0),
          "academia_janela": (745.0, 1335.0, 790.0, 1600.0)}
SO_B = {"rotulo_escada_b"}
SO_A = {"rotulo_escada_a"}
ORDEM = ["escada_piso", "escada_faixa", "contorno_hall", "rotulo_escada_b", "rotulo_escada_a", "academia_janela"]


def item(img, nome, s=1.0, origem=(0.0, 0.0)):
    return globals()[nome](img, s, origem)


def main(so=None):
    c, pav = PLANTA.split("_")
    base = cv2.imread(str(EP.PROJ / EP.PLANTAS[PLANTA][0]))
    nomes = [n for n in ORDEM if not so or n in so]
    novo = None
    for i, f in enumerate(EP.PLANTAS[PLANTA]):
        op = "A" if i == 0 else "B"
        im = cv2.imread(str(EP.PROJ / f))
        for nome in nomes:
            if (nome in SO_B and op != "B") or (nome in SO_A and op != "A"):
                continue
            im = item(im, nome)
        cv2.imwrite(str(EP.PROJ / f), im)
        if i == 0:
            novo = im
    pf = EP.PROJ / f"POE642_Casa{c}/entrega/POE642_Casa{c}_PH_{pav}_entrega.png"
    pr = cv2.imread(str(pf))
    pr[:2160] = novo
    cv2.imwrite(str(pf), pr)
    for op in os.environ.get("OPCOES", "AB"):
        nomes_op = [n for n in nomes if not ((n in SO_B and op != "B") or (n in SO_A and op != "A"))]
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
