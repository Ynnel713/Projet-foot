r"""H3 du `L164a` : gardes des dettes n° 18, D-41 (DC) et MDC sur la série du moteur d'aujourd'hui (`L152-apres-100.json`,
même code que la branche) contre le candidat de la porte 1 (`L142-cand-banc-100.json`), bande DEC-155 (`scripts.porte`).

Usage : python .scratch\v2-realisme\mesures\l164a_h3_gardes.py"""
import json
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")))
from scripts import porte  # noqa: E402

registre = json.load(open("docs/agents/gardes-dettes.json", encoding="utf-8"))
docs = {p: json.load(open(p, encoding="utf-8"))
        for p in {registre["série courante"]["fichier"], *(d["référence"] for d in registre["dettes"])}}
print("série :", registre["série courante"]["fichier"], "| empreinte v2engine du registre :",
      registre["série courante"]["empreinte v2engine"][:12], "| moteur courant :", porte.engine_fingerprint(".")[:12])
for row in porte.debt_guards(registre, docs):
    print(f"{row['dette']:32s} {row['référence']:9.4g} -> {row['candidat']:9.4g} ({row['écart'] / row['référence']:+.1%}),"
          f" bande ± {row['bande']:.1%}, n = {row['n']}, {'HORS BANDE' if row['hors bande'] else 'dans la bande'}")
