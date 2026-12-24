"""L194 : possessions individuelles réelles (SkillCorner, 20 matchs, lecture seule), mêmes champs que `l194_sonde.py`.

Réception : `frame_start` ; fin : `frame_end` ; places relevées aussi à - 5, - 2, + 2 et + 5 images ; `trace`
commence 5 images avant la réception. Reprise de sa propre touche (règle de la fiche) : une seule possession. Filtre de la passe au sol :
celui du `L193` (`l193_analyse.touche_reelle`, ballon sous 1 m pendant la première seconde)."""
import csv
import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from l99_reel_passes_bloc import DATA, SECOND_FRAMES, load_tracking  # noqa: E402

SHIFTS = (-5, -2, 0, 2, 5)


def fusionne(ev):
    """[(événement de début, événement de fin)] : possessions successives du même joueur, sans geste ni arrêt entre elles."""
    out = []
    for r in ev:
        if out:
            d, f = out[-1]
            if (r["player_id"] == f["player_id"] and r["period"] == f["period"]
                    and f["end_type"] in ("possession_loss", "unknown")
                    and not r["game_interruption_before"] and not f["game_interruption_after"]):
                out[-1] = (d, r)
                continue
        out.append((r, r))
    return out


def one(mid):
    folder = os.path.join(DATA, mid)
    with open(os.path.join(folder, f"{mid}_match.json"), encoding="utf-8") as f:
        meta = json.load(f)
    team = {int(p["id"]): int(p["team_id"]) for p in meta["players"]}
    gk = {int(p["id"]) for p in meta["players"] if (p.get("player_role") or {}).get("acronym") == "GK"}
    with open(os.path.join(folder, f"{mid}_dynamic_events.csv"), encoding="utf-8", newline="") as f:
        ev = [r for r in csv.DictReader(f) if r["event_type"] == "player_possession"]
    ev.sort(key=lambda r: int(r["frame_start"]))
    ev = fusionne(ev)
    wanted = {f for d, r in ev for f in range(int(d["frame_start"]) - 5, int(r["frame_end"]) + SECOND_FRAMES + 1)}
    frames, rows = load_tracking(folder, mid, wanted), []
    for (d, a), (b, _) in zip(ev, ev[1:] + [(None, None)]):
        b = b if b is not None and b["period"] == a["period"] else None
        start, end, who = int(d["frame_start"]), int(a["frame_end"]), int(a["player_id"])

        def at(k):
            """(place du porteur, {adversaire: (x, y, détecté)}) à l'image k, ou None."""
            players = frames.get(k, ({}, None))[0]
            if who not in players:
                return None
            opp = {str(p): [round(x, 2), round(y, 2), int(d)] for p, (x, y, d) in players.items()
                   if team.get(p) is not None and team[p] != team[who]}
            return [[round(v, 2) for v in players[who][:2]], opp] if opp else None

        def near(k):
            s = at(k)
            return None if s is None else round(min(math.dist(s[0], o[:2]) for o in s[1].values()), 2)

        target = a["player_targeted_id"]
        sol = None
        if a["end_type"] == "pass" and target and int(float(target)) in frames.get(end, ({}, None))[0]:
            stop = end + SECOND_FRAMES if b is None else max(end, min(end + SECOND_FRAMES, int(b["frame_start"])))
            zs = [frames[k][1] for k in range(end, stop + 1) if k in frames and frames[k][1] is not None]
            sol = max(zs) if zs else None
        rows.append({"début": {str(s): at(start + s) for s in SHIFTS}, "fin_": {str(s): at(end + s) for s in SHIFTS},
                     "T": round((end - start) / 10, 2), "fin": a["end_type"], "zmax": sol, "origine": d["start_type"],
                     "joueur": who, "image": start, "image_fin": end, "période": a["period"], "fusion": d is not a,
                     "arrêt_avant": d["game_interruption_before"],
                     "une_touche": a["one_touch"] == "True", "tête": a["is_header"] == "True",
                     "mains": a["hand_pass"] == "True", "gk": who in gk,
                     "trace": [near(k) for k in range(start - 5, end + 1)]})
    return {"match": mid, "possessions": rows}


if __name__ == "__main__":
    with open(os.path.join(DATA, "matches.json"), encoding="utf-8") as f:
        ids = [str(m["id"]) for m in json.load(f)]
    with ProcessPoolExecutor(8) as pool:
        res = list(pool.map(one, ids))
    with open(os.path.join(HERE, "L194-reel.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False)
    print(len(res), "matchs,", sum(len(r["possessions"]) for r in res), "possessions")
