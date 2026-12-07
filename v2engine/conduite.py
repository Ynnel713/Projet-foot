"""Ballon au pied du porteur (lot v2-realisme/L17, ticket 04e) : pendant une conduite, le ballon n'est plus collé au
porteur. À chaque touche, il part devant lui, jusqu'à une distance (la longueur de touche) qui dépend de sa vitesse, de
Dribbling et du virage qu'il prépare, puis le porteur le rejoint : la distance du ballon au pied est une grandeur suivie,
plus longue à pleine vitesse, plus courte quand il ralentit, slalome ou change de direction.

Constantes produit proposées le 07/12/2026 et validées par délégation du propriétaire (« Considère que je valide toujours
tes recommandations », 03/12/2026). Chiffres réels de la longueur de touche et du rythme des touches : non trouvés.

Le porteur garde sa course et son rythme de décision (rien ne change dans `cerveau` ni dans `movement`) : le ballon est
placé devant lui, dans le sens de sa course, à la distance que donne le cycle de la touche. Il ne décide (passe, tir,
nouvelle conduite) que le ballon à portée de pied (`match.RECEIVER_REACH_M`), et le geste part du pied (voir `match`)."""

from __future__ import annotations

import math
from dataclasses import dataclass

from v2engine.condition import effective_rating
from v2engine.geometry import Vec2
from v2engine.movement import PlayerState

# Longueur de touche (distance du centre du porteur au ballon au plus loin de la touche) : `TOUCH_BASE_M` +
# `TOUCH_PER_MPS_S` x sa vitesse à la touche (0,5 m à 1 m/s, 1,3 m à 5 m/s, 1,7 m à 7 m/s), multipliée par Dribbling
# (1,25 à 11, 1 à 55, 0,75 à 99 : un bon dribbleur garde le ballon plus près) et raccourcie quand il prépare un virage :
# jusqu'à `TURN_SHORTEN` de moins pour un virage de 90 degrés ou plus, au prorata de l'angle en deçà.
TOUCH_BASE_M = 0.3
TOUCH_PER_MPS_S = 0.2
_TOUCH_DRIBBLING: tuple[tuple[float, float], ...] = ((11.0, 1.25), (55.0, 1.0), (99.0, 0.75))
TURN_SHORTEN = 0.5
# Rythme des touches : juste après la touche, le ballon s'éloigne du pied à `TOUCH_PUSH_MPS` au plus (jamais plus vite
# que le porteur ne court : le ballon ne revient pas vers lui), puis le porteur le rejoint ; une touche toutes les
# `TOUCH_MIN_S` au plus (environ une foulée). Durée d'une touche : 0,65 s à 3 m/s, 1,0 s à 5 m/s, 1,5 s à 7 m/s (Dribbling 55).
TOUCH_PUSH_MPS = 3.5
TOUCH_MIN_S = 0.3
# En deçà de cette vitesse, sa course ne donne plus de direction : le ballon est devant son corps (cap). Constante de
# calcul, pas de jeu.
_HEADING_MPS = 0.5


@dataclass(frozen=True)
class Touch:
    """Touche en cours : `carrier` le porteur, `start_s` l'instant de la touche, `lead_m` la distance dont le ballon
    s'écarte du pied au plus loin (longueur de touche moins le contact), `period_s` le temps pour le rejoindre."""
    carrier: str
    start_s: float
    lead_m: float
    period_s: float


def _lerp(note: float, points: tuple[tuple[float, float], ...]) -> float:
    if note <= points[0][0]:
        return points[0][1]
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if note <= x1:
            return y0 + (y1 - y0) * (note - x0) / (x1 - x0)
    return points[-1][1]


def touch_length_m(speed_mps: float, dribbling: float, turn_deg: float) -> float:
    """Longueur de touche (m, du centre du porteur au ballon au plus loin) à la vitesse `speed_mps`, selon Dribbling et
    l'angle du virage préparé `turn_deg`."""
    turn = 1.0 - TURN_SHORTEN * min(1.0, abs(turn_deg) / 90.0)
    return (TOUCH_BASE_M + TOUCH_PER_MPS_S * speed_mps) * _lerp(dribbling, _TOUCH_DRIBBLING) * turn


def heading(carrier: PlayerState) -> Vec2:
    """Sens dans lequel le ballon est devant le porteur : celui de sa course, ou de son corps quand il court à peine."""
    speed = carrier.velocity.length()
    return carrier.velocity * (1.0 / speed) if speed >= _HEADING_MPS else carrier.facing


def turn_angle_deg(carrier: PlayerState, toward: Vec2) -> float:
    """Angle (degrés) entre le sens de sa course et la direction `toward` vers laquelle il conduit."""
    aim = toward - carrier.position
    run = heading(carrier)
    if aim.length() < 1e-9 or run.length() < 1e-9:
        return 0.0
    cos = (run.x * aim.x + run.y * aim.y) / (run.length() * aim.length())
    return math.degrees(math.acos(max(-1.0, min(1.0, cos))))


def new_touch(carrier: PlayerState, now_s: float, toward: Vec2, foot_m: float) -> Touch | None:
    """Touche du porteur à `now_s`, vers `toward`. `foot_m` : distance du ballon au pied (contact). `None` : il va trop
    lentement pour pousser le ballon plus loin que son pied."""
    speed = carrier.velocity.length()
    lead = touch_length_m(speed, effective_rating(carrier, "Dribbling"), turn_angle_deg(carrier, toward)) - foot_m
    push = min(TOUCH_PUSH_MPS, speed)
    if lead <= 0.0 or push <= 0.0:
        return None
    return Touch(carrier.name, now_s, lead, max(TOUCH_MIN_S, 4.0 * lead / push))


def gap_m(touch: Touch, now_s: float, foot_m: float) -> float:
    """Distance du ballon au centre du porteur à `now_s` : du pied (`foot_m`) à la longueur de touche au milieu de la
    touche, puis de nouveau au pied (il le rejoint) ; l'écart au pied suit une parabole, comme un ballon qui s'éloigne à
    vitesse décroissante."""
    u = min(1.0, max(0.0, (now_s - touch.start_s) / touch.period_s))
    return foot_m + 4.0 * touch.lead_m * u * (1.0 - u)


def touch_over(touch: Touch, now_s: float) -> bool:
    """Le porteur a rejoint le ballon : la touche suivante peut partir."""
    return now_s >= touch.start_s + touch.period_s - 1e-9
