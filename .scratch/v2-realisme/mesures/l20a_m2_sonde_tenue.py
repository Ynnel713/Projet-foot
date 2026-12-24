r"""Sonde M2 du `L20a` (mesure seule, demandée par Fred le 19/12/2026, niveau 1, avant le code de la conduite du
marqueur) : au départ d'une passe vers un receveur marqué, le marqueur tient-il sa distance de marquage ? Sous-classe
de la sonde M1 (`l20a_m1_sonde_role_vol.Probe`), lecture seule.

Relevés au premier pas du vol, avec l'état du dernier `DefensiveRoles.update` avec porteur :
(1) distance marqueur-receveur et écart à `marking_distance_m(marqueur)` ;
(2) ancienneté du titre (MARQUAGE, receveur), en secondes depuis son attribution continue ;
(3) distance du marqueur à son point de marquage (cible de l'affectation) et sa vitesse vers ce point ;
(4) atteinte recalculée avec le temps de vol réel du moteur (`freinage.travel_time_s`, arrêt du ballon sinon).
Lecture (Fred) : écart médian > 2 m ou titre récent (< 1 s) majoritaire -> manque en amont ; marqueur à sa distance
mais atteinte <= 5 % -> conception fausse (niveau 3) ; entre les deux -> graines 100 à 199.

Usage (PC) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l20a_m2_sonde_tenue.py 100 --processus 18 \
    --json f.json --empreintes .scratch\v2-realisme\mesures\L20a-base-100.json"""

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
import os.path  # noqa: E402
import random  # noqa: E402
import statistics  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

import l20a_m1_sonde_role_vol as m1  # noqa: E402
import l20a_sonde_marquage as base  # noqa: E402
from v2engine import defense as defense_module  # noqa: E402
from v2engine import freinage  # noqa: E402
from v2engine.anticipation import reaction_delay_s, receiving_point  # noqa: E402
from v2engine.defense import MARQUAGE, arrival_time_s, marking_distance_m, stop_distance_m  # noqa: E402
from v2engine.geometry import clamp_to_pitch  # noqa: E402
from v2engine.reception import attacking_goal  # noqa: E402


class Probe(m1.Probe):
    def __init__(self) -> None:
        super().__init__()
        self.since: dict[tuple[str, str], float] = {}
        self.snap: dict[str, tuple] = {}  # receveur -> (marqueur, cible de l'affectation, instant)
        self.rows: list = []
        self.m2: list[list] = []

    def update(self, real):
        inner = super().update(real)
        probe = self

        def wrapped(self, players, ball, bloc, now_s, situations=None, memory=None):
            was = probe.had_holder
            inner(self, players, ball, bloc, now_s, situations, memory)
            if ball.holder is not None:
                cur = {(n, a.mate) for n, a in self.assignments.items() if a.role == MARQUAGE}
                probe.since = {k: probe.since.get(k, now_s) for k in cur}
                probe.snap = {a.mate: (n, a.target, now_s) for n, a in self.assignments.items() if a.role == MARQUAGE}
                return
            f = probe.cur
            if not was or f is None or f.get("m2") or f["marqueur"] is None:
                return
            f["m2"] = True
            snap = probe.snap.get(f["receveur"])
            m = next((p for p in players if p.name == f["marqueur"]), None)
            rec = next((p for p in players if p.name == f["receveur"]), None)
            if snap is None or m is None or rec is None:
                return
            target = snap[1]
            d = m.position.distance_to(rec.position)
            md = marking_distance_m(m)
            to_spot = target - m.position
            ds = to_spot.length()
            vspot = (m.velocity.x * to_spot.x + m.velocity.y * to_spot.y) / ds if ds > 1e-9 else 0.0
            age = now_s - probe.since.get((f["marqueur"], f["receveur"]), now_s)
            goal = attacking_goal(rec.team)
            point = clamp_to_pitch(receiving_point(rec, ball))
            to_goal = goal - point
            spot = point if to_goal.length() < 1e-9 else clamp_to_pitch(
                point + to_goal.normalized() * min(stop_distance_m(m), to_goal.length()))
            dist = ball.position.distance_to(point)
            tv = freinage.travel_time_s(dist, ball.velocity.length())
            if tv is None:
                tv = freinage.time_to_slow(ball.velocity.length(), 0.0)
            reach = arrival_time_s(m, spot) + reaction_delay_s(m) <= tv
            probe.m2.append([rec.poste, round(d, 3), round(md, 3), round(age, 3), round(ds, 3), round(vspot, 3),
                             bool(reach), bool(f["côté but"]), round(tv, 3)])
        return wrapped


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
    return {"match": i, "empreinte": base.fingerprint(trace), "m2": probe.m2}


def _q(v):
    v = sorted(v)
    return " / ".join(f"{v[int(x * (len(v) - 1))]:.2f}" for x in (0.25, 0.5, 0.75)) if v else "—"


def analyse(results, prints=None) -> None:
    n = len(results)
    print(f"matchs : {n}")
    if prints:
        with open(prints, encoding="utf-8") as fh:
            ref = {m["match"]: m["empreinte"] for m in json.load(fh)}
        print(f"   empreintes identiques à la référence ({os.path.basename(prints)}) : "
              f"{sum(1 for m in results if ref.get(m['match']) == m['empreinte'])} / {n}")
    rows = [r for m in results for r in m["m2"]]
    print(f"   départs de passe vers un receveur marqué relevés : {len(rows) / n:.1f} par match")
    gap = [r[1] - r[2] for r in rows]
    med = statistics.median(gap) if gap else math.nan
    recent = base._cluster([(sum(1 for r in m["m2"] if r[3] < 1.0), len(m["m2"])) for m in results])
    reach = base._cluster([(sum(1 for r in m["m2"] if r[6]), len(m["m2"])) for m in results])
    print("\n== M2 (critères déclarés)")
    print(f"   (1) distance marqueur-receveur (m) : {_q([r[1] for r in rows])} ; distance de marquage visée "
          f"{_q([r[2] for r in rows])} ; écart {_q(gap)} (médiane {med:.2f} m, seuil 2 m)")
    print(f"   (2) titre récent (< 1 s) : {base._fmt(recent)} ; ancienneté (s) {_q([r[3] for r in rows])}")
    print(f"   (3) distance au point de marquage (m) : {_q([r[4] for r in rows])} ; vitesse vers ce point (m/s) "
          f"{_q([r[5] for r in rows])}")
    print(f"   (4) atteignable, temps de vol réel : {base._fmt(reach)} ; temps de vol (s) {_q([r[8] for r in rows])}")
    held = [r for r in rows if r[1] - r[2] <= 1.0]
    if held:
        print(f"   marqueur à sa distance (écart <= 1 m) : {100 * len(held) / len(rows):.1f} % ; parmi eux atteignable "
              f"{100 * sum(1 for r in held if r[6]) / len(held):.1f} %")
    upstream = med > 2.0 or recent[1] > 0.5
    wrong = bool(held) and sum(1 for r in held if r[6]) / len(held) <= 0.05 and not upstream
    print(f"   ISSUE M2 (règle de Fred) : {'manque en amont' if upstream else ('conception fausse : niveau 3' if wrong else 'entre les deux : graines 100 à 199')}")
    fw = [r for r in rows if r[0] in base.FORWARDS]
    if fw:
        print(f"   information, avant-centre : distance {_q([r[1] for r in fw])} m ; écart {_q([r[1] - r[2] for r in fw])} ;"
              f" atteignable {100 * sum(1 for r in fw if r[6]) / len(fw):.1f} %")


def main(argv) -> None:
    p = argparse.ArgumentParser()
    p.add_argument("matchs", type=int, nargs="?", default=2)
    p.add_argument("--processus", type=int, default=1)
    p.add_argument("--json")
    p.add_argument("--analyse")
    p.add_argument("--empreintes")
    a = p.parse_args(argv)
    if a.analyse:
        with open(a.analyse, encoding="utf-8") as fh:
            analyse(json.load(fh), a.empreintes)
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
    analyse(res, a.empreintes)
    print(f"durée : {(time.perf_counter() - t0) / 60.0:.1f} min")


if __name__ == "__main__":
    main(sys.argv[1:])
