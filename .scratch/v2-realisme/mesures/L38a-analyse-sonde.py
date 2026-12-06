r"""Analyse de la sonde du lot L38a (hors moteur). 1. Zone du receveur : demi-largeur W = 1 + c x (trajet en s) ; pour
chaque c, passes « dans la zone » (écart tiré en travers et en longueur sous W) et hors zone, part gardée par l'équipe
(receveur, partenaire, ballon mort pour elle) de chaque groupe ; c retenu : celui qui sépare le mieux (erreur quadratique
minimale du modèle à deux groupes). 2. Niveau des écarts : facteur k des écarts-types tel que la part dans la zone
(analytique, W ajusté) égale en moyenne la précision de l'ancien modèle, en tout et par tranche de note.

Utilisation : `.venv\Scripts\python.exe .scratch\v2-realisme\mesures\L38a-analyse-sonde.py sonde.json`."""
import json
import math
import sys

rows = [r for r in json.load(open(sys.argv[1], encoding="utf-8")) if r["out"] is not None]
kept = lambda r: r["out"] in ("receveur", "partenaire", "mort, à nous")
print(f"{len(rows)} passes résolues ; gardées {sum(map(kept, rows)) / len(rows):.3f} ; "
      f"précision ancien modèle {sum(r['old'] for r in rows) / len(rows):.3f} ; nouvelle (analytique, code) "
      f"{sum(r['new'] for r in rows) / len(rows):.3f}")
for name, sel in (("au sol", lambda r: not r["lofted"]), ("en l'air", lambda r: r["lofted"])):
    sub = [r for r in rows if sel(r)]
    print(f"  {name} : {len(sub)} passes, gardées {sum(map(kept, sub)) / max(1, len(sub)):.3f}, "
          f"ancien {sum(r['old'] for r in sub) / max(1, len(sub)):.3f}, nouveau {sum(r['new'] for r in sub) / max(1, len(sub)):.3f}")


def inside(r, c):
    w = 1.0 + c * r["t"]
    return abs(r["lat"]) < w and abs(r["lon"]) < w


print("\n1. zone du receveur (sol, hors talonnade) : c, part dans la zone, gardées dans / hors zone, erreur")
ground = [r for r in rows if not r["lofted"] and not r["backheel"]]
best = None
for c in [x / 10 for x in range(0, 41, 2)]:
    a = [kept(r) for r in ground if inside(r, c)]
    b = [kept(r) for r in ground if not inside(r, c)]
    pa, pb = sum(a) / max(1, len(a)), sum(b) / max(1, len(b))
    err = sum((x - pa) ** 2 for x in a) + sum((x - pb) ** 2 for x in b)
    print(f"  c = {c:.1f} : dans {len(a) / len(ground):.3f}, gardées {pa:.3f} / {pb:.3f}, erreur {err:.1f}")
    if best is None or err < best[0]:
        best = (err, c)
c = best[1]
print(f"  c retenu : {c}")
print("  part gardée selon l'écart (max travers / longueur, en m) et le trajet :")
for lo, hi in ((0, 0.5), (0.5, 1), (1, 1.5), (1.5, 2), (2, 3), (3, 4), (4, 6), (6, 99)):
    line = []
    for tlo, thi in ((0, 0.6), (0.6, 1.2), (1.2, 99)):
        sub = [kept(r) for r in ground if lo <= max(abs(r["lat"]), abs(r["lon"])) < hi and tlo <= r["t"] < thi]
        line.append(f"trajet [{tlo};{thi}[ : {sum(sub) / max(1, len(sub)):.2f} (n={len(sub)})")
    print(f"  écart [{lo};{hi}[ m : " + " | ".join(line))


def analytic(r, k, c):
    w = (1.0 + c * r["t"]) / max(1e-6, r["d"])
    return math.erf(w / (math.sqrt(2) * k * r["sd"])) * math.erf(w / (math.sqrt(2) * k * r["sl"]))


print("\n2. niveau des écarts (k multiplie les deux écarts-types)")
for name, sel in (("tout", lambda r: True), ("au sol", lambda r: not r["lofted"]), ("en l'air", lambda r: r["lofted"])):
    sub = [r for r in rows if sel(r)]
    target = sum(r["old"] for r in sub) / len(sub)
    lo, hi = 0.05, 20.0
    for _ in range(60):
        k = math.sqrt(lo * hi)
        if sum(analytic(r, k, c) for r in sub) / len(sub) > target:
            lo = k
        else:
            hi = k
    print(f"  {name} : précision ancienne {target:.3f}, k = {k:.2f}")
k_all = None
sub = [r for r in rows if not r["lofted"]]
target = sum(r["old"] for r in sub) / len(sub)
lo, hi = 0.05, 20.0
for _ in range(60):
    k_all = math.sqrt(lo * hi)
    if sum(analytic(r, k_all, c) for r in sub) / len(sub) > target:
        lo = k_all
    else:
        hi = k_all
print(f"\n  par tranche de note (sol, k = {k_all:.2f}) : ancien / nouveau / gardées")
for lo_n, hi_n in ((0, 40), (40, 55), (55, 65), (65, 75), (75, 100)):
    s = [r for r in sub if lo_n <= r["note"] < hi_n]
    if s:
        print(f"  note [{lo_n};{hi_n}[ : {sum(r['old'] for r in s) / len(s):.3f} / "
              f"{sum(analytic(r, k_all, c) for r in s) / len(s):.3f} / {sum(map(kept, s)) / len(s):.3f} (n={len(s)})")
print("  par distance (sol) : ancien / nouveau / gardées")
for lo_d, hi_d in ((0, 10), (10, 20), (20, 30), (30, 45), (45, 200)):
    s = [r for r in sub if lo_d <= r["d"] < hi_d]
    if s:
        print(f"  distance [{lo_d};{hi_d}[ m : {sum(r['old'] for r in s) / len(s):.3f} / "
              f"{sum(analytic(r, k_all, c) for r in s) / len(s):.3f} / {sum(map(kept, s)) / len(s):.3f} (n={len(s)})")
print("  receveur marqué (sol) : ancien / nouveau / gardées")
for flag in (False, True):
    s = [r for r in sub if r["marked"] == flag]
    if s:
        print(f"  marqué {flag} : {sum(r['old'] for r in s) / len(s):.3f} / {sum(analytic(r, k_all, c) for r in s) / len(s):.3f}"
              f" / {sum(map(kept, s)) / len(s):.3f} (n={len(s)})")
