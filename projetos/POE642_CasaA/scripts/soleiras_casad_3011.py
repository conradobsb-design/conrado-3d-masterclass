"""Casa D, 01/12: as soleiras no travertino escuro das Casas A e C, nas duas plantas (regra R3 da conferência).

Na conferência das regras gerais no 12K B (`conf_cd/resultado_D_regras.md`, R3: "soleiras: onde tem, na espessura da
parede, travertino mais escuro"), as soleiras da Casa D estavam lisas e claras: no Térreo, chapadas em ≈229,217,202,
quase o tom do travertino do piso (contra o vinílico, pareciam faixas brancas); no Subsolo, no Bege Bahia (≈228,208,181),
que o usuário recusou para soleira ("não é bege bahia"); nas duas, com filetes cinza nas bordas. Aqui cada soleira passa
à pedra das soleiras das Casas A e C (`terreo_casaa_2511g.soleira_trav`, a de `terreo_casac_2611` e
`subsolo_casac_2611b`): a textura do travertino do piso (Navona marfim, `travertino_opcao_2.png`, 1,2 m por quadro,
espelhada, em coordenadas absolutas da imagem) a 84% (≈193,181,165), o veio ao comprido da soleira, sem contorno; de
face a face da parede e de ponta a ponta do vão, com a borda nítida (a cobertura exata do retângulo).

O vão de cada soleira é medido na própria imagem (a final e o 12K foram desenhados à parte e diferem em fração de
unidade): as pontas, onde a faixa do meio da soleira encontra a parede (a face de topo); as faces, nos tocos de parede
das pontas (a parede cinza: a largura que não é parede, somada na janela da borda), dentro de `tol` unidades do valor
de partida (`r`, medido no 12K B); se a medida não fecha (a parede não está dos dois lados da janela), fica o valor de
partida. Os filetes cinza que passavam da face da parede (no 12K, de 0,3 a 1 unidade para fora) viram o piso de logo ao
lado (o mesmo piso deslocado na perpendicular, com a emenda suave só do lado de fora). As folhas das portas que passam
sobre a soleira (as de correr) ficam por cima: dentro da caixa `folhas`, os px da folha (o vidro cinza-azulado e o
contorno preto) não mudam.

As soleiras (todas as portas que têm soleira desenhada; as listas estão nos módulos de cada planta):

- **Térreo** (`soleiras_terreo_casad_3011.py`, 18): suíte master; circulação da esquerda para a sala íntima; suítes 1
  e 2; banhos 1, 2 e 3; as duas do banho master (do closet grande e do closet de 6,32 m²); sala íntima para a
  circulação da direita; as duas de correr do living (para a circulação e para a suíte/escritório); circulação para a
  suíte/escritório; lavabo; a de correr da cozinha para o living; a do hall de entrada para a garagem; DCE e WC DCE.
- **Subsolo** (`soleiras_subsolo_casad_3011.py`, 5): WC DCE, DCE 1, depósito para a escada, sauna e vestiário.

Ficam como estão (não têm soleira desenhada; não se cria soleira onde não há): a pivotante da entrada principal (o
travertino do hall segue até o living), a porta do living para a garagem (o granito da garagem entra no vão), as do
louceiro, da despensa, da passagem para a área de serviço e da área descoberta (o granito segue), as passagens dos
closets das suítes, as portas internas do banho gourmet e do vestiário, a porta dupla do depósito do Subsolo, a ligação
da academia com a antessala da sauna ("aqui não tem soleira, somente o vinílico"), o elevador, os vidros e as janelas
(os peitoris não mudam).

Final A e B, prancha e 12K A e B de cada planta (pelo registro local de cada soleira).

  python3 soleiras_casad_3011.py            # as duas plantas
  python3 soleiras_terreo_casad_3011.py [soleiras]
  python3 soleiras_subsolo_casad_3011.py [soleiras]
"""
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vetor_2511 as V                           # noqa: E402
import terreo_casaa_2511g as G                   # noqa: E402
import terreo_casaa_2511d as D                   # noqa: E402
import travertino_terreo_casaa_2511 as TV        # noqa: E402

PX_M = 59.7059
PEDRA = dict(escurecer=0.84)                     # a pedra das soleiras das Casas A e C (`G.SOLEIRA_T`, sem contorno)
MEDIDA = dict(tol=1.4, toco=(0.8, 3.0), fio=(1.0, 1.0), desloc=1.6, pena=0.5)
_TEX = {}


# ----------------------------------------------------------------------------------------------------------------------
# auxiliares (tudo em unidades da planta)
def _janela(img, s, o, r, folga=0):
    jan = V.janela(img, r, s, o, folga=folga)
    X0, Y0, X1, Y1 = jan
    return jan, img[Y0:Y1, X0:X1].astype(np.float32)


def _gravar(img, jan, reg):
    X0, Y0, X1, Y1 = jan
    img[Y0:Y1, X0:X1] = np.clip(np.round(reg), 0, 255).astype(np.uint8)
    return img


def _pedra(jan, s, giro):
    """O travertino do piso a 84% na janela (o mesmo de `terreo_casaa_2511d.piso_tt`: a textura espelhada de 1,2 m em
    coordenadas absolutas da imagem; `giro`: o veio na vertical da planta)."""
    lado = int(round(TV.PISO["m"] * PX_M * s))
    k = (lado, giro)
    if k not in _TEX:
        _TEX[k] = D._tex(TV.PISO["textura"], lado) if giro else TV.tex_tile(TV.PISO["textura"], lado)
    X0, Y0, X1, Y1 = jan
    return TV.textura_em(_TEX[k], np.arange(X0, X1), np.arange(Y0, Y1)) * PEDRA["escurecer"]


def _parede(reg):
    """A parede cinza (≈80) e o preto das quinas: escura e sem cor (o filete cinza da soleira, de 100 para cima, não)."""
    L = reg.mean(2)
    cr = reg.max(2) - reg.min(2)
    return ((L < 100) & (cr < 26)).astype(np.float32)


def _folha(reg):
    """Os px de uma folha de porta: o vidro e o alumínio (cinza-azulados, sem o bege) e o contorno preto."""
    b, r = reg[..., 0], reg[..., 2]
    L = reg.mean(2)
    return (L < 95) | ((b - r > -6) & (L > 95))


def _borda(f, pos, passo, de_dentro):
    """A posição da borda numa janela de px (frações `f` de 'dentro' por px, posições `pos` dos centros): o começo da
    janela mais a soma das frações (de_dentro: o primeiro px é 'dentro'; senão, o último). None se a janela não tem
    'dentro' de um lado e 'fora' do outro."""
    if len(f) < 3:
        return None
    a, b = f[0], f[-1]
    if de_dentro and a >= 0.75 and b <= 0.25:
        return pos[0] - passo / 2 + f.sum() * passo
    if not de_dentro and a <= 0.25 and b >= 0.75:
        return pos[-1] + passo / 2 - f.sum() * passo
    return None


def _medir_v(reg, xs, ys, r, q, s):
    """O vão de uma soleira em pé (o comprido em y): (x0, y0, x1, y1) medido na imagem, a partir de r."""
    x0, y0, x1, y1 = r
    tol = max(q.get("tol", MEDIDA["tol"]), 3.0 / s)
    P = _parede(reg)
    passo = 1.0 / s
    w = x1 - x0
    # as pontas: a parede na faixa do meio da soleira
    meio = (xs > x0 + 0.3 * w) & (xs < x1 - 0.3 * w)
    fy = P[:, meio].mean(1)
    pontas = q.get("pontas", "ab")
    n0, n1 = y0, y1
    if "a" in pontas:
        j = (ys >= y0 - tol) & (ys <= y0 + tol)
        v = _borda(fy[j], ys[j], passo, True)
        n0 = v if v is not None else y0
    if "b" in pontas:
        j = (ys >= y1 - tol) & (ys <= y1 + tol)
        v = _borda(fy[j], ys[j], passo, False)
        n1 = v if v is not None else y1
    # as faces: nos tocos de parede das pontas
    t0, t1 = q.get("toco", MEDIDA["toco"])
    esq, dir_ = [], []
    for lado in q.get("tocos", "ab"):
        faixa = (ys > n0 - t1) & (ys < n0 - t0) if lado == "a" else (ys > n1 + t0) & (ys < n1 + t1)
        if faixa.sum() < 2:
            continue
        fx = P[faixa].mean(0)
        j = (xs >= x0 - tol) & (xs <= x0 + tol)
        v = _borda(1 - fx[j], xs[j], passo, True)       # de fora (o piso) para dentro (a parede)
        if v is not None:
            esq.append(v)
        j = (xs >= x1 - tol) & (xs <= x1 + tol)
        v = _borda(1 - fx[j], xs[j], passo, False)
        if v is not None:
            dir_.append(v)
    m0 = float(np.mean(esq)) if esq else x0
    m1 = float(np.mean(dir_)) if dir_ else x1
    return m0, n0, m1, n1


def _medir(img, s, o, r, q):
    """O vão medido (x0, y0, x1, y1), para as soleiras em pé e as deitadas (pela transposta)."""
    x0, y0, x1, y1 = r
    tol = max(q.get("tol", MEDIDA["tol"]), 3.0 / s)
    m = tol + MEDIDA["toco"][1] + 1.0
    jan, reg = _janela(img, s, o, (x0 - m, y0 - m, x1 + m, y1 + m))
    xs, ys = V.coords(jan, s, o)
    if (y1 - y0) >= (x1 - x0):
        return _medir_v(reg, xs, ys, r, q, s)
    a, b, c, d = _medir_v(reg.transpose(1, 0, 2), ys, xs, (y0, x0, y1, x1), q, s)
    return b, a, d, c


def _fonte(img, jan, s, d):
    """A janela da imagem deslocada d = (dx, dy) unidades (px inteiros), com a borda repetida fora da imagem."""
    X0, Y0, X1, Y1 = jan
    dx, dy = int(round(d[0] * s)), int(round(d[1] * s))
    H, W = img.shape[:2]
    yy = np.clip(np.arange(Y0, Y1) + dy, 0, H - 1)
    xx = np.clip(np.arange(X0, X1) + dx, 0, W - 1)
    return img[yy[:, None], xx[None, :]].astype(np.float32)


def soleira(img, s, o, q):
    """A soleira de q["r"] (medida na imagem) no travertino escuro; os filetes de fora das faces viram o piso do lado;
    as folhas por cima (q["folhas"]) ficam."""
    x0, y0, x1, y1 = _medir(img, s, o, q["r"], q)
    if os.environ.get("SOLEIRAS_MEDIDA"):
        print("   vão medido", tuple(round(v, 2) for v in (x0, y0, x1, y1)), "de", q["r"])
    em_pe = (y1 - y0) >= (x1 - x0)
    fio = q.get("fio", MEDIDA["fio"])[0 if s < 1.5 else 1]
    d = fio + MEDIDA["desloc"]
    folhas = q.get("folhas", ())
    m = fio + d + 2.0
    jan, reg = _janela(img, s, o, (x0 - m, y0 - m, x1 + m, y1 + m), folga=1)
    manter = np.zeros(reg.shape[:2], np.float32)
    if folhas:
        zona = V.cob([V.ret(*f) for f in folhas], jan, s, o)
        manter = zona * _folha(reg)
    # os filetes de fora das faces: o piso de logo ao lado, deslocado na perpendicular
    if fio > 0:
        for lado in q.get("lados_fio", "ab"):
            if em_pe:
                faixa = (x0 - fio, y0, x0, y1) if lado == "a" else (x1, y0, x1 + fio, y1)
                desl = (-d, 0.0) if lado == "a" else (d, 0.0)
                aberto = "l" if lado == "a" else "r"
            else:
                faixa = (x0, y0 - fio, x1, y0) if lado == "a" else (x0, y1, x1, y1 + fio)
                desl = (0.0, -d) if lado == "a" else (0.0, d)
                aberto = "t" if lado == "a" else "b"
            a = G._pena(jan, s, o, faixa, aberto, MEDIDA["pena"]) * (1 - manter)
            reg = reg * (1 - a[..., None]) + _fonte(img, jan, s, desl) * a[..., None]
    # a pedra, de face a face e de ponta a ponta
    a = V.cob([V.ret(x0, y0, x1, y1)], jan, s, o) * (1 - manter)
    reg = reg * (1 - a[..., None]) + _pedra(jan, s, em_pe) * a[..., None]
    return _gravar(img, jan, reg)


def main():
    import soleiras_terreo_casad_3011 as ST
    import soleiras_subsolo_casad_3011 as SS
    ST.main()
    SS.main()


if __name__ == "__main__":
    main()
