"""L119d : règle des figés du L119d rejouée sur les relevés du L119c (hors moteur), par match et par poste, appariée.
Usage : .venv\\Scripts\\python.exe .scratch\\v2-realisme\\mesures\\L119d-rejeu.py apres.json base.json"""
import json, math, statistics, sys
from collections import Counter
sys.path.insert(0, ".")
from scripts.sonde_figes import counted_now, mechanism
from scripts.bench_series import p_value, summary

def load(path):
    with open(path, encoding="utf-8") as f:
        return {m["match"]: m["épisodes"] for m in json.load(f)["matchs"]}

a, b = load(sys.argv[1]), load(sys.argv[2])
common = sorted(set(a) & set(b))
ca = {i: sum(counted_now(e) for e in a[i]) for i in common}
cb = {i: sum(counted_now(e) for e in b[i]) for i in common}
diffs = [ca[i] - cb[i] for i in common]
s = summary(diffs)
mb, ma = statistics.fmean(cb.values()), statistics.fmean(ca.values())
print(f"figés (définition L119d) par match : base {mb:.2f}, après {ma:.2f}, écart {s['moyenne']:+.2f} "
      f"± {(s['ic95'][1] - s['ic95'][0]) / 2:.2f} ({ma / mb - 1:+.0%}), p = {p_value(s):.2g} (n = {len(common)})")
nd = lambda eps: sum(mechanism(e)[0] != "démarrage après départ de la place" for e in eps)
print(f"contrôle, vrais figés du L119c (hors démarrage) : base {statistics.fmean(nd(b[i]) for i in common):.2f}, "
      f"après {statistics.fmean(nd(a[i]) for i in common):.2f}")
for name, eps in (("base", b), ("après", a)):
    post = Counter(e["poste"] for i in common for e in eps[i] if counted_now(e))
    print(f"par poste, {name} (par match) : " + ", ".join(f"{k} {v / len(common):.2f}" for k, v in post.most_common()))
