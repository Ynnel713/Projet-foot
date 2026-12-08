r"""Déterminisme du lot L40b : empreinte (score, tirs, fautes, remises, hors-jeu) de trois matchs du banc, graine fixée,
et passes en profondeur jouées. Lancer deux fois et comparer. Utilisation :
`.venv\Scripts\python.exe .scratch\v2-collectif\mesures\L40b-empreintes.py`."""
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, ".")


def one(i):
    from scripts.mesure_passes_contrees import play
    result = play(i, probe=False)
    return i, result["empreinte"][:16], result["buts"]


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as pool:
        for i, empreinte, buts in pool.map(one, range(3)):
            print(i, empreinte, buts)
