"""Chrono et empreinte (sha256, même forme que v2-realisme/mesures/15a1-empreinte.py) de matchs V2 à graine d'audit + k,
chargements hors chrono (ticket acceleration-v2/01a). Usage, depuis la racine : PYTHONPATH=. uv run python
.scratch/acceleration-v2/mesures/chrono-empreinte.py 90 0 1 2 3"""
import hashlib, random, sys, time
from scripts.measure_v2 import AUDIT_SEED, TICK_S
from ligue1sim.season import CLUBS_PATH
from ligue1sim.clubs import load_clubs
from ligue1sim.lineup import pick_best_formation
from v2engine import match
clubs = load_clubs(CLUBS_PATH, "Ligue 1")
pick_best_formation(clubs[0])  # chargements hors chrono
mins = float(sys.argv[1])
for k in map(int, sys.argv[2:]):
    random.seed(AUDIT_SEED + k)
    h = hashlib.sha256()
    def observer(now_s, players, ball, scoring_team):
        h.update(repr((round(now_s, 6), ball.position, ball.z, ball.vz, ball.holder, scoring_team,
                       [(p.name, p.position, p.velocity) for p in players])).encode())
    t = time.perf_counter()
    tr = match.simulate_match(clubs[(2*k) % len(clubs)], clubs[(2*k+1) % len(clubs)], duration_minutes=mins,
                              tick_seconds=TICK_S, observer=observer)
    dt = time.perf_counter() - t
    h.update(repr((tr.home_goals, tr.away_goals, len(tr.events), len(tr.receptions))).encode())
    print(k, f"{tr.home_goals}-{tr.away_goals}", h.hexdigest()[:16], f"{dt:.1f}s", flush=True)
