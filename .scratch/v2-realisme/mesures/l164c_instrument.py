r"""Instrument du `L164c` (dette D-54) : temps minimal pour passer EXACTEMENT par un point sous les limites réelles de
`movement.step` (montée en vitesse, freinage et virage selon Agility, réserves), sans poursuite ni rayon d'arrêt.

Principe : le joueur garde une direction visée constante θ (cible toujours 200 m devant lui dans cette direction : la loi
d'arrivée ne freine jamais). La famille des courses à θ constant couvre le plan ; l'écart signé au plus proche passage
change de signe quand la course passe par le point : θ est résolu par bissection, le temps lu est celui du passage. Rien
ne dépend d'un rayon (défaut des deux références du `L164a`, DEC-208 et DEC-209). C'est un majorant du temps minimal
vrai ; l'autotest mesure ce que gagne une course en deux directions.

  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l164c_instrument.py      (autotest, environ 15 s)"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
sys.path.insert(1, os.path.abspath(os.path.join(HERE, "..", "..", "..", "src")))

import scripts.processus  # noqa: E402,F401  (en premier : un seul fil de calcul numérique, L159)

import math  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from dataclasses import replace  # noqa: E402

from v2engine import movement  # noqa: E402
from v2engine.condition import effective_rating  # noqa: E402
from v2engine.geometry import Vec2  # noqa: E402
from v2engine.movement import accel_tau_s, reachable_speed_mps, time_to_reach_s  # noqa: E402

DT_S = 0.05  # pas de l'instrument
HEADINGS = 36  # balayage des directions avant la bissection
AIM_M = 200.0
NEAR_M = 4.0  # sous cette distance, le contrôle du rayon essaie aussi tout le tour
MISS_M = 0.02  # contrôle interne : la course résolue passe à moins de 2 cm du point, sinon elle est rejetée


CENTRE = Vec2(52.5, 34.0)


def _advance(state, u: Vec2, dt: float, look_at: Vec2 | None = None, point: Vec2 | None = None):
    """Un pas de `step` vers `u`, hors bornes du terrain (le joueur est recentré avant le pas). `look_at` : le ballon, que
    son corps regarde ; le choix de se retourner (`faces_run`) lit alors la vraie distance au `point`, pas `AIM_M`."""
    offset = state.position - CENTRE
    start = replace(state, position=CENTRE)
    if look_at is None:
        moved = movement.step(start, dt, CENTRE + u * AIM_M, 0.0)
    else:
        real, aim = movement.faces_run, point - offset
        movement.faces_run = lambda was, speed, _, look, at, *rest: real(was, speed, aim - at, look, at, *rest)
        try:
            moved = movement.step(start, dt, CENTRE + u * AIM_M, 0.0, look_at=look_at - offset)
        finally:
            movement.faces_run = real
    return replace(moved, position=moved.position + offset)


def _passage(state, point: Vec2, theta: float, dt: float, horizon: float, look_at: Vec2 | None = None) -> tuple:
    """(écart signé, instant) du plus proche passage au point de la course à direction visée `theta`. Arrêt dès que la
    vitesse et la direction visée s'éloignent toutes deux du point : il ne s'en rapprochera plus."""
    u, t, best = Vec2(math.cos(theta), math.sin(theta)), 0.0, (math.inf, 0.0, 0.0)
    while t < horizon:
        after = _advance(state, u, dt, look_at, point)
        a, d = state.position, after.position - state.position
        square = d.x * d.x + d.y * d.y
        f = 0.0 if square == 0.0 else max(0.0, min(1.0, ((point.x - a.x) * d.x + (point.y - a.y) * d.y) / square))
        e = point - (a + d * f)
        gap = e.length()
        if gap < best[0]:
            best = (gap, math.copysign(gap, d.x * e.y - d.y * e.x), t + f * dt)
        state, t = after, t + dt
        left, v = point - state.position, state.velocity
        if left.x * u.x + left.y * u.y < 0.0 and left.x * v.x + left.y * v.y < 0.0 and v.x * u.x + v.y * u.y > 0.0:
            break
    return best[1], best[2]


FINER = ((0.05, 180), (0.02, 360))  # balayages de repli : (pas, directions)


def reference_s(state, point: Vec2, dt: float = DT_S, headings: int = HEADINGS,
                look_at: Vec2 | None = None) -> float | None:
    """Temps minimal (s) pour passer par `point` ; balayage plus fin si le premier ne trouve rien (fenêtre étroite d'un
    joueur très rapide près du point) ; `None` si aucune direction n'y passe avant l'horizon (compté « non résolu »)."""
    for step_s, count in ((dt, headings), *FINER):
        found = _solutions(state, point, step_s, count, look_at)
        if found:
            return min(found)[0]
    return None


def reference_within_s(state, point: Vec2, radius: float, dt: float = DT_S) -> float | None:
    """Contrôle de D-54 : premier instant où une course à direction constante entre à `radius` du point. Directions
    essayées : celles qui passent par le point et leurs voisines (jusqu'au bord du disque), et tout le tour s'il est
    proche (moins de `NEAR_M`)."""
    distance = state.position.distance_to(point)
    if distance <= radius:
        return 0.0
    through = _solutions(state, point, dt, HEADINGS) or _solutions(state, point, *FINER[0])
    spread = min(math.pi / HEADINGS, radius / distance)
    thetas = [theta + spread * k / 4.0 for _, theta in through for k in range(-4, 5)]
    if distance < NEAR_M:
        thetas += [2.0 * math.pi * i / HEADINGS for i in range(HEADINGS)]
    best, limit = None, time_to_reach_s(state, point) + 3.0
    for theta in thetas:
        u, now, t = Vec2(math.cos(theta), math.sin(theta)), state, 0.0
        while t < limit:
            after = _advance(now, u, dt)
            a, d = now.position - point, after.position - now.position
            square, b = d.x * d.x + d.y * d.y, a.x * d.x + a.y * d.y
            root = b * b - square * (a.x * a.x + a.y * a.y - radius * radius)
            if square > 0.0 and root >= 0.0 and 0.0 <= (-b - math.sqrt(root)) / square <= 1.0:
                best = limit = t + dt * (-b - math.sqrt(root)) / square
                break
            now, t = after, t + dt
    return best


def _solutions(state, point: Vec2, dt: float, headings: int, look_at: Vec2 | None = None) -> list[tuple[float, float]]:
    """(instant, direction visée) de chaque course à direction constante qui passe par le point."""
    horizon = time_to_reach_s(state, point) + 3.0
    thetas = [2.0 * math.pi * i / headings for i in range(headings + 1)]
    gaps = [_passage(state, point, theta, dt, horizon, look_at) for theta in thetas]
    found = []
    for i in range(headings):
        low, high, sign = thetas[i], thetas[i + 1], gaps[i][0]
        if sign * gaps[i + 1][0] > 0.0:
            continue
        for _ in range(14):  # 10 degrés / 2^14 : moins de 1 mm à 25 m
            middle = 0.5 * (low + high)
            gap = _passage(state, point, middle, dt, horizon, look_at)
            if sign * gap[0] <= 0.0:
                high = middle
            else:
                low, sign = middle, gap[0]
        if abs(gap[0]) <= MISS_M:
            found.append((gap[1], middle))
    return found


def law_brake_s(state, point: Vec2) -> float:
    """Loi B : la part de l'élan contraire au point est d'abord freinée (freinage selon Agility, `decel_max_mps2`, temps
    et chemin parcouru comptés), puis loi A. Égale à la loi A si l'élan n'est pas contraire."""
    to_point = point - state.position
    length = to_point.length()
    if length < 1e-9:
        return 0.0
    u = to_point * (1.0 / length)
    along = state.velocity.x * u.x + state.velocity.y * u.y
    if along >= 0.0:
        return law_disk_s(state, point)
    brake_s = -along / movement.decel_max_mps2(effective_rating(state, "Agility"))
    side = state.velocity - u * along
    turned = replace(state, position=state.position + u * (0.5 * along * brake_s) + side * brake_s, velocity=side)
    return brake_s + law_disk_s(turned, point)


def law_disk_s(state, point: Vec2) -> float:
    """Loi A : premier instant où le point entre dans le disque atteignable (centre x + v·g, rayon vmax·(T − g),
    g = τ·(1 − e^(−T/τ))). Égale à `time_to_reach_s` si l'élan est nul ou droit vers le point. Sans pas fixe (réserve A1
    du `L164c1`, corrigée au `L164c2`) : voir `first_pass_s`."""
    to_point = point - state.position
    length = to_point.length()
    if length < 1e-9:
        return 0.0
    v = state.velocity
    return first_pass_s((v.x * to_point.x + v.y * to_point.y) / length, abs(v.x * to_point.y - v.y * to_point.x) / length,
                        length, reachable_speed_mps(state), accel_tau_s(state.acceleration))


def first_pass_s(along: float, side: float, length: float, vmax: float, tau: float) -> float:
    """Premier passage exact. Le temps d'une course droite dans une direction fixe minore le temps de la loi A (écart au
    point projeté sur cette direction) et lui est tangent si la direction va du centre du disque au point : on part de la
    course droite vers le point, puis on refait la direction, sans jamais dépasser le premier passage."""
    t = _straight_s(along, vmax, tau, length)
    while side > 0.0:
        g = tau * (1.0 - math.exp(-t / tau))
        x, y = length - along * g, side * g
        gap = math.hypot(x, y)
        if gap <= vmax * (t - g):
            break
        after = _straight_s((along * x - side * y) / gap, vmax, tau, length * x / gap)
        if after - t < 1e-12:  # précision de Newton
            break
        t = after
    return t


def _straight_s(v0: float, vmax: float, tau: float, distance: float) -> float:
    """`movement.time_to_cover_s`, vitesse de départ et distance négatives comprises."""
    t = distance / vmax + tau * (1.0 - v0 / vmax) if v0 <= vmax else distance / v0
    for _ in range(50):
        decay = math.exp(-t / tau)
        step = (vmax * t - (vmax - v0) * tau * (1.0 - decay) - distance) / (vmax - (vmax - v0) * decay)
        t -= step
        if abs(step) < 1e-12:
            break
    return t


# --- autotest : cas faits à la main ------------------------------------------------------------------------------------

def player(velocity=(0.0, 0.0), note: float = 60.0, facing=(1.0, 0.0)):
    names = ("Pace", "Acceleration", "Agility", "Stamina", "Natural Fitness")
    return movement.PlayerState("t", "home", "DC", Vec2(0.0, 0.0), Vec2(*velocity), note, note, note, Vec2(0.0, 0.0),
                                attributes={n: note for n in names}, facing=Vec2(*facing))


CASES = [(name, v, d) for name, v in (("arrêté", (0.0, 0.0)), ("lancé vers le point, 6", (6.0, 0.0)),
                                      ("latéral 3", (0.0, 3.0)), ("latéral 6", (0.0, 6.0)), ("opposé 3", (-3.0, 0.0)),
                                      ("opposé 6", (-6.0, 0.0)), ("diagonale arrière 5", (-3.5, 3.5)),
                                      ("diagonale avant 5", (3.5, 3.5))) for d in (2.0, 5.0, 10.0, 20.0)]


def check(case) -> tuple:
    name, v, d = case
    state, point = player(v), Vec2(d, 0.0)
    ref = reference_s(state, point)
    fine = reference_s(state, point, 0.01, 72)
    two = ref
    for first_s in (0.2, 0.4, 0.6):
        for k in range(12):
            moved, u = state, Vec2(math.cos(math.pi * k / 6.0), math.sin(math.pi * k / 6.0))
            for _ in range(round(first_s / DT_S)):
                moved = _advance(moved, u, DT_S)
            rest = reference_s(moved, point, DT_S, 18)
            two = two if rest is None else min(two, first_s + rest)
    return name, d, time_to_reach_s(state, point), law_disk_s(state, point), law_brake_s(state, point), ref, fine, two


def main() -> int:
    fails = 0
    print("cas                       dist   actuelle  loi A   loi B   instrument | pas 0,01 s  deux directions")
    with ProcessPoolExecutor(18) as pool:
        for name, d, now, disk, brake, ref, fine, two in pool.map(check, CASES):
            straight = name.startswith(("arrêté", "lancé"))
            errors = [text for text, bad in (("droit : écart > 0,02 s", straight and abs(ref - now) > 0.02),
                                             ("pas moins rapide que la loi actuelle", not straight and ref < now - 0.02),
                                             ("dépend du pas", abs(ref - fine) > 0.03),
                                             ("deux directions gagnent > 0,05 s", ref - two > 0.05)) if bad]
            fails += len(errors)
            print(f"{name:25s} {d:4.0f}   {now:7.3f}  {disk:6.3f}  {brake:6.3f}  {ref:7.3f}    | {fine:7.3f}   {two:7.3f}   "
                  f"{'; '.join(errors)}", flush=True)
    print("autotest :", "OK" if not fails else f"{fails} échec(s)")
    return fails


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
