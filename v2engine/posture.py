"""Posture de trois-quarts du défenseur de la dernière ligne (ticket v2-realisme/L53b, DEC-065, validée par le
propriétaire le 16/12/2026) : quand son équipe n'a pas le ballon, un défenseur de la dernière ligne qui tient sa place,
marque, couvre, compense ou tient une zone de la surface tourne son corps depuis la direction du ballon vers
l'attaquant qu'il surveille, juste assez pour garder cet attaquant dans son demi-plan avant : de max(0, θ − 90°), θ
étant l'angle entre ballon et attaquant vus de lui. Attaquant devant : il regarde le ballon, comme avant ; attaquant
pile dans son dos : il se tient de côté, ballon et attaquant à 90° chacun, tous deux dans son champ de vision (± 100°,
`vision.FIELD_OF_VIEW_HALF_DEG`).

Le seuil de 90° n'est pas une valeur de réglage : c'est le demi-plan avant du défenseur (choix géométrique du contrat).
L'attaquant surveillé est le désigné du marqueur, sinon l'adversaire de champ le plus proche **tel qu'il le perçoit**
(mémoire de perception, ticket 08b) : un attaquant mal situé oriente le corps au mauvais endroit, sans omniscience.
Aucun attribut lu ici : la qualité de la posture vient de ce qui existe (Vision : scans qui rafraîchissent la mémoire ;
Anticipation : position extrapolée ; Agility : vitesse de rotation ; Marking : attaquant désigné). Seul le cap change :
le choix « se retourner vers sa course » (`movement.faces_run`) garde le ballon pour référence."""

from __future__ import annotations

import math

from v2engine.ball_state import BallState
from v2engine.cerveau import REPLACEMENT, Intention
from v2engine.defense import COMPENSATION, COUVERTURE, MARQUAGE, ZONE_SURFACE
from v2engine.geometry import PITCH_LENGTH_M, Vec2
from v2engine.movement import PlayerState
from v2engine.perception_memory import PerceptionMemory

POSTURE_ROLES = frozenset({REPLACEMENT, MARQUAGE, COUVERTURE, COMPENSATION, ZONE_SURFACE})
FRONT_HALF_RAD = math.pi / 2.0  # demi-plan avant : la posture ne joue que si l'attaquant en sort (choix géométrique)
_LINE_BAND_M = 1.0  # même bande que la dernière ligne du bloc (`bloc.Bloc.update` : bandes espacées d'au moins 10 m)


def _depth(team: str, x: float) -> float:
    """Distance à son propre but, dans la longueur."""
    return x if team == "home" else PITCH_LENGTH_M - x


def in_last_line(player: PlayerState, players: list[PlayerState]) -> bool:
    """Le joueur est-il de la dernière ligne de son équipe (bande la plus basse de la forme de départ, gardien exclu) ?"""
    if player.poste == "GK":
        return False
    own = [_depth(p.team, p.home_target.x) for p in players if p.team == player.team and p.poste != "GK"]
    return bool(own) and _depth(player.team, player.home_target.x) <= min(own) + _LINE_BAND_M


def without_ball(team: str, ball: BallState, players: list[PlayerState]) -> bool:
    """Son équipe n'a pas le ballon : porteur adverse, ou passe adverse en vol ; ballon en jeu."""
    if ball.restart is not None or ball.set_piece is not None:
        return False
    if ball.holder is not None:
        return any(p.name == ball.holder and p.team != team for p in players)
    return ball.receiver is not None and ball.last_pass_team is not None and ball.last_pass_team != team


def watched_attacker(player: PlayerState, intention: Intention, players: list[PlayerState],
                     memory: PerceptionMemory | None, now_s: float) -> Vec2 | None:
    """Où est, pour lui, l'attaquant qu'il surveille : son attaquant désigné s'il marque, sinon l'adversaire de champ le
    plus proche, à la position qu'il en perçoit (mémoire ; sans mémoire : la vraie)."""
    rivals = [p for p in players if p.team != player.team and p.poste != "GK"]
    if not rivals:
        return None
    if intention.role == MARQUAGE and intention.mate is not None:
        rivals = [p for p in rivals if p.name == intention.mate] or rivals
    if memory is None:
        return min((p.position for p in rivals), key=player.position.distance_to)
    return min((memory.perceived_position(player, p.name, now_s) for p in rivals), key=player.position.distance_to)


def posture_direction(position: Vec2, ball: Vec2, attacker: Vec2) -> Vec2 | None:
    """Direction du corps : celle du ballon, tournée vers l'attaquant de max(0, θ − 90°). None si l'un des deux est sur
    lui."""
    to_ball, to_attacker = ball - position, attacker - position
    if to_ball.length() < 1e-9 or to_attacker.length() < 1e-9:
        return None
    a_ball, a_att = math.atan2(to_ball.y, to_ball.x), math.atan2(to_attacker.y, to_attacker.x)
    theta = (a_att - a_ball + math.pi) % (2.0 * math.pi) - math.pi  # angle signé du ballon vers l'attaquant
    turn = max(0.0, abs(theta) - FRONT_HALF_RAD)
    angle = a_ball + math.copysign(turn, theta)
    return Vec2(math.cos(angle), math.sin(angle))


def defender_facing(player: PlayerState, intention: Intention, ball: BallState, players: list[PlayerState],
                    memory: PerceptionMemory | None, now_s: float) -> Vec2 | None:
    """Cap voulu par la posture de trois-quarts, ou None si elle ne s'applique pas (il regarde alors le ballon)."""
    if intention.role not in POSTURE_ROLES or not without_ball(player.team, ball, players) \
            or not in_last_line(player, players):
        return None
    attacker = watched_attacker(player, intention, players, memory, now_s)
    if attacker is None:
        return None
    return posture_direction(player.position, ball.position, attacker)
