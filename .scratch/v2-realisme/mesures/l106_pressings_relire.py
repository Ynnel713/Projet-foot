"""Dix fenêtres de `l106_pressings.py` relues par un autre chemin : fichiers bruts de SkillCorner, sans aucune fonction de la sonde.
  python l106_pressings_relire.py FICHIER_DE_CAS MATCH ...   (cinq cas par match, dans l'ordre)"""
import csv
import json
import math
import sys

cases = [json.loads(line) for line in open(sys.argv[1], encoding="utf-8")]
for k, mid in enumerate(sys.argv[2:]):
    base = f"data/externe/skillcorner/{mid}/{mid}"
    meta = json.load(open(base + "_match.json", encoding="utf-8"))
    team = {p["id"]: p["team_id"] for p in meta["players"]}
    gk = {p["id"] for p in meta["players"] if p["player_role"]["acronym"] == "GK"}
    ev = [r for r in csv.DictReader(open(base + "_dynamic_events.csv", encoding="utf-8")) if r["event_type"] == "player_possession"]
    mine = cases[5 * k:5 * k + 5]
    frames = {}
    wanted = {round(c["t0"] * 10) + d for c in mine for d in (-1, 0)}
    for line in open(base + "_tracking_extrapolated.jsonl", encoding="utf-8"):
        n = int(line[10:line.index(",")])
        if n in wanted:
            frames[n] = {p["player_id"]: (p["x"], p["y"]) for p in json.loads(line)["player_data"]}
    for c in mine:
        n, me = round(c["t0"] * 10), int(c["porteur"])

        def nearest(f):
            men = frames[f]
            return min((round(math.dist(men[i], men[me]), 2), i) for i in men if team[i] != team[me] and i not in gk)
        print(f"\n{mid} image {n} porteur {me} ; sonde : {c['presseur']} à {c['d']} m, {c['case']}, {c['fin']} à {c['t1']} ; relu : {nearest(n)}, image d'avant {nearest(n - 1)}")
        for r in ev:
            if int(r["frame_end"]) >= n - 10 and int(r["frame_start"]) <= n + 60:
                side = "MÊME équipe que le porteur" if team[int(r["player_id"])] == team[me] else "équipe qui PRESSE"
                print(f"   {r['frame_start']}-{r['frame_end']} {r['player_id']} {side} {r['start_type']} -> {r['end_type']} arrêts [{r['game_interruption_before']}|{r['game_interruption_after']}] tête {r['is_header']} tiers {r['third_start']}")
