"""Contrôles de `l100b_ombre.py` sur des scènes à la main, sans match."""
import math
import os
import sys
from types import SimpleNamespace

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd(), os.path.join(os.getcwd(), "src")]
import l100b_ombre as o
from dataclasses import replace
from tests.scenes import player
from v2engine import gardien
from v2engine.geometry import Vec2

GOAL, STILL = Vec2(105.0, 34.0), Vec2(0.0, 0.0)


def scene(depth=9.0, ticks=12, error=STILL, down=(), states=None, away=14.0):
    """Gardien à `depth` m de sa ligne, porteur seul immobile à `away` m : la sonde seule, le « vrai » gardien = loi actuelle."""
    probe, keeper = o.Probe(), player("G", "away", 105.0 - depth, 34.0, "GK")
    holder = player("A", "home", 105.0 - away, 34.0, "BU")
    ball = SimpleNamespace(position=holder.position, holder="A", down_until_s={}, shot_in_flight=False, keeper_errors={"G": (error, 99.0)})
    probe.call = {"minute": 1.0, "look_at": ball.position, "turning": False, "posture": None}
    speeds = []
    for t in range(ticks):
        state = states[t] if states else gardien.FACE_A_FACE
        if t in down:
            ball.down_until_s["G"] = (t + 1) / 10 - 0.05
        still = t in down
        target, intensity = (keeper.position, 1.0) if still else o.order(o.NOW, state, keeper, ball.position, None, holder, error)
        moved = o.step(keeper, 0.1, target, 1.0, intensity, STILL, look_at=ball.position)
        probe.tick(keeper, moved, ball, ball.position, "A", False, 0.1, t / 10, [keeper, holder], SimpleNamespace(
            reason=f"{state} : scène", target=target, intensity=intensity), None)
        keeper = moved
        if "G" in probe.window:
            speeds.append({law: k.velocity.length() for law, k in probe.window["G"]["ombres"].items()})
    return probe, keeper, holder, ball, speeds


# 1. Contrôle : l'ombre de la loi actuelle retrouve le vrai gardien ; la loi proposée revient plus vite vers sa place
probe, keeper, holder, ball, speeds = scene()
w = probe.window["G"]["ombres"]
assert w[o.NOW].position.distance_to(keeper.position) < 1e-9
place = 105.0 - gardien.face_depth(14.0)
print(f"gardien à 9,0 m, place à {105 - place:.1f} m, 1,2 s : loi actuelle à {105 - w[o.NOW].position.x:.2f} m, proposée à {105 - w[o.WANTED].position.x:.2f} m")
assert w[o.WANTED].position.x > w[o.NOW].position.x + 1.0

# 2. À sa place, le porteur arme : petits pas dans les deux lois, presque aucun écart
probe, keeper, *_ = scene(depth=gardien.face_depth(14.0) + 1.0)
w = probe.window["G"]["ombres"]
print(f"déjà à 1 m de sa place : écart entre les deux lois {w[o.NOW].position.distance_to(w[o.WANTED].position):.2f} m")
assert w[o.NOW].position.distance_to(w[o.WANTED].position) < 0.3

# 3. L'erreur de placement n'entre que dans la loi proposée
probe, *_ = scene(depth=4.0, ticks=40, error=Vec2(0.0, 0.8))
w = probe.window["G"]["ombres"]
print(f"erreur de 0,8 m de côté, 4 s : actuelle {w[o.NOW].position.y - 34:.2f} m, proposée {w[o.WANTED].position.y - 34:.2f} m")
assert abs(w[o.NOW].position.y - 34.0) < 0.01 and w[o.WANTED].position.y - 34.0 > 0.5

# 4. Au sol : la fenêtre ouverte par un gardien au sol le garde immobile ; un plongeon en cours de fenêtre la ferme
probe, *_, speeds = scene(ticks=6, down=range(0, 6))
assert all(v == 0.0 for s in speeds for v in s.values())
probe, *_ = scene(ticks=8, down=(5,))
assert len(probe.done) == 1 and math.isclose(probe.done[0]["durée"], 0.5)
print("au sol : immobile dans les deux lois ; un plongeon ferme la fenêtre")

# 5. Origine : une scène par cause
F, P = gardien.FACE_A_FACE, gardien.PLACEMENT
row = lambda state=P, gap=5.0, sol=False, vol=False: {"état": state, "sol": sol, "vol": vol, "écart": gap, "profondeur": 3.0}  # noqa: E731
cases = {"au sol": [row(gap=1.0), row(gardien.SORTIE), row(sol=True), row(F)], "sortie": [row(gap=1.0), row(gardien.SORTIE, 0.5), row(F)],
         "avait le ballon": [row(gap=1.0), row(gardien.RELANCE), row(F)], "placement en retard": [row(gap=1.0), row(), row(F)],
         "ballon mort ou autre": [row(gap=1.0), row("ballon mort (corner), il se replace"), row(F)]}
for wanted, rows in cases.items():
    assert o.origin(rows, False) == wanted, (wanted, o.origin(rows, False))
assert o.origin([row(gap=1.0), row(gap=0.0, sol=True), row()], False) == "au sol"  # au sol, sa cible est sa position : écart nul
assert o.origin([row(gap=1.0), row(gardien.SORTIE), row(gap=0.0, vol=True), row()], False) == "sortie"
assert o.origin([row(sol=True), row(gap=1.0)], True) == "à sa place demandée, haute"
print("origines retrouvées :", ", ".join(cases), "; revenu à sa place : le passé ne compte plus")

# 6. Tir : trop sorti ou non, dépassé ou non, chance plus basse quand il est revenu
probe, keeper, holder, ball, _ = scene()
probe.on_shot(holder, GOAL, [keeper], keeper)
s = probe.shots[-1]
assert s["haut"] and s["suivi"] and not s["dépassé"] and s["origine"] == "placement en retard" and s["contrôle"] < 1e-9
assert math.isclose(s["chance"], s["chance actuelle"])
print(f"tir à 14 m, gardien à {s['profondeur']:.1f} m : chance {s['chance actuelle']:.3f}, loi proposée {s['chance proposée']:.3f}")
behind = replace(keeper, position=Vec2(90.0, 34.0))
probe.on_shot(holder, GOAL, [behind], behind)
assert probe.shots[-1]["dépassé"]

# 7. Origine lue à travers le vrai `match._step_player` (scènes du contrôle de sonde) : au sol ou tir en vol, la cible du gardien
#    est sa propre position ; ces instants ne le mettent pas « à sa place »
from v2engine import match  # noqa: E402
from v2engine.ball_state import BallState, ShotFlight  # noqa: E402


def engine_scene(ticks, down=(99.0, 99.0), flight=0):
    probe, kept = o.Probe(), (match._step_player, match.step)
    match._step_player, match.step = probe.player(kept[0]), probe.stepped(kept[1])
    try:
        keeper, holder, seen = player("G", "away", 96.0, 34.0, "GK"), player("A", "home", 91.0, 34.0, "BU"), {}
        ball = BallState(position=holder.position, velocity=STILL)
        for t in range(ticks):
            ball.holder = None if t < flight else "A"
            ball.shot_flight = ShotFlight("home", holder.position, 0.0, -1, 0.1) if t < flight else None
            if t < flight:
                ball.shot_flight.keeper_from, ball.shot_flight.keeper_velocity = Vec2(96.0, 34.0), STILL
            ball.down_until_s = {"G": down[1]} if t / 10 >= down[0] else {}
            keeper = match._step_player(keeper, ball, 0.1, t / 600, [keeper, holder], {}, seen)
    finally:
        match._step_player, match.step = kept
    rows = probe.history["G"]
    return rows, o.origin(rows, rows[-1]["profondeur"] - gardien.face_depth(14.0) > o.HIGH_M)


rows, cause = engine_scene(15, down=(0.3, 1.05))
assert any(r["sol"] and r["écart"] < 0.01 for r in rows) and cause == "au sol", cause
assert engine_scene(10, down=(0.3, 9.0))[1] == "au sol"
rows, cause = engine_scene(8, flight=3)
assert [r["vol"] for r in rows] == [True] * 3 + [False] * 5 and cause == "placement en retard", cause
print("par le vrai moteur : relevé ou encore au sol -> « au sol » ; tir en vol -> pas « à sa place »")
