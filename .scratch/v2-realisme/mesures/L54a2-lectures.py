"""Rejeu de la porte 2 (`v2-realisme/L54a`, 24/12/2026), lectures d'information du contrat, aucune série : empreintes des
sondes du même moteur, duels aériens et tirs contre le `L191` (réserve A2 du `L55c`), hors-jeu et tirs après une perte
contre la porte 1 sur 200 graines, puissance par ligne. Usage (racine) : .venv\\Scripts\\python.exe -m ... ou par chemin."""
import json, os, re, sys
sys.path.insert(0, os.getcwd())
from scripts.porte import p_value, paired, values
M = ".scratch/v2-realisme/mesures/"
load = lambda f: json.load(open(M + f, encoding="utf-8"))  # noqa: E731


def prints(f):
    return {m["match"]: m["empreinte"] for m in load(f)["matchs"]}


trace = load("L195-trace-100.json")
ref = {m["match"]: m["empreinte"] for m in trace["matchs"]}
for f in ("L54a2-cand-bloc-100.json", "L54a2-cand-ligne-100.json", "L54a2-cand-alignement-100.json") + tuple(sys.argv[1:]):
    d = load(f)
    got = {m["match"]: m["empreinte"] for m in (d["matchs"] if isinstance(d, dict) else d)}
    print(f"{f} contre L195-trace-100.json : {sum(ref.get(k) == v for k, v in got.items())} sur {len(got)}")


def read(title, pairs, keys):
    print("\n" + title)
    docs = [(load(a), load(b)) for a, b in pairs]
    for k in keys:
        a, b = {}, {}
        for x, y in docs:
            a.update(values(x, k)); b.update(values(y, k))
        r, c, s = paired(a, b)
        lo, hi = s["ic95"]
        print(f"  {k} : {r:.4g} -> {c:.4g} ; {s['moyenne']:+.3g} [{lo:+.3g} ; {hi:+.3g}] ({s['moyenne'] / r:+.1%}) ; p = {p_value(s):.3g} ; n = {s['n']}")


aerial = ["duels aériens par match"]
read("contre le L191, graines 0 à 99", [("L191-apres-100.json", "L195-banc-100.json")],
     ["tirs par équipe", "buts par match", "face-à-face : tirs par match", *aerial])
read("contre la porte 1, graines 0 à 199", [("L142-cand-banc-100.json", "L195-banc-100.json"),
                                            ("L142-cand-banc-g100-199.json", "L195-banc-g100-199.json")],
     ["hors-jeu par match", "tirs de l'adversaire dans les 15 s d'une perte, par match", "tirs par équipe",
      "buts par match", "gardien : face-à-face par match"])
print("\nplus petit écart vu huit fois sur dix (test seul à 95 %, Holm non compté), en % de la référence")
rows = open(M + "L54a2-porte-2.log", encoding="utf-8").read().splitlines()
for t, row in zip(rows, rows[1:]):
    f = re.match(r"  référence ([\d.e+]+) ; candidat \S+ ; écart \S+ ± ([\d.e+]+)", row)
    if f and "(info" not in t:
        r, h = map(float, f.groups())
        print(f"  {t[:80]} : {100 * h * 2.80 / 1.96 / r:.1f} %")
