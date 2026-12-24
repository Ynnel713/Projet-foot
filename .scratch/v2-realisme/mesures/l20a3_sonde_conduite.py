r"""Sonde du `L20a3` (étape 1, mesure seule ; contrat écrit le 20/12/2026 avant la série) : conduite du marqueur
pendant le vol de la passe. Sous-classe de la sonde du `L20a2` (`l20a2_sonde_cause_ecart.Probe`), lecture seule.

C0 (condition du ticket, conception de Fred) : parmi les marqueurs à leur distance au départ de la passe (écart à
`marking_distance_m` <= 1 m, définition de M2), part qui peut être au contact côté but du point de réception avant le
ballon (point à `stop_distance_m`, comme M2), en modèle A (DEC-175 : élan gardé pendant le délai de réaction,
`movement.time_to_reach_s(delay_s=reaction_delay_s)`, point atteint à `bloc.ARRIVAL_M` près). Modèle B en information.
Q2 (proximité à la réception) : parmi les passes reçues par le receveur visé dont le marqueur était à sa distance au
départ, part où il est encore à sa distance (<= `marking_distance_m` + 1 m du receveur) au contact du ballon.
Définitions et règles : ticket `.scratch/v2-realisme/issues/L20a3-conduite-du-marqueur.md`. Seuils de lecture (5 %,
1 m, 50 %), jamais des constantes du moteur.

Usage (PC) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l20a3_sonde_conduite.py 100 --processus 18 \
    --json f.json --empreintes .scratch\v2-realisme\mesures\L20a2-sonde-100.json"""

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
import statistics  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

import l20a2_sonde_cause_ecart as l2  # noqa: E402
import l20a_sonde_marquage as base  # noqa: E402
from v2engine import defense as defense_module  # noqa: E402
from v2engine import freinage  # noqa: E402
from v2engine.anticipation import reaction_delay_s, receiving_point  # noqa: E402
from v2engine.bloc import ARRIVAL_M  # noqa: E402
from v2engine.defense import MARQUAGE, arrival_time_s, marking_distance_m, stop_distance_m  # noqa: E402
from v2engine.geometry import Vec2, clamp_to_pitch  # noqa: E402
from v2engine.match import TACKLE_RADIUS_M  # noqa: E402
from v2engine.movement import PlayerState, time_to_reach_s  # noqa: E402
from v2engine.reception import attacking_goal  # noqa: E402

AT_DISTANCE_M = 1.0  # « à sa distance » : écart <= 1 m (définition de M2, seuil de lecture)
C0_THRESHOLD = 0.05  # seuil de la condition du ticket (Fred, L20a)
MIN_HELD = 2000      # puissance : sous ce nombre de départs « à sa distance », lecture ambiguë
STEP_GAP_S = 0.15    # continuité des pas avec porteur (pas du moteur 0,1 s ; tolérance de lecture)


def reach_contact_a(marker: PlayerState, point: Vec2, goal: Vec2, flight_s: float) -> bool:
    """Modèle A : le marqueur peut-il être au contact côté but du point de réception (à `stop_distance_m`, comme M2)
    avant le ballon ? Même loi que `l20a2.can_hold`, autre point."""
    spot = l2.goal_side(point, goal, stop_distance_m(marker))
    delay = reaction_delay_s(marker)
    if flight_s <= delay:
        return (marker.position + marker.velocity * flight_s).distance_to(spot) <= ARRIVAL_M
    if (marker.position + marker.velocity * delay).distance_to(spot) <= ARRIVAL_M:
        return True
    return time_to_reach_s(marker, spot, delay_s=delay) <= flight_s


def reach_contact_b(marker: PlayerState, point: Vec2, goal: Vec2, flight_s: float) -> bool:
    """Modèle B (calcul de M2, information) : délai de réaction compté à l'arrêt."""
    spot = l2.goal_side(point, goal, stop_distance_m(marker))
    return arrival_time_s(marker, spot) + reaction_delay_s(marker) <= flight_s


def still_at_distance(distance_m: float, marking_m: float) -> bool:
    return distance_m - marking_m <= AT_DISTANCE_M


class Probe(l2.Probe):
    def __init__(self) -> None:
        super().__init__()
        self.l3rows: list = []
        self.dhist: dict[tuple[str, str], list] = {}  # (marqueur, attaquant) -> [(instant, distance, distance visée)]

    def _on_holder(self, roles, players, ball, now_s) -> None:
        super()._on_holder(roles, players, ball, now_s)
        by_name = {p.name: p for p in players}
        cur = {(n, a.mate) for n, a in roles.assignments.items() if a.role == MARQUAGE}
        for key in [k for k in self.dhist if k not in cur]:
            del self.dhist[key]
        for key in cur:
            m, att = by_name.get(key[0]), by_name.get(key[1])
            if m is None or att is None:
                continue
            h = self.dhist.setdefault(key, [])
            if h and now_s - h[-1][0] > STEP_GAP_S:  # trou (passe en vol entre deux) : fenêtre recommencée
                h.clear()
            h.append((now_s, m.position.distance_to(att.position), marking_distance_m(m)))
            if len(h) > 60:
                del h[0]

    def _window(self, key, t_end: float, length: float):
        """Témoin de Fred (niveau 1) : fenêtre de même durée que le vol, qui précède le départ, porteur présent à chaque
        pas (aucune passe en vol). (à sa distance au début, encore à sa distance à la fin) ou None."""
        h = self.dhist.get(key)
        if not h or t_end - h[0][0] < length - 1e-6:
            return None
        start = min((e for e in h if e[0] <= t_end - length + 1e-6), key=lambda e: abs(e[0] - (t_end - length)),
                    default=None)
        if start is None:
            return None
        end = h[-1]
        return still_at_distance(start[1], start[2]), still_at_distance(end[1], end[2])

    def _on_departure(self, f, players, ball) -> None:
        super()._on_departure(f, players, ball)
        snap = self.snap.get(f["receveur"])
        m = next((p for p in players if p.name == f["marqueur"]), None)
        rec = next((p for p in players if p.name == f["receveur"]), None)
        if snap is None or m is None or rec is None or snap[0] != m.name:
            return
        goal = attacking_goal(rec.team)
        point = clamp_to_pitch(receiving_point(rec, ball))
        tv = freinage.travel_time_s(ball.position.distance_to(point), ball.velocity.length())
        if tv is None:
            tv = freinage.time_to_slow(ball.velocity.length(), 0.0)
        d = m.position.distance_to(rec.position)
        md = marking_distance_m(m)
        f["l20a3"] = len(self.l3rows)
        f["l20a3 pos"] = (m.position, rec.position)
        win = self._window((m.name, rec.name), snap[2], tv)
        # [0 poste, 1 distance départ, 2 distance de marquage (départ), 3 vol, 4 contact A, 5 contact B,
        #  6 côté but départ, 7 distance à la réception, 8 côté but à la réception, 9 au contact (1,5 m),
        #  10 distance de marquage relue à la réception, 11 part du receveur, 12 part du marqueur,
        #  13 premier porteur : "receveur", "marqueur", "autre adversaire", "coéquipier", 14 témoin sans passe]
        self.l3rows.append([rec.poste, round(d, 3), round(md, 3), round(tv, 3), bool(reach_contact_a(m, point, goal, tv)),
                            bool(reach_contact_b(m, point, goal, tv)), bool(base.behind(m.position, rec.position, goal)),
                            None, None, None, None, None, None, None, None if win is None else list(win)])

    def observer(self, now_s, players, ball, scoring_team) -> None:
        holder = ball.holder
        f = self.cur
        if holder is not None and holder != self.prev_holder and f is not None and f.get("l20a3") is not None \
                and f.get("l20a3 reçu") is None:
            f["l20a3 reçu"] = holder == f["receveur"]
            hp = next((p for p in players if p.name == holder), None)
            mk = next((p for p in players if p.name == f["marqueur"]), None)
            self.l3rows[f["l20a3"]][13] = ("receveur" if holder == f["receveur"] else "marqueur" if holder == f["marqueur"]
                                           else "coéquipier" if hp is not None and mk is not None and hp.team != mk.team
                                           else "autre adversaire")
            if holder == f["receveur"]:
                rec = next((p for p in players if p.name == holder), None)
                m = next((p for p in players if p.name == f["marqueur"]), None)
                if rec is not None and m is not None:
                    row = self.l3rows[f["l20a3"]]
                    dd = m.position.distance_to(rec.position)
                    row[7] = round(dd, 3)
                    row[8] = bool(base.behind(m.position, rec.position, attacking_goal(rec.team)))
                    row[9] = dd <= TACKLE_RADIUS_M
                    row[10] = round(marking_distance_m(m), 3)
                    m0, r0 = f["l20a3 pos"]
                    # décomposition exacte : receveur seul (marqueur figé), puis marqueur
                    row[11] = round(m0.distance_to(rec.position) - m0.distance_to(r0), 3)
                    row[12] = round(dd - m0.distance_to(rec.position), 3)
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
    return {"match": i, "empreinte": base.fingerprint(trace), "rows": probe.l3rows}


def autotest() -> None:
    print("autotest :")

    def p(name, x, y, vx=0.0):
        return PlayerState(name=name, team="home", poste="DC", position=Vec2(x, y), velocity=Vec2(vx, 0.0), pace=60,
                           acceleration=60, stamina=60, home_target=Vec2(x, y), attributes=None)
    goal = Vec2(0.0, 34.0)
    point = Vec2(30.0, 34.0)
    on_spot = p("D", 30.0 - stop_distance_m(p("D", 0, 0)), 34.0)
    checks = [
        ("A, marqueur déjà au point de contact, vol 0,7 s : atteint", reach_contact_a(on_spot, point, goal, 0.7), True),
        ("A, marqueur à 3 m du point, lancé dessus à 4,3 m/s, vol 0,7 s : atteint (élan gardé)",
         reach_contact_a(p("D", 30.0 - stop_distance_m(on_spot) - 3.0, 34.0, vx=4.3), point, goal, 0.7), True),
        ("B, même marqueur lancé : non atteint (délai à l'arrêt)",
         reach_contact_b(p("D", 30.0 - stop_distance_m(on_spot) - 3.0, 34.0, vx=4.3), point, goal, 0.7), False),
        ("A, marqueur à 40 m, vol 0,6 s : non atteint", reach_contact_a(p("D", 70.0, 34.0), point, goal, 0.6), False),
        ("A, marqueur à 2 m, vol long (3 s) : atteint",
         reach_contact_a(p("D", 30.0 - stop_distance_m(on_spot) + 2.0, 34.0), point, goal, 3.0), True),
        ("B, marqueur au point, vol 0,7 s : aveugle (non atteint)", reach_contact_b(on_spot, point, goal, 0.7), False),
        ("à sa distance : 3,5 m pour 2,9 m visés", still_at_distance(3.5, 2.9), True),
        ("plus à sa distance : 6,2 m pour 2,9 m visés", still_at_distance(6.2, 2.9), False),
    ]
    for label, got, want in checks:
        print(f"   {label} -> {'OK' if got == want else 'ÉCHEC'} ({got})")
        if got != want:
            raise SystemExit("autotest en échec")


def _q(v):
    v = sorted(v)
    return " / ".join(f"{v[int(x * (len(v) - 1))]:.2f}" for x in (0.25, 0.5, 0.75)) if v else "—"


def _share(results, sel, cond):
    return base._cluster([(sum(1 for r in m["rows"] if sel(r) and cond(r)), sum(1 for r in m["rows"] if sel(r)))
                          for m in results])


def held(r) -> bool:
    return r[1] - r[2] <= AT_DISTANCE_M


def received(r) -> bool:
    return r[7] is not None


def analyse(results, prints=None) -> None:
    n = len(results)
    print(f"matchs : {n}")
    print("== 0. validité de l'instrument")
    if prints:
        with open(prints, encoding="utf-8") as fh:
            ref = {m["match"]: m["empreinte"] for m in json.load(fh)}
        print(f"   empreintes identiques à la référence ({os.path.basename(prints)}) : "
              f"{sum(1 for m in results if ref.get(m['match']) == m['empreinte'])} / {n}")
    rows = [r for m in results for r in m["rows"]]
    hrows = [r for r in rows if held(r)]
    print(f"   départs de passe vers un receveur marqué : {len(rows) / n:.1f} par match ({len(rows)})")
    print(f"   marqueur à sa distance au départ (écart <= 1 m) : {base._fmt(_share(results, lambda r: True, held))} "
          f"({len(hrows)} départs ; M2 20,7 %)")
    print(f"   reproduction de M2 : atteinte modèle B parmi eux {base._fmt(_share(results, held, lambda r: r[5]))} "
          f"(M2 5,0 %) ; tous départs {base._fmt(_share(results, lambda r: True, lambda r: r[5]))} (M2 1,6 %)")

    print("\n== C0 (critère déclaré) : marqueur à sa distance au départ, contact côté but avant le ballon, modèle A")
    c0 = _share(results, held, lambda r: r[4])
    print(f"   atteinte : {base._fmt(c0)}   <- critère déclaré (seuil 5 %)")
    p, lo, hi = c0
    if len(hrows) < MIN_HELD or math.isnan(p):
        issue = "ambiguë (puissance)"
    elif lo > C0_THRESHOLD:
        issue = "positive (conception tenable : contrat de l'étape 2, Fred puis propriétaire)"
    elif hi <= C0_THRESHOLD:
        issue = "négative (condition atteinte : Fred niveau 3 puis propriétaire, aucun code)"
    else:
        issue = "ambiguë (graines 100 à 199, puis le propriétaire)"
    print(f"   ISSUE C0 (règle écrite avant la série) : {issue}")
    print(f"   information : tous départs, modèle A {base._fmt(_share(results, lambda r: True, lambda r: r[4]))} ; "
          f"vol (s) {_q([r[3] for r in hrows])} ; côté but au départ parmi eux "
          f"{base._fmt(_share(results, held, lambda r: r[6]))}")

    print("\n== Q2 (critère déclaré) : passe reçue, marqueur à sa distance au départ ; encore à sa distance au contact")
    q2 = _share(results, lambda r: held(r) and received(r), lambda r: still_at_distance(r[7], r[10]))
    nq2 = sum(1 for r in hrows if received(r))
    print(f"   départs à sa distance et passe reçue par le receveur visé : {nq2}")
    print(f"   encore à sa distance à la réception : {base._fmt(q2)}   <- critère déclaré (contre 50 %)")
    p, lo, hi = q2
    if nq2 < MIN_HELD or math.isnan(p):
        issue2 = "ambiguë (puissance)"
    elif lo > 0.5:
        issue2 = ("positive (le marqueur tenu le reste pendant le vol ; pour les départs où il n'est pas à sa distance, "
                  "l'écart existait déjà au départ)")
    elif hi < 0.5:
        issue2 = ("négative (l'écart naît pendant le vol ; part du receveur et du marqueur (D-44) à la décomposition ; "
                  "cause à diagnostiquer, non attribuée)")
    else:
        issue2 = "ambiguë (graines 100 à 199, puis le propriétaire)"
    print(f"   ISSUE Q2 (règle écrite avant la série) : {issue2}")

    print("\n== information (jamais lue pour les règles)")
    for lab, sel in (("à sa distance au départ", lambda r: held(r) and received(r)),
                     ("pas à sa distance au départ", lambda r: not held(r) and received(r)),
                     ("tous", received)):
        sub = [r for r in rows if sel(r)]
        if not sub:
            continue
        print(f"   {lab:28s} : distance à la réception {_q([r[7] for r in sub])} m (départ {_q([r[1] for r in sub])}) ; "
              f"variation médiane {statistics.median([r[7] - r[1] for r in sub]):+.2f} m ; encore à sa distance "
              f"{base._fmt(_share(results, sel, lambda r: still_at_distance(r[7], r[10])))} ; au contact "
              f"{base._fmt(_share(results, sel, lambda r: r[9]))} ; côté but {base._fmt(_share(results, sel, lambda r: r[8]))}")
    sub = [r for r in hrows if received(r)]
    if sub:
        print(f"   décomposition de la variation pendant le vol (à sa distance, médianes) : receveur "
              f"{statistics.median([r[11] for r in sub]):+.2f} m ; marqueur {statistics.median([r[12] for r in sub]):+.2f} m ;"
              f" receveur qui l'éloigne de plus de 1 m {100 * sum(1 for r in sub if r[11] > 1.0) / len(sub):.1f} % ;"
              f" marqueur qui s'éloigne de plus de 1 m {100 * sum(1 for r in sub if r[12] > 1.0) / len(sub):.1f} %")
    tw_all = lambda r: r[14] is not None and r[14][0]  # noqa: E731
    print(f"   témoin sans passe (Fred) : fenêtre de même durée avant le départ, marqueur à sa distance au début ({sum(1 for r in rows if tw_all(r))}) : "
          f"{base._fmt(_share(results, tw_all, lambda r: r[14][1]))}  (à comparer à Q2)")
    nr = lambda r: held(r) and r[13] is not None  # noqa: E731
    print(f"   à sa distance, premier porteur : non reçue {base._fmt(_share(results, nr, lambda r: r[13] != 'receveur'))} ;"
          f" coupée par le marqueur {base._fmt(_share(results, nr, lambda r: r[13] == 'marqueur'))} ; par un autre "
          f"adversaire {base._fmt(_share(results, nr, lambda r: r[13] == 'autre adversaire'))}")
    sub = [r for r in rows if received(r)]
    if sub:
        print(f"   distance de marquage relue à la réception moins celle du départ : {_q([r[10] - r[2] for r in sub])} m")
    rec = sum(1 for r in rows if received(r))
    print(f"   passes reçues par le receveur visé : {100 * rec / max(1, len(rows)):.1f} % des départs")
    sub = [r for r in hrows if received(r) and r[4]]
    if sub:
        print(f"   à sa distance et contact atteignable (A) : {len(sub) / n:.1f} par match ; au contact à la réception "
              f"{100 * sum(1 for r in sub if r[9]) / len(sub):.1f} %")
    fw = [r for r in hrows if r[0] in base.FORWARDS]
    if fw:
        print(f"   avant-centre à sa distance : {len(fw) / n:.1f} par match ; atteinte A "
              f"{100 * sum(1 for r in fw if r[4]) / len(fw):.1f} %")


def main(argv) -> None:
    pa = argparse.ArgumentParser()
    pa.add_argument("matchs", type=int, nargs="?", default=2)
    pa.add_argument("--processus", type=int, default=1)
    pa.add_argument("--json")
    pa.add_argument("--analyse")
    pa.add_argument("--empreintes")
    a = pa.parse_args(argv)
    if a.analyse:
        with open(a.analyse, encoding="utf-8") as fh:
            analyse(json.load(fh), a.empreintes)
        return
    autotest()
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
