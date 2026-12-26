"""Ballon au pied du porteur (lot v2-realisme/L17) : pendant une conduite, le ballon n'est plus collé au porteur. À
chaque touche, il part devant lui, jusqu'à une distance (la longueur de touche) qui dépend de sa vitesse, de Dribbling et
du virage qu'il prépare, puis le porteur le rejoint (ticket 04e, `L17a`) : la distance du ballon au pied est plus longue
à pleine vitesse, plus courte quand il ralentit, slalome ou change de direction.

Depuis le `L17b` (réserve A1 de l'expert au `L17a`), le ballon de la touche suit sa propre trajectoire sur le terrain :
point de départ et direction figés à la touche (vers son point de conduite), vitesse au sol qui ne revient jamais vers le
porteur, puis roulement freiné s'il n'est pas encore rejoint. La touche finit le ballon à son pied s'il garde sa vitesse
(touche amortie quand le ballon est déjà trop loin). Le porteur court au rendez-vous de sa touche, ou droit sur un ballon
qu'il n'a pas rejoint (`cerveau`) ; un adversaire qui l'atteint hors de portée de sa jambe le rend libre (ticket 04f,
`match._touch_intercepted`).

Constantes produit proposées le 07/12/2026 et validées par délégation du propriétaire (« Considère que je valide toujours
tes recommandations », 03/12/2026). Chiffres réels de la longueur de touche et du rythme des touches : non trouvés."""

from __future__ import annotations

import math
from dataclasses import dataclass

from v2engine.condition import effective_rating
from v2engine.freinage import ROLLING_DECEL_M_S2
from v2engine.geometry import Vec2
from v2engine.movement import PlayerState
from v2engine.shooting import BLOCK_WIDTH_M

# Longueur de touche (distance du centre du porteur au ballon au plus loin de la touche) : `TOUCH_BASE_M` +
# `TOUCH_PER_MPS_S` x sa vitesse à la touche (0,5 m à 1 m/s, 1,3 m à 5 m/s, 1,7 m à 7 m/s), multipliée par Dribbling
# (1,25 à 11, 1 à 55, 0,75 à 99 : un bon dribbleur garde le ballon plus près) et raccourcie quand il prépare un virage :
# jusqu'à `TURN_SHORTEN` de moins pour un virage de 90 degrés ou plus, au prorata de l'angle en deçà.
TOUCH_BASE_M = 0.3
TOUCH_PER_MPS_S = 0.2
_TOUCH_DRIBBLING: tuple[tuple[float, float], ...] = ((11.0, 1.25), (55.0, 1.0), (99.0, 0.75))
TURN_SHORTEN = 0.5
# Touche lâchée après un contact perdu (ticket v2-attributs-contextes/06, lot L15, chance `duel.loose_touch_probability`) :
# longueur de touche multipliée d'autant ; proposée le 07/12/2026, validée par délégation du propriétaire.
LOOSE_TOUCH_STRETCH = 2.0
# Rythme des touches : juste après la touche, le ballon s'éloigne du pied à `TOUCH_PUSH_MPS` au plus (jamais plus vite
# que le porteur ne court : le ballon ne revient pas vers lui), puis le porteur le rejoint ; une touche toutes les
# `TOUCH_MIN_S` au plus (environ une foulée). Durée d'une touche : 0,65 s à 3 m/s, 1,0 s à 5 m/s, 1,5 s à 7 m/s (Dribbling 55).
TOUCH_PUSH_MPS = 3.5
TOUCH_MIN_S = 0.3
# En deçà de cette vitesse, sa course ne donne plus de direction : le ballon est devant son corps (cap). Constante de
# calcul, pas de jeu.
_HEADING_MPS = 0.5
# Portée de sa jambe : la même que celle du receveur et du contreur (`match.RECEIVER_REACH_M`, `shooting.BLOCK_WIDTH_M`).
FOOT_REACH_M = BLOCK_WIDTH_M


@dataclass(frozen=True)
class Touch:
    """Touche en cours : `carrier` le porteur, `start_s` l'instant de la touche, `origin` le ballon à la touche,
    `direction` (unitaire) sa direction, `speed_mps` la vitesse du porteur à la touche, `lead_m`
    l'avance que le ballon prend sur un porteur qui garderait cette vitesse, `period_s` le temps pour qu'il le rejoigne
    à cette vitesse, `shift_m` ce que le ballon doit reprendre (touché à sa hauteur : positif) ou rendre (touché trop
    loin devant lui : négatif) pour finir la touche au pied."""
    carrier: str
    start_s: float
    origin: Vec2
    direction: Vec2
    speed_mps: float
    lead_m: float
    period_s: float
    shift_m: float = 0.0  # écart du ballon au pied repris pendant la touche (> 0 : en retard, < 0 : trop loin ; L17b)
    foot_m: float = 0.0  # distance du pied au centre du porteur (le ballon au contact), lue au rendez-vous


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


def runs(carrier: PlayerState) -> bool:
    """Il court : son ballon suit sa course (`heading`) ; à peine en mouvement, il suit l'orientation de son corps."""
    return carrier.velocity.length() >= _HEADING_MPS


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


def new_touch(carrier: PlayerState, now_s: float, ball: Vec2, toward: Vec2, foot_m: float,
              stretch: float = 1.0) -> Touch:
    """Touche du porteur à `now_s` : le ballon, en `ball`, part vers `toward` (ou dans le sens de sa course si `toward`
    est sur le ballon) et s'écarte de lui jusqu'à la longueur de touche, comptée depuis son centre le long de la touche :
    l'avance est ce qui manque au ballon pour y être. Trop lent ou ballon déjà assez loin : avance nulle, le ballon roule
    à sa vitesse. Vitesse de la touche : celle de sa course dans la direction de la touche. La touche finit toujours
    le ballon au pied (`foot_m` devant son centre) d'un porteur qui garde sa vitesse : touché à sa hauteur, elle le
    ramène devant lui ; touché trop loin, elle l'amortit (`shift_m`). Le ballon s'écarte du pied ou s'en rapproche à
    `TOUCH_PUSH_MPS` au plus : il ne revient jamais vers le porteur. `stretch` : longueur de touche multipliée (touche
    lâchée après un contact perdu, `LOOSE_TOUCH_STRETCH`)."""
    aim = toward - ball
    direction = aim * (1.0 / aim.length()) if aim.length() > 1e-9 else heading(carrier)
    speed = max(0.0, carrier.velocity.x * direction.x + carrier.velocity.y * direction.y)
    run = carrier.velocity.length()
    length = touch_length_m(run, effective_rating(carrier, "Dribbling"), turn_angle_deg(carrier, toward)) * stretch
    ahead = (ball.x - carrier.position.x) * direction.x + (ball.y - carrier.position.y) * direction.y
    push = min(TOUCH_PUSH_MPS, speed)
    if push <= 0.0:
        return Touch(carrier.name, now_s, ball, direction, speed, 0.0, TOUCH_MIN_S, 0.0, foot_m)
    shift = foot_m - ahead
    lead = max(0.0, length - max(ahead, foot_m))
    period = max(TOUCH_MIN_S, (4.0 * lead + abs(shift)) / push)
    return Touch(carrier.name, now_s, ball, direction, speed, lead, period, shift, foot_m)


def _end_speed(touch: Touch) -> float:
    """Vitesse du ballon au sol à la fin de la touche (celle du porteur, moins la poussée rendue), jamais négative."""
    return max(0.0, touch.speed_mps + (touch.shift_m - 4.0 * touch.lead_m) / touch.period_s)


def travelled_m(touch: Touch, now_s: float) -> float:
    """Distance parcourue par le ballon depuis la touche : celle d'un porteur à vitesse constante plus l'avance (parabole,
    au plus loin à mi-touche, rendue à la fin) et le retard rattrapé, puis, s'il n'est pas rejoint, roulement freiné
    (`ROLLING_DECEL_M_S2`)."""
    t = max(0.0, now_s - touch.start_s)
    if t <= touch.period_s:
        u = t / touch.period_s
        return touch.speed_mps * t + touch.shift_m * u + 4.0 * touch.lead_m * u * (1.0 - u)
    rolled = t - touch.period_s
    v = _end_speed(touch)
    stop = v / ROLLING_DECEL_M_S2
    rolled = min(rolled, stop)
    return touch.speed_mps * touch.period_s + touch.shift_m + v * rolled - 0.5 * ROLLING_DECEL_M_S2 * rolled * rolled


def ball_at(touch: Touch, now_s: float) -> Vec2:
    """Position du ballon de la touche à `now_s`, sur la droite de la touche."""
    return touch.origin + touch.direction * travelled_m(touch, now_s)


def ball_velocity(touch: Touch, now_s: float) -> Vec2:
    """Vitesse du ballon de la touche à `now_s` (jamais vers l'arrière de la touche)."""
    t = max(0.0, now_s - touch.start_s)
    if t <= touch.period_s:
        speed = touch.speed_mps + (touch.shift_m + 4.0 * touch.lead_m * (1.0 - 2.0 * t / touch.period_s)) / touch.period_s
    else:
        speed = max(0.0, _end_speed(touch) - ROLLING_DECEL_M_S2 * (t - touch.period_s))
    return touch.direction * max(0.0, speed)


def meeting_point(touch: Touch) -> Vec2:
    """Rendez-vous de la touche : où est le centre du porteur qui, à la vitesse de la touche, a le ballon au pied à la
    fin de la touche (le ballon en fin de touche, moins la distance du pied, sur la ligne de la touche)."""
    return ball_at(touch, touch.start_s + touch.period_s) - touch.direction * touch.foot_m


def rolling(touch: Touch) -> bool:
    """Touche d'un porteur qui court (le ballon roule avec lui) ; sinon, départ arrêté : le ballon attend son pied."""
    return touch.speed_mps >= _HEADING_MPS


def touch_due(touch: Touch, now_s: float) -> bool:
    """Fin du temps de la touche : le porteur qui garde sa vitesse a rejoint le ballon."""
    return now_s >= touch.start_s + touch.period_s - 1e-9


def behind_ball(touch: Touch, position: Vec2, ball: Vec2) -> bool:
    """Le porteur, en `position`, est encore derrière le ballon `ball` sur la ligne de la touche (pas à sa hauteur)."""
    return (position.x - ball.x) * touch.direction.x + (position.y - ball.y) * touch.direction.y < 0.0
