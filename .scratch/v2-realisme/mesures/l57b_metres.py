"""L57b : mètres dégagés par ballon disputé selon Heading, scènes appariées (contrat du ticket, témoin du cumul de Heading).

Un défenseur (Heading variable) et un attaquant (Heading 55), autres notes et tailles égales, sous le même ballon aérien
(9 m/s, qui retombe entre eux) ; pipeline réel `match._step_ball` (timing du saut, duel, hauteur de contact, choc) ; geste
forcé : dégagement. Mètres vers l'avant à la première retombée ; 0 si l'attaquant touche d'abord ou s'il y a faute.
Mêmes graines pour toutes les notes. Lecture : 75 contre 45 au-delà de x 1,5 : question au propriétaire.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.abspath(os.path.join(HERE, "..", "..", "..")), os.path.abspath(os.path.join(HERE, "..", "..", "..", "src"))]

import random  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
import statistics as st  # noqa: E402

from tests.scenes import player, seed_scene  # noqa: E402
from v2engine import freinage, hauteur, match  # noqa: E402
from v2engine.ball_state import BallState  # noqa: E402
from v2engine.decision import Action, clearance_point  # noqa: E402
from v2engine.geometry import Vec2  # noqa: E402

N = 3000
match._header_choice = lambda p, *a, **k: Action("clearance", 1.0, point=clearance_point(p))


def scene(heading, seed):
    rng = random.Random(seed)
    z, dx, dy = rng.uniform(2.4, 3.0), rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3)
    d = player("D", "home", 12.0, 33.7, "DC", Heading=heading)
    a = player("A", "away", 12.0, 34.3, "BU", Heading=55)
    ball = BallState(position=Vec2(12.0 + 9.0 * 0.15 + dx, 34.0 + dy), velocity=Vec2(-9.0, 0.0))
    ball.z, ball.vz, ball.last_pass_team, ball.aerial_kind = z, -4.0, "away", "centre"
    seed_scene(seed)
    for step in range(12):
        match._step_ball(ball, 0.1, [d, a], 10.0 + 0.1 * step)
        if ball.last_toucher is not None or ball.restart is not None or ball.landed:
            break
    if ball.last_toucher != "D" or ball.restart is not None:
        return ball.last_toucher, None, None
    v = ball.velocity.length()
    reach = freinage.distance_after(v, hauteur.time_to_ground(ball.z, ball.vz), airborne=True)
    return "D", reach * ball.velocity.x / v if v > 0 else 0.0, math.hypot(v, ball.vz)


NOTES = (11, 45, 55, 75, 99)


def rows(h):
    return [scene(h, i) for i in range(N)]


def main():
    out = {}
    with ProcessPoolExecutor(len(NOTES)) as pool:
        for h, got in zip(NOTES, pool.map(rows, NOTES)):
            won = [r for r in got if r[1] is not None]
            out[h] = [r[1] or 0.0 for r in got]
            print(f"Heading {h} : ballon joué en premier {100 * len(won) / N:.1f} % ; adversaire "
                  f"{100 * sum(r[0] == 'A' for r in got) / N:.1f} % ; portée vers l'avant {st.mean(r[1] for r in won):.1f} m ; "
                  f"vitesse totale {st.mean(r[2] for r in won):.1f} m/s ; mètres dégagés par ballon disputé {st.mean(out[h]):.2f}")
    for hi, lo in ((99, 11), (75, 45)):
        x, y, rng, vals = out[hi], out[lo], random.Random(20261223), []
        for _ in range(400):
            pick = rng.choices(range(N), k=N)
            vals.append(sum(x[i] for i in pick) / sum(y[i] for i in pick))
        vals.sort()
        print(f"rapport {hi} contre {lo} : x {st.mean(x) / st.mean(y):.2f} [{vals[10]:.2f} ; {vals[389]:.2f}]")


if __name__ == "__main__":
    main()
