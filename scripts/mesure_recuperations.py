r"""Tirs après une récupération haute et durée sous pression (V2, ticket v2-realisme/57e), moteur inchangé.

Lecture seule : le journal de la trace (`trace.events`), la piste du ballon (`trace.ball_track`), les tirs
(`trace.shots`) et l'`observer` de `match.simulate_match` (appelé à chaque pas, sans effet sur le jeu). Aucune
enveloppe sur le moteur.

Récupération : un événement `PERTE` du journal (tacle, conduite, rotation, passe interceptée, contrôle, dégagement) ;
l'équipe qui récupère est l'adversaire de celle qui perd. Haute : ballon à 40 m ou moins du but adverse (définition
Opta des « high turnovers »). Séquence : jusqu'au premier événement suivant parmi un tir de l'équipe qui récupère
(séquence terminée par un tir), une perte, une remise en jeu, une faute, un hors-jeu, un tir adverse. Derrière le
ballon : joueurs de champ de l'équipe qui a perdu le ballon plus près de leur but que le ballon (en x).

Durée sous pression (mesure préalable du ticket `10m1`) : du premier pas où un adversaire de champ est à `PRESSED_M`
(3 m) ou moins du porteur en jeu, jusqu'à l'issue : récupération (le ballon passe à l'adversaire), ballon joué (passe,
tir, ballon lâché, porteur changé dans son équipe) ou pression levée (plus aucun adversaire à 3 m, le porteur garde le
ballon).

Repère R-turnover (Opta Analyst, extraits) : 11,5 à 16,7 récupérations hautes par match, 14,9 à 17 % terminées par un
tir, 0,3 but par match (2024-25). Seuils validés le 04/12/2026 (ticket `.scratch/v2-realisme/issues/57e-*.md`).

Usage (PC) :
  relevé : .venv\Scripts\python.exe -m scripts.mesure_recuperations 100 --processus 10 --json f.json
  analyse : .venv\Scripts\python.exe -m scripts.mesure_recuperations --analyse f.json"""

from __future__ import annotations

import argparse
import bisect
import json
import math
import random
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts.graines_validation import check_series
from scripts.mesure_conduite_surface import _bootstrap, _print, depth
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint
from v2engine import match
from v2engine.bloc import PRESSED_M
from v2engine.trace import FAUTE, HORS_JEU, PERTE, REMISE, TETE_TIR, TIR

HIGH_M = 40.0  # récupération haute : à 40 m ou moins du but adverse (Opta)
REAL_HIGH_PER_MATCH = (11.5, 16.7)
REAL_SHOT_SHARE = 0.17
REAL_GOALS_PER_MATCH = 0.6  # 0,3 par équipe, lecture la plus large
SERVED = ("passe au sol", "passe en profondeur", "passe en retrait", "centre")
# seuils validés (ticket 57e)
EXCESS = 1.25
MISSING_DEFENDERS = 1.0
REACTION_S = 1.0  # `MAX_REACTION_S` du ticket 10m1
SHOT_MATCH_S = 0.5  # tir du journal et tir de la trace : même équipe, à moins de 0,5 s
DEPTH_BANDS = ((0.0, 25.0, "moins de 25 m"), (25.0, 40.0, "25-40 m"), (40.0, 70.0, "40-70 m"), (70.0, 999.0, "70 m et plus"))
PRESS_BANDS = (0.5, 1.0, 2.0, 3.0)
SECONDS_PER_MATCH = 75.0
PARALLEL_EFFICIENCY = 0.65

RECOVERED, PLAYED, RELEASED = "récupération", "ballon joué", "pression levée"
_ENDS = (PERTE, REMISE, FAUTE, HORS_JEU)
_SHOTS = (TIR, TETE_TIR)


def _other(team: str) -> str:
    return "away" if team == "home" else "home"


def behind_ball(team: str, ball_x: float, xs: list[float]) -> int:
    """Joueurs de champ de `team` (positions x `xs`) plus près de leur but que le ballon (`home` défend x = 0)."""
    return sum(x < ball_x for x in xs) if team == "home" else sum(x > ball_x for x in xs)


class Observer:
    """À chaque pas : joueurs derrière le ballon par équipe, et épisodes sous pression [durée, issue]."""

    def __init__(self) -> None:
        self.behind: dict[int, tuple[int, int]] = {}  # pas -> (home, away)
        self.pressed: list[list] = []
        self.press: tuple[str, float] | None = None  # (porteur, début)
        self.team = ""  # équipe du porteur pressé

    def _end(self, now_s: float, outcome: str) -> None:
        self.pressed.append([round(now_s - self.press[1], 1), outcome])
        self.press = None

    def __call__(self, now_s: float, players, ball, scoring_team) -> None:
        step = round(now_s * 10.0)
        field = [p for p in players if p.poste != "GK"]
        bx = ball.position.x
        self.behind[step] = (behind_ball("home", bx, [p.position.x for p in field if p.team == "home"]),
                             behind_ball("away", bx, [p.position.x for p in field if p.team == "away"]))
        holder = next((p for p in players if p.name == ball.holder), None)
        live = holder is not None and ball.restart is None and ball.set_piece is None
        if self.press is not None:
            name = self.press[0]
            if not live or holder.name != name:
                lost_to_rival = live and holder.team != self.team
                self._end(now_s, RECOVERED if lost_to_rival else PLAYED)
        if not live:
            return
        gap = min((holder.position.distance_to(p.position) for p in field if p.team != holder.team), default=math.inf)
        if self.press is None and gap <= PRESSED_M:
            self.press, self.team = (holder.name, now_s), holder.team
        elif self.press is not None and gap > PRESSED_M:
            self._end(now_s, RELEASED)


def sequences(trace, behind: dict[int, tuple[int, int]]) -> list[list]:
    """Une ligne par récupération : [distance au but adverse, tir (0/1), but (0/1), délai (s) ou None, derrière le
    ballon à la récupération, derrière le ballon au tir ou None, origine du tir ou None, distance du tir ou None]."""
    track_min = [b.minute for b in trace.ball_track]
    shots = sorted(trace.shots, key=lambda s: s.minute)
    events = trace.events
    rows = []
    for k, e in enumerate(events):
        if e.kind != PERTE or e.team is None:
            continue
        team = _other(e.team)
        j = min(bisect.bisect_left(track_min, e.minute), len(track_min) - 1)
        pos = trace.ball_track[j].position
        side = 0 if e.team == "home" else 1
        at_recovery = behind.get(round(e.minute * 600.0), (None, None))[side]
        row = [round(depth(team, pos), 1), 0, 0, None, at_recovery, None, None, None]
        for f in events[k + 1:]:
            if f.kind in _SHOTS:
                if f.team == team:
                    shot = next((s for s in shots if s.team == team
                                 and abs(s.minute - f.minute) * 60.0 <= SHOT_MATCH_S and s.origin != "penalty"), None)
                    if shot is not None:
                        row[1], row[2] = 1, int(shot.outcome == "but")
                        row[3] = round((shot.minute - e.minute) * 60.0, 1)
                        row[5] = behind.get(round(shot.minute * 600.0), (None, None))[side]
                        row[6] = shot.origin
                        row[7] = round(depth(team, type(pos)(shot.x, shot.y)), 1)
                break
            if f.kind in _ENDS:
                break
        rows.append(row)
    return rows


def served_behind(trace, behind: dict[int, tuple[int, int]]) -> list[int]:
    """Derrière le ballon (défense) au moment des tirs servis."""
    return [behind[round(s.minute * 600.0)][0 if s.team == "away" else 1] for s in trace.shots
            if s.origin in SERVED and round(s.minute * 600.0) in behind]


def play(i: int, duration_minutes: float = 90.0, probe: bool = True) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    observer = Observer() if probe else None
    random.seed(AUDIT_SEED + i)
    home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
    trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=observer)
    out = {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
           "empreinte": fingerprint(trace)}
    if probe:
        out["récupérations"] = sequences(trace, observer.behind)
        out["servis derrière le ballon"] = served_behind(trace, observer.behind)
        out["sous pression"] = observer.pressed
    del trace
    return out


# --- agrégation -------------------------------------------------------------------------------------------------------

def _ratio(num: float, den: float) -> float:
    return num / den if den else math.nan


def _ci(results: list[dict], stat, fmt: str = "{:.1%}") -> tuple[str, tuple[float, float, float]]:
    value, low, high = _bootstrap(results, stat)
    return f"{fmt.format(value)} [{fmt.format(low)} ; {fmt.format(high)}]", (value, low, high)


def _rows(results: list[dict], lo: float = 0.0, hi: float = HIGH_M) -> list[list]:
    return [r for m in results for r in m["récupérations"] if lo <= r[0] <= hi]


def _mean(values: list[float]) -> float:
    values = [v for v in values if v is not None]
    return statistics.fmean(values) if values else math.nan


def recoveries(results: list[dict]) -> dict:
    n = max(1, len(results))
    out: dict = {"matchs": len(results)}
    high = lambda rs: _rows(rs)  # noqa: E731
    out["récupérations hautes par match (repère 11,5 à 16,7)"] = _ci(
        results, lambda rs: len(high(rs)) / max(1, len(rs)), "{:.1f}")[0]
    share_text, share = _ci(results, lambda rs: _ratio(sum(r[1] for r in high(rs)), len(high(rs))))
    out["part terminée par un tir (repère 14,9 à 17 %)"] = share_text
    goals_text, goals = _ci(results, lambda rs: sum(r[2] for r in high(rs)) / max(1, len(rs)), "{:.2f}")
    out["buts par match (repère 0,3, lu 0,6 au plus large)"] = goals_text
    out["conversion de ces tirs (repère 13,0 %)"] = _ci(
        results, lambda rs: _ratio(sum(r[2] for r in high(rs)), sum(r[1] for r in high(rs))))[0]
    shot_rows = [r for r in _rows(results) if r[1]]
    out["délai médian récupération-tir (s)"] = (round(statistics.median(r[3] for r in shot_rows), 1)
                                                 if shot_rows else math.nan)
    out["distance moyenne de ces tirs (m)"] = round(_mean([r[7] for r in shot_rows]), 1)
    bands = {}
    for lo, hi, label in DEPTH_BANDS:
        rows = _rows(results, lo, hi - 1e-9)
        bands[label] = (f"{len(rows) / n:.1f} par match, tir {_ratio(sum(r[1] for r in rows), len(rows)):.1%}, "
                        f"but {_ratio(sum(r[2] for r in rows), len(rows)):.1%}")
    out["toutes les récupérations, par distance au but adverse"] = bands
    out["(h) mène trop au tir (21,3 %, IC au-dessus de 17 %)"] = bool(
        share[0] >= EXCESS * REAL_SHOT_SHARE and share[1] > REAL_SHOT_SHARE)
    out["(g) trop de buts (0,75 par match, IC au-dessus de 0,6)"] = bool(
        goals[0] >= EXCESS * REAL_GOALS_PER_MATCH and goals[1] > REAL_GOALS_PER_MATCH)
    return out


def defence(results: list[dict]) -> dict:
    after = lambda rs: [r[5] for m in rs for r in m["récupérations"] if r[1] and r[5] is not None]  # noqa: E731
    served = lambda rs: [v for m in rs for v in m["servis derrière le ballon"]]  # noqa: E731
    out: dict = {}
    out["derrière le ballon à la récupération haute (moyenne)"] = round(_mean([r[4] for r in _rows(results)]), 2)
    out["derrière le ballon au tir après une récupération"] = _ci(results, lambda rs: _mean(after(rs)), "{:.2f}")[0]
    out["derrière le ballon au tir servi"] = _ci(results, lambda rs: _mean(served(rs)), "{:.2f}")[0]
    text, gap = _ci(results, lambda rs: _mean(served(rs)) - _mean(after(rs)), "{:.2f}")
    out["écart (servi - après récupération)"] = text
    out["(c) défense absente (écart d'au moins 1 joueur, IC au-dessus de 0)"] = bool(
        gap[0] >= MISSING_DEFENDERS and gap[1] > 0.0)
    return out


def pressure(results: list[dict]) -> dict:
    """Mesure préalable du 10m1 : durée sous pression par issue, médiane et distribution."""
    rows = [p for m in results for p in m["sous pression"]]
    out: dict = {"épisodes par match": round(len(rows) / max(1, len(results)), 1)}
    for outcome in (None, RECOVERED, PLAYED, RELEASED):
        durations = sorted(p[0] for p in rows if outcome is None or p[1] == outcome)
        if not durations:
            continue
        label = "toutes issues" if outcome is None else outcome
        shares = ", ".join(f"≤ {b:g} s {_ratio(bisect.bisect_right(durations, b + 1e-9), len(durations)):.0%}"
                           for b in PRESS_BANDS)
        q = statistics.quantiles(durations, n=4) if len(durations) > 1 else [durations[0]] * 3
        out[label] = (f"n = {len(durations)} ({_ratio(len(durations), len(rows)):.0%}), médiane "
                      f"{statistics.median(durations):.1f} s, quartiles {q[0]:.1f} / {q[2]:.1f} s ; {shares}")
    return out


def analyse(results: list[dict]) -> dict:
    return {"récupérations hautes": recoveries(results), "défense": defence(results),
            "sous pression (mesure préalable du 10m1)": pressure(results)}


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=10)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--json")
    parser.add_argument("--analyse", help="JSON d'un relevé de ce script")
    args = parser.parse_args(argv)
    if args.analyse:
        with open(args.analyse, encoding="utf-8") as f:
            _print(analyse(json.load(f)["matchs"]))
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
