"""Déterminisme : 18 matchs rejoués sans sonde, empreintes comparées au relevé de `l57_sonde.py` donné en argument (second argument : première graine, 0 par défaut)."""
import json
import random
import sys
from concurrent.futures import ProcessPoolExecutor

import l57_sonde as s


def play(i):
    clubs = s.load_clubs(s.CLUBS_PATH, "Ligue 1")
    random.seed(s.AUDIT_SEED + i)
    return i, s.fingerprint(s.match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)],
                                                   duration_minutes=90.0))


if __name__ == "__main__":
    ref = {r["match"]: r["empreinte"] for r in json.load(open(sys.argv[1], encoding="utf-8"))["matchs"]}
    first = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    with ProcessPoolExecutor(18) as pool:
        got = list(pool.map(play, range(first, first + 18)))
    print("sans sonde, seconde exécution :", sum(ref[i] == f for i, f in got), "sur 18")
