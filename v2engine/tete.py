"""Physique de la tête (ticket v2-realisme/L55a, DEC-229) : vitesse maximale du ballon au départ d'une tête.

Choc d'une tête lourde contre le ballon, dans le plan horizontal, calculé dans le repère de la tête : la tête frappe le
long de la normale `n` de son plan de frappe, à la vitesse du corps (élan) plus `u·cos φ` le long de `n` (`φ` angle
entre `n` et l'orientation du corps : le cou fouette dans l'axe du corps ; au-delà de 90°, il n'apporte rien, il ne
reste que le rebond du ballon). Composante normale de la vitesse relative renversée × `RESTITUTION`, composante
tangentielle conservée (frottement et effet négligés) : `v_out = v_in − (1 + e)·(w·n)·n`, `w = v_in − V_tête`, `w·n < 0`
(le ballon arrive sur la tête). Le joueur choisit l'orientation de sa tête, pas directement la direction de sortie :
`n` est cherchée, sans tirage, parmi les orientations qui envoient le ballon dans la direction visée ; la plus forte est
le plafond. Le joueur peut amortir (tête plus lente) : la vitesse jouée reste au plus ce plafond (`possession`).

Ballon effleuré (déviation faible) : il garde à peu près sa vitesse, la tête n'ajoute presque rien. Ballon renvoyé :
`e·v + (1 + e)·u`. La masse finie de la tête et du cou est comprise dans `u`.

Constantes validées par le propriétaire le 22/12/2026 (« Tout valider », DEC-229) : `RESTITUTION` 0,7 (étude de
Konstanz, un joueur, têtes debout lentes ; Townend 1988 vers 0,8) ; vitesse de la tête 2,5 m/s (Heading 11) à 5 m/s
(Heading 99), linéaire (repère partiel : 3,6 à 4,1 m/s debout, Konstanz ; au-delà de 5 m/s, non trouvé). Heading seul
règle la vitesse de la tête (Strength écartée, décision du propriétaire du 22/12/2026 : « 3. a) »).

Sensibilité du geste (ticket v2-realisme/L55b, DEC-230) : une erreur d'orientation du front dévie la sortie d'autant plus
que le ballon reçu est dur et la déviation forte (`sensitivity`, dérivée de `strike`) ; l'écart de direction de la remise
est multiplié par `S / S_REF` (`possession.header_spread`). `S_REF` 1,90 : médiane de S mesurée sur 1 602 remises (base
du `L55b`, PC, graines 0 à 99), le niveau moyen de précision ne bouge pas ; validée par le propriétaire le 22/12/2026
(« Modèle de Fred avec S_ref 1,90, je valide »).

Hauteur de contact (ticket v2-realisme/L55c, DEC-229) : pris du bout du crâne, au sommet de la portée, le ballon ne reçoit
presque plus le fouet du cou ; `neck_share` va de `NECK_FLOOR` à marge nulle à 1 dès que le ballon passe `NECK_MARGIN_M`
sous le plafond du joueur (contact au front). Seul le cou s'affaiblit : le rebond du ballon et l'élan du corps restent.
Validés par le propriétaire le 22/12/2026 (« Tout valider » ; valeurs réelles non trouvées).
"""

from __future__ import annotations

import math

from v2engine.condition import effective_rating
from v2engine.geometry import Vec2

RESTITUTION = 0.7
HEAD_SPEED_POINTS: tuple[tuple[float, float], ...] = ((11.0, 2.5), (99.0, 5.0))
# instrument numérique, pas une constante produit : orientations essayées (pas de 0,5°) et écart toléré entre la
# direction obtenue et la direction visée
_STEPS = 720
S_REF = 1.90
NECK_MARGIN_M = 0.20
NECK_FLOOR = 0.3
_AIM_TOLERANCE_RAD = math.radians(1.0)


def sensitivity(ball_velocity: Vec2, out_velocity: Vec2, body_velocity: Vec2) -> float:
    """Sensibilité S de la direction de sortie à l'orientation du front (L55b, DEC-230) : |dθ_sortie / dθ_front|, la
    normale de frappe imposée par la sortie voulue (`n = (v_out − v_in) / λ`, `strike`) et la vitesse de la tête le long
    de `n` gardée ; `dv_out/dδ = −(1 + e)(g·n⊥)·n + λ·n⊥`, `g = v_in − corps`. Renvoi, corps immobile : `1 + |v_in|/|v_out|`.
    Sans déviation ou sans sortie : 1 (aucune géométrie à amplifier)."""
    dx, dy = out_velocity.x - ball_velocity.x, out_velocity.y - ball_velocity.y
    lam = math.hypot(dx, dy)
    out = out_velocity.length()
    if lam < 1e-9 or out < 1e-9:
        return 1.0
    nx, ny = dx / lam, dy / lam
    px, py = -ny, nx
    gn = (ball_velocity.x - body_velocity.x) * px + (ball_velocity.y - body_velocity.y) * py
    kx, ky = -(1.0 + RESTITUTION) * gn * nx + lam * px, -(1.0 + RESTITUTION) * gn * ny + lam * py
    return abs(-out_velocity.y * kx + out_velocity.x * ky) / (out * out)


def neck_share(margin_m: float) -> float:
    """Part du fouet du cou qui passe dans le ballon, selon la marge (m) entre le plafond du joueur et le bas du ballon au
    contact (ticket v2-realisme/L55c) : `NECK_FLOOR` à 0, 1 à `NECK_MARGIN_M` ou plus, linéaire."""
    return NECK_FLOOR + (1.0 - NECK_FLOOR) * min(1.0, max(0.0, margin_m) / NECK_MARGIN_M)


def head_speed_mps(player) -> float:
    """Vitesse de la tête au contact (m/s) selon Heading : 2,5 à 11, 5 à 99, linéaire, bornée ; × `player.neck_share`, la
    part que laisse la hauteur du contact (ticket L55c, posée sur le double de la tête, `decision.header_twin`)."""
    (n0, v0), (n1, v1) = HEAD_SPEED_POINTS
    note = min(max(effective_rating(player, "Heading"), n0), n1)
    return (v0 + (note - n0) / (n1 - n0) * (v1 - v0)) * player.neck_share


def strike(ball_velocity: Vec2, normal: Vec2, head_velocity: Vec2) -> Vec2 | None:
    """Vitesse horizontale du ballon après le choc d'une tête de vitesse `head_velocity` frappant le long de `normal`
    (unitaire) ; `None` si le ballon ne vient pas sur la tête (`w·n ≥ 0`)."""
    wn = (ball_velocity.x - head_velocity.x) * normal.x + (ball_velocity.y - head_velocity.y) * normal.y
    if wn >= -1e-9:
        return None
    k = (1.0 + RESTITUTION) * wn
    return Vec2(ball_velocity.x - k * normal.x, ball_velocity.y - k * normal.y)


def head_velocity(player, normal: Vec2, speed_mps: float) -> Vec2:
    """Vitesse de la tête : élan du corps plus le fouet du cou le long de `normal`, réduit par `cos φ` (`φ` entre
    `normal` et l'orientation du corps), nul au-delà de 90°."""
    facing = player.facing
    length = facing.length()
    cos_phi = (normal.x * facing.x + normal.y * facing.y) / length if length > 1e-9 else 1.0
    neck = speed_mps * max(0.0, cos_phi)
    return Vec2(player.velocity.x + neck * normal.x, player.velocity.y + neck * normal.y)


def header_max_speed_mps(ball_velocity: Vec2, direction: Vec2, player) -> float:
    """Vitesse horizontale la plus forte que `player` peut donner de la tête au ballon reçu à `ball_velocity` vers
    `direction` (vecteur non nul) ; 0 si aucune orientation de la tête ne l'envoie dans cette direction."""
    length = direction.length()
    if length < 1e-9:
        return 0.0
    aim = math.atan2(direction.y, direction.x)
    u = head_speed_mps(player)
    best = 0.0
    for i in range(_STEPS):
        angle = 2.0 * math.pi * i / _STEPS
        normal = Vec2(math.cos(angle), math.sin(angle))
        out = strike(ball_velocity, normal, head_velocity(player, normal, u))
        if out is None:
            continue
        speed = out.length()
        if speed < 1e-9:
            continue
        gap = abs((math.atan2(out.y, out.x) - aim + math.pi) % (2.0 * math.pi) - math.pi)
        if gap <= _AIM_TOLERANCE_RAD and speed > best:
            best = speed
    return best
