r"""D-49 à la porte 2 (`v2-realisme/L54a`), règle écrite avant la lecture (`docs/agents/portes.md`) : pas-joueurs en
pressing attribué (ii) dans les grappes (3 joueurs de champ ou plus à moins de 2 m du ballon), au-delà du porteur et de
son adversaire, pour 100 pas en jeu ; écart apparié par graine contre `L23c-sonde-100.json` ; baisse = intervalle à 95 %
entièrement sous 0. Usage : ... L54a-grappes.py L23c-sonde-100.json L54a-cand-grappes-100.json"""
import json, os, sys
from collections import Counter
sys.path.insert(0, os.getcwd())
from scripts.porte import paired
M = '.scratch/v2-realisme/mesures/'
II = "sans ballon | (ii) pressing attribué"
ref, cand = (json.load(open(M + f, encoding='utf-8')) for f in sys.argv[1:3])
ref, cand = (d["matchs"] if isinstance(d, dict) else d for d in (ref, cand))


def cats(m):
    c = Counter()
    for e in m["episodes"]:
        c.update(e["cats"])
    return c


def show(name, f):
    r, c, s = paired({m["match"]: f(m) for m in ref}, {m["match"]: f(m) for m in cand})
    lo, hi = s["ic95"]
    print(f"{name} : {r:.3f} -> {c:.3f} ; écart {s['moyenne']:+.3f} [{lo:+.3f} ; {hi:+.3f}] ({s['moyenne'] / r:+.1%}) ; n = {s['n']}")
    return hi < 0.0


print("temps en grappe, réel 0,56 à 1,30 % (L23c)")
show("temps en grappe (% des pas en jeu)", lambda m: 100.0 * m["pas en mêlée"]["2.0"] / m["pas en jeu"])
down = show("(ii) pressing attribué, pas-joueurs pour 100 pas en jeu", lambda m: 100.0 * cats(m)[II] / m["pas en jeu"])
show("autres joueurs, pas-joueurs pour 100 pas en jeu", lambda m: 100.0 * (sum(cats(m).values()) - cats(m)[II]) / m["pas en jeu"])
print("verdict D-49 :", "(ii) BAISSE" if down else "(ii) ne baisse pas de façon démontrée")
split = Counter()
for m in cand:
    for e in m["episodes"]:
        split.update(e.get("ii", {}))
total = sum(split.values())
print("(ii) au candidat, description :", ", ".join(f"{k} {v / total:.1%}" for k, v in split.most_common()), f"(n = {total})")
