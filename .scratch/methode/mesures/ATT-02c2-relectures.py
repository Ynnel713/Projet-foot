"""Relectures sans vote de l'ATT-02c2, écrites après la lecture : buts par match et mesures qui bougent hors de celle qui vote.
Usage, depuis la racine : python .scratch/methode/mesures/ATT-02c2-relectures.py serie1.json ... (série et extension mêlées)"""
import random
import statistics as st
import sys

sys.path.insert(0, ".")
from scripts import sonde_choix as c  # noqa: E402

rows, rng = c.load(sys.argv[1:]), random.Random(1)
print(f"{len(rows)} matchs. Écrit après la lecture : aucun verdict, aucune correction pour le nombre de lectures.")
print("\nBUTS à 85 moins à 60, par match (rééchantillonnage par graine)")
for a in c.MEASURES:
    for name, keep in (("série", lambda g: g < 11000), ("extension", lambda g: g >= 11000)):
        seeds = {}
        for r in rows:
            if r["attribut"] == a and keep(r["graine"]):
                s = r["score"] if r["haute"] == "home" else r["score"][::-1]
                seeds.setdefault(r["graine"], []).append(s[0] - s[1])
        if seeds:
            u = [st.fmean(v) for v in seeds.values()]
            b = sorted(st.fmean(rng.choices(u, k=len(u))) for _ in range(4000))
            print(f"  {a:12} {name:9} {len(u):3} graines : {st.fmean(u):+.2f} [{b[100]:+.2f} ; {b[3899]:+.2f}]")
print("\nAUTRES MESURES dont l'intervalle exclut 0, série")
for a in ("Vision", "Decisions", "Pace"):
    mine = [r for r in rows if r["attribut"] == a and r["graine"] < 11000]
    print(a)
    for k in c.METRICS:
        g = c.compare(mine, k)
        if g["ic"][0] * g["ic"][1] > 0:
            print(c._line(k, g))
