"""L100e, exploration sans verdict (27/12/2026) : d'où viennent les plongeons dans les pieds ? Jeu inchangé (relais, aucun tirage).
Écrit après l'essai de `l100e_sonde.py` : 16 plongeons sur 17 sans décision de conduite relevée dans les 3 s.

  python l100e_plongeons.py DEBUT N SORTIE.json"""
import hashlib
import json
import os
import random
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src"), os.path.dirname(os.path.abspath(__file__))]
import scripts.processus  # noqa: E402,F401
from l100e_sonde import AUDIT_SEED, CLUBS_PATH, MINUTES, load_clubs, match  # noqa: E402
from v2engine import gardien  # noqa: E402


def play(i: int) -> dict:
    clubs, held, dives = load_clubs(CLUBS_PATH, "Ligue 1"), {}, []
    state = {"porteur": None, "arrivées": 0}
    dive, choose = match._keeper_dive, match.choose_action

    def on_dive(ball, holder, players, start, dt, now_s, memory):
        keeper = match._goalkeeper("away" if holder.team == "home" else "home", players)
        gap = None if keeper is None else keeper.position.distance_to(ball.position)
        if state["porteur"] != holder.name:
            state["porteur"] = holder.name
            held.clear()
            held.update(depuis=now_s, gardien_m=gap, decisions=0, geste=None, quand=None)
            state["arrivées"] += gap is not None and gap <= 3.0
        flags = {"réception": bool(ball.receiving), "touche": ball.touch is not None, "rotation": ball.pending is not None}
        out = dive(ball, holder, players, start, dt, now_s, memory)
        if out is not None:
            goal = gardien.own_goal(keeper.team)
            dives.append({"s": round(now_s, 2), "issue": out, "porteur": holder.name, "tenu depuis": round(now_s - held["depuis"], 2),
                          "gardien au début": round(held["gardien_m"], 2), "gardien": round(gap, 2), "but": round(holder.position.distance_to(goal), 1),
                          "gardien au but": round(keeper.position.distance_to(goal), 1), "décisions": held["decisions"], "geste": held["geste"],
                          "depuis la décision": None if held["quand"] is None else round(now_s - held["quand"], 2), **flags})
            if out != match.DIVE_MISSED:
                state["porteur"] = None
        state["now"] = now_s
        return out

    def on_choice(holder, *args, **kwargs):
        action = choose(holder, *args, **kwargs)
        if state["porteur"] == holder.name and action is not None:
            held["decisions"] += 1
            held["geste"], held["quand"] = action.kind, state.get("now")
        return action
    match._keeper_dive, match.choose_action = on_dive, on_choice
    try:
        random.seed(AUDIT_SEED + i)
        trace = match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=MINUTES)
    finally:
        match._keeper_dive, match.choose_action = dive, choose
    for d in dives:
        d["avant"] = [f"{e.kind}{'/' + str(e.detail) if e.detail else ''} {e.player}" for e in trace.events
                      if 0.0 <= d["s"] - e.minute * 60.0 <= 5.0 and e.kind != match.PLONGEON][-4:]
    return {"graine": i, "empreinte": hashlib.sha256(repr(trace).encode()).hexdigest()[:16], "arrivées à 3 m": state["arrivées"], "plongeons": dives}


if __name__ == "__main__":
    start, count, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    with ProcessPoolExecutor(min(count, os.cpu_count())) as pool:
        rows = list(pool.map(play, range(start, start + count)))
    json.dump(rows, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    every = [d for r in rows for d in r["plongeons"]]
    print(len(every), "plongeons ; possessions commencées à 3 m du gardien ou moins :", sum(r["arrivées à 3 m"] for r in rows), "; empreintes", [r["empreinte"] for r in rows])
    print("dernier geste décidé :", Counter(str(d["geste"]) for d in every), "; en réception :", sum(d["réception"] for d in every))
    for d in every:
        print(" ", {k: v for k, v in d.items() if k != "avant"}, "|", " > ".join(d["avant"]))
