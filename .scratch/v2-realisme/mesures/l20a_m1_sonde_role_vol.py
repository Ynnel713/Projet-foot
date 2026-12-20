r"""Sonde M1 du `L20a` (mesure seule, demandée par Fred le 19/12/2026, avant le code) : pendant le vol d'une passe vers un
receveur marqué au départ, son marqueur attitré devient-il le presseur du point de réception ? Pouvait-il y être au
contact, côté but, avant le ballon ? Sous-classe de la sonde de base (`l20a_sonde_marquage.Probe`), lecture seule.

Définitions (écrites avant la série) :
- vol : pas de `DefensiveRoles.update` sans porteur, avec un receveur de l'équipe du passeur ; un vol commence au
  premier pas sans porteur qui suit un pas avec porteur, ou quand le receveur change ;
- marqueur attitré : celui de la sonde de base (affectation `MARQUAGE` au dernier pas avec porteur) ;
- presseur pendant le vol : son affectation est `PRESSEUR` sur le receveur à au moins un pas du vol ;
- atteignable (information) : au premier pas du vol, `arrival_time_s(marqueur, point côté but du point de réception à sa
  distance d'arrêt) + reaction_delay_s(marqueur)` <= distance (ballon, point de réception) / vitesse du ballon (borne
  basse du temps de vol : frottement ignoré).
M1 : parmi les vols vers un receveur marqué, part où le marqueur n'est jamais presseur ; règle contre 50 % (Fred) :
au-dessus, cause amont confirmée ; en dessous et marqueur presseur mais en retard, conception fausse, retour à Fred.

Usage (PC) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l20a_m1_sonde_role_vol.py 100 --processus 18 \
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
import random  # noqa: E402
import time  # noqa: E402
from collections import Counter  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

import l20a_sonde_marquage as base  # noqa: E402
from v2engine import defense as defense_module  # noqa: E402
from v2engine.anticipation import reaction_delay_s, receiving_point  # noqa: E402
from v2engine.defense import MARQUAGE, PRESSEUR, arrival_time_s, stop_distance_m  # noqa: E402
from v2engine.geometry import clamp_to_pitch  # noqa: E402
from v2engine.reception import attacking_goal  # noqa: E402


class Probe(base.Probe):
    def __init__(self) -> None:
        super().__init__()
        self.flights: list[dict] = []
        self.cur: dict | None = None
        self.had_holder = True

    def update(self, real):
        probe = self

        def wrapped(self, players, ball, bloc, now_s, situations=None, memory=None):
            real(self, players, ball, bloc, now_s, situations, memory)
            if ball.holder is not None:
                probe.markers = {a.mate: n for n, a in self.assignments.items() if a.role == MARQUAGE}
                probe.had_holder = True
                return
            rec = next((p for p in players if p.name == ball.receiver), None) if ball.receiver else None
            if rec is None or ball.last_pass_team != rec.team:
                probe.had_holder = False
                return
            if probe.had_holder or probe.cur is None or probe.cur["receveur"] != rec.name:
                mk = probe.markers.get(rec.name)
                m = next((p for p in players if p.name == mk), None) if mk else None
                f = {"receveur": rec.name, "poste": rec.poste, "marqueur": mk, "presseur": False, "rôles": [],
                     "atteignable": None, "côté but": None, "reçu": None}
                if m is not None:
                    goal = attacking_goal(rec.team)
                    point = clamp_to_pitch(receiving_point(rec, ball))
                    f["côté but"] = base.behind(m.position, rec.position, goal)
                    to_goal = goal - point
                    spot = point if to_goal.length() < 1e-9 else clamp_to_pitch(
                        point + to_goal.normalized() * min(stop_distance_m(m), to_goal.length()))
                    speed = ball.velocity.length()
                    flight = ball.position.distance_to(point) / speed if speed > 1e-6 else math.inf
                    f["atteignable"] = arrival_time_s(m, spot) + reaction_delay_s(m) <= flight
                probe.flights.append(f)
                probe.cur = f
            probe.had_holder = False
            f = probe.cur
            if f["marqueur"] is not None:
                a = self.assignments.get(f["marqueur"])
                role = a.role if a is not None else "aucun"
                if role not in f["rôles"]:
                    f["rôles"].append(role)
                if a is not None and a.role == PRESSEUR and a.mate == f["receveur"]:
                    f["presseur"] = True
        return wrapped

    def observer(self, now_s, players, ball, scoring_team) -> None:
        holder = ball.holder
        if holder is not None and holder != self.prev_holder and self.cur is not None and self.cur["reçu"] is None:
            self.cur["reçu"] = holder == self.cur["receveur"]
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
    keep = [[f["poste"], f["presseur"], f["atteignable"], f["côté but"], f["reçu"], f["rôles"]]
            for f in probe.flights if f["marqueur"] is not None]
    return {"match": i, "empreinte": base.fingerprint(trace), "vols": len(probe.flights), "vols marqués": keep}


def analyse(results, prints=None) -> None:
    n = len(results)
    print(f"matchs : {n}")
    if prints:
        with open(prints, encoding="utf-8") as fh:
            ref = {m["match"]: m["empreinte"] for m in json.load(fh)}
        print(f"   empreintes identiques à la référence ({os.path.basename(prints)}) : "
              f"{sum(1 for m in results if ref.get(m['match']) == m['empreinte'])} / {n}")
    allf = sum(m["vols"] for m in results)
    marked = [v for m in results for v in m["vols marqués"]]
    print(f"   vols : {allf / n:.1f} par match ; vers un receveur marqué : {len(marked) / n:.1f} par match "
          f"({100 * len(marked) / max(1, allf):.1f} %)")
    m1 = base._cluster([(sum(1 for v in m["vols marqués"] if not v[1]), len(m["vols marqués"])) for m in results])
    print(f"\n== M1 : marqueur jamais presseur du receveur pendant le vol : {base._fmt(m1)}   <- critère déclaré")
    print(f"   ISSUE M1 (règle de Fred, contre 50 %) : "
          f"{'cause amont confirmée' if m1[1] > 0.5 else ('marqueur déjà presseur : retour à Fred' if m1[2] < 0.5 else 'ambiguë')}")
    print("\n== information")
    for lab, pred in (("côté but au départ", lambda v: v[3]), ("côté passeur au départ", lambda v: v[3] is False)):
        sub = [v for v in marked if pred(v)]
        if sub:
            print(f"   {lab:24s} : {len(sub) / n:6.1f} par match ; jamais presseur {100 * sum(1 for v in sub if not v[1]) / len(sub):.1f} % ;"
                  f" atteignable {100 * sum(1 for v in sub if v[2]) / len(sub):.1f} % ; atteignable et jamais presseur "
                  f"{100 * sum(1 for v in sub if v[2] and not v[1]) / len(sub):.1f} %")
    pr = [v for v in marked if v[1]]
    if pr:
        print(f"   marqueur presseur : atteignable {100 * sum(1 for v in pr if v[2]) / len(pr):.1f} % (en retard sinon)")
    roles = Counter(r for v in marked for r in v[5])
    print("   rôles tenus par le marqueur pendant le vol (part des vols où il les tient) : " + " ; ".join(
        f"{r} {100 * c / len(marked):.1f} %" for r, c in roles.most_common()))
    rec = [v for v in marked if v[4] is not None]
    print(f"   passe reçue par le receveur visé : {100 * sum(1 for v in rec if v[4]) / max(1, len(rec)):.1f} %")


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
