"""`L100a1` : le contact du plongeon cherché sur 5 points du pas donne-t-il la même décision que sur 200 ? Situations tirées au
hasard autour de la limite de portée (gardien à 0,5 à 4 m, porteur jusqu'à 10 m/s, touche en cours ou non). Aucun match."""
import math
import os
import random
import sys
from collections import Counter
from dataclasses import replace

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]
from tests.scenes import player  # noqa: E402
from v2engine import conduite, match  # noqa: E402
from v2engine.ball_state import BallState  # noqa: E402
from v2engine.geometry import Vec2  # noqa: E402

rng, tally, gaps = random.Random(20260923), Counter(), []
keeper0 = player("Gardien", "away", 97.0, 34.0, "GK", **{"One_on_Ones": 70, "Agility": 70})
for _ in range(20000):
    angle, distance, speed, way = rng.uniform(0, 6.283), rng.uniform(0.5, 4.0), rng.uniform(0.0, 10.0), rng.uniform(0, 6.283)
    end = Vec2(keeper0.position.x + distance * math.cos(angle), 34.0 + distance * math.sin(angle))
    move = Vec2(speed * math.cos(way), speed * math.sin(way))
    holder = replace(player("Porteur", "home", end.x - 0.4, end.y, "BU"), velocity=move)
    ball = BallState(position=end, velocity=Vec2(0.0, 0.0), holder="Porteur", next_decision_s=99.0)
    if rng.random() < 0.4:
        ball.touch = conduite.Touch(**{**{f: None for f in conduite.Touch.__dataclass_fields__}, "carrier": "Porteur", "start_s": 10.0 - rng.uniform(0.1, 0.8)})
    got = []
    for samples in (5, 200):
        match._DIVE_SAMPLES = samples
        got.append(match._dive_contact(ball, holder, keeper0, end - move * 0.1, 0.1, 10.0))
    kind = "même décision" if (got[0] is None) == (got[1] is None) else "décision différente"
    tally[kind, "contact" if got[1] is not None else "hors de portée"] += 1
    if None not in got:
        gaps.append(got[0].distance_to(got[1]))
print(dict(tally))
print(f"écart du point de contact (m) : moyen {sum(gaps) / len(gaps):.3f}, plus grand {max(gaps):.3f}")
