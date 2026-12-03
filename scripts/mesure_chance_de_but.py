r"""Chance de but face au réel et effet d'un défenseur proche (V2, ticket v2-realisme/56), moteur inchangé :

- conversion des tirs dans et hors de la surface, relue dans un relevé du `54` (`scripts.mesure_conduite_surface`,
  lignes de tir : [distance, dans la surface, xG, origine, but, …]), face au repère réel R-conv (Opta, Premier League
  2024-25 : 14,7 % dans la surface, 4,2 % hors de la surface, 31,7 % des tirs hors de la surface) ;
- décomposition de l'excès de buts : buts qu'auraient donnés les tirs du moteur aux taux réels par zone, puis aux taux
  réels et à la répartition réelle des zones ;
- défenseur proche : à chaque décision de conduite, un défenseur de champ dans le couloir du but à `NEAR_M` au plus ;
  progression vers le but jusqu'à la décision suivante du même porteur (au plus `STEP_S` plus tard).

Seuils validés par le propriétaire le 03/12/2026 (ticket `.scratch/v2-realisme/issues/56-*.md`).

Usage (PC) :
  conversion : .venv\Scripts\python.exe -m scripts.mesure_chance_de_but --conversion mesures\54-actuel.json
  relevé : .venv\Scripts\python.exe -m scripts.mesure_chance_de_but 100 --processus 10 --json f.json
  analyse : .venv\Scripts\python.exe -m scripts.mesure_chance_de_but --analyse f.json"""

from __future__ import annotations

import argparse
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
from scripts.mesure_defense_surface import ZONES, zone
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint
from v2engine import match
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2

# repère réel R-conv (Opta Analyst, Premier League 2024-25)
REAL_IN_BOX = 0.147
REAL_OUT_BOX = 0.042
REAL_OUT_SHARE = 0.317
NEAR_M = 5.0
CORRIDOR_M = 2.0
STEP_S = 0.6  # décision suivante du même porteur : le moteur redécide toutes les 0,5 s
# seuils validés (ticket 56)
GENEROUS = 1.25
SLOWED_SHARE = 0.80
SECONDS_PER_MATCH = 120.0
PARALLEL_EFFICIENCY = 0.65


def near_barring(team: str, holder: Vec2, opponents, reach: float = NEAR_M) -> bool:
    """Un défenseur de champ dans le couloir porteur - centre du but, à `CORRIDOR_M` au plus de la ligne et à `reach` au
    plus devant le porteur."""
    goal = Vec2(PITCH_LENGTH_M if team == "home" else 0.0, PITCH_WIDTH_M / 2.0)
    dx, dy = goal.x - holder.x, goal.y - holder.y
    length = math.hypot(dx, dy)
    if length < 1e-9:
        return False
    ux, uy = dx / length, dy / length
    for o in opponents:
        ox, oy = o.x - holder.x, o.y - holder.y
        along = ox * ux + oy * uy
        if 0.0 < along <= min(reach, length) and abs(ox * uy - oy * ux) <= CORRIDOR_M:
            return True
    return False


class StepProbe:
    """Chaque décision du porteur hors coup de pied arrêté : (instant, joueur, équipe, type, x, y, défenseur proche)."""

    def __init__(self) -> None:
        self.decisions: list[tuple] = []

    def install(self):
        inner = match._record_decision

        def record_decision(decisions, memory, holder, rivals, action, now_s, set_piece):
            inner(decisions, memory, holder, rivals, action, now_s, set_piece)
            if not set_piece:
                field = [r.position for r in rivals if r.poste != "GK"]
                self.decisions.append((now_s, holder.name, holder.team, action.kind, holder.position.x,
                                       holder.position.y, near_barring(holder.team, holder.position, field)))

        match._record_decision = record_decision

        def restore() -> None:
            match._record_decision = inner
        return restore


def steps(decisions: list[tuple]) -> list[list]:
    """Par décision de conduite suivie d'une décision du même porteur dans `STEP_S` : [zone, défenseur proche, mètres
    gagnés vers le but, durée (s)]."""
    by_player: dict[str, list[tuple]] = {}
    for d in decisions:
        by_player.setdefault(d[1], []).append(d)
    out = []
    for seq in by_player.values():
        seq.sort(key=lambda d: d[0])
        for a, b in zip(seq, seq[1:]):
            if a[3] != "dribble" or not 0.0 < b[0] - a[0] <= STEP_S:
                continue
            team = a[2]
            start, end = Vec2(a[4], a[5]), Vec2(b[4], b[5])
            out.append([zone(team, start), a[6], depth(team, start) - depth(team, end), b[0] - a[0]])
    return out


def play(i: int, duration_minutes: float = 90.0, probe: bool = True) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    collector = StepProbe()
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
        out["pas"] = steps(collector.decisions)
    del trace
    return out


# --- agrégation -------------------------------------------------------------------------------------------------------

def _interval(results, stat, fmt="{:.1%}") -> tuple[str, tuple[float, float, float]]:
    value, low, high = _bootstrap(results, stat)
    return f"{fmt.format(value)} [{fmt.format(low)} ; {fmt.format(high)}]", (value, low, high)


def _rate(rows: list, select) -> float:
    pool = [r for r in rows if select(r)]
    return statistics.mean(r[4] for r in pool) if pool else math.nan


def conversion(results: list[dict]) -> dict:
    """Relevé du `54` : lignes de tir [distance, dans la surface, xG, origine, but, …]."""
    out: dict = {"matchs": len(results)}
    shots = [s for res in results for s in res["tirs"]]
    n = max(1, len(results))
    out["tirs par équipe et par match"] = round(len(shots) / (2 * n), 2)
    out["part des tirs hors de la surface (repère 31,7 %)"] = f"{1 - statistics.mean(s[1] for s in shots):.1%}"
    verdicts = {}
    for label, select, real in (("dans la surface", lambda s: s[1], REAL_IN_BOX),
                                ("hors de la surface", lambda s: not s[1], REAL_OUT_BOX)):
        text, (value, low, _high) = _interval(results, lambda rs, f=select: _rate([s for r in rs for s in r["tirs"]], f))
        out[f"conversion {label} (repère {real:.1%}, IC 95 %)"] = text
        out[f"conversion {label} / repère"] = f"{value / real:.2f}"
        verdicts[label] = value >= GENEROUS * real and low > real
    out["conversion totale (IC 95 %)"] = _interval(results, lambda rs: _rate([s for r in rs for s in r["tirs"]],
                                                                             lambda s: True))[0]
    out["(c) chance de but trop généreuse (1,25 fois le repère, IC au-dessus)"] = bool(any(verdicts.values()))
    # décomposition, buts sur tir par match
    goals = sum(s[4] for s in shots) / n
    in_box = sum(s[1] for s in shots) / n
    out_box = len(shots) / n - in_box
    zone_real = in_box * REAL_IN_BOX + out_box * REAL_OUT_BOX
    mix_real = len(shots) / n * ((1 - REAL_OUT_SHARE) * REAL_IN_BOX + REAL_OUT_SHARE * REAL_OUT_BOX)
    out["buts sur tir par match (moteur)"] = round(goals, 2)
    out["mêmes tirs aux taux réels par zone"] = round(zone_real, 2)
    out["mêmes tirs aux taux réels et répartition réelle des zones"] = round(mix_real, 2)
    out["excès dû à la conversion à zone égale (buts par match)"] = round(goals - zone_real, 2)
    out["excès dû à la répartition des zones (buts par match)"] = round(zone_real - mix_real, 2)
    return out


def defender(results: list[dict]) -> dict:
    out: dict = {}

    def speed(z, near):
        def stat(rs):
            pool = [p for r in rs for p in r["pas"] if p[0] in z and p[1] == near]
            duration = sum(p[3] for p in pool)
            return sum(p[2] for p in pool) / duration if duration > 0 else math.nan
        return stat

    last30 = ZONES[:2]
    for label, z in (("30 derniers mètres", last30), ("surface", (ZONES[0],)), ("milieu (35-70 m)", (ZONES[2],))):
        for near in (True, False):
            n = sum(1 for r in results for p in r["pas"] if p[0] in z and p[1] == near)
            out[f"vitesse vers le but, {label}, {'avec' if near else 'sans'} défenseur barrant à 5 m (m/s, IC 95 %)"] = (
                _interval(results, speed(z, near), "{:.2f}")[0] + f" (n = {n})")
        share = statistics.mean(p[1] for r in results for p in r["pas"] if p[0] in z) if any(
            p[0] in z for r in results for p in r["pas"]) else math.nan
        out[f"part des pas de conduite avec un défenseur barrant à 5 m, {label}"] = f"{share:.1%}"

    def ratio(z):
        return lambda rs: (lambda a, b: a / b if b and not math.isnan(b) else math.nan)(speed(z, True)(rs),
                                                                                         speed(z, False)(rs))

    text, (value, _low, _high) = _interval(results, ratio(last30), "{:.2f}")
    out["avec / sans défenseur proche, 30 derniers mètres (IC 95 %)"] = text
    out["avec / sans défenseur proche, milieu (IC 95 %)"] = _interval(results, ratio((ZONES[2],)), "{:.2f}")[0]
    out["(a') défenseur proche sans effet (au moins 80 %)"] = bool(value >= SLOWED_SHARE)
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
    parser.add_argument("--analyse", help="JSON d'un relevé de ce script : défenseur proche")
    parser.add_argument("--conversion", help="JSON d'un relevé du `54` : conversion par zone et décomposition")
    args = parser.parse_args(argv)
    if args.conversion or args.analyse:
        out = {}
        if args.conversion:
            out["conversion (relevé du 54)"] = conversion(_load(args.conversion))
        if args.analyse:
            out["défenseur proche"] = defender(_load(args.analyse))
        _print(out)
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
    out = {"défenseur proche": defender(results), "durée (min)": round((time.perf_counter() - started) / 60.0, 1)}
    _print(out)


if __name__ == "__main__":
    main(sys.argv[1:])
