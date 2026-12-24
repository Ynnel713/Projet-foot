r"""Ligne défensive et ballon près du but (V2, ticket v2-realisme/L191, base), moteur inchangé.

Lecture seule : `Bloc.update` est enveloppé. Toutes les 0,5 s de jeu en cours, quand un joueur de champ adverse tient le
ballon à moins de 25 m (dans la longueur) du but que l'équipe défend, on relève pour l'équipe qui défend :
- la ligne prévue (`Bloc.lines`, hauteur de la dernière ligne sans ballon, depuis son but) et sa décomposition avec les
  termes du moteur (`scripts.sonde_hauteur_ligne.components`) : terme du ballon, terme de pression, plafond de
  l'attaquant le plus avancé ;
- la place du ballon (porteur), le défenseur de champ le plus bas et le nombre de joueurs de champ derrière le ballon.
Et pour chaque tir à moins de 30 m du but : le nombre de défenseurs de champ plus près du but que le tireur.

Mesures (ticket L191) :
1. part des instants où la ligne prévue est devant le ballon (plus loin de son but que le porteur) ;
2. joueurs de champ derrière le ballon ;
3. part des tirs à moins de 30 m avec 0 ou 1 défenseur de champ devant le but.
Intervalles à 95 % par match (grappes) : moyenne des proportions par match ± 1,96 SE (erreur type entre matchs).
Parts : ligne devant le ballon à cause du terme du ballon seul, de la pression (ballon seul derrière, ballon + pression
devant), ou du plancher ; ligne derrière le ballon mais défenseur le plus bas devant (retard des joueurs sur la ligne).

Usage (PC) :
  relevé : .venv\Scripts\python.exe -m scripts.sonde_ligne_ballon 100 --processus 18 --json f.json
  analyse : .venv\Scripts\python.exe -m scripts.sonde_ligne_ballon --analyse f.json
  comparaison : .venv\Scripts\python.exe -m scripts.sonde_ligne_ballon --comparer avant.json apres.json"""

from __future__ import annotations

import argparse
import json
import math
import random
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)
from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts.graines_validation import check_series
from scripts.mesure_conduite_surface import _print
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint
from scripts.sonde_hauteur_ligne import components
from v2engine import bloc as bloc_module
from v2engine import match
from v2engine.defense import own_goal

NEAR_M = 25.0  # ballon à moins de 25 m de son but, dans la longueur (mesure de départ du L191)
SHOT_M = 30.0  # tirs à moins de 30 m du but
SAMPLE_TICKS = 5  # un relevé toutes les 0,5 s (tick de 0,1 s)
SECONDS_PER_MATCH = 95.0
PARALLEL_EFFICIENCY = 0.65


class Probe:
    def __init__(self) -> None:
        self.trace = None
        self.rows: list[list] = []  # [ballon, ligne, terme ballon, pression, plafond, défenseur le plus bas, derrière]
        self.shots: list[list] = []  # [distance du tireur au but, défenseurs devant le but]
        self.seen_shots = 0

    def bloc_update(self, real):
        probe = self

        def wrapped(self, players, ball, now_s=0.0, memory=None):
            out = real(self, players, ball, now_s, memory)
            probe._after_update(self, players, ball, now_s, memory)
            return out
        return wrapped

    def _after_update(self, bloc, players, ball, now_s, memory) -> None:
        if round(now_s * 10) % SAMPLE_TICKS or ball.restart is not None or ball.set_piece is not None:
            return
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        if holder is None or holder.poste == "GK":
            return
        team = "away" if holder.team == "home" else "home"
        progress = bloc_module._progress
        b = progress(team, holder.position.x)
        line = bloc.lines.get(team)
        if b >= NEAR_M or line is None:
            return
        parts = components(bloc, team, players, ball, now_s, memory)
        if parts is None:
            return
        base, press, cap, _, _, _ = parts
        own = [progress(team, p.position.x) for p in players if p.team == team and p.poste != "GK"]
        self.rows.append([round(b, 2), round(line, 2), round(base, 2), round(press, 2), round(cap, 2),
                          round(min(own), 2), sum(x < b for x in own)])

    def __call__(self, now_s: float, players, ball, scoring_team) -> None:
        shots = self.trace.shots if self.trace is not None else []
        while self.seen_shots < len(shots):
            s = shots[self.seen_shots]
            self.seen_shots += 1
            team = "away" if s.team == "home" else "home"
            goal = own_goal(team)
            d = math.hypot(s.x - goal.x, s.y - goal.y)
            if d >= SHOT_M:
                continue
            ahead = sum(math.hypot(p.position.x - goal.x, p.position.y - goal.y) < d
                        for p in players if p.team == team and p.poste != "GK")
            self.shots.append([round(d, 1), ahead])


def play(i: int, duration_minutes: float = 90.0) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    real_update = bloc_module.Bloc.update
    bloc_module.Bloc.update = probe.bloc_update(real_update)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=probe,
                                     on_start=lambda t: setattr(probe, "trace", t))
    finally:
        bloc_module.Bloc.update = real_update
    out = {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
           "empreinte": fingerprint(trace), "buts": trace.home_goals + trace.away_goals,
           "tirs": len(trace.shots), "hors-jeu": len(trace.offsides), "instants": probe.rows, "tirs proches": probe.shots}
    del trace
    return out


def _interval(values: list[float]) -> tuple[float, float, float]:
    """Moyenne et intervalle à 95 % (± 1,96 SE entre matchs)."""
    n = len(values)
    if n == 0:
        return float("nan"), float("nan"), float("nan")
    mean = sum(values) / n
    se = math.sqrt(sum((v - mean) ** 2 for v in values) / (n - 1) / n) if n > 1 else 0.0
    return round(mean, 3), round(mean - 1.96 * se, 3), round(mean + 1.96 * se, 3)


def _per_match(results: list[dict], key: str, test) -> list[float]:
    return [sum(1 for r in m[key] if test(r)) / len(m[key]) for m in results if m[key]]


def analyse(results: list[dict]) -> dict:
    rows = [r for m in results for r in m["instants"]]
    shots = [s for m in results for s in m["tirs proches"]]
    ahead = [r for r in rows if r[1] > r[0]]
    n = len(ahead) or 1

    def why(r) -> str:
        b, line, base, press, cap, low, _ = r
        if line <= b:
            return ""
        if min(base + press, cap) <= b:
            return "plancher de 5 m"
        if cap < base + press:
            return "plafond (attaquant le plus avancé + TRAP_DEPTH_M - gain)"
        if base > b:
            return "terme du ballon seul devant"
        return "pression (ballon seul derrière)"
    causes: dict[str, int] = {}
    for r in ahead:
        causes[why(r)] = causes.get(why(r), 0) + 1
    behind_line = [r for r in rows if r[1] <= r[0]]
    lag = [r for r in behind_line if r[5] > r[0]]
    return {
        "matchs": len(results),
        "instants (ballon à moins de 25 m)": len(rows),
        "1. ligne prévue devant le ballon (part, IC 95 % par match)": _interval(
            _per_match(results, "instants", lambda r: r[1] > r[0])),
        "   C1 : ligne prévue devant le ballon, ballon à 5 m ou plus du but (part des instants)": round(
            sum(r[1] > r[0] + 1e-6 for r in rows if r[0] >= bloc_module._DEPTH_MARGIN_M)
            / (sum(r[0] >= bloc_module._DEPTH_MARGIN_M for r in rows) or 1), 4),
        "   parts des instants ligne devant": {k: round(v / n, 3) for k, v in sorted(causes.items())},
        "   écart ligne - ballon quand devant (m, moyenne)": round(sum(r[1] - r[0] for r in ahead) / n, 2),
        "   pression moyenne (m) quand devant": round(sum(r[3] for r in ahead) / n, 2),
        "   terme du ballon seul devant le ballon (part des instants ligne devant)":
            round(sum(r[2] > r[0] for r in ahead) / n, 3),
        "   ballon + pression devant le ballon (part des instants ligne devant)":
            round(sum(r[2] + r[3] > r[0] for r in ahead) / n, 3),
        "   plafond actif (part des instants)": round(sum(r[4] < r[2] + r[3] for r in rows) / (len(rows) or 1), 3),
        "   ligne derrière le ballon mais défenseur le plus bas devant (part des instants)":
            round(len(lag) / (len(rows) or 1), 3),
        "2. joueurs de champ derrière le ballon (moyenne, IC 95 % par match)": _interval(
            [sum(r[6] for r in m["instants"]) / len(m["instants"]) for m in results if m["instants"]]),
        "   0 ou 1 joueur derrière (part des instants)": round(sum(r[6] <= 1 for r in rows) / (len(rows) or 1), 3),
        "tirs à moins de 30 m": len(shots),
        "3. tirs à moins de 30 m avec 0 ou 1 défenseur devant le but (part, IC 95 % par match)": _interval(
            _per_match(results, "tirs proches", lambda s: s[1] <= 1)),
        "   même part, tous tirs regroupés": round(sum(s[1] <= 1 for s in shots) / (len(shots) or 1), 3),
        "témoins : buts, tirs, hors-jeu par match": [
            round(sum(m[k] for m in results) / len(results), 2) for k in ("buts", "tirs", "hors-jeu")],
    }


def compare(before: list[dict], after: list[dict]) -> dict:
    return {"avant": analyse(before), "après": analyse(after)}


def _load(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)["matchs"]


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=10)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--minutes", type=float, default=90.0)
    parser.add_argument("--json")
    parser.add_argument("--analyse")
    parser.add_argument("--comparer", nargs=2)
    args = parser.parse_args(argv)
    if args.analyse:
        _print(analyse(_load(args.analyse)))
        return
    if args.comparer:
        _print(compare(_load(args.comparer[0]), _load(args.comparer[1])))
        return
    check_series(args.debut, args.matchs)
    workers = max(1, min(args.processus, args.matchs))
    expected = args.matchs * SECONDS_PER_MATCH / (1 if workers == 1 else workers * PARALLEL_EFFICIENCY) / 60.0
    print(f"{args.matchs} matchs, {workers} processus : environ {expected:.0f} min", flush=True)
    started = time.perf_counter()
    indices = range(args.debut, args.debut + args.matchs)
    if workers == 1:
        results = [play(i, args.minutes) for i in indices]
    else:
        with ProcessPoolExecutor(workers) as pool:
            results = list(pool.map(play, indices, [args.minutes] * args.matchs))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"matchs": results}, f, ensure_ascii=False)
    out = analyse(results)
    out["durée (min)"] = round((time.perf_counter() - started) / 60.0, 1)
    _print(out)


if __name__ == "__main__":
    main(sys.argv[1:])
