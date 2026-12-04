"""Mesure de lancement du 10m3 : après une perte dans le jeu dans son camp (ballon à moins de 52,5 m de son but), nombre
de joueurs de champ de l'équipe qui perd derrière le ballon (plus près de leur but que lui, en x) à 0, 2 et 5 s, et
part des joueurs devant le ballon à la perte qui sont repassés derrière lui à 5 s. Épisode clos à la récupération, à une
remise en jeu ou à 8 s ; un instant non atteint n'est pas compté. Lecture seule, par l'observer du match."""
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from v2engine import match

SEED = 20260923
WINDOW_S = 8.0
MARKS = (0.0, 2.0, 5.0)


def prog(team, x):
    return x if team == "home" else 105.0 - x


def one(k):
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    random.seed(SEED + k)
    home, away = clubs[(2 * k) % len(clubs)], clubs[(2 * k + 1) % len(clubs)]
    st = {"owner": None, "ep": None}
    done = []

    def close():
        done.append(st["ep"])
        st["ep"] = None

    def obs(now_s, players, ball, scoring):
        if scoring or ball.restart is not None:
            if st["ep"]:
                close()
            st["owner"] = ball.restart.team if ball.restart is not None else None
            return
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        if holder is not None and st["owner"] is not None and holder.team != st["owner"] and holder.poste != "GK":
            if st["ep"]:
                close()
            lost = st["owner"]
            if prog(lost, ball.position.x) < 52.5:
                st["ep"] = {"team": lost, "t0": now_s, "snap": {}, "ahead0": None}
        if holder is not None:
            st["owner"] = holder.team
        ep = st["ep"]
        if ep is None:
            return
        el = now_s - ep["t0"]
        if el > WINDOW_S or (holder is not None and holder.team == ep["team"]):
            close()
            return
        own = [p for p in players if p.team == ep["team"] and p.poste != "GK"]
        b = prog(ep["team"], ball.position.x)
        for mark in MARKS:
            if mark not in ep["snap"] and el >= mark:
                behind = {p.name for p in own if prog(ep["team"], p.position.x) < b}
                ep["snap"][mark] = behind
                if mark == 0.0:
                    ep["ahead0"] = {p.name for p in own} - behind

    match.simulate_match(home, away, observer=obs)
    return done


if __name__ == "__main__":
    n = int(sys.argv[1])
    eps = []
    with ProcessPoolExecutor(min(n, 19)) as ex:
        for d in ex.map(one, range(n)):
            eps.extend(d)
    print(f"pertes dans le jeu dans son camp : {len(eps)} ({len(eps) / n:.1f} par match)")
    for mark in MARKS:
        s = [len(e["snap"][mark]) for e in eps if mark in e["snap"]]
        print(f"à {mark:.0f} s ({len(s)} pertes encore en cours) : derrière le ballon, moyenne {statistics.fmean(s):.2f}, "
              f"médiane {statistics.median(s):.1f}, erreur type {statistics.stdev(s) / len(s) ** 0.5:.3f}")
    both = [e for e in eps if 5.0 in e["snap"] and e["ahead0"]]
    ahead = sum(len(e["ahead0"]) for e in both)
    back = sum(len(e["ahead0"] & e["snap"][5.0]) for e in both)
    print(f"devant le ballon à la perte, repassés derrière à 5 s : {back}/{ahead} ({back / max(ahead, 1):.0%}), "
          f"sur {len(both)} pertes encore en cours à 5 s")