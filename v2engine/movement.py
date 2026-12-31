"""Modèle de vitesse, accélération et fatigue d'un joueur, dérivé des repères de
`Guide_attributs_joueurs.pdf` (Pace/Acceleration/Stamina). Modèle volontairement simple
(interpolation linéaire par repères) -- pas visé parfait d'entrée (décision du porteur du projet,
session /grill-me du 24/10/2026) : à recalibrer si le rendu le justifie."""

from __future__ import annotations

import math
from dataclasses import dataclass
from functools import lru_cache

from v2engine.condition import PlayerCondition, effective_rating
from v2engine.geometry import Vec2, clamp_to_pitch

KMH_TO_MS = 1.0 / 3.6

# Repères (note, km/h) du guide pour Pace : 99 -> 36-37, 50 -> 30, 10 -> 25.
_PACE_POINTS: tuple[tuple[float, float], ...] = ((10.0, 25.0), (50.0, 30.0), (99.0, 36.5))

# Montée en vitesse (ticket v2-collectif/25, validé le 29/10/2026) : modèle exponentiel du sprint
# v(t) = v_max·(1 − e^(−t/τ)) (Furusawa 1927 ; Samozino et Morin, profil force-vitesse), τ selon Acceleration.
# Accélération au départ v_max/τ : ~7,3 m/s² pour un joueur moyen, 10,1 m/s² au mieux. Réel : footballeurs pros
# F0 = 5,18 N/kg, V0 = 10,29 m/s, soit τ ≈ 2 s (PMC9819841, premier sprint).
_TAU_POINTS: tuple[tuple[float, float], ...] = ((11.0, 1.5), (55.0, 1.2), (99.0, 1.0))
# Freinage borné : à l'approche d'une cible et à toute baisse d'intensité. Réel : les freinages au-dessus de 3,5 m/s²
# sont fréquents en match, plus que les accélérations (Harper, Carling et Kiely 2019, Sports Medicine) ; valeur
# maximale non trouvée. `DECEL_MAX_MPS2` : la valeur commune d'avant le ticket v2-realisme/12a, gardée pour Agility 55.
DECEL_MAX_MPS2 = 7.0
# Freinage selon Agility (ticket v2-realisme/12a, valeurs recommandées et validées par délégation du propriétaire,
# 14/11/2026) : 6 m/s² à 11, 7 à 55 (la valeur commune d'avant : rythme de la base inchangé), 8 à 99 (linéaire ; écart
# 99/11 de 1,33, sous ceux d'Acceleration, 1,5, et de la rotation, 1,67 : le freinage dépend aussi de la force des
# jambes, hors Agility). Depuis 7 m/s : arrêt en 4,1 m à 11, 3,5 m à 55, 3,1 m à 99. Chiffres réels par niveau : non
# trouvés.
_DECEL_POINTS: tuple[tuple[float, float], ...] = ((11.0, 6.0), (55.0, DECEL_MAX_MPS2), (99.0, 8.0))  # m/s²
# Virage selon Agility (ticket v2-realisme/12b, valeurs recommandées et validées par délégation du propriétaire,
# 14/11/2026) : la part de la variation de vitesse perpendiculaire à la course (accélération latérale, v²/R) est bornée,
# 4,5 m/s² à 11, 5,5 à 55, 6,5 à 99 (linéaire) ; la part le long de la course (accélérer, freiner) reste celle de la
# montée en vitesse et du freinage (12a). Un virage serré dure donc plus longtemps, et le freinage qui l'accompagne fait
# perdre plus de vitesse. Ordre de grandeur réel : course en courbe sur le rond central (rayon 9,15 m) vers 7 m/s, soit
# environ 5,4 m/s² (tests de « curve sprint » ; valeur par niveau non trouvée). Sous `LATERAL_FREE_MPS` (2 m/s), pas de
# borne : le joueur pivote sur un appui. Pas de double comptage avec le 07b : celui-ci plafonne la vitesse selon le cap
# (corps pas encore tourné) ; ce ticket borne la courbure de la trajectoire, quel que soit le cap.
_LATERAL_POINTS: tuple[tuple[float, float], ...] = ((11.0, 4.5), (55.0, 5.5), (99.0, 6.5))  # m/s²
LATERAL_FREE_MPS = 2.0
ARRIVAL_DEADZONE_M = 0.1  # en deçà, le joueur est arrivé : il ne vise plus aucune vitesse

# Réserve d'énergie (ticket v2-realisme/12e, constantes recommandées et retenues par délégation du propriétaire,
# 11/11/2026), modèle à deux paramètres de la famille vitesse critique / D' (W' balance, Skiba 2012) : la course
# au-dessus de `AEROBIC_SPEED_MPS` (14,4 km/h, haut du trot de Bradley 2009) vide la réserve de l'excès de vitesse
# (m), la course en dessous la recharge à un débit fixe ; Stamina règle la taille et le débit. Valeurs de modèle
# (taille, débit, genou, plancher) : non trouvées telles quelles, calées sur l'effort mesuré du banc après 12d
# (médiane 1 035 m d'excès par match et par joueur de champ, 5 080 s sous 14,4 km/h), puis recharge choisie sur 6 matchs
# entre trois candidates : course au-dessus de 19,8 km/h, dernier quart d'heure réglementaire contre le premier, − 21 %
# pour tous (repère 10 à 30 %), − 27 % sous Stamina 75, − 7 % à 75 et plus et qu'un Stamina haut ne baisse presque pas (guide : bonne Stamina stable
# jusqu'à la 85e, mauvaise Stamina "s'éteint dès la 60e-65e").
AEROBIC_SPEED_MPS = 4.0
_RESERVE_POINTS: tuple[tuple[float, float], ...] = ((5.0, 500.0), (55.0, 1000.0), (99.0, 1500.0))  # m d'excès
# Coût de l'effort (ticket v2-realisme/L109, modèle et constantes validés par le propriétaire le 09/12/2026) : famille de
# la puissance métabolique (di Prampero 2005, Osgnach 2010), où l'accélération coûte cher et le coût croît plus vite
# que la vitesse. Au-dessus de `AEROBIC_SPEED_MPS`, la réserve se vide de `FAST_RUN_COST` × (excès en m/s)² par
# seconde (un sprint à 30 km/h coûte 11 fois plus par seconde qu'une course à 19 km/h) ; chaque m/s gagné coûte
# `ACCELERATION_COST_M`. Elle ne se recharge qu'en marchant (sous `WALK_SPEED_MPS`, 7,2 km/h) sans accélérer ; le trot
# entre les deux est neutre. `FAST_RUN_COST` calé hors match sur 12 matchs (attaquants vers 0,62 en fin de match,
# cible 0,60-0,65 du propriétaire) ; débit de recharge : moitié de celui du 12e.
FAST_RUN_COST = 0.06  # m de réserve par seconde et par (m/s)² d'excès
ACCELERATION_COST_M = 0.1  # m de réserve par m/s gagné
WALK_SPEED_MPS = 7.2 * KMH_TO_MS
_RECOVERY_POINTS: tuple[tuple[float, float], ...] = ((5.0, 0.03), (55.0, 0.075), (99.0, 0.15))  # m/s en marchant ;
# rapportée à la réserve, la recharge croît aussi avec Stamina (5 : 0,006 % par seconde ; 99 : 0,010 %)
# Format court (`format-court/01`, propriétaire, 31/12/2026 : la fatigue va aussi vite que le chrono, « comme sur 90 min ») :
# un match demande environ trois fois moins de temps de course qu'avant ; chaque effort et chaque repos comptent donc trois
# fois. Mesuré sur 200 matchs : avant-centre à 0,64 à la fin, ailiers 0,69, hors temps additionnel (cible 0,60 à 0,65 du
# 09/12/2026) ; sans ce facteur, 0,87 à 0,89. La réserve de sprint (récupération en 20 à 40 s) reste en temps réel.
# 2,75 au `format-court/03i` : 3 x 26,4 / 28,8, un match à l'écran accéléré joue 9 % de temps en plus ; fatigue finale inchangée.
EFFORT_SCALE = 2.75
FATIGUE_KNEE = 0.9  # au-dessus de 90 % de sa réserve, aucune perte de vitesse ; en dessous, perte progressive
# (0,8 au 12e ; 0,9 au ticket v2-realisme/L109, choisi par le propriétaire le 09/12/2026 sur sonde de 12 matchs)
FATIGUE_FLOOR = 0.6  # réserve vide : 60 % de sa vitesse max
# Sprints répétés (ticket v2-realisme/12f, valeurs recommandées et validées par délégation du propriétaire, 14/11/2026) :
# une réserve rapide (anaérobie, famille W' de Skiba) se vide de l'excès de vitesse au-dessus de `SPRINT_SPEED_MPS`
# (25 km/h, seuil de sprint du banc, 01d) et se recharge sous ce seuil vers le plein, exponentiellement, avec une
# constante de temps selon Stamina (40 s à 5, 30 s à 55, 20 s à 99 ; la phosphocréatine se reconstitue à moitié en
# 20 à 30 s, Glaister 2005, ordre de grandeur). Taille `SPRINT_RESERVE_M` : un sprint de 30 m départ arrêté en vide
# environ 22 %. Sous `SPRINT_KNEE` de réserve, la part de sa vitesse max au-dessus du seuil de sprint baisse comme la
# racine de (réserve / genou) ; vide, il ne dépasse plus 25 km/h. Natural Fitness reste hors du match (D-V10). Réel :
# baisse de 3 à 8 % sur une série de sprints courts avec 20 à 30 s de récupération (tests de répétition des sprints,
# ordre de grandeur, mesurée sur le TEMPS de sprint, accélération comprise) ; valeurs du modèle non trouvées telles
# quelles, calées en scène (Pace 80, Stamina 55, 5 sprints de 30 m) : 1er sprint intact ; 5e sprint −4,9 % de pointe à
# 10 s d'intervalle, mais −2,3 % à 20 s et −1,0 % à 30 s : SOUS le repère réel (réserve A2 de l'expert au 12f), d'autant
# que seule la vitesse au-dessus de 25 km/h vide la réserve (l'accélération ne se fatigue pas). Recalage (recharge plus
# lente, ou vidange par la puissance métabolique, accélérations comprises) laissé à la calibration finale. −0,2 % à
# 60 s ; sprint de 60 m d'une traite : −5 % entre la pointe et l'arrivée.
SPRINT_SPEED_MPS = 25.0 * KMH_TO_MS
SPRINT_RESERVE_M = 20.0  # m d'excès de vitesse au-dessus du seuil de sprint
SPRINT_KNEE = 0.8
_SPRINT_RECOVERY_TAU_POINTS: tuple[tuple[float, float], ...] = ((5.0, 40.0), (55.0, 30.0), (99.0, 20.0))  # s

# Orientation du corps (ticket v2-realisme/07a, valeurs recommandées et validées par délégation du propriétaire,
# 12/11/2026) : le cap (`PlayerState.facing`, direction du corps, distincte de la vitesse) tourne vers la direction
# voulue d'au plus `turn_rate_rad_s(Agility)` par seconde. Direction voulue : le
# sens de course au-dessus de `FACING_RUN_SPEED_MPS` (19,8 km/h, seuil de course rapide du banc), le ballon sinon.
# Demi-tour en 0,5 s : ordre de grandeur, vitesse angulaire réelle du corps d'un footballeur non trouvée. Sans effet sur
# le jeu avant 07b, 07c et 07e : tracé et affiché seulement.
TURN_RATE_RAD_S = math.radians(360.0)  # Agility 55 (note moyenne de la base)
# Vitesse angulaire selon Agility (ticket v2-realisme/07f, valeurs recommandées et validées par délégation du
# propriétaire, 13/11/2026), mêmes repères linéaires que Pace et Acceleration : demi-tour en 0,67 s à 11, 0,5 s à 55,
# 0,4 s à 99 (écart 99/11 de 1,67, proche de celui d'Acceleration, 1,5). Vitesse angulaire réelle : non trouvée.
_TURN_POINTS: tuple[tuple[float, float], ...] = ((11.0, 270.0), (55.0, 360.0), (99.0, 450.0))  # degrés par seconde
FACING_RUN_SPEED_MPS = 19.8 * KMH_TO_MS
# Déplacement selon l'orientation (ticket v2-realisme/07b, valeurs proposées et validées par le propriétaire,
# 13/11/2026) : la vitesse max dépend de l'angle entre la direction voulue et le cap. Pleine vitesse jusqu'à 45°,
# 80 % à 90° (pas chassés, chiffre réel non trouvé), 65 % à 180° (à reculons ; réel : 29 % plus lent que vers l'avant
# sur les 20 premiers mètres, 21 footballeurs universitaires, J Sports Sci 2021 ; vitesse de pointe non trouvée).
_DIRECTION_SPEED_POINTS: tuple[tuple[float, float], ...] = ((45.0, 1.0), (90.0, 0.80), (180.0, 0.65))  # degrés, part
# Se retourner ou reculer (07b) : il tourne le corps vers sa course quand sa cible est à `TURN_TO_RUN_DISTANCE_M` ou
# plus et que le ballon est à plus de `BALL_FREE_ANGLE_DEG` de sa course (en deçà, regarder le ballon ne coûte rien) ;
# il revient face au ballon sous `BACK_TO_BALL_DISTANCE_M`. Seuil de rentabilité : un demi-tour (0,5 s) contre 35 % de
# vitesse perdue à reculons, environ 7,7 m à 30 km/h. Bande de `FACING_RUN_BAND_MPS` autour du seuil de course rapide
# (réserve A1 de l'expert au 07a : pas de flottement du cap autour de 19,8 km/h).
TURN_TO_RUN_DISTANCE_M = 8.0
BACK_TO_BALL_DISTANCE_M = 6.0
BALL_FREE_ANGLE_DEG = 45.0
# Bande sur le cône du ballon (réserve A2 de l'expert au 07b, validée par le propriétaire le 13/11/2026) : retourné vers
# sa course, il ne revient face au ballon que quand celui-ci rentre à 40° de sa course (pas de cap qui tremble à 45°).
BALL_CONE_BAND_DEG = 5.0
FACING_RUN_BAND_MPS = 0.3


# Cache borné (ticket v2-realisme/L159) : `_lerp` reçoit aussi des valeurs continues (angle entre le cap et la course,
# notes modulées), qui ajoutaient environ 1,15 million d'entrées (180 Mo) par match sans limite ; les repères d'attributs,
# eux, reviennent sans cesse et restent en cache. Fonction pure : résultats identiques au bit près.
@lru_cache(maxsize=4096)
def _lerp(note: float, points: tuple[tuple[float, float], ...]) -> float:
    """Interpolation linéaire par repères, bornée aux extrémités (jamais d'extrapolation hors de
    la plage connue)."""
    clamped = min(max(note, points[0][0]), points[-1][0])
    for (n0, v0), (n1, v1) in zip(points, points[1:]):
        if n0 <= clamped <= n1:
            ratio = (clamped - n0) / (n1 - n0) if n1 > n0 else 0.0
            return v0 + ratio * (v1 - v0)
    return points[-1][1]


def max_speed_mps(pace: float) -> float:
    return _lerp(pace, _PACE_POINTS) * KMH_TO_MS


def accel_tau_s(acceleration: float) -> float:
    """Constante de temps τ (s) de la montée en vitesse : 63 % de la vitesse visée après τ."""
    return _lerp(acceleration, _TAU_POINTS)


def distance_covered_m(start_speed: float, max_speed: float, tau_s: float, duration_s: float) -> float:
    """Distance (m) parcourue en `duration_s` en ligne droite, depuis `start_speed` vers `max_speed`, selon la montée en
    vitesse de `step` (v(t) = vmax + (v0 - vmax)·e^(-t/τ), τ selon Acceleration) intégrée : vmax·T - (vmax - v0)·τ·(1 -
    e^(-T/τ)). Sans freinage, virage ni fatigue (ticket v2-realisme/43g, réserve A1 de l'expert)."""
    return max_speed * duration_s - (max_speed - start_speed) * tau_s * (1.0 - math.exp(-duration_s / tau_s))


def reach_in_m(state: PlayerState, point: Vec2, duration_s: float) -> float:
    """Distance que `state` couvre en `duration_s` vers `point` (ticket v2-realisme/43g) : depuis sa vitesse dans cette
    direction (nulle s'il s'en éloigne), mêmes Pace et Acceleration que `step` (`distance_covered_m`)."""
    to_point = point - state.position
    length = to_point.length()
    start = max(0.0, (state.velocity.x * to_point.x + state.velocity.y * to_point.y) / length) if length > 0.0 else 0.0
    return distance_covered_m(start, max_speed_mps(state.pace), accel_tau_s(state.acceleration), duration_s)


def decel_max_mps2(agility: float) -> float:
    """Freinage maximal (m/s²) selon Agility (ticket v2-realisme/12a)."""
    return _lerp(agility, _DECEL_POINTS)


def lateral_max_mps2(agility: float) -> float:
    """Accélération latérale maximale (m/s²) selon Agility (ticket v2-realisme/12b)."""
    return _lerp(agility, _LATERAL_POINTS)


def limit_turn(velocity: Vec2, new_velocity: Vec2, lateral_max: float, dt: float) -> Vec2:
    """`new_velocity` dont la part perpendiculaire à `velocity` est bornée à `lateral_max · dt` (ticket 12b) ; la part le
    long de la course est gardée. Sous `LATERAL_FREE_MPS`, inchangée."""
    speed = velocity.length()
    if speed < LATERAL_FREE_MPS:
        return new_velocity
    ux, uy = velocity.x / speed, velocity.y / speed
    change = new_velocity - velocity
    along = change.x * ux + change.y * uy
    lateral = Vec2(change.x - along * ux, change.y - along * uy)
    cap = lateral_max * dt
    if lateral.length() <= cap:
        return new_velocity
    return velocity + Vec2(along * ux, along * uy) + lateral * (cap / lateral.length())


def turn_rate_rad_s(agility: float) -> float:
    """Vitesse angulaire maximale du corps (rad/s) selon Agility (ticket 07f)."""
    return math.radians(_lerp(agility, _TURN_POINTS))


def direction_speed_factor(facing: Vec2, direction: Vec2) -> float:
    """Part de la vitesse max (0,65-1) selon l'angle entre le cap `facing` et la direction de course `direction`
    (ticket 07b) : de face, de côté (pas chassés) ou à reculons. Direction nulle : 1."""
    length = direction.length()
    if length < 1e-9:
        return 1.0
    cos = max(-1.0, min(1.0, (facing.x * direction.x + facing.y * direction.y) / (facing.length() * length)))
    return _lerp(math.degrees(math.acos(cos)), _DIRECTION_SPEED_POINTS)


def faces_run(was_facing_run: bool, speed: float, to_target: Vec2, look_at: Vec2 | None, position: Vec2,
              target_velocity: Vec2 = Vec2(0.0, 0.0), backpedal_speed: float = math.inf) -> bool:
    """Le joueur tourne-t-il le corps vers sa course plutôt que vers le ballon (tickets 07a et 07b) ? En course rapide
    (au-dessus de 19,8 km/h) ; sinon, ballon hors de sa course, et cible lointaine ou qui s'éloigne dans le sens de sa
    course plus vite que `backpedal_speed` (sa vitesse à reculons : à reculons, il la perdrait ; réserve A1 de l'expert
    au 07b, l'appel dans le dos du défenseur au marquage). Bandes d'hystérésis sur la vitesse, la distance et le cône du
    ballon, selon son choix du pas précédent `was_facing_run`."""
    band = FACING_RUN_BAND_MPS if was_facing_run else -FACING_RUN_BAND_MPS
    if speed >= FACING_RUN_SPEED_MPS - band:
        return True
    distance = to_target.length()
    if look_at is None or distance < 1e-9:
        return False
    to_ball = look_at - position
    if to_ball.length() < 1e-9:
        return False
    cos = (to_ball.x * to_target.x + to_ball.y * to_target.y) / (to_ball.length() * distance)
    free_cone = BALL_FREE_ANGLE_DEG - (BALL_CONE_BAND_DEG if was_facing_run else 0.0)
    if cos >= math.cos(math.radians(free_cone)):
        return False
    fleeing = (target_velocity.x * to_target.x + target_velocity.y * to_target.y) / distance
    if fleeing > backpedal_speed:
        return True
    return distance >= (BACK_TO_BALL_DISTANCE_M if was_facing_run else TURN_TO_RUN_DISTANCE_M)


def energy_factor(energy: float) -> float:
    """Multiplicateur de vitesse max (0-1) selon la part de réserve restante `energy` (ticket 12e)."""
    return FATIGUE_FLOOR + (1.0 - FATIGUE_FLOOR) * min(1.0, energy / FATIGUE_KNEE)


def sprint_cap_mps(max_speed: float, sprint_energy: float) -> float:
    """Vitesse max permise par la réserve rapide (ticket 12f) : entière au-dessus de `SPRINT_KNEE` ; en dessous, la part
    au-dessus du seuil de sprint réduite comme la racine de (réserve / genou) ; vide, le seuil de sprint. Joueur plus
    lent que le seuil : inchangée."""
    if max_speed <= SPRINT_SPEED_MPS:
        return max_speed
    return SPRINT_SPEED_MPS + (max_speed - SPRINT_SPEED_MPS) * min(1.0, math.sqrt(max(0.0, sprint_energy) / SPRINT_KNEE))


def time_to_cover_s(v0: float, vmax: float, tau: float, distance: float) -> float:
    """Temps (s) pour couvrir `distance` en ligne droite depuis `v0`, avec la montée en vitesse du moteur : inverse de
    `distance_covered_m` (ticket v2-realisme/L163, DEC-076). Méthode de Newton, monotone : la distance couverte croît
    avec le temps, convexe si v0 <= vmax (départ du majorant d / vmax + τ·(1 − v0 / vmax)), concave sinon (départ du
    minorant d / v0). Remplace la bissection de `decision` (même résultat à moins d'une microseconde, plus rapide)."""
    return _straight_run_s(v0, vmax, tau, distance) if distance > 0.0 else 0.0


def _straight_run_s(v0: float, vmax: float, tau: float, distance: float, start_s: float | None = None) -> float:
    """`time_to_cover_s` sans sa garde : vitesse de départ et distance négatives comprises (`first_pass_s`). `start_s` :
    instant connu avant l'arrivée, d'où partir (plus court) ; ignoré si le joueur recule encore à cet instant."""
    t = start_s
    if t is None or v0 < 0.0 and vmax <= (vmax - v0) * math.exp(-t / tau):
        t = distance / vmax + tau * (1.0 - v0 / vmax) if v0 <= vmax else distance / v0
    for _ in range(50):
        decay = math.exp(-t / tau)
        gap = vmax * t - (vmax - v0) * tau * (1.0 - decay) - distance
        step = gap / (vmax - (vmax - v0) * decay)
        t -= step
        if abs(step) < 1e-12:
            break
    return t


def first_pass_s(along: float, side: float, length: float, vmax: float, tau: float) -> float:
    """Premier instant où un joueur peut passer par un point situé à `length`, depuis un élan de `along` vers ce point et
    de `side` (>= 0) de côté, avec la montée en vitesse du moteur (ticket v2-realisme/L164c2) : le point entre dans le
    disque atteignable, de centre v·g et de rayon vmax·(T − g), g = τ·(1 − e^(−T/τ)). Le temps d'une course droite dans une direction fixe
    minore cet instant tant que le point est devant dans cette direction, et lui est tangent si elle va du centre du
    disque au point : on part d'une direction approchée (celle de l'arrivée d'une course droite), puis on la refait, sans
    jamais dépasser le premier passage (une fenêtre très courte près du point n'est pas sautée). Élan nul de côté : la
    course droite."""
    if side <= 0.0:
        return _straight_run_s(along, vmax, tau, length)
    t = length / vmax + tau * (1.0 - along / vmax) if along <= vmax else length / along
    gain = tau * (1.0 - math.exp(-t / tau))
    x, y = length - along * gain, side * gain
    if x > 0.0:
        gap = math.sqrt(x * x + y * y)
        t = _straight_run_s((along * x - side * y) / gap, vmax, tau, length * x / gap)
    else:  # il a déjà passé le point à cet instant : la ligne droite vers le point
        t = _straight_run_s(along, vmax, tau, length)
    while True:
        gain = tau * (1.0 - math.exp(-t / tau))
        x, y = length - along * gain, side * gain
        gap = math.sqrt(x * x + y * y)
        if gap - vmax * (t - gain) < 1e-12:  # précision de Newton, comme `time_to_cover_s`
            break
        after = _straight_run_s((along * x - side * y) / gap, vmax, tau, length * x / gap, t)
        if after - t < 1e-12:
            break
        t = after
    return t


def time_to_reach_s(state: PlayerState, point: Vec2, delay_s: float = 0.0) -> float:
    """Temps (s) pour que `state` passe par `point` (tickets v2-realisme/L163, DEC-076, et L164c2) : pendant `delay_s`
    (délai choisi par l'appelant, 0 par défaut) il garde sa vitesse ; puis il freine la part de son élan contraire au
    point (`decel_max_mps2`, Agility : temps et chemin comptés), et court au point depuis l'élan qui lui reste, de côté
    compris (`first_pass_s`), avec la montée en vitesse de `step` (τ selon Acceleration) vers la vitesse qu'il peut
    atteindre à cet instant (`reachable_speed_mps` : Pace, réserve d'énergie, réserve rapide). Distance nulle :
    `delay_s`."""
    velocity = state.velocity
    start = state.position + velocity * delay_s if delay_s > 0.0 else state.position
    x, y = point.x - start.x, point.y - start.y
    length = math.hypot(x, y)
    if length < 1e-9:
        return delay_s
    along = (velocity.x * x + velocity.y * y) / length
    side = abs(velocity.x * y - velocity.y * x) / length
    if along < 0.0:  # freiné d'abord : il recule encore et glisse de côté pendant ce temps
        brake_s = -along / decel_max_mps2(effective_rating(state, "Agility"))
        ahead, drift = length - 0.5 * along * brake_s, side * brake_s
        length = math.hypot(ahead, drift)
        along, side = -side * drift / length, side * ahead / length
        delay_s += brake_s
    return delay_s + first_pass_s(along, side, length, reachable_speed_mps(state), accel_tau_s(state.acceleration))


REACH_BOUND_TOLERANCE = 1e-9  # tolérance de calcul (précision de Newton, 1e-12), pas une constante produit


def reaches_by(state: PlayerState, point: Vec2, t_s: float) -> bool:
    """`time_to_reach_s(state, point) <= t_s`, même résultat (ticket v2-realisme/L164b, optimisation exacte) : la vitesse
    ne dépasse jamais max(vitesse actuelle, vitesse atteignable) (montée ou descente monotone de `time_to_cover_s`),
    donc distance / ce maximum est une borne inférieure du temps d'arrivée ; au-delà de `t_s` (à la tolérance de calcul
    près), pas besoin du calcul exact."""
    distance = state.position.distance_to(point)
    if distance < 1e-9:
        return t_s >= 0.0  # même seuil que `time_to_reach_s` (distance nulle : 0)
    ceiling = max(state.velocity.length(), reachable_speed_mps(state))
    if distance > t_s * ceiling * (1.0 + REACH_BOUND_TOLERANCE):
        return False
    return time_to_reach_s(state, point) <= t_s


MEETING_STEP_S = 0.1  # pas de recherche de `time_to_meet_s`, celui du moteur ; calcul seulement : un passage plus bref est retrouvé


def _gap_m(state: PlayerState, point: Vec2, t_s: float) -> float:
    """Distance (m) qui manque à `state` pour être en `point` à l'instant `t_s` ; 0 ou moins : il peut y être. Même modèle que
    `time_to_reach_s` (élan contraire freiné, puis disque atteignable)."""
    velocity = state.velocity
    x, y = point.x - state.position.x, point.y - state.position.y
    length = math.hypot(x, y)
    if length < 1e-9:  # sur le point : tout son élan l'en éloigne, il doit s'arrêter et revenir
        along, side = -velocity.length(), 0.0
    else:
        along, side = (velocity.x * x + velocity.y * y) / length, abs(velocity.x * y - velocity.y * x) / length
    top_mps = reachable_speed_mps(state)
    if along < 0.0:
        brake_s = -along / decel_max_mps2(effective_rating(state, "Agility"))
        ahead, drift = length - 0.5 * along * brake_s, side * brake_s
        length, t_s = math.hypot(ahead, drift), t_s - brake_s
        if t_s < 0.0:  # il freine encore : le temps de freinage qui reste compte aussi (continu à la fin du freinage)
            return length - top_mps * t_s
        along, side = -side * drift / length, side * ahead / length
    tau = accel_tau_s(state.acceleration)
    gain = tau * (1.0 - math.exp(-t_s / tau))
    return math.hypot(length - along * gain, side * gain) - top_mps * (t_s - gain)


def can_be_at(state: PlayerState, point: Vec2, t_s: float, reach_m: float = 0.0) -> bool:
    """`state` peut-il être en `point` À l'instant `t_s` (ticket v2-realisme/L164d) ? Y être passé avant ne suffit pas : un
    joueur lancé ne peut pas s'y arrêter pour attendre. `reach_m` : l'avoir à cette distance suffit (ticket L101)."""
    return _gap_m(state, point, t_s) <= reach_m + REACH_BOUND_TOLERANCE


def way_to(state: PlayerState, point: Vec2, t_s: float) -> Vec2:
    """Chemin (m) que `state` doit encore ajouter à son élan pour être en `point` à l'instant `t_s` (ticket v2-realisme/L101) :
    la direction où courir. Même modèle que `can_be_at`, qui compte cette compensation ; courir droit vers le point, lancé de
    côté, le ferait dériver et passer à côté."""
    tau = accel_tau_s(state.acceleration)
    return point - state.position - state.velocity * (tau * (1.0 - math.exp(-t_s / tau)))


def first_within_s(state: PlayerState, start: Vec2, end: Vec2, t0: float, t1: float, reach_m: float) -> float | None:
    """Premier instant, de `t0` à `t1`, où `state` peut avoir à `reach_m` de lui une cible qui va droit de `start` à `end`
    (ticket v2-realisme/L101) ; `None` : jamais. Même modèle que `can_be_at` : lancé vers la cible, il la touche au passage,
    sans avoir à s'arrêter sur un point. Une cible qui le croise entre les deux est retrouvée comme dans `time_to_meet_s`."""
    span = t1 - t0

    def gap(t: float) -> float:
        return _gap_m(state, start + (end - start) * ((t - t0) / span), t) - reach_m
    before = gap(t0)
    if before <= REACH_BOUND_TOLERANCE:
        return t0
    after, low, high = gap(t1), t0, t1
    if after > REACH_BOUND_TOLERANCE:
        closing_m = start.distance_to(end) + 2.0 * max(state.velocity.length(), reachable_speed_mps(state)) * span
        crossing = _crossing(gap, t0, t1) if min(before, after) < closing_m else None
        if crossing is None:
            return None
        low, high = crossing
    for _ in range(12):  # à moins de 1e-4 s près
        middle = 0.5 * (low + high)
        low, high = (low, middle) if gap(middle) <= REACH_BOUND_TOLERANCE else (middle, high)
    return high


def time_to_meet_s(state: PlayerState, place: Vec2, velocity: Vec2) -> float:
    """Temps (s) pour que `state` rejoigne une cible en mouvement (ticket v2-realisme/L164d, DEC-288) : premier instant T où
    il peut être (`can_be_at`) là où elle sera, `place + velocity × T` bornée au terrain (toujours une réponse, même face
    à une cible plus rapide). Recherche pas à pas ; entre deux pas, la cible peut croiser le joueur puis lui échapper : si
    l'écart passe par un creux, on cherche son fond. Cible immobile : `time_to_reach_s`."""
    speed = velocity.length()
    if speed < 1e-9:
        return time_to_reach_s(state, place)

    def gap(t: float) -> float:
        return _gap_m(state, clamp_to_pitch(place + velocity * t), t)
    ceiling = max(state.velocity.length(), reachable_speed_mps(state))
    low = state.position.distance_to(place) / (ceiling + speed)  # jamais avant
    before = gap(low)
    if before <= REACH_BOUND_TOLERANCE:
        return low
    while True:
        high = low + MEETING_STEP_S
        after = gap(high)
        if after <= REACH_BOUND_TOLERANCE:
            break
        if min(before, after) < (ceiling + speed) * MEETING_STEP_S:  # assez près pour se croiser entre les deux
            crossing = _crossing(gap, low, high)
            if crossing is not None:
                low, high = crossing
                break
        low, before = high, after
    for _ in range(20):  # à 1e-7 s près
        middle = 0.5 * (low + high)
        if gap(middle) <= REACH_BOUND_TOLERANCE:
            high = middle
        else:
            low = middle
    return high


def _crossing(gap, low: float, high: float) -> tuple[float, float] | None:
    """Premier passage de `gap` à 0 entre `low` et `high`, par dixièmes d'intervalle : (instant où il est encore positif,
    instant où il ne l'est plus) ; `None` sans passage. Un creux entre deux dixièmes est fouillé (section dorée)."""
    times = [low + (high - low) * k / 10.0 for k in range(11)]
    gaps = [gap(t) for t in times]
    ratio = 0.5 * (math.sqrt(5.0) - 1.0)
    for k in range(1, 11):
        if gaps[k] <= REACH_BOUND_TOLERANCE:
            return times[k - 1], times[k]
        if k == 10 or gaps[k] > gaps[k - 1] or gaps[k] > gaps[k + 1]:
            continue
        start, end = times[k - 1], times[k + 1]  # creux autour de `times[k]`
        a, b = end - ratio * (end - start), start + ratio * (end - start)
        at_a, at_b = gap(a), gap(b)
        for _ in range(12):
            if min(at_a, at_b) <= REACH_BOUND_TOLERANCE:
                return times[k - 1], a if at_a <= REACH_BOUND_TOLERANCE else b
            if at_a < at_b:
                end, b, at_b = b, a, at_a
                a = end - ratio * (end - start)
                at_a = gap(a)
            else:
                start, a, at_a = a, b, at_b
                b = start + ratio * (end - start)
                at_b = gap(b)
    return None


def reachable_speed_mps(state: PlayerState) -> float:
    """Vitesse max que `state` peut atteindre à cet instant (ticket v2-realisme/L08a) : sa vitesse de pointe (Pace)
    réduite par sa réserve d'énergie (12e), plafonnée par sa réserve rapide (12f). Même valeur que le plafond de `step`
    avant la part d'intensité ; lue par les calculs de temps d'arrivée et de hauteur de ligne."""
    return sprint_cap_mps(max_speed_mps(state.pace) * energy_factor(state.condition.energy),
                          state.condition.sprint_energy)


def spend_sprint_energy(sprint_energy: float, stamina: float, speed_mps: float, dt: float) -> float:
    """Part de réserve rapide après `dt` secondes à `speed_mps` (ticket 12f) : l'excès au-dessus du seuil de sprint la
    vide ; sous ce seuil, elle revient vers le plein avec une constante de temps selon Stamina ; bornée à [0, 1]."""
    excess = speed_mps - SPRINT_SPEED_MPS
    if excess > 0.0:
        return max(0.0, sprint_energy - excess * dt / SPRINT_RESERVE_M)
    return min(1.0, 1.0 - (1.0 - sprint_energy) * math.exp(-dt / _lerp(stamina, _SPRINT_RECOVERY_TAU_POINTS)))


def spend_energy(energy: float, stamina: float, speed_mps: float, dt: float, speed_gain_mps: float = 0.0) -> float:
    """Part de réserve après `dt` secondes à `speed_mps` avec un gain de vitesse `speed_gain_mps` sur le pas (tickets
    12e et v2-realisme/L109) : la course au-dessus de 14,4 km/h la vide comme le carré de l'excès, l'accélération
    selon le gain ; elle se recharge en marchant sans accélérer ; le trot est neutre. Bornée à [0, 1]."""
    reserve = _lerp(stamina, _RESERVE_POINTS) / EFFORT_SCALE
    gain = max(0.0, speed_gain_mps)
    if speed_mps < WALK_SPEED_MPS and gain == 0.0:
        delta = _lerp(stamina, _RECOVERY_POINTS) * dt
    else:
        excess = max(0.0, speed_mps - AEROBIC_SPEED_MPS)
        delta = -(FAST_RUN_COST * excess * excess * dt + ACCELERATION_COST_M * gain)
    return min(1.0, max(0.0, energy + delta / reserve))


@dataclass
class PlayerState:
    name: str
    team: str
    poste: str
    position: Vec2
    velocity: Vec2
    pace: float
    acceleration: float
    stamina: float
    home_target: Vec2  # position de formation à rejoindre hors pressing du ballon (voir match.py)
    radius_m: float = 0.3
    # Attributs bruts du joueur (voir `ligue1sim.players.Player.attributes`), lus par la façade
    # `condition.effective_rating` (ticket v2-realisme/19a) -- `pace`/`acceleration`/`stamina` ci-dessus restent
    # des champs dédiés (chemin chaud, lu à chaque tick par `step`) ; ailleurs, ils passent aussi par la façade.
    attributes: dict[str, int] | None = None
    role: str = ""  # rôle du joueur (voir `roles.py`), ticket v2-realisme/02c ; sans effet sur le jeu avant 02d/02e/09
    # intensité de son style calculé (`style_joueur.StyleResult.intensite`, 1 = médiane de sa famille de postes) : règle
    # l'ampleur des décalages de place de son rôle (`bloc.style_expression`, chantier v2-styles-joueurs, ticket 02)
    style_intensity: float = 1.0
    # personnalité balle au pied (`personnalite.personality`, format-court/02) ; None : aucun penchant
    personality: tuple | None = None
    condition: PlayerCondition = PlayerCondition()  # état qui module l'expression des notes (19a ; réserve, 12e)
    facing: Vec2 = Vec2(1.0, 0.0)  # cap du corps, vecteur unitaire (ticket v2-realisme/07a) ; borne la vitesse (07b)
    facing_run: bool = False  # corps tourné vers sa course plutôt que vers le ballon (07b, hystérésis du choix)
    # évitement des coéquipiers (ticket v2-realisme/11f) : côté retenu (1 gauche, -1 droite, 0 aucun) et sa fin (s) ;
    # tenus par `match._step_player` (`step` ne les lit pas)
    avoid_side: int = 0
    avoid_side_until_s: float = 0.0
    # taille (m) de la fiche (`Player.taille_fm`), `None` si inconnue : repli sur la médiane du poste
    # (`portee.neutral_height_m`, ticket v2-hauteur-ballon/03a)
    height_m: float | None = None
    # gardien qui a le ballon en main (ticket v2-attributs-restants/03c2) : il l'a capté, ou pris dans sa surface sur un
    # ballon qui ne vient pas de son équipe ; retombe à faux dès qu'il ne l'a plus (`match.simulate_match`)
    in_hands: bool = False
    # geste en déséquilibre (ticket v2-attributs-contextes/06, lot L15) : pénalité du moment (0 : stable) et sa fin (s) ;
    # posées au contact perdu (`match._unsettle`), lues par le contrôle et la frappe, effacées par `match.simulate_match`
    off_balance: float = 0.0
    off_balance_until_s: float = 0.0
    # part du fouet du cou au contact de la tête (ticket v2-realisme/L55c, `tete.neck_share`) : posée seulement sur le
    # double qui juge et joue la tête (`decision.header_twin`) ; 1 sur le joueur du match
    neck_share: float = 1.0
    with_head: bool = False  # vrai sur ce double seulement : il joue de la tête (ticket v2-realisme/L100c)
    # gardien encore au sol après un plongeon (ticket v2-attributs-restants/L37b) : temps restant (s), posé seulement sur
    # la copie que lisent le tireur et la frappe (`gardien.on_the_ground`) ; 0 sur le joueur du match
    down_s: float = 0.0


def turn_toward(facing: Vec2, desired: Vec2, max_angle_rad: float) -> Vec2:
    """Cap `facing` tourné vers la direction `desired` d'au plus `max_angle_rad`, par le plus court côté (ticket
    v2-realisme/07a). Direction nulle : le cap ne bouge pas."""
    if desired.length() < 1e-9:
        return facing
    current, wanted = math.atan2(facing.y, facing.x), math.atan2(desired.y, desired.x)
    delta = (wanted - current + math.pi) % (2.0 * math.pi) - math.pi
    angle = current + max(-max_angle_rad, min(max_angle_rad, delta))
    return Vec2(math.cos(angle), math.sin(angle))


def desired_facing(position: Vec2, velocity: Vec2, look_at: Vec2 | None, turning: bool = False,
                   facing_run: bool | None = None, posture: Vec2 | None = None) -> Vec2:
    """Direction où le joueur veut tourner le corps (ticket 07a) : sens de course en course rapide, le ballon sinon ;
    sans ballon à regarder (`look_at` absent ou sur lui), le sens de course, ou aucune. `turning` : il se retourne vers
    son geste (ticket v2-realisme/07e, réserve A2 de l'expert), `look_at` prime même en course rapide. `facing_run` :
    choix déjà fait par `faces_run` (ticket 07b) ; absent, le seuil de course rapide seul. `posture` : direction du
    corps du défenseur de trois-quarts (`posture.defender_facing`, ticket v2-realisme/L53b), à la place du ballon hors
    course rapide."""
    run = velocity.length() >= FACING_RUN_SPEED_MPS if facing_run is None else facing_run
    if look_at is None or (run and not turning):
        return velocity
    if posture is not None and not turning:
        return posture
    to_ball = look_at - position
    return to_ball if to_ball.length() >= 1e-9 else velocity


def step(state: PlayerState, dt: float, target: Vec2, minute: float, speed_factor: float = 1.0,
         target_velocity: Vec2 = Vec2(0.0, 0.0), look_at: Vec2 | None = None, turning: bool = False,
         posture: Vec2 | None = None, reaction_s: float = 0.0) -> PlayerState:
    """Avance `state` de `dt` secondes, en dirigeant le joueur vers `target` (sa position de
    formation ou le ballon, voir `match.py`) -- vitesse plafonnée par Pace et la fatigue
    (Stamina), montée en vitesse exponentielle pilotée par Acceleration, freinage borné et loi
    d'arrivée (ticket v2-collectif/25). IA de déplacement volontairement
    simpliste (D-V08) : `target` est choisi par l'appelant, pas par ce module. `speed_factor` :
    part de la vitesse max (ex. conduite de balle, `decision.dribble_speed_factor`). `target_velocity` : vitesse
    de la cible quand elle bouge (le porteur qu'il presse) -- la loi d'arrivée porte alors sur la vitesse de
    rapprochement, sans quoi il resterait à sa distance de freinage derrière un porteur en conduite. `look_at` : le
    ballon, que son corps regarde hors course rapide (cap, ticket v2-realisme/07a). Vitesse max réduite de côté et à
    reculons selon l'angle entre le cap et la direction voulue (ticket v2-realisme/07b) ; il se retourne pour courir
    vers une cible lointaine (`faces_run`). `posture` : cap du défenseur de trois-quarts (ticket v2-realisme/L53b),
    lu par le seul choix du cap ; `faces_run` garde `look_at`. `reaction_s` : temps qu'il lui faut pour réagir à un
    changement de la cible (défenseur qui approche le porteur, ticket v2-realisme/L206) ; il ne s'en rapproche jamais plus
    vite que ce qu'il peut arrêter après ce temps. 0 : loi d'arrivée seule."""
    # fatigue : réserve d'énergie (ticket 12e) ; `minute` n'est plus lue ici (gardée pour les appelants)
    # réserve rapide (12f) : plafond de sprint, appliqué avant la part d'intensité `speed_factor`
    effective_max_speed = reachable_speed_mps(state) * speed_factor
    agility = effective_rating(state, "Agility")  # freinage (12a), virage (12b) et rotation du corps (07f)
    decel = decel_max_mps2(agility)
    to_target = target - state.position
    distance = to_target.length()
    if distance > ARRIVAL_DEADZONE_M:
        # loi d'arrivée : jamais plus vite que la vitesse dont il peut freiner avant la cible, soit √(2·a·d). Forme
        # en pas discret : la vitesse v' de fin de pas telle qu'il puisse encore s'arrêter après avoir parcouru ce pas
        # ((v + v')/2·dt), pour ne pas dépasser quel que soit `dt`.
        relative = state.velocity - target_velocity
        closing = max(0.0, (relative.x * to_target.x + relative.y * to_target.y) / distance)
        # `reaction_s` s'ajoute au demi-pas : v·t + v²/(2·a) ≤ d, soit v = √((a·t)² + 2·a·d) − a·t
        half_step = decel * (0.5 * dt + reaction_s)
        room = max(0.0, distance - 0.5 * closing * dt)
        stopping_speed = math.sqrt(half_step * half_step + 2.0 * decel * room) - half_step
        desired_velocity = target_velocity + to_target * (stopping_speed / distance)
    else:
        # arrivé sur une cible qui bouge, il va à sa vitesse au lieu de s'arrêter (ticket v2-realisme/L134, DEC-027) ;
        # cible immobile : vitesse nulle, comme avant
        desired_velocity = target_velocity
    if desired_velocity.x or desired_velocity.y:
        # de face, de côté ou à reculons (ticket 07b) : selon le cap du début du pas
        capped_speed = effective_max_speed * direction_speed_factor(state.facing, desired_velocity)
        if desired_velocity.length() > capped_speed:
            desired_velocity = desired_velocity.normalized() * capped_speed

    # Montée en vitesse : forme exacte en pas discret (indépendante de `dt`). Si elle ferait ralentir (baisse
    # d'intensité, arrivée, changement de direction), le joueur freine à `decel` (Agility, 12a) vers la vitesse visée.
    # normes gardées en variables locales (ticket acceleration-v2/01a) : même `hypot` des mêmes valeurs, calculé une fois
    velocity = state.velocity
    speed = velocity.length()
    candidate = desired_velocity + (velocity - desired_velocity) * math.exp(-dt / accel_tau_s(state.acceleration))
    if candidate.length() >= speed:
        new_velocity = candidate
    else:
        delta = desired_velocity - velocity
        brake = decel * dt
        delta_length = delta.length()
        new_velocity = desired_velocity if delta_length <= brake else velocity + delta * (brake / delta_length)
    new_velocity = limit_turn(velocity, new_velocity, lateral_max_mps2(agility), dt)  # virage (12b)
    new_speed = new_velocity.length()

    # vitesse moyenne du pas (trapèzes) : exacte pour un freinage constant, très proche pour l'exponentielle
    new_position = clamp_to_pitch(state.position + (velocity + new_velocity) * (0.5 * dt))
    facing_run = faces_run(state.facing_run, new_speed, target - new_position, look_at, new_position,
                           target_velocity, effective_max_speed * _DIRECTION_SPEED_POINTS[-1][1])
    run_direction = new_velocity if new_speed >= 0.5 or not facing_run else target - new_position
    return PlayerState(
        name=state.name,
        team=state.team,
        poste=state.poste,
        position=new_position,
        velocity=new_velocity,
        pace=state.pace,
        acceleration=state.acceleration,
        stamina=state.stamina,
        home_target=state.home_target,
        radius_m=state.radius_m,
        attributes=state.attributes,
        role=state.role,
        personality=state.personality,
        style_intensity=state.style_intensity,  # intensité du style (v2-styles-joueurs/02, A1 de l'expert)
        condition=PlayerCondition(energy=spend_energy(state.condition.energy, state.stamina,
                                                      0.5 * (speed + new_speed), dt, new_speed - speed),
                                  sprint_energy=spend_sprint_energy(state.condition.sprint_energy, state.stamina,
                                                                    0.5 * (speed + new_speed), dt)),
        facing=turn_toward(state.facing, desired_facing(new_position, run_direction, look_at, turning, facing_run,
                                                        posture),
                            turn_rate_rad_s(agility) * dt),
        facing_run=facing_run,
        height_m=state.height_m,  # taille de la fiche (ticket v2-hauteur-ballon/03a)
        in_hands=state.in_hands,  # ballon en main, tenu d'un pas à l'autre (ticket v2-attributs-restants/03c2)
        off_balance=state.off_balance,  # geste en déséquilibre, tenu d'un pas à l'autre (v2-attributs-contextes/06)
        off_balance_until_s=state.off_balance_until_s,
    )
