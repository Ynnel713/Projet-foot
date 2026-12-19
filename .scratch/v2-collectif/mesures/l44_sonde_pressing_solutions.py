r"""Sonde du lot `L44`, partie `v2-collectif/27` : le pressing d'équipe ferme-t-il les solutions de passe du porteur ?
Chaque match est joué deux fois, même graine : moteur tel quel (« suiveurs »), puis avec le même tirage d'engagement
mais aucun partenaire engagé (« sans suiveurs » : `follows` remis à faux juste après le tirage, le pressing d'équipe
est lancé, dure `TRIGGER_S` et n'a aucun suiveur). Lecture seule : enveloppe de `DefensiveRoles.start_team_press` et
observateur de `simulate_match`.

Définitions (déclarées avant la série, ticket `L44`, section « Partie 27 : diagnostic ») :
- fenêtre de pressing : pas où l'équipe sans ballon a un pressing d'équipe en cours (lancé il y a moins de
  `TRIGGER_S`, déclencheur ou contre-pressing) ; sous-fenêtres 0-1 s, 1-3 s, 3-5 s après le lancement ;
- solution facile (indicateur du ticket 08) : coéquipier de champ ou gardien à moins de 40 m dont la passe réussirait
  avec au moins 0,8 (modèle du moteur, `scripts.v2_indicators.pass_chances`) ; solution ouverte : au moins 0,7 ;
  « proche » : à `FOLLOW_M` (15 m) du porteur au plus, le rayon où les partenaires suivent ; « loin » : au-delà ;
- valeur d'une équipe sur un match : moyenne par pas tenu du porteur adverse dans la fenêtre ; hors fenêtre : un pas
  sur cinq ;
- suiveurs en place : partenaires qui marquent un receveur pour le pressing d'équipe (`followed`), par pas de fenêtre ;
- témoins : buts, tirs.

Usage (PC) :
  .venv\Scripts\python.exe .scratch\v2-collectif\mesures\l44_sonde_pressing_solutions.py 100 --processus 18 --json f.json
  analyse seule : ... l44_sonde_pressing_solutions.py --analyse f.json"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))
sys.path.insert(1, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "src")))

import scripts.processus  # noqa: E402,F401  (en premier : un seul fil de calcul numérique, L159)

import argparse  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import random  # noqa: E402
import statistics  # noqa: E402
import time  # noqa: E402
from collections import Counter  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from scripts.v2_indicators import EASY_OPTION_PROBABILITY, OPTION_PROBABILITY, pass_chances  # noqa: E402
from v2engine import defense as defense_module  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.defense import FOLLOW_M, TRIGGER_S  # noqa: E402

OUTSIDE_EVERY = 5
SUBWINDOWS = ((0.0, 1.0, "0-1 s"), (1.0, 3.0, "1-3 s"), (3.0, TRIGGER_S, "3-5 s"))
COUNTS = ("faciles", "ouvertes", "faciles proches", "faciles loin", "suiveurs")


def _other(team: str) -> str:
    return "away" if team == "home" else "home"


class Probe:
    def __init__(self, followers: bool) -> None:
        self.followers = followers
        self.started = {"home": -1e9, "away": -1e9}
        self.roles: dict[str, object] = {}
        # équipe sans ballon -> fenêtre -> Counter (pas, sommes)
        self.c = {t: {w: Counter() for w in ("fenêtre", "hors fenêtre", *(s[2] for s in SUBWINDOWS))}
                  for t in ("home", "away")}
        self.presses = Counter()
        self.tick = 0

    def start_team_press(self, real):
        probe = self

        def wrapped(self, team, players, now_s, excluded=frozenset()):
            real(self, team, players, now_s, excluded)  # tirage d'engagement inchangé (même flux DEFENSE)
            if not probe.followers:
                for p in players:
                    if p.team == team:
                        self.follows[p.name] = False
            probe.started[team] = now_s
            probe.roles[team] = self
            probe.presses[team] += 1
        return wrapped

    def observer(self, now_s, players, ball, scoring_team):
        self.tick += 1
        if ball.restart is not None or scoring_team is not None or not ball.holder:
            return
        holder = next((p for p in players if p.name == ball.holder), None)
        if holder is None:
            return
        dfd = _other(holder.team)
        age = now_s - self.started[dfd]
        inside = 0.0 <= age < TRIGGER_S
        if not inside and self.tick % OUTSIDE_EVERY:
            return
        mates = [p for p in players if p.team == holder.team]
        opponents = [p for p in players if p.team == dfd]
        values = Counter()
        chances = pass_chances(holder, mates, opponents)  # même filtre et même ordre que la liste suivante
        near = [m for m in mates if m is not holder and holder.position.distance_to(m.position) <= 40.0]
        for m, chance in zip(near, chances):
            if chance >= EASY_OPTION_PROBABILITY:
                values["faciles"] += 1
                values["faciles proches" if holder.position.distance_to(m.position) <= FOLLOW_M else "faciles loin"] += 1
            if chance >= OPTION_PROBABILITY:
                values["ouvertes"] += 1
        windows = ["hors fenêtre"]
        if inside:
            roles = self.roles.get(dfd)
            values["suiveurs"] = len(getattr(roles, "followed", {}) or {})
            windows = ["fenêtre", next(s[2] for s in SUBWINDOWS if s[0] <= age < s[1])]
        for w in windows:
            c = self.c[dfd][w]
            c["pas"] += 1
            for k in COUNTS:
                c[k] += values[k]


def _play_once(i: int, followers: bool) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe(followers)
    cls = defense_module.DefensiveRoles
    real = cls.start_team_press
    cls.start_team_press = probe.start_team_press(real)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0, observer=probe.observer)
    finally:
        cls.start_team_press = real
    teams = {}
    for side in ("home", "away"):
        teams[side] = {"club": (home if side == "home" else away).name, "pressings": probe.presses[side],
                       "buts": trace.home_goals if side == "home" else trace.away_goals,
                       "tirs": sum(1 for s in trace.shots if s.team == side),
                       **{w: dict(c) for w, c in probe.c[side].items()}}
    return {"empreinte": fingerprint(trace), "équipes": teams}


def play(i: int) -> dict:
    return {"match": i, "suiveurs": _play_once(i, True), "sans suiveurs": _play_once(i, False)}


# --- analyse ---------------------------------------------------------------------------------------------------------

def _per_step(window: str, key: str):
    def metric(t: dict) -> float | None:
        c = t.get(window, {})
        return c.get(key, 0) / c["pas"] if c.get("pas") else None
    return metric


METRICS = {f"{key}, {window}": _per_step(window, key)
           for window in ("fenêtre", "hors fenêtre", *(s[2] for s in SUBWINDOWS)) for key in COUNTS
           if not (key == "suiveurs" and window == "hors fenêtre")}
METRICS["pas en fenêtre (par match)"] = lambda t: t.get("fenêtre", {}).get("pas", 0)
METRICS["pressings d'équipe lancés"] = lambda t: t["pressings"]
METRICS["buts marqués"] = lambda t: t["buts"]
METRICS["tirs"] = lambda t: t["tirs"]


def _paired(results: list[dict], metric) -> tuple[int, float, float, float, float]:
    """Écart apparié (suiveurs - sans suiveurs) par équipe : n, moyenne sans, moyenne avec, IC95 de l'écart."""
    before, after = [], []
    for m in results:
        for side in ("home", "away"):
            va, vb = metric(m["suiveurs"]["équipes"][side]), metric(m["sans suiveurs"]["équipes"][side])
            if va is None or vb is None:
                continue
            after.append(va)
            before.append(vb)
    diffs = [x - y for x, y in zip(after, before)]
    n = len(diffs)
    if n < 2:
        return n, math.nan, math.nan, math.nan, math.nan
    mean, half = statistics.fmean(diffs), 1.96 * statistics.stdev(diffs) / math.sqrt(n)
    return n, statistics.fmean(before), statistics.fmean(after), mean - half, mean + half


def analyse(results: list[dict]) -> None:
    same = sum(1 for m in results if m["suiveurs"]["empreinte"] == m["sans suiveurs"]["empreinte"])
    print(f"matchs : {len(results)} ; empreintes identiques avec et sans suiveurs : {same}")
    print("-- par équipe sans ballon, écart apparié (suiveurs - sans suiveurs)")
    for name, metric in METRICS.items():
        n, b, a, lo, hi = _paired(results, metric)
        rel = 100.0 * (a - b) / b if b else math.nan
        print(f"   {name} : {b:.3f} -> {a:.3f} ({rel:+.1f} %), écart IC95 [{lo:+.3f} ; {hi:+.3f}] (n = {n})")


def main(argv: list[str]) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=2)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--json")
    parser.add_argument("--analyse", nargs="*")
    args = parser.parse_args(argv)
    if args.analyse:
        results = []
        for path in args.analyse:
            with open(path, encoding="utf-8") as f:
                results += json.load(f)["matchs"]
        analyse(sorted(results, key=lambda m: m["match"]))
        return
    started = time.perf_counter()
    indices = list(range(args.debut, args.debut + args.matchs))
    workers = max(1, min(args.processus, args.matchs))
    if workers == 1:
        results = [play(i) for i in indices]
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(play, indices))
    print(f"durée : {(time.perf_counter() - started) / 60:.1f} min")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"matchs": results}, f, ensure_ascii=False)
    analyse(results)


if __name__ == "__main__":
    main(sys.argv[1:])
