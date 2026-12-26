"""Contrôles de `l200_sonde.py` sur des scènes à la main, sans match."""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd(), os.path.join(os.getcwd(), "src")]
import l200_sonde as s
from tests.scenes import player
from v2engine import decision, gardien
from v2engine.ball_state import BallState
from v2engine.geometry import Vec2

for note in (11, 40, 55, 62, 85, 99):
    assert math.isclose(s.error(note), decision.perception_error(player("G", poste="GK", Decisions=note), 0.0)), note
print("erreur de la sonde = `perception_error` du moteur ; k :", {n: round(0.13 * s.error(n) / s.error(55), 3) for n in (11, 40, 55, 70, 85)})


def scene(attacker_x):
    keeper = player("G", "home", 8.0, 34.0, "GK")
    ball = BallState(position=Vec2(20.0, 34.0), velocity=Vec2(0.0, 0.0), last_pass_team="away")
    return keeper, ball, [keeper, player("A", "away", attacker_x, 34.0, "BU")]


def brute(attacker_x, k):
    """Départ au premier instant, recalculé sans la sonde, tirage par tirage."""
    keeper, ball, players = scene(attacker_x)
    c = gardien.race(keeper, ball, players, False, 30.0, 0.0)
    margin = gardien.rush_margin_s(gardien.rushing_out(keeper))
    return c, [c.keeper_s + margin <= c.rival_s * math.exp(k * z) for z in s.Z]


for x in range(26, 42):
    keeper, ball, players = scene(float(x))
    probe = s.Probe(gardien.race)
    probe.watch(keeper, ball, players, False, 0.0, gardien.race(keeper, ball, players, now_s=0.0))
    e = probe.open["G"]
    for name, k in e["k"].items():
        c, goes = brute(float(x), k)
        assert [h is not None for h in e["go"][name]] == goes, (x, name)
    probe.close("G")
    b = probe.done[0]["ombre"]["55@0.13"] if probe.done else {}
    print(f"attaquant à {x - 20} m du ballon : gardien {c.keeper_s:.2f} s, attaquant {c.rival_s:.2f} s, vrai départ {gardien.race(keeper, ball, players, now_s=0.0).rush} ; à 55 : {b}")
print("décisions de la sonde = recalcul tirage par tirage, 16 scènes x 11 profils x 200 tirages")

# scène à plusieurs pas : le vrai part et court, l'ombre reste arrêtée à la place du départ, l'attaquant arrive, contact
from dataclasses import replace
from v2engine import movement
keeper, ball, players = scene(36.0)
probe, start = s.Probe(gardien.race), keeper.position
attacker = players[1]
for tick in range(60):
    now = tick * 0.1
    c = gardien.race(keeper, ball, [keeper, attacker], tick > 0, now_s=now)
    probe.watch(keeper, ball, [keeper, attacker], tick > 0, now, c)
    e = probe.open["G"]
    assert e["ghost"].position == start and e["ghost"].velocity.length() == 0.0 and e["real"] == 0.0
    if keeper.position.distance_to(ball.position) <= 0.41:
        break
    keeper = movement.step(keeper, 0.1, c.point, 1.0)
    attacker = movement.step(attacker, 0.1, ball.position, 1.0)
stayed = sum(h is None for h in e["go"]["55@0.13"]) / s.DRAWS
ghost, now = e["ghost"], tick * 0.1
alone = gardien.race(ghost, ball, [ghost, attacker], False, 30.0)
probe.close("G")
out = probe.done[0]["ombre"]["55@0.13"]
assert out["renonce"] == stayed == 0.48 and (out.get("perdu", 0.0) == stayed) is (alone.keeper_s > alone.rival_s)
print(f"plusieurs pas : le vrai touche à {now:.1f} s ; l'ombre, restée, y serait en {alone.keeper_s:.2f} s contre {alone.rival_s:.2f} s à l'attaquant ; {out}")
# un caprice sort le ballon des comptes ; une intervention ne compte pas comme départ
keeper, ball, players = scene(31.0)
probe = s.Probe(gardien.race)
probe.whims.add("G")
probe.watch(keeper, ball, players, False, 0.0, gardien.race(keeper, ball, players, now_s=0.0))
probe.close("G")
assert not probe.done and probe.count["caprice"] == 1
keeper, ball, players = scene(41.0)
probe = s.Probe(gardien.race)
probe.watch(keeper, ball, players, False, 0.0, gardien.race(keeper, ball, players, now_s=0.0), gardien.INTERVENTION)
probe.close("G")
assert not probe.done and probe.count["vrais départs lus en intervention"] == 1
print("caprice exclu, intervention ignorée")
