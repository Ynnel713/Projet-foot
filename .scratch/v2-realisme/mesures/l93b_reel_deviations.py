"""L93b : déviations d'une passe par un adversaire, non annotées comme possession (SkillCorner, 20 matchs, lecture seule).

Pour chaque passe (fin de possession `pass`), trajectoire du ballon jusqu'au début de la possession annotée suivante.
Déviation : direction qui tourne de plus de 20° ou vitesse divisée par plus de 1,67 entre les 0,3 s d'avant et les 0,3 s
d'après, ballon à 5 m/s ou plus et sous 1 m, à plus de 0,3 s des deux bouts. Joueur le plus proche au point de cassure :
adversaire à 1,5 m ou moins = déviation candidate ; témoin de bruit : cassures sans aucun joueur à moins de 3 m.
Cassure rapportée au temps passé par le ballon près d'un adversaire et loin de tous (taux par image)."""
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

ROOT = Path("data/externe/skillcorner")
OUT = Path(".scratch/v2-realisme/mesures/L93b-reel-deviations-20.json")


def one(name):
    folder = ROOT / name
    ev = pd.read_csv(folder / f"{name}_dynamic_events.csv", low_memory=False,
                     usecols=["event_type", "start_type", "end_type", "frame_start", "frame_end", "period", "player_id",
                              "team_id", "is_header", "game_interruption_after"])
    ev = ev[ev.event_type == "player_possession"].sort_values("frame_start").reset_index(drop=True)
    meta = json.loads((folder / f"{name}_match.json").read_text(encoding="utf-8"))
    team = {int(p["id"]): int(p["team_id"]) for p in meta["players"]}
    wins = []
    for a, b in zip(ev.itertuples(), ev.iloc[1:].itertuples()):
        if a.end_type == "pass" and a.period == b.period and 8 <= b.frame_start - a.frame_end <= 60:
            wins.append((int(a.frame_end), int(b.frame_start), int(a.team_id), int(a.player_id), b.start_type))
    need = {f for w in wins for f in range(w[0], w[1] + 1)}
    fr = {}
    with (folder / f"{name}_tracking_extrapolated.jsonl").open(encoding="utf-8") as s:
        for line in s:
            f = int(line[line.index(":") + 1:line.index(",")])
            if f in need:
                raw = json.loads(line)
                b = raw["ball_data"] or {}
                fr[f] = ((b.get("x"), b.get("y"), b.get("z") or 0.0),
                         [(int(p["player_id"]), p["x"], p["y"]) for p in raw["player_data"]])
    out = []
    for lo, hi, tm, passer, nxt in wins:
        for f in range(lo + 4, hi - 3):
            if any(k not in fr or fr[k][0][0] is None for k in (f - 3, f, f + 3)):
                continue
            p0, p1, p2 = (fr[k][0] for k in (f - 3, f, f + 3))
            if p1[2] >= 1.0:
                continue
            u = ((p1[0] - p0[0]) / 0.3, (p1[1] - p0[1]) / 0.3)
            v = ((p2[0] - p1[0]) / 0.3, (p2[1] - p1[1]) / 0.3)
            su, sv = math.hypot(*u), math.hypot(*v)
            if su < 5.0:
                continue
            turn = abs(math.degrees(math.atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1])))
            near = min((math.dist(p1[:2], q[1:]), q[0]) for q in fr[f][1])
            opp = min((math.dist(p1[:2], q[1:]) for q in fr[f][1] if team[q[0]] != tm), default=99.0)
            zone = "adversaire" if opp <= 1.5 else ("loin" if near[0] > 3.0 else "autre")
            out.append([lo, f, round(su, 2), round(turn, 1), round(sv, 2), zone, nxt])
    return {"match": name, "passes": len(wins), "images": out}


def analyse(res):
    print(f"passes : {sum(r['passes'] for r in res)}")
    for lo, hi in ((5, 8), (8, 14), (14, 45)):
        for zone in ("adversaire", "loin"):
            im = [x for r in res for x in r["images"] if lo <= x[2] < hi and x[5] == zone]
            br = {(r["match"], x[0]) for r in res for x in r["images"]
                  if lo <= x[2] < hi and x[5] == zone and (x[3] > 20 or x[4] < 0.6 * x[2])}
            ps = {(r["match"], x[0]) for r in res for x in r["images"] if lo <= x[2] < hi and x[5] == zone}
            print(f"  ballon {lo}-{hi} {zone:10} images {len(im):6} passes {len(ps):5} avec cassure {len(br):4} "
                  f"({len(br) / max(1, len(ps)):.3f} ; par image {len(br) / max(1, len(im)):.4f})")


if __name__ == "__main__":
    if "--analyse" in sys.argv:
        analyse(json.loads(OUT.read_text(encoding="utf-8")))
    else:
        with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 2) as pool:
            r = list(pool.map(one, sorted(p.name for p in ROOT.iterdir() if p.is_dir())))
        OUT.write_text(json.dumps(r), encoding="utf-8")
        analyse(r)
