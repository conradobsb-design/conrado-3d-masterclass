"""Casa E 1º Pavimento, 02/12 (4): o Bege Bahia do Térreo nas varandas, as portas mais escuras e a mesinha da varanda
em nogueira com o livro (`um_pav_casae_0212c` antes).

Usuário, 02/12:
1. "aplique o bege bahia do terreo nas varandas": as 3 varandas recebem a própria pedra do Térreo da E: o deck de
   baixo do Térreo (`FONTE`, limpo: sem móveis, rótulos nem pilares), em blocos da largura da varanda e 131 unidades de
   altura, escolhidos ao acaso nele (com espelhamentos), emendados com 24 unidades de mescla e no tom médio dele; na
   final, da final do Térreo; no 12K, do 12K do Térreo da mesma opção (a mesma escala). Perto dos vasos e dos móveis a
   sombra de antes fica (a luz larga do Bege de antes, até 0,25 m deles). Na borda dos vasos (no 12K a máscara vem da
   final, em degraus) o px colado ao vaso leva só a diferença (o fio de contorno fica) e o resto troca inteiro: sem o
   halo serrilhado do Bege de antes.
2. "deixe o tom das portas um pouco mais escuro, para diferenciar do piso": as 10 folhas de madeira das portas (as de
   giro das suítes e dos banhos e a do vaso do banho master; a passagem para o closet master só tem a soleira) a 76% (a
   madeira clara BGR 134, 166, 202 do padrão da D vai a cerca de 102, 126, 154; o vinílico é 108, 143, 185).
3. "tom nogueira e corrija para que o livro fique visivel" (a mesinha redonda do canto da varanda grande, com uma
   sobra cinza listrada por cima): o lugar dela vira Bege (com o resto), e a peça da biblioteca
   (`varanda-principal/mesa-lateral-externa`) volta na nogueira da mesa do jantar do Térreo (BGR 50, 76, 112), com o
   livro de linho sálvia inteiro por cima (`livro-linho-salvia`, a mesma pose). A poltrona ao lado (a moldura creme
   tem a cor do piso e estava em degraus no 12K) volta nítida, a mesma peça e pose (`poltrona-externa-b`), com o vaso
   por cima da ponta dela como antes.
Os rótulos VARANDA voltam por cima (final e 12K A na Inter, 12K B na Kalam).

  python3 um_pav_casae_0212d.py          # final, prancha e 12K A e B
"""
import contextlib
import io
import json
import os
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage

Image.MAX_IMAGE_PIXELS = None
sys.path.insert(0, str(Path(__file__).resolve().parent))
import esquadrias_pretas_1911 as EP              # noqa: E402
import subsolo_casad_3011 as SC                  # noqa: E402
import um_pav_casae_0212b as B2                  # noqa: E402
import um_pav_casae_0212c as C                   # noqa: E402
import vetor_2511 as V                           # noqa: E402

DZT = json.loads((EP.PROJ / "POE642_Book/checklist/dados/doze_k.json").read_text())["E_Terreo"]
TERREO = EP.PROJ / "POE642_CasaE/renders/POE642_CasaE_PH_Terreo_v1_final.png"
TERREO_12K = EP.PROJ / "POE642_CasaE/entrega/POE642_CasaE_PH_Terreo_12K_opcao_{}.jpg"

# ----------------------------------------------------------------------------------------------------------------------
# 1. O Bege do Térreo
BEGE = dict(fonte=(1115.0, 1505.0, 1520.0, 1636.0),      # o deck de baixo do Térreo (px da final do Térreo)
            bloco_h=131.0, mescla=24.0, semente=21204, perto_m=0.25, sombra_m=0.05, anel=3.0,
            d_bege=0.003, d_obj=0.020, liso_m=0.02,             # o Bege velho na borda dos vasos e dos móveis
            varandas=C.BEGE["varandas"], rotulos=[r for r, _ in C.BEGE["rotulos"]],
            mesa=(1217.0, 1437.0, 21.5))                  # o lugar da mesinha (centro e raio, com folga): vira Bege


def _fonte(op):
    """A pedra do Térreo (BGR float) e a escala dela (px por unidade da final)."""
    x0, y0, x1, y1 = BEGE["fonte"]
    if op is None:
        im = cv2.imread(str(TERREO))
        return im[int(y0):int(y1), int(x0):int(x1)].astype(np.float32), 1.0
    pil = Image.open(str(TERREO_12K).format(op))
    s, a0, b0 = DZT["s"], DZT["x0"], DZT["y0"]
    X0, Y0, X1, Y1 = [int(round((v - o) * s)) for v, o in ((x0, a0), (y0, b0), (x1, a0), (y1, b0))]
    t = np.asarray(pil.crop((X0, Y0, X1, Y1)).convert("RGB"))[..., ::-1].astype(np.float32)
    return np.ascontiguousarray(t), s


def textura(F, h, w, k, q=BEGE, semente=0):
    """O Bege de h x w px (k px por unidade), em blocos da fonte F: cada bloco da largura toda, com a altura
    `bloco_h`, num lugar ao acaso da fonte e espelhado ao acaso, no tom médio dela, emendado com `mescla` de rampa."""
    rng = np.random.default_rng(q["semente"] + semente)
    Hf, Wf = F.shape[:2]
    bh = min(int(round(q["bloco_h"] * k)), Hf)
    ov = int(round(q["mescla"] * k))
    media = F.reshape(-1, 3).mean(axis=0)
    T = np.zeros((h, w, 3), np.float32)
    P = np.zeros((h, w), np.float32)
    y = 0
    while y < h:
        hh = min(bh, h - y + ov) if y + bh > h else bh
        bw = min(w, Wf)
        x0 = int(rng.integers(0, Wf - bw + 1))
        y0 = int(rng.integers(0, Hf - hh + 1))
        B = F[y0:y0 + hh, x0:x0 + bw].copy()
        if rng.random() < 0.5:
            B = B[::-1]
        if rng.random() < 0.5:
            B = B[:, ::-1]
        B *= (media / np.maximum(B.reshape(-1, 3).mean(axis=0), 1.0))[None, None]
        if bw < w:                                   # mais largo que a fonte: o bloco espelhado ao lado
            B = np.concatenate([B, B[:, ::-1]] * ((w // bw) + 1), axis=1)[:, :w]
        rampa = np.ones(hh, np.float32)
        if y > 0:
            r = min(ov, hh)
            rampa[:r] = np.linspace(0, 1, r + 2)[1:-1]
        yy1 = min(y + hh, h)
        wgt = rampa[:yy1 - y, None]
        T[y:yy1] = T[y:yy1] * (1 - wgt[..., None]) + B[:yy1 - y] * wgt[..., None]
        P[y:yy1] = 1
        y += bh - ov
    return T


# a poltrona do canto (a mesma peça e pose de `pedidos_1pav_casae_1811.VARANDA_CANTO`: a frente para (-1, -1), 135 graus
# aqui) e o vaso de concreto ao lado dela, que fica por cima da ponta da poltrona (centro e raio)
POLTRONA = dict(rel="varanda-principal/poltrona-externa-b", c=(1275.0, 1492.0), d=48.0, ang=135.0, folga=3.0)
VASO_CANTO = (1218.0, 1490.0, 30.0)


def _alfa(P, cx, cy, L, D, ang, jan, s, o, ss=2):
    """O alfa da peça P pousada como em `um_pav_casae_0212b._pousar`, nas coordenadas da janela `jan`."""
    Wt, Ht = max(2, int(round(L * s * ss))), max(2, int(round(D * s * ss)))
    a0 = (cv2.erode(P[..., 3], np.ones((3, 3), np.uint8)) / 255.0).astype(np.float32)
    At = cv2.resize(a0, (Wt, Ht), interpolation=cv2.INTER_AREA)
    X0, Y0, X1, Y1 = jan
    c, sn = np.cos(np.radians(ang)), np.sin(np.radians(ang))
    xc, yc = (cx - o[0]) * s - X0, (cy - o[1]) * s - Y0
    A = np.float64([[c, -sn], [sn, c]]) / ss
    t = np.float64([xc, yc]) - A @ np.float64([Wt / 2.0, Ht / 2.0]) - 0.5 + A @ np.float64([0.5, 0.5])
    Mw = np.hstack([A, t[:, None]]).astype(np.float32)
    return np.clip(cv2.warpAffine(At, Mw, (X1 - X0, Y1 - Y0), flags=cv2.INTER_LINEAR,
                                  borderMode=cv2.BORDER_CONSTANT, borderValue=0), 0, 1)


def _disco(jan, s, o, cx, cy, r):
    X0, Y0, X1, Y1 = jan
    yy, xx = np.mgrid[Y0:Y1, X0:X1]
    u, v = (xx + 0.5) / s + o[0] - 0.5 - cx, (yy + 0.5) / s + o[1] - 0.5 - cy
    return np.clip((r - np.sqrt(u * u + v * v)) * s + 0.5, 0, 1).astype(np.float32)


def bege(img, F, kf, s=1.0, o=(0.0, 0.0), q=BEGE):
    """As 3 varandas no Bege do Térreo (F, a fonte, kf px por unidade); a sombra perto dos vasos e móveis fica."""
    k = B2.PX_M * s
    cx, cy, rr = q["mesa"]
    for i, r in enumerate(q["varandas"]):
        jan, reg = SC._reg(img, s, o, r, folga=4)
        X0, Y0, X1, Y1 = jan
        M = np.maximum(B2._mascara_bege(jan, s, o), V.cob([V.ret(*rr) for rr in q["rotulos"]], jan, s, o))
        # o lugar da mesinha (a mesa volta por cima)
        yy, xx = np.mgrid[Y0:Y1, X0:X1]
        u, v = (xx + 0.5) / s + o[0] - 0.5 - cx, (yy + 0.5) / s + o[1] - 0.5 - cy
        mesa = np.clip((rr - np.sqrt(u * u + v * v)) * s + 0.5, 0, 1).astype(np.float32)
        M = np.maximum(M, mesa)
        rot = V.cob([V.ret(*rr) for rr in q["rotulos"]], jan, s, o)
        # o lugar da poltrona do canto (o alfa dela com folga, fora o vaso): vira Bege, e ela volta por cima
        pq = POLTRONA
        al = _alfa(B2._ler(pq["rel"]), *pq["c"], pq["d"], pq["d"], pq["ang"], jan, s, o)
        zona = np.zeros(M.shape, np.float32)
        if al.max() > 0:
            n = 2 * int(round(pq["folga"] * s)) + 1
            zona = cv2.GaussianBlur(cv2.dilate((al > 0.02).astype(np.uint8), np.ones((n, n), np.uint8)).astype(
                np.float32), (0, 0), 0.5 * s) * (1 - _disco(jan, s, o, *VASO_CANTO))
        M = np.maximum(M, zona)
        Mb = M > 0.5
        # os vasos e os móveis da varanda (os buracos da máscara); no 12K a máscara tem a resolução da final, em
        # degraus, e a borda deles fica no máximo a 1 unidade de um lado ou do outro dela
        buracos = ndimage.binary_fill_holes(Mb) & ~Mb
        dist = ndimage.distance_transform_edt(~buracos) if buracos.any() else np.full(Mb.shape, 1e9)
        dentro = ndimage.distance_transform_edt(buracos) if buracos.any() else np.zeros(Mb.shape)
        # o quanto cada px é Bege velho (o mesmo matiz, também na sombra): o cinza do aro, o assento, a planta, a terra
        # e as madeiras não
        Me0 = cv2.erode((M > 0.99).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        cb = np.median(reg[Me0], axis=0) if Me0.any() else reg.reshape(-1, 3).mean(axis=0)
        nb = cb / cb.sum()
        dn = np.abs(reg / np.maximum(reg.sum(axis=2, keepdims=True), 1.0) - nb[None, None]).max(axis=2)
        lum = reg.mean(axis=2)
        rl = lum / max(float(cb.mean()), 1.0)
        a = (np.clip((q["d_obj"] - dn) / (q["d_obj"] - q["d_bege"]), 0, 1) * np.clip((rl - 0.40) / 0.15, 0, 1)
             * np.clip((1.25 - rl) / 0.10, 0, 1)).astype(np.float32)
        # a faixa da borda dos buracos (até `anel` unidades fora e 3 dentro): lá a pedra nova entra pela diferença
        # (px + a x (novo - Bege velho liso)), que guarda a borda suave do vaso e da poltrona; fora dela, troca inteira
        an = q["anel"] * s
        Wb = np.clip((an - dist) / (0.5 * an), 0, 1) * np.clip((3.0 * s - dentro) / max(s, 1.0), 0, 1)
        Wb = (Wb * (1 - np.maximum(np.maximum(mesa, rot), zona))).astype(np.float32)
        wB = ((a > 0.95) & (Mb | (Wb > 0)) & (zona < 0.05)).astype(np.float32)
        # a sombra de antes perto dos vasos e dos móveis
        sg = q["sombra_m"] * k
        low = cv2.GaussianBlur(lum * wB, (0, 0), sg) / np.maximum(cv2.GaussianBlur(wB, (0, 0), sg), 1e-4)
        med = float(np.median(lum[Me0])) if Me0.any() else 1.0
        perto = np.clip(1 - dist / (q["perto_m"] * k), 0, 1)
        sombra = 1 + (np.clip(low / max(med, 1.0), 0.5, 1.1) - 1) * perto
        T = textura(F, Y1 - Y0, X1 - X0, s, q, i)        # a fonte na mesma escala (o 12K do Térreo: 3,6248)
        novo = T * sombra[..., None]
        sb = max(q["liso_m"] * k, 0.8)
        den = cv2.GaussianBlur(wB, (0, 0), sb)[..., None]
        velho = cv2.GaussianBlur(reg * wB[..., None], (0, 0), sb) / np.maximum(den, 1e-4)
        velho = np.where(den > 0.05, velho, reg)
        # colado ao vaso ou ao móvel (até 0,55 unidade, o fio de contorno e a borda suave) o px leva só a diferença
        # (o fio fica); mais longe o Bege troca inteiro, também na sombra (o degrau da sombra antiga não fica)
        obj = cv2.GaussianBlur(a, (0, 0), 1.0) < 0.5
        dob = ndimage.distance_transform_edt(~obj) if obj.any() else np.full(obj.shape, 1e9)
        fica = np.clip((1.1 * s - dob) / (0.55 * s), 0, 1)[..., None]
        velho = velho * fica + reg * (1 - fica)
        troca = reg * (1 - M[..., None]) + novo * M[..., None]
        borda = reg + a[..., None] * (novo - velho)
        reg = borda * Wb[..., None] + troca * (1 - Wb[..., None])
        img = SC._por(img, jan, reg)
    return img


# ----------------------------------------------------------------------------------------------------------------------
# 3. A mesinha em nogueira e o livro por cima
MESA = dict(c=(1217.0, 1437.0), d=36.0)
LIVRO = dict(c=(1213.8, 1434.5), tam=(13.7, 17.9), ang=-16.0)      # 16 graus anti-horário (`pedidos_1pav_casae_1811`)
SOMBRA_LIVRO = [dict(dx=-0.008, dy=0.008, sig=0.008, forca=0.30)]


def mesa(img, s=1.0, o=(0.0, 0.0)):
    import mobiliario_terreo_casae_1611 as MBE
    P = MBE.tingir_madeira(B2._ler("varanda-principal/mesa-lateral-externa"), C.NOGUEIRA)
    img = B2._pousar(img, s, o, P, *MESA["c"], MESA["d"], MESA["d"], 0.0)
    L = B2._ler("varanda-principal/livro-linho-salvia")
    return B2._pousar(img, s, o, L, *LIVRO["c"], *LIVRO["tam"], LIVRO["ang"], sombra=SOMBRA_LIVRO)


def poltrona(img, s=1.0, o=(0.0, 0.0)):
    """A poltrona do canto de novo, nítida, sobre o Bege novo (a sombra dos móveis por baixo), e o vaso de antes por
    cima da ponta dela."""
    cx, cy, r = VASO_CANTO
    jan, antes = SC._reg(img, s, o, (cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2), folga=2)
    pq = POLTRONA
    img = B2._pousar(img, s, o, B2._ler(pq["rel"]), *pq["c"], pq["d"], pq["d"], pq["ang"])
    jan2, reg = SC._reg(img, s, o, (cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2), folga=2)
    d = _disco(jan, s, o, cx, cy, r)[..., None]
    return SC._por(img, jan, reg * (1 - d) + antes * d)


# ----------------------------------------------------------------------------------------------------------------------
# 2. As portas mais escuras
PORTAS_FATOR = 0.76


def folhas():
    import portas_casae_1711 as PO
    img = cv2.imread(str(PO.FINAIS["1Pavimento"]))
    with contextlib.redirect_stdout(io.StringIO()):
        res = PO.portas("1Pavimento", img)
    rs = [tuple(float(v) for v in p["folha"]) for p in res.values()]
    return rs


def portas(img, rs, s=1.0, o=(0.0, 0.0), f=PORTAS_FATOR):
    for r in rs:
        jan, reg = SC._reg(img, s, o, r, folga=2)
        a = V.cob([V.ret(*r)], jan, s, o)
        img = SC._por(img, jan, reg * (1 - (1 - f) * a[..., None]))
    return img


# ----------------------------------------------------------------------------------------------------------------------
# os rótulos VARANDA por cima
def _varandas(r):
    return r[0].startswith("VARANDA")


def rotulos_final(img):
    import pedidos_terreo_casae_1611 as PE
    out = img.astype(np.float32)
    lum = cv2.GaussianBlur(out.mean(axis=2), (0, 0), 3)
    for r in C.rotulos_piso():
        if _varandas(r):
            a = PE.alfa_rotulo(r, img.shape[:2])[..., None]
            out = out * (1 - a) + np.float32(PE.cor_rotulo(r, img, lum)) * a
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


def rotulos_12k(im, op):
    if op == "A":
        import pedidos_terreo_casae_1611 as PE
        import revisao_terreo_casac_1411 as R14
        for r in C.rotulos_piso():
            if _varandas(r):
                R14.desenhar_linhas(im, PE.linhas_rotulo(r), PE.ESCURO, C.S12, *C.O12)
        return im
    guarda = C.FICAM
    nomes = {b["nome"] for b in json.loads((EP.PROJ / "POE642_CasaE/renders/POE642_CasaE_PH_1Pavimento_rotulos_kalam"
                                                     ".json").read_text())}
    C.FICAM = {n for n in nomes if not n.startswith("VARANDA")}
    try:
        return C.rotulos_12k_kalam(im)
    finally:
        C.FICAM = guarda


# ----------------------------------------------------------------------------------------------------------------------
def main():
    rs = folhas()
    print(f"[0212d] {len(rs)} folhas de porta")
    fin = cv2.imread(str(C.FINAL))
    F, kf = _fonte(None)
    fin = bege(fin, F, kf)
    fin = mesa(fin)
    fin = poltrona(fin)
    fin = portas(fin, rs)
    fin = rotulos_final(fin)
    cv2.imwrite(str(C.FINAL), fin)
    pf = EP.PROJ / "POE642_CasaE/entrega/POE642_CasaE_PH_1Pavimento_entrega.png"
    pr = cv2.imread(str(pf))
    pr[:2160] = fin
    cv2.imwrite(str(pf), pr)
    print("   final e prancha")
    for op in os.environ.get("OPCOES", "AB"):
        rel = EP.PROJ / f"POE642_CasaE/entrega/POE642_CasaE_PH_1Pavimento_12K_opcao_{op}.jpg"
        pil = Image.open(rel)
        dpi = pil.info.get("dpi", (743, 743))
        im = cv2.cvtColor(np.array(pil.convert("RGB")), cv2.COLOR_RGB2BGR)
        del pil
        F, kf = _fonte(op)
        im = bege(im, F, kf, C.S12, C.O12)
        im = mesa(im, C.S12, C.O12)
        im = poltrona(im, C.S12, C.O12)
        im = portas(im, rs, C.S12, C.O12)
        im = rotulos_12k(im, op)
        Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).save(rel, quality=95, subsampling=0, dpi=dpi)
        print(f"   12K {op}")
        del im


if __name__ == "__main__":
    main()
