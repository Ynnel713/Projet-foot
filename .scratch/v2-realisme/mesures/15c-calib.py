"""Calage de shooting.HEADER_SIGMA_FACTOR (ticket v2-realisme/15c) : même joueur (notes 60), même endroit, gardien
moyen à 1 m de sa ligne, sans défenseur : conversion d'une tête au but contre celle d'une frappe du pied. Cible :
rapport d'environ 0,5 (StatsBomb). Usage : uv run python .scratch/v2-realisme/mesures/15c-calib.py [facteurs...]"""
import sys
from dataclasses import replace
from v2engine import shooting, match, tete
from v2engine.ball_state import BallState
from v2engine.flux import seed_streams
from v2engine.geometry import PITCH_LENGTH_M, Vec2
from v2engine.decision import Action
from tests.scenes import player

N = 2000
SPOTS = [(6.0, 0.0), (8.0, 3.0), (11.0, 0.0), (11.0, 6.0), (14.0, 0.0)]


def rate(spot, header):
    d, lat = spot
    goals = 0
    for seed in range(N):
        seed_streams(seed)
        shooter = player("B", "home", PITCH_LENGTH_M - d, 34.0 + lat, "BU")
        keeper = player("G", "away", PITCH_LENGTH_M - 1.0, 34.0 + lat * 0.15, "GK")
        players = [shooter, keeper]
        ball = BallState(position=shooter.position, velocity=Vec2(0.0, 0.0))
        action = match._HeaderShot() if header else Action("shot", 1.0)
        match._execute(ball, shooter, action, players, [keeper], match._OPPONENT_GOAL["home"], keeper, 0.0, False,
                       None, [], lost=False)
        for t in range(60):
            if match._step_ball(ball, 0.1, players, 0.1 * (t + 1)) is not None:
                goals += 1
                break
            if ball.shot_flight is None and t > 0:
                break
    return goals / N


# arguments : facteur:vitesse_à_55 (vitesses 11 et 99 à -3 et +3 m/s)
pairs = [a.split(":") for a in sys.argv[1:]] or [[str(shooting.HEADER_SIGMA_FACTOR), str(tete.HEADER_SPEED_POINTS[1][1])]]
foot = {s: rate(s, False) for s in SPOTS}
print("pied", {s: round(v, 3) for s, v in foot.items()})
for f, v in pairs:
    f, v = float(f), float(v)
    shooting.HEADER_SIGMA_FACTOR = f
    tete.HEADER_SPEED_POINTS = ((11.0, v - 3.0), (55.0, v), (99.0, v + 3.0))
    head = {s: rate(s, True) for s in SPOTS}
    ratios = [head[s] / foot[s] for s in SPOTS if foot[s] > 0]
    print(f"facteur {f} vitesse {v}: tête", {s: round(v, 3) for s, v in head.items()},
          "rapport moyen", round(sum(ratios) / len(ratios), 3), "rapports", [round(r, 2) for r in ratios])
