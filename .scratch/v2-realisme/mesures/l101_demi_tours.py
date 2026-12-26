r"""`L101`, mesure M1 (Fred, 26/12/2026) : relire chaque demi-tour du gardien en sortie, moteur inchangé. Valeurs de `gardien.race` à chaque
pas, du départ à la fin de la sortie. À lancer depuis le dossier du moteur : ... l101_demi_tours.py sorties.json (série de `l101_sonde.py jouer`)"""
import json
import math
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path[:0] = [os.getcwd(), os.path.dirname(os.path.abspath(__file__))]
import l101_sonde as sonde  # noqa: E402
from v2engine import anticipation, cerveau, gardien, match  # noqa: E402

JUMP_S = 0.3  # avance qui change de plus que cela en un pas sans contact : saut du calcul


class Done(Exception):
    pass


def play(job) -> list:
    index, cases = job
    clubs, real, race, last, logs = sonde.load_clubs(sonde.CLUBS_PATH, "Ligue 1"), cerveau._keeper, gardien.race, {}, {k: [] for k in range(len(cases))}

    def raced(player, ball, players, engaged=False, **more):
        last[player.name] = race(player, ball, players, engaged, **more)
        return last[player.name]

    def keeper(player, ball, seen, players, minute, *args):
        last.pop(player.name, None)
        out, now = real(player, ball, seen, players, minute, *args), minute * 60.0
        for k, e in enumerate(cases):
            if e["gardien"] == player.name and e["t"] - 1e-6 <= now <= e["fin"] + 1.0:
                course, rival = last.get(player.name), None
                if course is not None and hasattr(anticipation, "first_touch"):
                    track = anticipation.ball_track(ball)
                    hits = [(h[0], p) for p in players if p.team != player.team and p.poste != "GK" and (h := anticipation.first_touch(p, ball, track)) is not None]
                    rival = min(hits, key=lambda h: h[0]) if hits else None
                logs[k].append({"t": round(now - e["t"], 1), "état": out.reason.split(" :")[0], "raison": out.reason.split(" : ", 1)[-1][:70],
                                "lui": None if course is None else round(course.keeper_s, 2), "adv": None if rival is None else round(rival[0], 2),
                                "adversaire": None if rival is None else rival[1].name, "à": None if rival is None else round(rival[1].position.distance_to(ball.position), 1),
                                "point": None if course is None else (round(course.point.x, 1), round(course.point.y, 1)),
                                "gardien": (round(player.position.x, 1), round(player.position.y, 1)), "vitesse": round(player.velocity.length(), 1),
                                "ballon": (round(ball.position.x, 1), round(ball.position.y, 1), round(ball.z, 1)), "vb": round(ball.velocity.length(), 1),
                                "écart": round(player.position.distance_to(ball.position), 1), "toucheur": ball.last_toucher,
                                "privé": round(max(0.0, ball.control_ban_until_s.get(player.name, 0.0) - now, ball.unsettled_until_s.get(player.name, 0.0) - now,
                                                   ball.down_until_s.get(player.name, 0.0) - now), 1)})
        return out

    def watch(now_s, players, ball, scoring_team) -> None:
        if now_s > max(e["fin"] for e in cases) + 1.5:
            raise Done
    cerveau._keeper, gardien.race = keeper, raced
    try:
        random.seed(sonde.AUDIT_SEED + index)
        match.simulate_match(clubs[(2 * index) % len(clubs)], clubs[(2 * index + 1) % len(clubs)], duration_minutes=90.0, observer=watch)
    except Done:
        pass
    finally:
        cerveau._keeper, gardien.race = real, race
    return [(index, e, logs[k]) for k, e in enumerate(cases)]


def main() -> None:
    with open(sys.argv[1], encoding="utf-8") as f:
        jobs = [(g["match"], [e for e in g["sorties"] if e["demi-tour"]]) for g in json.load(f)]
    jobs = [j for j in jobs if j[1]]
    with ProcessPoolExecutor(max(1, min(18, len(jobs)))) as pool:
        rows = [r for part in pool.map(play, jobs) for r in part]
    for m, e, log in rows:
        turn = next((k for k in range(1, len(log)) if log[k - 1]["état"] == "sortie" and log[k]["état"] == "placement"), None)
        again = turn is not None and any(x["état"] in ("sortie", "intervention") and x["toucheur"] == log[turn]["toucheur"] for x in log[turn + 1:])
        print(f"\nmatch {m}, {e['t'] / 60:.2f} min, {e['gardien']}, dernier {e['dernier']} : issue {e['issue']} ({e['toucheur']}), {e['parcouru']} m courus")
        if turn is None:
            print("  demi-tour non retrouvé")
            continue
        leads = [(x["adv"] if x["adv"] is not None else math.inf) - x["lui"] if x["lui"] is not None and math.isfinite(x["lui"]) else None for x in log]
        a, b = leads[turn - 1], leads[turn]
        kind = "ne trouve plus de contact" if b is None else "saut du calcul" if a is not None and abs(b - a) > JUMP_S else "devancé peu à peu"
        print(f"  {kind} ; repart ensuite : {again} ; avance {a} -> {b} s")
        for x in log[max(0, turn - 3):turn + 2]:
            print("   ", {k: v for k, v in x.items() if k not in ("vitesse",)})


if __name__ == "__main__":
    main()
