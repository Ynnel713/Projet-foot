r"""Validation de la physique du ballon (V2, ticket v2-realisme/14d, lot L29) : sans changer le moteur, relève chaque
trajet du ballon libre (de son départ au premier joueur qui le prend, à l'arrêt ou au ballon mort) et en donne, par
type, la distance, la durée, la vitesse de départ et d'arrivée et l'écart latéral à la droite de départ (enroulé). Pour
les ballons aériens, la vitesse horizontale gardée au premier rebond (rotation, ticket 14c).

Types : « tir » (tir en vol), « passe aérienne » (passe ou remise frappée en l'air), « passe au sol », « autre »
(ballon dévié, contrôle raté, renvoi). Un trajet commence au premier pas où le ballon est libre et en mouvement, ou quand
un autre joueur le touche ; il finit quand un joueur le contrôle, qu'il s'arrête ou qu'il sort.

Lecture seule : l'observateur ne fait que lire l'état du ballon (mêmes matchs qu'au banc, graines `AUDIT_SEED + i`).

Usage (PC) : .venv\Scripts\python.exe -m scripts.mesure_ballon 50 --processus 19 [--debut 0] [--json f.json]"""

from __future__ import annotations

import argparse
import json
import math
import random
import time
from concurrent.futures import ProcessPoolExecutor

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts.graines_validation import check_series
from v2engine import match
from v2engine.geometry import Vec2

AUDIT_SEED = 20260923  # graines du banc (`scripts.measure_v2`)
KINDS = ("passe au sol", "passe aérienne", "tir", "autre")
MIN_DISTANCE_M = 1.0  # trajets plus courts écartés (contacts au pied du joueur)


class Flight:
    """Trajet en cours : départ, direction de départ, type, écart latéral maximal, premier rebond."""

    def __init__(self, ball, kind: str, now_s: float) -> None:
        self.kind, self.start, self.t0 = kind, ball.position, now_s
        self.speed0 = ball.velocity.length()
        self.direction = ball.velocity.normalized()
        self.toucher = ball.last_toucher
        self.lateral = 0.0
        self.last_speed, self.last_pos, self.last_t = self.speed0, ball.position, now_s
        self.landed = ball.landed
        self.bounce_keep: float | None = None

    def update(self, ball, now_s: float) -> None:
        offset = ball.position - self.start
        side = self.direction.x * offset.y - self.direction.y * offset.x
        if abs(side) > abs(self.lateral):
            self.lateral = side
        speed = ball.velocity.length()
        if ball.landed and not self.landed and self.kind == "passe aérienne" and self.last_speed > 0.0:
            self.bounce_keep = speed / self.last_speed  # freinage d'un pas compris (≈ 1 %)
        self.landed = ball.landed
        self.last_speed, self.last_pos, self.last_t = speed, ball.position, now_s

    def close(self) -> dict | None:
        distance = self.start.distance_to(self.last_pos)
        if distance < MIN_DISTANCE_M:
            return None
        return {"type": self.kind, "distance": distance, "duree": self.last_t - self.t0, "v0": self.speed0,
                "v_arrivee": self.last_speed, "ecart_lateral": abs(self.lateral), "rebond": self.bounce_keep}


def _kind(ball) -> str:
    if ball.shot_in_flight:
        return "tir"
    if ball.released_by is not None and ball.released_by == ball.last_toucher:
        return "passe aérienne" if ball.z > 0.0 or ball.vz > 0.0 else "passe au sol"
    return "autre"


def play(i: int, duration_minutes: float = 90.0) -> list[dict]:
    """Un match du banc ; liste des trajets relevés."""
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    random.seed(AUDIT_SEED + i)
    home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
    out: list[dict] = []
    live: dict = {"flight": None}

    def end() -> None:
        flight = live["flight"]
        if flight is not None:
            row = flight.close()
            if row is not None:
                out.append(row)
        live["flight"] = None

    def observer(now_s, players, ball, scoring_team) -> None:
        free = ball.holder is None and ball.restart is None and ball.velocity.length() > 0.0
        flight = live["flight"]
        if flight is not None and (not free or ball.last_toucher != flight.toucher):
            end()
            flight = None
        if not free:
            return
        if flight is None:
            live["flight"] = Flight(ball, _kind(ball), now_s)
        else:
            flight.update(ball, now_s)

    match.simulate_match(home, away, duration_minutes=duration_minutes, observer=observer)
    end()
    return out


def _quantile(values: list[float], q: float) -> float:
    if not values:
        return math.nan
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, int(q * len(ordered)))]


def report(rows: list[dict]) -> dict:
    """Résumé par type : nombre, distance, durée, vitesses, écart latéral ; rebond des passes aériennes."""
    summary = {}
    for kind in KINDS:
        mine = [r for r in rows if r["type"] == kind]
        if not mine:
            continue
        col = {k: [r[k] for r in mine] for k in ("distance", "duree", "v0", "v_arrivee", "ecart_lateral")}
        entry = {"n": len(mine)}
        for k, values in col.items():
            entry[k] = {"moyenne": sum(values) / len(values), "p50": _quantile(values, 0.5),
                        "p90": _quantile(values, 0.9), "max": max(values)}
        bounces = [r["rebond"] for r in mine if r["rebond"] is not None]
        if bounces:
            entry["rebond"] = {"n": len(bounces), "moyenne": sum(bounces) / len(bounces),
                               "min": min(bounces), "max": max(bounces)}
        summary[kind] = entry
    return summary


def _print(summary: dict, n_matches: int) -> None:
    print(f"Physique du ballon, {n_matches} matchs")
    for kind, e in summary.items():
        print(f"\n{kind} : {e['n']} trajets ({e['n'] / n_matches:.1f} par match)")
        for k, label in (("distance", "distance (m)"), ("duree", "durée (s)"), ("v0", "vitesse de départ (m/s)"),
                         ("v_arrivee", "vitesse d'arrivée (m/s)"), ("ecart_lateral", "écart latéral (m)")):
            s = e[k]
            print(f"  {label:26} moyenne {s['moyenne']:6.2f}  p50 {s['p50']:6.2f}  p90 {s['p90']:6.2f}  max {s['max']:6.2f}")
        if "rebond" in e:
            b = e["rebond"]
            print(f"  premier rebond : {b['n']} ; vitesse gardée moyenne {b['moyenne']:.3f} "
                  f"(min {b['min']:.3f}, max {b['max']:.3f})")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matches", type=int, nargs="?", default=50)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--json")
    args = parser.parse_args()
    check_series(args.debut, args.matches, False, False)
    started = time.perf_counter()
    seeds = range(args.debut, args.debut + args.matches)
    if args.processus > 1:
        with ProcessPoolExecutor(args.processus) as pool:
            per_match = list(pool.map(play, seeds))
    else:
        per_match = [play(i) for i in seeds]
    rows = [r for m in per_match for r in m]
    summary = report(rows)
    _print(summary, args.matches)
    print(f"\n{time.perf_counter() - started:.0f} s")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"matchs": args.matches, "debut": args.debut, "resume": summary}, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
