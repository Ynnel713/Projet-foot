import sys, json
sys.path.insert(0, "C:/simulafoot"); sys.path.insert(0, "C:/simulafoot/src")
from scripts import suivi_reel as sr
from v2engine.geometry import Vec2
mid = sys.argv[1]
meta = json.loads((sr.DATA_DIR / "skillcorner" / mid / f"{mid}_match.json").read_text(encoding="utf-8"))
keepers = {str(p["id"]) for p in meta["players"] if (p.get("player_role") or {}).get("acronym") == "GK"}
eps, cur, prev = [], [], None
for f in sr.read_skillcorner(mid, sr.DATA_DIR):
    if f.ball is None:
        continue
    b = Vec2(*f.ball)
    d = sorted((round(Vec2(p.x, p.y).distance_to(b), 2), p.id, p.team, p.detected) for p in f.players if p.id not in keepers)
    n = sum(1 for x in d if x[0] < 2.0)
    if n >= 3:
        cur.append((f.period, round(f.time_s, 1), f.possession, f.holder, [x for x in d if x[0] < 2.5]))
    elif cur:
        eps.append(cur); cur = []
print("épisodes", len(eps))
for e in eps[::max(1, len(eps)//5)][:5]:
    print("== période", e[0][0], "t", e[0][1], "durée", round(len(e) * 0.1, 1), "s")
    for row in e[:6]:
        print("  ", row)
