"""Attribution de la ligne 2 de la porte 3 (`L106`) : pas à pas d'un moteur au suivant, mêmes graines ; règle au `L106-plan-series.md`.

  python l106_attribution.py NOM=trace.json NOM=trace.json ...          (dans l'ordre des moteurs, référence d'abord)
  python l106_attribution.py causes AVANT.json APRES.json               (allers-retours par cause, par match)
"""
import json
import math
import os
import statistics
import sys
from collections import Counter

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]


def load(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)["matchs"]


def step(before: list[float], after: list[float], base: float) -> tuple[float, float, float]:
    """Écart apparié en part de la référence, avec son intervalle à 95 %."""
    gaps = [b - a for a, b in zip(before, after, strict=True)]
    mean, half = statistics.fmean(gaps), 1.96 * statistics.stdev(gaps) / math.sqrt(len(gaps))
    return mean / base, (mean - half) / base, (mean + half) / base


def named(steps: dict[str, tuple[float, float, float]], total: float) -> list[str]:
    return [k for k, (mean, low, _) in steps.items() if mean >= total / 2.0 and low > 0.0]


def chain(series: dict[str, dict[int, float]]) -> str:
    names, ids = list(series), sorted(set.intersection(*(set(s) for s in series.values())))
    values = {n: [series[n][i] for i in ids] for n in names}
    base = statistics.fmean(values[names[0]])
    out, steps = [f"{len(ids)} matchs appariés ; {names[0]} : {base:.3f}"], {}
    for a, b in zip(names, names[1:]):
        steps[f"{a} -> {b}"] = found = step(values[a], values[b], base)
        out.append(f"  {a} -> {b} : {statistics.fmean(values[b]):.3f} ; {found[0]:+.1%} [{found[1]:+.1%} ; {found[2]:+.1%}]")
    total = step(values[names[0]], values[names[-1]], base)
    out.append(f"  total : {total[0]:+.1%} [{total[1]:+.1%} ; {total[2]:+.1%}]\n  => {', '.join(named(steps, total[0])) or 'réparti'}")
    return "\n".join(out)


def causes(before: list[dict], after: list[dict]) -> str:
    count = [sum((Counter(m["allers-retours par cause"]) for m in games), Counter()) for games in (before, after)]
    n = len(before)
    rows = sorted(count[0] | count[1], key=lambda k: -abs(count[1][k] - count[0][k]))
    return "\n".join([f"{n} matchs ; allers-retours en 2 s par match : {sum(count[0].values()) / n:.0f} -> {sum(count[1].values()) / n:.0f}",
                      *(f"  {k} : {count[0][k] / n:.1f} -> {count[1][k] / n:.1f} ({(count[1][k] - count[0][k]) / n:+.1f})" for k in rows[:14])])


if __name__ == "__main__":
    if sys.argv[1] == "causes":
        print(causes(load(sys.argv[2]), load(sys.argv[3])))
    else:
        from scripts.porte import PORTES
        line = next(x for x in PORTES["3"] if x.nom.startswith("2."))
        print(line.nom + "\n" + chain({k: {m["match"]: line.extract(m) for m in load(p)} for k, p in (a.split("=", 1) for a in sys.argv[1:])}))
