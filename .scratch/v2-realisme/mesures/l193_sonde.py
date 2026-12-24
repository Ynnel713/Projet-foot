r"""L193 (diagnostic de D-76, mesure seule) : passes au pied au sol du jeu courant, adversaires au départ, premier contact.

Enveloppes sans aucun tirage de `match._execute`, `match._ball_contacts`, `match.attempt_control`, `match._play_restart` :
la fonction réelle est appelée à l'identique. Une ligne par passe, dans le repère de la passe (origine : passeur ; axe :
vers le receveur visé, à sa place au départ) ; tous les adversaires et coéquipiers, dans l'ordre des joueurs. Contact : instant d'entrée
dans la portée (même calcul que le moteur), distance au point de départ, portée appliquée, lecteur ou non.

  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l193_sonde.py 100 --processus 18 --json <f.json>"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path[:0] = [ROOT, os.path.join(ROOT, "src")]

import scripts.processus  # noqa: E402,F401  (en premier : un seul fil de calcul, L159)

import argparse  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import random  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.possession import (IDEAL_ARRIVAL_MPS, _speed_cap_mps, dosage_quality, pass_success_probability,  # noqa: E402
                                 pass_travel_s, pressure)

NAMES = ("_execute", "_ball_contacts", "attempt_control", "_play_restart")


def frame(sx, sy, ex, ey):
    """Longueur de la passe et changement de repère : point -> (avancée, écart signé)."""
    d = math.hypot(ex - sx, ey - sy)
    ux, uy = ((ex - sx) / d, (ey - sy) / d) if d > 1e-9 else (1.0, 0.0)
    return d, lambda x, y: ((x - sx) * ux + (y - sy) * uy, (x - sx) * uy - (y - sy) * ux)


def tous(points):
    return [[round(a, 2), round(g, 2)] for a, g in points]


class Probe:
    def __init__(self):
        self.rows, self.open, self.restart, self.hits = [], None, False, {}

    def close(self, how):
        if self.open is not None:
            self.open["issue"] = how
            for k in ("start", "team", "receiver", "noms", "idéal"):
                del self.open[k]
            self.open = None

    def execute(self, real):
        def wrapped(ball, holder, action, players, rivals, goal, keeper, now_s, set_piece, *args, **kwargs):
            lost = kwargs.get("lost", args[2] if len(args) > 2 else False)
            plain = (action.kind == "pass" and not lost and kwargs.get("header") is None and not action.lofted
                     and not action.cross)
            cpa = set_piece or self.restart or ball.box_restart_taker == holder.name
            row = None
            if plain and not cpa:
                opponents = [p for p in players if p.team != holder.team]
                target, s = action.target, holder.position
                d, to = frame(s.x, s.y, target.position.x, target.position.y)
                one = bool(getattr(action, "one_touch", False))
                aimed = match._aimed(action)  # point idéal de `pass_aim`, avant l'écart d'exécution
                arrival = getattr(action, "arrival_mps", IDEAL_ARRIVAL_MPS) if getattr(action, "through", False) \
                    else IDEAL_ARRIVAL_MPS
                trip = pass_travel_s(s.distance_to(aimed.position), _speed_cap_mps(holder, False), arrival)
                idéal = aimed.position + aimed.velocity * (trip * dosage_quality(holder)) - s
                row = {"d": round(d, 2), "opp": tous([to(o.position.x, o.position.y) for o in opponents]),
                       "co": tous([to(o.position.x, o.position.y) for o in players if o.team == holder.team
                                   and o.name != holder.name]), "gkopp": next((k for k, o in enumerate(opponents) if o.poste == "GK"), None),
                       "noms": [o.name for o in opponents], "idéal": idéal,
                       "x": round(s.x if holder.team == "home" else 105.0 - s.x, 1), "gk": holder.poste == "GK",
                       "mains": bool(holder.in_hands), "une_touche": one, "pression": round(pressure(holder, opponents), 3),
                       "chance": round(pass_success_probability(holder, target, opponents, one_touch=one), 4),
                       "profondeur": bool(getattr(action, "through", False)), "start": s, "team": holder.team,
                       "receiver": target.name, "t": 0.0, "contact_m": None, "portée": None, "écart": None,
                       "lecteur": None, "contrôlé": None, "lecteurs": 0}
            out = real(ball, holder, action, players, rivals, goal, keeper, now_s, set_piece, *args, **kwargs)
            if action.kind in ("pass", "shot", "clearance") or lost:
                self.close("autre geste")
            if row is not None:
                v, i = ball.velocity, row["idéal"]
                row["dév"] = round(math.degrees(math.atan2(i.x * v.y - i.y * v.x, i.x * v.x + i.y * v.y)), 2)
                row["v0"], row["lecteurs"] = round(ball.velocity.length(), 2), len(ball.readers)
                self.rows.append(row)
                self.open = row
            return out
        return wrapped

    def contacts(self, real):
        def wrapped(start, end, dt, players, ball):
            hits = real(start, end, dt, players, ball)
            row = self.open
            if row is not None:
                self.hits = {p.name: (row["t"] + e * dt, start + (end - start) * e, gap, match._reach_radius(p, ball),
                                      p.name in ball.readers) for e, gap, p in hits}
                row["t"] += dt
            return hits
        return wrapped

    def control(self, real):
        def wrapped(player, *args, **kwargs):
            ok = real(player, *args, **kwargs)
            row = self.open
            if row is not None and player.name in self.hits:
                t, at, gap, radius, reader = self.hits[player.name]
                row.update({"t": round(t, 3), "contact_m": round(at.distance_to(row["start"]), 2), "écart": round(gap, 3),
                            "portée": round(radius, 2), "lecteur": reader, "contrôlé": bool(ok)})
                mate = player.team == row["team"]
                row["qui"] = None if mate else row["noms"].index(player.name)
                self.close("receveur" if player.name == row["receiver"] else "coéquipier" if mate
                           else "gardien adverse" if player.poste == "GK" else "adversaire")
            return ok
        return wrapped

    def play_restart(self, real):
        def wrapped(*args, **kwargs):
            self.restart = True
            try:
                return real(*args, **kwargs)
            finally:
                self.restart = False
        return wrapped

    def observe(self, now_s, players, ball, scoring_team):
        if self.open is not None and ball.holder is None and ball.receiver is None:
            self.close("sans contact")


def play(i: int) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    real = {n: getattr(match, n) for n in NAMES}
    for n, wrap in zip(NAMES, (probe.execute, probe.contacts, probe.control, probe.play_restart)):
        setattr(match, n, wrap(real[n]))
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0, observer=probe.observe)
    finally:
        for n, fn in real.items():
            setattr(match, n, fn)
    probe.close("fin")
    return {"match": i, "empreinte": fingerprint(trace), "passes": probe.rows,
            "buts": trace.home_goals + trace.away_goals, "tirs": len(trace.shots)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("matchs", type=int)
    ap.add_argument("--debut", type=int, default=0)
    ap.add_argument("--processus", type=int, default=1)
    ap.add_argument("--json", required=True)
    a = ap.parse_args()
    t0, jobs = time.time(), range(a.debut, a.debut + a.matchs)
    with ProcessPoolExecutor(min(a.processus, a.matchs)) as pool:
        res = list(pool.map(play, jobs))
    ref = {}
    with open(os.path.join(HERE, "L192-empreintes.log"), encoding="utf-8") as f:
        for line in f:
            p = line.split()
            if len(p) == 3 and p[0].isdigit():
                ref[int(p[0])] = p[1]
    with open(a.json, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False)
    n = sum(len(r["passes"]) for r in res)
    print(f"{a.matchs} matchs en {time.time() - t0:.0f} s ; passes au sol du jeu courant {n / a.matchs:.1f} par match ; "
          f"empreintes du L191 identiques {sum(ref.get(r['match']) == r['empreinte'] for r in res)} sur "
          f"{sum(r['match'] in ref for r in res)}")


if __name__ == "__main__":
    main()
