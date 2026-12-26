"""`L164d`, lecture R1 (Fred) : d'où viennent les reprises (le presseur délogé redevient presseur du même porteur en 2 s ou
moins) ? Cause du départ et du retour, sur des fichiers déjà joués. ...python.exe l164d_reprises.py AVANT.pkl.gz APRES.pkl.gz"""
import gzip
import os
import pickle
import statistics
import sys
from collections import Counter

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]  # classes du moteur dans les fichiers relus

RETURN_S, CONTACT_M, AWAY_MPS = 2.0, 2.0, 1.0  # définitions de l164c2_sonde_relais.py


def cause(r: dict) -> str:
    """Première cause applicable, dans l'ordre de `summary` de la sonde des relais."""
    if r["repos"]:
        return "repos"
    if r["lecteur"]:
        return "lit la passe"
    if not r["candidat"]:
        return "plus candidat"
    if r["passe"]:
        return "passe en vol"
    return "au contact" if r["distance"] <= CONTACT_M and r["éloignement"] > AWAY_MPS else "autre, ballon tenu"


def pairs(match: dict) -> Counter:
    rows, out = match["relais"], Counter()
    for r in rows:
        back = next((s for s in rows if s["nouveau"] == r["délogé"] and s["porteur"] == r["porteur"]
                     and 0 < s["t"] - r["t"] <= RETURN_S), None)
        if back is not None:
            out["reprises"] += 1
            out["départ : " + cause(r)] += 1
            out["retour : " + cause(back)] += 1
            out["départ ou retour au contact"] += "au contact" in (cause(r), cause(back))
    return out


series = []
for path in sys.argv[1:3]:
    with gzip.open(path, "rb") as f:
        series.append({m["match"]: pairs(m) for m in pickle.load(f)})
games = sorted(set(series[0]) & set(series[1]))
rise = statistics.mean(series[1][g]["reprises"] - series[0][g]["reprises"] for g in games)
print(f"reprises en 2 s ou moins, par match ({len(games)} matchs), écart {rise:+.1f}")
for key in sorted({k for s in series for c in s.values() for k in c}):
    x, y = ([s[g][key] for g in games] for s in series)
    gaps = [b - a for a, b in zip(x, y)]
    half = 1.96 * statistics.stdev(gaps) / len(games) ** 0.5
    print(f"  {key:32s} {statistics.mean(x):5.1f} -> {statistics.mean(y):5.1f}  ({statistics.mean(gaps):+5.1f} ± {half:.1f}), "
          f"{100 * statistics.mean(gaps) / rise:+4.0f} % de l'écart")
