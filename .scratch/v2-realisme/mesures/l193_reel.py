"""L193 : passes réelles (SkillCorner, 20 matchs, lecture seule), même repère et mêmes champs que `l193_sonde.py`.

Une ligne par possession terminée par une passe (têtes et relances à la main marquées) avec receveur visé : positions à `frame_end`. `zmax` : hauteur
du ballon sur la première seconde, ou jusqu'à la possession suivante si elle vient avant ; `suite` : possession suivante (même équipe ou non, type de départ, arrêt de jeu)."""
import csv
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from l193_sonde import frame, tous  # noqa: E402
from l99_reel_passes_bloc import DATA, SECOND_FRAMES, load_tracking  # noqa: E402


def one(mid):
    folder = os.path.join(DATA, mid)
    with open(os.path.join(folder, f"{mid}_match.json"), encoding="utf-8") as f:
        meta = json.load(f)
    team = {int(p["id"]): int(p["team_id"]) for p in meta["players"]}
    gk = {int(p["id"]) for p in meta["players"] if (p.get("player_role") or {}).get("acronym") == "GK"}
    with open(os.path.join(folder, f"{mid}_dynamic_events.csv"), encoding="utf-8", newline="") as f:
        ev = [r for r in csv.DictReader(f) if r["event_type"] == "player_possession"]
    ev.sort(key=lambda r: int(r["frame_start"]))
    pairs = [(a, b if b is not None and b["period"] == a["period"] else None)
             for a, b in zip(ev, ev[1:] + [None]) if a["end_type"] == "pass" and a["player_targeted_id"]]
    wanted = {f for a, _ in pairs for f in range(int(a["frame_end"]), int(a["frame_end"]) + SECOND_FRAMES + 1)}
    frames, rows = load_tracking(folder, mid, wanted), []
    for a, b in pairs:
        end, passer, target = int(a["frame_end"]), int(a["player_id"]), int(float(a["player_targeted_id"]))
        players = frames.get(end, ({}, None))[0]
        if passer not in players or target not in players:
            continue
        (sx, sy, _), (ex, ey, _) = players[passer], players[target]
        d, to = frame(sx, sy, ex, ey)
        opp = [(to(x, y), det) for pid, (x, y, det) in players.items()
               if team.get(pid) is not None and team[pid] != team[passer]]
        stop = end + SECOND_FRAMES if b is None else max(end, min(end + SECOND_FRAMES, int(b["frame_start"])))
        zs = [frames[k][1] for k in range(end, stop + 1) if k in frames and frames[k][1] is not None]
        co = [to(x, y) for pid, (x, y, _) in players.items() if team.get(pid) == team[passer] and pid != passer]
        rows.append({"d": round(d, 2), "opp": tous([o for o, _ in opp]), "co": tous(co), "non_détectés": sum(not det for _, det in opp),
                     "gk": passer in gk, "tête": a["is_header"] == "True", "mains": a["hand_pass"] == "True", "début": a["start_type"],
                     "une_touche": a["one_touch"] == "True", "résultat": a["pass_outcome"], "haute": a["high_pass"],
                     "zmax": max(zs) if zs else None, "arrêt": a["game_interruption_after"], "image": end,
                     "suite": None if b is None else ["même" if b["team_id"] == a["team_id"] else "adverse",
                                                      b["start_type"], int(b["player_id"]) in gk,
                                                      (int(b["frame_start"]) - end) / 10, b["is_header"] == "True"]})
    return {"match": mid, "passes": rows}


if __name__ == "__main__":
    with open(os.path.join(DATA, "matches.json"), encoding="utf-8") as f:
        ids = [str(m["id"]) for m in json.load(f)]
    with ProcessPoolExecutor(8) as pool:
        res = list(pool.map(one, ids))
    with open(os.path.join(HERE, "L193-reel.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False)
    print(len(res), "matchs,", sum(len(r["passes"]) for r in res), "passes")
