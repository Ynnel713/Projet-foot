"""Empreinte d'un match V2 à graine fixée (positions de chaque tick enregistré, score). Argument : 'sans09f' neutralise
le 09f (aucun rôle ne reste haut) pour vérifier que le 13a seul ne change rien."""
import hashlib
import random
import sys

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from v2engine import bloc, match

if len(sys.argv) > 1 and sys.argv[1] == "sans09f":
    bloc.STAY_HIGH_ROLES = frozenset()
clubs = load_clubs(CLUBS_PATH, "Ligue 1")
for k in range(2):
    random.seed(20260923 + k)
    t = match.simulate_match(clubs[2 * k], clubs[2 * k + 1], duration_minutes=15.0)
    h = hashlib.sha256()
    for tick in t.ticks:
        for p in tick.players:
            h.update(f"{p.position.x:.6f},{p.position.y:.6f};".encode())
    h.update(f"{t.home_goals}-{t.away_goals}".encode())
    print(k, h.hexdigest()[:16], t.home_goals, t.away_goals)
