"""L177 (SCURVE-01-DIAG, DEC-150), points 1 et 5 : table des percentiles figée et table de faisabilité, sans match.

Base : joueurs chargés comme par le moteur (même chargement que `dist_01.py` : `load_all_clubs`, dédoublonnés,
attributs recalés). Population : tous les joueurs de champ ; gardiens seuls pour Reflexes, One on Ones, Handling.
Jamais de percentile par poste (DEC-150).

Percentile d'une note n : rang moyen, p(n) = P(X < n) + P(X = n) / 2 (distribution empirique ; une note entre deux
valeurs observées est interpolée linéairement). Extrémités fixées : p(1) = 0, p(99) = 1.

Faisabilité (réserves A1 et A2 de l'audit, lot 6) : note transformée
    T(n) = 1 + 98 * (σ(k (p(n) − c)) − σ(k (0 − c))) / (σ(k (1 − c)) − σ(k (0 − c))),
monotone, T(1) = 1, T(99) = 99. Droite actuelle : T(n) = n. Deux centres tabulés pour tous les attributs :
c = 0,5 et c = p(72,5). Garde du haut : T(95) − T(80) ≥ 0,95 × (95 − 80). Meilleure courbe admissible : le k
(grille de 0,05 à 60) qui maximise T(80) − T(65) sous la garde ; « gain » si T(80) − T(65) > 15.

Lancement : .venv\\Scripts\\python.exe .scratch\\v2-realisme\\mesures\\l177_percentiles.py
Sortie : .scratch/v2-realisme/mesures/L177-percentiles.json (figée, versionnée) et le tableau à l'écran.
"""
import bisect
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, "src")
from ligue1sim.clubs import load_all_clubs  # noqa: E402

CHAMP = ["Passing", "First Touch", "Tackling", "Aggression", "Decisions", "Anticipation", "Long Shots", "Dribbling",
         "Flair", "Finishing", "Work Rate", "Off the Ball", "Vision", "Teamwork", "Positioning", "Pace"]
GARDIEN = ["Reflexes", "One on Ones", "Handling"]
NOTES = (65, 72.5, 80, 95)
R_GARDE = 0.95
KS = [0.05 * i for i in range(1, 1201)]


def percentile_rank(sorted_vals, n):
    if n <= 1:
        return 0.0
    if n >= 99:
        return 1.0
    lo, hi = bisect.bisect_left(sorted_vals, n), bisect.bisect_right(sorted_vals, n)
    if hi > lo:  # note observée
        return (lo + (hi - lo) / 2) / len(sorted_vals)
    # note non observée : interpolation entre les valeurs voisines observées
    below = sorted_vals[lo - 1] if lo > 0 else 1.0
    above = sorted_vals[lo] if lo < len(sorted_vals) else 99.0
    pb, pa = percentile_rank(sorted_vals, below), percentile_rank(sorted_vals, above)
    return pb + (pa - pb) * (n - below) / (above - below)


def sig(x):
    return 1.0 / (1.0 + math.exp(-x))


def transform(p, k, c):
    lo, hi = sig(k * (0 - c)), sig(k * (1 - c))
    return 1 + 98 * (sig(k * (p - c)) - lo) / (hi - lo)


def best(p65, p80, p95, c):
    """Meilleure courbe admissible au centre c : (k, écart 65→80, écart 80→95) ou None si aucune ne passe la garde."""
    top = None
    for k in KS:
        g = transform(p80, k, c) - transform(p65, k, c)
        h = transform(p95, k, c) - transform(p80, k, c)
        if h >= R_GARDE * 15 and (top is None or g > top[1]):
            top = (k, g, h)
    return top


def main():
    clubs = load_all_clubs("data/joueurs.xlsx")
    vus, joueurs = set(), []
    for cl in clubs:
        for p in cl.players:
            cle = p.id if p.id is not None else (p.prenom, p.nom, p.club)
            if cle not in vus:
                vus.add(cle)
                joueurs.append(p)
    avec = [p for p in joueurs if p.attributes]
    pops = {"champ": [p for p in avec if p.poste != "GK"], "gardiens": [p for p in avec if p.poste == "GK"]}
    out = {"base": {k: len(v) for k, v in pops.items()}, "attributs": {}}
    print("| Attribut | n | p(65) | p(72,5) | p(80) | p(95) | droite 65→80 | percentile seul (k→0) 65→80 / 80→95 | "
          "c = 0,5 : k, 65→80, 80→95 | c = p(72,5) : k, 65→80, 80→95 | gain |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for a in CHAMP + GARDIEN:
        pop = pops["gardiens"] if a in GARDIEN else pops["champ"]
        vals = sorted(float(p.attributes[a]) for p in pop if p.attributes.get(a) is not None
                      and p.attributes.get(a) == p.attributes.get(a))
        pr = {n: percentile_rank(vals, n) for n in NOTES}
        lin = (98 * (pr[80] - pr[65]), 98 * (pr[95] - pr[80]))
        rows = {}
        for label, c in (("0,5", 0.5), ("p(72,5)", pr[72.5])):
            b = best(pr[65], pr[80], pr[95], c)
            rows[label] = None if b is None else {"c": c, "k": b[0], "ecart_65_80": b[1], "ecart_80_95": b[2]}
        gain = any(r is not None and r["ecart_65_80"] > 15 for r in rows.values())
        out["attributs"][a] = {"population": "gardiens" if a in GARDIEN else "champ", "n": len(vals),
                               "percentiles": {str(n): pr[n] for n in NOTES},
                               "percentile_seul": {"ecart_65_80": lin[0], "ecart_80_95": lin[1]},
                               "meilleure_courbe": rows, "gain_sur_la_droite": gain}

        def cell(r):
            return "aucune (garde)" if r is None else f"{r['k']:.2f}, {r['ecart_65_80']:.1f}, {r['ecart_80_95']:.1f}"
        print(f"| {a} | {len(vals)} | {pr[65]:.3f} | {pr[72.5]:.3f} | {pr[80]:.3f} | {pr[95]:.4f} | 15,0 | "
              f"{lin[0]:.1f} / {lin[1]:.1f} | {cell(rows['0,5'])} | {cell(rows['p(72,5)'])} | {'oui' if gain else 'non'} |")
    Path(".scratch/v2-realisme/mesures/L177-percentiles.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1), "utf-8")


if __name__ == "__main__":
    main()
