r"""Mesure M1 du `L164b` (Fred, DEC-211 proposée) : profil `cProfile` d'un match (graine 0) du moteur courant (dossier
de travail). Rapporte le temps cumulé et les appels de `meeting_point`, `aerial_attack`, `_arrival_s`,
`time_to_reach_s`, `time_to_cover_s`, et le total.

Usage (à la racine du moteur mesuré) : .venv\Scripts\python.exe <chemin>\l164b_profil.py"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.getcwd())
sys.path.insert(1, os.path.join(os.getcwd(), "src"))

import scripts.processus  # noqa: E402,F401

import cProfile  # noqa: E402
import pstats  # noqa: E402
import random  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED  # noqa: E402
from v2engine import match  # noqa: E402

NAMES = ("meeting_point", "aerial_attack", "_arrival_s", "time_to_reach_s", "time_to_cover_s", "reading_point",
         "pass_readers", "simulate_match")

random.seed(AUDIT_SEED + 0)
clubs = load_clubs(CLUBS_PATH, "Ligue 1")
profile = cProfile.Profile()
profile.enable()
match.simulate_match(clubs[0], clubs[1], duration_minutes=90.0)
profile.disable()
stats = pstats.Stats(profile)
for (path, _, name), (_, calls, _, cumulative, _) in stats.stats.items():
    if name in NAMES and "v2engine" in path:
        print(f"{name:18s} {os.path.basename(path):16s} appels {calls:10d}  cumulé {cumulative:8.1f} s")
