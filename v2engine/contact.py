"""Qualité de contact entre le ballon et le corps (demande du propriétaire du 01/01/2027, modèle de frappe, lot `04b`) : ce que
donne une frappe ou une tête selon la façon dont le ballon arrive. Physique pure : aucun tirage, aucune note lue ici ; l'appelant
donne la vitesse que le joueur sait mettre dans son geste.

**Choc.** Le pied ou la tête (vitesse du corps plus `limb_mps` le long de la normale `n` du contact) frappe le ballon :
`v_sortie = v_ballon + (1 + e)·(vitesse du membre − (v_ballon − v_corps)·n)·n`. Même loi que `tete.strike`, `e` propre à la surface
(`Surface.rebound`, masse du membre comprise). Pour envoyer le ballon dans la direction `d`, `n` est imposée : c'est le **point de
contact** (`face_deg`, angle entre `n` et `d` : 0, plein ballon ; au-delà de `FACE_MAX_DEG`, le ballon n'est plus poussé mais
effleuré). Conséquences, sans règle ajoutée :
- ballon de face : son rebond s'ajoute au geste (`+ e·v`) ;
- ballon arrêté : le geste seul (un penalty garde toute sa force) ;
- ballon qui vient de derrière : il fuit le membre (`− e·v`) ; plus rapide que lui, il ne peut qu'être effleuré.

**Centrage.** Le joueur touche le ballon avec une petite erreur d'instant (`timing_s`). Pendant ce temps, le ballon glisse de côté à
la vitesse relative perpendiculaire au geste, et le long du geste pour une part (`ALONG_SHARE`, la jambe décrit un arc). Le décalage
rapporté au rayon du ballon donne la part de la force transmise (`centred`) et la précision. Ballon qui arrive dans le dos : vu trop
tard, l'erreur d'instant grandit (`UNSEEN_GAIN`) et le geste ne peut plus suivre le ballon (part le long du geste entière).

Constantes provisoires, à valider par le propriétaire. Rebond du pied 0,235 : pied de 2 kg contre ballon de 0,43 kg, restitution 0,5,
soit un ballon 1,2 fois plus rapide que le pied (ordre de grandeur courant) ; tête : `tete.RESTITUTION`, validée (DEC-229). Erreur
d'instant, part le long du geste, dos tourné, effleurement : ordres de grandeur, mesures non trouvées."""

from __future__ import annotations

import math
from dataclasses import dataclass

from v2engine import tete
from v2engine.geometry import Vec2

BALL_RADIUS_M = 0.11


@dataclass(frozen=True)
class Surface:
    name: str
    rebound: float  # part de la vitesse du ballon rendue par le choc, masse du membre comprise
    swing_floor: float  # part du geste encore possible perpendiculairement au corps (la jambe ouvre la hanche, le cou non)


PIED = Surface("pied", 0.235, 0.6)
TETE = Surface("tête", tete.RESTITUTION, 0.0)

FACE_MAX_DEG = 60.0
TIMING_S = 0.004
ALONG_SHARE = 0.3
SEEN_DEG = 100.0  # le ballon arrive dans son champ de vision : pas d'erreur de plus
UNSEEN_GAIN = 2.0  # erreur d'instant triplée pour un ballon qui arrive droit dans le dos
GLANCE_KEEP = 0.35  # ballon effleuré : part de sa vitesse vers la cible qu'il garde
# instrument numérique : pas de la recherche de la vitesse de sortie, et plafond exploré
_STEP_MPS = 0.25
_TOP_MPS = 60.0


@dataclass(frozen=True)
class Contact:
    relative_mps: float  # vitesse du ballon vue par le joueur
    incidence_deg: float  # 0 : il arrive de face ; 90 : de côté ; 180 : de derrière
    face_deg: float  # point de contact : 0, plein ballon ; 90 quand il n'est qu'effleuré
    centred: float  # part de la force transmise (1 : au centre du ballon)
    speed_mps: float  # vitesse de sortie dans la direction voulue
    power: float  # rapportée au même geste sur un ballon arrêté
    precision: float  # 0 à 1 ; l'écart de direction se divise par elle
    glanced: bool  # effleuré : le membre n'a pas pu pousser le ballon


def _angle_deg(a: Vec2, b: Vec2) -> float:
    return math.degrees(abs(math.atan2(a.x * b.y - a.y * b.x, a.x * b.x + a.y * b.y)))


def _reach(normal: Vec2, facing: Vec2, limb_mps: float, surface: Surface) -> float:
    """Vitesse du membre le long de `normal` : entière dans l'axe du corps, puis réduite ; rien vers l'arrière."""
    length = facing.length()
    cos = (normal.x * facing.x + normal.y * facing.y) / length if length > 1e-9 else 1.0
    return limb_mps * max(0.0, cos + surface.swing_floor * (1.0 - cos)) if cos > 0.0 else \
        limb_mps * max(0.0, surface.swing_floor * (1.0 + cos))


def _struck(ball: Vec2, body: Vec2, aim: Vec2, facing: Vec2, limb_mps: float, surface: Surface) -> tuple[float, float] | None:
    """(vitesse de sortie la plus forte vers `aim`, angle du point de contact) ; `None` si le membre ne peut pas pousser."""
    def missing(speed: float) -> tuple[float, float]:  # vitesse de membre qui manque pour sortir à `speed`, et angle du contact
        dx, dy = aim.x * speed - ball.x, aim.y * speed - ball.y
        change = math.hypot(dx, dy)
        if change < 1e-9:
            return math.inf, 180.0
        normal = Vec2(dx / change, dy / change)
        face = _angle_deg(normal, aim)
        if face > FACE_MAX_DEG:
            return math.inf, face
        needed = change / (1.0 + surface.rebound) + (ball.x - body.x) * normal.x + (ball.y - body.y) * normal.y
        return needed - _reach(normal, facing, limb_mps, surface), face
    for k in range(int(_TOP_MPS / _STEP_MPS), 0, -1):
        low = k * _STEP_MPS
        if missing(low)[0] > 0.0:
            continue
        high = low + _STEP_MPS
        for _ in range(12):
            mid = 0.5 * (low + high)
            low, high = (mid, high) if missing(mid)[0] <= 0.0 else (low, mid)
        return low, missing(low)[1]
    return None


def contact(ball_velocity: Vec2, body_velocity: Vec2, direction: Vec2, limb_mps: float, surface: Surface = PIED,
            facing: Vec2 | None = None, timing_s: float = TIMING_S) -> Contact:
    """Contact d'un joueur qui joue vers `direction` (non nulle) un ballon arrivant à `ball_velocity`. `limb_mps` : vitesse que son
    geste donne au pied ou à la tête, en plus de sa course `body_velocity`. `facing` : orientation du corps (par défaut, vers la
    cible). `timing_s` : son erreur d'instant habituelle, plus petite pour un joueur habile."""
    aim = direction.normalized()
    facing = aim if facing is None or facing.length() < 1e-9 else facing
    seen = Vec2(ball_velocity.x - body_velocity.x, ball_velocity.y - body_velocity.y)
    relative = seen.length()
    incidence, blind = 0.0, 0.0
    if relative > 1e-9:
        incidence = 180.0 - _angle_deg(seen, aim)
        arrives = 180.0 - _angle_deg(seen, facing)  # côté d'où il vient, par rapport au regard
        blind = max(0.0, arrives - SEEN_DEG) / (180.0 - SEEN_DEG)
    still = _struck(Vec2(0.0, 0.0), body_velocity, aim, facing, limb_mps, surface)
    reference = still[0] if still is not None else 0.0
    struck = _struck(ball_velocity, body_velocity, aim, facing, limb_mps, surface)
    along = abs(seen.x * aim.x + seen.y * aim.y)
    across = math.sqrt(max(0.0, relative * relative - along * along))
    offset = timing_s * (1.0 + UNSEEN_GAIN * blind) * (across + (ALONG_SHARE + (1.0 - ALONG_SHARE) * blind) * along) / BALL_RADIUS_M
    centred = 1.0 / (1.0 + offset * offset)
    if struck is None:
        speed, face = GLANCE_KEEP * max(0.0, ball_velocity.x * aim.x + ball_velocity.y * aim.y), 90.0
        return Contact(relative, incidence, face, 0.0, speed, speed / reference if reference > 0.0 else 0.0,
                       centred * math.cos(math.radians(FACE_MAX_DEG)), True)
    speed, face = struck[0] * centred, struck[1]
    return Contact(relative, incidence, face, centred, speed, speed / reference if reference > 0.0 else 0.0,
                   centred * math.cos(math.radians(face)), False)
