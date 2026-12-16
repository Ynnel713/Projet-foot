r"""Lecture de Q1 et Q3 du ticket v2-realisme/L51a (contrat DEC-060), sur les relevés de `L51a-termes.py`.

Q1 (dette n° 21) : changements de sens de la place en rôle replacement sans ballon (populations D + C), échelle 0,5 s et
0,1 s, par minute de rôle, appariés par graine, `b0d3924` contre `df572f6` ; part de l'écart portée par chaque terme
responsable (`L135` : terme qui perd le plus d'avancée au changement de sens) ; IC à 95 % par bootstrap sur les matchs
(2 000 tirages, graine 51). Un terme est une cause s'il porte au moins 25 % de l'écart et que l'IC de sa contribution
(écart du taux qui lui est attribué) exclut 0.
Q3 (`10b3`) : sauts de la cible des DC (population C) à 0,1 s, sur `df572f6` : tailles, part des sauts de plus de 2 m,
terme de plus grande contribution.
Usage (racine) : python L51a-q1-lecture.py avant.json apres.json"""
import json
import random
import sys
from collections import Counter

POPS, KIND = ("D", "C"), "changement de sens"
a_path, b_path = sys.argv[1], sys.argv[2]
load = lambda p: {m["match"]: m for m in json.load(open(p, encoding="utf-8"))["matchs"]}  # noqa: E731
A, B = load(a_path), load(b_path)
seeds = sorted(set(A) & set(B))


def rates(m, scale):
    minutes = sum(v for k, v in m["temps"].items() if k.split("|")[0] in POPS) / 60.0
    by = Counter()
    for k, v in m["événements"].items():
        pop, sc, kind, _state, term = k.split("|")
        if pop in POPS and sc == scale and kind == KIND:
            by[term] += v
    return {t: v / minutes for t, v in by.items()}, sum(by.values()) / minutes


rng = random.Random(51)
for scale in ("0,5 s", "0,1 s"):
    ra = {g: rates(A[g], scale) for g in seeds}
    rb = {g: rates(B[g], scale) for g in seeds}
    terms = sorted({t for g in seeds for t in list(ra[g][0]) + list(rb[g][0])})

    def stats(sample):
        tot = sum(rb[g][1] - ra[g][1] for g in sample) / len(sample)
        per = {t: sum(rb[g][0].get(t, 0) - ra[g][0].get(t, 0) for g in sample) / len(sample) for t in terms}
        return tot, per
    tot, per = stats(seeds)
    boots = [stats([seeds[rng.randrange(len(seeds))] for _ in seeds]) for _ in range(2000)]
    ta = sum(ra[g][1] for g in seeds) / len(seeds)
    tb = sum(rb[g][1] for g in seeds) / len(seeds)
    bt = sorted(b[0] for b in boots)
    print(f"Q1, échelle {scale} : changements de sens de la place (D + C) {ta:.2f} -> {tb:.2f} par minute de rôle ; "
          f"écart {tot:+.3f} [{bt[49]:+.3f} ; {bt[1949]:+.3f}] ({tot / ta:+.1%}) ; n = {len(seeds)}")
    causes = 0.0
    for t in sorted(terms, key=lambda t: -abs(per[t])):
        bs = sorted(b[1][t] for b in boots)
        share = per[t] / tot if tot else float("nan")
        cause = share >= 0.25 and (bs[49] > 0 or bs[1949] < 0) and per[t] * tot > 0
        causes += share if cause else 0.0
        print(f"   {t:24s} {per[t]:+.3f} [{bs[49]:+.3f} ; {bs[1949]:+.3f}] ; part de l'écart {share:+.0%}"
              f"{'  <- cause (>= 25 %, IC hors 0)' if cause else ''}")
    print(f"   causes retenues : {causes:.0%} de l'écart (critère d'arrêt : moins de 50 % -> retour au propriétaire)")

print("\nQ3 (DC, population C, df572f6) : sauts de la cible à 0,1 s (>= 0,6 m en un pas), par minute de rôle")
mins = sum(v for m in B.values() for k, v in m["temps"].items() if k.split("|")[0] == "C") / 60.0
size, top, by_size = Counter(), Counter(), Counter()
for m in B.values():
    for k, v in m["tailles des sauts"].items():
        pop, s, t = k.split("|")
        if pop == "C":
            size[s] += v
            top[t] += v
            if s in ("2-4 m", "4 m et plus"):
                by_size[t] += v
n = sum(size.values())
print(f"   minutes de rôle DC par match : {mins / len(B):.0f} ; sauts : {n / mins:.2f} par minute de rôle")
for s in ("0,6-1 m", "1-2 m", "2-4 m", "4 m et plus"):
    print(f"   {s:12s} {size[s] / mins:.3f} par minute ({size[s] / n:.1%})")
big = by_size.total() if hasattr(by_size, 'total') else sum(by_size.values())
print("   terme de plus grande contribution, tous sauts : " + " ; ".join(f"{t} {v / n:.0%}" for t, v in top.most_common()))
print(f"   sauts de plus de 2 m : {big / mins:.3f} par minute ({big / n:.1%}) ; terme : "
      + " ; ".join(f"{t} {v / big:.0%}" for t, v in by_size.most_common()))
