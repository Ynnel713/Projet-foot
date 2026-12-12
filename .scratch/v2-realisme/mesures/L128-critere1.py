r"""Critère 1 du ticket v2-realisme/L128 (déclaré avant les séries) : allure de retour demandée à distance égale de sa
place, haut (99) contre bas (11), par tranche et par rôle de retour, calculée match par match avec IC95.

Lit les relevés de `L126-decomposition.py` (`--json`), hors moteur.
Usage : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L128-critere1.py relevé.json [Teamwork|Work Rate]
Règle : Teamwork, écart (haut / bas - 1) dans +/- 5 % (IC95 compris) dans chaque tranche où chaque niveau passe au moins
5 % de son temps de retour ; Work Rate, écart positif (borne basse de l'IC95 > 0) dans chaque tranche.
"""

from __future__ import annotations

import json
import math
import statistics
import sys

BINS = ("< 1 m", "1-2 m", "2-4 m", "4-9 m", ">= 9 m")
GROUPS = ("retour sans ballon", "retour en possession")


def main() -> None:
    path, attr = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "Teamwork"
    matches = json.load(open(path, encoding="utf-8"))["matchs"]
    ok = True
    print(f"{attr} : {len(matches)} matchs ; écart haut / bas - 1, moyenne des matchs [IC95] ; part du temps haut / bas")
    for grp in GROUPS:
        print(f"- {grp}")
        for b in BINS:
            ratios, share = [], {"haut": [], "bas": []}
            for r in matches:
                pace, tot = {}, {}
                for lv in ("haut", "bas"):
                    t = r["temps_distance"].get(f"{lv}|{grp}|{b}", 0.0)
                    a = r["allure_distance"].get(f"{lv}|{grp}|{b}", 0.0)
                    tot[lv] = sum(v for k, v in r["temps_distance"].items() if k.startswith(f"{lv}|{grp}|"))
                    pace[lv] = a / t if t > 0 else None
                    share[lv].append(t / tot[lv] if tot[lv] else 0.0)
                if pace["haut"] and pace["bas"]:
                    ratios.append(pace["haut"] / pace["bas"] - 1.0)
            m = statistics.fmean(ratios)
            h = 1.96 * statistics.stdev(ratios) / math.sqrt(len(ratios))
            sh, sb = statistics.fmean(share["haut"]), statistics.fmean(share["bas"])
            counted = sh >= 0.05 and sb >= 0.05
            if attr == "Teamwork":
                good = (-0.05 <= m - h and m + h <= 0.05) if counted else True
            else:
                good = (m - h > 0.0) if counted else True
            ok &= good
            mark = "ok" if good else "ÉCHEC"
            if not counted:
                mark = "hors critère (moins de 5 % du temps)"
            print(f"    {b:7} {m:+.1%} [{m - h:+.1%} ; {m + h:+.1%}] ; temps {sh:.0%} / {sb:.0%} ; {len(ratios)} matchs ; {mark}")
    print("critère 1 :", "tenu" if ok else "ÉCHOUÉ")


if __name__ == "__main__":
    main()
