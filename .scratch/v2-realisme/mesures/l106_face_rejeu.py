"""Validation du rejeu des face-à-face de la porte 3 (`L106`, règle au `L106-plan-series.md`) : mêmes matchs, seuls les champs corrigés changent.

  python l106_face_rejeu.py AVANT-face.json APRES-face.json AVANT-empreintes.json APRES-empreintes.json"""
import json
import sys

FIXED = ("gestes_gardien", "gestes_defenseur", "gestes_reussis", "plongeon_rate")


def load(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def compare(before: list[dict], after: list[dict]) -> dict:
    assert [m["graine"] for m in before] == [m["graine"] for m in after], "graines différentes"
    out = {"matchs": len(after), "identiques hors champs corrigés": 0, "valeurs au-dessus": 0, "changées sans raison": 0, "geste contre le gardien": 0}
    totals = {k: [0, 0] for k in FIXED[1:]}
    for a, b in zip(before, after):
        out["identiques hors champs corrigés"] += (
            all(a[k] == b[k] for k in a if k != "possessions") and set(b) - set(a) == {"sorties"}
            and [{k: v for k, v in p.items() if k not in FIXED} for p in a["possessions"]]
            == [{k: v for k, v in p.items() if k not in FIXED} for p in b["possessions"]])
        for p, q in zip(a["possessions"], b["possessions"], strict=True):
            out["valeurs au-dessus"] += any(q[k] > p[k] for k in FIXED)
            out["changées sans raison"] += (not p["face"] or p["face_s"] == p["debut_s"]) and any(q[k] != p[k] for k in FIXED)
            out["geste contre le gardien"] += q["gestes_gardien"]
            for k in totals:
                if q["face"]:
                    totals[k][0] += p[k]
                    totals[k][1] += q[k]
    return out | {f"{k}, avant et après": v for k, v in totals.items()}


if __name__ == "__main__":
    a, b, ea, eb = (load(p) for p in sys.argv[1:5])
    found = compare(a["matchs"], b["matchs"])
    same = sum(ea["empreintes"][k] == v for k, v in eb["empreintes"].items())
    for k, v in found.items():
        print(f"{k} : {v}")
    print(f"empreintes identiques : {same} sur {len(ea['empreintes'])} ; moteurs {a['moteur']} | {b['moteur']}")
    n = found["matchs"]
    good = n == found["identiques hors champs corrigés"] == same == len(ea["empreintes"]) and not (
        found["valeurs au-dessus"] or found["changées sans raison"] or found["geste contre le gardien"])
    print("=> " + ("SÉRIE VALIDE" if good else "SÉRIE REFUSÉE"))
