"""Casa E Térreo, 02/12 (d): as paredes do bloco de serviço e os adornos das mesas.

- **paredes_servico** ("corrija as paredes: sem linhas pretas e sem falhas"; CPD, despensa, elevador, DCE e WC DCE 1,
  área de serviço descoberta e GÁS): as paredes voltam à geometria do PDF. Os polígonos de parede do PDF (o cinza 91,
  em `paredes_servico_casae_0112d.json`, já no quadro da final) são repintados no grafite chapado (80), com a borda
  pela cobertura: somem as linhas e as falhas por dentro e as faces ficam retas. Na faixa de 1,6 unidade por fora de
  cada face, saem os px neutros que não são piso: as linhas pretas (o piso de logo além, na perpendicular à face) e,
  junto do piso colorido, o resto de parede ou o fio claro fora do PDF. Fora da limpeza: as esquadrias e os batentes do
  PDF (os retângulos brancos pequenos, 1 unidade em volta) e a adega.
- **adornos** ("adicione adorno na mesa de centro"; "adicione adornos nas mesas"; "adicione adornos"): os recortes da
  biblioteca (`POE642_CasaA/biblioteca-objetos/02-terreo/sala-de-estar/adornos`, os da Casa B 2611i), no tamanho real
  (0,6 unidade = 1 cm), com a sombra curta:
  - mesa redonda do living (as 4 poltronas): os livros ART e o vaso de cerâmica com flores secas;
  - tapete azul: na mesa gota, a tigela clara e a pilha de livros de linho bege; na mesinha quadrada, o nó de cerâmica;
  - varanda: na mesa gota, os livros ART e o vaso com o ramo verde; na mesinha quadrada, a tigela clara;
  - aparador do hall: o vaso com o ramo verde, a pilha de livros de linho bege e o nó de cerâmica.

Final, prancha e 12K A e B (pelo registro local).

  python3 terreo_casae_0112d.py [itens]
"""
import json
import os
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import esquadrias_pretas_1911 as EP              # noqa: E402
import um_pav_casaa_2511d as DD                  # noqa: E402
import subsolo_casad_3011 as SC                  # noqa: E402
import vetor_2511 as V                           # noqa: E402
import terreo_casae_0112b as TB                  # noqa: E402

PLANTA = "E_Terreo"
DZ = json.loads((EP.PROJ / "POE642_Book/checklist/dados/doze_k.json").read_text())[PLANTA]
PAREDE = (80.0, 80.0, 80.0)
_uv = TB._uv
PS = json.loads((AQUI / "paredes_servico_casae_0112d.json").read_text())


# ----------------------------------------------------------------------------------------------------------------------
SERV = dict(zonas=[(1950.0, 412.0, 2220.0, 552.0), (2210.0, 470.0, 2490.0, 668.0), (1950.0, 695.0, 2080.0, 821.0),
                   (2210.0, 695.0, 2392.0, 840.0), (2380.0, 695.0, 2495.0, 840.0)],
            fora=[(2078.0, 788.0, 2220.0, 840.0)], faixa=1.6, alem=1.4, s_max=20, dif=16.0, s_madeira=50,
            l_madeira=125.0,
            folga_ab=1.0)


def _caixa(p):
    xs = [c[0] for c in p]
    ys = [c[1] for c in p]
    return min(xs), min(ys), max(xs), max(ys)


def _perto(c, z, m=4.0):
    return c[0] < z[2] + m and c[2] > z[0] - m and c[1] < z[3] + m and c[3] > z[1] - m


def paredes_servico(img, s=1.0, o=(0.0, 0.0), q=SERV, zonas=None):
    H, W = img.shape[:2]
    f = q["folga_ab"]
    for z in (zonas if zonas is not None else q["zonas"]):
        jan, reg = SC._reg(img, s, o, z, folga=int(np.ceil(3 * s)))
        if jan[2] - jan[0] < 2 or jan[3] - jan[1] < 2:
            continue
        ps = [[tuple(c) for c in p] for p in PS["paredes"] if _perto(_caixa(p), z)]
        if not ps:
            continue
        M = V.cob(ps, jan, s, o)
        Z = V.cob([V.ret(*z)], jan, s, o)
        abre = [V.ret(a - f, b - f, c + f, e + f) for a, b, c, e in PS["aberturas"] if _perto((a, b, c, e), z)]
        abre += [V.ret(*r) for r in q["fora"] if _perto(r, z)]
        excl = (V.cob(abre, jan, s, o) > 0) if abre else np.zeros(M.shape, bool)
        u8 = np.clip(reg, 0, 255).astype(np.uint8)
        S_ = cv2.cvtColor(u8, cv2.COLOR_BGR2HSV)[..., 1].astype(np.float32)
        L = reg.mean(2)
        # a faixa por fora das faces (a partir dos px de parede cheia) e a perpendicular (o gradiente da distância)
        cheia = M > 0.98
        dist = cv2.distanceTransform((~cheia).astype(np.uint8), cv2.DIST_L2, 5)
        d = dist / s
        gy, gx = np.gradient(cv2.GaussianBlur(dist, (0, 0), 1.0))
        n = np.hypot(gx, gy) + 1e-6
        t = (q["faixa"] + q["alem"] - d) * s
        Xi = np.arange(jan[0], jan[2])[None, :] + gx / n * t
        Yi = np.arange(jan[1], jan[3])[:, None] + gy / n * t
        Xi = np.clip(np.round(Xi).astype(int), 0, W - 1)
        Yi = np.clip(np.round(Yi).astype(int), 0, H - 1)
        # o piso de além, suavizado (sem o veio de outra linha repetido ao longo da face)
        jb = (max(jan[0] - int(6 * s), 0), max(jan[1] - int(6 * s), 0), min(jan[2] + int(6 * s), W),
              min(jan[3] + int(6 * s), H))
        suave = cv2.GaussianBlur(img[jb[1]:jb[3], jb[0]:jb[2]].astype(np.float32), (0, 0), max(0.8, 1.0 * s))
        fonte = suave[np.clip(Yi - jb[1], 0, jb[3] - jb[1] - 1), np.clip(Xi - jb[0], 0, jb[2] - jb[0] - 1)]
        Lf = fonte.mean(2)
        Sf = cv2.cvtColor(np.clip(fonte, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV)[..., 1].astype(np.float32)
        piso = (Sf >= q["s_max"]) | (Lf > 150)
        livre = (Z > 0.5) & ~excl
        # o px da face (parede em parte): o fundo dele é o piso de logo além, e a parede entra pela cobertura
        parcial = (M > 0.02) & ~cheia & livre & piso
        # na faixa por fora da face, o que destoa do piso de além (as linhas pretas, os tracinhos claros e escuros, o
        # resto de parede com o ruído de cor do JPEG) vira esse piso; a madeira clara (as folhas das portas) fica
        madeira = (S_ >= q["s_madeira"]) & (L > q["l_madeira"])
        faixa = (M <= 0.02) & (d <= q["faixa"]) & livre & piso & ~madeira & (np.abs(L - Lf) > q["dif"])
        a = (parcial | faixa).astype(np.float32)[..., None]
        reg = reg * (1 - a) + fonte * a
        # as paredes do PDF no grafite chapado, só dentro da zona e não sobre o que é claro e neutro no render (as
        # soleiras, a cabine do elevador, os pisos cinza-claros): ali a face fica a do render
        claro = ((S_ < q["s_max"]) & (L > 92)).astype(np.uint8)
        k = max(3, int(round(2.5 * s)) | 1)
        claro = cv2.morphologyEx(claro, cv2.MORPH_OPEN, np.ones((k, k), np.uint8)) > 0     # só as áreas, não os fios
        a2 = (M * Z * ~claro)[..., None]
        reg = reg * (1 - a2) + np.float32(PAREDE) * a2
        img = SC._por(img, jan, reg)
    return img


# um item por cômodo (cada um com o registro local dele nos 12K)
def paredes_gas_descoberta(img, s=1.0, o=(0.0, 0.0)):
    return paredes_servico(img, s, o, zonas=[SERV["zonas"][0]])


def paredes_dce(img, s=1.0, o=(0.0, 0.0)):
    return paredes_servico(img, s, o, zonas=[SERV["zonas"][1]])


def paredes_elevador(img, s=1.0, o=(0.0, 0.0)):
    return paredes_servico(img, s, o, zonas=[SERV["zonas"][2]])


def paredes_despensa(img, s=1.0, o=(0.0, 0.0)):
    return paredes_servico(img, s, o, zonas=[SERV["zonas"][3]])


def paredes_cpd(img, s=1.0, o=(0.0, 0.0)):
    return paredes_servico(img, s, o, zonas=[SERV["zonas"][4]])


# ----------------------------------------------------------------------------------------------------------------------
PASTA = "POE642_CasaA/biblioteca-objetos/02-terreo/sala-de-estar/adornos/"
UM = 59.7059                     # unidades (px da final) por metro na Casa E
# (peça, largura x profundidade em m, centro x, centro y, giro em graus)
ADORNOS = {
    "adornos_mesa_redonda": [("livros-art-d.png", (0.305, 0.305), 2003.5, 1424.0, -14.0),
                             ("vaso-flores-secas-a.png", (0.278, 0.367), 2020.0, 1408.5, 0.0)],
    "adornos_tapete_azul": [("tigela-clara-d.png", (0.272, 0.276), 1747.0, 1366.0, 0.0),
                            ("livros-bege-a.png", (0.291, 0.357), 1759.0, 1396.0, 12.0),
                            ("no-ceramica-d.png", (0.163, 0.179), 1672.0, 1318.0, -20.0)],
    "adornos_varanda": [("livros-art-d.png", (0.305, 0.305), 1404.0, 1383.0, 8.0),
                        ("vaso-ramo-verde-d.png", (0.438, 0.387), 1444.0, 1378.0, 0.0),
                        ("tigela-clara-d.png", (0.272, 0.276), 1549.8, 1267.8, 0.0)],
    "adornos_hall": [("vaso-ramo-verde-d.png", (0.438, 0.387), 2303.0, 1343.0, 0.0),
                     ("livros-bege-a.png", (0.291, 0.357), 2362.0, 1343.5, 90.0),
                     ("no-ceramica-d.png", (0.163, 0.179), 2396.0, 1344.0, 15.0)],
}


def _adornos(img, s, o, lista):
    for rel, (lm, pm), cx, cy, giro in lista:
        P = TB._png(PASTA + rel)
        img = TB._pousa(img, P, cx, cy, lm * UM, pm * UM, giro, s, o, sombra="baixa")
    return np.clip(img, 0, 255)


def adornos_mesa_redonda(img, s=1.0, o=(0.0, 0.0)):
    return _adornos(img, s, o, ADORNOS["adornos_mesa_redonda"])


def adornos_tapete_azul(img, s=1.0, o=(0.0, 0.0)):
    return _adornos(img, s, o, ADORNOS["adornos_tapete_azul"])


def adornos_varanda(img, s=1.0, o=(0.0, 0.0)):
    return _adornos(img, s, o, ADORNOS["adornos_varanda"])


def adornos_hall(img, s=1.0, o=(0.0, 0.0)):
    return _adornos(img, s, o, ADORNOS["adornos_hall"])


# ----------------------------------------------------------------------------------------------------------------------
ITENS = {"paredes_gas_descoberta": (1930.0, 395.0, 2240.0, 570.0),
         "paredes_dce": (2190.0, 455.0, 2510.0, 685.0),
         "paredes_elevador": (1930.0, 680.0, 2100.0, 850.0),
         "paredes_despensa": (2190.0, 680.0, 2410.0, 855.0),
         "paredes_cpd": (2360.0, 680.0, 2510.0, 855.0),
         "adornos_mesa_redonda": (1930.0, 1340.0, 2100.0, 1490.0),
         "adornos_tapete_azul": (1620.0, 1270.0, 1820.0, 1450.0),
         "adornos_varanda": (1330.0, 1220.0, 1600.0, 1440.0),
         "adornos_hall": (2240.0, 1300.0, 2450.0, 1390.0)}
ORDEM = ["paredes_gas_descoberta", "paredes_dce", "paredes_elevador", "paredes_despensa", "paredes_cpd",
         "adornos_mesa_redonda", "adornos_tapete_azul", "adornos_varanda", "adornos_hall"]


def item(img, nome, s=1.0, origem=(0.0, 0.0)):
    return np.clip(np.round(globals()[nome](img, s, origem)), 0, 255).astype(np.uint8)


def main(so=None):
    c, pav = PLANTA.split("_")
    nomes = [n for n in ORDEM if not so or n in so]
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
