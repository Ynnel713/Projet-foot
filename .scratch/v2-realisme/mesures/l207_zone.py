"""Distance du défenseur le plus proche du porteur selon la distance au but défendu (ticket v2-realisme/L207) : 20 vrais matchs (SkillCorner) ou nos matchs, mêmes
calculs. Toutes les 0,5 s d'une possession d'un joueur de champ. Lecture seule.

  python l207_zone.py reel | nous DEBUT N"""
import math
import random
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from scripts import sonde_espace_receveur as se

ZONES = (0, 12, 18, 25, 35, 50, 70, 105)


def ligne(men, who, age):
    """(distance au but, défenseur le plus proche, le plus proche entre lui et le but, défenseurs entre lui et le but à 5 m de la droite, âge de la possession)."""
    me = men[who]
    gx = 105.0 if me.team == "home" else 0.0
    wx, wy = gx - me.x, 34.0 - me.y
    reach = math.hypot(wx, wy)
    near, front, corridor = 99.0, 99.0, 0
    for m in se.rivals(men, me.team).values():
        ox, oy = m.x - me.x, m.y - me.y
        d, along = math.hypot(ox, oy), (ox * wx + oy * wy) / max(reach, 1e-6)
        near = min(near, d)
        if along > 0.0:
            front = min(front, d)
            corridor += along < reach and abs(ox * wy - oy * wx) / max(reach, 1e-6) <= 5.0
    return reach, near, front, corridor, age


def reel(match_id):
    from scripts import suivi_reel as sr
    frames = {f.number: {p.id: se.Man(p.team, p.x, p.y, p.role == "GK", p.detected) for p in f.players} for f in sr.read_skillcorner(match_id)}
    rows = []
    for a in se.possessions(match_id):
        who, start = a["player_id"], int(a["frame_start"])
        if not se.after_stoppage(a):
            rows += [ligne(frames[n], who, (n - start) / 10.0) for n in range(start, int(a["frame_end"]) + 1, 5)
                     if who in frames.get(n, {}) and not frames[n][who].keeper and len(se.rivals(frames[n], frames[n][who].team)) >= 8]
    return np.array(rows, float)


def nous(i):
    from ligue1sim.clubs import load_clubs
    from ligue1sim.season import CLUBS_PATH
    from scripts.mesure_valeur_conduites import AUDIT_SEED
    from v2engine import match
    clubs, rows, state = load_clubs(CLUBS_PATH, "Ligue 1"), [], [None, 0]

    def watch(now_s, players, ball, scoring_team):
        if ball.restart is not None or scoring_team is not None or ball.holder is None:
            state[0] = None
            return
        if ball.holder != state[0]:
            state[:] = [ball.holder, 0]
        if state[1] % 5 == 0:
            men = se.photo(players)
            if not men[ball.holder].keeper:
                rows.append(ligne(men, ball.holder, state[1] / 10.0))
        state[1] += 1
    random.seed(AUDIT_SEED + i)
    match.simulate_match(clubs[2 * i % len(clubs)], clubs[(2 * i + 1) % len(clubs)], observer=watch)
    return np.array(rows, float)


def play(i):
    """Sonde `zone` de `l106_releves.py` : par zone, instants (0,5 s après la prise ou plus), à 2 m ou moins, personne devant, somme des distances devant."""
    t = nous(i)
    t = t[t[:, 4] >= 0.5]
    out = []
    for a, b in zip(ZONES, ZONES[1:]):
        r = t[(t[:, 0] >= a) & (t[:, 0] < b)]
        out.append([len(r), int((r[:, 1] <= 2.0).sum()), int((r[:, 3] == 0).sum()), round(float(np.minimum(r[:, 2], 15.0).sum()), 2)])
    return {"graine": i, "zones": out}


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        if sys.argv[1] == "reel":
            from scripts import suivi_reel as sr
            games = list(pool.map(reel, sr.skillcorner_ids()))
        else:
            games = list(pool.map(nous, range(int(sys.argv[2]), int(sys.argv[2]) + int(sys.argv[3]))))
    t = np.vstack(games)
    print(f"{sys.argv[1]}, {len(games)} matchs, {len(t)} instants ; distance au but | instants par match | défenseur le plus proche, médiane (quarts) | devant, médiane | part à 2 m ou moins | personne devant (5 m)")
    for a, b in zip(ZONES, ZONES[1:]):
        r = t[(t[:, 0] >= a) & (t[:, 0] < b) & (t[:, 4] >= 0.5)]
        q = np.percentile(r[:, 1], (50, 25, 75))
        print(f"  {a:3d}-{b:3d} m | {len(r) / len(games):6.1f} | {q[0]:5.2f} ({q[1]:.2f}-{q[2]:.2f}) | {np.median(r[:, 2]):5.2f} | {100 * np.mean(r[:, 1] <= 2.0):4.0f} % | {100 * np.mean(r[:, 3] == 0):4.0f} %")
