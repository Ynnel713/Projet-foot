r"""Sonde du ticket v2-realisme/L151, mesures M1 à M3 (lecture seule ; décision du propriétaire du 15/12/2026 sur Q-L151,
« A : garder, mesurer », DEC-051).

Critères déclarés avant la série (ticket, section « Décision Q-L151 et mesures M1 à M3 ») :
- M1 : course à la touche lâchée en conduite : part « adversaire d'abord » selon l'écart de vitesse
  Δ = moyenne (Pace, Acceleration) de l'adversaire le plus proche moins celle du porteur, par strate de distance au
  tirage (< 1,5 m, 1,5 à 3 m, >= 3 m) ; tenu si rapport haut / bas > 1, IC disjoints, dans au moins une strate.
- M2 : origine de chaque perte « conduite » ; tenu si toutes viennent du contact du ballon libre (`_step_loose_ball`,
  règle 19b) après une touche longue.
- M3 : tirs (et face-à-face) des possessions qui ont survécu à une perte tirée en conduite avec un adversaire à moins de
  1,5 m, pondérés par 1 - prod(1 - gêne) ; tenu si >= 50 % de la hausse des tirs (2,18 par match).

Enveloppes qui rendent le résultat tel quel : `match.dribble_lost`, `match._touch_intercepted`, `match.choose_action`,
`match._log`. Aucun tirage ajouté (`possession.pressure` et `gardien.face_to_face` sont des fonctions pures).

Usage (PC, depuis la racine) :
  relevé : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L151-sonde-mesures.py 100 --processus 15 --json f.json
  analyse : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L151-sonde-mesures.py --analyse f.json
  neutralité : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L151-sonde-mesures.py --neutre"""

from __future__ import annotations

import argparse
import json
import random
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.graines_validation import check_series  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import gardien, match  # noqa: E402
from v2engine.condition import effective_rating  # noqa: E402
from v2engine.geometry import PITCH_LENGTH_M  # noqa: E402
from v2engine.possession import pressure  # noqa: E402

STRATA = ("< 1,5 m", "1,5 à 3 m", ">= 3 m")
CONTACT_M = 1.5  # portée de l'ancienne dépossession (`DISPOSSESSION_RADIUS_M` retiré, = `match.TACKLE_RADIUS_M`)


def _speed(p) -> float:
    return 0.5 * (effective_rating(p, "Pace") + effective_rating(p, "Acceleration"))


def _stratum(d: float) -> str:
    return STRATA[0] if d < 1.5 else STRATA[1] if d < 3.0 else STRATA[2]


def _attacking_third(p) -> bool:
    return p.position.x > 2 * PITCH_LENGTH_M / 3 if p.team == "home" else p.position.x < PITCH_LENGTH_M / 3


class Probe:
    def __init__(self) -> None:
        self.c: Counter = Counter()
        self.m1: dict[str, dict[str, Counter]] = {s: {"draws": Counter(), "opp": Counter()} for s in STRATA}
        self.open: dict[str, tuple[str, int, str]] = {}  # porteur -> (strate, Δ, plus proche)
        self.loose_now: set[str] = set()
        self.last_touch_origin: dict[str, str] = {}
        self.team: str | None = None  # équipe en possession (dernier porteur qui décide)
        self.survive = 1.0  # produit des (1 - gêne) des pertes tirées au contact dans la possession en cours
        self.m3: Counter = Counter()

    def _resolve(self, name: str, outcome: str) -> None:
        stratum, delta, _ = self.open.pop(name)
        self.c[f"M1 issue|{outcome}"] += 1
        if outcome == "adversaire":
            self.m1[stratum]["opp"][delta] += 1

    def lost(self, real):
        def wrapped(holder, rivals, *args, **kwargs):
            result = real(holder, rivals, *args, **kwargs)
            action = sys._getframe(1).f_locals.get("action")
            if result and getattr(action, "kind", None) == "dribble":
                field = [p for p in rivals if p.poste != "GK"] or list(rivals)
                if field:
                    nearest = min(field, key=lambda p: holder.position.distance_to(p.position))
                    d = holder.position.distance_to(nearest.position)
                    delta = round(_speed(nearest) - _speed(holder))
                    stratum = _stratum(d)
                    self.open[holder.name] = (stratum, delta, nearest.name)
                    self.m1[stratum]["draws"][delta] += 1
                    self.c["M1 tirages"] += 1
                    self.loose_now.add(holder.name)
                    if d < CONTACT_M:  # M3 : l'ancien modèle l'aurait dépossédé avec la chance de la gêne
                        self.survive *= 1.0 - pressure(holder, rivals)
                        self.c["M3 pertes tirées au contact"] += 1
                        self.c["M3 pertes tirées au contact, tiers adverse"] += _attacking_third(holder)
            return result
        return wrapped

    def intercepted(self, real):
        def wrapped(ball, holder, players, start, dt, now_s):
            taker = real(ball, holder, players, start, dt, now_s)
            if taker is not None:
                loose = holder.name in self.loose_now
                self.last_touch_origin[holder.name] = "interception d'une touche lâchée" if loose \
                    else "interception d'une touche ordinaire"
                if holder.name in self.open:
                    self.c["M1 atteinte par le plus proche"] += taker.name == self.open[holder.name][2]
                    self._resolve(holder.name, "adversaire")
            return taker
        return wrapped

    def choose(self, real):
        def wrapped(holder, *args, **kwargs):
            if sys._getframe(1).f_code.co_name == "_step_ball":
                for name in list(self.open):
                    self._resolve(name, "porteur" if name == holder.name else "autre")
                self.loose_now.discard(holder.name)
                if holder.team != self.team:
                    self.team, self.survive = holder.team, 1.0
            return real(holder, *args, **kwargs)
        return wrapped

    def log(self, real):
        def wrapped(ball, now_s, kind, team, player, detail=None, other=None, *args, **kwargs):
            if kind == match.TOUCHE_LONGUE and other is None:
                self.last_touch_origin[player] = "touche longue de rotation"
            if kind == match.PERTE and detail == "conduite":
                caller = sys._getframe(1).f_code.co_name
                origin = self.last_touch_origin.get(player, "sans touche longue tracée")
                self.c[f"M2 perte conduite|{caller}|{origin}"] += 1
            if kind == match.TIR_EVENT and detail != "penalty":
                self.c["M3 tirs"] += 1
                weight = 1.0 - self.survive if team == self.team else 0.0
                self.m3["tirs pondérés"] += weight
                f = sys._getframe(1).f_locals
                shooter, keeper, opponents = f.get("holder"), f.get("keeper"), f.get("opponents")
                if shooter is not None and keeper is not None and opponents is not None \
                        and gardien.face_to_face(keeper, shooter, opponents):
                    self.c["M3 face-à-face"] += 1
                    self.m3["face-à-face pondérés"] += weight
            return real(ball, now_s, kind, team, player, detail, other, *args, **kwargs)
        return wrapped


NAMES = ("dribble_lost", "_touch_intercepted", "choose_action", "_log")


def play(i: int, duration_minutes: float = 90.0, probe_on: bool = True) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    saved = {n: getattr(match, n) for n in NAMES}
    if probe_on:
        for n, wrap in zip(NAMES, (probe.lost, probe.intercepted, probe.choose, probe.log)):
            setattr(match, n, wrap(saved[n]))
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=None)
    finally:
        for n, f in saved.items():
            setattr(match, n, f)
    return {"match": i, "empreinte": fingerprint(trace), "compteurs": dict(probe.c), "m3": dict(probe.m3),
            "m1": {s: {k: {str(a): n for a, n in v.items()} for k, v in d.items()} for s, d in probe.m1.items()}}


def _cuts(values: Counter) -> tuple[int, int]:
    total = sum(values.values())
    acc, low = 0, None
    for a in sorted(values):
        acc += values[a]
        if low is None and acc >= 0.2 * total:
            low = a
    acc, high = 0, None
    for a in sorted(values, reverse=True):
        acc += values[a]
        if high is None and acc >= 0.2 * total:
            high = a
    return low, high


def _boot(pairs, rng, n=1000) -> tuple[float, float, float]:
    est = sum(a for a, _ in pairs) / max(1, sum(b for _, b in pairs))
    vals = []
    for _ in range(n):
        s = [pairs[rng.randrange(len(pairs))] for _ in pairs]
        vals.append(sum(a for a, _ in s) / max(1, sum(b for _, b in s)))
    vals.sort()
    return est, vals[int(0.025 * n)], vals[int(0.975 * n) - 1]


def _m1(results, rng, strata, lo, hi) -> dict:
    def pairs(band):
        return [(sum(n for s in strata for a, n in r["m1"][s]["opp"].items() if band(int(a))),
                 sum(n for s in strata for a, n in r["m1"][s]["draws"].items() if band(int(a)))) for r in results]
    low, high = _boot(pairs(lambda a: a <= lo), rng), _boot(pairs(lambda a: a >= hi), rng)
    n_low = sum(b for _, b in pairs(lambda a: a <= lo))
    n_high = sum(b for _, b in pairs(lambda a: a >= hi))
    disjoint = low[2] < high[1] or high[2] < low[1]
    ratio = high[0] / low[0] if low[0] else None
    return {"Δ bas (tirages)": f"<= {lo} ({n_low})", "Δ haut (tirages)": f">= {hi} ({n_high})",
            "adversaire d'abord, bas": f"{100 * low[0]:.2f} % [{100 * low[1]:.2f} ; {100 * low[2]:.2f}]",
            "adversaire d'abord, haut": f"{100 * high[0]:.2f} % [{100 * high[1]:.2f} ; {100 * high[2]:.2f}]",
            "rapport haut / bas": None if ratio is None else round(ratio, 2),
            "TENU": bool(disjoint and ratio is not None and ratio > 1.0)}


def analyse(results: list[dict]) -> dict:
    rng = random.Random(20261215)
    c: Counter = Counter()
    m3: Counter = Counter()
    for r in results:
        c.update(r["compteurs"])
        m3.update(r["m3"])
    m = len(results)
    out: dict = {"matchs": m, "compteurs par match": {k: round(v / m, 3) for k, v in sorted(c.items())}}
    every: Counter = Counter()
    for r in results:
        for s in STRATA:
            every.update({int(a): n for a, n in r["m1"][s]["draws"].items()})
    lo, hi = _cuts(every)
    m1 = {s: _m1(results, rng, (s,), lo, hi) for s in STRATA}
    m1["toutes strates"] = _m1(results, rng, STRATA, lo, hi)
    m1["TENU (au moins une strate)"] = any(m1[s]["TENU"] for s in STRATA)
    out["M1"] = m1
    m2 = {k.split("|", 1)[1]: round(v / m, 3) for k, v in c.items() if k.startswith("M2 perte conduite|")}
    out["M2"] = {"pertes « conduite » par match, par fonction et origine": m2,
                 "TENU (toutes du contact du ballon libre après une touche longue)": all(
                     k.startswith("_step_loose_ball|") and not k.endswith("sans touche longue tracée") for k in m2)}
    shots = m3["tirs pondérés"] / m
    out["M3"] = {"tirs estimés en plus par match (pondérés)": round(shots, 3),
                 "part de la hausse observée des tirs (2,18)": round(shots / 2.18, 3),
                 "face-à-face estimés en plus par match": round(m3["face-à-face pondérés"] / m, 3),
                 "part de la hausse observée des face-à-face (1,35)": round(m3["face-à-face pondérés"] / m / 1.35, 3),
                 "pertes tirées au contact dans le tiers adverse (part)": round(
                     c["M3 pertes tirées au contact, tiers adverse"] / max(1, c["M3 pertes tirées au contact"]), 3),
                 "TENU (>= 50 %)": shots / 2.18 >= 0.5}
    return out


def _print(obj, indent: int = 0) -> None:
    for key, value in obj.items():
        if isinstance(value, dict):
            print(" " * indent + f"{key} :")
            _print(value, indent + 2)
        else:
            print(" " * indent + f"{key} : {value}")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=1)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--json")
    parser.add_argument("--analyse")
    parser.add_argument("--neutre", action="store_true")
    args = parser.parse_args(argv)
    if args.analyse:
        with open(args.analyse, encoding="utf-8") as f:
            _print(analyse(json.load(f)["matchs"]))
        return
    if args.neutre:
        a, b = play(0, 10.0, True), play(0, 10.0, False)
        print("empreintes identiques avec et sans sonde (match 0, 10 min) :", a["empreinte"] == b["empreinte"])
        print(a["compteurs"])
        return
    check_series(args.debut, args.matchs)
    workers = max(1, min(args.processus, args.matchs))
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
