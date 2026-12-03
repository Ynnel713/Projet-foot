r"""Conduite près de la surface adverse (V2, ticket v2-realisme/54) : sans changer le moteur, relève ce qui suit une
conduite et une passe au sol (tir de l'équipe dans les 3 s, but dans les 5 s, xG neutre du tir), la défense du porteur
(plus proche adversaire de champ au départ et à sa décision suivante, dépossession pendant la conduite), les tirs
(distance au but, hors de la surface, défenseur le plus proche, xG selon l'origine) et les buts (part qui suit une
conduite de l'équipe dans les 5 s, et une conduite de la tranche Q5).

Tranches : 5 quantiles de la valeur annoncée (`Action.value`) des conduites de la série de référence (moteur actuel) ;
mêmes bornes pour une série d'essai (structure S2 du `52b`, lancée dans un worktree séparé) et pour les passes au sol.
Conduites ajoutées = conduites par match de l'essai - de la référence, par tranche, appariées par graine.

Branchements : ceux du relevé du `53` (`scripts.mesure_valeur_conduites.ValueProbe`), plus un journal de chaque
décision du porteur (instant, joueur, type, plus proche adversaire de champ), lus sans tirage : mêmes empreintes (test
`tests/test_mesure_conduite_surface.py`).

Seuils validés par le propriétaire le 03/12/2026 (ticket `.scratch/v2-realisme/issues/54-*.md`).

Usage (PC) :
  relevé : .venv\Scripts\python.exe -m scripts.mesure_conduite_surface 100 --processus 10 --json f.json
  analyse : .venv\Scripts\python.exe -m scripts.mesure_conduite_surface --analyse actuel.json [--essai s2.json]"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import statistics
import sys
import time
from bisect import bisect_left, bisect_right
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts.graines_validation import check_series
from scripts.mesure_valeur_conduites import AUDIT_SEED, CARRY_S, Track, ValueProbe, fingerprint
from v2engine import match
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2, in_penalty_area

QUANTILES = 5
LAST_M = 30.0  # « près de la surface » : départ à 30 m au plus de la ligne de but adverse
MIDDLE_M = (35.0, 70.0)  # milieu : départ entre 35 et 70 m de la ligne de but adverse
SHOT_AFTER_S = 3.0
GOAL_AFTER_S = 5.0
CARRY_BEFORE_GOAL_S = 5.0
SHOT_MATCH_S = (2.0, 0.2)  # décision de tir appariée au tir : de 2 s avant à 0,2 s après
FREE_SHOT_M = 2.0
DISTANCE_BANDS = ((0.0, 11.0, "moins de 11 m"), (11.0, 18.0, "11-18 m"), (18.0, 25.0, "18-25 m"),
                  (25.0, math.inf, "25 m et plus"))
# seuils validés (ticket 54)
Q5_CONCENTRATED = 0.40
Q5_SPREAD = 0.30
SHOT_RATIO = 1.5
OUTSIDE_BOX = 0.25  # repère R1 : 31,7 % hors de la surface (Opta, Premier League 2024-25)
FREE_SHOTS = 0.30
GOALS_AFTER_CARRY = 0.50
BOOTSTRAP = 2000
SECONDS_PER_MATCH = 120.0
PARALLEL_EFFICIENCY = 0.65


def depth(team: str, position: Vec2) -> float:
    """Distance à la ligne de but adverse (`home` attaque vers x = 105)."""
    return PITCH_LENGTH_M - position.x if team == "home" else position.x


def goal_distance(team: str, x: float, y: float) -> float:
    goal_x = PITCH_LENGTH_M if team == "home" else 0.0
    return math.hypot(goal_x - x, PITCH_WIDTH_M / 2.0 - y)


def origin_group(origin: str) -> str:
    if origin == "dribble":
        return "dribble"
    if origin.startswith("passe") or origin == "centre":
        return "passe ou centre"
    return "autre"


class SurfaceProbe(ValueProbe):
    """Relevé du `53` plus un journal de chaque décision du porteur : (instant, joueur, équipe, type, plus proche
    adversaire de champ)."""

    def __init__(self) -> None:
        super().__init__()
        self.log: list[tuple[float, str, str, str, float | None]] = []

    def install(self):
        restore_inner = super().install()
        inner = match._record_decision

        def record_decision(decisions, memory, holder, rivals, action, now_s, set_piece):
            inner(decisions, memory, holder, rivals, action, now_s, set_piece)
            near = min((r.position.distance_to(holder.position) for r in rivals if r.poste != "GK"), default=None)
            self.log.append((now_s, holder.name, holder.team, action.kind, near))

        match._record_decision = record_decision

        def restore() -> None:
            match._record_decision = inner
            restore_inner()
        return restore


def rows(trace, records: list[dict], log: list[tuple]) -> dict:
    """Lignes compactes d'un match.
    conduites : [annoncée, profondeur au départ, tir 3 s, but 5 s, xG du tir, dépossédé, adversaire au départ,
                 adversaire à la décision suivante] ;
    passes au sol : [annoncée, profondeur, tir 3 s, but 5 s, xG du tir] ;
    tirs : [distance au but, dans la surface, xG, origine, but, défenseur le plus proche, conduite de l'équipe dans les
            5 s avant, plus forte valeur annoncée de ces conduites]."""
    track = Track(trace)
    shots = sorted(((s.minute * 60.0, s) for s in trace.shots), key=lambda e: e[0])
    shot_t = [t for t, _ in shots]
    by_player: dict[str, list[tuple[float, str, float | None]]] = {}
    for t, name, _team, kind, near in log:
        by_player.setdefault(name, []).append((t, kind, near))

    def first_shot(t0: float, team: str):
        for k in range(bisect_right(shot_t, t0), bisect_right(shot_t, t0 + SHOT_AFTER_S)):
            if shots[k][1].team == team:
                return shots[k][1]
        return None

    def goal_after(t0: float, team: str) -> bool:
        return any(t0 < tg <= t0 + GOAL_AFTER_S and tm == team for tg, tm in track.goals)

    def nearest_at(name: str, t0: float) -> tuple[float | None, float | None]:
        """Plus proche adversaire à la décision `t0` du joueur, et à sa décision suivante dans `CARRY_S`."""
        entries = by_player.get(name, [])
        times = [e[0] for e in entries]
        k = bisect_left(times, t0 - 1e-9)
        now = entries[k][2] if k < len(entries) and abs(entries[k][0] - t0) < 1e-6 else None
        nxt = entries[k + 1][2] if k + 1 < len(entries) and entries[k + 1][0] <= t0 + CARRY_S + 1e-6 else None
        return now, nxt

    carries, passes = [], []
    carry_times: dict[str, list[tuple[float, float]]] = {"home": [], "away": []}
    for rec in records:
        t0, team = rec["instant"], rec["équipe"]
        d = depth(team, Vec2(*rec["départ"]))
        shot = first_shot(t0, team)
        common = [rec["annoncée"], d, shot is not None, goal_after(t0, team), None if shot is None else shot.xg]
        if rec["type"] == "conduite":
            lost, _last, _ended = track.carry(t0, rec["joueur"])
            carries.append(common + [lost, *nearest_at(rec["joueur"], t0)])
            carry_times[team].append((t0, rec["annoncée"]))
        elif rec["type"] == "passe au sol":
            passes.append(common)
    shot_rows = []
    for ts, s in shots:
        decided = [e for e in by_player.get(s.player, [])
                   if e[1] == "shot" and ts - SHOT_MATCH_S[0] <= e[0] <= ts + SHOT_MATCH_S[1]]
        before = [v for t, v in carry_times.get(s.team, []) if ts - CARRY_BEFORE_GOAL_S <= t <= ts]
        shot_rows.append([goal_distance(s.team, s.x, s.y), in_penalty_area(s.team, Vec2(s.x, s.y)), s.xg, s.origin,
                          s.outcome == "but", decided[-1][2] if decided else None, bool(before),
                          max(before) if before else None])
    return {"conduites": carries, "passes au sol": passes, "tirs": shot_rows}


def play(i: int, duration_minutes: float = 90.0, probe: bool = True) -> dict:
    """Un match du banc (graine `AUDIT_SEED + i`), relevé ou non."""
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    collector = SurfaceProbe()
    restore = collector.install() if probe else (lambda: None)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes)
    finally:
        restore()
    out = {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
           "empreinte": fingerprint(trace), "buts": trace.home_goals + trace.away_goals}
    if probe:
        out.update(rows(trace, collector.records, collector.log))
    del trace
    return out


# --- agrégation -------------------------------------------------------------------------------------------------------

def _mean_ci(values: list[float]) -> tuple[float, float]:
    if not values:
        return math.nan, math.nan
    if len(values) < 2:
        return values[0], math.nan
    return statistics.mean(values), 1.96 * statistics.stdev(values) / math.sqrt(len(values))


def _fmt(mean: float, half: float, digits: int = 3) -> str:
    return f"{mean:.{digits}f} ± {half:.{digits}f} [{mean - half:.{digits}f} ; {mean + half:.{digits}f}]"


def _rng() -> np.random.Generator:
    return np.random.default_rng(int.from_bytes(hashlib.sha256(b"v2-realisme/54").digest()[:8], "big"))


def _bootstrap(results: list[dict], stat) -> tuple[float, float, float]:
    """Statistique sur la série et intervalle à 95 % par rééchantillonnage des matchs (graine fixe)."""
    value = stat(results)
    rng, draws = _rng(), []
    for _ in range(BOOTSTRAP):
        pick = rng.integers(0, len(results), len(results))
        v = stat([results[k] for k in pick])
        if not math.isnan(v):
            draws.append(v)
    if not draws:
        return value, math.nan, math.nan
    low, high = np.percentile(draws, [2.5, 97.5])
    return value, float(low), float(high)


def _share_ci(results: list[dict], stat) -> str:
    """Part sur la série et intervalle à 95 % par rééchantillonnage des matchs."""
    value, low, high = _bootstrap(results, stat)
    return f"{value:.1%} [{low:.1%} ; {high:.1%}]"


def bounds(results: list[dict]) -> list[float]:
    values = [r[0] for res in results for r in res["conduites"]]
    return [float(b) for b in np.quantile(values, [q / QUANTILES for q in range(1, QUANTILES)])]


def tranche(value: float, edges: list[float]) -> int:
    return bisect_right(edges, value)


def per_match_counts(results: list[dict], edges: list[float]) -> dict[int, list[int]]:
    """Conduites par match et par tranche, indexées par numéro de match."""
    out = {}
    for res in results:
        counts = [0] * QUANTILES
        for r in res["conduites"]:
            counts[tranche(r[0], edges)] += 1
        out[res["match"]] = counts
    return out


def added_by_tranche(reference: list[dict], trial: list[dict], edges: list[float]) -> dict:
    """Conduites ajoutées par match (essai - référence, appariées par graine), par tranche, et part de chaque tranche."""
    ref, new = per_match_counts(reference, edges), per_match_counts(trial, edges)
    common = sorted(set(ref) & set(new))
    out: dict = {"matchs appariés": len(common)}
    means = []
    for q in range(QUANTILES):
        diffs = [new[m][q] - ref[m][q] for m in common]
        m, half = _mean_ci(diffs)
        means.append(m)
        out[f"Q{q + 1}"] = (f"référence {statistics.mean(ref[k][q] for k in common):.1f}, essai "
                            f"{statistics.mean(new[k][q] for k in common):.1f}, ajoutées {_fmt(m, half, 1)}")
    total = sum(means)
    shares = [m / total if total > 0 else math.nan for m in means]
    out["part des conduites ajoutées par tranche"] = " ; ".join(f"Q{q + 1} {s:.1%}" for q, s in enumerate(shares))
    q5 = shares[-1]

    def q5_share(ids: list[dict]) -> float:
        added = [sum(new[m["match"]][q] - ref[m["match"]][q] for m in ids) for q in range(QUANTILES)]
        return added[-1] / sum(added) if sum(added) > 0 else math.nan

    out["part de Q5 dans les conduites ajoutées (IC 95 % par match)"] = _share_ci([{"match": m} for m in common],
                                                                                  q5_share)
    out["hypothèse 1 : conduites ajoutées concentrées en Q5 (au moins 40 %)"] = bool(q5 >= Q5_CONCENTRATED)
    out["conduites ajoutées réparties (Q5 au plus 30 %) : Q1 à Q4 d'abord"] = bool(q5 <= Q5_SPREAD)
    return out


def _rate(rows_: list, index: int) -> float:
    return statistics.mean(r[index] for r in rows_) if rows_ else math.nan


def _near_goal(rows_: list) -> list:
    return [r for r in rows_ if r[1] <= LAST_M]


def _middle(rows_: list) -> list:
    return [r for r in rows_ if MIDDLE_M[0] <= r[1] <= MIDDLE_M[1]]


def shot_ratio(results: list[dict], edges: list[float]) -> float:
    """Tirs dans les 3 s après une conduite près du but, rapportés à ceux qu'auraient donnés des passes au sol de même
    tranche (taux des passes par tranche, standardisé sur les conduites)."""
    carries = [r for res in results for r in _near_goal(res["conduites"])]
    passes = [r for res in results for r in _near_goal(res["passes au sol"])]
    pass_rate = {}
    for q in range(QUANTILES):
        part = [r for r in passes if tranche(r[0], edges) == q]
        if part:
            pass_rate[q] = _rate(part, 2)
    kept = [r for r in carries if tranche(r[0], edges) in pass_rate]
    expected = sum(pass_rate[tranche(r[0], edges)] for r in kept)
    return sum(r[2] for r in kept) / expected if expected > 0 else math.nan


def after_play(results: list[dict], edges: list[float]) -> dict:
    out: dict = {}
    for label, select in (("30 derniers mètres", _near_goal), ("milieu (35-70 m)", _middle)):
        for kind in ("conduites", "passes au sol"):
            pool = [r for res in results for r in select(res[kind])]
            xg = [r[4] for r in pool if r[2] and r[4] is not None]
            out[f"{kind}, {label}"] = (f"n = {len(pool)}, tir dans les 3 s {_rate(pool, 2):.1%}, but dans les 5 s "
                                       f"{_rate(pool, 3):.2%}, xG neutre du tir {statistics.mean(xg) if xg else math.nan:.3f}")
            if label.startswith("30"):
                for index, what in ((2, "tir dans les 3 s"), (3, "but dans les 5 s")):
                    out[f"{kind}, {label}, {what} (IC 95 % par match)"] = _share_ci(
                        results, lambda rs, k=kind, i=index, s=select: _rate([r for res in rs for r in s(res[k])], i))
    for kind in ("conduites", "passes au sol"):
        cells = {}
        for q in range(QUANTILES):
            pool = [r for res in results for r in _near_goal(res[kind]) if tranche(r[0], edges) == q]
            cells[f"Q{q + 1}"] = f"n = {len(pool)}, tir 3 s {_rate(pool, 2):.1%}, but 5 s {_rate(pool, 3):.2%}"
        out[f"{kind}, 30 derniers mètres, par tranche (bornes des conduites)"] = cells
    value, low, high = _bootstrap(results, lambda rs: shot_ratio(rs, edges))
    out["tirs après conduite / après passe au sol de même tranche, 30 derniers mètres (IC 95 % par match)"] = (
        f"{value:.2f} [{low:.2f} ; {high:.2f}]")
    out["hypothèse 2 : conduite qui mène au tir (rapport au moins 1,5, IC au-dessus de 1)"] = bool(
        value >= SHOT_RATIO and low > 1.0)
    return out


def defence(results: list[dict]) -> dict:
    out: dict = {}

    def lost(select):
        return lambda rs: _rate([r for res in rs for r in select(res["conduites"])], 5)

    def opp(select, index):
        return lambda rs: statistics.mean(v) if (v := [r[index] for res in rs for r in select(res["conduites"])
                                                        if r[index] is not None]) else math.nan

    for label, select in (("30 derniers mètres", _near_goal), ("milieu (35-70 m)", _middle)):
        out[f"conduites, {label} : dépossédé / adversaire au départ / à la décision suivante (m)"] = (
            f"{lost(select)(results):.1%} / {opp(select, 6)(results):.2f} / {opp(select, 7)(results):.2f}")
    d_lost = _bootstrap(results, lambda rs: lost(_near_goal)(rs) - lost(_middle)(rs))
    d_opp = _bootstrap(results, lambda rs: opp(_near_goal, 7)(rs) - opp(_middle, 7)(rs))
    out["dépossession : 30 derniers mètres - milieu (IC 95 %)"] = f"{d_lost[0]:+.2%} [{d_lost[1]:+.2%} ; {d_lost[2]:+.2%}]"

    def no_shot(select):  # un tir contré juste après la conduite compte comme une perte (`Track.carry`) : écarté
        return lambda rows_: [r for r in select(rows_) if not r[2]]

    d_clean = _bootstrap(results, lambda rs: lost(no_shot(_near_goal))(rs) - lost(no_shot(_middle))(rs))
    out["dépossession sans les conduites suivies d'un tir dans les 3 s : 30 derniers mètres / milieu"] = (
        f"{lost(no_shot(_near_goal))(results):.1%} / {lost(no_shot(_middle))(results):.1%}")
    out["dépossession sans les conduites suivies d'un tir : 30 derniers mètres - milieu (IC 95 %)"] = (
        f"{d_clean[0]:+.2%} [{d_clean[1]:+.2%} ; {d_clean[2]:+.2%}]")
    out["adversaire à la décision suivante : 30 derniers mètres - milieu, m (IC 95 %)"] = (
        f"{d_opp[0]:+.2f} [{d_opp[1]:+.2f} ; {d_opp[2]:+.2f}]")
    out["hypothèse 3 : porteur peu défendu près de la surface"] = bool(d_lost[0] <= 0.0 or d_opp[1] > 0.0)
    return out


def shooting(results: list[dict], edges: list[float]) -> dict:
    shots = [r for res in results for r in res["tirs"]]
    out: dict = {"tirs par équipe et par match": round(len(shots) / max(1, 2 * len(results)), 2)}
    for low, high, label in DISTANCE_BANDS:
        part = [r for r in shots if low <= r[0] < high]
        out[f"tirs à {label}"] = f"{len(part) / max(1, len(shots)):.1%} (conversion {_rate(part, 4):.1%})"
    outside = 1.0 - _rate(shots, 1)
    out["part des tirs hors de la surface (repère R1 : 31,7 %)"] = f"{outside:.1%}"
    out["part des tirs hors de la surface (IC 95 % par match)"] = _share_ci(
        results, lambda rs: 1.0 - _rate([r for res in rs for r in res["tirs"]], 1))
    out["hypothèse 4 : tirs trop proches (hors surface sous 25 %)"] = bool(outside < OUTSIDE_BOX)
    matched = [r for r in shots if r[5] is not None]
    free = statistics.mean(r[5] > FREE_SHOT_M for r in matched) if matched else math.nan
    out["tirs appariés à une décision de tir (défenseur le plus proche connu)"] = (
        f"{len(matched)} sur {len(shots)}")
    out["défenseur le plus proche au tir (m), moyenne / médiane"] = (
        f"{statistics.mean(r[5] for r in matched):.2f} / {statistics.median(r[5] for r in matched):.2f}"
        if matched else "—")
    out["part des tirs sans défenseur à 2 m"] = f"{free:.1%}"
    out["part des tirs sans défenseur à 2 m (IC 95 % par match)"] = _share_ci(
        results, lambda rs: statistics.mean(v) if (v := [r[5] > FREE_SHOT_M for res in rs for r in res["tirs"]
                                                          if r[5] is not None]) else math.nan)
    out["hypothèse 4 : tirs trop libres (plus de 30 % sans défenseur à 2 m)"] = bool(free > FREE_SHOTS)
    for group in ("dribble", "passe ou centre", "autre"):
        part = [r for r in shots if origin_group(r[3]) == group]
        xg = [r[2] for r in part if r[2] is not None]
        out[f"origine {group}"] = (f"{len(part) / max(1, len(shots)):.1%} des tirs, xG neutre moyen "
                                   f"{statistics.mean(xg) if xg else math.nan:.3f}, conversion {_rate(part, 4):.1%}")
    goals = [r for r in shots if r[4]]
    after = _rate(goals, 6)
    q5 = statistics.mean(r[7] is not None and tranche(r[7], edges) == QUANTILES - 1 for r in goals) if goals \
        else math.nan
    out["buts sur tir relevés"] = len(goals)
    out["part des buts après une conduite de l'équipe dans les 5 s"] = f"{after:.1%}"
    out["part des buts après une conduite de Q5 dans les 5 s"] = f"{q5:.1%}"
    out["part des buts après une conduite dans les 5 s (IC 95 % par match)"] = _share_ci(
        results, lambda rs: _rate([r for res in rs for r in res["tirs"] if r[4]], 6))
    out["hypothèse 5 : au moins 50 % des buts suivent une conduite"] = bool(after >= GOALS_AFTER_CARRY)
    return out


def analyse(reference: list[dict], trial: list[dict] | None = None) -> dict:
    edges = bounds(reference)
    out: dict = {"matchs (référence)": len(reference),
                 "buts par match (référence)": round(statistics.mean(r["buts"] for r in reference), 2),
                 "bornes des tranches (valeur annoncée des conduites)": [round(b, 4) for b in edges],
                 "conduites par match (référence)": round(
                     statistics.mean(len(r["conduites"]) for r in reference), 1)}
    if trial:
        out["matchs (essai)"] = len(trial)
        out["buts par match (essai)"] = round(statistics.mean(r["buts"] for r in trial), 2)
        out["répartition des conduites ajoutées (essai - référence)"] = added_by_tranche(reference, trial, edges)
    out["après la conduite et la passe au sol (référence)"] = after_play(reference, edges)
    out["défense du porteur (référence)"] = defence(reference)
    out["tirs et buts (référence)"] = shooting(reference, edges)
    if trial:
        out["après la conduite et la passe au sol (essai)"] = after_play(trial, edges)
        out["tirs et buts (essai)"] = shooting(trial, edges)
    return out


def _print(out: dict, indent: str = "") -> None:
    for k, v in out.items():
        if isinstance(v, dict):
            print(f"{indent}{k} :")
            _print(v, indent + "    ")
        else:
            print(f"{indent}{k} : {v}")


def _load(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)["matchs"]


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=10)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--json")
    parser.add_argument("--analyse", help="série de référence (JSON d'un relevé) : analyse sans relancer de match")
    parser.add_argument("--essai", help="série d'essai (JSON d'un relevé), comparée à la référence")
    args = parser.parse_args(argv)
    if args.analyse:
        _print(analyse(_load(args.analyse), _load(args.essai) if args.essai else None))
        return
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
        print(f"  {r['match']:3d} {r['affiche']}  conduites {len(r['conduites'])}  tirs {len(r['tirs'])}", flush=True)
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"matchs": results}, f, ensure_ascii=False)
    out = analyse(results)
    out["durée (min)"] = round((time.perf_counter() - started) / 60.0, 1)
    _print(out)


if __name__ == "__main__":
    main(sys.argv[1:])
