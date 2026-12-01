r"""Relevé des pertes près de son but (V2, ticket v2-realisme/44) : sans changer le moteur, à chaque décision d'un porteur
à `ZONE_M` ou moins de son but, relève le risque pris (option choisie, chance de réussite annoncée, pression), les
solutions courtes sûres offertes par ses coéquipiers (combien, qui, où) et le jeu long jouable ; puis, dans la trace,
chaque perte de balle près de son but (type, poste, décision qui l'a précédée) et les buts encaissés dans les 15 s.

Les branchements enveloppent des fonctions du moteur (`match.choose_action`, `match._record_decision`) et n'appellent
que des fonctions sans tirage (`pass_success_probability`, `pressure`, `dribble_loss_probability`) : mêmes matchs qu'à
`measure_v2` (graines `AUDIT_SEED + i`), mêmes empreintes (test `tests/test_mesure_pertes.py`).

Seuils de mesure validés par le propriétaire le 01/12/2026 (ticket `.scratch/v2-realisme/issues/44-*.md`).

Usage (PC) : .venv\Scripts\python.exe -m scripts.mesure_pertes 100 --processus 19 [--debut 0] [--json pertes.json]"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
import time
from bisect import bisect_right
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts.graines_validation import check_series
from v2engine import match
from v2engine.bloc import BUILD_UP_ZONE_M
from v2engine.decision import DECISION_INTERVAL_S, dribble_loss_probability
from v2engine.geometry import PITCH_LENGTH_M
from v2engine.off_ball import OPEN_LANE_PROBABILITY
from v2engine.possession import LONG_PASS_M, PRESSURE_RADIUS_M, pass_success_probability, pressure
from v2engine.trace import BUT, PASSE, PERTE, REMISE

AUDIT_SEED = 20260923  # graines du banc (`scripts.measure_v2`)
ZONE_M = BUILD_UP_ZONE_M  # près de son but : 35 m ou moins de sa ligne de but
SAFE_STRICT = 0.85  # passe courte sûre
SAFE_LOOSE = OPEN_LANE_PROBABILITY  # 0,70 : passe moyenne du moteur, donné pour comparaison
SHORT_MAX_M = LONG_PASS_M  # passe courte : 25 m au plus
LONG_SAFE = 0.70  # jeu long jouable : réussite en l'air avant le second ballon
LEVEL_M = 5.0  # à hauteur du porteur : ± 5 m dans la longueur
WIDE_M = 10.0  # solution écartée : plus de 10 m dans la largeur
LINK_S = 4.0  # perte liée à la dernière décision du joueur, 4 s au plus avant
GOAL_WINDOW_S = 15.0  # but encaissé après la perte (comme le 43i)
CALIBRATION_STEP = 0.10
CALIBRATION_MIN = 30
SECONDS_PER_MATCH = 80.0  # un match de 90 min sur un processus, relevé compris
PARALLEL_EFFICIENCY = 0.65

FAMILIES = {"GK": "gardien", "DC": "central", "LB": "latéral", "RB": "latéral", "LWB": "latéral", "RWB": "latéral",
            "MDC": "milieu défensif", "MC": "milieu"}


def family(poste: str) -> str:
    return FAMILIES.get(poste, "offensif")


def from_own_goal(team: str, x: float) -> float:
    """Distance à sa ligne de but (le domicile défend x = 0, sans changement de côté dans le moteur)."""
    return x if team == "home" else PITCH_LENGTH_M - x


def place(team: str, holder_xy: tuple[float, float], mate_xy: tuple[float, float]) -> tuple[str, bool]:
    """Place d'un coéquipier par rapport au porteur : devant, à hauteur ou derrière (vers le but adverse), et écarté."""
    dx = (mate_xy[0] - holder_xy[0]) * (1.0 if team == "home" else -1.0)
    where = "devant" if dx > LEVEL_M else "derrière" if dx < -LEVEL_M else "à hauteur"
    return where, abs(mate_xy[1] - holder_xy[1]) > WIDE_M


def pressure_class(n: int) -> str:
    return "0" if n == 0 else "1" if n == 1 else "2 ou plus"


def calibration_bin(chance: float) -> str:
    low = min(int(chance / CALIBRATION_STEP), int(1 / CALIBRATION_STEP) - 1) * CALIBRATION_STEP
    return f"{low:.1f}-{low + CALIBRATION_STEP:.1f}"


def loss_type(loss, cause) -> str:
    """Type de perte, lu dans le journal des événements (`trace.events`)."""
    if loss.detail == "passe interceptée":
        if cause is not None and cause.kind == REMISE:
            return f"remise en jeu interceptée ({cause.detail})"
        if cause is not None and cause.kind == PASSE and cause.detail == "relance longue":
            return "relance longue interceptée"
        if cause is not None and cause.kind == PASSE and cause.detail == "centre":
            return "centre intercepté"
        return "passe au sol interceptée"
    return {"conduite": "conduite perdue", "tacle": "taclé", "rotation": "perdu pendant la rotation",
            "contrôle": "contrôle raté", "dégagement": "dégagement de la tête perdu"}.get(loss.detail, str(loss.detail))


def goal_cause(record: dict) -> str:
    """Cause d'une perte près de son but, pour le partage des buts encaissés (conclusion du ticket)."""
    snap = record.get("décision")
    if snap is None:
        return "sans décision (réception, tacle)"
    if snap["action"] == "pass" and snap["lofted"]:
        return "relance longue choisie et perdue"
    if snap["action"] == "pass" and snap["chance"] is not None and snap["chance"] >= SAFE_STRICT:
        return "passe sûre perdue (exécution)"
    if snap["sûres"] > 0:
        return "choix risqué alors qu'une passe sûre existait"
    if snap["long jouable"]:
        return "aucune passe sûre, jeu long jouable ignoré"
    return "aucune passe sûre ni jeu long"


class LossProbe:
    """Relevé des décisions près de son but (branchements sans tirage)."""

    def __init__(self) -> None:
        self.pending: tuple[object, dict] | None = None
        self.snapshots: dict[tuple[str, float], dict] = {}

    def snapshot(self, holder, players, action) -> dict | None:
        if from_own_goal(holder.team, holder.position.x) > ZONE_M:
            return None
        rivals = [p for p in players if p.team != holder.team]
        mates = [p for p in players if p.team == holder.team and p.name != holder.name]
        here = (holder.position.x, holder.position.y)
        safe: list[dict] = []
        loose = 0
        long_ok = False
        for mate in mates:
            d = holder.position.distance_to(mate.position)
            if d <= SHORT_MAX_M:
                p = pass_success_probability(holder, mate, rivals)
                loose += p >= SAFE_LOOSE
                if p >= SAFE_STRICT:
                    where, wide = place(holder.team, here, (mate.position.x, mate.position.y))
                    safe.append({"famille": family(mate.poste), "place": where, "écartée": wide})
            elif pass_success_probability(holder, mate, rivals, lofted=True) >= LONG_SAFE:
                long_ok = True
        target = getattr(action, "target", None)
        chance = None
        if action.kind == "pass" and target is not None:
            chance = pass_success_probability(holder, target, rivals, getattr(action, "backheel", False),
                                              getattr(action, "one_touch", False), getattr(action, "lofted", False),
                                              getattr(action, "cross", False))
        elif action.kind == "dribble":
            chance = 1.0 - dribble_loss_probability(holder, pressure(holder, rivals), DECISION_INTERVAL_S)
        short_long = getattr(action, "short_long", None)
        return {"poste": holder.poste, "famille": family(holder.poste), "équipe": holder.team,
                "distance au but": from_own_goal(holder.team, holder.position.x),
                "pression": pressure_class(sum(holder.position.distance_to(r.position) <= PRESSURE_RADIUS_M
                                               for r in rivals)),
                "action": action.kind, "lofted": bool(getattr(action, "lofted", False)), "chance": chance,
                "cible": target.name if target is not None else None,
                "cible famille": family(target.poste) if target is not None else None,
                "sûres": len(safe), "sûres 70": loose, "solutions": safe, "long jouable": long_ok,
                "long envisagé": short_long is not None,
                "long mieux valorisé": short_long is not None and short_long[1] > action.value}

    def install(self):
        real = {"choose_action": match.choose_action, "_record_decision": match._record_decision}

        def choose_action(holder, players, *args, **kwargs):
            action = real["choose_action"](holder, players, *args, **kwargs)
            if not kwargs.get("header"):
                snap = self.snapshot(holder, players, action)
                self.pending = None if snap is None else (action, snap)
            return action

        def record_decision(decisions, memory, holder, rivals, action, now_s, set_piece):
            real["_record_decision"](decisions, memory, holder, rivals, action, now_s, set_piece)
            if self.pending is not None and self.pending[0] is action:
                snap = dict(self.pending[1], instant=now_s, coup_de_pied_arrete=set_piece)
                self.snapshots[(holder.name, round(now_s, 3))] = snap
            self.pending = None

        match.choose_action = choose_action
        match._record_decision = record_decision

        def restore() -> None:
            match.choose_action = real["choose_action"]
            match._record_decision = real["_record_decision"]
        return restore

    def losses(self, trace) -> list[dict]:
        """Pertes près de son but : décision liée (dernière décision du joueur, 4 s au plus avant) ou, sans décision,
        position du joueur à l'image enregistrée la plus proche ; but encaissé dans les 15 s."""
        postes = {p.name: p.poste for p in trace.ticks[0].players} if trace.ticks else {}
        tick_times = [t.minute * 60.0 for t in trace.ticks]
        last_decision: dict[str, list[float]] = {}
        for d in trace.decisions:
            last_decision.setdefault(d.player, []).append(round(d.minute * 60.0, 3))
        events = trace.events
        goals = [(e.minute * 60.0, e.team) for e in events if e.kind == BUT]
        out = []
        for loss in events:
            if loss.kind != PERTE or loss.player is None:
                continue
            t = loss.minute * 60.0
            times = last_decision.get(loss.player, [])
            k = bisect_right(times, round(t, 3) + 1e-9)
            t_dec = times[k - 1] if k else None
            snap = None
            if t_dec is not None and t - t_dec <= LINK_S:
                snap = self.snapshots.get((loss.player, t_dec))
                if snap is None:
                    continue  # décision liée prise hors de la zone : perte hors du relevé
            else:
                if not trace.ticks:
                    continue
                i = min(range(max(0, bisect_right(tick_times, t) - 1), min(len(tick_times), bisect_right(tick_times, t) + 1)),
                        key=lambda j: abs(tick_times[j] - t))
                where = next((p for p in trace.ticks[i].players if p.name == loss.player), None)
                if where is None or from_own_goal(loss.team, where.position.x) > ZONE_M:
                    continue
            if snap is not None:
                snap["perdue"] = True  # calibration : décision suivie d'une perte
            cause = events[loss.cause] if loss.cause is not None else None
            conceded = any(team != loss.team and 0.0 < tg - t <= GOAL_WINDOW_S for tg, team in goals)
            out.append({"instant": t, "équipe": loss.team, "joueur": loss.player,
                        "famille": family(postes.get(loss.player, "")), "type": loss_type(loss, cause),
                        "décision": snap, "but encaissé": conceded})
        return out


def goals_after_own_zone_loss(trace, records: list[dict]) -> Counter:
    """Chaque but est rattaché à la dernière perte de l'équipe qui encaisse dans les 15 s (comme le 43i) ; compté par
    cause si cette perte est près de son but."""
    count: Counter = Counter()
    by_time = {(r["équipe"], round(r["instant"], 3)): r for r in records}
    for e in trace.events:
        if e.kind != BUT:
            continue
        count["buts"] += 1
        t_goal = e.minute * 60.0
        losses = [p for p in trace.events if p.kind == PERTE and p.team != e.team
                  and 0.0 <= t_goal - p.minute * 60.0 <= GOAL_WINDOW_S]
        if not losses:
            continue
        last = losses[-1]
        record = by_time.get((last.team, round(last.minute * 60.0, 3)))
        if record is None:
            count["buts après une perte hors de sa zone"] += 1
            continue
        count["buts après une perte près de son but"] += 1
        count[f"buts : {goal_cause(record)}"] += 1
        count[f"buts : type : {record['type']}"] += 1
    return count


def fingerprint(trace) -> str:
    """Empreinte d'un match : score, tirs, fautes, remises en jeu et hors-jeu (moteur inchangé)."""
    key = repr((trace.home_goals, trace.away_goals, trace.shots, trace.fouls, trace.restarts, trace.offsides))
    return hashlib.sha256(key.encode()).hexdigest()


def play(i: int, duration_minutes: float = 90.0, probe: bool = True) -> dict:
    """Un match du banc (graine `AUDIT_SEED + i`), relevé ou non."""
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    collector = LossProbe()
    restore = collector.install() if probe else (lambda: None)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes)
    finally:
        restore()
    records = collector.losses(trace) if probe else []
    postes = {p.name: p.poste for p in trace.ticks[0].players} if trace.ticks else {}
    # séquences de conduite des centraux (toutes zones) : une conduite redécidée à chaque décision compte une fois
    dribbles_dc = sum(d.action == "dribble" and postes.get(d.player) == "DC"
                      and not (prev is not None and prev.player == d.player and prev.action == "dribble")
                      for prev, d in zip([None] + trace.decisions[:-1], trace.decisions))
    return {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
            "empreinte": fingerprint(trace), "pertes": records,
            "décisions": list(collector.snapshots.values()),
            "buts": dict(goals_after_own_zone_loss(trace, records)) if probe else {},
            "conduites des centraux": dribbles_dc}


def _shares(counter: Counter, total: int) -> dict:
    return {k: f"{v} ({v / max(1, total):.0%})" for k, v in counter.most_common()}


def aggregate(results: list[dict]) -> dict:
    n = len(results)
    losses = [r for res in results for r in res["pertes"]]
    decisions = [d for res in results for d in res["décisions"] if not d["coup_de_pied_arrete"]]
    goals: Counter = Counter()
    for res in results:
        goals.update(res["buts"])
    out: dict = {"matchs": n, "pertes près de son but par match": len(losses) / max(1, n),
                 "pertes près de son but suivies d'un but en 15 s, par match":
                     sum(r["but encaissé"] for r in losses) / max(1, n)}
    for key in ("type", "famille"):
        c = Counter(r[key] for r in losses)
        out[f"pertes par {key}"] = _shares(c, len(losses))
        conceded = Counter(r[key] for r in losses if r["but encaissé"])
        out[f"pertes suivies d'un but par {key} (part des pertes de ce {key})"] = {
            k: f"{conceded[k]} / {v} ({conceded[k] / v:.0%})" for k, v in c.most_common()}
    linked = [r for r in losses if r["décision"] is not None]
    out["pertes liées à une décision"] = f"{len(linked)} / {len(losses)}"
    out["pertes liées, par pression"] = _shares(Counter(r["décision"]["pression"] for r in linked), len(linked))
    out["décisions près de son but, par pression"] = _shares(Counter(d["pression"] for d in decisions), len(decisions))
    out["pertes liées, par cause"] = _shares(Counter(goal_cause(r) for r in losses), len(losses))
    # solutions offertes : à chaque décision près de son but, et aux décisions suivies d'une perte
    for label, pool in (("décisions", decisions), ("pertes liées", [r["décision"] for r in linked])):
        out[f"{label} : sans passe sûre (85 %)"] = f"{sum(d['sûres'] == 0 for d in pool) / max(1, len(pool)):.0%}"
        out[f"{label} : sans passe à 70 %"] = f"{sum(d['sûres 70'] == 0 for d in pool) / max(1, len(pool)):.0%}"
        out[f"{label} : passes sûres en moyenne"] = round(sum(d["sûres"] for d in pool) / max(1, len(pool)), 2)
        offered = [s for d in pool for s in d["solutions"]]
        out[f"{label} : qui offre la passe sûre"] = _shares(Counter(s["famille"] for s in offered), len(offered))
        out[f"{label} : où est la passe sûre"] = _shares(
            Counter(s["place"] + (", écartée" if s["écartée"] else "") for s in offered), len(offered))
        out[f"{label} : jeu long jouable"] = f"{sum(d['long jouable'] for d in pool) / max(1, len(pool)):.0%}"
        out[f"{label} : sans passe sûre et jeu long jouable non joué"] = \
            f"{sum(d['sûres'] == 0 and d['long jouable'] and not d['lofted'] for d in pool) / max(1, len(pool)):.0%}"
        out[f"{label} : relance longue envisagée par le moteur"] = \
            f"{sum(d['long envisagé'] for d in pool) / max(1, len(pool)):.0%}"
        out[f"{label} : relance longue mieux valorisée que le choix"] = \
            f"{sum(d['long mieux valorisé'] for d in pool) / max(1, len(pool)):.0%}"
        out[f"{label} : action choisie"] = _shares(
            Counter(d["action"] + (" longue" if d["lofted"] else "") for d in pool), len(pool))
    out["décisions près de son but, par famille du porteur"] = _shares(Counter(d["famille"] for d in decisions),
                                                                       len(decisions))
    # calibration : chance annoncée contre issue réelle (passe au sol, conduite), décisions près de son but
    for action in ("pass", "dribble"):
        bins: dict[str, list[int]] = {}
        for d in decisions:
            if d["action"] != action or d["lofted"] or d["chance"] is None:
                continue
            cell = bins.setdefault(calibration_bin(d["chance"]), [0, 0])
            cell[0] += 1
            cell[1] += bool(d.get("perdue"))
        out[f"calibration {action} (chance annoncée : gardé réel, n)"] = {
            b: f"{1 - lost / total:.0%} (n = {total})" for b, (total, lost) in sorted(bins.items())
            if total >= CALIBRATION_MIN}
    out["buts encaissés"] = {k: f"{v} ({v / max(1, n):.2f} par match)" for k, v in sorted(goals.items())}
    out["séquences de conduite des défenseurs centraux par match (toutes zones)"] = \
        sum(res["conduites des centraux"] for res in results) / max(1, n)
    return out


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=10)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--json")
    args = parser.parse_args(argv)
    check_series(args.debut, args.matchs)
    workers = max(1, min(args.processus, args.matchs))
    expected = args.matchs * SECONDS_PER_MATCH / (1 if workers == 1 else workers * PARALLEL_EFFICIENCY) / 60.0
    print(f"{args.matchs} matchs, {workers} processus : environ {expected:.0f} min", flush=True)
    started = time.perf_counter()
    indices = range(args.debut, args.debut + args.matchs)
    if workers == 1:
        results = [play(i) for i in indices]
    else:
        with ProcessPoolExecutor(workers) as pool:
            results = list(pool.map(play, indices))
    for r in results:
        print(f"  {r['match']:3d} {r['affiche']}  pertes près de son but {len(r['pertes'])}", flush=True)
    out = aggregate(results)
    out["durée (min)"] = round((time.perf_counter() - started) / 60.0, 1)
    for k, v in out.items():
        if isinstance(v, dict):
            print(f"{k} :")
            for kk, vv in v.items():
                print(f"    {kk} : {vv}")
        else:
            print(f"{k} : {v:.3f}" if isinstance(v, float) else f"{k} : {v}")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"série": out, "matchs": [{k: v for k, v in r.items() if k != "décisions"} for r in results]},
                      f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(sys.argv[1:])
