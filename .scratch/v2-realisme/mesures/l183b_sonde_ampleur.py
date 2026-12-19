r"""Sonde M1 du `L183b` (ampleur du déplacement du bloc, DEC-166), mesure seule, moteur inchangé : lecture seule, aucun
tirage ajouté. La loi proposée par Fred (DEC-166) est **calculée sans être appliquée** à chaque seconde où elle
s'appliquerait : pressing d'équipe actif, porteur adverse, aucun rôle `COUVERTURE` attribué dans l'équipe qui défend.

Loi calculée (DEC-166) : P = `_goal_side(porteur, but, COVER_DEPTH_M)` ; T = `arrival_time_s(porteur, P)` ; candidats =
joueurs de champ sans rôle (`roles.assignments`, `roles.reserved`) ; place R_j = `bloc.reference` ; budget
b_j = T - `reaction_delay_s(j)` ; rayon r_j = plus grande distance à P depuis laquelle `arrival_time_s` d'une copie de j
à l'arrêt reste <= b_j (bissection ; 0 si b_j <= 0) ; déplacement retenu = point de norme minimale de l'union des
disques (P - R_j, r_j), coupée par 0 <= montée <= marge sous le plafond de la dernière ligne (attaquant le plus avancé
+ `TRAP_DEPTH_M` - gain de vitesse, positions vraies) ; intersection vide : montée = marge et alignement latéral sur P
pour le candidat à l'écart restant le plus petit (« bloqué »).

Côté opposé : adversaires de champ du côté du terrain opposé au ballon ; isolement = distance au plus proche des places
du bloc (toutes les places de champ, `bloc.reference`) ; relevé avant et après translation des places par le
déplacement ; part des secondes où le plus isolé est à plus de 15 m de toute place (définition de mesure de D-39).
Hypothèse et règle de lecture : ticket `L183b`, section « Sonde M1 », écrites avant la série.

Usage (PC) :
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l183b_sonde_ampleur.py 100 --processus 18 --json f.json
  analyse seule : ... --analyse f.json [--empreintes L183-sonde-100.json]"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
sys.path.insert(1, os.path.abspath(os.path.join(HERE, "..", "..", "..", "src")))
sys.path.insert(2, HERE)

import scripts.processus  # noqa: E402,F401  (en premier : un seul fil de calcul numérique, L159)

import argparse  # noqa: E402
import dataclasses  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import random  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

import l172_sonde_couvreur as l172  # noqa: E402
from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from scripts.v2_indicators import PRESS_RADIUS_M, in_cover_zone  # noqa: E402
from v2engine import bloc as bloc_module  # noqa: E402
from v2engine import defense as defense_module  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.anticipation import reaction_delay_s  # noqa: E402
from v2engine.defense import COUVERTURE, COVER_DEPTH_M, _goal_side, arrival_time_s, own_goal  # noqa: E402
from v2engine.geometry import PITCH_LENGTH_M, Vec2  # noqa: E402
from v2engine.movement import reachable_speed_mps  # noqa: E402
from v2engine.offside import TRAP_DEPTH_M  # noqa: E402
from v2engine.situation import DEFENSE_PLACEE  # noqa: E402

ISOLATED_M = 15.0  # définition de mesure de D-39 (ailier opposé à plus de 15 m de tout défenseur), pas une loi
_R_MAX_M = 80.0
_ZERO = Vec2(0.0, 0.0)


def _radius(player, spot: Vec2, budget: float) -> float:
    """Plus grande distance à `spot` depuis laquelle une copie de `player` à l'arrêt y arrive en `budget` s au plus.
    À l'arrêt, le temps ne dépend que de la distance : la direction est indifférente."""
    if budget <= 0.0:
        return 0.0

    def t(d: float) -> float:
        return arrival_time_s(dataclasses.replace(player, position=Vec2(spot.x + d, spot.y), velocity=_ZERO), spot)
    if t(_R_MAX_M) <= budget:
        return _R_MAX_M
    lo, hi = 0.0, _R_MAX_M
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if t(mid) <= budget else (lo, mid)
    return lo


def _min_norm(cx: float, cy: float, r: float, fwd: float, low: float, high: float):
    """Point (dx, dy) de norme minimale du disque de centre (cx, cy) et de rayon r, coupé par low <= fwd*dx <= high ;
    None si l'intersection est vide. `high` peut être math.inf."""
    best = None

    def offer(dx, dy):
        nonlocal best
        m = fwd * dx
        if low - 1e-9 <= m <= high + 1e-9 and (dx - cx) ** 2 + (dy - cy) ** 2 <= r * r + 1e-6:
            if best is None or dx * dx + dy * dy < best[0] * best[0] + best[1] * best[1]:
                best = (dx, dy)
    norm = math.hypot(cx, cy)
    if norm <= r:
        offer(0.0, 0.0)
    elif norm > 0.0:
        k = 1.0 - r / norm
        offer(cx * k, cy * k)
    for m in (low, high):
        if math.isinf(m):
            continue
        dx = fwd * m
        if abs(dx - cx) <= r:
            h = math.sqrt(max(r * r - (dx - cx) ** 2, 0.0))
            offer(dx, min(max(0.0, cy - h), cy + h))
    return best


class Probe(l172.Probe):
    def __init__(self) -> None:
        super().__init__()
        self.bloc = None
        self.rows: list[list] = []

    def update(self, real):
        probe = self

        def keep(self_, players, ball, bloc, now_s, situations=None, memory=None):
            probe.bloc = bloc
            return real(self_, players, ball, bloc, now_s, situations, memory)
        return super().update(keep)

    def sample(self, roles, players, ball, now_s, situations) -> None:
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        if holder is None or self.bloc is None:
            return
        team = "away" if holder.team == "home" else "home"
        if roles.trigger_until.get(team, 0.0) <= now_s:
            return  # pressing d'équipe inactif : la loi ne s'applique pas
        if any(a.role == COUVERTURE for n, a in roles.assignments.items()
               if any(p.name == n and p.team == team for p in players)):
            return  # couvreur attribué : la loi ne s'applique pas
        bloc = self.bloc
        if team not in bloc.lines:
            return
        goal = own_goal(team)
        fwd = 1.0 if team == "home" else -1.0
        own = [p for p in players if p.team == team and p.poste != "GK"]
        rivals = [p for p in players if p.team != team and p.poste != "GK"]
        situation = (situations or {}).get(team, DEFENSE_PLACEE)
        half_own = holder.position.distance_to(Vec2(goal.x, holder.position.y)) <= PITCH_LENGTH_M / 2.0
        pressers = [d for d in own if d.position.distance_to(holder.position) < PRESS_RADIUS_M]
        presser = min(pressers, key=lambda d: d.position.distance_to(holder.position)) if pressers else None
        l183 = (not half_own and presser is not None
                and not any(d is not presser and in_cover_zone(holder.position, goal, d.position) for d in own))
        spot = _goal_side(holder.position, goal, COVER_DEPTH_M)
        T = arrival_time_s(holder, spot)
        places = {p.name: bloc.reference(p, holder.position, situation, now_s) for p in own}
        engaged = set(roles.assignments) | set(roles.reserved)
        cands = [p for p in own if p.name not in engaged]
        if not cands:
            return
        # plafond de la dernière ligne (bloc.py:634-641, positions vraies)
        progress = bloc_module._progress
        deepest = max(rivals, key=lambda p: -progress(team, p.position.x))
        back = min(progress(team, p.home_target.x) for p in own)
        slowest = min(reachable_speed_mps(p) for p in own if progress(team, p.home_target.x) <= back + 1.0)
        gain = max(0.0, 1.0 - slowest / reachable_speed_mps(deepest)) * bloc_module.CUSHION_RUN_M
        cap = progress(team, deepest.position.x) + TRAP_DEPTH_M - gain
        line = bloc.lines[team]
        margin = max(0.0, cap - line)
        best_free, best, info = None, None, None
        for p in cands:
            R = places[p.name]
            b = T - reaction_delay_s(p)
            r = _radius(p, spot, b)
            cx, cy = spot.x - R.x, spot.y - R.y
            free = _min_norm(cx, cy, r, fwd, 0.0, math.inf)
            if free is not None and (best_free is None or math.hypot(*free) < math.hypot(*best_free)):
                best_free = free
            cut = _min_norm(cx, cy, r, fwd, 0.0, margin)
            if cut is not None and (best is None or math.hypot(*cut) < math.hypot(*best)):
                best, info = cut, (b, r, False)
        if best is None:  # plafond atteint : montée jusqu'au plafond, alignement latéral sur P, écart restant minimal
            gaps = []
            for p in cands:
                R = places[p.name]
                b = T - reaction_delay_s(p)
                r = _radius(p, spot, b)
                d = (fwd * margin, spot.y - R.y)
                rest = math.hypot(spot.x - R.x - d[0], spot.y - R.y - d[1]) - r
                gaps.append((rest, d, b, r))
            rest, best, b, r = min(gaps, key=lambda g: g[0])
            info = (b, r, True)
        dx, dy = best
        rise = fwd * dx
        toward = 1.0 if (holder.position.y - bloc_module._CENTER.y) * dy > 0.0 else (0.0 if dy == 0.0 else -1.0)
        side = 1.0 if holder.position.y >= bloc_module._CENTER.y else -1.0
        weak = [q for q in rivals if q is not holder and (q.position.y - bloc_module._CENTER.y) * side < 0.0]

        def isolation(shift_x: float, shift_y: float) -> float | None:
            if not weak:
                return None
            return max(min(math.hypot(q.position.x - (pl.x + shift_x), q.position.y - (pl.y + shift_y))
                           for pl in places.values()) for q in weak)
        free_rise = fwd * best_free[0] if best_free is not None else None
        self.rows.append([
            "propre" if half_own else "adverse", situation, l183,
            round(math.hypot(dx, dy), 3), round(rise, 3), round(abs(dy), 3), toward,
            info[2], round(info[0], 3), round(info[1], 3), round(margin, 3),
            round(free_rise, 3) if free_rise is not None else None,
            round(line + rise - progress(team, deepest.position.x), 3),
            None if isolation(0.0, 0.0) is None else round(isolation(0.0, 0.0), 3),
            None if isolation(dx, dy) is None else round(isolation(dx, dy), 3),
        ])


def play(i: int) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    cls = defense_module.DefensiveRoles
    real = (cls.update, cls._counter_press, cls.start_team_press)
    cls.update, cls._counter_press, cls.start_team_press = probe.update(real[0]), probe.counter_press(real[1]), \
        probe.start_team_press(real[2])
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0)
    finally:
        cls.update, cls._counter_press, cls.start_team_press = real
    return {"match": i, "empreinte": fingerprint(trace), "lignes": probe.rows}


# --- lecture --------------------------------------------------------------------------------------------------------
# ligne : [moitié, situation, sous-ensemble L183, |δ|, montée, |latéral|, vers le ballon (+1/0/-1), bloqué, b, r, marge,
#          montée sans plafond, ligne après - progression de l'attaquant le plus avancé, isolement avant, après]

def _q(values) -> str:
    v = sorted(x for x in values if x is not None)
    return " / ".join(f"{v[int(x * (len(v) - 1))]:.2f}" for x in (0.25, 0.5, 0.75)) if v else "—"


def _strata(results, pred):
    return [[r for r in m["lignes"] if pred(r)] for m in results]


def _report(groups, label: str) -> None:
    n = sum(len(g) for g in groups)
    print(f"\n== {label} : {n} secondes")
    if not n:
        return
    rows = [r for g in groups for r in g]
    print(f"   |δ| (m) : {_q(r[3] for r in rows)} ; montée {_q(r[4] for r in rows)} ; latéral {_q(r[5] for r in rows)}")
    print(f"   déplacement nul (une place déjà à portée) : {l172._fmt(l172._cluster([(sum(r[3] < 1e-6 for r in g), len(g)) for g in groups]))}")
    print(f"   latéral vers le ballon, parmi les déplacements latéraux : "
          f"{l172._fmt(l172._cluster([(sum(r[6] > 0 for r in g), sum(r[6] != 0 for r in g)) for g in groups]))}")
    print(f"   plafond limitant (montée sans plafond > marge) : "
          f"{l172._fmt(l172._cluster([(sum(1 for r in g if r[11] is None or r[11] > r[10] + 1e-6), len(g)) for g in groups]))}")
    print(f"   bloqué (aucun candidat à portée même au plafond) : "
          f"{l172._fmt(l172._cluster([(sum(1 for r in g if r[7]), len(g)) for g in groups]))}")
    print(f"   budget b du candidat retenu <= 0 : {l172._fmt(l172._cluster([(sum(1 for r in g if r[8] <= 0), len(g)) for g in groups]))}")
    print(f"   b (s) {_q(r[8] for r in rows)} ; r (m) {_q(r[9] for r in rows)} ; marge sous le plafond (m) {_q(r[10] for r in rows)} ;"
          f" montée sans plafond (m) {_q(r[11] for r in rows)}")
    print(f"   dernière ligne après - attaquant le plus avancé (m, > 0 : ligne au-dessus de lui) : {_q(r[12] for r in rows)}")
    pairs = [(r[13], r[14]) for r in rows if r[13] is not None]
    print(f"   côté opposé, isolement du plus libre (m) : avant {_q(a for a, _ in pairs)} ; après {_q(b for _, b in pairs)} ;"
          f" écart apparié {_q(b - a for a, b in pairs)}")
    before = l172._cluster([(sum(1 for r in g if r[13] is not None and r[13] > ISOLATED_M),
                             sum(1 for r in g if r[13] is not None)) for g in groups])
    after = l172._cluster([(sum(1 for r in g if r[14] is not None and r[14] > ISOLATED_M),
                            sum(1 for r in g if r[14] is not None)) for g in groups])
    diff = l172._cluster([(sum((r[14] > ISOLATED_M) - (r[13] > ISOLATED_M) for r in g if r[13] is not None),
                           sum(1 for r in g if r[13] is not None)) for g in groups])
    print(f"   plus libre du côté opposé à plus de {ISOLATED_M:.0f} m de toute place : avant {l172._fmt(before)} ; "
          f"après {l172._fmt(after)} ; écart apparié {l172._fmt(diff)}")


def analyse(results: list[dict], prints: str | None = None) -> None:
    print(f"matchs : {len(results)}")
    if prints:
        with open(prints, encoding="utf-8") as f:
            data = json.load(f)
        rows = data["matchs"] if isinstance(data, dict) else data
        ref = {m["match"]: m["empreinte"] for m in rows}
        same = sum(1 for m in results if ref.get(m["match"]) == m["empreinte"])
        print(f"empreintes identiques à la référence ({os.path.basename(prints)}) : {same} / {len(results)}")
    _report(_strata(results, lambda r: r[2]), "ligne principale : sous-ensemble du L183 (moitié adverse, non couvert)")
    _report(_strata(results, lambda r: True), "domaine entier de la loi (pressing actif, sans couvreur attribué)")
    for half in ("adverse", "propre"):
        for sit in ("défense placée", "transition défensive"):
            _report(_strata(results, lambda r, h=half, s=sit: r[0] == h and r[1] == s), f"strate {half} / {sit}")


def main(argv: list[str]) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=10)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--json")
    parser.add_argument("--analyse")
    parser.add_argument("--empreintes")
    args = parser.parse_args(argv)
    if args.analyse:
        with open(args.analyse, encoding="utf-8") as f:
            analyse(json.load(f), args.empreintes)
        return
    started = time.perf_counter()
    indices = list(range(args.debut, args.debut + args.matchs))
    workers = max(1, min(args.processus, args.matchs))
    if workers == 1:
        results = [play(i) for i in indices]
    else:
        with ProcessPoolExecutor(workers) as pool:
            results = list(pool.map(play, indices))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False)
    analyse(results, args.empreintes)
    print(f"durée : {(time.perf_counter() - started) / 60.0:.1f} min")


if __name__ == "__main__":
    main(sys.argv[1:])
