r"""`L101` : le gardien touche-t-il le ballon qu'il a jugé prenable ? Courses isolées (gardien, ballon, aucun autre joueur), lois du moteur
(`gardien.race`, `movement.step`, vol du ballon), sans match ni tirage du moteur. Depuis le dossier du moteur : ... l101_course.py [courses]"""
import math
import os
import random
import statistics
import sys
from collections import Counter
from dataclasses import replace

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]
from tests.scenes import player  # noqa: E402
from v2engine import anticipation, gardien, portee  # noqa: E402
from v2engine.ball_state import BallState  # noqa: E402
from v2engine.geometry import Vec2  # noqa: E402
from v2engine.movement import accel_tau_s, reachable_speed_mps, step  # noqa: E402

DT = 0.1


def engine_aim(keeper, course):  # exécution d'aujourd'hui (`cerveau._keeper`) : droit vers le point
    to_point = course.point - keeper.position
    return course.point, to_point.normalized() * reachable_speed_mps(keeper) if course.passing else Vec2(0.0, 0.0)


def lead_aim(keeper, course):  # élan compensé : la direction que suppose le calcul du premier contact (`movement._gap_m`)
    if not course.passing:
        return engine_aim(keeper, course)
    tau = accel_tau_s(keeper.acceleration)
    gain = tau * (1.0 - math.exp(-course.keeper_s / tau))
    aim = course.point - keeper.position - keeper.velocity * gain
    if aim.length() < 1e-6:
        return engine_aim(keeper, course)
    return keeper.position + aim, aim.normalized() * reachable_speed_mps(keeper)


def center_aim(keeper, course):  # sans course « lancée » : il s'arrête au point
    return course.point, Vec2(0.0, 0.0)


def run(aim, keeper, ball) -> tuple[str, float]:
    """Issue de la course : touché, manqué (le calcul le fait repartir en arrière), et retard sur la première promesse (s)."""
    keeper, ball, first, previous, turns = replace(keeper), replace(ball), None, None, 0
    for k in range(80):
        track = anticipation.ball_track(ball)
        course = gardien.race(keeper, ball, [keeper], engaged=True)
        if first is None:
            first = course.keeper_s
        if math.isinf(course.keeper_s):
            return "perdu", 9.0
        if previous is not None and course.keeper_s > previous - DT + 0.3:
            turns += 1
        previous = course.keeper_s
        target, velocity = aim(keeper, course)
        before, start, start_z = keeper.position, ball.position, ball.z
        keeper = step(keeper, DT, target, 1.0, target_velocity=velocity, look_at=ball.position)
        if len(track.points) > 1:
            ball.position, ball.z = track.points[1][1], track.points[1][2]
            from v2engine import freinage, hauteur
            flying, z, vz = ball.z > 0.0 or ball.vz > 0.0, start_z, ball.vz
            height = hauteur.step_height(z, vz, DT)
            ball.velocity, ball.vz = freinage.step_velocity(ball.velocity, DT, flying or z > 0.0) * height.horizontal_keep, height.vz
        r0, r1 = start - before, ball.position - keeper.position
        seg = r1 - r0
        length2 = seg.x * seg.x + seg.y * seg.y
        share = 0.0 if length2 < 1e-12 else min(1.0, max(0.0, -(r0.x * seg.x + r0.y * seg.y) / length2))
        if (r0 + seg * share).length() <= portee.CONTROL_RADIUS_M and start_z + share * (ball.z - start_z) <= portee.player_ceiling_m(keeper, ball.position):
            late = (k + share) * DT - first
            return ("touché" if turns == 0 else "touché après un saut"), late
    return "perdu", 9.0


def scenes(n: int, air: bool = False):
    rng = random.Random(101)
    while n:
        keeper = replace(player("G", "home", rng.uniform(3, 16), rng.uniform(26, 42), "GK"), velocity=Vec2(rng.uniform(-3, 5), rng.uniform(-4, 4)))
        start, aim = Vec2(rng.uniform(28, 55), rng.uniform(10, 58)), Vec2(rng.uniform(4, 28), rng.uniform(20, 48))
        ball = BallState(position=start, velocity=(aim - start).normalized() * rng.uniform(9, 19), released_by="P", last_pass_team="away", vz=rng.uniform(5, 11) if air else 0.0)
        course = gardien.race(keeper, ball, [keeper])
        if course.rush and course.point.distance_to(keeper.position) > 4.0:
            n -= 1
            yield keeper, ball


def main() -> None:
    for air in (False, True):
        print("ballons en l'air" if air else "ballons au sol")
        compare(list(scenes(int(sys.argv[1]) if len(sys.argv) > 1 else 400, air)))


def compare(cases: list) -> None:
    for name, aim in (("droit au point (moteur)", engine_aim), ("élan compensé", lead_aim), ("arrêt au point", center_aim)):
        out = [run(aim, *c) for c in cases]
        count, late = Counter(o[0] for o in out), [o[1] for o in out if o[0] != "perdu"]
        print(f"{name:26s} {dict(count)} ; retard médian {statistics.median(late):.2f} s, 95e centile {sorted(late)[int(0.95 * len(late))]:.2f} s")


if __name__ == "__main__":
    main()
