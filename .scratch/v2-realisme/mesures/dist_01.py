"""DIST-01 : distribution des 34 attributs branchés (mesure seule, aucun code moteur).

Lancement : .venv\\Scripts\\python.exe .scratch\\v2-realisme\\mesures\\dist_01.py
Base : joueurs chargés comme par le moteur (ligue1sim.clubs.load_all_clubs : attributs recalés sur la note,
players.weighted_attributes) ; colonne « brut » : valeurs du classeur avant recalage, pour comparaison.
"""
import json
import statistics as st
import sys
from pathlib import Path

sys.path.insert(0, "src")
import pandas as pd  # noqa: E402
from ligue1sim.clubs import load_all_clubs  # noqa: E402

PHYSIQUE = ["Pace", "Acceleration", "Agility", "Balance", "Strength", "Jumping Reach", "Stamina"]
MENTAL = ["Work Rate", "Off the Ball", "Teamwork", "Decisions", "Vision", "Anticipation", "Positioning", "Flair",
          "Composure", "Aggression"]
TECHNIQUE = ["First Touch", "Passing", "Technique", "Dribbling", "Crossing", "Finishing", "Long Shots", "Tackling",
             "Marking"]
GARDIEN = ["Reflexes", "One on Ones", "Handling", "Kicking", "Throwing", "Rushing Out (Tendency)", "Eccentricity"]
FAMILLES = [("Physique", PHYSIQUE), ("Mental", MENTAL), ("Technique", TECHNIQUE), ("Gardien", GARDIEN)]
SEUIL = 5.0


def pct(sorted_vals, p):
    """Percentile par interpolation linéaire (méthode « inclusive », comme numpy par défaut)."""
    k = (len(sorted_vals) - 1) * p / 100
    lo, hi = int(k), min(int(k) + 1, len(sorted_vals) - 1)
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (k - lo)


def stats(vals):
    s = sorted(vals)
    return {"n": len(s), "moyenne": st.fmean(s), "ecart_type": st.pstdev(s), "mediane": st.median(s),
            **{f"p{p}": pct(s, p) for p in (10, 25, 50, 75, 90)},
            "part_sous_40": sum(v < 40 for v in s) / len(s), "part_sur_80": sum(v > 80 for v in s) / len(s),
            "min": s[0], "max": s[-1]}


clubs = load_all_clubs("data/joueurs.xlsx")
vus, joueurs = set(), []
for c in clubs:
    for p in c.players:
        cle = p.id if p.id is not None else (p.prenom, p.nom, p.club)
        if cle not in vus:
            vus.add(cle)
            joueurs.append(p)
avec = [p for p in joueurs if p.attributes]
gk = [p for p in avec if p.poste == "GK"]
champ = [p for p in avec if p.poste != "GK"]

brut = pd.read_excel("data/joueurs.xlsx", sheet_name="Infos principales")
brut_gk = brut[brut["Poste"].astype(str).str.split("/").str[0].str.strip() == "GK"]
brut_champ = brut[brut["Poste"].astype(str).str.split("/").str[0].str.strip() != "GK"]

res = {"base": {"joueurs_charges": len(joueurs), "avec_attributs": len(avec), "champ": len(champ), "gardiens": len(gk),
                "postes_gk": sorted({p.poste for p in gk})}, "attributs": {}}
for fam, noms in FAMILLES:
    pop = gk if fam == "Gardien" else champ
    for a in noms:
        vals = [p.attributes[a] for p in pop if p.attributes.get(a) is not None and not pd.isna(p.attributes.get(a))]
        r = stats(vals)
        r["famille"] = fam
        r["manquants"] = len(pop) - len(vals)
        col = (brut_gk if fam == "Gardien" else brut_champ)[a].dropna()
        r["moyenne_brute"] = float(col.mean()) if len(col) else None
        res["attributs"][a] = r
tailles = [p.taille_fm for p in joueurs if p.taille_fm is not None]
rt = stats(tailles)
rt["famille"] = "Autre"
rt["manquants"] = len(joueurs) - len(tailles)
res["attributs"]["Taille (cm)"] = rt

moys = [v["moyenne"] for k, v in res["attributs"].items() if k != "Taille (cm)"]
ref, sd_inter = st.fmean(moys), st.pstdev(moys)
res["reference"] = {"moyenne_des_moyennes": ref, "ecart_type_inter_attributs": sd_inter,
                    "verdict_global": "hétérogène" if sd_inter > SEUIL else "homogène"}
for k, v in res["attributs"].items():
    if k == "Taille (cm)":
        v["ecart_ref"], v["verdict"] = None, "hors comparaison (cm)"
    else:
        v["ecart_ref"] = v["moyenne"] - ref
        v["verdict"] = "hétérogène" if abs(v["ecart_ref"]) > SEUIL else "homogène"
Path(".scratch/v2-realisme/mesures/dist-01.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), "utf-8")
print(json.dumps(res["base"], ensure_ascii=False), json.dumps(res["reference"], ensure_ascii=False))
for k, v in res["attributs"].items():
    print(f"{v['famille'][:4]} {k:24s} n={v['n']:5d} m={v['moyenne']:5.1f} brut={v.get('moyenne_brute') or 0:5.1f} "
          f"sd={v['ecart_type']:4.1f} p10={v['p10']:5.1f} p25={v['p25']:5.1f} p50={v['p50']:5.1f} p75={v['p75']:5.1f} "
          f"p90={v['p90']:5.1f} <40={v['part_sous_40']:5.1%} >80={v['part_sur_80']:5.1%} manq={v['manquants']} "
          f"ec={v['ecart_ref'] if v['ecart_ref'] is None else round(v['ecart_ref'],1)} {v['verdict']}")
