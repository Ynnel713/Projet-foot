"""Type de réception (ticket v2-realisme/07c) : de face, de profil ou dos au jeu, selon le cap du receveur (07a) et la
direction du but adverse ; cap « ouvert » que vise le receveur d'une passe en vol. Tracé, sans effet sur le jeu avant
le temps de contrôle selon l'orientation (07d).

Constantes recommandées et validées par délégation du propriétaire (12/11/2026) ; données réelles non trouvées
(découpage géométrique en trois secteurs égaux) :
- `FACE_MAX_DEG` : de face si le corps est tourné à 60° au plus du but adverse ;
- `BACK_MIN_DEG` : dos au jeu au-delà de 120° ; de profil entre les deux ;
- `OPEN_CONE_DEG` : le receveur garde le ballon dans son demi-plan avant (90° de part et d'autre de son cap) ; il se
  tourne vers la direction la plus proche du but adverse qui le permet.
"""

from __future__ import annotations

import math

from v2engine import freinage
from v2engine.anticipation import reaction_delay_s
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2
from v2engine.movement import PlayerState, time_to_reach_s

DE_FACE, DE_PROFIL, DOS_AU_JEU = "de face", "de profil", "dos au jeu"
FACE_MAX_DEG = 60.0
BACK_MIN_DEG = 120.0
OPEN_CONE_DEG = 90.0
# Contrôle à l'aveugle (ticket v2-realisme/07d, condition A1 de l'expert au 07c, correction validée par le propriétaire le
# 13/11/2026) : ballon reçu à plus de 90° du cap par un joueur non lancé (sous `movement.FACING_RUN_SPEED_MPS`) : compté
# dos au jeu pour la durée du contrôle, quel que soit le type de réception (aucune constante nouvelle).
BLIND_MIN_DEG = 90.0


def attacking_goal(team: str) -> Vec2:
    """Centre du but que `team` attaque (`home` attaque vers x = longueur du terrain, comme `geometry.in_penalty_area`)."""
    return Vec2(PITCH_LENGTH_M if team == "home" else 0.0, PITCH_WIDTH_M / 2.0)


def _angle_deg(a: Vec2, b: Vec2) -> float:
    """Angle non orienté entre deux directions, en degrés (0 à 180)."""
    la, lb = a.length(), b.length()
    if la < 1e-9 or lb < 1e-9:
        return 0.0
    cosine = (a.x * b.x + a.y * b.y) / (la * lb)
    return math.degrees(math.acos(max(-1.0, min(1.0, cosine))))


def facing_to_goal_deg(facing: Vec2, position: Vec2, team: str) -> float:
    """Angle entre le cap du joueur et la direction du but adverse."""
    return _angle_deg(facing, attacking_goal(team) - position)


def reception_type(facing: Vec2, position: Vec2, team: str) -> str:
    """De face, de profil ou dos au jeu, selon l'angle entre le cap et le but adverse."""
    angle = facing_to_goal_deg(facing, position, team)
    return DE_FACE if angle <= FACE_MAX_DEG else DOS_AU_JEU if angle > BACK_MIN_DEG else DE_PROFIL


def blind_reception(facing: Vec2, ball_velocity: Vec2, running: bool) -> bool:
    """Contrôle à l'aveugle (ticket v2-realisme/07d, condition A1 du 07c) : le ballon arrive à plus de 90° du cap (dans
    son dos) d'un joueur qui n'est pas lancé dans sa course ; le receveur lancé (passe en profondeur prise dans la course)
    n'est pas concerné. Ballon arrêté : jamais."""
    if running or ball_velocity.length() < 1e-9:
        return False
    coming_from = ball_velocity * -1.0
    return _angle_deg(facing, coming_from) > BLIND_MIN_DEG


def open_facing(position: Vec2, ball_position: Vec2, team: str, current: Vec2) -> Vec2:
    """Cap visé par le receveur d'une passe en vol : la direction la plus proche du but adverse qui garde le ballon à
    `OPEN_CONE_DEG` au plus de son cap. Ballon pile à l'opposé du but : il s'ouvre du côté où son cap est déjà tourné."""
    to_goal = attacking_goal(team) - position
    to_ball = ball_position - position
    if to_ball.length() < 1e-9 or to_goal.length() < 1e-9:
        return current
    ball_a, goal_a = math.atan2(to_ball.y, to_ball.x), math.atan2(to_goal.y, to_goal.x)
    delta = (goal_a - ball_a + math.pi) % (2.0 * math.pi) - math.pi  # du ballon vers le but, par le plus court
    cone = math.radians(OPEN_CONE_DEG)
    if abs(delta) <= cone:
        return to_goal.normalized()
    side = math.copysign(1.0, delta)
    if abs(abs(delta) - math.pi) < 1e-6:  # but pile derrière le ballon : côté de son cap actuel
        cross = to_ball.x * current.y - to_ball.y * current.x
        side = 1.0 if cross >= 0.0 else -1.0
    angle = ball_a + side * cone
    return Vec2(math.cos(angle), math.sin(angle))


def pinned_from_behind(receiver: PlayerState, point: Vec2, opponents: list[PlayerState], remaining_s: float,
                       contact_m: float, reacted_s: float = 0.0) -> bool:
    """Receveur pris dans le dos (ticket v2-realisme/L20a1, conception de Fred, décisions du propriétaire du 19/12/2026) :
    un adversaire de champ de `opponents` (tels que le receveur les perçoit), du côté du but qu'il attaque par rapport à
    `point`, peut se trouver à `contact_m` de `point` dans les `remaining_s` secondes : déjà à cette distance, ou temps
    d'arrivée commun (`movement.time_to_reach_s`) jusqu'au point à `contact_m` sur sa ligne vers `point`, délai de réaction
    (`anticipation.reaction_delay_s`) compris, diminué de `reacted_s`, le temps écoulé depuis le départ de la passe (il
    réagit une fois, à la passe qu'il voit partir). Pendant le vol, il ne s'ouvre pas vers le but. `contact_m` : portée du
    contact (`match.TACKLE_RADIUS_M`, 1,5 m) : point d'arrivée de la course du défenseur, pas un déclencheur ; paramètre de
    loi non sourcé, à calibrer (CAL-01), au registre des constantes."""
    goal = attacking_goal(receiver.team)
    gx, gy = goal.x - point.x, goal.y - point.y
    for other in opponents:
        if other.poste == "GK":
            continue
        dx, dy = other.position.x - point.x, other.position.y - point.y
        if dx * gx + dy * gy <= 0.0:
            continue
        distance = math.hypot(dx, dy)
        if distance <= contact_m:
            return True
        if remaining_s <= 0.0:
            continue
        spot = Vec2(point.x + dx / distance * contact_m, point.y + dy / distance * contact_m)
        if max(0.0, reaction_delay_s(other) - reacted_s) + time_to_reach_s(other, spot) <= remaining_s:
            return True
    return False


def flight_time_s(ball_position: Vec2, ball_velocity: Vec2, point: Vec2, airborne: bool) -> float:
    """Temps de vol réel du ballon jusqu'à `point` (`freinage.travel_time_s`) ; jusqu'à son arrêt s'il s'arrête avant
    (ticket v2-realisme/L20a1)."""
    speed = ball_velocity.length()
    flight = freinage.travel_time_s(ball_position.distance_to(point), speed, airborne=airborne)
    return flight if flight is not None else freinage.time_to_slow(speed, 0.0)
