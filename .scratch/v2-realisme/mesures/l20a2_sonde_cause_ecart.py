r"""Sonde du `L20a2` (étape 1, diagnostic, mesure seule ; contrat écrit le 20/12/2026 avant la série) : le marqueur à
7 m de son attaquant au départ de la passe (M2 du `L20a`) est-il la cause de l'échec de tenue (Q0), et d'où vient cet
écart (Q1) ? Sous-classe de la sonde M1 (`l20a_m1_sonde_role_vol.Probe`), lecture seule.

Q0 : parmi les départs où le marqueur, depuis son état réel, ne peut pas atteindre avant le ballon son point de
marquage autour du point de réception (côté but, à `marking_distance_m`), part où le même marqueur « tenu » (à son
point de marquage autour du receveur, avec la vitesse du receveur) l'aurait pu.
Q1 : parmi les départs avec un écart > 2 m, classes C1 relais, C3 nouvelle tâche, C2 le point fuit, C4 ne court pas,
C5 en approche (définitions : ticket `.scratch/v2-realisme/issues/L20a2-tenue-du-marquage.md`).
Les seuils de lecture (1 s, 2 s, 2 m, 0,5 m/s, 2 m/s) ne sont pas des constantes du moteur.

Usage (PC) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l20a2_sonde_cause_ecart.py 100 --processus 18 \
    --json f.json --empreintes .scratch\v2-realisme\mesures\L20a1-v4-sonde-100.json"""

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
from collections import Counter, deque  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from dataclasses import replace  # noqa: E402

import l20a_m1_sonde_role_vol as m1  # noqa: E402
import l20a_sonde_marquage as base  # noqa: E402
from v2engine import defense as defense_module  # noqa: E402
from v2engine import freinage, hauteur  # noqa: E402
from v2engine.bloc import ARRIVAL_M  # noqa: E402
from v2engine.condition import effective_rating  # noqa: E402
from v2engine.anticipation import reaction_delay_s, receiving_point  # noqa: E402
from v2engine.defense import DANGER_M, MARQUAGE, arrival_time_s, marking_distance_m, own_goal  # noqa: E402
from v2engine.geometry import Vec2, clamp_to_pitch  # noqa: E402
from v2engine.movement import PlayerState, max_speed_mps, time_to_reach_s  # noqa: E402
from v2engine.reception import attacking_goal  # noqa: E402

RECENT_S = 1.0     # titre récent (seuil de lecture, M2)
HANDOVER_S = 2.0   # relais : autre marqueur de l'attaquant dans les 2 s
GAP_M = 2.0        # écart à la distance de marquage (seuil de M2)
CLOSING_MPS = 0.5  # rapprochement minimal du point sur la dernière seconde
SPOT_MPS = 2.0     # point qui fuit : déplacement à allure de course
ENTERED_S = 1.0    # entrée récente de l'attaquant dans DANGER_M (information)


def goal_side(point: Vec2, goal: Vec2, distance: float) -> Vec2:
    """Même construction que `defense._goal_side` (privée) : à `distance` de `point`, vers `goal`."""
    to_goal = goal - point
    n = to_goal.length()
    if n < 1e-9:
        return point
    return clamp_to_pitch(point + to_goal * (min(distance, n) / n))


def can_hold_b(marker: PlayerState, point: Vec2, goal: Vec2, flight_s: float) -> bool:
    """Modèle B (contrat initial, information seulement) : le délai de réaction compté comme un temps à l'arrêt."""
    spot = goal_side(point, goal, marking_distance_m(marker))
    return arrival_time_s(marker, spot) + reaction_delay_s(marker) <= flight_s


def can_hold(marker: PlayerState, point: Vec2, goal: Vec2, flight_s: float) -> bool:
    """Modèle A (décision du propriétaire du 20/12/2026) : pendant son délai de réaction (Anticipation), le marqueur
    continue sur sa lancée, puis court vers son point : `movement.time_to_reach_s(..., delay_s=délai)`, la loi du
    moteur (L163). Point atteint à `bloc.ARRIVAL_M` près (constante existante). Vol plus court que le délai : sa
    position sur sa lancée à l'arrivée du ballon."""
    spot = goal_side(point, goal, marking_distance_m(marker))
    delay = reaction_delay_s(marker)
    if flight_s <= delay:
        return (marker.position + marker.velocity * flight_s).distance_to(spot) <= ARRIVAL_M
    if (marker.position + marker.velocity * delay).distance_to(spot) <= ARRIVAL_M:
        return True
    return time_to_reach_s(marker, spot, delay_s=delay) <= flight_s


def receiving_point_a(receiver: PlayerState, ball) -> tuple[Vec2, float] | None:
    """Variante d'information (point 3 du propriétaire, symétrie) : le receveur continue sur sa lancée pendant son délai
    de réaction, puis court au ballon à sa vitesse de pointe (même échantillonnage que `anticipation.meeting_point`).
    Comportement que le moteur n'a pas (son receveur part sans délai) : déclaré comme tel. Ballons au sol seulement."""
    if not ball.landed and hauteur.time_to_ground(ball.z, ball.vz) > 0.0:
        return None
    speed = max_speed_mps(effective_rating(receiver, "Pace"))
    delay = reaction_delay_s(receiver)
    horizon = freinage.time_to_slow(ball.velocity.length(), 0.0)
    t = 0.0
    while t < horizon:
        point = freinage.position_after(ball.position, ball.velocity, t)
        start = receiver.position + receiver.velocity * min(t, delay)
        if start.distance_to(point) <= speed * max(0.0, t - delay):
            return clamp_to_pitch(point), t
        t += 0.1
    return clamp_to_pitch(freinage.stop_position(ball.position, ball.velocity)), horizon


def held_marker(marker: PlayerState, receiver: PlayerState, goal: Vec2) -> PlayerState:
    """Contrefactuel « marqueur tenu » : à son point de marquage autour du receveur, avec la vitesse du receveur."""
    return replace(marker, position=goal_side(receiver.position, goal, marking_distance_m(marker)),
                   velocity=receiver.velocity)


def classify(age: float, handover: bool, closing: float | None, spot_speed: float | None) -> str:
    if age < RECENT_S:
        return "C1" if handover else "C3"
    if closing is None or spot_speed is None:
        return "indéfini"
    if closing >= CLOSING_MPS:
        return "C5"
    return "C2" if spot_speed >= SPOT_MPS else "C4"


class Probe(m1.Probe):
    def __init__(self) -> None:
        super().__init__()
        self.since: dict[tuple[str, str], float] = {}
        self.acq: dict[tuple[str, str], tuple] = {}  # (relais, rôle précédent, entrée récente, écart à l'attribution)
        self.last_marker: dict[str, tuple[str, float]] = {}
        self.prev_roles: dict[str, str] = {}
        self.danger_since: dict[str, float] = {}
        self.hist: dict[tuple[str, str], deque] = {}
        self.snap: dict[str, tuple] = {}
        self.l2rows: list = []

    def update(self, real):
        inner = super().update(real)
        probe = self

        def wrapped(self, players, ball, bloc, now_s, situations=None, memory=None):
            was = probe.had_holder
            inner(self, players, ball, bloc, now_s, situations, memory)
            if ball.holder is not None:
                probe._on_holder(self, players, ball, now_s)
                return
            f = probe.cur
            if not was or f is None or f.get("l20a2") or f["marqueur"] is None:
                return
            f["l20a2"] = True
            probe._on_departure(f, players, ball)
        return wrapped

    def _on_holder(self, roles, players, ball, now_s) -> None:
        holder = next((p for p in players if p.name == ball.holder), None)
        by_name = {p.name: p for p in players}
        if holder is not None:
            goal = own_goal("away" if holder.team == "home" else "home")
            for p in players:
                if p.team == holder.team and p.poste != "GK" and p.name != holder.name \
                        and p.position.distance_to(goal) <= DANGER_M:
                    self.danger_since.setdefault(p.name, now_s)
                else:
                    self.danger_since.pop(p.name, None)
        cur = {(n, a.mate): a for n, a in roles.assignments.items() if a.role == MARQUAGE}
        for key, a in cur.items():
            m, att = key
            if key not in self.since:
                self.since[key] = now_s
                last = self.last_marker.get(att)
                handover = last is not None and last[0] != m and now_s - last[1] <= HANDOVER_S
                ds = by_name[m].position.distance_to(a.target) if m in by_name else math.nan
                entered = att in self.danger_since and now_s - self.danger_since[att] <= ENTERED_S
                self.acq[key] = (handover, self.prev_roles.get(m, "aucun"), entered, ds)
                self.hist[key] = deque(maxlen=40)
            if m in by_name:
                self.hist[key].append((now_s, by_name[m].position.distance_to(a.target), a.target))
        for key in [k for k in self.since if k not in cur]:
            self.since.pop(key, None)
            self.acq.pop(key, None)
            self.hist.pop(key, None)
        for (m, att) in cur:
            self.last_marker[att] = (m, now_s)
        self.prev_roles = {n: a.role for n, a in roles.assignments.items()}
        self.snap = {a.mate: (n, a.target, now_s) for n, a in roles.assignments.items() if a.role == MARQUAGE}

    def _on_departure(self, f, players, ball) -> None:
        snap = self.snap.get(f["receveur"])
        m = next((p for p in players if p.name == f["marqueur"]), None)
        rec = next((p for p in players if p.name == f["receveur"]), None)
        if snap is None or m is None or rec is None or snap[0] != m.name:
            return
        key = (m.name, rec.name)
        t_last = snap[2]
        goal = attacking_goal(rec.team)
        point = clamp_to_pitch(receiving_point(rec, ball))
        dist = ball.position.distance_to(point)
        tv = freinage.travel_time_s(dist, ball.velocity.length())
        if tv is None:
            tv = freinage.time_to_slow(ball.velocity.length(), 0.0)
        d = m.position.distance_to(rec.position)
        md = marking_distance_m(m)
        actual = can_hold(m, point, goal, tv)
        held = can_hold(held_marker(m, rec, goal), point, goal, tv)
        held_own = can_hold(replace(held_marker(m, rec, goal), velocity=m.velocity), point, goal, tv)
        actual_b = can_hold_b(m, point, goal, tv)
        held_b = can_hold_b(held_marker(m, rec, goal), point, goal, tv)
        ra = receiving_point_a(rec, ball)
        ra_actual = ra_held = None
        if ra is not None:
            ra_actual = can_hold(m, ra[0], goal, ra[1])
            ra_held = can_hold(held_marker(m, rec, goal), ra[0], goal, ra[1])
        age = t_last - self.since.get(key, t_last)
        handover, prevrole, entered, gap0 = self.acq.get(key, (False, "aucun", False, math.nan))
        closing = spot_speed = None
        h = self.hist.get(key)
        if h:
            old = next((e for e in reversed(h) if t_last - e[0] >= RECENT_S - 1e-6), None)
            new = h[-1]
            if old is not None and new[0] - old[0] > 1e-6:
                dt = new[0] - old[0]
                closing = (old[1] - new[1]) / dt
                spot_speed = new[2].distance_to(old[2]) / dt
        cls = classify(age, handover, closing, spot_speed)
        self.l2rows.append([rec.poste, round(d, 3), round(md, 3), round(age, 3), bool(actual), bool(held), cls,
                          prevrole, bool(entered), None if math.isnan(gap0) else round(gap0, 3),
                          None if closing is None else round(closing, 3),
                          None if spot_speed is None else round(spot_speed, 3), round(tv, 3), bool(held_own),
                            bool(actual_b), bool(held_b), ra_actual, ra_held])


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
    return {"match": i, "empreinte": base.fingerprint(trace), "rows": probe.l2rows}


def autotest() -> None:
    print("autotest :")

    def p(name, team, x, y, vx=0.0):
        return PlayerState(name=name, team=team, poste="DC", position=Vec2(x, y), velocity=Vec2(vx, 0.0), pace=60,
                           acceleration=60, stamina=60, home_target=Vec2(x, y), attributes=None)
    goal = Vec2(0.0, 34.0)
    rec = p("A", "away", 30.0, 34.0)
    near = held_marker(p("D", "home", 80.0, 34.0), rec, goal)
    checks = [
        ("marqueur tenu, vol long (3 s) : atteint", can_hold(near, Vec2(30.0, 34.0), goal, 3.0), True),
        ("modèle A, marqueur tenu, vol réaliste (0,7 s) : atteint", can_hold(near, Vec2(30.0, 34.0), goal, 0.7), True),
        ("modèle B, marqueur tenu, vol réaliste (0,7 s) : aveugle (non atteint)",
         can_hold_b(near, Vec2(30.0, 34.0), goal, 0.7), False),
        ("modèle A, marqueur lancé sur le point, vol 0,7 s : atteint",
         can_hold(p("D", "home", 30.0, 34.0, vx=-4.0), Vec2(30.0, 34.0), goal, 0.7), True),
        ("marqueur à 40 m, vol court (0,6 s) : non atteint", can_hold(p("D", "home", 70.0, 34.0), Vec2(30.0, 34.0),
                                                                     goal, 0.6), False),
        ("C1 relais", classify(0.4, True, None, None) == "C1", True),
        ("C3 nouvelle tâche", classify(0.4, False, None, None) == "C3", True),
        ("C2 le point fuit", classify(2.0, False, 0.1, 3.0) == "C2", True),
        ("C4 ne court pas", classify(2.0, False, 0.1, 1.0) == "C4", True),
        ("C5 en approche", classify(2.0, False, 1.5, 3.0) == "C5", True),
    ]
    for label, got, want in checks:
        print(f"   {label} -> {'OK' if got == want else 'ÉCHEC'}")
        if got != want:
            raise SystemExit("autotest en échec")


def _q(v):
    v = sorted(v)
    return " / ".join(f"{v[int(x * (len(v) - 1))]:.2f}" for x in (0.25, 0.5, 0.75)) if v else "—"


def _share(results, sel, cond):
    return base._cluster([(sum(1 for r in m["rows"] if sel(r) and cond(r)), sum(1 for r in m["rows"] if sel(r)))
                          for m in results])


def _issue(t):
    p, lo, hi = t
    if math.isnan(p):
        return "ambiguë"
    return "positive" if lo > 0.5 else ("négative" if hi < 0.5 else "ambiguë")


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
    print(f"   départs de passe vers un receveur marqué : {len(rows) / n:.1f} par match ({len(rows)})")
    gap = [r[1] - r[2] for r in rows]
    print(f"   reproduction de M2 : écart médian {statistics.median(gap):.2f} m (M2 4,38) ; distance médiane "
          f"{statistics.median([r[1] for r in rows]):.2f} m (M2 7,17) ; titre récent "
          f"{base._fmt(_share(results, lambda r: True, lambda r: r[3] < RECENT_S))} (M2 31,9 %)")

    print("\n== Q0 (critère déclaré) : parmi les départs en échec de capacité, part où le marqueur tenu aurait atteint")
    fails = sum(1 for r in rows if not r[4])
    q0 = _share(results, lambda r: not r[4], lambda r: r[5])
    print(f"   départs en échec de capacité : {fails} ({100 * fails / max(1, len(rows)):.1f} % ; seuil de lecture 2 000)")
    print(f"   marqueur tenu aurait atteint : {base._fmt(q0)}   <- critère déclaré")
    fail_share = fails / max(1, len(rows))
    issue0 = "ambiguë" if fails < 2000 else _issue(q0)
    if issue0 == "positive" and fail_share < 0.20:
        issue0 = "ambiguë"  # cause sans poids (Fred, niveau 1) : retour au propriétaire
    print(f"   ISSUE Q0 (règle écrite avant la série) : {issue0}")
    print(f"   information : capacité réelle {base._fmt(_share(results, lambda r: True, lambda r: r[4]))} ; "
          f"capacité tenue {base._fmt(_share(results, lambda r: True, lambda r: r[5]))} ; temps de vol (s) "
          f"{_q([r[12] for r in rows])}")
    print(f"   modèle B (essai, délai à l'arrêt) : capacité réelle {base._fmt(_share(results, lambda r: True, lambda r: r[14]))}"
          f" ; tenue {base._fmt(_share(results, lambda r: True, lambda r: r[15]))} ; Q0 B "
          f"{base._fmt(_share(results, lambda r: not r[14], lambda r: r[15]))}")
    gr = lambda r: r[16] is not None  # noqa: E731
    print(f"   variante receveur en modèle A (déclarée, absente du moteur ; ballons au sol, "
          f"{100 * sum(1 for r in rows if gr(r)) / max(1, len(rows)):.1f} % des départs) : Q0 "
          f"{base._fmt(_share(results, lambda r: gr(r) and not r[16], lambda r: r[17]))} ; échec "
          f"{base._fmt(_share(results, gr, lambda r: not r[16]))}")
    print(f"   second contrefactuel (point tenu, vitesse réelle du marqueur), parmi les échecs : "
          f"{base._fmt(_share(results, lambda r: not r[4], lambda r: r[13]))} ; tenu mais pas à vitesse réelle : "
          f"{base._fmt(_share(results, lambda r: not r[4] and r[5], lambda r: not r[13]))}")

    print(f"\n== Q1 : parmi les départs avec un écart > {GAP_M:.0f} m, classes "
          f"({'lue' if issue0 == 'positive' else 'information seulement, Q0 non positive'})")
    sel = lambda r: (not r[4]) and r[1] - r[2] > GAP_M  # noqa: E731  (intersection, Fred niveau 1)
    print(f"   départs en échec et avec écart > 2 m : {sum(1 for r in rows if sel(r)) / n:.1f} par match")
    labels = {"C1": "relais (H1)", "C3": "nouvelle tâche (H3)", "C2": "le point fuit (H2)", "C4": "ne court pas",
              "C5": "en approche", "indéfini": "indéfini"}
    shares = {}
    for c, lab in labels.items():
        shares[c] = _share(results, sel, lambda r, c=c: r[6] == c)
        print(f"   {c} {lab:<22}: {base._fmt(shares[c])}")
    winners = [c for c in ("C1", "C2", "C3", "C4", "C5") if _issue(shares[c]) == "positive"]
    if winners and winners[0] == "C5":
        issue1 = "ambiguë (C5 en approche : couche non désignée)"
    else:
        issue1 = f"positive ({winners[0]})" if winners else "ambiguë (aucune classe au-dessus de 50 %)"
    print(f"   ISSUE Q1 (règle écrite avant la série) : {issue1 if issue0 == 'positive' else 'non lue'}")

    allgap = lambda r: r[1] - r[2] > GAP_M  # noqa: E731
    print("\n== information (jamais lue pour les règles)")
    print("   classes sur l'écart > 2 m seul : " + " ; ".join(
        f"{c} {base._fmt(_share(results, allgap, lambda r, c=c: r[6] == c))}" for c in labels))
    big = [r for r in rows if sel(r)]  # intersection
    prev = Counter(r[7] for r in big if r[3] < RECENT_S)
    tot = sum(prev.values()) or 1
    print("   titre récent, rôle précédent du marqueur : " +
          " ; ".join(f"{k} {100 * v / tot:.1f} %" for k, v in prev.most_common()))
    rec_ = [r for r in big if r[3] < RECENT_S]
    if rec_:
        print(f"   titre récent, attaquant entré dans DANGER_M depuis moins de 1 s : "
              f"{100 * sum(1 for r in rec_ if r[8]) / len(rec_):.1f} %")
    print(f"   écart > 2 m, distance au point à l'attribution (m) : {_q([r[9] for r in big if r[9] is not None])}")
    print(f"   titre stable, rapprochement (m/s) : {_q([r[10] for r in big if r[10] is not None])} ; "
          f"vitesse du point (m/s) {_q([r[11] for r in big if r[11] is not None])}")
    fw = [r for r in rows if r[0] in base.FORWARDS]
    if fw:
        print(f"   avant-centre : distance {_q([r[1] for r in fw])} m ; écart {_q([r[1] - r[2] for r in fw])} ; "
              f"ancienneté {_q([r[3] for r in fw])} s ; capacité réelle {100 * sum(1 for r in fw if r[4]) / len(fw):.1f} %"
              f" ; tenue {100 * sum(1 for r in fw if r[5]) / len(fw):.1f} %")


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
