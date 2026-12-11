"""L119d : décomposition de l'écart entre les vrais figés du L119c (hors démarrage) et la règle du L119d (hors moteur).
Usage : .venv\\Scripts\\python.exe .scratch\\v2-realisme\\mesures\\L119d-ecart.py (relevés L119c-apres-100.json et L119c-base-100.json)"""
import json, sys
from collections import Counter
sys.path.insert(0, ".")
from scripts.sonde_figes import counted_now, mechanism
from scripts.sonde_bloc import FROZEN_DRIFT_M, FROZEN_LEAVE_M, FROZEN_REACT_S
for name in ("apres", "base"):
    with open(f".scratch/v2-realisme/mesures/L119c-{name}-100.json", encoding="utf-8") as f:
        matches = json.load(f)["matchs"]
    c = Counter()
    for m in matches:
        for e in m["épisodes"]:
            true_frozen = mechanism(e)[0] != "démarrage après départ de la place"
            now = counted_now(e)
            if true_frozen and not now:
                s = e["série"]; d0 = s[0][1]
                leave = next(r[0] for r in s if r[1] - d0 > FROZEN_LEAVE_M)
                late = [r for r in s if r[0] - leave >= FROZEN_REACT_S - 1e-9]
                if not e["terminé"]:
                    c["fin de match"] += 1
                elif late and all(r[1] - d0 <= FROZEN_DRIFT_M for r in late):
                    c["écart retombé sous 5 m avant la seconde de réaction"] += 1
                else:
                    c["autre"] += 1
            elif now and not true_frozen:
                c["compté par le L119d, démarrage au L119c"] += 1
    n = len(matches)
    print(f"{name} : vrais figés du L119c non comptés par le L119d, par match : " +
          ", ".join(f"{k} {v / n:.2f}" for k, v in c.items()))
