"""Contrôles de `l100b_sonde.py` sur des scènes à la main, sans match."""
import math
import os
import random
import sys
from types import SimpleNamespace

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd(), os.path.join(os.getcwd(), "src")]
import l100b_sonde as s
from dataclasses import replace
from tests.scenes import player
from v2engine import gardien, movement, shooting
from v2engine.geometry import Vec2

GOAL = Vec2(105.0, 34.0)
keeper0 = player("G", "away", 101.0, 34.0, "GK")

# 1. Q2 : un gardien posé à sa place plus une erreur donne une pente de 1 ; sans l'erreur, 0 ; à moitié corrigée, 0,5
rng = random.Random(3)
for kept in (1.0, 0.5, 0.0):
    pairs = []
    for _ in range(400):
        shot = Vec2(105.0 - rng.uniform(8, 22), 34.0 + rng.uniform(-10, 10))
        place, error = gardien.bisector_point(keeper0, shot), Vec2(rng.uniform(-0.8, 0.8), rng.uniform(-0.8, 0.8))
        direction = gardien.bisector_direction(shot, GOAL)
        pairs.append((s.lateral(direction, error), s.lateral(direction, place + error * kept - shot)))
    assert math.isclose(s.slope(pairs), kept, abs_tol=1e-6), (kept, s.slope(pairs))
print("Q2 : pente retrouvée pour une erreur gardée à 100, 50 et 0 %")

# 2. Q1 : la meilleure place est vraiment atteignable (rejouée au pas du moteur) et aucune place de la grille ne fait mieux
for x, seconds in ((91.0, 0.3), (91.0, 0.6), (91.0, 1.2), (89.0, 0.6), (97.0, 0.6)):
    shooter = player("A", "home", x, 34.0, "BU")
    real = shooting.physical_shot_chance(shooter, GOAL, keeper0, [keeper0], [])
    (chance, spot), _ = s.best_place(keeper0, seconds, shooter, GOAL, keeper0, [keeper0], [])
    runner, closest, elapsed = keeper0, keeper0.position.distance_to(spot), 0.0
    while elapsed < seconds + 0.1 - 1e-9:
        runner = movement.step(runner, 0.1, spot, 1.0)
        elapsed += 0.1
        closest = min(closest, runner.position.distance_to(spot))
    assert chance <= real + 1e-9
    print(f"tireur à {105 - x:.0f} m, {seconds} s : vraie place 4,0 m {real:.3f} ; meilleure à {105 - spot.x:.1f} m "
          f"(déplacement {keeper0.position.distance_to(spot):.1f} m) {chance:.3f} ; rejoué au moteur, passe à {closest:.2f} m")

# 3. Épisodes : 5 instants, une coupure, 3 instants ; un tir au 3e instant du second ; un autre porteur ouvre un épisode
probe = s.Probe()
shooter = player("A", "home", 91.0, 34.0, "BU")
read, face = probe.read(lambda *a: True), probe.face(lambda *a: True)
state = {out: probe.state(lambda *a, out=out: out) for out in (gardien.FACE_A_FACE, gardien.PLACEMENT)}
ball = SimpleNamespace(keeper_errors={"G": (Vec2(0.0, 0.5), 9.0)})
script = [(t / 10, gardien.FACE_A_FACE if t < 5 or t >= 7 else gardien.PLACEMENT) for t in range(10)]
for now, out in script:
    read(keeper0, ball, now)
    face(keeper0, shooter, [keeper0, shooter])
    state[out](keeper0)
probe.on_shot(shooter, GOAL, [keeper0], keeper0)
shot = probe.shots[-1]
assert probe.episodes == [0.5] and math.isclose(shot["durée"], 0.9) and math.isclose(shot["continu"], 0.2) and shot["suivi"] and shot["face"]
assert math.isclose(shot["erreur de côté"], 0.5) and math.isclose(shot["de côté"], 0.0, abs_tol=1e-9)
near = player("D", "away", 91.0, 35.0, "DC")
probe.on_shot(shooter, GOAL, [keeper0, near], keeper0)
assert not probe.shots[-1]["face"] and "utile" not in probe.shots[-1]
other = player("B", "home", 92.0, 34.0, "BU")
read(keeper0, ball, 1.0), face(keeper0, other, [keeper0, other]), state[gardien.FACE_A_FACE](keeper0)
assert probe.episodes == [0.5, 0.3]
assert probe.window["G"]["holder"] == "B" and probe.window["G"]["first"] == 1.0
print("épisodes de 0,5 et 0,3 s, tir à 0,9 s du premier instant et 0,2 s de la reprise, tir pressé écarté, changement de porteur : justes")

# 4. Q1 : une coupure d'un seul pas, même porteur, ne raccourcit pas la fenêtre (relecture de sonde du 27/12/2026, D2)
found = []
for cut in (None, 8):
    probe = s.Probe()
    read, face = probe.read(lambda *a: True), probe.face(lambda *a: True)
    for t in range(10):
        read(keeper0, ball, t / 10), face(keeper0, shooter, [keeper0, shooter])
        probe.state(lambda *a, t=t: gardien.PLACEMENT if t == cut else gardien.FACE_A_FACE)(keeper0)
    probe.on_shot(shooter, GOAL, [keeper0], keeper0)
    found.append(probe.shots[-1])
assert math.isclose(found[0]["durée"], 0.9) and math.isclose(found[1]["durée"], 0.9) and found[0]["meilleure"] == found[1]["meilleure"]
assert found[1]["continu"] < 0.05 and found[0]["meilleure"] < found[0]["chance"]
print(f"coupure d'un pas : fenêtre 0,9 s dans les deux cas, chance {found[0]['chance']:.3f} -> {found[0]['meilleure']:.3f}")

# 5. Q1 : la place retenue pour un cas utile est à 1 m ou plus, et la meilleure de celles-là
_, (chance, spot) = s.best_place(keeper0, 1.0, shooter, GOAL, keeper0, [keeper0], [])
assert spot.distance_to(keeper0.position) >= s.AWAY_M

# 6. Q3 : vrai arrêt du moteur, en plongeon, ballon haut puis bas ; et ballon haut sur lui, sans plongeon
from v2engine import hauteur, match, portee
from v2engine.ball_state import BallState, ShotFlight
from v2engine.trace import ShotEvent
for label, aside, z0, elapsed, wanted in (("plongeon haut", 1.8, 1.75, 0.55, True), ("plongeon bas", 1.8, 0.50, 0.55, False),
                                          ("haut, sur lui", 0.0, 1.75, 0.55, False)):
    keeper = replace(player("G", "away", 101.0, 34.0, "GK"), height_m=1.90)  # neuf : un arrêt déplace le gardien
    probe, at = s.Probe(), Vec2(101.0, 34.0 + aside)
    flight = ShotFlight("home", Vec2(87.0, at.y), 0.0, 0, on_target=True, keeper_at_m=14.0, elapsed_s=elapsed)
    flight.keeper_from = keeper.position
    shots = [ShotEvent(0.0, "home", "B", 87.0, at.y, 0.3, shooting.FLYING, "passe au sol")]
    flying = BallState(position=Vec2(98.0, at.y), velocity=Vec2(30.0, 0.0), z=z0, vz=0.0)
    step = hauteur.step_height
    saved = probe.reaches(match._keeper_reaches, step)(flying, flight, flying.position, at, 0.1, [keeper], 0.0, shots)
    a = probe.saves[0]
    assert saved and hauteur.step_height is step and math.isclose(a["z"], z0 - 0.5 * 9.81 * 0.01, abs_tol=2e-3), a
    assert math.isclose(a["épaule"], 0.818 * 1.90) and s.high_dive(a) is wanted, (label, a)
    print(f"{label} : arrêt « {a['réaction']} », ballon à {a['z']:.2f} m, épaule à {a['épaule']:.2f} m, compté : {wanted}")
