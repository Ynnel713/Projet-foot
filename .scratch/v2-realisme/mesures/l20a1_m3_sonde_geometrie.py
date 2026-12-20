r"""Sonde M3 du `L20a1` (mesure seule, demandée par Fred le 20/12/2026, décision du propriétaire « Mesurer avant de
trancher ») : sur les réceptions avec un adversaire au contact dans le dos (définition de la sonde de base), d'où vient
le faible dos au jeu (9,9 %) ? (b) géométrie : regarder le ballon donnerait-il dos au jeu ? (a) la règle
`reception.pinned_from_behind` était-elle vraie pendant le vol ? (c) le cap a-t-il suivi (`ball_facing_deg` au contact) ?
Sous-classe de la sonde de base ; lecture seule (la règle est rappelée avec la mémoire que reçoit `DefensiveRoles.update`).

(b) angle entre la direction d'où vient le ballon (dernière vitesse en vol) et la direction du but attaqué : au-delà de
`BACK_MIN_DEG` (120°), regarder le ballon donne dos au jeu. (c) au-delà d'environ 30° (`ball_facing_deg`), la rotation
n'a pas suivi (seuil de lecture de Fred).

Usage (PC) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l20a1_m3_sonde_geometrie.py 100 --processus 18 --json f.json"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
sys.path.insert(1, HERE)

import scripts.processus  # noqa: E402,F401  (en premier, L159)

import argparse  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import random  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

import l20a_sonde_marquage as base  # noqa: E402
from v2engine import defense as defense_module  # noqa: E402
from v2engine.anticipation import receiving_point  # noqa: E402
from v2engine.match import TACKLE_RADIUS_M  # noqa: E402
from v2engine.reception import BACK_MIN_DEG, attacking_goal, flight_time_s, pinned_from_behind  # noqa: E402

TURN_DEG = 30.0


def _angle(ax, ay, bx, by) -> float:
    na, nb = math.hypot(ax, ay), math.hypot(bx, by)
    if na < 1e-9 or nb < 1e-9:
        return math.nan
    c = max(-1.0, min(1.0, (ax * bx + ay * by) / (na * nb)))
    return math.degrees(math.acos(c))


class Probe(base.Probe):
    def __init__(self) -> None:
        super().__init__()
        self.flight: dict | None = None
        self.m3: list[list] = []

    def update(self, real):
        inner = super().update(real)
        probe = self

        def wrapped(self, players, ball, bloc, now_s, situations=None, memory=None):
            inner(self, players, ball, bloc, now_s, situations, memory)
            if ball.holder is not None or ball.receiver is None:
                return
            rec = next((p for p in players if p.name == ball.receiver), None)
            if rec is None or ball.last_pass_team != rec.team:
                return
            f = probe.flight
            if f is None or f["r"] != rec.name or f["done"]:
                f = probe.flight = {"r": rec.name, "ever": False, "last": False, "v": None, "done": False}
            rivals = [p for p in players if p.team != rec.team]
            point = receiving_point(rec, ball)
            seen = memory.perceived_opponents(rec, rivals, now_s) if memory is not None else rivals
            state = getattr(ball, "receiver_pinned", None)  # seconde version : la décision du moteur (pas précédent)
            if state is not None and state[0] == rec.name:
                pinned = state[2]
            else:
                pinned = pinned_from_behind(rec, point, seen, flight_time_s(ball.position, ball.velocity, point,
                                                                             ball.z > 0.0), TACKLE_RADIUS_M)
            f["ever"] = f["ever"] or pinned
            f["last"] = pinned
            if ball.velocity.length() > 1e-6:
                f["v"] = (ball.velocity.x, ball.velocity.y)
        return wrapped

    def observer(self, now_s, players, ball, scoring_team) -> None:
        holder = ball.holder
        if holder is not None and holder != self.prev_holder and ball.receiving:
            f = self.flight
            rec = next((p for p in players if p.name == holder), None)
            if rec is not None and f is not None and f["r"] == holder and not f["done"] and f["v"] is not None:
                goal = attacking_goal(rec.team)
                coming = _angle(-f["v"][0], -f["v"][1], goal.x - rec.position.x, goal.y - rec.position.y)
                self.m3.append([round(now_s, 3), holder, f["ever"], f["last"], round(coming, 2)])
            if f is not None:
                f["done"] = True
        super().observer(now_s, players, ball, scoring_team)


def play(i: int) -> dict:
    clubs = base.load_clubs(base.CLUBS_PATH, "Ligue 1")
    probe = Probe()
    cls = defense_module.DefensiveRoles
    real = cls.update
    cls.update = probe.update(real)
    try:
        random.seed(base.AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = base.match.simulate_match(home, away, duration_minutes=90.0, observer=probe.observer)
    finally:
        cls.update = real
    rows = {(r[0], r[1]): r for r in probe.rows}
    m3 = {(r[0], r[1]): r for r in probe.m3}
    out, miss = [], 0
    for ev in trace.receptions:
        if not ev.intended or ev.poste == "GK":
            continue
        t = ev.minute * 60.0
        key = next((k for k in rows if k[1] == ev.player and abs(k[0] - t) <= base.TOL_S), None)
        if key is None or not rows[key][2]:
            continue  # seulement les réceptions avec contact dans le dos
        g = m3.get(key)
        if g is None:
            miss += 1
            continue
        out.append([ev.poste, ev.kind, g[2], g[3], g[4], round(ev.ball_facing_deg, 2)])
    return {"match": i, "empreinte": base.fingerprint(trace), "contact": out, "sans vol relevé": miss}


def analyse(results) -> None:
    n = len(results)
    rows = [r for m in results for r in m["contact"]]
    miss = sum(m["sans vol relevé"] for m in results)
    print(f"matchs : {n} ; réceptions avec contact dans le dos relevées : {len(rows)} (sans vol relevé : {miss})")
    C = base._cluster

    def share(pred, among=lambda r: True):
        return C([(sum(1 for r in m["contact"] if among(r) and pred(r)), sum(1 for r in m["contact"] if among(r)))
                  for m in results])
    possible = lambda r: r[4] > BACK_MIN_DEG
    print("\n== M3 (critères de Fred)")
    print(f"   (b) géométrie : regarder le ballon donnerait dos au jeu : {base._fmt(share(possible))}")
    print(f"   (a) règle vraie au moins une fois pendant le vol : {base._fmt(share(lambda r: r[2]))} ; au dernier pas : "
          f"{base._fmt(share(lambda r: r[3]))}")
    print(f"       parmi les cas à géométrie possible : vraie au dernier pas {base._fmt(share(lambda r: r[3], possible))}")
    both = lambda r: possible(r) and r[3]
    print(f"   (c) règle vraie et géométrie possible : cap non suivi (ball_facing > {TURN_DEG:.0f}°) "
          f"{base._fmt(share(lambda r: r[5] > TURN_DEG, both))} ; dos au jeu obtenu {base._fmt(share(lambda r: r[1] == 'dos au jeu', both))}")
    print(f"   dos au jeu, tous cas : {base._fmt(share(lambda r: r[1] == 'dos au jeu'))} ; à géométrie possible : "
          f"{base._fmt(share(lambda r: r[1] == 'dos au jeu', possible))} ; impossible : "
          f"{base._fmt(share(lambda r: r[1] == 'dos au jeu', lambda r: not possible(r)))}")
    print(f"   répartition : géométrie possible et règle vraie {100 * sum(1 for r in rows if both(r)) / max(1, len(rows)):.1f} % ;"
          f" possible et règle fausse {100 * sum(1 for r in rows if possible(r) and not r[3]) / max(1, len(rows)):.1f} % ;"
          f" impossible {100 * sum(1 for r in rows if not possible(r)) / max(1, len(rows)):.1f} %")


def main(argv) -> None:
    p = argparse.ArgumentParser()
    p.add_argument("matchs", type=int, nargs="?", default=2)
    p.add_argument("--processus", type=int, default=1)
    p.add_argument("--json")
    p.add_argument("--analyse")
    a = p.parse_args(argv)
    if a.analyse:
        with open(a.analyse, encoding="utf-8") as fh:
            analyse(json.load(fh))
        return
    t0 = time.perf_counter()
    idx = list(range(a.matchs))
    w = max(1, min(a.processus, a.matchs))
    if w == 1:
        res = [play(i) for i in idx]
    else:
        with ProcessPoolExecutor(w) as pool:
            res = list(pool.map(play, idx))
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump(res, fh, ensure_ascii=False)
    analyse(res)
    print(f"durée : {(time.perf_counter() - t0) / 60.0:.1f} min")


if __name__ == "__main__":
    main(sys.argv[1:])
