r"""Lecture des critères du ticket v2-realisme/L53c (contrat pré-enregistré, DEC-069), hors moteur, relevés seulement,
PC, appariés par graine.
- sonde `L53c-entree.py`, 200 matchs (graines 0 à 199) : avant `L53c-avant-200.json` (moteur `fec89be`), après
  `L53c-apres-200.json` : C1 (passes vers l'avant qui montent d'au moins 1 m, borne haute de l'IC de la part après
  < 5 %), C2 (passes en retrait, IC de la différence relative dans ± 5 %), C3 (cas « poursuite », IC du rapport sous
  0,5), C4 (retournements, borne haute de l'IC ≤ + 5 %), C6 (hors-jeu, IC au-dessus de - 10 %), C8 (sauts de
  perception hors vol des passes vers l'avant, IC au-dessus de - 5 %) ;
- traces de 100 matchs (`scripts/porte.py`, table « 0 ») : avant `L53b-apres-trace-100.json`, après
  `L53c-apres-trace-100.json` : C5 (ligne 2 de la porte A, borne haute de l'IC ≤ + 5 % et pas de hausse Holm).
C7 (face-à-face) et les témoins se lisent dans `L53c-comparaison.log` (`bench_series --comparer`).
IC 95 % par rééchantillonnage apparié des matchs (2 000 tirages, graine 0) ; un IC qui chevauche son seuil : MANQUÉ.
Usage (racine) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L53c-lecture.py [--sans-traces]"""
import json
import os
import random
import sys

sys.path.insert(0, os.getcwd())
from scripts.porte import PORTES, p_value, paired, values  # noqa: E402

M = '.scratch/v2-realisme/mesures/'
EDGE, RISE = 3.0, 1.0


def load(f):
    return json.load(open(M + f, encoding='utf-8'))


def kind(f):
    return "avant" if f[0] >= EDGE else "retrait" if f[0] <= -EDGE else "latérale"


def counts(m, k):
    v = [f for f in m['vols'] if kind(f) == k]
    return sum(1 for f in v if f[1] >= RISE), len(v)


def bonds(m):
    n = sum(m.get('sauts hors vol', {}).values())
    return n + sum(sum(f[6].values()) for f in m['vols'] if len(f) > 6 and kind(f) != "avant")


def boot(gs, stat, n=2000):
    rng = random.Random(0)
    vals = sorted(stat([gs[rng.randrange(len(gs))] for _ in gs]) for _ in range(n))
    return stat(gs), vals[int(0.025 * n)], vals[int(0.975 * n)]


def main(argv):
    before = {m['match']: m for m in load('L53c-avant-200.json')}
    after = {m['match']: m for m in load('L53c-apres-200.json')}
    gs = sorted(set(before) & set(after))
    print(f"{len(gs)} matchs appariés ; empreintes avant {[before[g]['empreinte'][:12] for g in gs[:3]]}")
    verdicts = {}

    def share(ms, k):
        up = sum(counts(m, k)[0] for m in ms)
        return up / max(1, sum(counts(m, k)[1] for m in ms))

    def rel(f):  # différence relative appariée : (somme après - somme avant) / somme avant
        return lambda sel: (sum(f(after[g]) for g in sel) - sum(f(before[g]) for g in sel)) / max(
            1e-9, sum(f(before[g]) for g in sel))

    # C1
    b = share([before[g] for g in gs], "avant")
    v, lo, hi = boot(gs, lambda sel: share([after[g] for g in sel], "avant"))
    verdicts["C1"] = hi < 0.05
    print(f"C1 passes vers l'avant qui montent ≥ 1 m : {b:.2%} -> {v:.2%} [{lo:.2%} ; {hi:.2%}] ; seuil borne haute "
          f"< 5 % : {'TENU' if verdicts['C1'] else 'MANQUÉ'}")
    # C2
    stat = lambda sel: share([after[g] for g in sel], "retrait") / share([before[g] for g in sel], "retrait") - 1  # noqa: E731
    v, lo, hi = boot(gs, stat)
    verdicts["C2"] = lo >= -0.05 and hi <= 0.05
    print(f"C2 passes en retrait qui montent ≥ 1 m : {share([before[g] for g in gs], 'retrait'):.2%} -> "
          f"{share([after[g] for g in gs], 'retrait'):.2%} ; écart relatif {v:+.1%} [{lo:+.1%} ; {hi:+.1%}] ; "
          f"dans ± 5 % : {'TENU' if verdicts['C2'] else 'MANQUÉ'}")
    # C3
    p = lambda m: m['q2'].get('(3) poursuite', 0)  # noqa: E731
    v, lo, hi = boot(gs, lambda sel: sum(p(after[g]) for g in sel) / max(1, sum(p(before[g]) for g in sel)))
    verdicts["C3"] = hi < 0.5
    print(f"C3 cas « poursuite » : {sum(p(before[g]) for g in gs)} -> {sum(p(after[g]) for g in gs)} ; rapport {v:.2f} "
          f"[{lo:.2f} ; {hi:.2f}] ; sous 0,5 : {'TENU' if verdicts['C3'] else 'MANQUÉ'}")
    # C4
    rate = lambda m: 60 * m['retournements'] / m['temps dernière ligne (s)']  # noqa: E731
    stat = lambda sel: sum(rate(after[g]) for g in sel) / sum(rate(before[g]) for g in sel) - 1  # noqa: E731
    v, lo, hi = boot(gs, stat)
    verdicts["C4"] = hi <= 0.05
    print(f"C4 retournements de la dernière ligne (par joueur et par minute) : "
          f"{sum(rate(before[g]) for g in gs) / len(gs):.4g} -> {sum(rate(after[g]) for g in gs) / len(gs):.4g} ; "
          f"{v:+.1%} [{lo:+.1%} ; {hi:+.1%}] ; borne haute ≤ + 5 % : {'TENU' if verdicts['C4'] else 'MANQUÉ'}")
    # C6
    v, lo, hi = boot(gs, rel(lambda m: m['hors-jeu']))
    verdicts["C6"] = lo > -0.10
    print(f"C6 hors-jeu par match : {sum(before[g]['hors-jeu'] for g in gs) / len(gs):.3g} -> "
          f"{sum(after[g]['hors-jeu'] for g in gs) / len(gs):.3g} ; {v:+.1%} [{lo:+.1%} ; {hi:+.1%}] ; "
          f"au-dessus de - 10 % : {'TENU' if verdicts['C6'] else 'MANQUÉ'}")
    # C8
    v, lo, hi = boot(gs, rel(bonds))
    verdicts["C8"] = lo > -0.05
    print(f"C8 sauts de perception hors vol des passes vers l'avant, par match : "
          f"{sum(bonds(before[g]) for g in gs) / len(gs):.1f} -> {sum(bonds(after[g]) for g in gs) / len(gs):.1f} ; "
          f"{v:+.1%} [{lo:+.1%} ; {hi:+.1%}] ; au-dessus de - 5 % : {'TENU' if verdicts['C8'] else 'MANQUÉ'}")
    # témoins de la sonde
    for key in ("buts", "tirs"):
        print(f"témoin {key} par match (sonde) : {sum(before[g][key] for g in gs) / len(gs):.3g} -> "
              f"{sum(after[g][key] for g in gs) / len(gs):.3g}")
    # C5
    if "--sans-traces" not in argv:
        tr, tc = load('L53b-apres-trace-100.json'), load('L53c-apres-trace-100.json')
        rows = []
        for line in PORTES["0"]:
            if line.ref != "trace-ref":
                continue
            r, c, s = paired(values(tr, line.extract), values(tc, line.extract))
            rows.append((line.nom, r, c, s, p_value(s)))
        order = sorted(range(len(rows)), key=lambda i: rows[i][4])
        holm = {}
        for rank, i in enumerate(order):
            holm[i] = rows[i][4] * (len(rows) - rank) < 0.05 and all(holm.get(j, True) for j in order[:rank])
        for i, (nom, r, c, s, pv) in enumerate(rows):
            lo, hi = s['ic95']
            tag = ""
            if nom.startswith("2."):
                verdicts["C5"] = hi / r <= 0.05 and not (lo > 0 and holm[i])
                tag = " ; C5 : " + ("TENU" if verdicts["C5"] else "MANQUÉ")
            print(f"{nom}\n  {r:.4g} -> {c:.4g} ; écart {s['moyenne']:+.4g} [{lo:+.4g} ; {hi:+.4g}] "
                  f"({s['moyenne'] / r:+.1%}, borne haute {hi / r:+.1%}) ; p = {pv:.3g} ; "
                  f"Holm {'oui' if holm[i] else 'non'} ; n = {s['n']}{tag}")
    print("verdicts : " + " ; ".join(f"{k} {'TENU' if v else 'MANQUÉ'}" for k, v in sorted(verdicts.items())))


if __name__ == "__main__":
    main(sys.argv[1:])
