r"""Repère réel du `L99` (DEC-203, C7 ; tri sol / air écrit à la fiche avant la série).

SkillCorner open data (licence MIT, citer SkillCorner), 20 matchs : événements dynamiques (`*_dynamic_events.csv`,
possessions terminées par une passe, receveur visé `player_targeted_id`, issue `pass_outcome`) et suivi
(`*_tracking_extrapolated.jsonl`, positions en mètres, `is_detected`, hauteur du ballon `ball_data.z`).
Segment : passeur à `frame_end` -> receveur visé à la même image ; comptage C3 identique au moteur
(`l99_sonde_passes_bloc.geometry` : adversaires entre 3 m d'avancée et la longueur, à moins de 2 m / 4 m).
Passe en l'air : `high_pass` vrai ; `high_pass` vide : ballon au-dessus de 1 m (sensibilité 2 m) sur la première seconde
après `frame_end` ; hauteur inconnue sur toute la seconde : « inconnue », comptée à part.

Usage : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l99_reel_passes_bloc.py --json L99-reel.json"""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
from collections import namedtuple

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.abspath(os.path.join(HERE, "..", "..", "..", "data", "externe", "skillcorner"))
NEAR_PASSER_M = 3.0  # = possession._NEAR_PASSER_M (vérifié à l'écriture)
BANDS_M = (2.0, 4.0)
CHECK_M = 8.0  # sensibilité : joueur non détecté à moins de 8 m du segment
AIR_Z_M = (1.0, 2.0)
SECOND_FRAMES = 10  # suivi à 10 Hz

P = namedtuple("P", "x y team detected")


def geometry(sx, sy, ex, ey, opponents):
    px, py = ex - sx, ey - sy
    d = math.hypot(px, py)
    out = {"g2": 0, "g4": 0, "s2": [], "s4": [], "undetected": 0, "d": d}
    if d < 1e-9:
        return out
    dx, dy = px / d, py / d
    for o in opponents:
        ox, oy = o.x - sx, o.y - sy
        along = ox * dx + oy * dy
        signed = ox * dy - oy * dx
        gap = abs(signed)
        if 0.0 < along < d and gap < CHECK_M and not o.detected:
            out["undetected"] += 1
        if along <= NEAR_PASSER_M or along >= d:
            continue
        side = 1 if signed > 0 else -1
        if gap < BANDS_M[0]:
            out["g2"] += 1
            out["s2"].append(side)
        if gap < BANDS_M[1]:
            out["g4"] += 1
            out["s4"].append(side)
    return out


def load_tracking(folder, match_id, wanted):
    """{image: ({joueur: P}, hauteur du ballon)} pour les images voulues."""
    frames = {}
    with open(os.path.join(folder, f"{match_id}_tracking_extrapolated.jsonl"), encoding="utf-8") as stream:
        for line in stream:
            raw = json.loads(line)
            no = int(raw["frame"])
            if no not in wanted:
                continue
            ball = raw.get("ball_data") or {}
            players = {int(p["player_id"]): (p["x"], p["y"], bool(p["is_detected"])) for p in raw["player_data"]}
            frames[no] = (players, ball.get("z"))
    return frames


def one_match(match_id):
    folder = os.path.join(DATA, match_id)
    meta = json.load(open(os.path.join(folder, f"{match_id}_match.json"), encoding="utf-8"))
    team_of = {int(p["id"]): int(p["team_id"]) for p in meta["players"]}
    passes = []
    with open(os.path.join(folder, f"{match_id}_dynamic_events.csv"), encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["event_type"] != "player_possession" or row["end_type"] != "pass":
                continue
            if not row["player_targeted_id"]:
                continue
            passes.append(row)
    wanted = set()
    for row in passes:
        end = int(row["frame_end"])
        wanted.update(range(end, end + SECOND_FRAMES + 1))
    frames = load_tracking(folder, match_id, wanted)
    out = []
    for row in passes:
        end = int(row["frame_end"])
        if end not in frames:
            continue
        players, _ = frames[end]
        passer, target = int(row["player_id"]), int(float(row["player_targeted_id"]))
        if passer not in players or target not in players:
            continue
        team = team_of[passer]
        opps = [P(x, y, team_of.get(pid), det) for pid, (x, y, det) in players.items()
                if team_of.get(pid) is not None and team_of[pid] != team]
        (sx, sy, _), (ex, ey, _) = players[passer], players[target]
        geo = geometry(sx, sy, ex, ey, opps)
        zs = [frames[k][1] for k in range(end, end + SECOND_FRAMES + 1) if k in frames and frames[k][1] is not None]
        high = row["high_pass"]
        if high in ("True", "False"):
            air = {str(z): high == "True" for z in AIR_Z_M}
            air_src = "high_pass"
        elif zs:
            air = {str(z): max(zs) > z for z in AIR_Z_M}
            air_src = "z"
        else:
            air, air_src = {str(z): None for z in AIR_Z_M}, "inconnue"
        dens = sum(1 for o in opps if math.hypot(o.x - sx, o.y - sy) < 10.0)
        out.append({"m": match_id, "outcome": row["pass_outcome"], "air": air, "air_src": air_src,
                    "d": round(geo["d"], 2), "g2": geo["g2"], "g4": geo["g4"], "s2": geo["s2"], "s4": geo["s4"],
                    "undetected": geo["undetected"], "dens": dens, "frame": end})
    return out


def verifier(path, n=5, seed=11):
    """Vérification à la main (DEC-185, C8 ; réserve A2 de l'expert) : passes tirées (graine fixe) : une passe au sol
    réussie et une ratée de groupe 2+, une passe 2+ triée en l'air, deux au sol de groupe 0-1 ; pour chacune, l'événement, les positions brutes du passeur, du receveur visé et des adversaires à moins
    de 8 m du segment (avancée, écart, détection), la hauteur du ballon sur la seconde."""
    import random
    rows = json.load(open(path, encoding="utf-8"))["passes"]
    rng = random.Random(seed)
    ground = [r for r in rows if r["air"]["1.0"] is False]  # passes au sol (tri à 1 m), celles de R1 et R2
    pick = (rng.sample([r for r in ground if r["g2"] >= 2 and r["outcome"] == "successful"], 1)
            + rng.sample([r for r in ground if r["g2"] >= 2 and r["outcome"] != "successful"], 1)
            + rng.sample([r for r in rows if r["g2"] >= 2 and r["air"]["1.0"] is not False], 1)
            + rng.sample([r for r in ground if r["g2"] < 2], n - 3))
    for r in pick:
        folder = os.path.join(DATA, r["m"])
        meta = json.load(open(os.path.join(folder, f"{r['m']}_match.json"), encoding="utf-8"))
        team_of = {int(p["id"]): int(p["team_id"]) for p in meta["players"]}
        names = {int(p["id"]): f"{p['first_name']} {p['last_name']}" for p in meta["players"]}
        with open(os.path.join(folder, f"{r['m']}_dynamic_events.csv"), encoding="utf-8", newline="") as stream:
            ev = next(e for e in csv.DictReader(stream) if e["event_type"] == "player_possession"
                      and e["end_type"] == "pass" and int(e["frame_end"]) == r["frame"])
        frames = load_tracking(folder, r["m"], set(range(r["frame"], r["frame"] + SECOND_FRAMES + 1)))
        players, _ = frames[r["frame"]]
        passer, target = int(ev["player_id"]), int(float(ev["player_targeted_id"]))
        (sx, sy, _), (ex, ey, _) = players[passer], players[target]
        print(f"\nmatch {r['m']} image {r['frame']} : {names[passer]} -> {names[target]} ({ev['pass_outcome']}, "
              f"high_pass={ev['high_pass'] or 'vide'}) ; passeur ({sx:.2f}, {sy:.2f}) receveur ({ex:.2f}, {ey:.2f}) ; "
              f"longueur {r['d']} m ; g2 {r['g2']} g4 {r['g4']} ; tri {r['air_src']} {r['air']}")
        d = math.hypot(ex - sx, ey - sy)
        dx, dy = (ex - sx) / d, (ey - sy) / d
        for pid, (x, y, det) in players.items():
            if team_of.get(pid) in (None, team_of[passer]):
                continue
            along = (x - sx) * dx + (y - sy) * dy
            gap = abs((x - sx) * dy - (y - sy) * dx)
            if -2.0 < along < d + 2.0 and gap < CHECK_M:
                print(f"   adversaire {names[pid]:28s} ({x:.2f}, {y:.2f}) avancée {along:6.2f} écart {gap:5.2f} "
                      f"détecté {det}")
        zs = [frames[k][1] for k in range(r["frame"], r["frame"] + SECOND_FRAMES + 1) if k in frames]
        print("   hauteur du ballon sur la seconde :", [None if z is None else round(z, 2) for z in zs])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", required=True)
    parser.add_argument("--verifier", action="store_true", help="lire --json et imprimer 5 passes à vérifier")
    args = parser.parse_args()
    if args.verifier:
        verifier(args.json)
        return
    ids = [str(m["id"]) for m in json.load(open(os.path.join(DATA, "matches.json"), encoding="utf-8"))]
    rows = []
    for match_id in ids:
        part = one_match(match_id)
        print(match_id, len(part), "passes", flush=True)
        rows += part
    json.dump({"passes": rows}, open(args.json, "w", encoding="utf-8"))
    print(len(rows), "passes au total")


if __name__ == "__main__":
    main()
