"""Casa D Térreo (01/12): o travertino sem os poros cinza do piso antigo, como na Casa C (item 009 da conferência).

Na conferência dos pedidos da Casa D no 12K B, o travertino (Navona marfim, o mesmo da Casa C) do living, do jantar,
do hall e do lavabo ainda tinha os poros e tracinhos cinza do piso antigo, que na Casa C já tinham saído
(`travertino_casac_2611.py`, regra 12: "o travertino uniforme, sem mancha cinza"). Aqui roda a mesma regra na Casa D:
a máscara do piso completada com os buracos pequenos (os poros, claros e quase sem cor) e o piso refeito na mesma
textura, nas mesmas coordenadas e na mesma luz. As letras dos rótulos, as linhas e os pontos pretos, os móveis, os
tapetes e as paredes ficam; não há tracejado sobre o travertino na Casa D (nada a proteger).

Final A e B, prancha e 12K A e B.

  python3 travertino_casad_3011.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import travertino_casac_2611 as T    # noqa: E402

T.PLANTA = "D_Terreo"
T.PROTEGER = []

if __name__ == "__main__":
    T.aplicar()
