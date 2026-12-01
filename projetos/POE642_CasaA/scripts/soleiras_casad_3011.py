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
unidade): as pontas (`pontas`), onde a faixa do meio da soleira encontra a parede (a face de topo); as faces, nos tocos
de parede das pontas (`tocos`; a parede cinza, ≈80: a largura que não é parede, somada na janela da borda), dentro de
`tol` unidades do valor de partida (`r`, medido no 12K B); se a medida não fecha (a parede não está dos dois lados da
janela: um toco que é parede atravessada, ou mais largo que o vão), fica o valor de partida. Na final, as quatro
bordas vão ao px inteiro (nítidas). Os filetes cinza, a beira clara e a sombra do contorno antigo que passavam da face
da parede (até `fio_max`, medidos pelo perfil perpendicular contra o piso de 3 a 5 unidades da face, ou `fio_fixo`)
viram o piso de logo depois deles (o mesmo piso deslocado na perpendicular, com a emenda suave só do lado de fora; nas
linhas em que esse piso traz px de letra de um rótulo vizinho, outro deslocamento sem eles). As folhas das portas que
passam sobre a soleira ou correm junto dela (as de correr) ficam por cima: dentro da caixa `folhas`, os px da folha (o
vidro cinza-azulado e o contorno preto) não mudam; `intacto`: caixas em que os filetes não mexem (a ponta de uma folha
pendurada); `trecho`: só um trecho de um lado recebe o piso; `ate_parede`: numa ponta em que a face de topo tem um
dente, a pedra segue até a parede nos px que não são parede.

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
MEDIDA = dict(tol=1.4, toco=(0.8, 3.0), fio=(1.0, 0.5), fio_max=2.5, alcance=5.0, dif=10.0, desloc=1.6,
              pena=0.5, letra=(45.0, 28.0),
              fio_alt=[(1.5, 0.0), (3.0, 0.0), (0.0, 4.0), (0.0, -4.0), (1.5, 8.0), (1.5, -8.0), (0.0, 12.0),
                       (0.0, -12.0)])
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
    cr = reg.max(2) - reg.min(2)
    return ((L < 95) & (cr < 25)) | ((b - r > -6) & (L > 95))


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


def _fio(img, s, o, r, lado, em_pe, fio_max=None):
    """A largura (unidades) da faixa de fora da face do `lado` ('a': à esquerda ou acima; 'b': à direita ou abaixo)
    que não é o piso de logo depois dela: o filete cinza, a beira clara ou a sombra do contorno antigo. O perfil
    perpendicular (a mediana ao longo da soleira, sem as pontas) é comparado com o piso de 3 a 5 unidades da face; a
    faixa vai até onde o perfil volta ao piso, entre `fio` (o mínimo, final e 12K) e `fio_max`."""
    x0, y0, x1, y1 = r
    al = MEDIDA["alcance"]
    if em_pe:
        h = y1 - y0
        caixa = (x0 - al, y0 + 0.15 * h, x0, y1 - 0.15 * h) if lado == "a" else (x1, y0 + 0.15 * h, x1 + al, y1 - 0.15 * h)
    else:
        w = x1 - x0
        caixa = (x0 + 0.15 * w, y0 - al, x1 - 0.15 * w, y0) if lado == "a" else (x0 + 0.15 * w, y1, x1 - 0.15 * w, y1 + al)
    jan, reg = _janela(img, s, o, caixa)
    xs, ys = V.coords(jan, s, o)
    perfil = np.median(reg, axis=0 if em_pe else 1)
    pos = xs if em_pe else ys
    face = (x0 if em_pe else y0) if lado == "a" else (x1 if em_pe else y1)
    dist = (face - pos) if lado == "a" else (pos - face)
    ordem = np.argsort(dist)
    dist, perfil = dist[ordem], perfil[ordem]
    ref = np.median(perfil[(dist > 3.0) & (dist < al)], axis=0)
    fora = np.linalg.norm(perfil - ref[None], axis=1) > MEDIDA["dif"]
    ext = 0.0
    for k in range(len(dist) - 1):
        if not fora[k] and not fora[k + 1]:
            break
        ext = dist[k] + 0.5 / s
    minimo = MEDIDA["fio"][0 if s < 1.5 else 1]
    return float(np.clip(ext + 0.25, minimo, fio_max or MEDIDA["fio_max"]))


def _fonte_fio(img, jan, s, o, faixa, em_pe, sinal, d):
    """O piso que cobre a faixa de um filete: a imagem deslocada d unidades para fora (na perpendicular); nas linhas
    da faixa (ao longo da soleira) em que esse piso tem um px muito diferente do piso mediano (uma letra de rótulo,
    um risco), outro deslocamento (mais longe ou ao longo da soleira) sem ele."""
    cands = [(0.0, 0.0)] + [tuple(c) for c in MEDIDA["fio_alt"]]
    fontes = [_fonte(img, jan, s, (sinal * (d + p), a) if em_pe else (a, sinal * (d + p))) for p, a in cands]
    xs, ys = V.coords(jan, s, o)
    if em_pe:
        sel = (xs > faixa[0] - 0.5 / s) & (xs < faixa[2] + 0.5 / s)
        fx = [f[:, sel] for f in fontes]
    else:
        sel = (ys > faixa[1] - 0.5 / s) & (ys < faixa[3] + 0.5 / s)
        fx = [f[sel].transpose(1, 0, 2) for f in fontes]
    if not sel.any():
        return fontes[0]
    ref = np.median(fx[0].reshape(-1, 3), axis=0)

    def letra(f):
        """Os px de letra: sem cor (o cinza, o preto e o branco dos rótulos) e longe do tom do piso."""
        return ((f.max(2) - f.min(2)) < MEDIDA["letra"][0]) & (np.abs(f.mean(2) - ref.mean()) > MEDIDA["letra"][1])
    custo = np.stack([letra(f).sum(1) for f in fx])                                 # (candidatos, linhas)
    escolha = np.where(custo[0] == 0, 0, np.argmin(custo, axis=0))
    out = fontes[0].copy()
    for k in range(1, len(fontes)):
        m = escolha == k
        if m.any():
            if em_pe:
                out[m] = fontes[k][m]
            else:
                out[:, m] = fontes[k][:, m]
    return out


def soleira(img, s, o, q):
    """A soleira de q["r"] (medida na imagem) no travertino escuro; os filetes de fora das faces viram o piso do lado;
    as folhas por cima (q["folhas"]) ficam."""
    x0, y0, x1, y1 = _medir(img, s, o, q["r"], q)
    if s < 1.5:                                     # na final, as bordas no px inteiro (nítidas)
        x0, y0, x1, y1 = (float(np.round(v)) for v in (x0, y0, x1, y1))
    em_pe = (y1 - y0) >= (x1 - x0)
    lados = q.get("lados_fio", "ab")
    fixo = q.get("fio_fixo", {})                    # a largura dada (unidades), sem medir
    fios = {lado: fixo[lado] if lado in fixo else _fio(img, s, o, (x0, y0, x1, y1), lado, em_pe, q.get("fio_max"))
            for lado in lados}
    if os.environ.get("SOLEIRAS_MEDIDA"):
        print("   vão medido", tuple(round(float(v), 2) for v in (x0, y0, x1, y1)), "de", q["r"],
              "fios", {k: round(v, 2) for k, v in fios.items()})
    m = max(list(fios.values()) + [0.0]) * 2 + MEDIDA["desloc"] + 2.0
    jan, reg = _janela(img, s, o, (x0 - m, y0 - m, x1 + m, y1 + m), folga=1)
    manter = np.zeros(reg.shape[:2], np.float32)
    if q.get("folhas"):
        manter = V.cob([V.ret(*f) for f in q["folhas"]], jan, s, o) * _folha(reg)
    intacto = V.cob([V.ret(*f) for f in q["intacto"]], jan, s, o) if q.get("intacto") else 0.0   # os filetes não entram
    # os filetes de fora das faces: o piso de logo depois deles, deslocado na perpendicular
    for lado, fio in fios.items():
        d = fio + MEDIDA["desloc"]
        t0, t1 = q.get("trecho", {}).get(lado, (None, None))        # só um trecho do lado (ao longo da soleira)
        if em_pe:
            t0, t1 = max(y0, t0 or y0), min(y1, t1 or y1)
            faixa = (x0 - fio, t0, x0, t1) if lado == "a" else (x1, t0, x1 + fio, t1)
            aberto = "l" if lado == "a" else "r"
        else:
            t0, t1 = max(x0, t0 or x0), min(x1, t1 or x1)
            faixa = (t0, y0 - fio, t1, y0) if lado == "a" else (t0, y1, t1, y1 + fio)
            aberto = "t" if lado == "a" else "b"
        a = G._pena(jan, s, o, faixa, aberto, MEDIDA["pena"]) * (1 - manter) * (1 - intacto)
        sinal = -1.0 if lado == "a" else 1.0
        reg = reg * (1 - a[..., None]) + _fonte_fio(img, jan, s, o, faixa, em_pe, sinal, d) * a[..., None]
    # a pedra, de face a face e de ponta a ponta; nas pontas de `ate_parede`, a pedra segue além da ponta medida até a
    # parede (onde a face de topo tem um dente), só nos px que não são parede
    a = V.cob([V.ret(x0, y0, x1, y1)], jan, s, o)
    for lado, ext in q.get("ate_parede", {}).items():
        if em_pe:
            z = (x0, y0 - ext, x1, y0) if lado == "a" else (x0, y1, x1, y1 + ext)
        else:
            z = (x0 - ext, y0, x0, y1) if lado == "a" else (x1, y0, x1 + ext, y1)
        L = reg.mean(2)
        cr = reg.max(2) - reg.min(2)
        livre = 1 - np.clip((125.0 - L) / 45.0, 0, 1) * (cr < 30)
        a = np.clip(a + V.cob([V.ret(*z)], jan, s, o) * livre, 0, 1)
    a = a * (1 - manter)
    reg = reg * (1 - a[..., None]) + _pedra(jan, s, em_pe) * a[..., None]
    return _gravar(img, jan, reg)


def main():
    import soleiras_terreo_casad_3011 as ST
    import soleiras_subsolo_casad_3011 as SS
    ST.main()
    SS.main()


if __name__ == "__main__":
    main()
