r"""Sonde du ticket v2-realisme/L152 (copie de la sonde du L146, enveloppe inchangée ; ajouts : import de
`scripts.processus` en premier, critères C1, C2, C3 et témoins du contrat du L152, section « L152 » de l'analyse).

Texte d'origine (L146) : d'où vient la faute au tacle.

Critères déclarés avant la série (ticket) :
- F1 : tacles tentés et fautes par match identiques à la sonde du L145 (43,14 et 20,08).
- F2 : part de faute parmi les tacles dont le tirage de réussite gagne contre ceux qui ratent, IC à 95 % par
  rééchantillonnage des matchs ; faute indépendante de la réussite confirmée si les IC se recouvrent.
- F3 : (faute moyenne - base moyenne) / faute moyenne ; fautes attendues avec la base seule, base et angle, base et
  vitesse, base et glissé ; empilement confirmé si les facteurs portent au moins un tiers de la faute moyenne.

Enveloppe de `match.resolve_tackle` qui rend le résultat tel quel ; pendant l'appel, `flux.DUEL.random` est lu au passage
(mêmes valeurs, même nombre de tirages). Les grandeurs (angle, vitesse, base, facteurs) sont recalculées avant l'appel
par les fonctions pures de `duel`.

Usage (PC, depuis la racine) :
  relevé : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L152-sonde-faute.py 100 --processus 15 --json f.json
  analyse : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L152-sonde-faute.py --analyse f.json
  neutralité : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L152-sonde-faute.py --neutre"""

from __future__ import annotations

import argparse
import json
import random
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

import scripts.processus  # noqa: E402,F401  (en premier : un seul fil de calcul numérique, L159)

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.graines_validation import check_series  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import duel, flux, match  # noqa: E402
from v2engine.condition import effective_rating  # noqa: E402


class Probe:
    def __init__(self) -> None:
        self.rows: list[list] = []  # [glissé, angle, vitesse, base, f_angle, f_vitesse, faute_p, réussite_p, gagné, faute]

    def tackle(self, real):
        def wrapped(tackler, holder, sliding=False):
            angle = duel.tackle_approach_angle_deg(tackler, holder)
            closing = duel.tackle_closing_speed_mps(tackler, holder)
            excess = max(0.0, closing - duel.TACKLE_CLOSING_FREE_MPS)
            f_angle = duel._interpolate(angle, duel.TACKLE_ANGLE_POINTS_DEG, duel.TACKLE_ANGLE_FOUL)
            f_speed = min(duel.TACKLE_CLOSING_FOUL_MAX, 1.0 + duel.TACKLE_CLOSING_FOUL_PER_MPS * excess)
            base = duel.foul_probability(effective_rating(tackler, "Aggression"))
            success_p, foul_p = duel.tackle_probabilities(tackler, holder, sliding)
            draws: list[float] = []
            rng = flux.DUEL
            original = rng.random

            def spy() -> float:
                value = original()
                draws.append(value)
                return value
            rng.random = spy
            try:
                result = real(tackler, holder, sliding=sliding)
            finally:
                del rng.random  # retire l'attribut d'instance : la méthode de classe revient
            won_draw = draws[0] < success_p if draws else None
            self.rows.append([bool(sliding), round(angle, 1), round(closing, 2), round(base, 4), round(f_angle, 4),
                              round(f_speed, 4), round(foul_p, 4), round(success_p, 4), won_draw, bool(result.foul)])
            return result
        return wrapped


def play(i: int, duration_minutes: float = 90.0, probe_on: bool = True) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    saved = match.resolve_tackle
    if probe_on:
        match.resolve_tackle = probe.tackle(saved)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=None)
    finally:
        match.resolve_tackle = saved
    return {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
            "empreinte": fingerprint(trace), "buts": trace.home_goals + trace.away_goals, "tacles": probe.rows}


def _boot(per_match, rng, n=1000):
    """Rapport de sommes (num, den) par match, IC à 95 % par rééchantillonnage des matchs."""
    est = sum(a for a, _ in per_match) / max(1, sum(b for _, b in per_match))
    vals = []
    for _ in range(n):
        s = [per_match[rng.randrange(len(per_match))] for _ in per_match]
        vals.append(sum(a for a, _ in s) / max(1, sum(b for _, b in s)))
    vals.sort()
    return est, vals[int(0.025 * n)], vals[int(0.975 * n) - 1]


def _pct(t) -> str:
    return f"{100 * t[0]:.1f} % [{100 * t[1]:.1f} ; {100 * t[2]:.1f}]"


def _share(rows, keep) -> str:
    sel = [r for r in rows if keep(r)]
    return f"{100 * sum(r[9] for r in sel) / len(sel):.1f} % ({len(sel)} tacles)" if sel else "-"


def analyse(results: list[dict]) -> dict:
    rng = random.Random(20261215)  # rééchantillonnage reproductible (sonde seulement)
    m = len(results)
    rows = [r for res in results for r in res["tacles"]]
    out: dict = {"matchs": m, "buts": sum(r["buts"] for r in results)}
    out["F1"] = {"tacles tentés par match (L145 : 43,14)": round(len(rows) / m, 2),
                 "fautes par match (L145 : 20,08)": round(sum(r[9] for r in rows) / m, 2),
                 "part de faute, tous tacles": _share(rows, lambda r: True)}
    won = _boot([(sum(r[9] for r in res["tacles"] if r[8]), sum(1 for r in res["tacles"] if r[8])) for res in results], rng)
    lost = _boot([(sum(r[9] for r in res["tacles"] if r[8] is False), sum(1 for r in res["tacles"] if r[8] is False))
                  for res in results], rng)
    out["F2"] = {"faute parmi les tirages de réussite gagnants": _pct(won),
                 "faute parmi les tirages ratés": _pct(lost),
                 "IC recouvrants (faute indépendante de la réussite)": not (won[2] < lost[1] or lost[2] < won[1]),
                 "tirages gagnants annulés par la faute, par match": round(sum(1 for r in rows if r[8] and r[9]) / m, 2),
                 "tirages gagnants, par match": round(sum(1 for r in rows if r[8]) / m, 2)}
    slide = lambda r: duel.SLIDE_FOUL_FACTOR if r[0] else 1.0  # noqa: E731
    cap = duel.TACKLE_FOUL_MAX
    mean_foul = sum(r[6] for r in rows) / len(rows)
    mean_base = sum(r[3] for r in rows) / len(rows)
    out["F3"] = {
        "chance de faute moyenne": round(mean_foul, 4), "base moyenne (Aggression)": round(mean_base, 4),
        "part due aux facteurs (angle, vitesse, glissé)": f"{100 * (mean_foul - mean_base) / mean_foul:.1f} %",
        "EMPILEMENT CONFIRMÉ (>= 1/3)": (mean_foul - mean_base) / mean_foul >= 1 / 3,
        "fautes attendues par match, base seule": round(sum(r[3] for r in rows) / m, 2),
        "base et angle": round(sum(min(cap, r[3] * r[4]) for r in rows) / m, 2),
        "base et vitesse": round(sum(min(cap, r[3] * r[5]) for r in rows) / m, 2),
        "base et glissé": round(sum(min(cap, r[3] * slide(r)) for r in rows) / m, 2),
        "tous facteurs (moteur)": round(sum(r[6] for r in rows) / m, 2),
        "tacles au plafond de 0,90": f"{sum(r[6] >= cap - 1e-9 for r in rows)} / {len(rows)}",
        "facteur d'angle moyen": round(sum(r[4] for r in rows) / len(rows), 3),
        "facteur de vitesse moyen": round(sum(r[5] for r in rows) / len(rows), 3),
        "tacles glissés": f"{sum(r[0] for r in rows)} / {len(rows)}"}
    stand = [r for r in rows if not r[0]]
    out["descriptif (part de faute observée)"] = {
        "debout": _share(rows, lambda r: not r[0]), "glissé": _share(rows, lambda r: r[0]),
        "debout, de face (< 45°)": _share(stand, lambda r: r[1] < 45),
        "debout, de côté (45 à 135°)": _share(stand, lambda r: 45 <= r[1] <= 135),
        "debout, par derrière (> 135°)": _share(stand, lambda r: r[1] > 135),
        "debout, vitesse <= 2 m/s": _share(stand, lambda r: r[2] <= 2.0),
        "debout, vitesse 2 à 4 m/s": _share(stand, lambda r: 2.0 < r[2] <= 4.0),
        "debout, vitesse > 4 m/s": _share(stand, lambda r: r[2] > 4.0),
        "tirage de réussite gagnant, par match": round(sum(1 for r in rows if r[8]) / m, 2)}
    return out


# --- Contrat du L152 (DEC-206), déclaré avant la série -------------------------------------------------------------
L152_RHO = 1 / 3
L152_SW = 0.441  # normalisation remesurée sur la base « avant » (L152-avant-sonde-100.json ; 0,430 au L146)
L152_KR = 1 / (1 - (1 - L152_RHO) * L152_SW)
L152_KG = L152_RHO * L152_KR


def _raw(r) -> float:
    """Chance de faute avant plafond et avant le facteur d'issue : base x angle x vitesse x glissé."""
    return r[3] * r[4] * r[5] * (duel.SLIDE_FOUL_FACTOR if r[0] else 1.0)


def analyse_l152(results: list[dict]) -> dict:
    rng = random.Random(20261221)
    m = len(results)
    rows = [r for res in results for r in res["tacles"] if r[8] is not None]
    bases = sorted(r[3] for r in rows)
    cuts = (bases[len(bases) // 3], bases[2 * len(bases) // 3])
    tier = lambda b: 0 if b < cuts[0] else 1 if b < cuts[1] else 2  # noqa: E731
    out: dict = {"tacles par match": round(len(rows) / m, 2),
                 "C3 fautes de tacle par match (garde)": round(sum(r[9] for r in rows) / m, 3)}
    c1 = {}
    for t, name in enumerate(("bas", "milieu", "haut")):
        won = _boot([(sum(r[9] for r in res["tacles"] if r[8] and tier(r[3]) == t),
                      sum(1 for r in res["tacles"] if r[8] and tier(r[3]) == t)) for res in results], rng)
        lost = _boot([(sum(r[9] for r in res["tacles"] if r[8] is False and tier(r[3]) == t),
                       sum(1 for r in res["tacles"] if r[8] is False and tier(r[3]) == t)) for res in results], rng)
        c1[f"tiers d'Aggression {name}"] = {"faute | gagné": _pct(won), "faute | raté": _pct(lost),
                                            "IC disjoints, gagné sous raté": won[2] < lost[1]}
    out["C1"] = c1
    out["C1 tenu (trois tiers)"] = all(v["IC disjoints, gagné sous raté"] for v in c1.values())
    free = [r for r in rows if _raw(r) * L152_KR < duel.TACKLE_FOUL_MAX]
    w = [r for r in free if r[8]]
    lo = [r for r in free if not r[8]]
    ratio = (sum(r[9] for r in w) / sum(_raw(r) for r in w)) / (sum(r[9] for r in lo) / sum(_raw(r) for r in lo))
    out["C2 rapport observé (fautes / chance brute) gagné sur raté, hors plafond"] = round(ratio, 3)
    out["C2 tenu (1/3 ± 0,07)"] = abs(ratio - L152_RHO) <= 0.07
    stand = [r for r in rows if not r[0]]
    back = sum(r[9] for r in stand if r[1] > 135) / max(1, sum(1 for r in stand if r[1] > 135))
    front = sum(r[9] for r in stand if r[1] < 45) / max(1, sum(1 for r in stand if r[1] < 45))
    out["témoins"] = {"tirages gagnants par match": round(sum(1 for r in rows if r[8]) / m, 2),
                      "gains annulés par la faute, par match": round(sum(1 for r in rows if r[8] and r[9]) / m, 2),
                      "récupérations effectives par tacle": round(sum(1 for r in rows if r[8] and not r[9]) / len(rows), 3),
                      "rapport faute par derrière / de face (debout)": round(back / front, 3) if front else None,
                      "buts par match": round(sum(r["buts"] for r in results) / m, 3)}
    out["fautes par match, par graine"] = [sum(r[9] for r in res["tacles"]) for res in results]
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
            data = json.load(f)["matchs"]
        _print(analyse(data))
        _print({"L152": analyse_l152(data)})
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
