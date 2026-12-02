"""Casa E 1º Pavimento, 02/12: a conferência dos pedidos, das regras e das notas do Miro no 12K B (lista mestra), item a
item, e o que ela achou ainda errado.

- **Bege Bahia igual ao das outras casas** (`bege_*`; regra de 01/12 e 02/12: "o bege bahia deve ficar igual ao das
  outras casas"): as varandas do 1º Pavimento (a grande, à esquerda, e as das suítes 1 e 2) tinham ficado com as
  manchas a 35% de 17/11, como o Térreo antes de 02/12: manchas largas e borradas e quase sem o grão da pedra. Entra o
  mesmo tratamento do Térreo (`terreo_casae_0112e`, `_bege_bloco`): as manchas largas saem e o desenho do Bege da D
  (as amostras do deck do Térreo da D, `02-terreo/bege-bahia/`, tecidas na mesma escala física) vai por cima. A
  máscara do piso é a da legenda 232 do quadro do 1º Pavimento, sem a bancada da copinha, sem as paredes e sem os vasos e
  a poltrona da varanda (`bege_1pav_casae_0212.png`).

Final, prancha e 12K A e B (pelo registro local; o Bege num registro só, a mediana dos blocos bem registrados).

  python3 um_pav_casae_0212.py [itens]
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
import terreo_casae_0112e as TE                  # noqa: E402
import terreo_casae_0112 as T0                   # noqa: E402
import subsolo_casad_3011 as SC                  # noqa: E402
import vetor_2511 as V                           # noqa: E402

PLANTA = "E_1Pavimento"
DZ = json.loads((EP.PROJ / "POE642_Book/checklist/dados/doze_k.json").read_text())[PLANTA]
AQUI = Path(__file__).resolve().parent

# ----------------------------------------------------------------------------------------------------------------------
# O Bege Bahia: os parâmetros do Térreo (0112e), a máscara e a caixa do desenho do 1º Pavimento. O cache do desenho do
# `terreo_casae_0112e` é do módulo; este processo só usa o do 1º Pavimento.
BEGE = dict(TE.BEGE, mascara=AQUI / "bege_1pav_casae_0212.png", R=(1130.0, 500.0, 2600.0, 1580.0), semente=21202,
            sem_plano=[])
TE._DESENHO.clear()
BLOCOS_BEGE = TE._blocos_bege(BEGE)


def _bege_item(nome):
    def f(img, s=1.0, o=(0.0, 0.0)):
        return TE._bege_bloco(img, s, o, BLOCOS_BEGE[nome], BEGE)
    f.__name__ = nome
    return f


for _n in BLOCOS_BEGE:
    globals()[_n] = _bege_item(_n)


# Os restos no Bege das varandas (item 1), que o Bege novo não tira (ele guarda o que tem aresta): na varanda da suíte 1,
# abaixo do rótulo, as manchas claras de borda dura, a emenda em pé em x 2553 e a faixa clara junto à porta (o PDF não
# tem nada ali); viram o tom liso do Bege da própria varanda (a mediana de um trecho limpo de cima), e o desenho das
# manchas da D entra por cima nos blocos `bege_*`. O vaso fica (o aro de 23,3 de raio) e a sombra curta dele é refeita
# (o disco do vaso deslocado para baixo e para a esquerda, borrado).
# Na varanda da suíte 2, a mancha branca junto ao guarda-corpo; na varanda grande, o fio em pé com o risco marrom junto
# à borda da esquerda e o rabisco escuro junto à borda de baixo.
def _circulo(cx, cy, r, n=48):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return [(cx + r * np.cos(t), cy + r * np.sin(t)) for t in a]


BEGE_RESTOS = dict(
    s1=dict(r=(2490.8, 1192.0, 2557.8, 1286.5), ref=(2500.0, 1060.0, 2550.0, 1120.0), lados="t", pena=5.0,
            fora=[_circulo(2526.0, 1253.3, 23.4)], sombra=(2526.0 - 1.4, 1253.3 + 1.6, 23.3, 1.8, 0.22)),
    s2=dict(r=(2548.0, 732.0, 2558.0, 748.0), ref=(2500.0, 700.0, 2545.0, 760.0), lados="ltb", pena=2.0, fora=[]),
    vg=dict(r=(1171.0, 539.3, 1190.0, 1532.5), ref=(1195.0, 620.0, 1215.0, 680.0), lados="r", pena=6.0, fora=[],
            ref_col=(1191.0, 1199.0)),
    vg2=dict(r=(1195.0, 1524.0, 1208.0, 1532.3), ref=(1195.0, 620.0, 1215.0, 680.0), lados="lrt", pena=1.5, fora=[]),
    s1_rot=dict(r=(2490.8, 1124.0, 2557.8, 1170.0), ref=(2500.0, 1060.0, 2550.0, 1120.0), lados="tb", pena=4.0, fora=[],
                rotulo=(2492.0, 1126.0, 2556.0, 1168.0)))


def _bege_liso(img, s, o, q):
    import terreo_casaa_2511g as G
    jan, reg = SC._reg(img, s, o, q["r"], folga=2)
    cor = SC._cor_amostra(img, s, o, q["ref"])
    if q.get("ref_col"):
        # o tom de cada linha: a mediana da faixa de logo ao lado (sem os vasos), alisada ao longo dela (σ 12 unidades)
        c0, c1 = q["ref_col"]
        jr, rr = SC._reg(img, s, o, (c0, q["r"][1], c1, q["r"][3]), folga=2)
        perfil = np.median(rr, axis=1).astype(np.float32)
        Lp = perfil.mean(1)
        ok = np.abs(Lp - np.median(Lp)) < 18
        perfil[~ok] = np.median(perfil[ok], axis=0)
        perfil = cv2.GaussianBlur(perfil[:, None, :], (0, 0), sigmaX=0.1, sigmaY=12.0 * s)[:, 0, :]
        ys_r = np.arange(jr[1], jr[3])
        ys_j = np.arange(jan[1], jan[3])
        cor = np.stack([np.interp(ys_j, ys_r, perfil[:, k]) for k in range(3)], axis=1)[:, None, :].astype(np.float32)
    if q.get("rotulo"):
        R = q["rotulo"]
        xs, ys = V.coords(jan, s, o)
        zona = ((xs[None, :] >= R[0]) & (xs[None, :] <= R[2]) & (ys[:, None] >= R[1]) & (ys[:, None] <= R[3]))
        a_rot, cor_rot = V.letras(reg, zona, dif=60.0, escala=s, area_min=0.8, piso_dif=0.0)
    a = G._pena(jan, s, o, q["r"], q["lados"], q["pena"]) if q["lados"] else V.cob([V.ret(*q["r"])], jan, s, o)
    if q["fora"]:
        a = a * (1 - V.cob(q["fora"], jan, s, o))
    novo = V.compor(reg, a, cor)
    if q.get("sombra"):
        cx, cy, rr, sig, forca = q["sombra"]
        sh = cv2.GaussianBlur(V.cob([_circulo(cx, cy, rr)], jan, s, o), (0, 0), max(0.5, sig * s))
        novo = novo * (1 - forca * (sh * a)[..., None])
    if q.get("rotulo") and a_rot.any():
        novo = V.compor(novo, a_rot, cor_rot)
    return SC._por(img, jan, novo)


def bege_restos_s1(img, s=1.0, o=(0.0, 0.0)):
    img = _bege_liso(img, s, o, BEGE_RESTOS["s1_rot"])
    return _bege_liso(img, s, o, BEGE_RESTOS["s1"])


def bege_restos_s2(img, s=1.0, o=(0.0, 0.0)):
    return _bege_liso(img, s, o, BEGE_RESTOS["s2"])


def bege_restos_vg(img, s=1.0, o=(0.0, 0.0)):
    img = _bege_liso(img, s, o, BEGE_RESTOS["vg"])
    return _bege_liso(img, s, o, BEGE_RESTOS["vg2"])


# ----------------------------------------------------------------------------------------------------------------------
# O elevador no modelo das Casas A e D (R31): o 1º Pavimento tinha a cabine antiga (o quadrado cinza liso com a moldura
# branca) e os dois tocos escuros saindo da porta sobre a madeira da circulação. O poço é o mesmo do Térreo, empilhado:
# no 12K B do 1º Pavimento o poço vai de 1954,8 a 2049,8 x 716,8 a 810,5, a face da parede de baixo está em 821, o vão
# da porta de 1982 a 2024,5 e os tocos de 1978,5 a 1982,2 e de 2022,5 a 2025,5, de 821 a 831 (as medidas do Térreo, a
# menos de 1 unidade). Entram as mesmas peças do Térreo (`terreo_casae_0112.ELEV`): o poço, a cabine de aço escovado com
# o quadro e o X fino, os corrimãos, a porta telescópica e a soleira de inox; os tocos viram a madeira da mesma linha
# (as réguas correm deitadas). O shaft já está no padrão de 02/12 (`tracejados_0212`) e fica como está.
def elevador(img, s=1.0, o=(0.0, 0.0)):
    return T0.EL.elevador(img, s, o, T0.ELEV)


# Os tocos (com a base até 832) viram a madeira da mesma linha, 7 a 8 unidades para fora do vão (para não repetir o fio
# claro da ponta da régua junto ao toco da direita); depois, a régua inteira logo abaixo da face da parede (820,8 até a
# junta em 829,9), onde a soleira antiga deixava uma faixa mais escura que a madeira dos lados, recebe a mesma régua 55
# unidades à esquerda, com o fio de sombra da parede (a emenda suave só nas pontas; a junta de baixo fica nítida).
TOCOS = [((1977.6, 820.8, 1983.4, 832.6), (7.0, 0.0)), ((2020.4, 820.8, 2026.8, 832.6), (8.0, 0.0))]
FAIXA_SOLEIRA = ((1976.0, 820.8, 2028.5, 829.9), (-55.0, 0.0))


def elevador_tocos(img, s=1.0, o=(0.0, 0.0)):
    img = T0.EL.elevador_tocos(img, s, o, TOCOS)
    r, d = FAIXA_SOLEIRA
    return T0.EL.SC._copia(img, s, o, r, d, lados="lr", pena=0.8)


# ----------------------------------------------------------------------------------------------------------------------
# Closet master (Obs. da conferência; o mesmo desenho dos closets 1 a 4): os cabides dos dois armários estavam duplicados e
# semitransparentes (a imagem velha por baixo da nova). O miolo de cada armário (dentro da moldura ocre, que fica) é
# refeito no degradê dos closets 1 a 4 (medido no closet 2: o fundo (225, 210, 191) e a frente 9% mais escura), com os
# cabides de través em traço fino a cada 10 a 14 cm, de 12–20% a 78–88% da profundidade, e o varão de metal no meio. Os
# armários: o de cima de 1954,8 a 2216,7 x 563,9 a 599,6 (as portas embaixo), o de baixo de 671,3 a 706,7 (as portas
# em cima); a moldura tem 1,6 de lado, 0,7 de fundo e 1,5 na frente.
CLOSET_M = dict(armarios=[((1956.4, 564.6, 2215.5, 598.1), "baixo"), ((1956.4, 672.8, 2215.5, 706.0), "cima")],
                fundo=(191.0, 210.0, 225.0), frente=0.91, cabide=(96.0, 98.0, 102.0), larg=0.42, passo=(6.0, 8.3),
                alfa=(0.78, 0.92), tubo=1.5, semente=2120)


def closet_master(img, s=1.0, o=(0.0, 0.0), q=CLOSET_M):
    rng = np.random.default_rng(q["semente"])
    for r, lado in q["armarios"]:
        x0, y0, x1, y1 = r
        jan, reg = SC._reg(img, s, o, r, folga=2)
        xs, ys = V.coords(jan, s, o)
        yy = np.clip((ys - y0) / (y1 - y0) if lado == "baixo" else (y1 - ys) / (y1 - y0), 0, 1)
        f = (1 - (1 - q["frente"]) * yy ** 1.4).astype(np.float32)
        miolo = np.float32(q["fundo"])[None, None, :] * f[:, None, None] * np.ones((1, xs.size, 1), np.float32)
        a = V.cob([V.ret(*r)], jan, s, o)
        novo = V.compor(reg, a, miolo)
        dep = y1 - y0
        p = x0 + rng.uniform(3.0, 5.0)
        while p < x1 - 3.0:
            f0, f1 = rng.uniform(0.12, 0.20), rng.uniform(0.78, 0.88)
            a0, a1 = (y0 + f0 * dep, y0 + f1 * dep) if lado == "baixo" else (y1 - f1 * dep, y1 - f0 * dep)
            c = V.cob([V.ret(p - q["larg"] / 2, a0, p + q["larg"] / 2, a1)], jan, s, o)
            novo = V.compor(novo, c * rng.uniform(*q["alfa"]), q["cabide"])
            p += rng.uniform(*q["passo"])
        # o varão: a sombra curta (abaixo), o corpo claro, os fios das bordas e o brilho no meio
        yc, w = (y0 + y1) / 2, q["tubo"]
        t0, t1 = x0 + 1.0, x1 - 1.0
        sombra = cv2.GaussianBlur(V.cob([V.ret(t0, yc + 0.1, t1, yc + w / 2 + 0.7)], jan, s, o), (0, 0), max(0.4, 0.5 * s))
        novo = novo * (1 - 0.18 * sombra[..., None])
        novo = V.compor(novo, V.cob([V.ret(t0, yc - w / 2, t1, yc + w / 2)], jan, s, o), (196.0, 198.0, 200.0))
        novo = V.compor(novo, V.cob([V.ret(t0, yc - w / 2, t1, yc - w / 2 + 0.28),
                                     V.ret(t0, yc + w / 2 - 0.28, t1, yc + w / 2)], jan, s, o), (122.0, 124.0, 128.0))
        novo = V.compor(novo, 0.8 * V.cob([V.ret(t0 + 0.4, yc - 0.32, t1 - 0.4, yc + 0.12)], jan, s, o), (240.0, 241.0, 242.0))
        img = SC._por(img, jan, novo)
    return img


# O piso do closet master (item 21): as pontas, junto à soleira do banho master (1952,5 a 1978) e junto à parede da
# direita (2180 a 2216,7), eram blocos de réguas estreitas com as emendas em pé, de outro desenho que o miolo. Recebem as
# mesmas fiadas do miolo (as réguas correm deitadas, então a mesma linha mais adiante continua a régua): a ponta da
# esquerda vem de 190 unidades à direita (à direita do rótulo) e a da direita de 200 à esquerda (à esquerda dele), com a
# emenda suave só do lado do miolo. Os pontinhos claros sob o rótulo (2108 a 2122 x 615 a 640) saem.
CM_PISO = [((1952.5, 600.8, 1978.0, 671.3), (190.0, 0.0), "r"), ((2180.0, 600.8, 2216.7, 671.3), (-200.0, 0.0), "l")]


def closet_master_piso(img, s=1.0, o=(0.0, 0.0)):
    for r, d, lados in CM_PISO:
        img = SC._copia(img, s, o, r, d, lados=lados, pena=1.2)
    return img


# ----------------------------------------------------------------------------------------------------------------------
# As correções miúdas da conferência (pedidos, regras e Miro), com as medidas tiradas no 12K B.
PAREDE = (80.0, 80.0, 81.0)


def _parede(img, s, o, r, ref=None):
    cor = SC._cor_amostra(img, s, o, ref) if ref else PAREDE
    return SC._pinta(img, s, o, [r], cor)


def _mascara(img, s, o, r, cond, modo="inpaint", cor=None, dil=1):
    """No retângulo r, os px que cumprem `cond(reg)` (BGR float) saem: pelo inpaint dos vizinhos ou na cor dada."""
    jan, reg = SC._reg(img, s, o, r, folga=2)
    m = (cond(reg) & (V.cob([V.ret(*r)], jan, s, o) > 0.5)).astype(np.uint8)
    if not m.any():
        return img
    if dil:
        m = cv2.dilate(m, np.ones((2 * dil + 1, 2 * dil + 1), np.uint8)) * (V.cob([V.ret(*r)], jan, s, o) > 0.5)
    if modo == "cor":
        a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.6)
        return SC._por(img, jan, V.compor(reg, a, cor))
    u8 = np.clip(reg, 0, 255).astype(np.uint8)
    out = cv2.inpaint(u8, m.astype(np.uint8), max(2, int(round(1.0 * s))), cv2.INPAINT_TELEA).astype(np.float32)
    return SC._por(img, jan, out)


def _croma(reg):
    return reg.max(2) - reg.min(2)


def _L(reg):
    return reg.mean(2)


# Os chuveiros dos banhos 1 a 4 (R30): o braço saía de um nicho claro recortado na parede. O nicho vira a parede cinza
# (a face reta na linha da parede dos lados) e o braço passa a sair da face.
# A parede nova é uma ponte entre as duas pontas da parede de cada lado: linha a linha, o tom vai do da ponta da
# esquerda ao da ponta da direita (as faces seguem nas mesmas linhas e não fica emenda em pé nos lados), com um grão
# do mesmo desvio que o da parede das pontas. Uma unidade além das faces, a ponte só escurece (o resto claro do nicho
# entre a face medida e a da imagem); o piso e o braço do chuveiro ali ficam.
NICHOS = [((2514.4, 560.2, 2541.1, 566.85), 25001),
          ((2514.4, 927.5, 2541.4, 934.05), 25002),
          ((1426.3, 1205.5, 1451.4, 1217.95), 25003)]


def _ponte(img, s, o, r, semente, borda=1.2, ext=1.0):
    x0, y0, x1, y1 = r
    jan, reg = SC._reg(img, s, o, (x0 - borda - 0.5, y0 - ext, x1 + borda + 0.5, y1 + ext), folga=2)
    X0, Y0, X1, Y1 = jan
    ux = (X0 + np.arange(X1 - X0) + 0.5) / s + o[0]
    uy = (Y0 + np.arange(Y1 - Y0) + 0.5) / s + o[1]
    esq = (ux > x0 - borda) & (ux < x0 - 0.2)
    dir_ = (ux > x1 + 0.2) & (ux < x1 + borda)
    if not esq.any() or not dir_.any():
        return img
    E, D = reg[:, esq].mean(1), reg[:, dir_].mean(1)
    t = np.clip((ux - x0) / (x1 - x0), 0, 1)[None, :, None]
    base = E[:, None] * (1 - t) + D[:, None] * t
    hp = (reg - cv2.GaussianBlur(reg, (0, 0), 1.0)).mean(2)          # o grão fino, longe das faces (o desvio robusto)
    dentro = (uy > y0 + 0.6) & (uy < y1 - 0.6)
    dp = float(1.4826 * np.median(np.abs(hp[dentro][:, esq | dir_]))) if dentro.any() else 0.0
    dp = min(dp, 2.5) if s > 1.5 else 0.0                              # na final, a parede lisa
    ru = np.random.default_rng(semente).normal(0.0, 1.0, reg.shape[:2]).astype(np.float32)
    ru = cv2.GaussianBlur(ru, (0, 0), 0.6)
    ru *= dp / max(float(ru.std()), 1e-6)
    novo = base + ru[..., None]
    nucleo = V.cob([V.ret(*r)], jan, s, o)
    faixa = V.cob([V.ret(x0, y0 - ext, x1, y1 + ext)], jan, s, o)
    escurece = np.clip((reg.mean(2) - base.mean(2) - 4.0) / 12.0, 0, 1)
    a = np.maximum(nucleo, faixa * escurece)[..., None]
    return SC._por(img, jan, reg * (1 - a) + novo * a)


def chuveiros(img, s=1.0, o=(0.0, 0.0)):
    for r, semente in NICHOS:
        img = _ponte(img, s, o, r, semente)
    return img


# As soleiras (R3): no travertino um tom mais escuro (o das Casas A, C e D, `soleiras_casad_3011`), de face a face da
# parede; estavam no tom do Bege Bahia (banhos 1 a 4, closet master) e num cinza-branco liso (correr da suíte master
# para o banho master). Os vãos, medidos no 12K B entre as tampas de bronze das pontas de parede.
SOLEIRAS = {"sol_banho2": (2352.4, 617.0, 2360.8, 668.3), "sol_banho1": (2352.1, 984.0, 2360.9, 1035.9),
            "sol_banho4": (1604.0, 1121.5, 1613.9, 1167.1), "sol_banho3": (1604.1, 1256.2, 1613.8, 1301.2),
            "sol_closet_m": (1945.4, 599.6, 1954.4, 671.4),
            "sol_master_a": (1733.2, 604.9, 1739.25, 670.3), "sol_master_b": (1742.45, 604.9, 1748.3, 670.3)}
# (de face a face da parede: as faces medidas nos tocos de parede de cima e de baixo, no 12K B; o vão entre a pedra
# antiga e a face do lado do banho era uma faixa clara com um fio cinza, a beira do contorno antigo)


# na porta de correr da suíte master, a folha fica entre as duas metades: só a face de fora de cada uma é limpa
SOLEIRAS_LADOS = {"sol_master_a": "a", "sol_master_b": "b"}


def _soleira(nome):
    def f(img, s=1.0, o=(0.0, 0.0)):
        import soleiras_casad_3011 as SL
        return SL.soleira(img, s, o, dict(r=SOLEIRAS[nome], tocos="", pontas="", fio_max=1.6,
                                          lados_fio=SOLEIRAS_LADOS.get(nome, "ab")))
    f.__name__ = nome
    return f


for _n in SOLEIRAS:
    globals()[_n] = _soleira(_n)


# A porta de correr da suíte master para o banho master (R1, R36): a folha de bronze começava 5,7 abaixo do batente de
# cima (y 605) e embaixo seguia numa folha azul-acinzentada desenhada sobre a parede (676,7 a 736). A folha vai de
# batente a batente e a do bolsão da parede fica no mesmo bronze.
def correr_master(img, s=1.0, o=(0.0, 0.0)):
    img = SC._copia(img, s, o, (1739.2, 604.9, 1742.5, 610.9), (0.0, 9.0), lados="", pena=0.5)
    return SC._copia(img, s, o, (1739.3, 676.2, 1742.4, 736.2), (0.0, -66.0), lados="", pena=0.5)


# A porta do vaso do banho master (R1): a tampa de bronze em C colada na face da parede (as abas de cima e de baixo e o
# pontinho branco) sai; fica a folha (a barra de 1752,8 a 1754,8), que começa na quina.
def vaso_porta(img, s=1.0, o=(0.0, 0.0)):
    return SC._copia(img, s, o, (1748.35, 713.4, 1752.75, 726.8), (0.0, 15.0), lados="", pena=0.5)


# O vão na parede de cima da suíte master (item 39, "representar o vão com tracejado", 19/11; R32): no 12K o símbolo
# virou um traço branco grosso, em pedaços, com o X encolhido no meio. A parede é refeita lisa e o vão volta no padrão
# dos tracejados de 02/12: o retângulo do vão (`pedidos_1pav_casae_1811.VAO_MASTER`) e o X de canto a canto, traço
# de 0,6, traços de 6 e vãos de 4, cheios nas pontas, no cinza 200 dos fundos escuros.
VAO_MASTER = (1408.7, 537.6, 1445.5, 555.7)


def _tracejado(img, s, o, linhas, larg=0.6, traco=6.0, vao=4.0, cor=(200.0, 200.0, 200.0)):
    polys = []
    for p0, p1 in linhas:
        p0, p1 = np.float64(p0), np.float64(p1)
        L = float(np.hypot(*(p1 - p0)))
        u = (p1 - p0) / L
        n = max(2, int(round((L + vao) / (traco + vao))))
        g = (L - n * traco) / (n - 1)
        while g < 0.5 * vao and n > 2:
            n -= 1
            g = (L - n * traco) / (n - 1)
        for k in range(n):
            t0 = k * (traco + g)
            polys.append(V.seg(p0 + u * t0, p0 + u * min(t0 + traco, L), larg))
    xs = [v for a, b in linhas for v in (a[0], b[0])]
    ys = [v for a, b in linhas for v in (a[1], b[1])]
    jan, reg = SC._reg(img, s, o, (min(xs) - 1, min(ys) - 1, max(xs) + 1, max(ys) + 1), folga=2)
    return SC._por(img, jan, V.compor(reg, V.cob(polys, jan, s, o), cor))


def x_parede(img, s=1.0, o=(0.0, 0.0)):
    img = _parede(img, s, o, (1406.0, 535.0, 1448.6, 560.0), (1449.5, 537.0, 1456.0, 556.0))
    x0, y0, x1, y1 = VAO_MASTER
    linhas = [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0)),
              ((x0, y0), (x1, y1)), ((x0, y1), (x1, y0))]
    return _tracejado(img, s, o, linhas)


# A claraboia do banho master (M09, R32): a linha passava sobre o vaso; no vaso ela sai (o vaso de 2,8 acima) e os tiques
# claros da linha velha nas faces das paredes viram a parede.
def claraboia(img, s=1.0, o=(0.0, 0.0)):
    img = SC._copia(img, s, o, (1773.8, 787.0, 1797.6, 789.7), (0.0, -2.8), lados="lr", pena=0.6)
    img = T0._limpa(img, s, o, (1744.5, 784.5, 1748.7, 792.0), (0.0, -8.0), modo="claro", lim=18.0)
    return T0._limpa(img, s, o, (1819.2, 784.5, 1829.1, 792.0), (0.0, -8.0), modo="claro", lim=18.0)


# O gancho de bronze na quina do armário do closet master com a suíte 2 (R26): a parede.
def gancho_closet(img, s=1.0, o=(0.0, 0.0)):
    return _mascara(img, s, o, (2218.7, 699.0, 2226.2, 709.8),
                    lambda r: ((r[..., 2] - r[..., 0]) > 35) & (_L(r) < 175), modo="cor", cor=PAREDE)


# O bloco escuro do vazio de baixo (R26, R33): um retângulo de parede exato (2217,3 a 2323,1 x 1550,6 a 1588), sem o
# gancho e a lasca nos cantos de cima; a faixa logo acima da face (o friso claro) vem do vazio de logo acima.
def bloco_vazio(img, s=1.0, o=(0.0, 0.0)):
    img = SC._copia(img, s, o, (2226.0, 1543.8, 2323.1, 1550.6), (0.0, -7.0), lados="lr", pena=1.0)
    return _parede(img, s, o, (2217.3, 1550.6, 2323.1, 1588.0), (2240.0, 1560.0, 2300.0, 1580.0))


# O vazio da escada (R23, R19): as 3 gotas pretas sob o guarda-corpo, os borrões brancos junto a ele, os pontinhos e os 4
# retângulos claros junto à borda de baixo saem (o fundo do vazio em volta).
def vazio_escada(img, s=1.0, o=(0.0, 0.0)):
    for r, d in (((1948.6, 1050.5, 1952.4, 1054.8), (-6.0, 0.0)), ((1956.4, 1050.5, 1961.0, 1054.8), (7.0, 0.0)),
                 ((2110.6, 1050.5, 2115.0, 1054.8), (-7.0, 0.0))):
        img = SC._copia(img, s, o, r, d, lados="lrb", pena=0.6)
    ref = (1990.0, 1053.0, 2010.0, 1058.0)
    for r in ((1905.5, 1050.6, 1938.5, 1055.6), (2159.5, 1050.6, 2188.5, 1056.7)):
        img = _liso(img, s, o, r, ref, lados="lrb", pena=1.5)
    img = T0._pintas(img, s, o, (2023.5, 1117.0, 2066.5, 1121.8), lim=7.0)
    for r in ((1924.0, 1057.5, 1935.0, 1065.5), (2158.5, 1058.5, 2163.5, 1061.5)):
        img = _mascara(img, s, o, r, lambda g: _croma(g) > 14)
    return img


# O vazio do hall (R23, R32): a cunha cinza no canto de cima à esquerda e a faixa clara ao lado do X viram o fundo liso
# do vazio; o traço do X fica (os px bem mais escuros que o fundo).
def _liso(img, s, o, r, ref, lados="", pena=1.5):
    import terreo_casaa_2511g as G
    jan, reg = SC._reg(img, s, o, r, folga=2)
    cor = SC._cor_amostra(img, s, o, ref)
    L = _L(reg)
    linha = np.clip((cor.mean() - L - 10.0) / 25.0, 0, 1)
    a = (G._pena(jan, s, o, r, lados, pena) if lados else V.cob([V.ret(*r)], jan, s, o)) * (1 - linha)
    return SC._por(img, jan, V.compor(reg, a, cor))


def vazio_hall(img, s=1.0, o=(0.0, 0.0)):
    img = _liso(img, s, o, (2225.8, 1329.6, 2242.0, 1337.0), (2240.0, 1360.0, 2255.0, 1375.0), lados="rb", pena=2.0)
    return _liso(img, s, o, (2242.0, 1336.0, 2284.0, 1404.0), (2240.0, 1360.0, 2255.0, 1375.0), lados="lrtb", pena=3.0)


# A folha da pivotante do Térreo vista pelo vazio (R19): estava nítida, com o contorno preto; esmaece como o resto do
# Térreo (31% da imagem dela sobre o fundo de logo acima).
def pivotante(img, s=1.0, o=(0.0, 0.0)):
    r = (2360.0, 1367.4, 2523.0, 1373.6)
    jan, reg = SC._reg(img, s, o, r, folga=2)
    fundo = SC._fonte(img, jan, s, (0.0, -5.5))
    a = V.cob([V.ret(*r)], jan, s, o)[..., None]
    return SC._por(img, jan, reg * (1 - a) + (0.69 * fundo + 0.31 * reg) * a)


# Os restos no piso (itens 23 e 21, R23, R34, R37): o rótulo antigo da circulação, as manchas e o desenho fantasma da
# copinha, os pontinhos e o retângulo fantasma do closet 2, o carimbo junto à porta da suíte 1, a folhagem antiga no pé da
# porta de vidro da sala íntima; com a madeira das mesmas fiadas ao lado.
def restos_piso(img, s=1.0, o=(0.0, 0.0)):
    if s > 1.5:                         # na final as letras dos rótulos são finas demais para a mediana: só no 12K
        img = T0._pintas(img, s, o, (2270.0, 611.5, 2330.0, 621.0), lim=10.0)
        img = T0._pintas(img, s, o, (2266.0, 621.0, 2289.0, 642.0), lim=10.0)
    # o rótulo antigo da circulação (pontinhos claros e escuros, traços e o retângulo claro): a mesma fiada 64 à direita
    img = SC._copia(img, s, o, (1797.0, 881.2, 1861.0, 895.0), (64.0, 0.0), lados="lrtb", pena=1.0)
    img = SC._copia(img, s, o, (2098.0, 887.5, 2137.0, 912.0), (46.0, 0.0), lados="lrtb", pena=1.0)
    img = SC._copia(img, s, o, (2160.0, 878.5, 2184.0, 886.5), (-28.0, 0.0), lados="lrtb", pena=1.0)
    img = SC._copia(img, s, o, (2266.5, 668.5, 2288.5, 680.0), (24.0, 0.0), lados="lrt", pena=1.0)
    img = SC._copia(img, s, o, (2212.8, 1249.8, 2223.8, 1260.0), (-12.0, 0.0), lados="lrtb", pena=0.8)
    img = SC._copia(img, s, o, (2114.0, 1543.4, 2146.0, 1548.3), (64.0, 0.0), lados="", pena=0.6)
    return SC._copia(img, s, o, (2146.0, 1543.4, 2177.0, 1548.3), (34.0, 0.0), lados="r", pena=0.8)


def closet_master_resto(img, s=1.0, o=(0.0, 0.0)):
    return SC._copia(img, s, o, (2133.0, 609.6, 2172.0, 617.4), (-45.0, 0.0), lados="lrtb", pena=1.0)


def closet_master_pintas(img, s=1.0, o=(0.0, 0.0)):
    return T0._pintas(img, s, o, (2108.0, 615.0, 2122.0, 640.0), lim=18.0) if s > 1.5 else img


# A rouparia (item 17): o fio escuro que dividia o L do armário liso no canto sai (o armário de logo abaixo).
def rouparia(img, s=1.0, o=(0.0, 0.0)):
    return SC._copia(img, s, o, (2186.5, 744.5, 2214.6, 746.7), (0.0, 3.0), lados="l", pena=1.0)


# Os aparadores (item 11): a faixa cinza-clara entre o aparador da suíte master e a parede vira a borda marrom do piso
# dos lados; a da suíte 4 (com as linhas que corriam além do vidro do banho 4) vira a madeira da mesma fiada ao lado,
# como o topo da parede do banho 4 (os pedaços de bronze e o fio claro).
def aparadores(img, s=1.0, o=(0.0, 0.0)):
    img = _mascara(img, s, o, (1503.0, 880.6, 1634.6, 884.4), lambda r: (_L(r) > 95) & (_croma(r) < 40),
                   modo="cor", cor=SC._cor_amostra(img, s, o, (1489.0, 881.4, 1500.0, 883.8)), dil=0)
    img = SC._copia(img, s, o, (1567.5, 1103.6, 1614.2, 1107.15), (0.0, -4.0), lados="lrt", pena=0.8)
    for x0, x1, dx in ((1519.5, 1567.5, 48.0), (1471.5, 1519.5, 96.0), (1464.0, 1471.5, 103.5)):
        img = SC._copia(img, s, o, (x0, 1104.4, x1, 1107.15), (dx, 0.0), lados="", pena=0.5)
    return img


# O fundo dos aparadores das suítes (item 11): o móvel parava 1,3 a 3,5 unidades antes da parede, e o vão tinha faixas
# claras, um fio dourado e o fio de trás do rack antigo; no PDF o móvel vai até a parede. A parte de trás de cada
# aparador (com a TV) desce até a face da parede: a imagem do próprio móvel deslocada, com a emenda suave só em cima.
APARADORES = {"e": [((1505.6, 874.0, 1631.5, 884.6), 3.5),        # suíte master
                    ((1449.8, 1097.0, 1564.6, 1107.0), 3.0)],     # suíte 4 (o vidro da janela do banho 4 fica)
              "d": [((2333.2, 914.5, 2447.6, 921.9), 1.5),        # suíte 2
                    ((2332.8, 1281.0, 2447.6, 1288.5), 1.3)]}     # suíte 1


def _aparadores_fundo(lado):
    def f(img, s=1.0, o=(0.0, 0.0)):
        for r, dy in APARADORES[lado]:
            img = SC._copia(img, s, o, r, (0.0, -dy), lados="t", pena=1.0)
        return img
    f.__name__ = "aparadores_fundo_" + lado
    return f


aparadores_fundo_e = _aparadores_fundo("e")
aparadores_fundo_d = _aparadores_fundo("d")


# Pontos soltos (itens 40; R1, R23): a mancha ciano na folha da suíte 4, o resto marrom na aresta da parede da suíte 3
# (e o borrão de bronze do banho 3 ali), a mancha escura na quina do sofá e a emenda do tapete da sala íntima. (Os
# pontinhos sob a folha da suíte 2 e os verdes no pé da cama da master ficam: tirá-los cortava a linha da folha e o
# tapete.)
def pontos(img, s=1.0, o=(0.0, 0.0)):
    img = _mascara(img, s, o, (1735.4, 1098.0, 1742.2, 1101.8), lambda r: ((r[..., 0] - r[..., 2]) > -4) | (_L(r) > 185),
                   dil=3)
    img = _mascara(img, s, o, (1572.0, 1312.3, 1602.5, 1316.8), lambda r: _croma(r) > 18, modo="cor", cor=PAREDE)
    img = _mascara(img, s, o, (1916.5, 1260.5, 1925.5, 1269.5), lambda r: _L(r) < 150)
    return SC._copia(img, s, o, (1916.6, 1341.0, 1919.4, 1386.0), (-3.2, 0.0), lados="lrt", pena=0.8)


# Restos miúdos (R23, itens 18 e 40): os pontinhos claros e escuros no piso da sala íntima junto ao aparador; a mancha
# marrom no quartzito do box do banho master; os 2 pontinhos dourados na ponta de parede do vão da suíte master para o
# banho; a linha escura acima do encosto do sofá (o contorno antigo) e a marca marrom na quina de cima à esquerda dele;
# o pedaço de régua da circulação que entrava na suíte 2 pela linha da porta.
def _pintas2(img, s, o, r, lim=14.0):
    """As pintas claras e escuras (px que fogem da mediana em volta) do retângulo r saem (inpaint); só no 12K."""
    if s <= 1.5:
        return img
    jan, reg = SC._reg(img, s, o, r, folga=2)
    u8 = np.clip(reg, 0, 255).astype(np.uint8)
    g = cv2.cvtColor(u8, cv2.COLOR_BGR2GRAY).astype(np.float32)
    k = max(3, int(round(2.5 * s)) | 1)
    m = (np.abs(g - cv2.medianBlur(g.astype(np.uint8), k).astype(np.float32)) > lim).astype(np.uint8)
    m = cv2.dilate(m, np.ones((3, 3), np.uint8)) * (V.cob([V.ret(*r)], jan, s, o) > 0.5).astype(np.uint8)
    if not m.any():
        return img
    out = cv2.inpaint(u8, m, max(2, int(round(1.0 * s))), cv2.INPAINT_TELEA).astype(np.float32)
    return SC._por(img, jan, out)


def sala_pontinhos(img, s=1.0, o=(0.0, 0.0)):
    return _pintas2(img, s, o, (2124.0, 1246.0, 2156.0, 1277.0), lim=9.0)


def box_mancha(img, s=1.0, o=(0.0, 0.0)):
    return _mascara(img, s, o, (1842.0, 721.5, 1847.5, 727.0),
                    lambda r: ((r[..., 2] - r[..., 0]) > 18) & (_L(r) < 215), dil=1)


def vao_suite_pontos(img, s=1.0, o=(0.0, 0.0)):
    return _mascara(img, s, o, (1733.4, 673.0, 1737.0, 677.0),
                    lambda r: ((r[..., 1] - r[..., 0]) > 30) | (_L(r) > 110), modo="cor",
                    cor=SC._cor_amostra(img, s, o, (1734.5, 678.0, 1737.5, 681.0)), dil=1)


def sofa_topo(img, s=1.0, o=(0.0, 0.0)):
    img = SC._copia(img, s, o, (1858.0, 1193.5, 1927.5, 1196.0), (0.0, -3.0), lados="lrt", pena=0.8)
    return _mascara(img, s, o, (1846.0, 1198.0, 1852.5, 1210.0),
                    lambda r: (_L(r) < 140) & ((r[..., 2] - r[..., 0]) > 35), dil=1)


def porta_s2_regua(img, s=1.0, o=(0.0, 0.0)):
    return SC._copia(img, s, o, (2224.8, 857.5, 2229.6, 866.5), (7.0, 0.0), lados="r", pena=1.0)


# As janelas dos banhos 1 e 2 para as suítes (R4): duas placas cinza borradas; viram o vidro das outras janelas internas
# (o do banho 3: a placa clara na metade de dentro da parede, com os fios de cima e de baixo) e a parede cinza no resto.
JANELAS_B = [dict(vao=(2450.8, 674.5, 2492.4, 683.8), vidro=(2450.8, 674.5, 2492.4, 679.5)),
             dict(vao=(2450.8, 1041.2, 2492.4, 1050.4), vidro=(2450.8, 1041.2, 2492.4, 1046.2))]


def janelas_banhos(img, s=1.0, o=(0.0, 0.0)):
    for q in JANELAS_B:
        img = _parede(img, s, o, q["vao"])
        x0, y0, x1, y1 = q["vidro"]
        img = SC._pinta(img, s, o, [q["vidro"]], (162.0, 164.0, 164.0))
        img = SC._pinta(img, s, o, [(x0, y0, x1, y0 + 0.45)], (148.0, 150.0, 150.0))
        img = SC._pinta(img, s, o, [(x0, y1 - 0.45, x1, y1)], (136.0, 138.0, 139.0))
    return img


# As pontas das cortinas junto à parede das suítes 2 e 1 (R22): os pontinhos dourados na face da parede e o branco.
def cortinas_pontas(img, s=1.0, o=(0.0, 0.0)):
    for r in ((2466.0, 681.0, 2489.0, 685.2), (2466.0, 1047.5, 2481.0, 1050.6)):
        img = _mascara(img, s, o, r, lambda g: ((g[..., 2] - g[..., 0]) > 45) & (_L(g) > 110))
    return _mascara(img, s, o, (2479.8, 691.6, 2482.2, 694.4), lambda g: _L(g) > 200)


# ----------------------------------------------------------------------------------------------------------------------
REG_ELEV = (1880.0, 680.0, 2060.0, 870.0)
ITENS = {"bege_restos_s1": (2470.0, 1040.0, 2580.0, 1300.0), "bege_restos_s2": (2470.0, 690.0, 2580.0, 800.0),
         "bege_restos_vg": (1150.0, 520.0, 1260.0, 1545.0),
         "elevador": REG_ELEV, "elevador_tocos": REG_ELEV, "closet_master": (1930.0, 545.0, 2240.0, 725.0),
         "closet_master_resto": (1930.0, 545.0, 2240.0, 725.0), "closet_master_piso": (1930.0, 545.0, 2240.0, 725.0),
         "closet_master_pintas": (1930.0, 545.0, 2240.0, 725.0),
         "chuveiros": (1400.0, 540.0, 2560.0, 1240.0), "correr_master": (1700.0, 590.0, 1790.0, 750.0),
         "vaso_porta": (1720.0, 690.0, 1790.0, 760.0), "x_parede": (1390.0, 520.0, 1470.0, 575.0),
         "claraboia": (1735.0, 770.0, 1840.0, 805.0), "gancho_closet": (2190.0, 680.0, 2240.0, 725.0),
         "bloco_vazio": (2200.0, 1530.0, 2340.0, 1600.0), "vazio_escada": (1890.0, 1040.0, 2200.0, 1130.0),
         "vazio_hall": (2215.0, 1320.0, 2300.0, 1410.0), "pivotante": (2350.0, 1350.0, 2530.0, 1390.0),
         "restos_piso": (1790.0, 600.0, 2340.0, 1560.0), "rouparia": (2170.0, 730.0, 2230.0, 760.0),
         "aparadores": (1450.0, 860.0, 1650.0, 1120.0), "aparadores_fundo_e": (1430.0, 850.0, 1650.0, 1120.0),
         "aparadores_fundo_d": (2310.0, 890.0, 2470.0, 1300.0),
         "sala_pontinhos": (2095.0, 1225.0, 2185.0, 1295.0), "box_mancha": (1815.0, 700.0, 1875.0, 780.0),
         "vao_suite_pontos": (1712.0, 650.0, 1762.0, 700.0), "sofa_topo": (1830.0, 1175.0, 1945.0, 1225.0),
         "porta_s2_regua": (2190.0, 835.0, 2255.0, 885.0), "pontos": (1560.0, 680.0, 2260.0, 1390.0),
         "janelas_banhos": (2440.0, 660.0, 2500.0, 1060.0), "cortinas_pontas": (2455.0, 670.0, 2500.0, 1060.0),
         **{n: (r[0] - 30.0, r[1] - 10.0, r[2] + 30.0, r[3] + 10.0) for n, r in SOLEIRAS.items()}}
ITENS.update(BLOCOS_BEGE)
ORDEM = list(ITENS)
DZS = {PLANTA: DZ}


def _itens():
    return ITENS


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
        regs = {nome: DD._registro(base, cinza, DZ, ITENS[nome]) for nome in nomes}
        boas = [r for n, r in regs.items() if n.startswith("bege_") and r[2] >= 0.99 and abs(r[0] / DZ["s"] - 1) < 0.003]
        if boas:
            sg = float(np.median([r[0] for r in boas]))
            og = (float(np.median([r[1][0] for r in boas])), float(np.median([r[1][1] for r in boas])))
        else:
            sg, og = DZ["s"], (DZ["x0"], DZ["y0"])
        print(f"   {op}: Bege em {len(boas)} blocos bem registrados: escala {sg:.4f}, origem ({og[0]:.2f}, {og[1]:.2f})")
        for nome in nomes:
            sx, org, cc = regs[nome]
            if nome.startswith("bege_"):
                sx, org = sg, og
            im = item(im, nome, sx, org)
            print(f"   {op}: {nome} (registro {cc:.3f}, escala {sx:.3f})")
        Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).save(rel, quality=95, subsampling=0, dpi=dpi)
        del im, cinza


if __name__ == "__main__":
    main(sys.argv[1:] or None)
