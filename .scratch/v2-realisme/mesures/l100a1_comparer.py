"""Comparaison appariée « avant / après » du plongeon (`L100a1`, DEC-303) sur deux relevés de `l100a1_ombre.py` (sonde
inchangée, mêmes graines, même machine). Lecture seule. Intervalle à 95 % : rééchantillonnage des matchs, le même tirage pour les
deux moteurs. La sonde écrit l'entrée dans le but avant de voir un plongeon du même pas ; corrigé ici avec la liste des plongeons,
sans effet sur l'« avant », qui n'en a pas : plongeon gagné, l'entrée n'a pas eu lieu, elle est retirée ; raté, c'est un geste.

  python l100a1_comparer.py AVANT.jsonl APRES.jsonl
"""
import json
import math
import random
import sys

DRAWS = 4000


def load(path) -> dict[int, dict]:
    rows = [json.loads(line) for line in open(path, encoding="utf-8") if line.strip()]
    assert len({r["graine"] for r in rows}) == len(rows), "graine en double"
    return {r["graine"]: r for r in rows}


def entries(r) -> list[tuple[dict, bool]]:
    """Entrées en conduite dans le but qui ont bien eu lieu, et : le gardien a-t-il plongé (raté) au même pas ?"""
    out = []
    for s in r["sorties"]:
        same = [d[1] for d in r["plongeons"] if abs(d[0] - s["s"]) <= 0.05 and d[3] == s["joueur"]]
        if s["ligne"] == "but" and s["facon"] == "conduite" and all(issue == "raté" for issue in same):
            out.append((s, bool(same)))
    return out


def passive(r) -> int:
    return sum(s["gardien_passif"] and not dived for s, dived in entries(r))


def q1(p) -> bool:
    return p["traverse_m"] is not None and p["traverse_m"] < 3.0 and not p["gestes"] and not p["traverse_sur_ligne"]


def crossed(p) -> bool:
    return p["traversee"] is not None and not p["traversee"]["geste"]


def frank(r, issue=None) -> int:
    return sum(p["franc"] and (issue is None or p["issue"] == issue) for p in r["possessions"])


one = lambda r: 1  # noqa: E731
LINES = (
    ("1. traversées Q1 sans plongeon, geste ni gardien au sol, par match", lambda r: sum(q1(p) and not p["plonge"] and not p["au_sol"] for p in r["possessions"]), one, 1),
    ("   les mêmes, gardien au sol compris", lambda r: sum(q1(p) and not p["plonge"] for p in r["possessions"]), one, 1),
    ("   traversées de l'ombre (définition large), gardien au sol exclu", lambda r: sum(crossed(p) and not p["traversee"]["au_sol"] for p in r["ombre"]), one, 1),
    ("2. K3 C, entrées en conduite, gardien passif à portée (%)", passive, lambda r: len(entries(r)), 100),
    ("   entrées en conduite dans le but, par match", lambda r: len(entries(r)), one, 1),
    ("   buts entrés balle au pied, par match", lambda r: r["buts_pied"], one, 1),
    ("T. tirs", lambda r: r["tirs"], one, 1), ("T. tirs à 16 m ou moins", lambda r: r["tirs_pres"], one, 1),
    ("T. buts", lambda r: r["buts"], one, 1), ("T. buts par tir (%, D-83)", lambda r: r["buts"], lambda r: r["tirs"], 100),
    ("T. buts par tir, hors buts entrés balle au pied (%, D-83)", lambda r: r["buts"] - r["buts_pied"], lambda r: r["tirs"], 100),
    ("T. face-à-face", lambda r: sum(p["face"] for p in r["possessions"]), one, 1), ("T. face-à-face francs", frank, one, 1),
    *((f"T. issue des francs : {i} (%)", lambda r, i=i: frank(r, i), frank, 100) for i in (
        "tir : but", "tir : sans but", "passe", "ballon pris par le gardien", "ballon pris par un défenseur", "faute d'un défenseur", "autre")),
    ("H. passages d'un seul pas en face-à-face (hésitation, B3)", lambda r: sum(e[0] == 1 for e in r["etats"]), one, 1),
    ("H. les mêmes, part des passages (%)", lambda r: sum(e[0] == 1 for e in r["etats"]), lambda r: len(r["etats"]), 100),
    ("M. tacles du gardien", lambda r: sum(r["tacles_gardien"].values()), one, 1),
    ("M. ballons pris par le gardien entre deux touches", lambda r: r["prises_gardien"], one, 1),
)


def main(before, after) -> None:
    assert before.keys() == after.keys(), "graines différentes"
    seeds, n = sorted(before), len(before)
    print(f"{n} matchs appariés, graines {seeds[0]} à {seeds[-1]} ; moteurs {[sorted({tuple(r['moteur']) for r in x.values()}) for x in (before, after)]}")
    rng = random.Random(1)
    draws = [[rng.randrange(n) for _ in range(n)] for _ in range(DRAWS)]

    def ends(values):
        kept = sorted(v for v in values if not math.isnan(v))
        return kept[int(0.025 * len(kept))], kept[int(0.975 * len(kept)) - 1]

    def ratio(a, b, idx, scale):
        d = sum(b[i] for i in idx)
        return scale * sum(a[i] for i in idx) / d if d else math.nan
    print(f"{'':<74}{'avant':>8}{'après':>8}{'écart':>9}")
    for label, num, den, scale in LINES:
        table = [([num(x[s]) for s in seeds], [den(x[s]) for s in seeds]) for x in (before, after)]
        boots = [[ratio(a, b, idx, scale) for idx in draws] for a, b in table]
        u, v = (ratio(a, b, range(n), scale) for a, b in table)
        low, high = ends([y - x for x, y in zip(*boots)])
        print(f"{label:<74}{u:8.2f}{v:8.2f}{v - u:+9.2f} [{low:+.2f} ; {high:+.2f}]   après [{ends(boots[1])[0]:.2f} ; {ends(boots[1])[1]:.2f}]")
    dives = {s: after[s]["plongeons"] for s in seeds}
    total = sum(map(len, dives.values()))
    print(f"3. plongeons réels : {total} ({total / n:.2f} par match) ; attendus à l'ombre, premier de chaque possession, avant : "
          f"{sum(p['plongeon'] is not None for r in before.values() for p in r['ombre']) / n:.2f}")
    for issue in ("raté", "capté", "repoussé", "relâché"):
        a, b = [sum(d[1] == issue for d in dives[s]) for s in seeds], [len(dives[s]) for s in seeds]
        low, high = ends([ratio(a, b, idx, 100) for idx in draws])
        print(f"   {issue:<10}{ratio(a, b, range(n), 100):6.1f} % [{low:.1f} ; {high:.1f}]")


if __name__ == "__main__":
    main(load(sys.argv[1]), load(sys.argv[2]))
