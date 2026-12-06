"""Sonde du lot L35 (03m, hors moteur, lecture seule) : à chaque début de sortie du gardien sur un ballon libre (course
accordée par `gardien.race`, ou sortie inattendue), avance du gardien au point de contact (`gardien.contact` : premier
adversaire de champ moins gardien, s), avance de la course de 03d (au point visé), vitesse du ballon, distance du point
visé à son but ; issue dans les 6 s : premier à avoir le ballon (gardien, partenaire, adversaire), ballon mort ou rien.

Utilisation (PowerShell, à la racine) : `$env:PYTHONHASHSEED=0; .venv\\Scripts\\python.exe .scratch\\v2-realisme\\mesures\\L35-sonde-sorties.py 19 19`
(matchs, processus)."""
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, ".")


def one(i):
    from scripts.v2_chain import play
    from v2engine import gardien, match

    now = [0.0]
    last = {}
    events = []
    orig_race = gardien.race

    def race(player, ball, players):
        course = orig_race(player, ball, players)
        if (course.rush or ball.keeper_whims.get(player.name)) and now[0] - last.get(player.name, -99.0) > 3.0:
            mine = gardien.contact(player, ball)[1]
            rivals = [gardien.contact(p, ball)[1] for p in players if p.team != player.team and p.poste != "GK"]
            events.append({"keeper": player.name, "team": player.team, "t": now[0] / 60.0, "rush": course.rush,
                           "lead_03d": course.rival_s - course.keeper_s,
                           "lead_contact": (min(rivals) - mine) if rivals else math.inf,
                           "speed": ball.velocity.length(), "z": ball.z,
                           "dist": course.point.distance_to(gardien.own_goal(player.team))})
        if course.rush or ball.keeper_whims.get(player.name):
            last[player.name] = now[0]
        return course

    gardien.race = race
    orig_step = match._step_ball

    def step(ball, dt, players, now_s=0.0, *a, **k):
        now[0] = now_s
        return orig_step(ball, dt, players, now_s, *a, **k)

    match._step_ball = step
    trace = play(i)
    teams = {p.name: p.team for t in trace.ticks[::120] for p in t.players}
    out = []
    for e in events:
        issue = "rien"
        for b in trace.ball_track:
            if b.minute <= e["t"] or b.minute > e["t"] + 6 / 60:
                continue
            if b.dead:
                issue = "mort"
                break
            if b.holder is not None:
                issue = "gardien" if b.holder == e["keeper"] else "partenaire" if teams.get(b.holder) == e["team"] else "adversaire"
                break
        out.append({**e, "issue": issue,
                    "but": any(g.team != e["team"] and 0 <= g.minute - e["t"] <= 0.25 for g in trace.goals)})
    return out


if __name__ == "__main__":
    n, workers = int(sys.argv[1]), int(sys.argv[2])
    with ProcessPoolExecutor(workers, max_tasks_per_child=1) as pool:
        rows = [x for r in pool.map(one, range(n)) for x in r]
    target = sys.argv[3] if len(sys.argv) > 3 else ".scratch/v2-realisme/mesures/L35-sonde-sorties.json"
    json.dump(rows, open(target, "w", encoding="utf-8"), default=str)
    from collections import Counter
    print(len(rows), "sorties")
    for label, keep in (("accordées", lambda r: r["rush"]), ("inattendues", lambda r: not r["rush"])):
        sub = [r for r in rows if keep(r)]
        print(label, len(sub), Counter(r["issue"] for r in sub), "buts 15 s :", sum(r["but"] for r in sub))
    for lo, hi in ((0.0, 0.5), (0.5, 1.0), (1.0, 2.0), (2.0, math.inf)):
        sub = [r for r in rows if r["rush"] and lo <= r["lead_contact"] < hi]
        print(f"avance au contact [{lo} ; {hi}[", len(sub), Counter(r["issue"] for r in sub))
    aerial = [r for r in rows if r["rush"] and r["z"] > 0.5]
    print("ballon en l'air au départ (z > 0,5 m)", len(aerial), Counter(r["issue"] for r in aerial))
