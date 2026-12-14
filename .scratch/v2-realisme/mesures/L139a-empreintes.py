r"""Ticket L139a : empreintes des matchs 0 à 2 du banc SANS la sonde `L139a-sonde.py` (même graine, même pas, même
observateur vide), à comparer à celles que la sonde imprime : identiques, la sonde ne change pas le jeu.
Utilisation : `$env:PYTHONHASHSEED=0; .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L139a-empreintes.py`."""
import random
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, ".")


def one(i):
    from ligue1sim.clubs import load_clubs
    from scripts.measure_v2 import AUDIT_SEED, CLUBS_PATH, TICK_S
    from scripts.mesure_passes_contrees import fingerprint
    from v2engine import match

    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    random.seed(AUDIT_SEED + i)
    home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
    trace = match.simulate_match(home, away, duration_minutes=90.0, tick_seconds=TICK_S, observer=lambda *a: None)
    return i, fingerprint(trace)[:16]


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as pool:
        for i, empreinte in pool.map(one, range(3)):
            print(i, empreinte)
