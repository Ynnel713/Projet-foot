"""L57c, complément descriptif lu APRÈS la série (aucun verdict) : remise de la tête après un duel gagné, part suivie d'un
toucher de son équipe selon la longueur ; moteur (relevé de `l57c_sonde.py`) et réel (StatsBomb, 60 matchs de `l57_reel.py`).
Longueur : du gagnant du duel au lieu du second ballon, des deux côtés ; jeu courant.
  .venv\\Scripts\\python.exe .scratch\\v2-realisme\\mesures\\l57c_remises.py F
"""
import json
import math
import sys

import l57_sonde as s
import l57_reel as reel


def real(path):
    ev = sorted(json.loads(path.read_text(encoding="utf-8")), key=lambda e: e["index"])
    out = []
    for i, e in enumerate(ev):
        if e["type"]["name"] == "Pass" and e["pass"].get("aerial_won"):
            n = reel.following(ev, i)
            if n is None or n.get("pass", {}).get("type", {}).get("name") in ("Throw-in", "Corner", "Free Kick", "Goal Kick"):
                continue
            team = e["team"]["id"]
            out.append({"d": math.dist(reel.xy(e, team), reel.xy(n, team)), "nous": n["team"]["id"] == team,
                        "dt": reel.secs(n) - reel.secs(e)})
    return {"r": out}


engine = [{"r": [{"d": math.dist((r["x"], r["y"]), r["P"]), "nous": r["fin"]["nous"], "dt": r["fin"]["dt"]}
                 for r in m["second"] if r["geste"] == "pass" and r["fin"]["q"] != "arrêt" and "P" in r]}
          for m in json.load(open(sys.argv[1], encoding="utf-8"))["matchs"]]
for name, ms in (("moteur", engine), ("réel", [real(p) for p in sorted(reel.ROOT.glob("*.json"))])):
    n = sum(len(m["r"]) for m in ms)
    print(f"{name} : {n} remises ({n / len(ms):.1f} par match), à son équipe", s.ci(ms, "r", lambda r: r["nous"]),
          "; longueur moyenne (m)", s.ci(ms, "r", lambda r: r["d"]))
    for lo, hi in ((0, 2), (2, 5), (5, 10), (10, 15), (15, 25), (25, 99)):
        k = lambda r, lo=lo, hi=hi: lo <= r["d"] < hi  # noqa: E731
        print(f"  {lo}-{hi} m : part {sum(k(r) for m in ms for r in m['r']) / n:.1%} ; à son équipe", s.ci(ms, "r", lambda r: r["nous"], k))
