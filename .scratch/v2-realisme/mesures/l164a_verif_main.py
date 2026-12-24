r"""Vérification à la main du `L164a` (DEC-185) : 10 appels de `pass_readers` (5 premiers adversaires du couloir de
deux passes) et 5 appels de `meeting_point`, match 0, recalculés pas à pas hors de la sonde ; et décalage latéral de la
référence au franchissement du plan (limite d'instrument), sur les appels de lecture du match 0.

Usage : python .scratch\v2-realisme\mesures\l164a_verif_main.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import l164a_sonde_temps_arrivee as S  # noqa: E402  (importe scripts.processus en premier)

import math  # noqa: E402
import random  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from v2engine import match, movement  # noqa: E402

cases, offsets = [], []


def lateral_offset(player, point):
    to_point = point - player.position
    d = to_point.length()
    u = to_point * (1.0 / d)
    target = point + u * S.EXTEND_M
    state, t = player, 0.0
    while t < S.REF_HORIZON_S:
        state = movement.step(state, S.TICK, target, 0.0)
        t += S.TICK
        rel = state.position - point
        if rel.x * u.x + rel.y * u.y >= 0.0 or rel.length() <= player.radius_m:
            return abs(rel.x * u.y - rel.y * u.x)
    return None


real = match.pass_readers


def wrapped(start, velocity, aim, opponents):
    out = real(start, velocity, aim, opponents)
    path = aim - start
    length, speed = path.length(), velocity.length()
    if length > 1e-9 and speed > 1e-9:
        u = path * (1.0 / length)
        for o in opponents:
            rel = o.position - start
            along = min(length, max(0.0, rel.x * u.x + rel.y * u.y))
            point = start + u * along
            dist = o.position.distance_to(point)
            if dist > S.READING_LANE_M:
                continue
            off = lateral_offset(o, point)
            if off is not None:
                offsets.append(off)
            if len(cases) < 10:
                cases.append(dict(o=o, point=point, dist=dist, along=along, speed=speed, lecteur=o.name in out))
    return out


match.pass_readers = wrapped
random.seed(S.AUDIT_SEED + 0)
clubs = load_clubs(CLUBS_PATH, "Ligue 1")
match.simulate_match(clubs[0], clubs[1], duration_minutes=15.0)
match.pass_readers = real

for k, c in enumerate(cases, 1):
    o = c["o"]
    vmax = S.max_speed_mps(S.effective_rating(o, "Pace"))
    t_ball = c["along"] / c["speed"]
    est = c["dist"] / vmax
    tts = S.time_to_reach_s(o, c["point"])
    ref = S.reference_s(o, c["point"])
    away, lat = S.kinematics(o, c["point"])
    # contrôle indépendant de tts pour v0 = composante vers le point : v(t) = vmax - (vmax - v0) e^{-t/tau}
    v0 = max(0.0, -away if away > 0 else (o.velocity.x * (c["point"] - o.position).x + o.velocity.y * (c["point"] - o.position).y) / c["dist"]) if c["dist"] > 1e-9 else 0.0
    vreach = movement.reachable_speed_mps(o)
    tau = movement.accel_tau_s(o.acceleration)
    # intégration numérique fine (pas 1 ms) de la distance couverte
    t, x = 0.0, 0.0
    while x < c["dist"] and t < 10:
        x += (vreach - (vreach - v0) * math.exp(-t / tau)) * 0.001
        t += 0.001
    print(f"{k:2d} {o.name:22s} d={c['dist']:5.2f} m vitesse={o.velocity.length():4.1f} (éloign. {away:3.1f}, lat. {lat:3.1f}) "
          f"vmax={vmax:4.2f} | ballon {t_ball:5.2f} s | V0 {est:5.2f} s -> {'éligible' if est <= t_ball else 'non'} | "
          f"tts {tts:5.2f} s (intégration 1 ms {t:5.2f}) -> {'éligible' if tts <= t_ball else 'non'} | réf {ref if ref is None else round(ref, 2)} s | lecteur {c['lecteur']}")

offsets.sort()
n = len(offsets)
print(f"\ndécalage latéral au franchissement du plan, appels de lecture du match 0 (15 min) : n={n} ; médiane "
      f"{offsets[n // 2]:.2f} m ; 90e centile {offsets[int(0.9 * n)]:.2f} m ; part au-delà de 1 m "
      f"{sum(1 for x in offsets if x > 1.0) / n:.1%}")
