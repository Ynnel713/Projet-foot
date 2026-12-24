"""L57b : ballons laissés descendre, par famille (réserve A1 de l'expert, passage 2). Usage : l57b_drops.py RELEVE.json..."""
import json
import sys

FAMILLES = (("joueur lancé (5 m/s ou plus), plus vite que le ballon", lambda r: r["vj"] >= 5.0 and r["vj"] > r["v"]),
            ("ballon très plongeant (7 m/s ou plus vers le bas)", lambda r: r["vz"] <= -7.0), ("autres", lambda r: True))
for path in sys.argv[1:]:
    ms = json.load(open(path, encoding="utf-8"))["matchs"]
    rest = [r for m in ms for r in m["drops"]]
    print(path.replace("\\", "/").split("/")[-1], len(ms), "matchs")
    print(f"  « aucun geste possible » : {sum(bool(r.get('aucun')) for r in rest)}, dont perdus {sum(bool(r.get('aucun')) and r['fin']['q'] == 'eux' for r in rest)}")
    for name, f in FAMILLES:
        got, rest = [r for r in rest if f(r)], [r for r in rest if not f(r)]
        mine, lost = (sum(r["fin"]["q"] == q for r in got) for q in ("lui", "eux"))
        n = max(len(got), 1)
        print(f"  {name} : {len(got)} ; repris par lui {mine / n:.1%} ; perdus à l'adversaire {lost} ({lost / n:.1%}) ; "
              f"ballon déjà rebondi {sum(r['rebondi'] for r in got) / n:.0%}")
