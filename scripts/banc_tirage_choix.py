r"""Banc hors match du tirage du choix du porteur (V2, ticket v2-realisme/52a) : sur des situations réelles exportées
par le relevé du `51` (`scripts.mesure_ecart_meilleur_choix --export`), compare quatre structures de tirage et cale
l'amplitude de l'erreur (`_ERROR_POINTS`) sur la courbe validée du meilleur choix (`decision.best_choice_probability`).

Les valeurs sont les valeurs réelles des options (tirage seul, (g) du `51`), en part de la meilleure ; l'écart-type
d'une décision vaut erreur(Decisions) x multiplicateur (Composure sous pression) x échelle. Structures (toutes : une
erreur par direction de conduite, comme `felt`) :

- S0 actuelle : une conduite retenue (la meilleure avec son erreur), puis une erreur fraîche par option ;
- S1 une erreur par option, conduites comprises (la conduite garde son erreur, pas de second tirage) ;
- S2 S1, les directions de conduite de même valeur (écart < `SAME_VALUE`, 1 % de la meilleure) comptées une fois ;
- S3 par famille (conduites distinctes comme S2, passes, tir) : chaque famille juge sa meilleure option avec erreur,
  diminuée de ce que le maximum de k erreurs ajoute en moyenne (sigma x E[max de k normales]) : le porteur ne se fie
  pas à la meilleure apparence d'une famille parce qu'elle a beaucoup d'options.

Pour chaque situation, taux de meilleur choix et part de conduites sont calculés une fois sur une grille d'écarts-types
(`GRID`, mêmes tirages pour toutes les structures, générateur semé par sha256 du match et du rang) ; une valeur des
repères se lit ensuite par interpolation, ce qui rend le calage (descente par coordonnée, section dorée) immédiat.

Seuils validés par le propriétaire le 03/12/2026 (ticket `.scratch/v2-realisme/issues/52a-*.md`).

Usage (PC) : .venv\Scripts\python.exe -m scripts.banc_tirage_choix situations.json [--calage 0-19] [--controle 20-39]"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
import sys
import time
from dataclasses import dataclass

import numpy as np

from v2engine.decision import BEST_CHOICE_TOLERANCE, best_choice_probability

# repères du moteur au 03/12/2026 (`decision._ERROR_POINTS`, test d'égalité dans tests/test_banc_tirage_choix.py)
CURRENT_POINTS = ((11.0, 1.1), (40.0, 0.42), (55.0, 0.36), (75.0, 0.26), (99.0, 0.08))
NOTES = tuple(n for n, _ in CURRENT_POINTS)
DECISIONS_BANDS = ((40.0, "0-40"), (55.0, "40-55"), (65.0, "55-65"), (75.0, "65-75"), (math.inf, "75-100"))
STRUCTURES = ("S0", "S1", "S2", "S3")
TRIALS = 200
GRID = np.geomspace(0.005, 6.0, 48)  # écart-type effectif, en part de la meilleure valeur
SAME_VALUE = 0.01  # S2, S3 : directions de conduite de même valeur
SHARE_POINTS = 0.05  # structure acceptable : part des conduites à 5 points de la part réelle
CALAGE_POINTS = 0.03  # amplitude calée : 3 points par tranche (calage)
CONTROLE_POINTS = 0.05  # 5 points par tranche (contrôle)
ANCHOR_RANGE = (0.002, 3.0)  # bornes des repères cherchés
ROUNDS = 25


def band(value: float) -> str:
    return next(label for limit, label in DECISIONS_BANDS if value < limit)


def expected_max(k: int) -> float:
    """Espérance du maximum de k variables normales centrées réduites (intégration numérique)."""
    if k <= 1:
        return 0.0
    x = np.linspace(-9.0, 9.0, 6001)
    phi = np.exp(-x * x / 2.0) / math.sqrt(2.0 * math.pi)
    cdf = 0.5 * (1.0 + np.vectorize(math.erf)(x / math.sqrt(2.0)))
    return float(np.trapezoid(x * k * phi * cdf ** (k - 1), x))


_EXPECTED_MAX: dict[int, float] = {}


def bias(k: int) -> float:
    if k not in _EXPECTED_MAX:
        _EXPECTED_MAX[k] = expected_max(k)
    return _EXPECTED_MAX[k]


@dataclass(frozen=True)
class Case:
    """Une situation exportée : types (d, p, s), valeurs réelles en part de la meilleure, Decisions, multiplicateur
    de l'erreur sous pression, échelle de l'écart-type."""
    types: str
    values: tuple[float, ...]
    decisions: float
    multiplier: float = 1.0
    scale: float = 1.0
    match: int = 0
    rank: int = 0

    @property
    def best_is_dribble(self) -> bool:
        return self.types[int(np.argmax(self.values))] == "d"


def distinct_dribbles(values: np.ndarray, dribbles: np.ndarray) -> np.ndarray:
    """Directions de conduite comptées une fois si leurs valeurs diffèrent de moins de `SAME_VALUE` (dans l'ordre)."""
    kept: list[int] = []
    for i in dribbles:
        if all(abs(values[i] - values[j]) >= SAME_VALUE for j in kept):
            kept.append(int(i))
    return np.asarray(kept, dtype=int)


def choices(case: Case, structure: str, sigma: np.ndarray, noise: np.ndarray, fresh: np.ndarray) -> np.ndarray:
    """Option choisie pour chaque écart-type de `sigma` (G,) et chaque tirage : tableau (G, T) d'indices.
    `noise` (T, n) : erreur par option (gardée pour les conduites) ; `fresh` (T, n) : second tirage de S0."""
    v = np.asarray(case.values)
    kinds = np.asarray(list(case.types))
    s = sigma[:, None, None]
    dribbles, others = np.flatnonzero(kinds == "d"), np.flatnonzero(kinds != "d")
    G, T = sigma.size, noise.shape[0]
    if structure == "S0":
        if dribbles.size:
            kept = v[dribbles] + noise[None, :, dribbles] * s
            drive = dribbles[kept.argmax(axis=2)]  # (G, T)
            cand = np.concatenate([drive[:, :, None], np.broadcast_to(others, (G, T, others.size))], axis=2)
        else:
            cand = np.broadcast_to(others, (G, T, others.size))
        pick = (v[cand] + fresh[np.arange(T)[None, :, None], cand] * s).argmax(axis=2)
        return np.take_along_axis(cand, pick[:, :, None], axis=2)[:, :, 0]
    if structure == "S1":
        return (v + noise[None] * s).argmax(axis=2)
    pool = np.concatenate([distinct_dribbles(v, dribbles), others]) if dribbles.size else others
    if structure == "S2":
        pick = (v[pool] + noise[None, :, pool] * s).argmax(axis=2)
        return pool[pick]
    if structure == "S3":
        families = [f for f in (distinct_dribbles(v, dribbles) if dribbles.size else np.asarray([], int),
                                np.flatnonzero(kinds == "p"), np.flatnonzero(kinds == "s")) if f.size]
        best_idx, best_val = [], []
        for fam in families:
            noisy = v[fam] + noise[None, :, fam] * s
            j = noisy.argmax(axis=2)
            best_idx.append(fam[j])
            best_val.append(noisy.max(axis=2) - bias(fam.size) * sigma[:, None])
        which = np.stack(best_val, axis=2).argmax(axis=2)
        return np.take_along_axis(np.stack(best_idx, axis=2), which[:, :, None], axis=2)[:, :, 0]
    raise ValueError(structure)


def rng_for(case: Case) -> np.random.Generator:
    key = hashlib.sha256(f"v2-realisme/52a:{case.match}:{case.rank}".encode()).digest()
    return np.random.default_rng(int.from_bytes(key[:8], "big"))


def profile(case: Case, structures=STRUCTURES, trials: int = TRIALS) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """Pour chaque structure : (taux de meilleur choix, part de conduites) sur la grille `GRID` d'écarts-types
    effectifs. Mêmes tirages pour toutes les structures."""
    v = np.asarray(case.values)
    n = v.size
    rng = rng_for(case)
    noise, fresh = rng.standard_normal((trials, n)), rng.standard_normal((trials, n))
    ok = (v.max() - v) < BEST_CHOICE_TOLERANCE
    is_dribble = np.asarray([t == "d" for t in case.types])
    out = {}
    for structure in structures:
        chosen = choices(case, structure, GRID, noise, fresh)
        out[structure] = (ok[chosen].mean(axis=1), is_dribble[chosen].mean(axis=1))
    return out


def base_error(note: np.ndarray, points) -> np.ndarray:
    notes = np.asarray([n for n, _ in points])
    errors = np.asarray([e for _, e in points])
    return np.interp(np.clip(note, notes[0], notes[-1]), notes, errors)


class Bench:
    """Profils d'un échantillon de situations, lus pour n'importe quels repères."""

    def __init__(self, cases: list[Case], structures=STRUCTURES) -> None:
        self.cases = cases
        self.structures = structures
        self.notes = np.asarray([c.decisions for c in cases])
        self.factor = np.asarray([c.multiplier * c.scale for c in cases])
        self.bands = np.asarray([band(c.decisions) for c in cases])
        self.real_dribble = np.asarray([c.best_is_dribble for c in cases], dtype=float)
        self.target = np.asarray([best_choice_probability(c.decisions) for c in cases])
        rates = {s: np.empty((len(cases), GRID.size)) for s in structures}
        drives = {s: np.empty((len(cases), GRID.size)) for s in structures}
        for i, case in enumerate(cases):
            for s, (r, d) in profile(case, structures).items():
                rates[s][i], drives[s][i] = r, d
        self.rates, self.drives = rates, drives
        self.log_grid = np.log(GRID)

    def _read(self, table: np.ndarray, points) -> np.ndarray:
        sigma = np.clip(base_error(self.notes, points) * self.factor, GRID[0], GRID[-1])
        pos = np.interp(np.log(sigma), self.log_grid, np.arange(GRID.size))
        lo = np.minimum(pos.astype(int), GRID.size - 2)
        w = pos - lo
        rows = np.arange(len(self.cases))
        return table[rows, lo] * (1.0 - w) + table[rows, lo + 1] * w

    def by_band(self, structure: str, points) -> dict[str, dict[str, float]]:
        rate, drive = self._read(self.rates[structure], points), self._read(self.drives[structure], points)
        out = {}
        for _, label in DECISIONS_BANDS:
            m = self.bands == label
            if m.any():
                out[label] = {"n": int(m.sum()), "taux": float(rate[m].mean()), "courbe": float(self.target[m].mean()),
                              "conduites": float(drive[m].mean()), "conduites réelles": float(self.real_dribble[m].mean())}
        out["tout"] = {"n": len(self.cases), "taux": float(rate.mean()), "courbe": float(self.target.mean()),
                       "conduites": float(drive.mean()), "conduites réelles": float(self.real_dribble.mean())}
        return out

    def loss(self, structure: str, points) -> float:
        return sum((row["taux"] - row["courbe"]) ** 2 for label, row in self.by_band(structure, points).items()
                   if label != "tout")

    def calibrate(self, structure: str, start=CURRENT_POINTS) -> tuple[tuple[float, float], ...]:
        """Repères décroissants qui rapprochent le taux de la courbe dans chaque tranche (descente par coordonnée,
        section dorée sur chaque repère, entre ses voisins)."""
        errors = [e for _, e in start]
        golden = (math.sqrt(5.0) - 1.0) / 2.0
        for _ in range(ROUNDS):
            for j in range(len(errors)):
                hi = errors[j - 1] if j > 0 else ANCHOR_RANGE[1]
                lo = errors[j + 1] if j + 1 < len(errors) else ANCHOR_RANGE[0]
                if hi <= lo:
                    continue

                def f(x: float) -> float:
                    trial = errors.copy()
                    trial[j] = x
                    return self.loss(structure, tuple(zip(NOTES, trial)))
                a, b = math.log(lo), math.log(hi)
                c, d = b - golden * (b - a), a + golden * (b - a)
                fc, fd = f(math.exp(c)), f(math.exp(d))
                for _ in range(30):
                    if fc < fd:
                        b, d, fd = d, c, fc
                        c = b - golden * (b - a)
                        fc = f(math.exp(c))
                    else:
                        a, c, fc = c, d, fd
                        d = a + golden * (b - a)
                        fd = f(math.exp(d))
                errors[j] = math.exp((a + b) / 2.0)
        return tuple(zip(NOTES, (round(e, 3) for e in errors)))


def acceptable_share(rows: dict) -> bool:
    return all(abs(r["conduites"] - r["conduites réelles"]) <= SHARE_POINTS for r in rows.values())


def on_curve(rows: dict, tolerance: float) -> bool:
    return all(abs(r["taux"] - r["courbe"]) <= tolerance for label, r in rows.items() if label != "tout")


def load(path: str, first: int, last: int) -> list[Case]:
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    cases = []
    for m in data:
        if not first <= m["match"] <= last:
            continue
        for rank, s in enumerate(m["situations"]):
            cases.append(Case(s["types"], tuple(s["valeurs"]), s["decisions"], s["multiplicateur"], s["échelle"],
                              m["match"], rank))
    return cases


def _span(text: str) -> tuple[int, int]:
    a, b = text.split("-")
    return int(a), int(b)


def _row(rows: dict) -> str:
    return " | ".join(f"{k} {100 * r['taux']:.1f} % (courbe {100 * r['courbe']:.1f}) conduites "
                      f"{100 * r['conduites']:.1f} % (réelles {100 * r['conduites réelles']:.1f})"
                      for k, r in rows.items())


def run(path: str, calage: tuple[int, int], controle: tuple[int, int]) -> dict:
    started = time.perf_counter()
    train = Bench(load(path, *calage))
    test = Bench(load(path, *controle))
    out: dict = {"situations (calage / contrôle)": f"{len(train.cases)} / {len(test.cases)}"}
    retained = None
    for s in STRUCTURES:
        now = train.by_band(s, CURRENT_POINTS)
        points = train.calibrate(s)
        fit, check = train.by_band(s, points), test.by_band(s, points)
        verdict = {"conduites à 5 points (calée, calage)": acceptable_share(fit),
                   "conduites à 5 points (calée, contrôle)": acceptable_share(check),
                   "courbe à 3 points (calage)": on_curve(fit, CALAGE_POINTS),
                   "courbe à 5 points (contrôle)": on_curve(check, CONTROLE_POINTS)}
        out[s] = {"repères actuels (calage)": _row(now), "repères calés": points,
                  "calée (calage)": _row(fit), "calée (contrôle)": _row(check), "critères": verdict}
        if retained is None and s != "S0" and all(verdict.values()):
            retained = s
    if retained is None and all(out["S0"]["critères"].values()):
        retained = "S0"
    out["structure retenue (ordre S1, S2, S3 ; S0 si elle passe)"] = retained
    out["durée (min)"] = round((time.perf_counter() - started) / 60.0, 1)
    return out


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("situations")
    parser.add_argument("--calage", default="0-19")
    parser.add_argument("--controle", default="20-39")
    parser.add_argument("--json")
    args = parser.parse_args(argv)
    out = run(args.situations, _span(args.calage), _span(args.controle))
    for k, v in out.items():
        if isinstance(v, dict):
            print(f"{k} :")
            for kk, vv in v.items():
                print(f"    {kk} : {vv}")
        else:
            print(f"{k} : {v}")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(sys.argv[1:])
