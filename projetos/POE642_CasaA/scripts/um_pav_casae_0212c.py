"""Casa E 1º Pavimento, 02/12 (3): o piso todo no vinílico, os criados em nogueira, o Bege sem as manchas cinzas, os
rótulos sem preenchimento e os chuveiros de teto do banho master (`um_pav_casae_0212b` antes).

Usuário, 02/12:
1. "há uma mistura de pisos aqui. nas suítes você trouxe o piso de madeira, em vez do vinílico. corrija tudo para o
   vinílico": as suítes (master e 1 a 4) e os closets 1 a 4 tinham réguas finas, escuras e contrastadas, com cara de
   madeira; a circulação, a copinha e a sala íntima, o vinílico da foto (`vinilico_foto`, réguas de 12 cm). O piso todo
   do vinílico da base é refeito num desenho só, contínuo pelos vãos das portas (`vinilico_foto.trocar` com o desenho
   pronto): as réguas da foto geradas uma vez na escala do 12K, no quadro da final, e reduzidas para a final; a luz e a
   sombra dos móveis, as da final (o fator de luz do `trocar`), as mesmas no 12K.
2. "os criados mudo em tom nogueira para diferenciar do piso vinilico" e "ao corrigir o piso para o vinílico, mantenha o
   contorno das mesas redondas da suite master perfeitas": os 10 criados (os 2 redondos da master e os 8 quadrados das
   suítes 1 a 4) saem com o piso (o piso novo passa por baixo deles) e voltam por cima, as peças da biblioteca da E
   (`criado-redondo`, `criado-lateral-e`) tingidas na nogueira da mesa do jantar do Térreo (BGR 50, 76, 112), com a
   sombra de móvel: o contorno é o da peça, nítido.
3. "remova as manchas cinzas do piso bege bahia": nas 3 varandas, a cor larga do Bege (as nuvens) vira um tom só (a
   mediana das 3 varandas) e a luz larga fica a 30% (nuvens suaves, quentes), o grão fino da pedra fica; perto dos vasos
   e dos móveis, a luz larga (as sombras) fica inteira.
4. "nada de preenchimento nos rótulos" / "o piso embaixo dos rótulos deve estar perfeito": os rótulos dos ambientes de
   vinílico e de Bege (e a descrição da escada) saem com o piso de baixo e voltam escritos sobre o piso novo: na final
   e no 12K A na Inter (`pedidos_terreo_casae_1611.linhas_rotulo`, no 12K na escala dele), no 12K B na Kalam
   (`rotulos_kalam_casac.desenhar`, as linhas de `POE642_CasaE_PH_1Pavimento_rotulos_kalam.json`). Os rótulos dos
   banhos e do elevador (sobre o mármore e o aço, limpos) ficam como estão.
5. "no banho master os chuveiros são de teto, sem hastes" (com o PDF): as 2 hastes e as tampinhas nas quinas saem; o
   mármore é o das linhas de baixo e a quina da parede, a do PDF; ficam os 2 crivos quadrados.

  python3 um_pav_casae_0212c.py          # final, prancha e 12K A e B
"""
import contextlib
import copy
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
import vinilico_foto as VF                       # noqa: E402
import um_pav_casaa_1111 as U                    # noqa: E402
import um_pav_casae_0212b as B2                  # noqa: E402
import subsolo_casad_3011 as SC                  # noqa: E402

PLANTA = "E_1Pavimento"
AQUI = Path(__file__).resolve().parent
DZ = json.loads((EP.PROJ / "POE642_Book/checklist/dados/doze_k.json").read_text())[PLANTA]
FINAL = EP.PROJ / EP.PLANTAS[PLANTA][0]
CORES = [(79, 120, 168)]
# o registro da final no 12K (A e B): px do 12K = (px da final - (x0, y0)) s + (DX, DY); o DX medido em 20 janelas da
# planta (`DD._registro`), +1,0 a +1,75 px do 12K, a mediana +1,45; o DY, -0,5 a +0,6, a mediana 0
S12, X0_12, Y0_12 = DZ["s"], DZ["x0"], DZ["y0"]
DX12, DY12 = 1.45, 0.0

# ----------------------------------------------------------------------------------------------------------------------
# 1. O vinílico
VIN = dict(caixa=(1400, 555, 2490, 1558),        # o quadro do desenho (px da final): o vinílico da base, com folga
           semente=21203,
           sigma_g=4.0,                           # o tom do piso velho para o novo (no 12K, a faixa junto aos móveis)
           faixa_px=1,                            # px da final: a borda do piso que no 12K fica com o px dele, no tom novo
           tom_px=8)                              # px da final: até onde, fora do piso trocado, o px com cara de piso velho
#                                                   (o contorno do PDF maior que o móvel desenhado) vai para o tom novo


def _qv():
    return dict(copy.deepcopy(U.PISOS_1111E["vinilico"]), regua_foto_m=VF.VINILICO_FOTO["regua_m"])


def reguas(h, w, px_m, rng, qv):
    """As réguas da foto (`um_pav_casaa_1111._reguas_amostra`) direto na escala dada (sem o 4x: no 12K a régua da foto,
    20,8 px, já tem a largura da régua de 12 cm, 26 px)."""
    qa = qv["amostra"]
    pecas = U._pecas_amostra(qa)
    larg = qv.get("regua_foto_m", qv["regua_m"]) * px_m
    D = np.zeros((h, w, 3), np.float32)
    ult = []
    y = -rng.uniform(0, larg)
    while y < h:
        b0, b1 = int(round(y)), int(round(y + larg))
        hh = b1 - b0
        x = -rng.uniform(0, 1.2 * px_m)
        while x < w:
            i = int(rng.integers(len(pecas)))
            while i in ult:
                i = int(rng.integers(len(pecas)))
            ult = (ult + [i])[-qa["sem_repetir"]:]
            P = pecas[i]
            if rng.random() < 0.5:
                P = P[::-1, ::-1]
            comp = int(round(P.shape[0] * hh / P.shape[1]))
            pedaco = cv2.resize(np.ascontiguousarray(P.transpose(1, 0, 2)), (comp, hh), interpolation=cv2.INTER_CUBIC)
            a0 = int(round(x))
            c0, c1 = max(a0, 0), min(a0 + comp, w)
            r0, r1 = max(b0, 0), min(b1, h)
            if c1 > c0 and r1 > r0:
                D[r0:r1, c0:c1] = pedaco[r0 - b0:r1 - b0, c0 - a0:c1 - a0]
            x = a0 + comp
        y += larg
    return D


class Desenho:
    """O vinílico num quadro só: no 12K (T12, px do 12K a partir de (U0, V0)) e reduzido para a final (Tf, px da final a
    partir da caixa)."""

    def __init__(self, px_m, q=VIN):
        x0, y0, x1, y1 = q["caixa"]
        self.caixa = q["caixa"]
        self.U0 = int(np.floor((x0 - X0_12) * S12 + DX12))
        self.V0 = int(np.floor((y0 - Y0_12) * S12 + DY12))
        U1 = int(np.ceil((x1 - X0_12) * S12 + DX12)) + 2
        V1 = int(np.ceil((y1 - Y0_12) * S12 + DY12)) + 2
        rng = np.random.default_rng(q["semente"])
        self.T12 = reguas(V1 - self.V0, U1 - self.U0, px_m * S12, rng, _qv())
        # a final: o centro do px (x, y) da final cai em ((x + 0,5 - X0) s + DX - 0,5 - U0) no T12; a média da área
        fu = (x0 + 0.5 - X0_12) * S12 + DX12 - 0.5 - self.U0
        fv = (y0 + 0.5 - Y0_12) * S12 + DY12 - 0.5 - self.V0
        bl = cv2.GaussianBlur(self.T12, (0, 0), 0.42 * S12)
        M = np.float32([[S12, 0, fu], [0, S12, fv]])
        self.Tf = cv2.warpAffine(bl, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
                                 borderMode=cv2.BORDER_REFLECT)

    def final(self, x, y, w, h, deitado=True):
        x0, y0 = self.caixa[:2]
        T = np.zeros((h, w, 3), np.float32)
        a0, b0 = x - x0, y - y0
        ca, cb = max(a0, 0), max(b0, 0)
        cc, cd = min(a0 + w, self.Tf.shape[1]), min(b0 + h, self.Tf.shape[0])
        T[cb - b0:cd - b0, ca - a0:cc - a0] = self.Tf[cb:cd, ca:cc]
        return T

    def doze(self, X0, Y0, w, h):
        """O trecho do 12K a partir do px (X0, Y0)."""
        T = np.zeros((h, w, 3), np.float32)
        a0, b0 = X0 - self.U0, Y0 - self.V0
        ca, cb = max(a0, 0), max(b0, 0)
        cc, cd = min(a0 + w, self.T12.shape[1]), min(b0 + h, self.T12.shape[0])
        if cc > ca and cd > cb:
            T[cb - b0:cd - b0, ca - a0:cc - a0] = self.T12[cb:cd, ca:cc]
        return T


# ----------------------------------------------------------------------------------------------------------------------
# 2. Os criados (as caixas de `pedidos_1pav_casae_1811.SUITES` e os redondos de `um_pav_casae_0212b.CRIADOS`)
NOGUEIRA = (50.0, 76.0, 112.0)                   # BGR: a nogueira da mesa do jantar do Térreo (`mobiliario_terreo_casae`)
CRIADOS = [  # (peça, centro x, centro y, lado x, lado y, ângulo)
    ("suite-master/criado-redondo", 1482.6, 586.0, 35.0, 35.0, 0.0),
    ("suite-master/criado-redondo", 1650.0, 586.0, 35.0, 35.0, 0.0),
    *[("suite-1/criado-lateral-e", (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, ang)
      for (x0, y0, x1, y1), ang in [((2319, 683, 2349, 713), 0.0), ((2438, 683, 2467, 713), 0.0),
                                    ((2319, 1050, 2349, 1080), 0.0), ((2438, 1050, 2467, 1080), 0.0),
                                    ((1433, 892, 1463, 922), 0.0), ((1552, 892, 1582, 922), 0.0),
                                    ((1437, 1501, 1466, 1531), 180.0), ((1555, 1501, 1585, 1531), 180.0)]]]
CRIADO_FOLGA = 4.5                               # px da final: o lugar do criado velho (com o contorno e a borda da sombra)
#                                                  vira piso; só os px coloridos (madeira e piso: fora a cama, o tapete, a parede)


def lugar_criados(forma, folga=CRIADO_FOLGA):
    m = np.zeros(forma, np.uint8)
    for nome, cx, cy, lx, ly, _ in CRIADOS:
        if "redondo" in nome:
            cv2.circle(m, (int(round(cx * 8)), int(round(cy * 8))), int(round((lx / 2 + folga) * 8)), 1, -1,
                       cv2.LINE_8, 3)
        else:
            x0, y0 = cx - lx / 2 - folga, cy - ly / 2 - folga
            x1, y1 = cx + lx / 2 + folga, cy + ly / 2 + folga
            m[int(np.floor(y0)):int(np.ceil(y1)), int(np.floor(x0)):int(np.ceil(x1))] = 1
    return m > 0


# ----------------------------------------------------------------------------------------------------------------------
# 4. Os rótulos que voltam (os dos ambientes de vinílico e de Bege) e a descrição da escada
FICAM = {"BANHO MASTER", "BANHO 1", "BANHO 2", "BANHO 3", "BANHO 4", "ELEVADOR"}


def rotulos_piso():
    import pedidos_1pav_casae_1811 as P1
    return [r for r in P1.ROTULOS if r[0] not in FICAM]


def alfa_rotulos(forma):
    """O alfa (final) dos rótulos que voltam e o da descrição da escada."""
    import pedidos_1pav_casae_1811 as P1
    import pedidos_terreo_casae_1611 as PE
    a = np.zeros(forma, np.float32)
    for r in rotulos_piso():
        a = np.maximum(a, PE.alfa_rotulo(r, forma))
    d = P1.DESCRICAO
    a = np.maximum(a, PE.alfa_escada(d["texto"], d["x"], d["y"], d["alinhar"], forma))
    return a


# ----------------------------------------------------------------------------------------------------------------------
# a final
def vinilico_final(base, D, Q):
    """O vinílico novo na final (`vinilico_foto.trocar` com o desenho pronto); devolve a imagem e os campos."""
    import final3840_casaa as FA
    forma = base.shape[:2]
    apagar = U.dilatar(alfa_rotulos(forma) > 0.02, 2)
    par = U.dilatar(FA.paredes_pdf(Q) > 0.3, 1)
    b = base.astype(np.float32)
    croma = (b.max(axis=2) - b.min(axis=2)) / np.maximum(b.max(axis=2), 1.0)
    forcar = lugar_criados(forma) & ~par & (croma > 0.12) & (b.mean(axis=2) < 172)
    campos = {}
    with contextlib.redirect_stdout(io.StringIO()) as f:
        out, _ = VF.trocar(Q, base, CORES, q=dict(VF.VINILICO_FOTO, plano=VIN_PLANO, folga_pdf_px=6), apagar=apagar | forcar,
                           textura=lambda x, y, w, h, d: D.final(x, y, w, h), forcar=forcar, campos=campos)
    print("   " + f.getvalue().strip())
    return out, campos


VIN_PLANO = 0.9         # a luz larga do piso velho entra só 10% (o tom dele mudava de ambiente para ambiente)


# ----------------------------------------------------------------------------------------------------------------------
# o 12K: o mesmo desenho na escala dele, a luz da final; junto aos móveis, a faixa de 1 px da final fica com o px do
# 12K no tom novo (o contorno dos móveis é o do 12K, sem serrilhado)
def _mapa_final(U0, V0, w, h):
    X = np.arange(U0, U0 + w, dtype=np.float32)
    Y = np.arange(V0, V0 + h, dtype=np.float32)
    mx = (X + 0.5 - DX12) / S12 + X0_12 - 0.5
    my = (Y + 0.5 - DY12) / S12 + Y0_12 - 0.5
    return np.meshgrid(mx, my)


def _remap(A, mx, my, interp=cv2.INTER_LINEAR):
    return cv2.remap(A, mx, my, interp, borderMode=cv2.BORDER_REPLICATE)


def campos_12k(base, novo, campos, mat, q=VIN):
    """Os campos da final para o 12K: o núcleo (o piso novo inteiro), a faixa (o px do 12K no tom novo), a luz e o tom
    (o piso novo sobre o velho, local)."""
    piso = campos["piso"]
    repl = piso & ~U.dilatar(campos["texto"], 1)
    k = 2 * q["faixa_px"] + 1
    nucleo = cv2.erode(repl.astype(np.uint8), np.ones((k, k), np.uint8)).astype(np.float32)
    zona = (U.dilatar(repl, q["tom_px"]) & (mat | U.dilatar(repl, q["faixa_px"] + 1))).astype(np.float32)
    F = repl.astype(np.float32)
    den = cv2.GaussianBlur(F, (0, 0), 1.5)
    luz = np.where(piso, campos["luz"], 0).astype(np.float32)
    luz_e = np.where(piso, campos["luz"], cv2.GaussianBlur(luz * F, (0, 0), 1.5) / np.maximum(den, 1e-3))
    luz_e = np.where(den > 1e-3, luz_e, 1.0).astype(np.float32)
    sg = q["sigma_g"]
    d2 = cv2.GaussianBlur(F, (0, 0), sg)[..., None]
    m_new = cv2.GaussianBlur(novo.astype(np.float32) * F[..., None], (0, 0), sg) / np.maximum(d2, 1e-3)
    m_old = cv2.GaussianBlur(base.astype(np.float32) * F[..., None], (0, 0), sg) / np.maximum(d2, 1e-3)
    G = np.where(d2 > 0.05, m_new / np.maximum(m_old, 1.0), 1.0).astype(np.float32)
    return dict(nucleo=nucleo, zona=zona, luz=luz_e, G=G, velho=m_old.astype(np.float32))


def _peso_tom(reg, velho, zona):
    """O peso do tom novo num px fora do piso trocado: a zona, se ele tem cara de piso velho (perto da média local)."""
    dv = (np.abs(reg - velho) / np.maximum(velho, 1.0)).max(axis=2)
    return zona * np.clip(1 - (dv - 0.14) / 0.10, 0, 1)


def tom_final(base, novo, campos, C12):
    """Na final, o mesmo tom novo nos px de piso velho que ficaram fora do piso trocado (junto aos móveis)."""
    fora = ~campos["piso"]
    w = _peso_tom(base.astype(np.float32), C12["velho"], C12["zona"]) * fora
    corr = base.astype(np.float32) * (1 + (C12["G"] - 1) * w[..., None])
    out = novo.astype(np.float32)
    out[fora] = corr[fora]
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


def vinilico_12k(im, D, C12, faixa=512):
    """O vinílico no 12K (im, BGR uint8, em place), em faixas de linhas."""
    U0, V0 = D.U0, D.V0
    w, h = D.T12.shape[1], D.T12.shape[0]
    U0c, U1c = max(U0, 0), min(U0 + w, im.shape[1])
    for v in range(max(V0, 0), min(V0 + h, im.shape[0]), faixa):
        hh = min(faixa, V0 + h - v, im.shape[0] - v)
        mx, my = _mapa_final(U0c, v, U1c - U0c, hh)
        nuc = _remap(C12["nucleo"], mx, my)
        zon = _remap(C12["zona"], mx, my)
        if zon.max() <= 0:
            continue
        luz = _remap(C12["luz"], mx, my, cv2.INTER_CUBIC)
        G = _remap(C12["G"], mx, my)
        velho = _remap(C12["velho"], mx, my)
        reg = im[v:v + hh, U0c:U1c].astype(np.float32)
        T = D.doze(U0c, v, U1c - U0c, hh)
        novo = T * luz[..., None]
        # na faixa: só o px com cara de piso velho recebe o tom novo (a borda do tapete, da cama, da parede não)
        wz = _peso_tom(reg, velho, zon)
        corr = reg * (1 + (G - 1) * wz[..., None])
        a = nuc[..., None]
        im[v:v + hh, U0c:U1c] = np.clip(np.round(novo * a + corr * (1 - a)), 0, 255).astype(np.uint8)
    return im


# ----------------------------------------------------------------------------------------------------------------------
# 3. O Bege das varandas: a cor larga num tom só, a luz larga a 30% (inteira perto dos vasos e móveis), o grão fica
BEGE = dict(varandas=[(1165.0, 525.0, 1400.0, 1540.0), (2475.0, 675.0, 2572.0, 930.0), (2475.0, 1040.0, 2572.0, 1300.0)],
            sigma_m=0.10, grao_m=0.02, alfa=0.25, perto_m=0.25,
            # o rótulo de cada varanda: o retângulo (px da final) que recebe o Bege de `d` unidades antes do tom
            rotulos=[((1250.0, 1019.0, 1320.0, 1052.0), (0.0, -60.0)),
                     ((2491.0, 777.0, 2556.0, 810.0), (0.0, 45.0)),
                     ((2491.0, 1132.0, 2556.0, 1165.0), (0.0, 45.0))])


def _bege_tom(img, s, o, q=BEGE):
    """A cor alvo: a mediana da cor larga da varanda grande."""
    jan, reg = SC._reg(img, s, o, q["varandas"][0], folga=0)
    M = B2._mascara_bege(jan, s, o) > 0.99
    M = cv2.erode(M.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    return np.median(reg[M], axis=0)


def bege(img, s=1.0, o=(0.0, 0.0), q=BEGE):
    C = _bege_tom(img, s, o, q)
    for (r, d) in q["rotulos"]:
        img = SC._copia(img, s, o, r, d, lados="lrtb", pena=1.0)
    k = B2.PX_M * s
    for r in q["varandas"]:
        jan, reg = SC._reg(img, s, o, r, folga=4)
        import vetor_2511 as V
        M = np.maximum(B2._mascara_bege(jan, s, o), V.cob([V.ret(*rr) for rr, _ in q["rotulos"]], jan, s, o))
        Mb = M > 0.5
        Me = cv2.erode((M > 0.99).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32)
        sg = q["sigma_m"] * k
        den = cv2.GaussianBlur(Me, (0, 0), sg)
        low = cv2.GaussianBlur(reg * Me[..., None], (0, 0), sg) / np.maximum(den, 1e-4)[..., None]
        lumI = reg.mean(axis=2)
        lumL = np.maximum(low.mean(axis=2), 1.0)
        # o grão: só o fino (a pedra), contra a média de 2 cm; as manchas do meio (as nuvens cinzas, a faixa junto à
        # borda) saem
        sf = q["grao_m"] * k
        lumF = cv2.GaussianBlur(lumI * Me, (0, 0), sf) / np.maximum(cv2.GaussianBlur(Me, (0, 0), sf), 1e-4)
        grao = np.where(Me > 0, np.clip(lumI / np.maximum(lumF, 1.0), 0.75, 1.25), lumI / lumL)
        # perto dos vasos e dos móveis (os buracos da máscara dentro da varanda), a luz larga (a sombra) fica inteira
        buracos = ndimage.binary_fill_holes(Mb) & ~Mb
        dist = ndimage.distance_transform_edt(~buracos) if buracos.any() else np.full(Mb.shape, 1e9)
        perto = np.clip(1 - dist / (q["perto_m"] * k), 0, 1)
        rl = lumL / float(C.mean())
        rl2 = 1 + (rl - 1) * (q["alfa"] + (1 - q["alfa"]) * perto)
        novo = np.float32(C)[None, None] * (rl2 * grao)[..., None]
        reg = reg * (1 - M[..., None]) + novo * M[..., None]
        img = SC._por(img, jan, reg)
    return img


# ----------------------------------------------------------------------------------------------------------------------
# 2. Os criados por cima do piso novo
def criados(img, s=1.0, o=(0.0, 0.0)):
    """Os criados por cima; a sombra deles só no piso (a parede cinza em volta volta como estava)."""
    import mobiliario_terreo_casae_1611 as MBE
    pecas = {}
    for nome, cx, cy, lx, ly, ang in CRIADOS:
        if nome not in pecas:
            pecas[nome] = MBE.tingir_madeira(B2._ler(nome), NOGUEIRA)
        r = 0.5 * float(np.hypot(lx, ly)) + 12.0
        jan, antes = SC._reg(img, s, o, (cx - r, cy - r, cx + r, cy + r), folga=2)
        img = B2._pousar(img, s, o, pecas[nome], cx, cy, lx, ly, ang)
        _, depois = SC._reg(img, s, o, (cx - r, cy - r, cx + r, cy + r), folga=2)
        croma = antes.max(axis=2) - antes.min(axis=2)
        parede = (croma < 10) & (antes.mean(axis=2) < 115)
        X0, Y0 = jan[0], jan[1]
        yy, xx = np.mgrid[Y0:jan[3], X0:jan[2]]
        u, v = (xx + 0.5) / s + o[0] - 0.5 - cx, (yy + 0.5) / s + o[1] - 0.5 - cy
        dentro = (u * u + v * v <= (lx / 2) ** 2) if "redondo" in nome else ((np.abs(u) <= lx / 2) & (np.abs(v) <= ly / 2))
        volta = cv2.GaussianBlur((parede & ~dentro).astype(np.float32), (0, 0), 0.5 * max(s, 1.0)) * parede
        img = SC._por(img, jan, depois * (1 - volta[..., None]) + antes * volta[..., None])
    return img


# ----------------------------------------------------------------------------------------------------------------------
# 5. Os chuveiros de teto do banho master: as hastes e as tampinhas saem (o mármore de 10 unidades abaixo, fora do
# crivo); à direita, a
# quina da parede (o bloco escuro até y 769,75) volta por cima da ponta da haste
CHUVEIROS = dict(hastes=[(1834.6, 764.6, 1855.6, 770.4), (1919.4, 764.6, 1946.2, 770.4)], d=(0.0, 10.0),
                 parede=(1938.75, 760.0, 1950.0, 769.75), amostra_parede=(1940.0, 748.0, 1948.0, 760.0),
                 # a borda do crivo onde a haste encostava (no 12K o traço da haste entra 1 px no crivo): cada coluna
                 # interpolada entre a linha de cima e a de baixo da faixa (a borda é igual na vertical)
                 bordas=[(1854.6, 764.6, 1858.4, 770.4), (1917.6, 764.6, 1920.4, 770.4)])


def chuveiros(img, s=1.0, o=(0.0, 0.0), q=CHUVEIROS):
    import vetor_2511 as V
    for r in q["hastes"]:
        img = SC._copia(img, s, o, r, q["d"], lados="lrtb", pena=0.4)
    for r in q["bordas"]:
        jan, reg = SC._reg(img, s, o, r, folga=0)
        X0, Y0, X1, Y1 = jan
        cima = img[Y0 - 1, X0:X1].astype(np.float32)
        baixo = img[Y1, X0:X1].astype(np.float32)
        t = ((np.arange(Y1 - Y0) + 1.0) / (Y1 - Y0 + 1.0))[:, None, None]
        img = SC._por(img, jan, cima[None] * (1 - t) + baixo[None] * t)
    ja, ra = SC._reg(img, s, o, q["amostra_parede"], folga=0)
    cor = np.median(ra.reshape(-1, 3), axis=0)
    jan, reg = SC._reg(img, s, o, q["parede"], folga=2)
    a = V.cob([V.ret(*q["parede"])], jan, s, o)
    reg = reg * (1 - a[..., None]) + np.float32(cor)[None, None] * a[..., None]
    return SC._por(img, jan, reg)


# ----------------------------------------------------------------------------------------------------------------------
# 4. Os rótulos por cima
def rotulos_final(img):
    import pedidos_1pav_casae_1811 as P1
    import pedidos_terreo_casae_1611 as PE
    out = img.astype(np.float32)
    forma = img.shape[:2]
    lum = cv2.GaussianBlur(out.mean(axis=2), (0, 0), 3)
    for r in rotulos_piso():
        a = PE.alfa_rotulo(r, forma)[..., None]
        out = out * (1 - a) + np.float32(PE.cor_rotulo(r, img, lum)) * a
    d = P1.DESCRICAO
    a = PE.alfa_escada(d["texto"], d["x"], d["y"], d["alinhar"], forma)[..., None]
    out = out * (1 - a) + np.float32(d["cor"]) * a
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


def rotulos_12k_inter(im):
    """A opção A: a Inter na escala do 12K (o mesmo desenho da final, no registro do conteúdo)."""
    import pedidos_1pav_casae_1811 as P1
    import pedidos_terreo_casae_1611 as PE
    import revisao_terreo_casac_1411 as R14
    X0, Y0 = X0_12 - DX12 / S12, Y0_12 - DY12 / S12
    for r in rotulos_piso():
        R14.desenhar_linhas(im, PE.linhas_rotulo(r), PE.ESCURO, S12, X0, Y0)
    d = P1.DESCRICAO
    _descricao_12k(im, d, S12, X0, Y0)
    return im


def _descricao_12k(im, d, s, X0, Y0):
    """A descrição da escada (`terreo_casaa_1011.alfa_texto`) na escala s, num recorte."""
    import final3840_casaa as FA
    import terreo_casaa_1011 as TA
    from PIL import Image as PI, ImageDraw, ImageFont
    from rodape_entrega import FONTES
    corpo = TA.ESCADAS_TA["corpo_desc_px"]
    entre = round(corpo * 1.18)
    S4 = 4
    f = ImageFont.truetype(str(FONTES / FA.ESCADA_A["fonte"]), int(round(corpo * s * S4)))
    n = len(d["texto"])
    larg = max(f.getlength(t) for t in d["texto"]) / S4
    u, v = (d["x"] - X0) * s, (d["y"] - Y0) * s
    bx0, by0 = int(u - larg - 20), int(v - (n / 2 + 1) * entre * s - 10)
    bw, bh = int(larg + 40), int((n + 2) * entre * s + 20)
    t = PI.new("L", (bw * S4, bh * S4), 0)
    dr = ImageDraw.Draw(t)
    anc = {"esquerda": "lm", "direita": "rm", "centro": "mm"}[d["alinhar"]]
    for i, ln in enumerate(d["texto"]):
        yb = v + (i - (n - 1) / 2) * entre * s
        dr.text(((u - bx0) * S4, (yb - by0) * S4), ln, font=f, fill=255, anchor=anc)
    a = np.asarray(t.resize((bw, bh), PI.LANCZOS), np.float32)[..., None] / 255
    reg = im[by0:by0 + bh, bx0:bx0 + bw].astype(np.float32)
    im[by0:by0 + bh, bx0:bx0 + bw] = np.clip(np.round(reg * (1 - a) + np.float32(d["cor"]) * a), 0, 255
                                              ).astype(np.uint8)


def rotulos_12k_kalam(im):
    """A opção B: a Kalam (`rotulos_kalam_casac.desenhar`, o mesmo corpo de antes: o fator único de todos os rótulos),
    só os rótulos que voltam."""
    import rotulos_kalam_casac as K
    import rotulos_manuscritos_casaa as RM
    from PIL import Image as PI, ImageDraw, ImageFont
    dados = json.loads((EP.PROJ / "POE642_CasaE/renders/POE642_CasaE_PH_1Pavimento_12K_dados.json").read_text())
    s, X0, Y0 = im.shape[1] / dados["Wc"], dados["X0"], dados["Y0"]
    rots = json.loads((EP.PROJ / "POE642_CasaE/renders/POE642_CasaE_PH_1Pavimento_rotulos_kalam.json").read_text())
    k_altura = RM._altura_maiuscula(RM.FONTE)
    ref = ImageFont.truetype(str(RM.FONTE), 200)

    def corpo_para(cap):
        return cap * K.ALTURA / (k_altura / 200)
    tetos = [larg / max(ref.getlength(t) * corpo_para(cap) / 200, 1e-6)
             for b in rots for t, mx, base, cap, larg in b["linhas"] or []]
    f_glob = min(1.0, max(K.TETO_MIN, min(tetos)))
    ss = 4
    n = 0
    for b in rots:
        if not b["linhas"] or b["nome"] in FICAM:
            continue
        cor = np.float32([int(v) for v in b["cor"]])
        for t, mx, base, cap, larg in b["linhas"]:
            c = corpo_para(cap)
            c *= min(f_glob, larg / max(ref.getlength(t) * c / 200, 1e-6))
            cs = c * s
            f = ImageFont.truetype(str(RM.FONTE), max(4, int(round(cs * ss))))
            u, v = (mx - X0) * s, (base - Y0) * s
            lw = f.getlength(t) / ss
            bx, by = int(u - lw / 2) - 12, int(v - cs * 1.4) - 8
            w_, h_ = int(lw) + 24, int(cs * 2.2) + 16
            tela = PI.new("L", (w_ * ss, h_ * ss), 0)
            ImageDraw.Draw(tela).text(((u - bx) * ss, (v - by) * ss), t, font=f, fill=255, anchor="ms")
            a = np.asarray(tela.resize((w_, h_), PI.LANCZOS), np.float32)[..., None] / 255
            reg = im[by:by + h_, bx:bx + w_].astype(np.float32)
            im[by:by + h_, bx:bx + w_] = np.clip(np.round(reg * (1 - a) + cor * a), 0, 255).astype(np.uint8)
            n += 1
    print(f"      {n} linhas na Kalam (o fator único {f_glob:.3f})")
    return im


# ----------------------------------------------------------------------------------------------------------------------
O12 = (X0_12 - DX12 / S12, Y0_12 - DY12 / S12)


def main():
    t0 = __import__("time").time()
    base = cv2.imread(str(FINAL))
    Q = VF.quadro("E", "1Pavimento")
    D = Desenho(Q.px_m)
    print(f"[0212c] o desenho do vinílico: {D.T12.shape[1]}x{D.T12.shape[0]} no 12K")
    novo, campos = vinilico_final(base, D, Q)
    mat = VF.mascara_vinilico(Q, CORES)
    mat = cv2.morphologyEx(mat.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)) > 0
    C12 = campos_12k(base, novo, campos, mat | campos["piso"])
    novo = tom_final(base, novo, campos, C12)
    fin = bege(novo)
    fin = criados(fin)
    fin = chuveiros(fin)
    fin = rotulos_final(fin)
    cv2.imwrite(str(FINAL), fin)
    pf = EP.PROJ / "POE642_CasaE/entrega/POE642_CasaE_PH_1Pavimento_entrega.png"
    pr = cv2.imread(str(pf))
    pr[:2160] = fin
    cv2.imwrite(str(pf), pr)
    print(f"   final e prancha ({__import__('time').time() - t0:.0f} s)")
    for op in os.environ.get("OPCOES", "AB"):
        rel = EP.PROJ / f"POE642_CasaE/entrega/POE642_CasaE_PH_1Pavimento_12K_opcao_{op}.jpg"
        pil = Image.open(rel)
        dpi = pil.info.get("dpi", (743, 743))
        im = cv2.cvtColor(np.array(pil.convert("RGB")), cv2.COLOR_RGB2BGR)
        del pil
        im = vinilico_12k(im, D, C12)
        im = bege(im, S12, O12)
        im = criados(im, S12, O12)
        im = chuveiros(im, S12, O12)
        im = rotulos_12k_inter(im) if op == "A" else rotulos_12k_kalam(im)
        Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).save(rel, quality=95, subsampling=0, dpi=dpi)
        print(f"   12K {op} ({__import__('time').time() - t0:.0f} s)")
        del im


if __name__ == "__main__":
    main()
