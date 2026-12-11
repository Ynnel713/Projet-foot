"""L119c : figés hors « démarrage après départ de la place », appariés par match (hors moteur).
Usage : .venv\\Scripts\\python.exe .scratch\\v2-realisme\\mesures\\L119c-vrais-figes.py apres.json base.json"""
import json, math, statistics, sys
sys.path.insert(0, ".")
from scripts.sonde_figes import mechanism
from scripts.bench_series import p_value, summary

def counts(path):
    with open(path, encoding="utf-8") as f:
        return {m["match"]: sum(mechanism(e)[0] != "démarrage après départ de la place" for e in m["épisodes"])
                for m in json.load(f)["matchs"]}

a, b = counts(sys.argv[1]), counts(sys.argv[2])
common = sorted(set(a) & set(b))
diffs = [a[i] - b[i] for i in common]
mean, sd = statistics.fmean(diffs), statistics.stdev(diffs)
half = 1.96 * sd / math.sqrt(len(diffs))
print(f"vrais figés (hors démarrage) par match : base {statistics.fmean(b[i] for i in common):.2f}, "
      f"après {statistics.fmean(a[i] for i in common):.2f}, écart {mean:+.2f} ± {half:.2f} (n = {len(common)})")
print(f"p (apparié, approximation normale) : {p_value(summary(diffs)):.2g}")
