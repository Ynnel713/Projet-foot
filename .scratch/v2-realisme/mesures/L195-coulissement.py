"""L195 : décomposition de la ligne 6 (coulissement sur 5 s) manquée, sur les relevés existants, sans match joué.
Chaque bloc compare deux moteurs graine par graine ; intervalle à 95 % de l'écart apparié."""
import json, statistics as st
from pathlib import Path
M = Path(__file__).parent
def load(name):
    return {m["match"]: m["coulissement"]["5"] for m in json.loads((M / name).read_text(encoding="utf-8"))["matchs"]}
SELECTIONS = {"toutes, joueur": (lambda r: True, 1), "toutes, place": (lambda r: True, 2),
              "sans changement de rôle, joueur": (lambda r: r[0] == 1, 1), "sans changement de rôle, place": (lambda r: r[0] == 1, 2),
              "avec changement, joueur": (lambda r: r[0] == 0, 1), "avec changement, place": (lambda r: r[0] == 0, 2),
              "côté faible, joueur": (lambda r: r[4] == 1, 1), "côté ballon, joueur": (lambda r: r[4] == 0, 1),
              "part sans changement": (lambda r: True, 0), "distance à la place (m)": (lambda r: True, 5)}
def compare(title, a, b):
    a, b = load(a), load(b)
    keys = sorted(set(a) & set(b))
    print(f"\n{title} ; {len(keys)} matchs, graines {keys[0]} à {keys[-1]}")
    for name, (keep, i) in SELECTIONS.items():
        x, y = ([st.mean(r[i] for r in s[k] if keep(r)) for k in keys] for s in (a, b))
        d = [v - u for u, v in zip(x, y)]
        half = 1.96 * st.stdev(d) / len(d) ** 0.5
        print(f"  {name:32s} {st.mean(x):.4f} -> {st.mean(y):.4f} ; écart {st.mean(d):+.4f} [{st.mean(d) - half:+.4f} ; {st.mean(d) + half:+.4f}]")
compare("moteur d'avant -> L195", "L54a-cand-suivi-100.json", "L195-suivi-100.json")
compare("porte 1 -> L195", "L142-cand-suivi-100.json", "L195-suivi-100.json")
compare("moteur d'avant -> essai M1", "L54a-cand-suivi-g100-199.json", "L54a-m1-suivi-g100-135.json")
compare("porte 1 -> essai M1", "L54a-ref-suivi-g100-199.json", "L54a-m1-suivi-g100-135.json")
compare("porte 1 -> L164b", "L54a-ref-suivi-g100-199.json", "L54a-L164b-suivi-g100-135.json")
compare("L164b -> L188", "L54a-L164b-suivi-g100-135.json", "L54a-L188-suivi-g100-135.json")
