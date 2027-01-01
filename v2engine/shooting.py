"""Tirs et gardien (Phase 4, docs/PLAN_V2.md) : un porteur du ballon proche du but adverse tente
sa chance -- qualité de l'occasion (angle entre les poteaux, distance, défenseurs dans le cône, position du
gardien, pression, ticket v2-collectif/28a), exécution par Finishing (surface) ou Long Shots (dehors), voir `shot_probability` ; gardien : portée
physique selon Reflexes et One on Ones (`keeper_profile`, ticket v2-attributs-restants/03b1). Jalon
du premier plan (US-29) : à la fin de cette phase, un score émerge entièrement du moteur, plus
aucun résultat décidé à l'avance (IA de décision placeholder, D-V08 : un porteur à portée tente
toujours sa chance, pas de lecture tactique de quand tirer)."""

from __future__ import annotations

import math
from dataclasses import replace
from statistics import NormalDist
from types import MappingProxyType

from ligue1sim.pitch_geometry import GOAL_HEIGHT_M, GOAL_WIDTH_M

from v2engine.attributes import duel_probability, success_probability
from v2engine.condition import effective_rating
from v2engine.contextes import CHOIX_DU_COTE, contextual_rating
from v2engine import freinage, hauteur, portee
from v2engine.flux import TIR
from v2engine.geometry import Vec2, in_penalty_area
from v2engine.movement import PlayerState, accel_tau_s, distance_covered_m, direction_speed_factor, max_speed_mps, time_to_cover_s

# Distance de tir maximale (m) : au-delà, l'option « tirer » n'existe pas pour le porteur (voir
# `decision.py`, qui choisit QUAND tirer). Constante validée par le propriétaire (24/10/2026,
# ticket v2-cerveau-joueurs/01, 20 m auparavant).
SHOOTING_RANGE_M = 30.0
# Qualité de l'occasion (ticket v2-collectif/28a, révisé le 05/11/2026 après la recherche du propriétaire, validé par
# délégation) : chance de but d'un tir non contré, tireur et gardien moyens, gardien bien placé. Forme classique d'un
# modèle xG (logit en angle entre les poteaux, distance au centre du but et distance au carré), ajustée sur la table
# cible du propriétaire (6 m 0,33-0,40 ; 11 m 0,15-0,20 ; 16 m 0,08-0,11 ; 20 m 0,04-0,06 ; 25 m 0,025-0,04 ; 30 m
# 0,015-0,025 ; angle très fermé à 8-10 m 0,03-0,08). La moyenne des deux modèles publiés de Soccermatics (Wyscout PL
# 2017-18) donnait 0,127 en angle fermé, et aucune repondération des deux ne tenait toute la table. Face au but :
# 37 % à 6 m, 15 % à 11 m, 9 % à 16 m, 6 % à 20 m, 3 % à 25 m, 2 % à 30 m ; 7 % à 2 m de la ligne et 8 m du centre.
_XG_LOGIT = (-3.3608, 2.5068, 0.0303, -0.0023)  # constante, x angle (rad), x distance (m), x distance²

_MIN_SHOT_PROBABILITY = 0.01
_MAX_SHOT_PROBABILITY = 0.9

# Pression sur le tir (ticket 28a, révisé le 05/11/2026 ; StatsBomb, « Closing down: how defensive pressure impacts
# shots », environ 65 % des tirs sous pression) : un défenseur de champ ne gêne le tir que dans le rayon
# 0,15 x distance au but + 0,85 m (au plus `SHOT_PRESSURE_RADIUS_MAX_M`). Part de la chance perdue selon la distance du
# plus proche : `SHOT_PRESSURE_TIERS` ; moitié s'il est dans le dos du tireur (non trouvé : ordre de grandeur). Le
# défenseur dans l'axe du tir compte déjà dans le contre : les paliers ne dépendent pas de l'axe (pas de double
# comptage). Composure (`shot_composure_factor`, courbe propre au tir) : 99 récupère un tiers de la pénalité.
SHOT_PRESSURE_RADIUS = (0.15, 0.85)
SHOT_PRESSURE_RADIUS_MAX_M = 4.5
SHOT_PRESSURE_TIERS = ((1.0, 0.40), (2.0, 0.25), (3.5, 0.10))
SHOT_PRESSURE_BEHIND = 0.5

# Exécution (ticket 28a, révisé le 05/11/2026) : rapport d'environ 1,3 entre un tireur à 99 et un tireur moyen
# (repère : Messi, +21 % sur sa carrière, arXiv 2301.13052, un maximum) : racine du duel contre un gardien neutre.
# La part du gardien (A8) reste celle du duel, à part, inchangée jusqu'au ticket v2-attributs-restants/03b.
SHOOTER_SKILL_EXPONENT = 0.5

# Gardien (ticket 28a, portée réelle non trouvée, ordre de grandeur) : il couvre `KEEPER_REACH_M` de part et d'autre
# de lui. Placé à `KEEPER_REFERENCE_M` devant sa ligne dans l'axe du tir, il donne la chance du modèle publié ; avancé,
# il ferme l'angle et la chance baisse ; hors de position, elle monte (part du but qu'il laisse ouverte). Même en
# couvrant tout l'angle (tir en angle fermé, gardien au premier poteau), sa position seule n'arrête que
# `KEEPER_COVER_MAX` des tirs (réel non trouvé) : sans cette limite, un but vide en angle fermé valait l'infini.
# Un but laissé vide vaut au plus `KEEPER_OPEN_GOAL_MAX` fois la chance de base (propriétaire : 2 à 3 fois).
KEEPER_REACH_M = 1.5
KEEPER_REFERENCE_M = 1.0
KEEPER_COVER_MAX = 0.8
KEEPER_OPEN_GOAL_MAX = 2.5

# Tir contré (ticket v2-collectif/33, cône au ticket 28a ; validé par délégation du propriétaire) : un défenseur de champ
# entre le tireur et le but cache la part du but que couvre son corps, `BLOCK_WIDTH_M` de part et d'autre (jambe tendue
# plus ballon) ; il contre le tir avec la chance `BLOCK_CHANCE` x cette part (le tir vise un point du but au hasard).
# Chaque défenseur tire sa chance, du plus proche du tireur au plus loin. Même règle pour décider et pour résoudre.
# Réel : 20 à 28 % des tirs contrés (ordre de grandeur, ticket 28) ; 22,5 % en Bundesliga 2015-16 (189 sur 840).
BLOCK_WIDTH_M = portee.LEG_REACH_M
BLOCK_CHANCE = 0.6
# Contre physique (ticket v2-realisme/05c, proposé le 09/11/2026, validé par délégation du propriétaire) : le tir en vol
# touche un défenseur de champ qui passe à sa portée ; avant `BLOCK_REACTION_S` après la frappe, il n'a pas le temps de
# tendre la jambe et seul son corps compte (`BLOCK_BODY_M`, la portée du contact ballon-joueur) ; ensuite, jambe tendue,
# `BLOCK_WIDTH_M`. Au contact, il contre avec la chance `BLOCK_CHANCE` (sinon le ballon passe : entre les jambes, jambe
# trop courte). Le cône de la décision (`block_probability`) reste l'estimateur jusqu'au 05e. Temps de réaction d'un
# défenseur sur un tir : non trouvé ; 0,25 s d'abord (ordre du gardien) donnait 12,5 % de tirs contrés sur 50 matchs,
# 0,10 s (il fait face au tireur, lit la frappe et engage la jambe tôt) est recalé hors ligne sur 1 074 tirs de 24 matchs
# vers le repère réel de 22,5 % (21 % estimé).
BLOCK_BODY_M = 0.41
BLOCK_REACTION_S = 0.10

# Repli neutre (gardien absent -- effectif synthétique sans gardien, voir docs/PLAN_V2.md
# Phase 1) : proche de la moyenne réelle de la base (voir `attributes.player_attribute`).
_NEUTRAL_KEEPER_RATING = 60.0


def _relative(origin: Vec2, axis: Vec2, point: Vec2) -> float:
    """Angle (rad) de `point` vu depuis `origin`, relatif à la direction `axis`."""
    offset = point - origin
    return math.atan2(axis.x * offset.y - axis.y * offset.x, axis.x * offset.x + axis.y * offset.y)


def _goal_angle(origin: Vec2, goal: Vec2, half_width_m: float = GOAL_WIDTH_M / 2.0) -> tuple[float, float, Vec2]:
    """Bornes de l'angle sous lequel `origin` voit le but entre les poteaux (ou, avec `half_width_m`, entre deux points de
    la ligne à cette distance du centre), relatives à l'axe vers le centre du but, et cet axe."""
    axis = (goal - origin).normalized()
    posts = (Vec2(goal.x, goal.y - half_width_m), Vec2(goal.x, goal.y + half_width_m))
    low, high = sorted(_relative(origin, axis, post) for post in posts)
    return low, high, axis


def _covered_share(origin: Vec2, goal: Vec2, body: Vec2, half_width_m: float) -> float:
    """Part de l'angle du but cachée par un corps en `body` (`half_width_m` de part et d'autre), vue depuis `origin` ;
    0 s'il n'est pas entre `origin` et le but."""
    low, high, axis = _goal_angle(origin, goal)
    offset = body - origin
    along = offset.x * axis.x + offset.y * axis.y
    if high <= low or not 0.0 < along < origin.distance_to(goal):
        return 0.0
    centre, half = _relative(origin, axis, body), math.atan(half_width_m / offset.length())
    return max(0.0, min(high, centre + half) - max(low, centre - half)) / (high - low)


def base_chance(origin: Vec2, goal: Vec2) -> float:
    """Chance de but d'un tir non contré depuis `origin`, tireur et gardien moyens, gardien bien placé."""
    low, high, _ = _goal_angle(origin, goal)
    distance = origin.distance_to(goal)
    logit = _XG_LOGIT[0] + _XG_LOGIT[1] * (high - low) + _XG_LOGIT[2] * distance + _XG_LOGIT[3] * distance ** 2
    return 1.0 / (1.0 + math.exp(-logit))


def keeper_position_factor(origin: Vec2, goal: Vec2, keeper: PlayerState | None) -> float:
    """Part du but laissée ouverte par le gardien, rapportée à celle d'un gardien bien placé (`KEEPER_REFERENCE_M`).
    Sans gardien identifiable (effectif synthétique) : 1, repli neutre."""
    if keeper is None:
        return 1.0
    # ponytail: la position du gardien est une part d'angle couverte, sans temps de réaction ni plongeon ; arrêts et
    # sorties du gardien aux tickets 28b et v2-attributs-restants/03b
    reference = goal + (origin - goal).normalized() * KEEPER_REFERENCE_M
    open_now = 1.0 - KEEPER_COVER_MAX * _covered_share(origin, goal, keeper.position, KEEPER_REACH_M)
    open_ref = 1.0 - KEEPER_COVER_MAX * _covered_share(origin, goal, reference, KEEPER_REACH_M)
    return min(KEEPER_OPEN_GOAL_MAX, open_now / open_ref)


def shot_composure_factor(shooter: PlayerState) -> float:
    """Part de la pénalité de pression qui reste après Composure, courbe propre au tir : 99 -> 2/3, 55 -> 5/6, 11 -> 1."""
    return 5.0 / 3.0 - success_probability(effective_rating(shooter, "Composure"), baseline=5.0 / 6.0,
                                           amplitude=1.0 / 6.0, min_prob=2.0 / 3.0, max_prob=1.0)


def shot_pressure(shooter: PlayerState, goal: Vec2, opponents: list[PlayerState]) -> float:
    """Part de la chance perdue sous la pression du défenseur de champ le plus proche, avant Composure (0 à 0,4)."""
    field = [o for o in opponents if o.poste != "GK"]
    if not field:
        return 0.0
    nearest = min(field, key=lambda o: shooter.position.distance_to(o.position))
    gap = shooter.position.distance_to(nearest.position)
    radius = min(SHOT_PRESSURE_RADIUS_MAX_M,
                 SHOT_PRESSURE_RADIUS[0] * shooter.position.distance_to(goal) + SHOT_PRESSURE_RADIUS[1])
    if gap > radius:
        return 0.0
    penalty = next((loss for limit, loss in SHOT_PRESSURE_TIERS if gap < limit), 0.0)
    toward_goal, toward_marker = goal - shooter.position, nearest.position - shooter.position
    if toward_goal.x * toward_marker.x + toward_goal.y * toward_marker.y < 0.0:
        penalty *= SHOT_PRESSURE_BEHIND
    return penalty


# Vitesse de la frappe (`format-court/03h`, D-18 ; demande du propriétaire du 05/11/2026) : avant, 30 m/s pour tout tir. Médiane
# réelle selon la distance au centre du but, au pied puis de la tête (`frappes_reelles.py`) : de près on place, de loin on
# frappe. Sous 20 m, vols trop courts pour le suivi SkillCorner (lissé) : 2 matchs Metrica à 25 images par seconde. Le
# tireur la fait varier : Long Shots (Heading de la tête) règle sa puissance (`SHOT_POWER_PER_POINT`), et chaque frappe
# s'en écarte (`SHOT_SPEED_SPREAD`). Même vitesse au jugement (sans l'écart de la frappe) et au départ.
SHOT_SPEED_FOOT = ((3.0, 11.0), (6.0, 16.0), (10.0, 21.0), (16.0, 23.0), (22.0, 23.5), (30.0, 26.0))  # (m du but, m/s)
SHOT_SPEED_HEAD = ((3.0, 9.0), (6.0, 11.0), (10.0, 13.0), (16.0, 16.0))
SHOT_POWER_PER_POINT = 0.003
SHOT_SPEED_SPREAD = 0.12
SHOT_SPEED_BOUNDS_MPS = (6.0, 34.0)
SHOT_SPEED_REFERENCE_MPS = 23.0


def shot_speed_mps(shooter: PlayerState, goal: Vec2, spread: float = 0.0) -> float:
    """Vitesse (m/s) au départ de la frappe de `shooter` vers `goal`, `spread` en part de la vitesse (0 : son jugement)."""
    table = SHOT_SPEED_HEAD if shooter.with_head else SHOT_SPEED_FOOT
    distance = min(max(shooter.position.distance_to(goal), table[0][0]), table[-1][0])
    (d0, v0), (d1, v1) = next(pair for pair in zip(table, table[1:]) if distance <= pair[1][0])
    note = effective_rating(shooter, "Heading") if shooter.with_head else effective_rating(shooter, "Long Shots")
    speed = (v0 + (distance - d0) / (d1 - d0) * (v1 - v0)) * (1.0 + SHOT_POWER_PER_POINT * (note - _NEUTRAL_KEEPER_RATING))
    low, high = SHOT_SPEED_BOUNDS_MPS
    return round(min(high, max(low, speed * (1.0 + spread))), 1)  # au dixième : tables de vol communes (`freinage`)


def shooting_note(shooter: PlayerState) -> int:
    """Exécution du tir (ticket 28a) : Finishing dans la surface de réparation, Long Shots en dehors, jamais les deux."""
    if in_penalty_area(shooter.team, shooter.position):
        return effective_rating(shooter, "Finishing")
    return effective_rating(shooter, "Long Shots")


def shot_probability(shooter: PlayerState, goal: Vec2, keeper: PlayerState | None,
                     opponents: list[PlayerState]) -> float:
    """Chance qu'un tir de `shooter` vers `goal` (centre du but) devienne un but s'il n'est pas contré (ticket 28a) :
    chance de l'endroit, exécution du tireur (Finishing ou Long Shots), position du gardien,
    pression subie (amortie par Composure seulement). Jamais garantie, jamais nulle."""
    # dérogation A8 levée au ticket v2-attributs-restants/03b1 : les notes du gardien jouent sur sa portée physique
    # (`keeper_profile`), plus sur cette chance
    skill = (duel_probability(shooting_note(shooter), _NEUTRAL_KEEPER_RATING) / 0.5) ** SHOOTER_SKILL_EXPONENT
    pressed = 1.0 - shot_pressure(shooter, goal, opponents) * shot_composure_factor(shooter)
    chance = base_chance(shooter.position, goal) * skill * keeper_position_factor(shooter.position, goal, keeper)
    return max(_MIN_SHOT_PROBABILITY, min(_MAX_SHOT_PROBABILITY, chance * pressed))


def occasion_quality(player: PlayerState, goal: Vec2, keeper: PlayerState | None,
                     opponents: list[PlayerState], mates: list[PlayerState] = ()) -> float:
    """« S'il touchait le ballon ici, quelle serait sa chance de marquer ? » (ticket 28a) : chance de but d'un tir
    depuis sa position, contres compris. Vaut pour un joueur qui ne tire pas.
    Depuis le ticket v2-realisme/05e, calculée avec les lois de la résolution physique (`_flight_shares`), plus avec la
    formule analytique et le cône. `mates` : ses coéquipiers, qui peuvent masquer le tir au gardien (ticket 05k)."""
    # but et contre se jugent ensemble, écart par écart : un défenseur dans l'axe contre surtout des tirs qui allaient au
    # but, un défenseur devant le gardien surtout des tirs que le gardien aurait arrêtés
    return _aimed(player, goal, keeper, opponents, mates)[2]


def shot_outcome_shares(player: PlayerState, goal: Vec2, keeper: PlayerState | None,
                        opponents: list[PlayerState], mates: list[PlayerState] = ()) -> tuple[float, float]:
    """(chance de but, chance d'être contré) d'un tir depuis sa position, avec les lois de la résolution physique (un seul
    calcul de `_flight_shares`) : la chance de but est `occasion_quality`, la chance de contre `physical_block_probability`
    (ticket v2-realisme/18k, valeur du tir manqué dans la décision)."""
    _, blocked, goal_unblocked = _aimed(player, goal, keeper, opponents, mates)
    return goal_unblocked, blocked


def attempt_shot(shooter: PlayerState, goal: Vec2, keeper: PlayerState | None, opponents: list[PlayerState]) -> bool:
    """`True` si le tir (non contré) devient un but."""
    return TIR.random() < shot_probability(shooter, goal, keeper, opponents)


def _blockers(shooter: PlayerState, goal: Vec2, opponents: list[PlayerState]) -> list[tuple[PlayerState, float]]:
    """Défenseurs de champ dans le cône de tir et leur chance de contrer, du plus proche du tireur au plus loin."""
    found = []
    for opponent in opponents:
        if opponent.poste == "GK":
            continue
        share = _covered_share(shooter.position, goal, opponent.position, BLOCK_WIDTH_M)
        if share > 0.0:
            found.append((shooter.position.distance_to(opponent.position), opponent, BLOCK_CHANCE * share))
    return [(o, c) for _, o, c in sorted(found, key=lambda t: t[0])]


def block_probability(shooter: PlayerState, goal: Vec2, opponents: list[PlayerState]) -> float:
    """Chance que le tir soit contré par au moins un défenseur de la ligne de tir."""
    through = 1.0
    for _, chance in _blockers(shooter, goal, opponents):
        through *= 1.0 - chance
    return 1.0 - through


def block_reach_m(elapsed_s: float) -> float:
    """Portée d'un défenseur sur un tir en vol (ticket v2-realisme/05c), `elapsed_s` après la frappe : son corps avant
    `BLOCK_REACTION_S`, jambe tendue ensuite."""
    return BLOCK_BODY_M if elapsed_s < BLOCK_REACTION_S else BLOCK_WIDTH_M


# Cadrage du tir (ticket v2-collectif/35b, constantes proposées le 08/11/2026, validées par délégation du propriétaire).
# Le tireur vise le centre du but, à `SHOT_AIM_HEIGHT_M` du sol ; le ballon s'en écarte d'un angle gaussien (écart-type
# `SHOT_ERROR_SIGMA_RAD`, le même en largeur et en hauteur) : il est cadré s'il reste entre les poteaux et sous la barre,
# à la distance du tir. Ce ticket ne change PAS la chance de but (`shot_probability`, déjà portée par Finishing ou Long Shots
# et la pression) : il décompose le tir non converti en cadré (arrêté), à côté, au-dessus ou dévissé, avec
# P(but) = P(cadré) x P(but | cadré). La note et la pression jouent donc une seule fois sur le but ; elles règlent ici
# l'écart du ballon, donc la part de tirs ratés. Réel : 37,6 % des tirs cadrés en moyenne (CIES Football Observatory,
# données InStat 2018-19), précision plus faible à grande distance ; part de tirs cadrés par distance, écart d'angle
# du tireur et part de dévissés : non trouvés. Écart d'angle réglé sur le repère de 30 à 35 % de tirs cadrés (28b) : 0,18 rad (10°) donne 32,2 % sur 798 tirs
# de 16 matchs, 26 % à côté, 21 % au-dessus, 2,4 % dévissés (grille de 0,08 à 0,24 rad et 0,6 à 1,22 m de hauteur de visée
# dans `.scratch/v2-collectif/mesures/35b-calib.py`) ;
# pression : écart augmenté de `SHOT_ERROR_PRESSURE_GAIN` x la pénalité de pression (0 à 0,4, Composure comprise) ;
# dévissé : `SHANK_SHARE` des tirs ratés pour un tireur moyen sans pression, proportionnel au carré de l'écart (donc
# plus fréquent à note basse et sous pression, jamais nul), ballon à `SHANK_SPEED_SHARE` de la vitesse du tir, parti
# à `SHANK_ANGLE_DEG` de l'axe du but d'un côté tiré au hasard (parfois en touche). Depuis `v2-hauteur-ballon/02a2`, le
# tir en vol a sa vraie trajectoire en hauteur (`line_height_m`) : il ne se rejoue plus à plat comme un tir à côté.
CADRE, WIDE, OVER, SHANKED = "cadré", "à côté", "au-dessus", "dévissé"
SHOT_ERROR_SIGMA_RAD = 0.18
SHOT_AIM_HEIGHT_M = 1.0  # visée à 1 m du sol (coins bas, ballon rasant ; hauteur de visée réelle non trouvée)
SHOT_ERROR_PRESSURE_GAIN = 1.0
SHANK_SHARE = 0.04
# Visée (ticket v2-realisme/05l, recommandation retenue par délégation du propriétaire, 22/11/2026) : le tireur vise un
# point à `AIM_INSIDE_POST_M` à l'intérieur d'un poteau (1,16 m du centre) ; côté choisi par `aim_shares` depuis le
# ticket v2-realisme/L100c. Sans elle, un tireur précis tirait sur le gardien : avec le plongeon du 05l, Finishing 95
# valait moins que 60 face au but. Grille sur 596 tirs de 20 matchs (distance au poteau 1 ; 1,5 ; 2 ; 2,5 ; 3,66 m x
# plongeon 3 à 6 m/s) : visée au ras du poteau (1 m), le tireur choisit parfaitement son côté et le gardien n'arrête que
# 51 % des cadrés dans la surface même à 6 m/s (repère environ 60 %) ; centre seul, la note cesse de compter dans 2 à 3
# positions sur 6. 2,5 m : 58,5 % et 81 % d'arrêts dans et hors de la surface, la note compte partout. Lecture : un tir
# de match vise à côté du gardien, pas au ras du poteau (placement parfait réservé au penalty) ; mesure directe non trouvée.
AIM_INSIDE_POST_M = 2.5
SHANK_SPEED_SHARE = 0.4
SHANK_ANGLE_DEG = (40.0, 90.0)


def shot_error_sigma(shooter: PlayerState, goal: Vec2, opponents: list[PlayerState]) -> float:
    """Écart-type (rad) de l'écart du ballon à la visée : plus petit pour une bonne note, plus grand sous pression, et
    juste après un contact perdu (geste en déséquilibre, `PlayerState.off_balance`, ticket v2-attributs-contextes/06)."""
    skill = (duel_probability(shooting_note(shooter), _NEUTRAL_KEEPER_RATING) / 0.5) ** SHOOTER_SKILL_EXPONENT
    pressure = shot_pressure(shooter, goal, opponents) * shot_composure_factor(shooter)
    return SHOT_ERROR_SIGMA_RAD * (1.0 + SHOT_ERROR_PRESSURE_GAIN * pressure) * (1.0 + shooter.off_balance) / skill


def _inside(half_angle: float, sigma: float) -> float:
    """Chance qu'un écart gaussien d'écart-type `sigma` reste dans ±`half_angle`."""
    return math.erf(half_angle / (sigma * math.sqrt(2.0)))


def on_target_axes(shooter: PlayerState, goal: Vec2, opponents: list[PlayerState]) -> tuple[float, float]:
    """Chance de rester entre les poteaux et chance de rester sous la barre (visée au centre du but, à `SHOT_AIM_HEIGHT_M`).
    Vers le bas, le sol ne fait pas rater le cadre : seul l'écart vers le haut compte pour la hauteur."""
    low, high, _ = _goal_angle(shooter.position, goal)
    sigma = shot_error_sigma(shooter, goal, opponents)
    height = math.atan2(GOAL_HEIGHT_M - SHOT_AIM_HEIGHT_M, shooter.position.distance_to(goal))
    return _inside((high - low) / 2.0, sigma), 0.5 * (1.0 + _inside(height, sigma))


def classify_unscored(shooter: PlayerState, goal: Vec2, keeper: PlayerState | None,
                      opponents: list[PlayerState]) -> str:
    """Issue d'un tir non contré qui n'a pas marqué : `CADRE` (le gardien l'arrête), `WIDE`, `OVER` ou `SHANKED`. Tirage
    conditionnel au non-but : P(cadré sans but) = (cadré - but) / (1 - but)."""
    chance = shot_probability(shooter, goal, keeper, opponents)
    wide, high = on_target_axes(shooter, goal, opponents)
    on_target = max(wide * high, chance)
    if TIR.random() < (on_target - chance) / (1.0 - chance):
        return CADRE
    sigma_ratio = shot_error_sigma(shooter, goal, opponents) / SHOT_ERROR_SIGMA_RAD
    if TIR.random() < SHANK_SHARE * sigma_ratio ** 2:
        return SHANKED
    # ponytail: ballon raté en largeur ou en hauteur, part des deux axes supposée indépendante (le tir en vol du moteur
    # suit, lui, sa hauteur réelle : `line_height_m`, ticket v2-hauteur-ballon/02a2)
    over_share = (1.0 - high) / max(1e-9, (1.0 - wide) + (1.0 - high))
    return OVER if TIR.random() < over_share else WIDE


FLYING = "en vol"  # issue provisoire d'un tir en vol dans la trace, remplacée quand il est arrêté ou franchit la ligne

# Arrêt par portée (ticket v2-realisme/05b, constantes proposées le 08/11/2026, validées par délégation du propriétaire ;
# gardien neutre, ses notes viennent au v2-attributs-restants/03b). Quand le ballon passe au plus près de lui, le gardien
# l'atteint si l'écart est dans sa portée à cet instant : `KEEPER_STANDING_REACH_M` sans plonger (corps et bras), puis,
# après `KEEPER_REACTION_S`, il gagne `KEEPER_DIVE_MPS` jusqu'à `KEEPER_DIVE_REACH_M`. Ordres de grandeur, chiffres réels
# non trouvés (temps de réaction d'un gardien sur tir, portée et durée d'un plongeon). Réglage du 05h (09/11/2026,
# validé par délégation) : réaction 0,25 -> 0,30 s et plongeon 4,0 -> 3,0 m/s, recalés hors ligne sur 1 103 tirs de 24
# matchs (temps de vol et écart au gardien tracés) vers le repère d'environ 70 % d'arrêts des tirs cadrés (77 à 80 %
# avant) ; à reprendre avec la puissance de frappe (`v2-collectif/35a`), qui rendra les tirs plus rapides.
KEEPER_REACTION_S = 0.30
KEEPER_STANDING_REACH_M = 1.0
KEEPER_DIVE_REACH_M = 2.4
# Plongeon recalé au ticket v2-realisme/05l (22/11/2026, recommandation retenue par délégation du propriétaire) :
# 3,0 -> 6,0 m/s, avec la visée (`AIM_INSIDE_POST_M`). Rejeu de 596 tirs de 20 matchs du banc avec les lois de la
# résolution (`_aimed`) : part des cadrés arrêtés 45 -> 58,5 % dans la surface, 61 -> 81 % hors surface (repères environ
# 60 et 85 %, soccerment) ; seule la vitesse du plongeon joue sur ces tirs, ni la portée maximale ni la réaction.
# Vitesse moyenne de la main du gardien, ordre de grandeur (mesure directe non trouvée). Le 05h l'avait baissée de 4 à
# 3 m/s quand les tirs partaient surtout de 25 à 30 m (section 22). `format-court/03h` : 6,0 -> 4,5 m/s, avec les frappes à leur
# vitesse réelle (`SHOT_SPEED_FOOT`) : chance d'un tir propre contre la table réelle (`base_chance`) 1,14 à 8 m, 1,18 à 11 m, 0,80 à
# 16 m et 0,88 à 20 m (1,65, 1,99, 1,11 et 0,88 avant), gardien à 1 m de sa ligne. `format-court/03j` : gardien à sa vraie place
# (`gardien.DEPTH_POINTS`), portée selon la hauteur (`lateral_reach_m`), plongeon 5,0 m/s et 2,4 m au plus, pas chassés comptés à
# part : rapport à la table réelle 1,26 à 8 m, 1,24 à 11 m, 1,00 à 14 m, 0,95 à 17 m, 1,06 à 20 m, 0,99 à 23 m, 1,05 à 26 m, 1,32
# à 29 m ; chance toujours décroissante (avant : 0,43 à 20 m, 2,31 à 29 m).
KEEPER_DIVE_MPS = 5.0


# Appuis au moment du tir (ticket v2-realisme/03f, proposé le 22/11/2026, validé par délégation permanente du
# propriétaire du 05/11/2026) : pendant sa réaction, le gardien garde son élan de la frappe (comme l'adversaire de
# `decision.REACTION_S`) ; déjà lancé vers le ballon, sa portée de ce côté grandit de sa vitesse vers lui fois le temps
# d'élan, `min(temps de vol, KEEPER_REACTION_S)` ; à contre-pied, elle baisse d'autant (jamais sous 0). Aucune constante
# nouvelle ; part de la vitesse gardée pendant la réaction : non trouvée (toute, comme au `decision`).


# Pas chassés avant le plongeon (`format-court/03j`) : sur une frappe de loin, le temps qui reste une fois le plongeon complet assuré
# sert à se déplacer de côté, à l'allure de tout joueur (`movement` : pas chassés, montée en vitesse) ; joueur moyen.
_STEP_SPEED_MPS = max_speed_mps(60.0) * direction_speed_factor(Vec2(1.0, 0.0), Vec2(0.0, 1.0))
_STEP_TAU_S = accel_tau_s(60.0)


def keeper_reach_m(elapsed_s: float, toward_mps: float = 0.0, reaction_s: float = KEEPER_REACTION_S,
                   standing_m: float = KEEPER_STANDING_REACH_M, dive_mps: float = KEEPER_DIVE_MPS) -> float:
    """Portée latérale du gardien (m) `elapsed_s` après la frappe ; `toward_mps` : sa vitesse à la frappe vers le point
    de passage du ballon (négative à contre-pied, ticket v2-realisme/03f) ; `reaction_s`, `standing_m` et `dive_mps` : son
    temps de réaction, sa portée debout et la vitesse de son plongeon (`keeper_profile`, tickets
    v2-attributs-restants/03b1 et 03d), gardien moyen par défaut."""
    dive = dive_mps * max(0.0, elapsed_s - reaction_s)
    carry = toward_mps * min(max(0.0, elapsed_s), reaction_s)
    spare = elapsed_s - reaction_s - (KEEPER_DIVE_REACH_M - standing_m) / dive_mps  # temps qu'il lui reste avant de plonger au plus loin
    steps = distance_covered_m(0.0, _STEP_SPEED_MPS, _STEP_TAU_S, spare) if spare > 0.0 else 0.0
    return max(0.0, min(KEEPER_DIVE_REACH_M, standing_m + dive) + steps + carry)


# Portée selon la hauteur du ballon (`format-court/03j`, D-169) : mains à `KEEPER_HANDS_M` du sol avant le plongeon, un ballon plus
# haut demande aussi de monter : sa portée est une distance à parcourir en diagonale (`lateral_reach_m`), sous le plafond de ses
# mains (`portee.player_ceiling_m`). Une lucarne demande donc plus de temps qu'un ballon à mi-hauteur. Au jugement du tireur, trois
# bandes de sa portée (`_REACH_EDGES`), lues en leur milieu.
KEEPER_HANDS_M = 1.0
_REACH_EDGES = (0.0, 0.5, 0.8, 1.0)
_REACH_MIDS = (0.25, 0.65, 0.9)


def lateral_reach_m(reach_m: float, z_m: float) -> float:
    """Portée de côté (m) du gardien sur un ballon dont le bas est à `z_m`, pour une portée `reach_m` à hauteur de ses mains."""
    climb = max(0.0, z_m - KEEPER_HANDS_M)
    return math.sqrt(max(0.0, reach_m * reach_m - climb * climb))


# Notes du gardien sur l'arrêt (ticket v2-attributs-restants/03b1, proposé le 22/11/2026, retenu par délégation du
# propriétaire ; gardien moyen calé sur la médiane des gardiens de Ligue 1 de la base, choix du propriétaire du
# 22/11/2026). Reflexes règle son temps de réaction sur tir : `KEEPER_REACTION_S` à `KEEPER_REFERENCE_NOTE`, moins
# `KEEPER_REFLEX_S_PER_POINT` par point au-dessus (99 : 0,20 s ; 40 : 0,44 s ; gardiens de Ligue 1, 55 à 85 : 0,38 à
# 0,26 s), borné par `KEEPER_REACTION_BOUNDS_S`. Pente choisie pour qu'un 99 plonge encore sur une frappe de 8 m
# (0,24 s de vol jusqu'à lui) : Reflexes sort la frappe à bout portant (carte).
# One on Ones règle sa portée debout en face-à-face (`one_on_one`) : couvrir, rester debout ; `KEEPER_STANDING_REACH_M`
# à la référence, plus `KEEPER_ONE_ON_ONE_M_PER_POINT` par point (99 : 1,20 m ; 40 : 0,70 m), borné par
# `KEEPER_STANDING_BOUNDS_M` ; hors face-à-face, portée debout du gardien moyen. Chiffres réels (temps de réaction d'un
# gardien selon son niveau, portée debout en face-à-face) : non trouvés, ordres de grandeur.
KEEPER_REFERENCE_NOTE = 75.0
KEEPER_REFLEX_S_PER_POINT = 0.004
KEEPER_REACTION_BOUNDS_S = (0.18, 0.45)
KEEPER_ONE_ON_ONE_M_PER_POINT = 0.0085
KEEPER_STANDING_BOUNDS_M = (0.6, 1.25)
# Détente du gardien (lot v2-attributs-restants/L37, ticket 03d ; proposé le 06/12/2026, retenu par délégation du
# propriétaire du 03/12/2026 ; chiffres réels non trouvés, ordres de grandeur) : Agility règle la vitesse du plongeon,
# `KEEPER_DIVE_MPS` à `KEEPER_AGILITY_REFERENCE_NOTE`, plus `KEEPER_DIVE_MPS_PER_POINT` par point, bornée par
# `KEEPER_DIVE_BOUNDS_MPS` (25 : 3,7 m/s ; 85 : 5,7 m/s ; pente et bornes recalées dans le même rapport au `format-court/03j`). Elle joue sur les tirs qui passent pendant le plongeon, entre
# la fin de la réaction (Reflexes) et la portée maximale (`KEEPER_DIVE_REACH_M`, la même pour tous : la taille ne la règle
# pas, son effet est reporté au ticket de la hauteur du tir, mesure du lot L37). Gardien sans note d'Agility : la
# référence.
KEEPER_AGILITY_REFERENCE_NOTE = 65.0
KEEPER_DIVE_MPS_PER_POINT = 0.033
KEEPER_DIVE_BOUNDS_MPS = (3.3, 5.8)
# Face-à-face (ticket v2-realisme/03e, déplacé ici au 03b1 pour servir aussi à l'arrêt) : un adversaire de champ à
# `ONE_ON_ONE_RANGE_M` ou moins du but, sans défenseur de champ sur sa ligne de tir ni assez près pour gêner sa frappe
# (pression au tir nulle, ticket v2-realisme/L153, DEC-047).
ONE_ON_ONE_RANGE_M = 25.0


def one_on_one(shooter: PlayerState, goal: Vec2, defenders: list[PlayerState]) -> bool:
    """Vrai si `shooter` est seul face au gardien : à `ONE_ON_ONE_RANGE_M` ou moins de `goal`, aucun défenseur de champ
    de `defenders` sur sa ligne de tir, et aucun qui le mette sous pression (`shot_pressure` nulle, même règle que la
    frappe ; ticket v2-realisme/L153). Une seule définition pour l'arrêt, l'xG et l'avance du gardien
    (`gardien.face_to_face`)."""
    return (shooter.position.distance_to(goal) <= ONE_ON_ONE_RANGE_M
            and block_probability(shooter, goal, defenders) == 0.0
            and shot_pressure(shooter, goal, defenders) == 0.0)


def keeper_profile(keeper: PlayerState | None, face_to_face: bool) -> tuple[float, float, float]:
    """(temps de réaction en s, portée debout en m, vitesse du plongeon en m/s) du gardien sur un tir (tickets 03b1 et
    03d) ; gardien moyen s'il n'a pas de notes (`None`, effectif synthétique) ou s'il est la copie neutre de l'xG
    (`NEUTRAL_ATTRIBUTES`). Gardien encore au sol après un plongeon (`PlayerState.down_s`, ticket
    v2-attributs-restants/L37b) : ce temps s'ajoute à sa réaction, hors bornes, au jugement du tireur comme à l'arrêt."""
    down = keeper.down_s if keeper is not None else 0.0
    if keeper is None or keeper.attributes is None or keeper.attributes is NEUTRAL_ATTRIBUTES:
        return KEEPER_REACTION_S + down, KEEPER_STANDING_REACH_M, KEEPER_DIVE_MPS
    low, high = KEEPER_REACTION_BOUNDS_S
    reflexes = effective_rating(keeper, "Reflexes") - KEEPER_REFERENCE_NOTE
    reaction = min(high, max(low, KEEPER_REACTION_S - KEEPER_REFLEX_S_PER_POINT * reflexes)) + down
    dive = KEEPER_DIVE_MPS
    if "Agility" in keeper.attributes:  # détente (ticket 03d) ; sans la note, le gardien moyen
        low, high = KEEPER_DIVE_BOUNDS_MPS
        agility = effective_rating(keeper, "Agility") - KEEPER_AGILITY_REFERENCE_NOTE
        dive = min(high, max(low, KEEPER_DIVE_MPS + KEEPER_DIVE_MPS_PER_POINT * agility))
    if not face_to_face:
        return reaction, KEEPER_STANDING_REACH_M, dive
    low, high = KEEPER_STANDING_BOUNDS_M
    duel = effective_rating(keeper, "One on Ones") - KEEPER_REFERENCE_NOTE
    return reaction, min(high, max(low, KEEPER_STANDING_REACH_M + KEEPER_ONE_ON_ONE_M_PER_POINT * duel)), dive


def keeper_toward_mps(keeper_velocity: Vec2, keeper_at: Vec2, point: Vec2) -> float:
    """Vitesse du gardien (m/s) vers `point`, où le ballon passe au plus près de lui (ticket v2-realisme/03f) ; 0 si le
    ballon passe sur lui."""
    offset = point - keeper_at
    gap = offset.length()
    if gap < 1e-9:
        return 0.0
    return (keeper_velocity.x * offset.x + keeper_velocity.y * offset.y) / gap


# Réaction du gardien sur un tir cadré qu'il juge (lot v2-realisme/L36, ticket 03l), tracée pour l'écran
# (`ShotEvent.keeper_reaction`) ; l'issue reste celle de la portée. Contre-pied : parti tôt du mauvais côté ; figé : le
# ballon passe avant la fin de sa réaction (retard d'un écran compris) ; pas : à sa portée debout ; plongeon sinon, même
# en vain.
KEEPER_DIVE, KEEPER_STEP, KEEPER_FROZEN, KEEPER_WRONG_FOOTED = "plongeon", "pas", "figé", "contre-pied"
KEEPER_REACTIONS = (KEEPER_DIVE, KEEPER_STEP, KEEPER_FROZEN, KEEPER_WRONG_FOOTED)
KEEPER_READ_RIGHT = "bon côté"  # parti tôt du bon côté (`ShotEvent.keeper_read`, l'autre lecture : contre-pied)


def keeper_reaction(elapsed_s: float, gap_m: float, reaction_s: float, standing_m: float,
                    wrong_footed: bool = False) -> str:
    """Réaction du gardien (`KEEPER_REACTIONS`) sur un tir qui passe à `gap_m` de lui `elapsed_s` après la frappe ;
    `reaction_s` : sa réaction, retard d'un écran compris ; `standing_m` : sa portée debout."""
    if wrong_footed:
        return KEEPER_WRONG_FOOTED
    if elapsed_s <= reaction_s:
        return KEEPER_FROZEN
    return KEEPER_STEP if gap_m <= standing_m else KEEPER_DIVE


# Départ anticipé du gardien (ticket v2-realisme/03l, lot L36 ; constantes proposées le 06/12/2026 et retenues par
# délégation du propriétaire du 03/12/2026 ; chiffres réels non trouvés, ordres de grandeur). Sur un tir qui lui arrive
# vite (vol jusqu'à lui d'au plus `KEEPER_LEAN_MAX_FLIGHT_S` ; au-delà, il a le temps de lire la trajectoire) et qu'il
# voit partir (aucun écran, ticket 05k), le gardien peut partir d'un côté dès la frappe, sur sa lecture du tireur : élan
# de `KEEPER_LEAN_MPS` le long de sa ligne pendant sa réaction (même loi que l'élan du 03f). Chance de partir tôt :
# Eccentricity (tendance, jamais une qualité), `KEEPER_LEAN_GO_AT_REFERENCE` à `KEEPER_LEAN_ECCENTRICITY_REFERENCE`
# (référence de `gardien.ECCENTRICITY_REFERENCE_NOTE`, égalité gardée par un test), `KEEPER_LEAN_GO_PER_POINT` par point,
# bornée (25 : 0,04 ; 40 : 0,10 ; 60 : 0,18 ; 99 : 0,34). Justesse de la lecture : Anticipation (lire l'action),
# `KEEPER_LEAN_RIGHT_AT_REFERENCE` à `KEEPER_LEAN_ANTICIPATION_REFERENCE`, `KEEPER_LEAN_RIGHT_PER_POINT` par point, bornée
# (11 : 0,50 ; 55 : 0,60 ; 99 : 0,73). Il lit le côté où part le ballon par rapport à lui (ce qu'il perçoit à la frappe),
# jamais le point d'arrivée. Bon côté : il en atteint plus de ce côté ; mauvais (contre-pied) : il en atteint moins du
# côté où va le ballon. Même loi à l'évaluation (`_aimed`, mélange des trois cas) et à la résolution (`match`).
KEEPER_LEAN_MPS = 3.0
KEEPER_LEAN_MAX_FLIGHT_S = 0.5
KEEPER_LEAN_ECCENTRICITY_REFERENCE = 40.0
KEEPER_LEAN_GO_AT_REFERENCE = 0.10
KEEPER_LEAN_GO_PER_POINT = 0.004
KEEPER_LEAN_GO_BOUNDS = (0.04, 0.35)
KEEPER_LEAN_ANTICIPATION_REFERENCE = 55.0
KEEPER_LEAN_RIGHT_AT_REFERENCE = 0.60
KEEPER_LEAN_RIGHT_PER_POINT = 0.003
KEEPER_LEAN_RIGHT_BOUNDS = (0.5, 0.75)


def _rated(keeper: PlayerState, name: str) -> bool:
    """Vrai si le gardien a une note `name` à lire (ni effectif synthétique, ni copie neutre de l'xG)."""
    return keeper.attributes is not None and keeper.attributes is not NEUTRAL_ATTRIBUTES and name in keeper.attributes


def keeper_lean_go(keeper: PlayerState) -> float:
    """Chance que le gardien parte tôt sur un tir rapide qu'il voit partir (ticket 03l) : Eccentricity, tendance."""
    note = effective_rating(keeper, "Eccentricity") if _rated(keeper, "Eccentricity")         else KEEPER_LEAN_ECCENTRICITY_REFERENCE
    low, high = KEEPER_LEAN_GO_BOUNDS
    return min(high, max(low, KEEPER_LEAN_GO_AT_REFERENCE
                         + KEEPER_LEAN_GO_PER_POINT * (note - KEEPER_LEAN_ECCENTRICITY_REFERENCE)))


def keeper_lean_right(keeper: PlayerState) -> float:
    """Chance que le gardien parti tôt lise le bon côté (ticket 03l) : Anticipation, lire l'action."""
    note = effective_rating(keeper, "Anticipation") if _rated(keeper, "Anticipation")         else KEEPER_LEAN_ANTICIPATION_REFERENCE
    low, high = KEEPER_LEAN_RIGHT_BOUNDS
    return min(high, max(low, KEEPER_LEAN_RIGHT_AT_REFERENCE
                         + KEEPER_LEAN_RIGHT_PER_POINT * (note - KEEPER_LEAN_ANTICIPATION_REFERENCE)))


def keeper_lean_odds(keeper: PlayerState | None, origin: Vec2, screens: tuple[Vec2, ...], speed_mps: float,
                     keeper_at: Vec2 | None = None) -> tuple[float, float]:
    """(chance de partir tôt, chance de lire le bon côté) du gardien sur un tir parti de `origin` (ticket 03l) ; il ne
    part pas tôt masqué (`screens`) ou sur un tir qui met plus de `KEEPER_LEAN_MAX_FLIGHT_S` à lui. Sans gardien
    (`None`) : gardien de repli de la référence placé en `keeper_at` (`_goal_angles`), ou aucun si `keeper_at` manque."""
    at = keeper.position if keeper is not None else keeper_at
    if at is None or screens or _flight_time_s(origin.distance_to(at), speed_mps) > KEEPER_LEAN_MAX_FLIGHT_S:
        return 0.0, 0.5
    if keeper is None:
        return KEEPER_LEAN_GO_AT_REFERENCE, KEEPER_LEAN_RIGHT_AT_REFERENCE
    return keeper_lean_go(keeper), keeper_lean_right(keeper)


def lean_side_y(origin: Vec2, keeper_at: Vec2, heading: Vec2) -> float:
    """Côté (+1 : y croissants, -1 sinon) où part un tir de direction `heading` par rapport au gardien, le long de sa
    ligne (ticket 03l) ; +1 pour un tir droit sur lui."""
    sight = keeper_at - origin
    across = sight.x * heading.y - sight.y * heading.x  # > 0 : à gauche de la ligne tireur-gardien
    return 1.0 if (across if abs(across) > 1e-12 else 1.0) * (1.0 if sight.x >= 0.0 else -1.0) >= 0.0 else -1.0


# Tir masqué (ticket v2-realisme/05k, lot L36, constantes proposées le 06/12/2026 et retenues par délégation du
# propriétaire du 03/12/2026 ; chiffres réels non trouvés, ordres de grandeur). Un joueur de l'une ou l'autre équipe (ni
# le tireur ni le gardien) masque le tir s'il est, à la frappe, entre le tireur et le gardien, à moins de
# `SCREEN_HALF_WIDTH_M` de leur ligne (demi-largeur d'épaules et rayon du ballon) et à plus de `SCREEN_FROM_SHOOTER_M`
# du tireur (au contact du tireur, un joueur le gêne et peut contrer, il ne cache pas la frappe). Le gardien ne voit le ballon qu'à sa
# sortie du masque : quand, vu de ses yeux, le ballon dépasse le bord du joueur du côté où il part, ou au plus tard quand
# il passe à sa hauteur. Son temps de réaction part de là (`keeper_reach_m`, réaction allongée du retard) : fort pour un
# tir qui file derrière l'écran, faible pour un tir croisé qui en sort vite, d'autant plus fort que l'écran est près de
# lui. Retard plafonné à `SCREEN_MAX_DELAY_S` (il finit par se pencher pour voir). Même loi à l'évaluation
# (`_keeper_cover`) et à la résolution (`match._keeper_reaches`), principe du 18g.
SCREEN_HALF_WIDTH_M = 0.35
SCREEN_FROM_SHOOTER_M = 2.0
SCREEN_MAX_DELAY_S = 0.3


def screens_between(origin: Vec2, keeper_at: Vec2, players: list[PlayerState]) -> tuple[Vec2, ...]:
    """Positions des joueurs de `players` qui cachent au gardien (en `keeper_at`) un tir parti de `origin` (ticket 05k) :
    entre eux deux, à moins de `SCREEN_HALF_WIDTH_M` de leur ligne, à plus de `SCREEN_FROM_SHOOTER_M` du tireur.
    L'appelant écarte le tireur et le gardien."""
    offset = keeper_at - origin
    distance = offset.length()
    if distance < 1e-9:
        return ()
    ux, uy = offset.x / distance, offset.y / distance
    found = []
    for player in players:
        rel = player.position - origin
        along, lateral = rel.x * ux + rel.y * uy, ux * rel.y - uy * rel.x
        if SCREEN_FROM_SHOOTER_M < along < distance and abs(lateral) < SCREEN_HALF_WIDTH_M:
            found.append(player.position)
    return tuple(found)


def screen_delay_s(origin: Vec2, keeper_at: Vec2, screens: tuple[Vec2, ...], theta: float, speed_mps: float) -> float:
    """Retard (s) avec lequel le gardien voit un tir masqué (ticket 05k) : temps de vol jusqu'à sa sortie du masque du
    plus gênant des `screens` (`screens_between`), plafonné à `SCREEN_MAX_DELAY_S` ; 0 sans écran. `theta` : angle
    signé (rad) de la direction du tir avec la ligne tireur-gardien, positif vers la gauche."""
    if not screens:
        return 0.0
    offset = keeper_at - origin
    distance = offset.length()
    ux, uy = offset.x / distance, offset.y / distance
    slope, side = math.tan(min(abs(theta), 1.5)), (1.0 if theta >= 0.0 else -1.0)
    worst = 0.0
    for at in screens:
        rel = at - origin
        along, lateral = rel.x * ux + rel.y * uy, ux * rel.y - uy * rel.x
        edge = side * lateral + SCREEN_HALF_WIDTH_M  # bord du masque du côté où part le ballon (> 0)
        # vu du gardien : le ballon à `x` le long de la ligne est à l'angle x·tan(theta)/(distance - x), le bord à
        # edge/(distance - along) ; il en sort quand les deux s'égalent, au plus tard à la hauteur de l'écran
        out = min(along, edge * distance / (slope * (distance - along) + edge))
        worst = max(worst, _flight_time_s(out / math.cos(min(abs(theta), 1.5)), speed_mps))
    return min(SCREEN_MAX_DELAY_S, worst)


_ENGINE_TICK_S = 0.1  # pas de la boucle de match (`match.TICK_SECONDS`, égalité gardée par un test)


def _flight_time_s(distance_m: float, speed_mps: float) -> float:
    """Temps (s) que met un tir à parcourir `distance_m` dans la boucle de match : le ballon avance de sa vitesse à
    chaque pas, puis freine (`freinage.travel_time_s` au pas du moteur, en vol : un tir part toujours vers le haut,
    ticket v2-realisme/14a2b) ; l'infini s'il n'arrive pas."""
    flight = freinage.travel_time_s(distance_m, speed_mps, _ENGINE_TICK_S, airborne=True)
    return math.inf if flight is None else flight


def _flight_distance_m(elapsed_s: float, speed_mps: float) -> float:
    """Distance (m) parcourue par un tir au bout de `elapsed_s`, pas entiers de la boucle de match (inverse de
    `_flight_time_s`)."""
    return freinage.distance_after(speed_mps, elapsed_s, _ENGINE_TICK_S, airborne=True)


def _keeper_cover(origin: Vec2, goal: Vec2, axis: Vec2, keeper_at: Vec2, keeper_velocity: Vec2 = Vec2(0.0, 0.0),
                  profile: tuple[float, float, float] = (KEEPER_REACTION_S, KEEPER_STANDING_REACH_M, KEEPER_DIVE_MPS),
                  screens: tuple[Vec2, ...] = (), speed_mps: float = SHOT_SPEED_REFERENCE_MPS) -> tuple[float, float] | tuple[()] | None:
    """Angles (relatifs à `axis`) des tirs que le gardien atteint : ceux qui traversent sa portée avant la ligne de but,
    soit le disque de portée coupé par la ligne, vu du tireur (`match._keeper_reaches` mesure l'écart au plus près du
    gardien, ou sur la ligne si le ballon la franchit avant). Chaque bord a sa portée, au temps de vol jusqu'au point
    de passage (tangence ou ligne de but). `()` : aucun ; `None` : tous (tireur dans sa portée). Ticket 03f : chaque
    bord a aussi l'élan du gardien vers lui (`keeper_velocity`, sa vitesse à la frappe), pris en travers de l'axe du tir
    pour la tangence et le long de la ligne pour le bord sur la ligne. Ticket 03b1 : `profile`, temps de réaction et
    portée debout du gardien (`keeper_profile`), et vitesse de son plongeon (ticket 03d). Ticket 05k : `screens`, joueurs qui lui masquent le tir
    (`screens_between`) ; chaque bord a le retard de son angle (`screen_delay_s`)."""
    reaction, standing, dive = profile

    def reach_at(elapsed: float, toward: float, theta: float = 0.0) -> float:
        delay = screen_delay_s(origin, keeper_at, screens, theta, speed_mps) if screens else 0.0
        return keeper_reach_m(elapsed, toward, reaction + delay, standing, dive)

    offset = keeper_at - origin
    distance, along = offset.length(), offset.x * axis.x + offset.y * axis.y
    if distance <= reach_at(0.0, 0.0):
        return None
    if along <= 0.0:
        return ()  # gardien derrière le tireur, hors de portée : le ballon s'éloigne de lui
    side = 1.0 if origin.x > goal.x else -1.0  # côté terrain de la ligne de but
    centre, depth = _relative(origin, axis, keeper_at), keeper_at.x - goal.x
    angles = []
    across = keeper_velocity.y * axis.x - keeper_velocity.x * axis.y  # vers la gauche de l'axe (angles croissants)
    for sign in (-1.0, 1.0):
        toward = sign * across
        start = sign * math.asin(min(1.0, standing / distance))  # angle du bord, pour le retard d'un écran (05k)
        reach = reach_at(_flight_time_s(distance, speed_mps), toward, start)
        for _ in range(3):  # portée au temps de vol jusqu'au point de tangence (point fixe, converge vite)
            reach = reach_at(_flight_time_s(math.sqrt(max(0.0, distance * distance - reach * reach)), speed_mps), toward,
                             sign * math.asin(min(1.0, reach / distance)))
        if reach >= distance:
            return None
        turn = centre + sign * math.asin(reach / distance)
        heading = Vec2(axis.x * math.cos(turn) - axis.y * math.sin(turn), axis.x * math.sin(turn) + axis.y * math.cos(turn))
        if (origin.x + heading.x * math.sqrt(distance * distance - reach * reach) - goal.x) * side >= 0.0:
            angles.append(turn)  # tangence encore devant la ligne
        toward = sign * keeper_velocity.y  # bord sur la ligne : de ce côté en y
        reach = reach_at(_flight_time_s(distance, speed_mps), toward, start)
        for _ in range(3):  # bord de la portée sur la ligne de but, au temps de vol jusqu'à lui
            if abs(depth) >= reach:
                break
            point = Vec2(goal.x, keeper_at.y + sign * math.sqrt(reach * reach - depth * depth))
            reach = reach_at(_flight_time_s(origin.distance_to(point), speed_mps), toward, _relative(origin, axis, point) - centre)
        if abs(depth) < reach:
            angles.append(_relative(origin, axis, Vec2(goal.x, keeper_at.y + sign * math.sqrt(reach * reach - depth * depth))))
    return (min(angles), max(angles)) if angles else ()


def keeper_return_s(keeper: PlayerState | None, depth_m: float) -> float:
    """Temps (s) qu'il faut au gardien pour reculer de `depth_m` vers sa ligne, face au ballon (`format-court/03h`) : sur une
    frappe de loin qui passerait au-dessus de lui, il recule au lieu de rester sur place. Allure à reculons et montée en vitesse
    de tout joueur (`movement`), aucune constante nouvelle ; gardien neutre sans gardien."""
    who = keeper if keeper is not None else PlayerState("", "", "GK", Vec2(0.0, 0.0), Vec2(0.0, 0.0), 60.0, 60.0, 60.0, Vec2(0.0, 0.0))
    top = max_speed_mps(effective_rating(who, "Pace")) * direction_speed_factor(Vec2(1.0, 0.0), Vec2(-1.0, 0.0))
    return time_to_cover_s(0.0, top, accel_tau_s(effective_rating(who, "Acceleration")), depth_m)


def _shank_share(shooter: PlayerState, goal: Vec2, opponents: list[PlayerState], aim: float = 0.0) -> float:
    """Part des tirs dévissés (`draw_shot_error`) : ils ne partent pas en vol, ni contrés ni cadrés. `aim` : visée en
    largeur (rad, relative à l'axe vers le centre du but, ticket v2-realisme/05l)."""
    _, under = on_target_axes(shooter, goal, opponents)
    sigma = shot_error_sigma(shooter, goal, opponents)
    return SHANK_SHARE * (sigma / SHOT_ERROR_SIGMA_RAD) ** 2 * (1.0 - _wide_share(shooter, goal, sigma, aim) * under)


def _wide_share(shooter: PlayerState, goal: Vec2, sigma: float, aim: float) -> float:
    """Chance de rester entre les poteaux en visant `aim` (rad, relative à l'axe vers le centre du but)."""
    low, high, _ = _goal_angle(shooter.position, goal)
    return 0.5 * (math.erf((high - aim) / (sigma * math.sqrt(2.0))) - math.erf((low - aim) / (sigma * math.sqrt(2.0))))


def aim_angles(shooter: PlayerState, goal: Vec2) -> tuple[float, float]:
    """Les deux visées en largeur (rad, relatives à l'axe vers le centre du but ; ticket v2-realisme/05l) :
    `AIM_INSIDE_POST_M` à l'intérieur de chaque poteau."""
    axis = (goal - shooter.position).normalized()
    inner = GOAL_WIDTH_M / 2.0 - AIM_INSIDE_POST_M
    return tuple(_relative(shooter.position, axis, Vec2(goal.x, goal.y + side * inner)) for side in (-1.0, 1.0))


def aim_note(shooter: PlayerState) -> float:
    """Note qui règle l'erreur du tireur sur le côté à viser (ticket v2-realisme/L100c, DEC-310) : au pied dans la surface,
    contexte « choix du côté du tir » (Decisions 0,7, Finishing 0,3) ; de loin et de la tête, Decisions seule."""
    if in_penalty_area(shooter.team, shooter.position) and not shooter.with_head:
        return contextual_rating(shooter, CHOIX_DU_COTE)
    return effective_rating(shooter, "Decisions")


def aim_shares(shooter: PlayerState, chances: tuple[float, float]) -> tuple[float, float]:
    """Chance de viser chacun des deux côtés du but (`aim_angles`), selon la chance de but `chances` qu'il y a
    (ticket v2-realisme/L100c) : il juge chaque côté avec l'erreur de toutes ses décisions
    (`decision.error_at`, à la note `aim_note` ; sans gêne : la pression pèse déjà sur la précision du tir) et vise celui
    qu'il croit le meilleur. Deux erreurs indépendantes d'écart-type σ : Φ(écart / (√2 σ)). Côtés égaux : une chance sur
    deux. Seule loi du côté visé, pour la décision, l'xG et le départ du tir."""
    from v2engine.decision import error_at  # import local : decision dépend de shooting

    sigma = error_at(aim_note(shooter)) * max(*chances, 1e-3)  # plancher : celui de `decision.choose_action`
    first = _STANDARD_NORMAL.cdf((chances[0] - chances[1]) / (math.sqrt(2.0) * sigma))
    return first, 1.0 - first


def _aim_sides(shooter: PlayerState, goal: Vec2, keeper: PlayerState | None, opponents: list[PlayerState],
               mates: list[PlayerState] = ()) -> list[tuple[float, float, float]]:
    """Pour chacune des deux visées (`aim_angles`), parts de `_flight_shares` pondérées par la part non dévissée, départ
    anticipé du gardien compris (ticket 03l), avec les lois de la résolution."""
    aims = aim_angles(shooter, goal)
    fallback = goal + (shooter.position - goal).normalized() * KEEPER_REFERENCE_M  # repli neutre (`_goal_angles`)
    screens = _screens(shooter, keeper, opponents, mates) if keeper is not None else ()

    def at_speed(spread: float) -> list[tuple[float, float, float]]:
        per_aim = _flight_shares(shooter, goal, keeper, opponents, aims, mates, 0, spread)
        # départ anticipé du gardien (ticket 03l) : sans départ, bon côté, contre-pied, pondérés par leurs chances
        go, right = keeper_lean_odds(keeper, shooter.position, screens, shot_speed_mps(shooter, goal, spread), fallback)
        if go <= 0.0:
            return per_aim
        weights = (1.0 - go, go * right, go * (1.0 - right))
        cases = (per_aim, *(_flight_shares(shooter, goal, keeper, opponents, aims, mates, read, spread) for read in (1, -1)))
        return [tuple(sum(w * case[i][k] for w, case in zip(weights, cases)) for k in range(3)) for i in range(len(aims))]
    # la frappe s'écarte de sa vitesse habituelle (`SHOT_SPEED_SPREAD`) : deux vitesses, un écart-type de part et d'autre
    slow, fast = at_speed(-SHOT_SPEED_SPREAD), at_speed(SHOT_SPEED_SPREAD)
    per_aim = [tuple((a + b) / 2.0 for a, b in zip(*pair)) for pair in zip(slow, fast)]
    kept = [1.0 - _shank_share(shooter, goal, opponents, aim) for aim in aims]
    return [(k * shares[0], k * shares[1], k * shares[2]) for k, shares in zip(kept, per_aim)]


def _aimed(shooter: PlayerState, goal: Vec2, keeper: PlayerState | None, opponents: list[PlayerState],
           mates: list[PlayerState] = ()) -> tuple[float, float, float]:
    """Visée (tickets v2-realisme/05l et L100c) : espérance sur les deux côtés, chacun à sa chance d'être visé
    (`aim_shares`), dévissés compris : (chance de but sans les contres, chance d'être contré, chance de but et de ne pas
    être contré). Même loi à l'évaluation (décision, xG) et au départ du tir (`draw_shot_error`)."""
    sides = _aim_sides(shooter, goal, keeper, opponents, mates)
    first, second = aim_shares(shooter, (sides[0][2], sides[1][2]))
    return tuple(first * a + second * b for a, b in zip(*sides))


def _height_at_s(error: float, sigma: float, to_line: float, elapsed: float, speed_mps: float) -> float:
    """Hauteur du bas d'un tir (écart en hauteur `error`, rad) `elapsed` secondes après la frappe, par la loi du moteur
    (`match._step_holder`, tickets 02a2 et 14a2b) : hauteur à la ligne `line_height_m`, point de chute `ground_strike_m`,
    vitesse verticale `launch_vz_to` au temps de trajet du moteur ; après le point de chute, au sol (rebond ignoré :
    plus bas que la frappe)."""
    at_line = line_height_m(math.tan(error), sigma, to_line, 2.0 * portee.BALL_RADIUS_M)
    landing = freinage.stepped_travel_time_s(ground_strike_m(at_line, to_line), speed_mps, _ENGINE_TICK_S,
                                             airborne=True)
    if landing is not None and elapsed >= landing:
        return 0.0
    return hauteur.height_at(0.0, hauteur.launch_vz_to(max(0.0, at_line), landing), elapsed)[0]


def _under_error(sigma: float, to_line: float, elapsed: float, ceiling: float, speed_mps: float) -> float:
    """Plus grand écart en hauteur (rad, tiré comme `draw_shot_error`) d'un tir dont le bas passe encore sous `ceiling`
    `elapsed` secondes après la frappe (ticket v2-hauteur-ballon/03a : un défenseur ne contre que sous son plafond) ;
    ±inf si tous ou aucun. La hauteur croît avec l'écart : dichotomie."""
    if to_line <= 0.0 or sigma <= 0.0:
        return math.inf
    low, high = -_MAX_HEIGHT_ERROR_RAD, _MAX_HEIGHT_ERROR_RAD
    if _height_at_s(high, sigma, to_line, elapsed, speed_mps) <= ceiling:
        return math.inf
    if _height_at_s(low, sigma, to_line, elapsed, speed_mps) > ceiling:
        return -math.inf
    for _ in range(_BISECTION_STEPS):
        mid = 0.5 * (low + high)
        if _height_at_s(mid, sigma, to_line, elapsed, speed_mps) <= ceiling:
            low = mid
        else:
            high = mid
    return 0.5 * (low + high)


# Bornes de la dichotomie de `_under_error` (pas des constantes produit) : écart en hauteur au-delà de ±60°, part
# négligeable des tirs ; 16 pas, écart limite à 0,002° près.
_MAX_HEIGHT_ERROR_RAD = math.pi / 3.0
_BISECTION_STEPS = 16


def _block_covers(shooter: PlayerState, goal: Vec2, opponents: list[PlayerState],
                  sigma: float, spread: float = 0.0) -> list[tuple[float, float, float, float]]:
    """Écarts de tir (angles relatifs à l'axe vers le centre du but) qui passent à la portée de chaque défenseur de champ
    devant le tireur (contre physique, `match._blocked`) : à sa place quand le ballon arrive à lui (il garde sa vitesse),
    portée `block_reach_m` au temps de vol ; tout l'angle s'il est déjà au contact du tireur. Approximation : la portée
    est prise sur la ligne joueur-tireur. Troisième et quatrième termes : chance de contre de ce défenseur sur ces écarts,
    `BLOCK_CHANCE` × part des tirs qui passent sous son plafond (ticket v2-hauteur-ballon/03a), sur tous les tirs puis
    sur les seuls tirs sous la barre (ceux qui peuvent marquer) ; hauteur indépendante de la largeur, distance à la
    ligne prise au centre du but, comme pour le cadre (`on_target_axes`)."""
    axis = (goal - shooter.position).normalized()
    to_goal = shooter.position.distance_to(goal)
    covers, speed = [], shot_speed_mps(shooter, goal, spread)
    for opponent in opponents:
        if opponent.poste == "GK":
            continue
        at = opponent.position
        elapsed = math.inf
        for _ in range(2):  # temps jusqu'à sa place à l'arrivée du ballon
            elapsed = _flight_time_s(shooter.position.distance_to(at), speed)
            if math.isinf(elapsed):
                break
            at = opponent.position + opponent.velocity * elapsed
        if math.isinf(elapsed):
            continue
        offset = at - shooter.position
        along, gap = offset.x * axis.x + offset.y * axis.y, offset.length()
        reach = block_reach_m(elapsed)
        limit = _under_error(sigma, to_goal, elapsed, portee.player_ceiling_m(opponent), speed)
        bar = math.atan2(GOAL_HEIGHT_M - SHOT_AIM_HEIGHT_M, to_goal)  # écart limite sous la barre (`on_target_axes`)
        chance = BLOCK_CHANCE * _STANDARD_NORMAL.cdf(limit / sigma)
        chance_scoring = BLOCK_CHANCE * _STANDARD_NORMAL.cdf(min(limit, bar) / sigma) / _STANDARD_NORMAL.cdf(bar / sigma)
        if gap <= reach:
            covers.append((-math.inf, math.inf, chance, chance_scoring))
        elif 0.0 < along <= to_goal:  # devant le tireur, avant le but
            centre, half = _relative(shooter.position, axis, at), math.asin(reach / gap)
            if elapsed < BLOCK_REACTION_S:
                # la boucle de match juge le contact pas par pas : au premier pas où il tend la jambe, le ballon déjà passé
                # peut encore être à sa portée (`BLOCK_WIDTH_M`) ; écarts qui l'y mettent, à la distance parcourue alors
                ready = _flight_distance_m(math.ceil(BLOCK_REACTION_S / _ENGINE_TICK_S - 1e-9) * _ENGINE_TICK_S, speed)
                cosine = (ready * ready + gap * gap - BLOCK_WIDTH_M * BLOCK_WIDTH_M) / (2.0 * ready * gap)
                if cosine < 1.0:
                    half = max(half, math.acos(max(-1.0, cosine)))
            covers.append((centre - half, centre + half, chance, chance_scoring))
    return covers


def _screens(shooter: PlayerState, keeper: PlayerState, opponents: list[PlayerState],
             mates: list[PlayerState]) -> tuple[Vec2, ...]:
    """Joueurs (adversaires et coéquipiers `mates`) qui masquent au gardien un tir de `shooter` (ticket 05k)."""
    return screens_between(shooter.position, keeper.position, [p for p in (*opponents, *mates)
                                                               if p.name not in (shooter.name, keeper.name)])


def _read_cover(plus, minus, read: int):
    """Angles couverts par un gardien parti tôt (ticket 03l), d'après ses couvertures lancé vers les y croissants
    (`plus`) et décroissants (`minus`) : bon côté (`read` 1), chaque bord est celui de l'élan vers lui (le plus large) ;
    contre-pied (-1), celui de l'élan opposé (le plus étroit)."""
    if plus is None or minus is None:
        return None if read > 0 or (plus is None and minus is None) else (plus or minus)
    if not plus or not minus:
        return (plus or minus) if read > 0 else ()
    if read > 0:
        return min(plus[0], minus[0]), max(plus[1], minus[1])
    low, high = max(plus[0], minus[0]), min(plus[1], minus[1])
    return (low, high) if high > low else ()


def _goal_angles(shooter: PlayerState, goal: Vec2, keeper: PlayerState | None,
                 sigma: float, opponents: list[PlayerState] = (), mates: list[PlayerState] = (), read: int = 0,
                 spread: float = 0.0) -> tuple[list[tuple[float, float]], list[tuple[float, float, float]]]:
    """Écarts de tir qui donnent un but en largeur : l'angle du but privé de l'angle que couvre le gardien
    (`_keeper_cover`). Sans gardien identifiable (effectif synthétique), repli neutre comme `keeper_position_factor` :
    gardien bien placé, à `KEEPER_REFERENCE_M` de sa ligne sur l'axe du tir. Rend aussi les écarts du but que le
    gardien couvre en largeur, et la part des tirs sous la barre qui y passent au-dessus de son plafond (mains dans sa
    surface, tranches de champ hors de sa surface : `portee.player_ceiling_m`, ticket v2-hauteur-ballon/03b, comme
    `match._keeper_reaches`) au temps de vol jusqu'à sa hauteur sur l'axe, hauteur par la loi du moteur
    (`_under_error`) ; indépendante de la largeur, comme pour le contre (`_block_covers`). Tireur dans sa portée : aucun
    tir ne passe au-dessus (ballon encore au ras du sol). Ticket 05k : adversaires et coéquipiers `mates` qui masquent le
    tir au gardien (`screens_between`). Ticket 03l : `read`, gardien parti tôt du bon côté (1) ou à contre-pied (-1),
    élan de `KEEPER_LEAN_MPS` le long de sa ligne vers le côté où va le ballon, ou à l'opposé."""
    # poteaux (lot v2-collectif/L33, ticket 35c, `match._woodwork`) : marque sans toucher un poteau le ballon qui passe
    # entier à l'intérieur ; le ballon qui touche le poteau et rentre quand même (environ 14 % des montants) est ignoré
    low, high, axis = _goal_angle(shooter.position, goal, GOAL_WIDTH_M / 2.0 - portee.BALL_RADIUS_M)
    keeper_at = keeper.position if keeper is not None else goal + (shooter.position - goal).normalized() * KEEPER_REFERENCE_M
    velocity = keeper.velocity if keeper is not None else Vec2(0.0, 0.0)  # élan à la frappe (ticket 03f)
    profile = keeper_profile(keeper, one_on_one(shooter, goal, list(opponents)))  # notes du gardien (ticket 03b1)
    screens = _screens(shooter, keeper, opponents, mates) if keeper is not None else ()
    speed = shot_speed_mps(shooter, goal, spread)
    covered = _keeper_cover(shooter.position, goal, axis, keeper_at, velocity, profile, screens, speed)
    if read:
        lean = Vec2(0.0, KEEPER_LEAN_MPS)
        plus, minus = (_keeper_cover(shooter.position, goal, axis, keeper_at, velocity + lean * side, profile, screens, speed)
                       for side in (1.0, -1.0))
        covered = _read_cover(plus, minus, read)
    if covered is None:
        return [], []  # le ballon passe forcément à sa portée
    if not covered or covered[1] <= low or covered[0] >= high:
        return [(low, high)], []
    to_goal = shooter.position.distance_to(goal)
    along = (keeper_at.x - shooter.position.x) * axis.x + (keeper_at.y - shooter.position.y) * axis.y
    ceiling = portee.player_ceiling_m(keeper) if keeper is not None else portee.neutral_keeper_ceiling_m()
    bar = _STANDARD_NORMAL.cdf(math.atan2(GOAL_HEIGHT_M - SHOT_AIM_HEIGHT_M, to_goal) / sigma)  # part des tirs sous la barre
    passing = min(max(along, 0.0), to_goal)
    elapsed = _flight_time_s(passing, speed)

    def over(top: float, when: float) -> float:  # part des tirs sous la barre qui passent plus haut que `top` à l'instant `when`
        return max(0.0, 1.0 - min(1.0, _STANDARD_NORMAL.cdf(_under_error(sigma, to_goal, when, top, speed) / sigma) / bar))
    reaction, standing, dive = profile
    here = keeper_reach_m(elapsed, 0.0, reaction, standing, dive)
    # plus le ballon passe loin de lui, moins il l'atteint haut (`lateral_reach_m`)
    tops = [min(ceiling, KEEPER_HANDS_M + here * math.sqrt(1.0 - u * u)) for u in _REACH_MIDS]
    lost = [over(top, elapsed) for top in tops]
    if max(lost) > 0.0:  # il recule (`match._falls_back`) : au tiers, aux deux tiers ou au bout du chemin vers sa ligne
        high_ones = over(ceiling, elapsed)  # au-dessus de ses mains : les seuls sur lesquels il recule
        beyond = [max(0.0, part - high_ones) for part in lost]  # le reste, trop loin de côté, ne se rattrape pas en reculant
        for share in (1.0 / 3.0, 2.0 / 3.0, 1.0):
            when = _flight_time_s(passing + share * (to_goal - passing), speed)
            left = when - keeper_return_s(keeper, share * abs(keeper_at.x - goal.x))
            if left <= reaction:
                continue
            reach = keeper_reach_m(left, 0.0, reaction, standing, dive)
            for band, u in enumerate(_REACH_MIDS):
                if lost[band] > 0.0 and u * here < reach:  # de là, à la même distance de côté
                    top = min(ceiling, KEEPER_HANDS_M + math.sqrt(reach * reach - (u * here) ** 2))
                    # il ne recule que sur un ballon plus haut que ses mains, comme dans le match
                    lost[band] = min(lost[band], beyond[band] + min(high_ones, over(top, when)))
    middle = _relative(shooter.position, axis, keeper_at)
    kept_out = []
    for (u0, u1), part in zip(zip(_REACH_EDGES, _REACH_EDGES[1:]), lost):
        for edge in covered:  # de part et d'autre de lui, jusqu'à chaque bord de sa portée
            lo, hi = sorted((middle + u0 * (edge - middle), middle + u1 * (edge - middle)))
            lo, hi = max(low, lo), min(high, hi)
            if hi > lo:
                kept_out.append((lo, hi, part))
    return [(lo, hi) for lo, hi in ((low, covered[0]), (covered[1], high)) if hi > lo], kept_out


def _flight_shares(shooter: PlayerState, goal: Vec2, keeper: PlayerState | None,
                   opponents: list[PlayerState], aims: tuple[float, ...] | None = None, mates: list[PlayerState] = (),
                   read: int = 0, spread: float = 0.0):
    """Tir en vol (non dévissé), écart en largeur gaussien (`shot_error_sigma`) : (chance de but sans les contres, chance
    d'être contré, chance de but et de ne pas être contré). Les écarts sont découpés aux bords du but, de la portée du
    gardien et de celle de chaque défenseur ; sur chaque tranche, un ballon contré par l'un n'atteint pas les suivants
    (`BLOCK_CHANCE` par défenseur touché). La hauteur (sous la barre) ne joue que sur le but ; dans la portée du
    gardien, marquent les tirs qui passent au-dessus de ses mains (ticket v2-hauteur-ballon/03b, `_goal_angles`). Visée
    au centre du but ; avec `aims` (rad, ticket v2-realisme/05l), la liste des trois parts pour chaque visée, découpes calculées une fois."""
    sigma = shot_error_sigma(shooter, goal, opponents)
    _, under = on_target_axes(shooter, goal, opponents)
    scoring, kept_out = _goal_angles(shooter, goal, keeper, sigma, opponents, mates, read, spread)
    covers = _block_covers(shooter, goal, opponents, sigma, spread)
    cuts = sorted({-math.inf, math.inf, *(c for span in scoring for c in span), *(c for lo, hi, _ in kept_out for c in (lo, hi)),
                   *(c for c_lo, c_hi, _, _ in covers for c in (c_lo, c_hi))})
    slices = []
    for lo, hi in zip(cuts, cuts[1:]):
        here = [(chance, scoring_chance) for c_lo, c_hi, chance, scoring_chance in covers if c_lo <= lo and hi <= c_hi]
        through = math.prod(1.0 - chance for chance, _ in here)  # tous les tirs (03a)
        through_scoring = math.prod(1.0 - chance for _, chance in here)  # tirs sous la barre
        # part des tirs sous la barre qui marquent : tous hors de la portée du gardien, ceux qui passent au-dessus de
        # ses mains dans sa portée (03b ; ponytail : hauteur au-dessus du gardien indépendante de celle des contres)
        scores = 1.0 if any(g_lo <= lo and hi <= g_hi for g_lo, g_hi in scoring) else \
            next((part for k_lo, k_hi, part in kept_out if k_lo <= lo and hi <= k_hi), 0.0)
        slices.append((lo, hi, through, through_scoring, scores))

    def shares(aim: float) -> tuple[float, float, float]:
        def below(angle: float) -> float:
            return 0.5 * (1.0 + math.erf((angle - aim) / (sigma * math.sqrt(2.0))))

        goal_share = blocked = goal_unblocked = 0.0
        for lo, hi, through, through_scoring, scores in slices:
            mass = below(hi) - below(lo)
            blocked += mass * (1.0 - through)
            if scores:
                goal_share += mass * under * scores
                goal_unblocked += mass * under * through_scoring * scores
        return goal_share, blocked, goal_unblocked

    if aims is None:
        return shares(0.0)
    return [shares(aim) for aim in aims]


def physical_shot_chance(shooter: PlayerState, goal: Vec2, keeper: PlayerState | None,
                         opponents: list[PlayerState], mates: list[PlayerState] = ()) -> float:
    """Chance de but d'un tir non contré, calculée avec les lois de sa résolution (ticket v2-realisme/05e) : écart du
    ballon gaussien (`shot_error_sigma`, note, pression et Composure comprises), dévissé (`draw_shot_error`), cadre
    (entre les poteaux, sous la barre), arrêt si le ballon passe à la portée du gardien (`keeper_reach_m`) au temps de
    vol jusqu'à lui et si le ballon passe sous son plafond (mains dans sa surface, ticket v2-hauteur-ballon/03b) ;
    gardien immobile pendant le vol (réserve A1 du 05h), avec son élan de la frappe pendant sa réaction (ticket 03f).
    Quelques `erf`, aucune constante nouvelle.
    Approximation : largeur et hauteur supposées indépendantes, comme au 35b. Toute modification de la résolution
    (gardien, cadrage, contre, vitesse du tir) se reporte ici ; contrôle : `scripts/shot_calibration.py`."""
    return _aimed(shooter, goal, keeper, opponents, mates)[0]


def physical_block_probability(shooter: PlayerState, goal: Vec2, opponents: list[PlayerState],
                               keeper: PlayerState | None = None) -> float:
    """Chance que le tir soit contré, avec les lois du contre physique (ticket v2-realisme/05e, `_flight_shares`) ;
    `keeper` : le côté visé dépend de sa place (ticket v2-realisme/L100c). Le
    cône `block_probability` (tir visant un point du but au hasard) reste la règle du gardien (`gardien.py`)."""
    return _aimed(shooter, goal, keeper, opponents)[1]


# xG (ticket v2-realisme/06a, proposé le 09/11/2026, validé par délégation du propriétaire ; décision D-V12). xG neutre :
# chance de but d'un tireur moyen face à un gardien moyen, à la même place, dans la même situation (adversaires, position
# du gardien, contre compris) : `occasion_quality` avec les notes neutres. xG après frappe : chance qu'un gardien moyen,
# placé où est le vrai gardien, n'atteigne pas un ballon passant à cet écart après ce temps de vol (portée du 05b), avec
# une incertitude de portée de `PSXG_SPREAD_M` (logistique) ; 0 pour un tir hors du cadre. Dispersion de la portée d'un
# gardien : non trouvée, ordre de grandeur. Étalement ramené de 0,3 à 0,15 m (ticket v2-realisme/06b, réserve A1 du 06a,
# validé par délégation du propriétaire) : sur 50 matchs, xG après frappe moins buts des tirs cadrés jugés passe de
# + 0,33 ± 0,12 à + 0,02 ± 0,09 par match.
PSXG_SPREAD_M = 0.15
# Attributs d'une copie neutre (ticket v2-realisme/06b, réserve A1 de l'expert) : vide, donc chaque note vaut la valeur par
# défaut de `player_attribute` comme pour `attributes=None` ; reconnaissable par son identité (un profil forcé du banc,
# `scripts/measure_v2._force_attribute`, ne la force pas).
NEUTRAL_ATTRIBUTES = MappingProxyType({})


def _neutralised(shooter: PlayerState, keeper: PlayerState | None, opponents: list[PlayerState]):
    """Copies du tireur et du gardien aux notes neutres (`NEUTRAL_ATTRIBUTES`), et les adversaires avec ce gardien."""
    neutral = replace(shooter, attributes=NEUTRAL_ATTRIBUTES)
    neutral_keeper = replace(keeper, attributes=NEUTRAL_ATTRIBUTES) if keeper is not None else None
    return neutral, neutral_keeper, [neutral_keeper if keeper is not None and o is keeper else o for o in opponents]


def neutral_xg(shooter: PlayerState, goal: Vec2, keeper: PlayerState | None, opponents: list[PlayerState],
               mates: list[PlayerState] = ()) -> float:
    """xG neutre d'un tir de `shooter` : indépendant des notes du tireur et du gardien (`NEUTRAL_ATTRIBUTES`) ; un
    écran (ticket 05k) est une donnée de la situation, il y entre."""
    neutral, neutral_keeper, rivals = _neutralised(shooter, keeper, opponents)
    return occasion_quality(neutral, goal, neutral_keeper, rivals, mates)


def neutral_open_chance(shooter: PlayerState, goal: Vec2, keeper: PlayerState | None,
                        opponents: list[PlayerState], mates: list[PlayerState] = ()) -> float:
    """Chance neutre hors contre (tickets v2-realisme/06c et 05e) : l'xG neutre sans les contres, pour découper l'écart
    buts moins xG en contre, exécution et gardien."""
    neutral, neutral_keeper, rivals = _neutralised(shooter, keeper, opponents)
    return physical_shot_chance(neutral, goal, neutral_keeper, rivals, mates)


def post_shot_xg(gap_m: float, elapsed_s: float, toward_mps: float = 0.0, height_m: float = 0.0) -> float:
    """xG après frappe d'un tir cadré qui passe à `gap_m` du gardien `elapsed_s` après la frappe ; `toward_mps` : son
    élan à la frappe vers le ballon (ticket 03f) ; `height_m` : hauteur du ballon à son passage (`format-court/03j`)."""
    return 1.0 / (1.0 + math.exp(-(gap_m - lateral_reach_m(keeper_reach_m(elapsed_s, toward_mps), height_m)) / PSXG_SPREAD_M))


def draw_shot_error(shooter: PlayerState, goal: Vec2, opponents: list[PlayerState],
                    keeper: PlayerState | None = None, mates: list[PlayerState] = ()) -> tuple[float, float] | None:
    """Tir en vol (ticket v2-realisme/05a) : écarts d'angle tirés au départ, en largeur (rad, autour de l'axe vers le centre
    du but) et en hauteur (rad, autour de la visée à `SHOT_AIM_HEIGHT_M`) ; `None` pour un tir dévissé. Mêmes lois que
    `classify_unscored` (35b), sans tirage du but : l'issue se lit sur la ligne. Dévissé : `SHANK_SHARE` x (écart
    relatif)² des tirs hors du cadre, soit la même part des tirs ratés qu'au 35b. Depuis le ticket v2-realisme/05l,
    l'écart en largeur se tire autour d'un côté du but (`aim_angles`), plus autour du centre du but ; depuis le ticket
    v2-realisme/L100c, ce côté se choisit d'après la place du gardien `keeper`, des adversaires et des coéquipiers
    `mates` (`aim_shares`), avec les mêmes tirages."""
    sigma = shot_error_sigma(shooter, goal, opponents)
    sides = _aim_sides(shooter, goal, keeper, opponents, mates)
    first, _ = aim_shares(shooter, (sides[0][2], sides[1][2]))
    aim = aim_angles(shooter, goal)[0 if TIR.random() < first else 1]
    if TIR.random() < _shank_share(shooter, goal, opponents, aim):
        return None
    return aim + TIR.gauss(0.0, sigma), TIR.gauss(0.0, sigma)


_STANDARD_NORMAL = NormalDist()


def line_height_m(slope: float, sigma: float, distance_m: float, ball_diameter_m: float) -> float:
    """Hauteur du bas du ballon quand il passe la ligne de but (ticket v2-hauteur-ballon/02a2), tirée de l'écart en hauteur
    déjà tiré au départ (`draw_shot_error`, pente `slope`, écart-type `sigma`), sans nouveau tirage ni constante.
    La hauteur de la loi du 35b (`SHOT_AIM_HEIGHT_M` + distance × pente) se lit comme celle du bas du ballon :
    - au-dessus de la barre (`GOAL_HEIGHT_M`) : telle quelle, le tir passe au-dessus, bas du ballon au-dessus de la barre ;
    - sous la barre : la même loi conditionnée à « bas du ballon au-dessus du sol, centre sous la barre », par transport
      de quantile (le quantile de l'écart dans « sous la barre » devient le même quantile dans « entre le sol et la barre
      moins un rayon » ; lot L33, tickets 35d et 35c, sans constante). La part des tirs sous la barre et au-dessus reste
      celle du 35b ; un tir dont le haut dépasse 2,44 m touche le dessous de la barre (`match._woodwork`).
    Jamais négative depuis le 35d (`ground_strike_m` rend alors la distance de la ligne). Distance nulle : 0 (tir depuis
    la ligne)."""
    height = SHOT_AIM_HEIGHT_M + distance_m * slope
    if distance_m <= 0.0:
        return 0.0
    if height >= GOAL_HEIGHT_M:
        return height
    error = math.atan(slope)
    under_bar = _STANDARD_NORMAL.cdf(math.atan2(GOAL_HEIGHT_M - SHOT_AIM_HEIGHT_M, distance_m) / sigma)
    # fenêtre du lot v2-collectif/L33 : du sol (bas du ballon à 0 à la ligne ; troncature basse, ticket 35d, avant : 36 % des
    # tirs en vol visés sous le sol, 27 % roulaient à la ligne) au centre du ballon sous le bord bas de la barre (ticket
    # 35c : le dessous de la barre se touche, barre rentrante ou renvoyée vers le bas)
    top = GOAL_HEIGHT_M - ball_diameter_m / 2.0
    under_top = _STANDARD_NORMAL.cdf(math.atan2(top - SHOT_AIM_HEIGHT_M, distance_m) / sigma)
    ground = _STANDARD_NORMAL.cdf(math.atan2(-SHOT_AIM_HEIGHT_M, distance_m) / sigma)
    quantile = ground + _STANDARD_NORMAL.cdf(error / sigma) / under_bar * (under_top - ground)
    if not ground < quantile < under_top:
        return 0.0 if quantile <= ground else top
    mapped = sigma * _STANDARD_NORMAL.inv_cdf(quantile)
    return min(max(0.0, SHOT_AIM_HEIGHT_M + distance_m * math.tan(mapped)), top)


def ground_strike_m(line_height: float, distance_m: float) -> float:
    """Distance du tireur où la droite visée (`SHOT_AIM_HEIGHT_M` au départ, `line_height` à la ligne, à `distance_m`)
    touche le sol, pour une hauteur à la ligne négative (tir parti trop bas, ticket v2-hauteur-ballon/02a2) ; la distance
    de la ligne sinon."""
    if line_height >= 0.0:
        return distance_m
    return distance_m * SHOT_AIM_HEIGHT_M / (SHOT_AIM_HEIGHT_M - line_height)


def shank_velocity(shooter: PlayerState, goal: Vec2, shot_speed: float) -> Vec2:
    """Vitesse d'un tir dévissé : lente, tournée de `SHANK_ANGLE_DEG` de l'axe du but, d'un côté tiré au hasard."""
    turn = math.radians(TIR.uniform(*SHANK_ANGLE_DEG)) * (1.0 if TIR.random() < 0.5 else -1.0)
    axis = (goal - shooter.position).normalized()
    return Vec2(axis.x * math.cos(turn) - axis.y * math.sin(turn),
                axis.x * math.sin(turn) + axis.y * math.cos(turn)) * (shot_speed * SHANK_SPEED_SHARE)


# Issue d'un tir cadré arrêté (ticket v2-collectif/28b, constantes proposées le 05/11/2026, validées par délégation du
# propriétaire). Opta classe les arrêts (capté, repoussé, du bout des gants...) sans publier de répartition ; aucune
# étude publique sur les seconds ballons : ordres de grandeur. Repère : environ 20 % des corners viennent d'un arrêt
# (relevé de 200 matchs PL et Championship, sans méthode publiée). Depuis le ticket v2-attributs-restants/03b2,
# Handling règle la part captée et les ballons relâchés (plus bas). Ni la force ni la hauteur du tir n'existent encore
# (v2-hauteur-ballon/02a, v2-attributs-restants/10a) : la difficulté passe par la chance de but et l'excentrement.
HELD, PARRIED, TIPPED = "capté", "repoussé", "claqué"
SAVE_DIFFICULTY_REF = 0.30  # chance de but au-delà de laquelle l'arrêt est le plus difficile possible
SAVE_HELD_SHARE = (0.70, 0.25)  # part captée : tir facile, tir le plus difficile (interpolation linéaire)
SAVE_OUT_SHARE = (0.25, 0.60)  # parmi les non captés, part claquée hors du terrain : tir central, tir le plus excentré
SAVE_EXCENTRIC_REF_M = 20.0  # écart latéral du tireur au centre du but qui fait un tir « le plus excentré »
PARRY_SPEED_SHARE = (0.25, 0.50)  # vitesse du ballon repoussé ou claqué, en part de la vitesse du tir
PARRY_ANGLE_DEG = (25.0, 80.0)  # repoussé : angle avec la ligne de but, du côté où file le tir
TIP_WIDE_M = (0.5, 3.0)  # claqué : point de sortie derrière la ligne, au-delà du poteau (ordre de grandeur)
_CENTRAL_SHOT = 0.1  # excentrement en dessous duquel le côté de la repoussée est tiré au hasard

# Prise de balle du gardien (ticket v2-attributs-restants/03b2, constantes proposées et validées par délégation du
# propriétaire le 22/11/2026). Repères réels (part captée et ballons relâchés selon le niveau du gardien) : non trouvés,
# ordres de grandeur. Gardien moyen : Handling 60, médiane des gardiens de Ligue 1 de la base ; un gardien sans note
# (effectif synthétique, copie neutre de l'xG) vaut le gardien moyen. Handling déplace la part captée (99 : + 0,195 ;
# 40 : − 0,10) ; une prise peut être relâchée (`FUMBLED`), ballon lent tombé devant le gardien, compté « repoussé » dans
# les statistiques et marqué dans la trace : 4 % des prises à 60, 1,1 % à 99, 5,5 % à 40.
HANDLING_REFERENCE_NOTE = 60.0
HANDLING_HELD_PER_POINT = 0.005  # part captée en plus par point de Handling au-dessus de la référence
SAVE_HELD_BOUNDS = (0.10, 0.90)  # part captée jamais nulle (parade d'exception d'un gardien faible), jamais sûre
FUMBLE_SHARE = 0.04  # part des prises relâchées, gardien moyen
FUMBLE_PER_POINT = 0.00075  # part relâchée en moins par point de Handling au-dessus de la référence
FUMBLE_BOUNDS = (0.005, 0.10)  # boulette jamais exclue, même pour un très bon gardien
# ballon relâché : vitesse au départ du gardien ; il s'arrête à 1 à 3 m de lui (1,04 à 2,83 m avec la loi de freinage de la
# base ; relevée de (1,0 ; 2,0), décision du propriétaire du 29/11/2026, réserve A2 du fusion-sur-main/02a)
FUMBLE_SPEED_MPS = (1.6, 2.7)
FUMBLE_ANGLE_DEG = 60.0  # ballon relâché : écart maximal avec la perpendiculaire à la ligne de but, vers le terrain
FUMBLED = "relâché"  # issue interne : une prise manquée, rangée avec `PARRIED` dans la trace


def excentricity(origin: Vec2, goal: Vec2) -> float:
    """0 pour un tir face au but, 1 pour un tir parti à `SAVE_EXCENTRIC_REF_M` ou plus de l'axe."""
    return min(1.0, abs(origin.y - goal.y) / SAVE_EXCENTRIC_REF_M)


def keeper_handling(keeper: PlayerState | None) -> float:
    """Note de Handling du gardien (ticket 03b2) ; gardien moyen s'il n'a pas de notes (`None`, effectif synthétique)
    ou s'il est la copie neutre de l'xG (`NEUTRAL_ATTRIBUTES`)."""
    if keeper is None or keeper.attributes is None or keeper.attributes is NEUTRAL_ATTRIBUTES:
        return HANDLING_REFERENCE_NOTE
    return effective_rating(keeper, "Handling")


def save_shares(chance: float, origin: Vec2, goal: Vec2,
                handling: float = HANDLING_REFERENCE_NOTE) -> tuple[float, float, float]:
    """Parts (capté, repoussé, claqué) d'un arrêt, selon la chance de but du tir (`shot_probability`), son
    excentrement et la prise de balle du gardien (Handling, ticket 03b2) : un tir dangereux est moins souvent capté, un
    tir excentré plus souvent claqué en corner, un gardien sûr de ses mains capte plus."""
    difficulty = min(1.0, chance / SAVE_DIFFICULTY_REF)
    held = SAVE_HELD_SHARE[0] + (SAVE_HELD_SHARE[1] - SAVE_HELD_SHARE[0]) * difficulty
    held += HANDLING_HELD_PER_POINT * (handling - HANDLING_REFERENCE_NOTE)
    held = min(SAVE_HELD_BOUNDS[1], max(SAVE_HELD_BOUNDS[0], held))
    out = SAVE_OUT_SHARE[0] + (SAVE_OUT_SHARE[1] - SAVE_OUT_SHARE[0]) * excentricity(origin, goal)
    return held, (1.0 - held) * (1.0 - out), (1.0 - held) * out


def save_outcome(chance: float, origin: Vec2, goal: Vec2, handling: float = HANDLING_REFERENCE_NOTE) -> str:
    """Tire l'issue d'un arrêt : `HELD`, `PARRIED` ou `TIPPED` (un tirage)."""
    held, parried, _ = save_shares(chance, origin, goal, handling)
    r = TIR.random()
    return HELD if r < held else PARRIED if r < held + parried else TIPPED


def fumble_share(handling: float = HANDLING_REFERENCE_NOTE) -> float:
    """Part des prises que le gardien relâche (ticket 03b2) : rare, jamais nulle, plus fréquente pour un gardien faible."""
    share = FUMBLE_SHARE - FUMBLE_PER_POINT * (handling - HANDLING_REFERENCE_NOTE)
    return min(FUMBLE_BOUNDS[1], max(FUMBLE_BOUNDS[0], share))


def fumbles(handling: float = HANDLING_REFERENCE_NOTE) -> bool:
    """Tire si une prise est relâchée (un tirage, seulement sur une prise)."""
    return TIR.random() < fumble_share(handling)


def fumble_velocity(goal: Vec2, origin: Vec2) -> Vec2:
    """Vitesse du ballon relâché (ticket 03b2) : lent, vers le terrain, à au plus `FUMBLE_ANGLE_DEG` de la
    perpendiculaire à la ligne de but ; il s'arrête devant le gardien, dans sa surface (seconde occasion)."""
    into_pitch = 1.0 if origin.x > goal.x else -1.0
    angle = math.radians(TIR.uniform(-FUMBLE_ANGLE_DEG, FUMBLE_ANGLE_DEG))
    return Vec2(into_pitch * math.cos(angle), math.sin(angle)) * TIR.uniform(*FUMBLE_SPEED_MPS)


def _shot_side(origin: Vec2, goal: Vec2) -> float:
    """Côté (+1 ou -1 en y) vers lequel file le tir prolongé ; tir central : au hasard."""
    if excentricity(origin, goal) < _CENTRAL_SHOT:
        return 1.0 if TIR.random() < 0.5 else -1.0
    return 1.0 if goal.y > origin.y else -1.0


def parry_velocity(origin: Vec2, goal: Vec2, keeper_at: Vec2, outcome: str, shot_speed: float) -> Vec2:
    """Vitesse du ballon après une parade (`PARRIED` ou `TIPPED`), depuis le gardien en `keeper_at`. Repoussé : vers le
    terrain, du côté où file le tir, à `PARRY_ANGLE_DEG` de la ligne de but (tir central : jusqu'à l'axe). Claqué : vers
    un point derrière la ligne de but, au-delà du poteau de ce côté (corner : le gardien touche en dernier). Le gardien
    étant devant sa ligne, le ballon claqué la franchit parfois entre les poteaux : vu de dessus, sans hauteur, c'est un
    ballon claqué au-dessus de la barre, corner aussi (réserve A2 de l'expert, 05/11/2026). Le tir a sa hauteur depuis
    `v2-hauteur-ballon/02a2`, pas la parade : le ballon repoussé ou claqué repart du sol (parade en hauteur non reprise au
    02a2, renvoyée à `v2-realisme/03f`)."""
    side = _shot_side(origin, goal)
    speed = shot_speed * TIR.uniform(*PARRY_SPEED_SHARE)
    into_pitch = 1.0 if origin.x > goal.x else -1.0
    if outcome == TIPPED:
        aim = Vec2(goal.x - into_pitch * 2.0, goal.y + side * (GOAL_WIDTH_M / 2.0 + TIR.uniform(*TIP_WIDE_M)))
        return (aim - keeper_at).normalized() * speed
    high = 90.0 if excentricity(origin, goal) < _CENTRAL_SHOT else PARRY_ANGLE_DEG[1]
    angle = math.radians(TIR.uniform(PARRY_ANGLE_DEG[0], high))
    return Vec2(into_pitch * math.sin(angle), side * math.cos(angle)) * speed
