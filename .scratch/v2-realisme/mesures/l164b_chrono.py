r"""Chronométrage du `L164b` (C5) : un match (graine `--graine`), un processus, sans profilage, moteur du dossier courant ;
`--sans-elagage` remplace `movement.reaches_by` et `occasion._arrives_by` par le calcul exact (comparaison de durée).

Usage (à la racine du moteur mesuré) : .venv\Scripts\python.exe <chemin>\l164b_chrono.py [--graine 0] [--sans-elagage]"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.getcwd())
sys.path.insert(1, os.path.join(os.getcwd(), "src"))

import scripts.processus  # noqa: E402,F401

import argparse  # noqa: E402
import random  # noqa: E402
import time  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import match  # noqa: E402

parser = argparse.ArgumentParser()
parser.add_argument("--graine", type=int, default=0)
parser.add_argument("--sans-elagage", action="store_true")
args = parser.parse_args()
if args.sans_elagage:
    from v2engine import anticipation, occasion
    from v2engine.movement import time_to_reach_s
    anticipation.reaches_by = lambda p, point, t: time_to_reach_s(p, point) <= t
    occasion._arrives_by = lambda p, point, t: occasion._arrival_s(p, point) <= t
i = args.graine
random.seed(AUDIT_SEED + i)
clubs = load_clubs(CLUBS_PATH, "Ligue 1")
t0 = time.perf_counter()
trace = match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=90.0)
print(f"graine {i} {'sans élagage' if args.sans_elagage else 'avec élagage'} : {time.perf_counter() - t0:.1f} s ; "
      f"empreinte {fingerprint(trace)}")
