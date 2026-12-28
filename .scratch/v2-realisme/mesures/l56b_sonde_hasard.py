"""Contrôle de B1 : scènes tirées au hasard (gardien sorti, attaquant, défenseurs), ancien et nouveau moteur ; tout écart d'état doit naître
dans une scène que le relevé du nouveau moteur dit « concernée ». Écrit d'après la scène du contrôleur de sonde (28/12/2026).
  python l56b_sonde_hasard.py jouer N SORTIE.json (depuis la racine du moteur)     python l56b_sonde_hasard.py lire ANCIEN.json NOUVEAU.json"""
import hashlib
import json
import os
import random
import sys

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src"), os.path.dirname(os.path.abspath(__file__))]
if sys.argv[1] == "lire":
    a, b = (json.load(open(p, encoding="utf-8")) for p in sys.argv[2:4])
    changed = [i for i, (x, y) in enumerate(zip(a, b, strict=True)) if x[0] != y[0]]
    print(f"{len(a)} scènes, états différents {len(changed)}, dont non vus par le relevé du nouveau moteur "
          f"{sum(not b[i][1] for i in changed)}, de l'ancien {sum(not a[i][1] for i in changed)} ; scènes non concernées {sum(not y[1] for y in b)}")
    raise SystemExit
import l56b_sonde  # noqa: E402
from v2engine import flux, match  # noqa: E402
from v2engine.ball_state import BallState  # noqa: E402
from v2engine.geometry import Vec2  # noqa: E402
from v2engine.movement import PlayerState  # noqa: E402


def make(name, team, poste, x, y, height):
    at = Vec2(x, y)
    return PlayerState(name=name, team=team, poste=poste, position=at, velocity=Vec2(0.0, 0.0), pace=60, acceleration=60, stamina=60,
                       home_target=at, attributes={"Heading": 60}, height_m=height)


rows = []
for i in range(int(sys.argv[2])):
    r = random.Random(i)
    near = lambda: (80 + r.uniform(-0.8, 0.8), 34 + r.uniform(-0.8, 0.8))  # noqa: E731
    far = (80 + r.uniform(-6, 6), 34 + r.uniform(-6, 6))
    players = [make("A", "home", "BU", *near(), r.uniform(1.7, 2.0)), make("D", "away", "DC", *near(), r.uniform(1.7, 2.0)),
               make("K", "away", "GK", *(far if i % 5 == 0 else near()), r.uniform(1.75, 2.02)), make("M", "home", "MC", 75.0, 40.0, 1.8),
               make("G", "home", "GK", 3.0, 34.0, 1.9)]
    if i % 2:
        players[1].position = Vec2(60.0, 10.0)
    flux.seed_streams(i)
    ball = BallState(position=Vec2(79.3, 34.0), velocity=Vec2(8.0, 0.0))
    ball.z, ball.vz, ball.last_toucher, ball.released_by = r.uniform(1.6, 2.7), r.uniform(-5, 4), "M", "M"
    probe, duels, heads = l56b_sonde.Probe(), [], []
    probe.install(True)
    try:
        match._step_ball(ball, match.TICK_SECONDS, players, 0.1, headers=heads, shots=[], fouls=[], aerial_duels=duels, aerial_challenges=[],
                         restarts=[], offsides=[])
    finally:
        probe.install(False)
    state = repr([(n, v.getstate()) for n, v in sorted(vars(flux).items()) if isinstance(v, random.Random)]) + repr(
        (ball.position, ball.velocity, ball.z, ball.vz, sorted(ball.jump_timing.items()), ball.last_toucher, ball.holder, duels, heads))
    rows.append([hashlib.sha256(state.encode()).hexdigest()[:16], bool(+probe.out or +probe.reads)])
json.dump(rows, open(sys.argv[3], "w", encoding="utf-8"))
