"""Leviers du `L207` (essais exploratoires, jamais une règle proposée) : la distance à laquelle la dernière ligne croit le porteur adverse gêné, changée dans le
seul processus de mesure. `PRESSED_M` : la ligne monte de 5 m en dessous ; `FREE_M` : elle recule de 5 m au-delà ; la couverture de la profondeur ne joue
qu'au-dessus de `PRESSED_M`.

  python l207_leviers.py LEVIER jouer|reunir ...        (suite : arguments de `l106_releves.py`)"""
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]
SEUILS = {"aucun": (3.0, 9.0), "gene": (0.0, 5.0), "tacle": (1.5, 9.0), "tacle5": (1.5, 5.0)}
if __name__ == "__main__":
    from v2engine import bloc
    assert (bloc.PRESSED_M, bloc.FREE_M) == SEUILS["aucun"]
    bloc.PRESSED_M, bloc.FREE_M = SEUILS[sys.argv.pop(1)]
    sys.argv[0] = os.path.join(HERE, "l106_releves.py")
    runpy.run_path(sys.argv[0], run_name="__main__")
