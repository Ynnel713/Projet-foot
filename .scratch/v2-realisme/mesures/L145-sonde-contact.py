r"""Sonde du ticket v2-realisme/L145 (diagnostic, moteur inchangé, lecture seule) : ballon pris au contact, dépossession
après une perte (`decision.lost_carry_outcome`, sans attribut) contre tacle (`duel.resolve_tackle`, Tackling contre
Strength).

Critères déclarés avant la série (ticket) :
- K1 : dépossessions comptées = compteur du banc (`L133-apres-100`, 24,25 par match) ; répartition par geste perdu.
- K2 : par canal, ballons pris par pas d'exposition (adversaire à moins de 1,5 m), quintile supérieur contre inférieur
  du Tackling du plus proche, IC à 95 % par rééchantillonnage des matchs ; double modèle confirmé si la dépossession ne
  varie pas (IC qui se recouvrent), le tacle oui (IC disjoints), et dépossessions >= 50 % des ballons pris.
- K3 : cumul des risques, part des dépossessions après un geste qui lit déjà le Tackling.

Enveloppes qui rendent le résultat tel quel : `match.best_placed_tackler` (exposition, rayon du tacle debout),
`match.lost_carry_outcome`, `match.resolve_tackle`. Aucun tirage.

Usage (PC, depuis la racine) :
  relevé : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L145-sonde-contact.py 100 --processus 15 --json f.json
  analyse : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L145-sonde-contact.py --analyse f.json
  neutralité : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L145-sonde-contact.py --neutre"""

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
from v2engine import match  # noqa: E402
from v2engine.condition import effective_rating  # noqa: E402
from v2engine.decision import DISPOSSESSION_RADIUS_M  # noqa: E402

GESTES = {"dribble": "conduite", "take_on": "contournement", "hook": "crochet"}


def _r(player, attr) -> int:
    return int(round(effective_rating(player, attr)))


class Probe:
    def __init__(self) -> None:
        self.expo_t: Counter = Counter()  # pas d'exposition par Tackling du plus proche (arrondi)
        self.expo_s: Counter = Counter()  # par Strength du porteur
        self.dispo_t: Counter = Counter()  # dépossessions par Tackling du preneur
        self.dispo_s: Counter = Counter()  # par Strength du porteur
        self.tack_t: Counter = Counter()  # tacles gagnés propres par Tackling du tacleur
        self.tack_s: Counter = Counter()
        self.tack_any_t: Counter = Counter()  # tacles gagnés (propres ou contrés)
        self.tries_t: Counter = Counter()  # tacles tentés
        self.c: Counter = Counter()

    def placed(self, real):
        def wrapped(holder, players, radius_m, *args, **kwargs):
            if radius_m == match.TACKLE_RADIUS_M:
                frame = sys._getframe(1)
                everyone = frame.f_locals.get("players") or players
                near = [p for p in everyone if p.team != holder.team
                        and holder.position.distance_to(p.position) < DISPOSSESSION_RADIUS_M]
                if near:
                    nearest = min(near, key=lambda p: holder.position.distance_to(p.position))
                    self.expo_t[_r(nearest, "Tackling")] += 1
                    self.expo_s[_r(holder, "Strength")] += 1
                    self.c["pas d'exposition"] += 1
            return real(holder, players, radius_m, *args, **kwargs)
        return wrapped

    def outcome(self, real):
        def wrapped(holder, opponents, heading, long_touch=True):
            taker, velocity = real(holder, opponents, heading, long_touch=long_touch)
            action = sys._getframe(1).f_locals.get("action")
            kind = GESTES.get(getattr(action, "kind", None), "rotation")
            if taker is not None:
                self.c[f"dépossessions|{kind}"] += 1
                self.c["dépossessions"] += 1
                self.dispo_t[_r(taker, "Tackling")] += 1
                self.dispo_s[_r(holder, "Strength")] += 1
            elif velocity is not None:
                self.c[f"touches trop longues|{kind}"] += 1
            else:
                self.c[f"gardés|{kind}"] += 1
            return taker, velocity
        return wrapped

    def tackle(self, real):
        def wrapped(tackler, holder, sliding=False):
            result = real(tackler, holder, sliding=sliding)
            t = _r(tackler, "Tackling")
            self.tries_t[t] += 1
            self.c["tacles tentés"] += 1
            self.c["tacles glissés"] += bool(sliding)
            self.c["tacles fautes"] += bool(result.foul)
            if result.won:
                self.c["tacles gagnés"] += 1
                self.tack_any_t[t] += 1
                if result.clean:
                    self.c["tacles gagnés propres"] += 1
                    self.tack_t[t] += 1
                    self.tack_s[_r(holder, "Strength")] += 1
            return result
        return wrapped


def play(i: int, duration_minutes: float = 90.0, probe_on: bool = True) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    saved = (match.best_placed_tackler, match.lost_carry_outcome, match.resolve_tackle)
    if probe_on:
        match.best_placed_tackler = probe.placed(saved[0])
        match.lost_carry_outcome = probe.outcome(saved[1])
        match.resolve_tackle = probe.tackle(saved[2])
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=None)
    finally:
        match.best_placed_tackler, match.lost_carry_outcome, match.resolve_tackle = saved
    return {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
            "empreinte": fingerprint(trace), "buts": trace.home_goals + trace.away_goals, "compteurs": dict(probe.c),
            **{k: {str(a): n for a, n in getattr(probe, k).items()}
               for k in ("expo_t", "expo_s", "dispo_t", "dispo_s", "tack_t", "tack_s", "tack_any_t", "tries_t")}}


def _quintile_cuts(expo: Counter) -> tuple[int, int]:
    """Bornes des quintiles extrêmes de l'exposition : (note max du quintile inférieur, note min du supérieur)."""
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


def _fmt(t) -> str:
    return f"{1e4 * t[0]:.2f} [{1e4 * t[1]:.2f} ; {1e4 * t[2]:.2f}] pour 10 000 pas"


def analyse(results: list[dict]) -> dict:
    rng = random.Random(20261215)  # rééchantillonnage reproductible (sonde seulement)
    c: Counter = Counter()
    expo_t: Counter = Counter()
    expo_s: Counter = Counter()
    for r in results:
        c.update(r["compteurs"])
        expo_t.update({int(a): n for a, n in r["expo_t"].items()})
        expo_s.update({int(a): n for a, n in r["expo_s"].items()})
    m = len(results)
    out: dict = {"matchs": m, "buts": sum(r["buts"] for r in results)}
    k1 = {"dépossessions par match (banc L133 : 24,25)": round(c["dépossessions"] / m, 2)}
    for kind in ("conduite", "contournement", "crochet", "rotation"):
        k1[f"dépossessions après {kind}, par match"] = round(c[f"dépossessions|{kind}"] / m, 2)
    k1["tacles gagnés par match (banc L133 : 8,37)"] = round(c["tacles gagnés"] / m, 2)
    k1["tacles gagnés propres par match"] = round(c["tacles gagnés propres"] / m, 2)
    out["K1"] = k1
    lo_t, hi_t = _quintile_cuts(expo_t)
    lo_s, hi_s = _quintile_cuts(expo_s)
    k2: dict = {"quintiles du Tackling du plus proche (exposition)": f"<= {lo_t} / >= {hi_t}"}
    verdict = {}
    for label, num in (("dépossession", "dispo_t"), ("tacle gagné propre", "tack_t"), ("tacle gagné (tous)", "tack_any_t")):
        low = _boot(_rate(results, num, "expo_t", lambda a: a <= lo_t), rng)
        high = _boot(_rate(results, num, "expo_t", lambda a: a >= hi_t), rng)
        disjoint = low[2] < high[1] or high[2] < low[1]
        k2[f"{label} : Tackling bas"] = _fmt(low)
        k2[f"{label} : Tackling haut"] = _fmt(high)
        k2[f"{label} : rapport haut / bas"] = round(high[0] / low[0], 2) if low[0] else None
        k2[f"{label} : IC disjoints"] = disjoint
        verdict[label] = disjoint
    taken = c["dépossessions"] + c["tacles gagnés propres"]
    share = c["dépossessions"] / taken if taken else 0.0
    k2["part des dépossessions parmi les ballons pris (dépossessions + tacles gagnés propres)"] = \
        f"{c['dépossessions']} / {taken} ({100 * share:.1f} %)"
    k2["DOUBLE MODÈLE CONFIRMÉ"] = (not verdict["dépossession"]) and verdict["tacle gagné propre"] and share >= 0.5
    out["K2"] = k2
    k2s: dict = {"quintiles de la Strength du porteur (exposition)": f"<= {lo_s} / >= {hi_s}"}
    for label, num in (("dépossession", "dispo_s"), ("tacle gagné propre", "tack_s")):
        low = _boot(_rate(results, num, "expo_s", lambda a: a <= lo_s), rng)
        high = _boot(_rate(results, num, "expo_s", lambda a: a >= hi_s), rng)
        k2s[f"{label} : Strength basse"] = _fmt(low)
        k2s[f"{label} : Strength haute"] = _fmt(high)
        k2s[f"{label} : rapport haute / basse"] = round(high[0] / low[0], 2) if low[0] else None
        k2s[f"{label} : IC disjoints"] = low[2] < high[1] or high[2] < low[1]
    out["K2 Strength (descriptif)"] = k2s
    expo = c["pas d'exposition"]
    k3 = {"pas d'exposition par match": round(expo / m),
          "dépossessions pour 10 000 pas d'exposition": round(1e4 * c["dépossessions"] / expo, 2) if expo else None,
          "tacles gagnés propres pour 10 000 pas": round(1e4 * c["tacles gagnés propres"] / expo, 2) if expo else None,
          "total pour 10 000 pas": round(1e4 * taken / expo, 2) if expo else None,
          "dépossessions après un geste qui lit le Tackling (contournement, crochet)": (
              f"{c['dépossessions|contournement'] + c['dépossessions|crochet']} / {c['dépossessions']}"),
          "tacles tentés par match": round(c["tacles tentés"] / m, 2),
          "tacles : fautes par match": round(c["tacles fautes"] / m, 2)}
    out["K3"] = k3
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
