"""Vérification à la main de 10 épisodes de mêlée (5 moteur, match 0 ; 5 réels) — L23c, DEC-185."""
import sys, json, random
sys.path.insert(0, "C:/simulafoot")
import scripts.processus  # noqa
from v2engine import match
from v2engine.geometry import Vec2
sys.path.insert(0, "C:/simulafoot/src")
from scripts.mesure_valeur_conduites import AUDIT_SEED
from ligue1sim.season import CLUBS_PATH
from ligue1sim.clubs import load_clubs

T = [1512.1, 5864.1, 699.7, 2621.4, 1244.0]
want = {round(t + k * 0.1, 1) for t in T for k in range(-1, 25)}
log = {}
def obs(now, players, ball, scoring):
    t = round(now, 1)
    if t in want:
        at = ball.position
        d = sorted((round(p.position.distance_to(at), 2), p.name, p.team, p.poste) for p in players if p.poste != "GK")
        log[t] = (ball.holder, ball.restart, [x for x in d if x[0] < 2.5])
random.seed(AUDIT_SEED)
clubs = load_clubs(CLUBS_PATH, "Ligue 1")
tr = match.simulate_match(clubs[0], clubs[1], duration_minutes=90.0, observer=obs)
for t in T:
    print("== moteur t0", t)
    for k in range(-1, 22):
        u = round(t + k * 0.1, 1)
        if u not in log: continue
        h, rs, d = log[u]
        n2 = sum(1 for x in d if x[0] < 2.0)
        print(f"  {u:7.1f} porteur={h} arret={rs} n<2m={n2} ", [(x[0], x[1], x[2]) for x in d])
        if k > 0 and n2 < 3: break
    evs = [(round(e.minute * 60, 1), e.kind, getattr(e, 'player', None)) for e in tr.events if t - 0.2 <= e.minute * 60 <= t + 2.5]
    print("  événements :", evs)
