r"""Sonde du ticket v2-realisme/L151 (correctif, lecture seule) : ballon pris au contact par canal, après le retrait de la
dépossession sans attribut (DEC-045, DEC-048 à DEC-050).

Critères déclarés avant la série (ticket, section « Lancement ») :
- C1-tacle : ballons gagnés par le tacle (maîtrisés et contrés) par pas d'exposition (adversaire à moins de 1,5 m),
  quintile haut contre bas du Tackling du plus proche : rapport > 1, IC à 95 % disjoints.
- C2-tacle : même mesure selon la Strength du porteur : rapport < 1, IC disjoints.
- C1-contournement : contournements et crochets ratés par tentative, quintile haut contre bas du Tackling du défenseur
  visé : rapport > 1, IC disjoints ; part maîtrisée croissante avec q = 1 - chance du geste (cohérence).
- C-conduite : pertes effectives en conduite (touche lâchée atteinte par un adversaire) par tirage de conduite, quintile
  bas contre haut du Dribbling du porteur : bas > haut, IC disjoints.
- C-récupération : touches lâchées en conduite atteintes par un adversaire, part reprise par lui au contrôle, quintile
  haut contre bas de son First Touch et de sa Pace : rapport > 1 pour au moins l'une, IC disjoints.
- C3 : zéro perte « conduite » ou « rotation » attribuée à un adversaire (journal du match).
- Garde : au moins 1 perte effective en conduite (touche lâchée atteinte par un adversaire) par match.

Enveloppes qui rendent le résultat tel quel : `match.best_placed_tackler` (exposition), `match.resolve_tackle`,
`match._take_on`, `match.dribble_lost`, `match._touch_intercepted`, `match.attempt_control`, `match._log`. Aucun tirage
ajouté (la chance du geste est recalculée par les fonctions pures de `duel`).

Usage (PC, depuis la racine) :
  relevé : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L151-sonde-canaux.py 100 --processus 15 --json f.json
  analyse : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L151-sonde-canaux.py --analyse f.json
  neutralité : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L151-sonde-canaux.py --neutre"""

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
from v2engine import duel, match  # noqa: E402
from v2engine.condition import effective_rating  # noqa: E402

KEYS = ("expo_t", "expo_s", "tack_t", "tack_s", "tries_def", "fails_def", "draws_d", "losses_d",
        "reach_ft", "taken_ft", "reach_pace", "taken_pace")


def _r(player, attr) -> int:
    return int(round(effective_rating(player, attr)))


class Probe:
    def __init__(self) -> None:
        for k in KEYS:
            setattr(self, k, Counter())
        self.c: Counter = Counter()
        self.q_clean: list[list] = []  # [q, maîtrisé] par contournement ou crochet raté
        self.loose: dict[str, int] = {}  # porteurs dont la touche est lâchée (perte tirée en conduite) : leur Dribbling
        self.reached: dict[str, tuple[int, int]] = {}  # adversaire qui a atteint une touche lâchée : (First Touch, Pace)

    def placed(self, real):
        def wrapped(holder, players, radius_m, *args, **kwargs):
            if radius_m == match.TACKLE_RADIUS_M:
                everyone = sys._getframe(1).f_locals.get("players") or players
                near = [p for p in everyone if p.team != holder.team
                        and holder.position.distance_to(p.position) < match.TACKLE_RADIUS_M]
                if near:
                    nearest = min(near, key=lambda p: holder.position.distance_to(p.position))
                    self.expo_t[_r(nearest, "Tackling")] += 1
                    self.expo_s[_r(holder, "Strength")] += 1
                    self.c["pas d'exposition"] += 1
            return real(holder, players, radius_m, *args, **kwargs)
        return wrapped

    def tackle(self, real):
        def wrapped(tackler, holder, sliding=False):
            result = real(tackler, holder, sliding=sliding)
            self.c["tacles tentés"] += 1
            self.c["tacles fautes"] += bool(result.foul)
            if result.won:
                self.c["tacles gagnés"] += 1
                self.c["tacles gagnés propres"] += bool(result.clean)
                self.tack_t[_r(tackler, "Tackling")] += 1
                self.tack_s[_r(holder, "Strength")] += 1
            return result
        return wrapped

    def take_on(self, real):
        def wrapped(ball, holder, defender_name, point, players, now_s, kind="take_on"):
            defender = next(p for p in players if p.name == defender_name)
            side = duel.take_on_side(holder, defender, point)
            p = (duel.hook_probability if kind == "hook" else duel.take_on_probability)(holder, defender, side)
            outcome = real(ball, holder, defender_name, point, players, now_s, kind)
            won, clean = outcome if isinstance(outcome, tuple) else (outcome, None)
            t = _r(defender, "Tackling")
            self.tries_def[t] += 1
            self.c[f"tentés|{kind}"] += 1
            if not won:
                self.fails_def[t] += 1
                self.c[f"ratés|{kind}"] += 1
                if clean is not None:
                    self.c[f"ratés maîtrisés|{kind}"] += bool(clean)
                    self.q_clean.append([round(1.0 - p, 3), bool(clean)])
            return outcome
        return wrapped

    def lost(self, real):
        def wrapped(holder, rivals, *args, **kwargs):
            result = real(holder, rivals, *args, **kwargs)
            action = sys._getframe(1).f_locals.get("action")
            if getattr(action, "kind", None) == "dribble":
                self.loose.pop(holder.name, None)
                d = _r(holder, "Dribbling")
                self.draws_d[d] += 1
                if result:
                    self.c["pertes tirées en conduite"] += 1
                    self.loose[holder.name] = d
            elif result:
                self.c["pertes en rotation"] += 1
            return result
        return wrapped

    def intercepted(self, real):
        def wrapped(ball, holder, players, start, dt, now_s):
            taker = real(ball, holder, players, start, dt, now_s)
            if taker is not None:
                self.c["touches interceptées"] += 1
                if holder.name in self.loose:
                    self.losses_d[self.loose.pop(holder.name)] += 1
                    self.c["touches lâchées atteintes par un adversaire"] += 1
                    ft, pace = _r(taker, "First Touch"), _r(taker, "Pace")
                    self.reached[taker.name] = (ft, pace)
                    self.reach_ft[ft] += 1
                    self.reach_pace[pace] += 1
            return taker
        return wrapped

    def control(self, real):
        def wrapped(player, *args, **kwargs):
            ok = real(player, *args, **kwargs)
            notes = self.reached.pop(player.name, None)
            if notes is not None and ok:
                self.c["touches lâchées reprises au contrôle"] += 1
                self.taken_ft[notes[0]] += 1
                self.taken_pace[notes[1]] += 1
            return ok
        return wrapped

    def log(self, real):
        def wrapped(ball, now_s, kind, team, player, detail=None, other=None, *args, **kwargs):
            if kind == match.PERTE and other is not None:
                self.c[f"PERTE attribuée|{detail}"] += 1
            return real(ball, now_s, kind, team, player, detail, other, *args, **kwargs)
        return wrapped


NAMES = ("best_placed_tackler", "resolve_tackle", "_take_on", "dribble_lost", "_touch_intercepted", "attempt_control",
         "_log")


def play(i: int, duration_minutes: float = 90.0, probe_on: bool = True) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    saved = {n: getattr(match, n) for n in NAMES}
    if probe_on:
        for n, wrap in zip(NAMES, (probe.placed, probe.tackle, probe.take_on, probe.lost, probe.intercepted,
                                   probe.control, probe.log)):
            setattr(match, n, wrap(saved[n]))
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=None)
    finally:
        for n, f in saved.items():
            setattr(match, n, f)
    return {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
            "empreinte": fingerprint(trace), "buts": trace.home_goals + trace.away_goals, "compteurs": dict(probe.c),
            "q_maitrise": probe.q_clean, **{k: {str(a): n for a, n in getattr(probe, k).items()} for k in KEYS}}


def _quintile_cuts(expo: Counter) -> tuple[int, int]:
    """(note max du quintile inférieur, note min du supérieur) de l'exposition."""
    total = sum(expo.values())
    acc, low = 0, None
    for a in sorted(expo):
        acc += expo[a]
        if low is None and acc >= 0.2 * total:
            low = a
    acc, high = 0, None
    for a in sorted(expo, reverse=True):
        acc += expo[a]
        if high is None and acc >= 0.2 * total:
            high = a
    return low, high


def _rate(results, num_key, den_key, band) -> list[tuple[float, float]]:
    return [(sum(n for a, n in r[num_key].items() if band(int(a))), sum(n for a, n in r[den_key].items() if band(int(a))))
            for r in results]


def _boot(pairs, rng, n=1000) -> tuple[float, float, float]:
    est = sum(a for a, _ in pairs) / max(1, sum(b for _, b in pairs))
    vals = []
    for _ in range(n):
        s = [pairs[rng.randrange(len(pairs))] for _ in pairs]
        vals.append(sum(a for a, _ in s) / max(1, sum(b for _, b in s)))
    vals.sort()
    return est, vals[int(0.025 * n)], vals[int(0.975 * n) - 1]


def _compare(results, rng, num, den, label, want_high_above: bool) -> dict:
    expo: Counter = Counter()
    for r in results:
        expo.update({int(a): n for a, n in r[den].items()})
    lo, hi = _quintile_cuts(expo)
    low = _boot(_rate(results, num, den, lambda a: a <= lo), rng)
    high = _boot(_rate(results, num, den, lambda a: a >= hi), rng)
    disjoint = low[2] < high[1] or high[2] < low[1]
    ratio = high[0] / low[0] if low[0] else None
    ok = disjoint and ratio is not None and (ratio > 1.0 if want_high_above else ratio < 1.0)
    return {f"{label} : quintiles": f"<= {lo} / >= {hi}",
            f"{label} : bas": f"{100 * low[0]:.3f} % [{100 * low[1]:.3f} ; {100 * low[2]:.3f}]",
            f"{label} : haut": f"{100 * high[0]:.3f} % [{100 * high[1]:.3f} ; {100 * high[2]:.3f}]",
            f"{label} : rapport haut / bas": None if ratio is None else round(ratio, 2),
            f"{label} : TENU": ok}


def analyse(results: list[dict]) -> dict:
    rng = random.Random(20261215)  # rééchantillonnage reproductible (sonde seulement)
    c: Counter = Counter()
    for r in results:
        c.update(r["compteurs"])
    m = len(results)
    out: dict = {"matchs": m, "buts": sum(r["buts"] for r in results),
                 "compteurs par match": {k: round(v / m, 2) for k, v in sorted(c.items())}}
    out["C1-tacle"] = _compare(results, rng, "tack_t", "expo_t", "Tackling du plus proche", True)
    out["C2-tacle"] = _compare(results, rng, "tack_s", "expo_s", "Strength du porteur", False)
    c1c = _compare(results, rng, "fails_def", "tries_def", "Tackling du défenseur visé", True)
    q = sorted(sum((r["q_maitrise"] for r in results), []))
    if q:
        third = len(q) // 3
        parts = [q[:third], q[third:2 * third], q[2 * third:]]
        shares = [sum(x[1] for x in part) / len(part) for part in parts if part]
        c1c["part maîtrisée par tiers de q (bas, milieu, haut)"] = [round(100 * s, 1) for s in shares]
        c1c["part maîtrisée croissante avec q"] = all(a < b for a, b in zip(shares, shares[1:]))
    out["C1-contournement"] = c1c
    out["C-conduite (pertes effectives par tirage)"] = _compare(results, rng, "losses_d", "draws_d",
                                                               "Dribbling du porteur", False)
    out["C-récupération (First Touch)"] = _compare(results, rng, "taken_ft", "reach_ft", "First Touch du récupérateur", True)
    out["C-récupération (Pace)"] = _compare(results, rng, "taken_pace", "reach_pace", "Pace du récupérateur", True)
    attributed = c["PERTE attribuée|conduite"] + c["PERTE attribuée|rotation"]
    out["C3"] = {"pertes « conduite » ou « rotation » attribuées": attributed, "TENU": attributed == 0}
    lost = c["touches lâchées atteintes par un adversaire"]
    out["Garde"] = {"pertes effectives en conduite par match": round(lost / m, 2),
                    "pertes tirées en conduite par match": round(c["pertes tirées en conduite"] / m, 2),
                    "TENUE (>= 1)": lost / m >= 1.0}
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
