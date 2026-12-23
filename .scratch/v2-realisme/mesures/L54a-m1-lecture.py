r"""Essai M1 de la porte 2 (`v2-realisme/L54a`) : seuils à la fiche, écrits avant. Graines 100 à 135, PC.
Usage (racine) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L54a-m1-lecture.py"""
import json, os, sys
from collections import Counter
sys.path.insert(0, os.getcwd())
from scripts.porte import PORTES, paired, values
M = '.scratch/v2-realisme/mesures/'
load = lambda n: json.load(open(M + n, encoding='utf-8'))  # noqa: E731
for line in PORTES["2"]:
    if line.info or not line.nom.startswith(("2.", "6.")):
        continue
    kind = "trace" if line.cand.startswith("trace") else "suivi"
    docs = {"ref": load(f"L54a-ref-{kind}-g100-199.json"), "cand": load(f"L54a-cand-{kind}-g100-199.json"),
            "m1": load(f"L54a-m1-{kind}-g100-135.json")}
    v = {k: values(d, line.extract) for k, d in docs.items()}
    keep = set(v["m1"]) & set(v["ref"]) & set(v["cand"])
    v = {k: {i: x for i, x in d.items() if i in keep} for k, d in v.items()}
    print(f"{line.nom} ; {len(keep)} matchs")
    for a, b in (("ref", "cand"), ("ref", "m1"), ("cand", "m1")):
        r, c, s = paired(v[a], v[b])
        print(f"  {a} {r:.4g} -> {b} {c:.4g} ; {s['moyenne'] / r:+.1%} [{s['ic95'][0] / r:+.1%} ; {s['ic95'][1] / r:+.1%}]")
    if line.nom.startswith("2."):
        m1 = sum(v["m1"].values()) / len(keep)
        print("  VERDICT M1 :", "défaut confirmé" if m1 <= 2.68 else "va-et-vient ancien" if m1 >= 2.95 else "causes mêlées")
        for k, d in docs.items():
            c = Counter()
            for m in d["matchs"]:
                if m["match"] in range(100, 136):
                    c.update(m["A1 suivi reprise après"])
            print("  suivis repris après, par match,", k, {x: round(n / 36, 1) for x, n in c.items()})
