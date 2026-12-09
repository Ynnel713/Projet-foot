r"""Passes du gardien et leur issue (V2, ticket v2-realisme/L111, diagnostic), moteur inchangé.

Lecture seule. Deux enveloppes qui rendent le résultat du moteur tel quel : `match.choose_action` (dernière décision
du gardien : options envisagées, meilleur choix, valeurs courte et longue) et `match.pass_launch` (la passe réellement
jouée : receveur, en l'air ou non, chance de réussite évaluée au départ par `pass_success_probability`, fonction sans
tirage, sur les vraies positions). L'`observer` de `match.simulate_match` suit le ballon jusqu'au porteur suivant :
gardée (un coéquipier), perdue (un adversaire, ou une remise en jeu pour l'adversaire), puis tir et but adverses dans
les 15 s sans que l'équipe du gardien ait repris le ballon.

Ligne par passe : voir `PassRecord`. Graines `AUDIT_SEED + i`, mêmes matchs que le banc.

Usage (PC) :
  relevé : .venv\Scripts\python.exe -m scripts.sonde_relances_gardien 100 --processus 19 --json f.json
  analyse : .venv\Scripts\python.exe -m scripts.sonde_relances_gardien --analyse f.json"""

from __future__ import annotations

import argparse
import json
import math
import random
import statistics
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts.graines_validation import check_series
from scripts.mesure_conduite_surface import _bootstrap, _print
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint
from v2engine import match
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M
from v2engine.possession import pass_success_probability, pressure

WINDOW_S = 15.0
BOX_DEPTH_M, BOX_HALF_WIDTH_M = 16.5, 20.16
SECONDS_PER_MATCH = 90.0
PARALLEL_EFFICIENCY = 0.65
KEPT, LOST, OUT = "gardée", "perdue", "sortie pour l'adversaire"
SUCCESS_BANDS = ((0.0, 0.7, "moins de 0,70"), (0.7, 0.85, "0,70-0,85"), (0.85, 0.95, "0,85-0,95"),
                 (0.95, 1.01, "0,95 et plus"))
NEAR_BANDS = ((0.0, 3.0, "moins de 3 m"), (3.0, 6.0, "3-6 m"), (6.0, 10.0, "6-10 m"), (10.0, 999.0, "10 m et plus"))

# colonnes d'une passe (liste JSON)
(T, LOFTED, RESTART, LENGTH, SUCCESS, GK_PRESS, RECV_PRESS, RECV_NEAR, GK_IN_BOX, CONSIDERED, BEST, BEST_KIND,
 SHORT_V, LONG_V, OUTCOME, LOST_AT, SHOT, GOAL, RECV_POSTE, LANE_NEAR, OPP_NEAR_GK) = range(21)


def _from_own_goal(team: str, x: float) -> float:
    return x if team == "home" else PITCH_LENGTH_M - x


def _in_own_box(team: str, x: float, y: float) -> bool:
    return _from_own_goal(team, x) <= BOX_DEPTH_M and abs(y - PITCH_WIDTH_M / 2.0) <= BOX_HALF_WIDTH_M


def _segment_distance(a, b, p) -> float:
    """Distance de `p` au segment `a`-`b` (ligne de la passe)."""
    dx, dy = b.x - a.x, b.y - a.y
    n2 = dx * dx + dy * dy
    k = 0.0 if n2 == 0.0 else max(0.0, min(1.0, ((p.x - a.x) * dx + (p.y - a.y) * dy) / n2))
    return math.hypot(a.x + k * dx - p.x, a.y + k * dy - p.y)


class Probe:
    def __init__(self) -> None:
        self.now = 0.0
        self.restart_live = False  # une remise en jeu est en cours au dernier pas
        self.decision: dict | None = None  # dernière décision du gardien
        self.open: list | None = None  # passe du gardien en attente de son issue
        self.team_of_open = ""
        self.lost_open: list | None = None  # passe perdue, en attente d'un tir ou d'un but adverse
        self.passes: list[list] = []

    def choose_action(self, real):
        def wrapped(holder, players, *args, **kwargs):
            action = real(holder, players, *args, **kwargs)
            if holder.poste == "GK":
                short_long = action.short_long or (None, None)
                self.decision = {"considered": action.considered, "best": int(action.best),
                                 "best_kind": action.best_kind or "", "short": short_long[0], "long": short_long[1]}
            return action
        return wrapped

    def pass_launch(self, real):
        def wrapped(passer, target, opponents=(), *args, **kwargs):
            out = real(passer, target, opponents, *args, **kwargs)
            if passer.poste == "GK":
                self._launch(passer, target, opponents, args, kwargs)
            return out
        return wrapped

    def _launch(self, passer, target, opponents, args, kwargs) -> None:
        names = ("backheel", "one_touch", "lofted", "cross", "arrival_mps", "through")
        options = dict(zip(names, args))
        options.update(kwargs)
        success = pass_success_probability(passer, target, opponents, **options)
        lofted = bool(options.get("lofted", False))
        near = min((target.position.distance_to(o.position) for o in opponents), default=99.0)
        lane = min((_segment_distance(passer.position, target.position, o.position) for o in opponents
                    if o.poste != "GK"), default=99.0)
        gk_near = min((passer.position.distance_to(o.position) for o in opponents), default=99.0)
        d = self.decision or {}
        self.open = [round(self.now, 1), int(lofted), int(self.restart_live),
                     round(passer.position.distance_to(target.position), 1), round(success, 3),
                     round(pressure(passer, opponents), 2), round(pressure(target, opponents), 2), round(near, 1),
                     int(_in_own_box(passer.team, passer.position.x, passer.position.y)), d.get("considered"),
                     d.get("best"), d.get("best_kind"), d.get("short"), d.get("long"), None, None, 0, 0,
                     target.poste, round(lane, 1), round(gk_near, 1)]
        self.team_of_open = passer.team
        self.decision = None

    def _close(self, outcome: str, lost_at: float | None = None) -> None:
        row = self.open
        row[OUTCOME], row[LOST_AT] = outcome, lost_at
        self.passes.append(row)
        self.open = None
        if outcome != KEPT:
            self.lost_open = row

    def __call__(self, now_s: float, players, ball, scoring_team) -> None:
        self.now = now_s
        restart = ball.restart if ball.restart is not None else ball.set_piece
        lost = self.lost_open
        if lost is not None:
            if now_s - lost[T] > WINDOW_S + 2.0:
                self.lost_open = None
            elif scoring_team is not None:
                if scoring_team != self.team_of_open and now_s - lost[T] <= WINDOW_S + 2.0:
                    lost[GOAL] = 1
                self.lost_open = None
        if self.open is not None and now_s > self.open[T] + 0.05:
            holder = next((p for p in players if p.name == ball.holder), None)
            if holder is not None:
                if holder.team == self.team_of_open:
                    self._close(KEPT)
                else:
                    self._close(LOST, round(_from_own_goal(self.team_of_open, holder.position.x), 1))
            elif restart is not None and not self.restart_live:
                self._close(KEPT if restart.team == self.team_of_open else OUT)
            elif scoring_team is not None:
                self._close(LOST)
        if self.lost_open is not None and ball.holder is not None:
            holder = next((p for p in players if p.name == ball.holder), None)
            if holder is not None and holder.team == self.team_of_open and now_s > self.lost_open[T] + 0.5:
                self.lost_open = None  # l'équipe du gardien a repris le ballon
        self.restart_live = restart is not None


def _shots(trace, passes: list[list], team_of: dict[float, str]) -> None:
    """Tir adverse dans les 15 s qui suivent une passe perdue (avant que la fenêtre ne se ferme)."""
    shots = [(s.minute * 60.0, s.team) for s in trace.shots if s.origin != "penalty"]
    for row in passes:
        if row[OUTCOME] == KEPT:
            continue
        team = team_of[row[T]]
        row[SHOT] = int(any(s_team != team and 0.0 < t - row[T] <= WINDOW_S for t, s_team in shots))


def play(i: int, duration_minutes: float = 90.0) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    real = {"choose_action": match.choose_action, "pass_launch": match.pass_launch}
    match.choose_action = probe.choose_action(real["choose_action"])
    match.pass_launch = probe.pass_launch(real["pass_launch"])
    teams: dict[float, str] = {}
    original_launch = probe._launch

    def launch(passer, *args):
        original_launch(passer, *args)
        teams[probe.open[T]] = passer.team
    probe._launch = launch
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=probe)
    finally:
        match.choose_action, match.pass_launch = real["choose_action"], real["pass_launch"]
    _shots(trace, probe.passes, teams)
    out = {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
           "empreinte": fingerprint(trace), "buts": trace.home_goals + trace.away_goals, "passes": probe.passes}
    del trace
    return out


# --- analyse ----------------------------------------------------------------------------------------------------------

def _ratio(a: float, b: float) -> float:
    return a / b if b else math.nan


def _mean(values) -> float:
    values = [v for v in values if v is not None]
    return statistics.fmean(values) if values else math.nan


def _rows(results, keep=lambda r: True) -> list[list]:
    return [r for m in results for r in m["passes"] if keep(r)]


def _band(value: float, bands) -> str:
    return next(label for lo, hi, label in bands if lo <= value < hi)


def _table(results, rows: list[list], key, bands) -> dict:
    n = max(1, len(results))
    out = {}
    for _, _, label in bands:
        group = [r for r in rows if _band(key(r), bands) == label]
        if not group:
            continue
        lost = [r for r in group if r[OUTCOME] != KEPT]
        out[label] = (f"{len(group) / n:.2f} par match, évaluée {_mean(r[SUCCESS] for r in group):.3f}, "
                      f"gardée {_ratio(len(group) - len(lost), len(group)):.3f}, "
                      f"perdue puis but {sum(r[GOAL] for r in group) / n:.3f} par match")
    return out


def analyse(results: list[dict]) -> dict:
    n = max(1, len(results))
    out: dict = {"matchs": len(results), "buts par match": round(sum(m["buts"] for m in results) / n, 2)}
    for label, keep in (("toutes", lambda r: True), ("au sol, en jeu", lambda r: not r[LOFTED] and not r[RESTART]),
                        ("au sol, remise en jeu", lambda r: not r[LOFTED] and r[RESTART]),
                        ("en l'air, en jeu", lambda r: r[LOFTED] and not r[RESTART]),
                        ("en l'air, remise en jeu", lambda r: r[LOFTED] and r[RESTART])):
        rows = _rows(results, keep)
        if not rows:
            continue
        lost = [r for r in rows if r[OUTCOME] == LOST]
        out[f"passes du gardien, {label}"] = (
            f"{len(rows) / n:.2f} par match ; évaluée {_mean(r[SUCCESS] for r in rows):.3f} ; gardée "
            f"{_ratio(sum(r[OUTCOME] == KEPT for r in rows), len(rows)):.3f} ; prise par l'adversaire "
            f"{len(lost) / n:.2f} par match (à {_mean(r[LOST_AT] for r in lost):.1f} m de son but) ; sortie "
            f"{sum(r[OUTCOME] == OUT for r in rows) / n:.2f} ; tir adverse en 15 s {sum(r[SHOT] for r in rows) / n:.2f} ; "
            f"but adverse en 15 s {sum(r[GOAL] for r in rows) / n:.3f} par match")
    stats = {
        "buts après une passe du gardien perdue, par match": lambda rs: sum(r[GOAL] for r in _rows(rs)) / max(1, len(rs)),
        "passes du gardien prises par l'adversaire, par match": lambda rs: sum(
            r[OUTCOME] == LOST for r in _rows(rs)) / max(1, len(rs)),
        "au sol en jeu : réussite évaluée moins réussite réelle": lambda rs: _mean(
            r[SUCCESS] for r in _rows(rs, lambda r: not r[LOFTED] and not r[RESTART])) - _ratio(
            sum(r[OUTCOME] == KEPT for r in _rows(rs, lambda r: not r[LOFTED] and not r[RESTART])),
            len(_rows(rs, lambda r: not r[LOFTED] and not r[RESTART]))),
    }
    out["tête (IC 95 %)"] = {k: "{:.3f} [{:.3f} ; {:.3f}]".format(*_bootstrap(results, f)) for k, f in stats.items()}
    ground = _rows(results, lambda r: not r[LOFTED])
    out["au sol : étalonnage par réussite évaluée"] = _table(results, ground, lambda r: r[SUCCESS], SUCCESS_BANDS)
    out["au sol : par adversaire le plus proche du receveur"] = _table(results, ground, lambda r: r[RECV_NEAR], NEAR_BANDS)
    out["au sol : par adversaire le plus proche de la ligne de passe"] = _table(
        results, ground, lambda r: r[LANE_NEAR], NEAR_BANDS)
    out["au sol : par adversaire le plus proche du gardien"] = _table(results, ground, lambda r: r[OPP_NEAR_GK], NEAR_BANDS)
    goals = _rows(results, lambda r: r[GOAL])
    if goals:
        out["passes suivies d'un but adverse"] = {
            "nombre": len(goals),
            "en l'air / remise en jeu / gardien dans sa surface": (
                f"{sum(r[LOFTED] for r in goals)} / {sum(r[RESTART] for r in goals)} / {sum(r[GK_IN_BOX] for r in goals)}"),
            "longueur (m)": round(_mean(r[LENGTH] for r in goals), 1),
            "réussite évaluée au départ": round(_mean(r[SUCCESS] for r in goals), 3),
            "adversaire le plus proche du receveur (m)": round(_mean(r[RECV_NEAR] for r in goals), 1),
            "adversaire le plus proche de la ligne (m)": round(_mean(r[LANE_NEAR] for r in goals), 1),
            "adversaire le plus proche du gardien (m)": round(_mean(r[OPP_NEAR_GK] for r in goals), 1),
            "perdue à (m de son but)": round(_mean(r[LOST_AT] for r in goals), 1),
            "poste du receveur": dict(Counter(r[RECV_POSTE] for r in goals).most_common()),
            "meilleure option prise (Decisions)": f"{_ratio(sum(1 for r in goals if r[BEST]), len(goals)):.0%}",
            "meilleur choix factuel": dict(Counter(r[BEST_KIND] for r in goals).most_common()),
            "relance longue envisagée": f"{_ratio(sum(r[LONG_V] is not None for r in goals), len(goals)):.0%}",
            "valeur courte - valeur longue (moyenne, quand envisagée)": round(_mean(
                r[SHORT_V] - r[LONG_V] for r in goals if r[LONG_V] is not None and r[SHORT_V] is not None), 4),
            "options envisagées": round(_mean(r[CONSIDERED] for r in goals), 1),
        }
    return out


def _load(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)["matchs"]


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=10)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--json")
    parser.add_argument("--analyse")
    args = parser.parse_args(argv)
    if args.analyse:
        _print(analyse(_load(args.analyse)))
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
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"matchs": results}, f, ensure_ascii=False)
    out = analyse(results)
    out["durée (min)"] = round((time.perf_counter() - started) / 60.0, 1)
    _print(out)


if __name__ == "__main__":
    main(sys.argv[1:])
