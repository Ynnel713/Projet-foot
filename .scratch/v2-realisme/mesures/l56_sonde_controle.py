"""Contrôle du relevé du L56 en scène : gardien sorti de sa surface, une scène par catégorie ; même état complet de tous les flux, mêmes sauts et
même ballon avec et sans relevé (200 graines par scène). Lancer depuis la racine du moteur."""
import os
import random
import sys
from collections import Counter

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src"), os.path.dirname(os.path.abspath(__file__))]
import l56_sonde  # noqa: E402
from v2engine import flux, match  # noqa: E402
from v2engine.ball_state import BallState  # noqa: E402
from v2engine.geometry import Vec2  # noqa: E402
from v2engine.movement import PlayerState  # noqa: E402


def states():
    """État complet de chaque flux : `random()` seul ne verrait pas un `gauss` de trop (il tire par paires)."""
    return {n: v.getstate() for n, v in vars(flux).items() if isinstance(v, random.Random)}


def make(name, team, poste, x, y, height=1.85):
    at = Vec2(x, y)
    return PlayerState(name=name, team=team, poste=poste, position=at, velocity=Vec2(0.0, 0.0), pace=60, acceleration=60, stamina=60,
                       home_target=at, attributes={"Heading": 60}, height_m=height)


def run(on, seed, attacker, keeper, z):
    players = [make("A", "home", "BU", *attacker), make("K", "away", "GK", *keeper), make("D", "away", "DC", 60.0, 10.0),
               make("M", "home", "MC", 75.0, 40.0), make("G", "home", "GK", 3.0, 34.0)]
    flux.seed_streams(seed)
    ball = BallState(position=Vec2(79.3, 34.0), velocity=Vec2(8.0, 0.0))
    ball.z, ball.vz, ball.last_toucher, ball.released_by = z, -1.0, "M", "M"
    probe = l56_sonde.Probe()
    probe.duels, probe.challenges = [], []
    probe.install(on)
    try:
        for k in range(1, 4):
            match._step_ball(ball, match.TICK_SECONDS, players, k * match.TICK_SECONDS, headers=[], shots=[], fouls=[], aerial_duels=probe.duels,
                             aerial_challenges=probe.challenges, restarts=[], offsides=[])
            if ball.last_toucher != "M":
                break
    finally:
        probe.install(False)
    return (states(), dict(ball.jump_timing), repr((ball.position, ball.velocity, ball.z, ball.vz))), probe.out


for name, attacker, keeper, z in (("il touche le premier", (80.9, 34.0), (80.0, 34.0), 2.2),
                                  ("au duel, à hauteur", (80.0, 34.0), (80.1, 34.75), 2.2),
                                  ("au duel, dessous", (80.0, 34.0, 2.02), (80.1, 34.75, 1.75), 2.5)):
    seen, same = Counter(), 0
    for seed in range(200):
        bare, spied = run(False, seed, attacker, keeper, z), run(True, seed, attacker, keeper, z)
        same += bare[0] == spied[0]
        seen += spied[1]
    print(f"{name} : identiques avec et sans relevé {same} sur 200 ; comptés {dict(seen)}")
