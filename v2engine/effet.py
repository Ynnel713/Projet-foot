"""Effet du ballon (lot v2-realisme/L29, tickets 14b et 14c) : rotation latérale (enroulé) et rotation avant ou arrière
(lift, rétro). Physique pure, sans état global ni hasard ; l'état (`BallState.side_spin`, `top_spin`, `spin_by`) est porté
par le ballon et avancé par `match._step_free`.

Constantes validées par le propriétaire (consigne d'enchaînement autonome du 03/12/2026, lot L29 du 07/12/2026) :
- **Enroulé** (Magnus) : accélération latérale `a = ½·ρ·A·C_L·v² / m`, perpendiculaire à la vitesse, avec
  `C_L = min(0,30 ; S)` et `S = r·|ω| / v` (paramètre de rotation). Repères : `C_L` ≈ 0,2 à 0,3 pour `S` de 0,2 à 0,4
  (Asai et al. 2007 ; Goff & Carré 2009). Coup franc à 25 m/s et 9 tr/s : environ 3 m d'écart sur 20 m (scène des tests).
  La force est perpendiculaire à la vitesse : elle tourne le ballon sans le ralentir (le freinage reste `freinage`).
  En vol seulement (ballon en l'air ou qui monte) : au sol, l'effet ne courbe pas la trajectoire.
- **Usure de la rotation** : `ω(t) = ω0·e^(−t / 5 s)` (environ −18 % sur 1 s de vol ; valeur mesurée « non trouvée »,
  constante produit).
- **Rebond** : vitesse horizontale gardée au premier rebond `0,85 + 0,25 × (r·ω / vh)`, bornée à [0,70 ; 0,95]
  (`ω` > 0 : lift, < 0 : rétro). Sens physique d'après Cross (2002, adhérence et glissement au rebond) ; valeurs exactes
  « non trouvées », constantes produit. Sans rotation : 0,85, la valeur d'avant le lot (`hauteur.GROUND_HORIZONTAL_KEEP`).
- La portance verticale du rétro n'est pas modélisée : la frappe aérienne est réglée pour retomber sur le point visé
  (`match._launch_aerial`).

La rotation ne vit que pendant le premier vol (jusqu'au premier contact avec le sol) et tant que le joueur qui l'a
donnée (`spin_by`) est le dernier à avoir touché le ballon : tout autre contact l'efface (`match._step_free`)."""

from __future__ import annotations

import math

from v2engine import freinage
from v2engine.geometry import Vec2
from v2engine.hauteur import GROUND_HORIZONTAL_KEEP

MAGNUS_CL_MAX = 0.30  # plafond du coefficient de portance (Asai et al. 2007)
SPIN_DECAY_S = 5.0  # constante de temps de l'usure de la rotation
BOUNCE_SPIN_GAIN = 0.25  # pente de la vitesse gardée au rebond selon r·ω / vh
BOUNCE_KEEP_MIN = 0.70
BOUNCE_KEEP_MAX = 0.95
# Rétro des frappes aériennes du pied (passes et remises en l'air) : 6 tr/s, frappe sous le ballon.
AERIAL_BACKSPIN_RAD_S = -6.0 * 2.0 * math.pi

_R = freinage.BALL_RADIUS_M
# ½·ρ·A / m (1/m) : accélération de Magnus = `_K_LIFT · C_L · v²`
_K_LIFT = 0.5 * freinage.AIR_DENSITY_KG_M3 * math.pi * _R * _R / freinage.BALL_MASS_KG


def lift_coefficient(spin_rad_s: float, speed_mps: float) -> float:
    """Coefficient de portance `C_L = min(MAGNUS_CL_MAX, r·|ω| / v)` ; nul à l'arrêt ou sans rotation."""
    if speed_mps <= 0.0 or spin_rad_s == 0.0:
        return 0.0
    return min(MAGNUS_CL_MAX, _R * abs(spin_rad_s) / speed_mps)


def lateral_acceleration(speed_mps: float, side_spin_rad_s: float) -> float:
    """Accélération latérale signée (m/s²) d'un ballon à `speed_mps` : positive vers la gauche de sa course
    (`side_spin_rad_s` > 0, rotation dans le sens trigonométrique vue de dessus), négative vers la droite."""
    magnitude = _K_LIFT * lift_coefficient(side_spin_rad_s, speed_mps) * speed_mps * speed_mps
    return math.copysign(magnitude, side_spin_rad_s) if magnitude > 0.0 else 0.0


def spin_after(spin_rad_s: float, t: float) -> float:
    """Rotation restante après `t` secondes."""
    return spin_rad_s * math.exp(-max(0.0, t) / SPIN_DECAY_S)


def curl_velocity(velocity: Vec2, side_spin_rad_s: float, dt: float) -> Vec2:
    """Vitesse après un pas `dt` d'enroulé : tournée de `a·dt / v` radians (vers la gauche si `a` > 0), même norme."""
    speed = velocity.length()
    if speed <= 0.0 or side_spin_rad_s == 0.0 or dt <= 0.0:
        return velocity
    angle = lateral_acceleration(speed, side_spin_rad_s) * dt / speed
    c, s = math.cos(angle), math.sin(angle)
    return Vec2(velocity.x * c - velocity.y * s, velocity.x * s + velocity.y * c)


def bounce_keep(horizontal_mps: float, top_spin_rad_s: float) -> float:
    """Part de la vitesse horizontale gardée au rebond : 0,85 sans rotation, plus avec du lift (`top_spin_rad_s` > 0),
    moins avec du rétro, bornée à [`BOUNCE_KEEP_MIN`, `BOUNCE_KEEP_MAX`]."""
    if horizontal_mps <= 0.0 or top_spin_rad_s == 0.0:
        return GROUND_HORIZONTAL_KEEP
    keep = GROUND_HORIZONTAL_KEEP + BOUNCE_SPIN_GAIN * _R * top_spin_rad_s / horizontal_mps
    return min(BOUNCE_KEEP_MAX, max(BOUNCE_KEEP_MIN, keep))
