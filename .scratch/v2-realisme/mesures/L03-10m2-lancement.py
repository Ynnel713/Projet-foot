"""Mesure de lancement du 10m2 (lot L03) : après une perte dans le jeu (le porteur change d'équipe, hors gardien et hors
remise en jeu), largeur de l'équipe qui perd (écart en largeur entre ses joueurs de champ extrêmes, même définition que
l'indicateur « largeur ») à 0, 1, 3 et 6 s, et écart apparié 3 s - 0 s. Épisode clos à la récupération, à une remise en
jeu ou à 8 s ; un instant non atteint n'est pas compté. Repères : largeur moyenne de l'équipe sans ballon hors de ces
épisodes (défense placée). Lecture seule, par l'observer du match."""
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from v2engine import match

SEED = 20260923
WINDOW_S = 8.0
MARKS = (0.0, 1.0, 3.0, 6.0)


def prog(team, x):
    return x if team == "home" else 105.0 - x


def width(players, team):
    ys = [p.position.y for p in players if p.team == team and p.poste != "GK"]
    return max(ys) - min(ys)


def one(k):
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    random.seed(SEED + k)
    home, away = clubs[(2 * k) % len(clubs)], clubs[(2 * k + 1) % len(clubs)]
    st = {"owner": None, "ep": None}
    done, placed = [], []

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
            st["ep"] = {"team": lost, "t0": now_s, "snap": {}, "own_half": prog(lost, ball.position.x) < 52.5}
        if holder is not None:
            st["owner"] = holder.team
        ep = st["ep"]
        if ep is not None:
            el = now_s - ep["t0"]
            if el > WINDOW_S or (holder is not None and holder.team == ep["team"]):
                close()
                ep = None
        if ep is None:
            if holder is not None and holder.poste != "GK":  # repère : équipe sans ballon hors transition
                placed.append(width(players, "away" if holder.team == "home" else "home"))
            return
        el = now_s - ep["t0"]
        for mark in MARKS:
            if mark not in ep["snap"] and el >= mark:
                ep["snap"][mark] = width(players, ep["team"])

    match.simulate_match(home, away, observer=obs)
    return done, statistics.fmean(placed) if placed else None


def report(eps, label):
    print(f"{label} : {len(eps)} pertes")
    for mark in MARKS:
        s = [e["snap"][mark] for e in eps if mark in e["snap"]]
        print(f"  à {mark:.0f} s ({len(s)} en cours) : largeur moyenne {statistics.fmean(s):.2f} m, "
              f"erreur type {statistics.stdev(s) / len(s) ** 0.5:.3f}")
    d = [e["snap"][3.0] - e["snap"][0.0] for e in eps if 3.0 in e["snap"]]
    print(f"  écart apparié 3 s - 0 s : {statistics.fmean(d):+.2f} m, erreur type {statistics.stdev(d) / len(d) ** 0.5:.3f} "
          f"({len(d)} pertes)")


if __name__ == "__main__":
    n = int(sys.argv[1])
    eps, placed = [], []
    with ProcessPoolExecutor(min(n, 19)) as ex:
        for d, p in ex.map(one, range(n)):
            eps.extend(d)
            if p is not None:
                placed.append(p)
    print(f"{n} matchs, {len(eps) / n:.1f} pertes dans le jeu par match")
    report(eps, "toutes les pertes")
    report([e for e in eps if e["own_half"]], "pertes dans son camp")
    report([e for e in eps if not e["own_half"]], "pertes dans le camp adverse")
    print(f"repère, largeur sans ballon hors transition : {statistics.fmean(placed):.2f} m")
