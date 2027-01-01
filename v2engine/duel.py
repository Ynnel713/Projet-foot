"""Duels et tacles (Phase 3, docs/PLAN_V2.md) : un adversaire à portée du porteur du ballon peut
tenter un tacle -- fréquence des tentatives et risque de faute pilotés par Aggression seule,
issue du duel pilotée par Tackling (tacleur) contre Strength/Balance (porteur, qui protège le
ballon). IA placeholder (D-V08) : dès qu'un adversaire est à portée, il peut tenter sa chance --
pas de lecture tactique de QUAND tacler, ça viendra en Phase 5+."""

from __future__ import annotations

import math
from dataclasses import dataclass

from v2engine.attributes import duel_probability, success_probability
from v2engine.condition import effective_rating
from v2engine.contextes import (CHOIX_DEFENSIF, GARDER_LE_BALLON, GESTE_EN_DESEQUILIBRE, LIRE_LE_GESTE,
                                contextual_rating)
from v2engine.flux import ARBITRAGE, DUEL
from v2engine.geometry import Vec2, in_penalty_area
from v2engine.movement import PlayerState, turn_rate_rad_s
from v2engine.possession import deflect

# Taux de BASE (tentatives par seconde de contact) auquel un adversaire à portée tente un tacle
# plutôt que d'éviter le contact (guide, Aggression : "NOTE HAUTE : tacles plus tôt... NOTE BASSE :
# évite le contact"). Taux par seconde, pas par tick (v2-socle/06, validé le 25/10/2026) : cible
# 30-40 tacles tentés par match, réel Premier League ~33 (premierleague.com) ; écart Aggression
# conservé (~x2 entre notes extrêmes, comme l'ancien 0,5 ± 0,35). Recalibré après le facteur de tentative du 11h
# (ticket v2-realisme/11s, valeurs validées par le propriétaire le 16/11/2026) : 0,03 ± 0,021 donnait 38,6 tacles au
# taux de base mais 22,5 avec le facteur (moyenne 0,61, diagnostic 11r) ; les deux multipliés par 1,567.
# `format-court/03c` (provisoire) : multipliés par 3,5, écart entre notes extrêmes gardé. L'ancien taux était calé sur des défenseurs
# collés au porteur ; depuis le `03a` ils contiennent, et à ce taux le contact (encore 14 % du temps, 2,8 % au réel) ne donnait plus que 3
# tacles par match. À recaler quand ce contact baissera. Cible par minute de jeu : ~35 tacles et 22 fautes en 90 min, soit 9,3 et 5,9 en 24 min ; par minute de jeu
# effectif (52,8 min en vrai, 30,3 par match court, `format-court/1.03`), 20 et 12,6.
# `format-court/1.03` (propriétaire, 01/01/2027 : « Deux fois plus ») : encore doublés, même écart entre notes extrêmes ; 96 matchs :
# 7,7 -> 13,6 tacles tentés, 1,7 -> 3,7 ballons pris ou contrés. À rebaisser quand le contact (28 % du temps devant le but, 8 au réel) baissera.
_ATTEMPT_BASELINE = 0.33
_ATTEMPT_AMPLITUDE = 0.23

# Probabilité de BASE qu'un tacle (gagné ou raté : un tacle qui touche le ballon peut aussi faucher) soit une faute,
# modulée par Aggression seule -- contrepartie du guide (plus de duels tentés, plus de fautes), indépendante de
# Tackling ; la faute tirée dépend ensuite de l'issue du tacle (ticket v2-realisme/L152, `TACKLE_FOUL_OUTCOME_RATIO`), par
# où Tackling agit indirectement, sans lecture propre. Ticket v2-collectif/30, validé le 04/11/2026 : environ 30 % des tacles, soit une dizaine de fautes par
# match sur ~35 tacles ; le reste des 21-26 fautes réelles (CIES) vient des fautes de contact.
_FOUL_BASELINE = 0.30
_FOUL_AMPLITUDE = 0.25

# Gravité d'une faute (Lois du jeu, loi 12 : imprudente, inconsidérée, excès d'engagement), enregistrée pour les
# cartons (ticket v2-attributs-restants/09a). Parts fixes, indépendantes d'Aggression qui règle déjà la fréquence
# des fautes (pas de double comptage) ; validées le 04/11/2026, réel non trouvé (à sourcer au 09a).
CARELESS, RECKLESS, EXCESSIVE = "imprudente", "inconsidérée", "excès d'engagement"  # sans carton, jaune, rouge
_RECKLESS_SHARE = 0.12
_EXCESSIVE_SHARE = 0.005


def attempt_tackle_probability(aggression: float) -> float:
    """Taux (par seconde) auquel un adversaire à portée tente un tacle -- voir `_ATTEMPT_BASELINE`."""
    return success_probability(aggression, baseline=_ATTEMPT_BASELINE, amplitude=_ATTEMPT_AMPLITUDE,
                               min_prob=0.0, max_prob=1.0)


def foul_severity(reckless_share: float = _RECKLESS_SHARE, excessive_share: float = _EXCESSIVE_SHARE) -> str:
    """Gravité d'une faute (voir `_RECKLESS_SHARE`) ; parts propres à une faute en paramètre (duel aérien, ticket
    v2-realisme/15b2, report fusion-sur-main/04b2)."""
    r = ARBITRAGE.random()
    return EXCESSIVE if r < excessive_share else RECKLESS if r < excessive_share + reckless_share else CARELESS


def foul_probability(aggression: float) -> float:
    """Probabilité de base qu'un tacle soit une faute -- voir `_FOUL_BASELINE`. Lit uniquement Aggression, jamais
    Tackling (le critère d'acceptation de cette phase compare les deux à Tackling égal, voir docs/PLAN_V2.md) ; l'issue
    du tacle la module ensuite (`tackle_foul_given_outcome`, ticket v2-realisme/L152)."""
    return success_probability(aggression, baseline=_FOUL_BASELINE, amplitude=_FOUL_AMPLITUDE)


def tackle_success_probability(tackler: PlayerState, holder: PlayerState) -> float:
    """Probabilité que `tackler` gagne le ballon face à `holder` -- Tackling seul côté tacleur (qualité du geste ;
    Aggression règle déjà la fréquence des tentatives et le risque de faute : pas de double comptage, règle R1 de
    docs/CARTE_ATTRIBUTS_V2.md, ticket v2-collectif/18), Strength/Balance côté porteur (guide : Strength "gagne les
    duels, protège le ballon dos au but"). Strength seule côté porteur depuis le ticket v2-realisme/12c (décision du
    propriétaire du 14/11/2026, levée de la dérogation A3) : Balance joue APRÈS le contact (`after_contact_*`)."""
    tackler_rating = effective_rating(tackler, "Tackling")
    holder_resistance = effective_rating(holder, "Strength")
    return duel_probability(tackler_rating, holder_resistance)


# Collision asymétrique (ticket v2-realisme/11b, valeur recommandée et validée par délégation du propriétaire,
# 14/11/2026) : part du contact gagnée par chacun, Strength contre Strength sur la courbe de duel partagée. À égalité
# 50/50 ; 10 points d'écart 58/42 ; 20 points 65/35 ; 40 points ou plus 75/25 (le plus fort trois fois moins déplacé).
# Chiffre réel : non trouvé (masses de 65 à 95 kg en Ligue 1, rapport ~1,5 ; l'appui, porté par Strength, au-delà).
_CONTACT_SHARE_AMPLITUDE = 0.25
_CONTACT_SHARE_MIN = 0.5 - _CONTACT_SHARE_AMPLITUDE
_CONTACT_SHARE_MAX = 0.5 + _CONTACT_SHARE_AMPLITUDE


def contact_share(a: PlayerState, b: PlayerState) -> float:
    """Part du contact que `a` gagne face à `b` (0,25 à 0,75), Strength seule (duel de contact, docs/CARTE_ATTRIBUTS_V2.md ;
    Balance joue après le contact, ticket 12c). Le joueur qui gagne la part `s` subit `1 - s` de la correction de
    position et de vitesse : c'est un rapport de masses `s / (1 - s)`. Symétrique : `contact_share(b, a) = 1 - s`."""
    return duel_probability(effective_rating(a, "Strength"), effective_rating(b, "Strength"),
                            amplitude=_CONTACT_SHARE_AMPLITUDE, min_prob=_CONTACT_SHARE_MIN,
                            max_prob=_CONTACT_SHARE_MAX)


# Après un contact perdu (ticket v2-realisme/12c, valeurs recommandées et validées par le propriétaire le 14/11/2026) :
# perte de vitesse et délai avant d'agir, réduits par Balance (rester debout et continuer). Contact perdu : collision
# dont on reçoit la plus petite part (`contact_share`, égalité : les deux) à plus de `CONTACT_MIN_CLOSING_MPS` de
# vitesse de rapprochement, ou tacle subi sans perdre le ballon. Repères (note médiane 62 de la courbe partagée) :
# vitesse perdue 99 -> 5 %, 62 -> 20 %, 11 -> 40 % ; délai 99 -> 0,1 s, 62 -> 0,3 s, 11 -> 0,6 s. Chiffre réel :
# non trouvé (un joueur bousculé met quelques dixièmes de seconde à se rééquilibrer : ordre de grandeur).
CONTACT_MIN_CLOSING_MPS = 2.0
_SPEED_LOSS_POINTS = (0.40, 0.20, 0.05)  # note 11, 62, 99
_DELAY_POINTS_S = (0.6, 0.3, 0.1)


def _balance_curve(player: PlayerState, points: tuple[float, float, float]) -> float:
    """Valeur pour la Balance de `player` : forme en S partagée (`success_probability`, -1 à 1 autour de la médiane),
    étirée vers `points[0]` en dessous de la médiane et vers `points[2]` au-dessus (repères asymétriques)."""
    shaped = success_probability(effective_rating(player, "Balance"), baseline=0.0, amplitude=1.0,
                                 min_prob=-1.0, max_prob=1.0)
    low, mid, high = points
    return mid + shaped * ((high - mid) if shaped >= 0.0 else (mid - low))


def after_contact_speed_loss(player: PlayerState) -> float:
    """Part de sa vitesse que `player` perd après un contact perdu (0,05 à 0,40), Balance seule."""
    return _balance_curve(player, _SPEED_LOSS_POINTS)


def after_contact_delay_s(player: PlayerState) -> float:
    """Délai (s) avant que `player` puisse agir après un contact perdu (0,1 à 0,6 s), Balance seule."""
    return _balance_curve(player, _DELAY_POINTS_S)


# Balance après contact (ticket v2-attributs-contextes/06, lot L15 ; constantes proposées par Claude le 07/12/2026 et
# validées par délégation du propriétaire ; chiffres réels non trouvés, ordres de grandeur). Au contact perdu (12c) :
# - porteur : touche suivante lâchée (longueur x `conduite.LOOSE_TOUCH_STRETCH`), chance 11 -> 27 %, 62 -> 15 %,
#   99 -> 3 % (contexte « garder le ballon après un contact », Balance 0,6, Dribbling 0,4), un tirage par contact ;
# - tout joueur, pendant `OFF_BALANCE_S` = 1 s : chance de contrôle x (1 - pénalité), écart de la frappe x (1 +
#   pénalité), pénalité 11 -> 0,30, 62 -> 0,15, 99 -> 0 (contexte « geste en déséquilibre », Balance 0,6, Technique 0,4).
# La perte de vitesse et le délai avant d'agir (Balance seule, ci-dessus) restent l'effet sur le déplacement.
_LOOSE_TOUCH = (0.15, 0.12, 0.03, 0.27)  # baseline, amplitude, min, max (inversés : bonne note = petite valeur)
_OFF_BALANCE = (0.15, 0.15, 0.0, 0.30)
OFF_BALANCE_S = 1.0


def _inverse_curve(note: float, params: tuple[float, float, float, float]) -> float:
    baseline, amplitude, low, high = params
    return low + high - success_probability(note, baseline=baseline, amplitude=amplitude, min_prob=low, max_prob=high)


def loose_touch_probability(player: PlayerState) -> float:
    """Chance que le porteur qui vient de perdre un contact lâche sa touche suivante (0,03 à 0,27)."""
    return _inverse_curve(contextual_rating(player, GARDER_LE_BALLON), _LOOSE_TOUCH)


def off_balance_penalty(player: PlayerState) -> float:
    """Pénalité du geste en déséquilibre (0 à 0,30) : part de chance de contrôle perdue, part d'écart de frappe en plus."""
    return _inverse_curve(contextual_rating(player, GESTE_EN_DESEQUILIBRE), _OFF_BALANCE)


def should_attempt_tackle(aggression: float, dt: float) -> bool:
    """Tirage sur un tick de `dt` secondes : indépendant du pas de simulation (taux par seconde). Un taux modulé
    (`tackle_attempt_factor`, ticket v2-realisme/11h) se passe par `dt` multiplié par le facteur : même loi."""
    return DUEL.random() < 1.0 - math.exp(-attempt_tackle_probability(aggression) * dt)


# Tacle par derrière en dernier recours (ticket v2-realisme/11h, constantes validées par le propriétaire le 16/11/2026).
# Hors urgence, le taux de tentative est multiplié selon l'angle d'approche (mêmes repères que le 11d : 0° de face, 90°
# de côté, 180° par derrière, interpolé) : 1,0 / 0,6 / 0,15 pour Decisions 55. Decisions règle le discernement (carte
# des attributs : « choisir... tacler, attendre ») : par derrière 99 -> 0,05, 55 -> 0,15, 11 -> 0,40, interpolé
# linéairement entre ces notes ; la réduction de côté suit le même coefficient (99 -> 0,55, 11 -> 0,72), de face
# inchangé. Aggression garde seule la fréquence de base, Decisions ne fait que la moduler selon le risque (R1).
# Urgence défensive (facteur 1,0) : porteur à moins de 20 m du but défendu avec un angle de tir (à moins de 45° de
# l'axe du but, vu du centre du but), ou dernier rempart (aucun coéquipier de champ du défenseur plus près de son but
# que le porteur ; décision du propriétaire du 16/11/2026 : il ne laisse pas l'attaquant marcher vers le but ; la
# prudence liée aux cartons est un ticket à part, bloqué par v2-attributs-restants/09a). Dans la surface que défend le
# tacleur, pas d'urgence (une faute y donne un penalty) : facteur hors urgence multiplié par la prudence de surface,
# réglée par Decisions 99 -> 0,35, 55 -> 0,5, 11 -> 0,75. Chiffre réel : non trouvé (loi 12 IFAB : le tacle
# par derrière dangereux est une faute grossière ; faute dans la surface : penalty).
TACKLE_ATTEMPT_ANGLE_FACTOR = (1.0, 0.6, 0.15)  # de face, de côté, par derrière (Decisions 55)
TACKLE_DISCERNMENT_NOTES = (11.0, 55.0, 99.0)
TACKLE_BEHIND_FACTOR_BY_DECISIONS = (0.40, 0.15, 0.05)
TACKLE_BOX_FACTOR_BY_DECISIONS = (0.75, 0.50, 0.35)  # prudence de surface, commune à toutes les fautes (21c1)
# Tacle plongé (ticket v2-attributs-contextes/04a, constantes validées par le propriétaire le 17/11/2026) : hors urgence,
# lancé à plus de `TACKLE_CLOSING_FREE_MPS` vers le porteur, le taux de tentative est multiplié selon la note du
# contexte « choix défensif » : 11 -> 1,3, 55 -> 1,0, 99 -> 0,5, interpolé (le bon défenseur temporise et tacle arrêté,
# le mauvais plonge). Neutre à 55 : le volume moyen de tacles et de fautes ne baisse pas. Constat (4 matchs) : 6
# tacles plongés par match, 2 sur 3 en faute ; un tacle raté n'est presque jamais suivi d'un tir. Chiffre réel : non
# trouvé.
TACKLE_DIVE_FACTOR_BY_CHOICE = (1.3, 1.0, 0.5)
URGENCY_DISTANCE_M = 20.0
URGENCY_SHOT_ANGLE_DEG = 45.0


def defensive_urgency(holder: PlayerState, defended_goal, players: list[PlayerState], defender: PlayerState) -> bool:
    """Urgence défensive de `defender` face à `holder` (voir `URGENCY_DISTANCE_M`) : porteur à moins de 20 m de
    `defended_goal` avec un angle de tir, ou `defender` dernier rempart parmi les joueurs de champ de son équipe."""
    to_goal = defended_goal - holder.position
    distance = to_goal.length()
    if distance < URGENCY_DISTANCE_M and (
            distance < 1e-9 or math.degrees(math.atan2(abs(to_goal.y), abs(to_goal.x))) < URGENCY_SHOT_ANGLE_DEG):
        return True
    return not any(p.team == defender.team and p.name != defender.name and p.poste != "GK"
                   and p.position.distance_to(defended_goal) < distance for p in players)


def box_prudence(player: PlayerState) -> float:
    """Prudence de surface (tickets v2-realisme/11h et 21c1) : multiplicateur d'une faute que `player` commettrait dans
    la surface qu'il défend (faute = penalty), réglé par Decisions 99 -> 0,35, 55 -> 0,5, 11 -> 0,75. Une seule courbe
    pour le tacle et toutes les fautes hors tacle (règle R1) ; jamais nulle : des penalties restent possibles."""
    return _interpolate(effective_rating(player, "Decisions"), TACKLE_DISCERNMENT_NOTES, TACKLE_BOX_FACTOR_BY_DECISIONS)


def tackle_attempt_factor(tackler: PlayerState, holder: PlayerState, urgent: bool, in_own_box: bool = False) -> float:
    """Multiplicateur du taux de tentative de tacle (voir `TACKLE_ATTEMPT_ANGLE_FACTOR`) : selon l'angle d'approche et
    le discernement du tacleur, lu dans le contexte « choix défensif » (ticket v2-attributs-contextes/04a, Decisions
    seul avant) ; tacle plongé selon le même contexte (`TACKLE_DIVE_FACTOR_BY_CHOICE`) ; 1,0 en urgence ; porteur dans
    la surface du tacleur (`in_own_box`) : pas d'urgence, facteur multiplié par la prudence de surface (Decisions)."""
    if urgent and not in_own_box:
        return 1.0
    choice = contextual_rating(tackler, CHOIX_DEFENSIF)
    behind = _interpolate(choice, TACKLE_DISCERNMENT_NOTES, TACKLE_BEHIND_FACTOR_BY_DECISIONS)
    discernment = (1.0 - behind) / (1.0 - TACKLE_ATTEMPT_ANGLE_FACTOR[2])
    factors = tuple(1.0 - discernment * (1.0 - f) for f in TACKLE_ATTEMPT_ANGLE_FACTOR)
    factor = _interpolate(tackle_approach_angle_deg(tackler, holder), TACKLE_ANGLE_POINTS_DEG, factors)
    if tackle_closing_speed_mps(tackler, holder) > TACKLE_CLOSING_FREE_MPS:
        factor *= _interpolate(choice, TACKLE_DISCERNMENT_NOTES, TACKLE_DIVE_FACTOR_BY_CHOICE)
    if in_own_box:
        factor *= box_prudence(tackler)
    return factor


@dataclass(frozen=True)
class TackleResult:
    won: bool  # le tacleur gagne le ballon
    foul: bool  # faute commise (ticket v2-collectif/30) : le ballon reste à l'équipe du porteur
    clean: bool = True  # tacle gagné : le tacleur maîtrise le ballon ; sinon ballon contré, libre (ticket v2-realisme/11u)


# Angle d'approche et vitesse de rapprochement du tacle (ticket v2-realisme/11d, constantes validées par le propriétaire
# le 15/11/2026). Angle : entre le cap du corps du porteur (`facing`, 07a) et la direction d'où vient le tacleur ; 0° de
# face, 90° de côté, 180° par derrière, interpolé linéairement entre ces repères. Vitesse de rapprochement : composante
# de la vitesse relative du tacleur vers le porteur ; au-delà de 2 m/s, faute + 10 % par m/s (au plus x 1,5) et
# réussite - 3 % par m/s (au plus x 0,85 : lancé trop vite, il se fait éviter). Aucun attribut : Tackling, Strength et
# Aggression gardent leur seul rôle (règle R1). Chiffre réel : non trouvé (loi 12 IFAB : le tacle qui met en danger
# l'intégrité de l'adversaire, typiquement par derrière, est une faute grossière ; qualitatif seulement).
TACKLE_ANGLE_POINTS_DEG = (0.0, 90.0, 180.0)
TACKLE_ANGLE_SUCCESS = (1.0, 0.9, 0.6)
TACKLE_ANGLE_FOUL = (1.0, 1.3, 2.0)
TACKLE_CLOSING_FREE_MPS = 2.0
TACKLE_CLOSING_FOUL_PER_MPS = 0.10
TACKLE_CLOSING_FOUL_MAX = 1.5
TACKLE_CLOSING_SUCCESS_PER_MPS = 0.03
TACKLE_CLOSING_SUCCESS_MIN = 0.85
TACKLE_FOUL_MAX = 0.90  # plafond de la probabilité de faute d'un tacle, tous facteurs compris (sans source : dette D-53)

# Faute liée à l'issue du tacle (ticket v2-realisme/L152, DEC-206, valeurs validées par le propriétaire le 21/12/2026) :
# un tacle dont le tirage de réussite gagne (ballon joué d'abord) est sifflé moins souvent qu'un tacle raté (loi 12 de
# l'IFAB : toucher le ballon d'abord ne rend pas le tacle régulier ; Tscholl et al. 2007, Br J Sports Med 41 suppl. 1 :
# moins sanctionné, ampleur non chiffrée). Paramètre de loi : rapport des facteurs gagné / raté
# `TACKLE_FOUL_OUTCOME_RATIO` (1 : faute indépendante de l'issue, défaut du L146 ; 0 : jamais sur un tacle gagné, contraire
# à la loi 12). Facteurs fixes, pas une conservation tacle par tacle : un bon tacleur (Tackling, par sa réussite) fait
# moins de fautes à Aggression égale (DEC-046). Normalisation `TACKLE_FOUL_WEIGHTED_SUCCESS` : réussite moyenne des tacles
# pondérée par leur chance de faute brute, mesurée sur 100 matchs (PC, base du L152), pour que le total de fautes reste
# celui d'avant (hors plafond) ; à remesurer avec la base de faute (L80) ; remesurée au `format-court/1.03` (0,441 avant ; 96 matchs courts, GitHub).
TACKLE_FOUL_OUTCOME_RATIO = 1.0 / 3.0
TACKLE_FOUL_WEIGHTED_SUCCESS = 0.364
# L'angle, la vitesse et le glissé ne faisaient qu'augmenter la faute : x 1,65 en moyenne sur les tacles tentés (96 matchs,
# `format-court/1.03`), d'où 57 % de tacles sifflés. Leur facteur est divisé par cette moyenne : ils disent quel tacle est risqué, sans
# changer la moyenne. 30 % (`_FOUL_BASELINE`) : tacleur d'Aggression médiane, au risque moyen ; 37 % sur les tacles tentés (300 matchs), car
# les joueurs agressifs taclent plus souvent et fautent plus (D-180). Au tacle seulement : l'épaule et le duel aérien lisent `foul_probability`.
TACKLE_FOUL_APPROACH_MEAN = 1.65
TACKLE_FOUL_LOST_FACTOR = 1.0 / (1.0 - (1.0 - TACKLE_FOUL_OUTCOME_RATIO) * TACKLE_FOUL_WEIGHTED_SUCCESS)
TACKLE_FOUL_WON_FACTOR = TACKLE_FOUL_OUTCOME_RATIO * TACKLE_FOUL_LOST_FACTOR


def tackle_approach_angle_deg(tackler: PlayerState, holder: PlayerState) -> float:
    """Angle (0-180°) entre le cap du porteur et la direction d'où vient le tacleur. Positions confondues : de face."""
    toward_tackler = tackler.position - holder.position
    if toward_tackler.length() < 1e-9 or holder.facing.length() < 1e-9:
        return 0.0
    return _angle_deg(holder.facing, toward_tackler)


# Choix du tacleur (ticket v2-realisme/11p, option et constante validées par le propriétaire le 16/11/2026) : parmi les
# défenseurs à portée, seul le mieux placé tente (meilleur angle d'approche, 0° = de face) ; deux angles à moins de 10°
# l'un de l'autre : le plus proche du porteur l'emporte. Un seul tirage par pas : deux défenseurs ne taclent jamais
# ensemble. Chiffre réel : non trouvé (repère d'effet : 30 à 40 tacles par match, ticket 22).
TACKLER_ANGLE_TIE_DEG = 10.0


def best_placed_tackler(holder: PlayerState, players: list[PlayerState], radius_m: float,
                        angle_tie_deg: float = TACKLER_ANGLE_TIE_DEG) -> PlayerState | None:
    """Adversaire du porteur à moins de `radius_m` qui tente le tacle : le meilleur angle d'approche
    (`tackle_approach_angle_deg`) ; parmi ceux à moins de `angle_tie_deg` de ce meilleur angle, le plus proche (à
    distance égale, le premier de `players`). `angle_tie_deg` infini : le plus proche, règle d'avant le ticket 11p."""
    in_range = [p for p in players
                if p.team != holder.team and holder.position.distance_to(p.position) < radius_m]
    if not in_range:
        return None
    angles = {p.name: tackle_approach_angle_deg(p, holder) for p in in_range}
    best = min(angles.values())
    contenders = [p for p in in_range if angles[p.name] - best < angle_tie_deg]
    return min(contenders, key=lambda p: holder.position.distance_to(p.position))


def tackle_closing_speed_mps(tackler: PlayerState, holder: PlayerState) -> float:
    """Vitesse (m/s) à laquelle le tacleur se rapproche du porteur (négative s'il s'éloigne)."""
    toward_holder = holder.position - tackler.position
    if toward_holder.length() < 1e-9:
        return 0.0
    u = toward_holder.normalized()
    relative = tackler.velocity - holder.velocity
    return relative.x * u.x + relative.y * u.y


def _interpolate(x: float, xs: tuple[float, ...], ys: tuple[float, ...]) -> float:
    if x <= xs[0]:
        return ys[0]
    for (x0, y0), (x1, y1) in zip(zip(xs, ys), zip(xs[1:], ys[1:])):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return ys[-1]


def tackle_approach_factors(tackler: PlayerState, holder: PlayerState) -> tuple[float, float]:
    """(facteur de réussite, facteur de faute) du tacle selon l'angle d'approche et la vitesse de rapprochement
    (voir `TACKLE_ANGLE_POINTS_DEG`). Multiplient `tackle_success_probability` et `foul_probability`."""
    angle = tackle_approach_angle_deg(tackler, holder)
    excess = max(0.0, tackle_closing_speed_mps(tackler, holder) - TACKLE_CLOSING_FREE_MPS)
    success = (_interpolate(angle, TACKLE_ANGLE_POINTS_DEG, TACKLE_ANGLE_SUCCESS)
               * max(TACKLE_CLOSING_SUCCESS_MIN, 1.0 - TACKLE_CLOSING_SUCCESS_PER_MPS * excess))
    foul = (_interpolate(angle, TACKLE_ANGLE_POINTS_DEG, TACKLE_ANGLE_FOUL)
            * min(TACKLE_CLOSING_FOUL_MAX, 1.0 + TACKLE_CLOSING_FOUL_PER_MPS * excess))
    return success, foul


# Le tacle glissé (ticket v2-realisme/04j, lot L19 ; constantes proposées et validées par le propriétaire le 07/12/2026).
# Dernier recours sur un porteur qui s'échappe : au-delà de la portée du tacle debout (`match.TACKLE_RADIUS_M`, 1,5 m)
# et jusqu'à `SLIDE_RADIUS_M`, seulement si la distance augmente (vitesse de séparation positive). Fréquence : le taux du
# tacle debout (Aggression), avec les mêmes facteurs (angle, urgence, prudence de surface, plongé), multiplié par
# `SLIDE_ATTEMPT_FACTOR`. Réussite : celle du tacle debout (Tackling contre Strength, approche) multipliée par la
# distance, x 1,0 à 1,5 m, x 0,6 à 2,5 m (interpolé). Faute : celle du tacle debout x `SLIDE_FOUL_FACTOR`, plafonnée
# à `TACKLE_FOUL_MAX` ; gravité aux parts communes (`foul_severity`, pas de part propre : R1). Raté : au sol
# `SLIDE_DOWN_S` (`match`), sans tacle ni contact du ballon, il freine sur sa lancée sans nouvelle course. Gagné : il
# prend le ballon comme au tacle debout. Chiffres réels : environ 33 tacles par match en Premier League ; part des
# glissés non trouvée.
SLIDE_RADIUS_M = 2.5
SLIDE_ATTEMPT_FACTOR = 0.5
SLIDE_DISTANCE_POINTS = ((1.5, 1.0), (2.5, 0.6))
SLIDE_FOUL_FACTOR = 1.5
SLIDE_DOWN_S = 2.0


def separation_speed_mps(tackler: PlayerState, holder: PlayerState) -> float:
    """Vitesse à laquelle le porteur s'éloigne du défenseur (positive : la distance augmente)."""
    axis = holder.position - tackler.position
    if axis.length() < 1e-9:
        return 0.0
    u, relative = axis.normalized(), holder.velocity - tackler.velocity
    return relative.x * u.x + relative.y * u.y


def slide_candidates(holder: PlayerState, players: list[PlayerState], stand_radius_m: float) -> list[PlayerState]:
    """Adversaires qui peuvent tenter un glissé (voir `SLIDE_RADIUS_M`) : entre `stand_radius_m` et `SLIDE_RADIUS_M`
    du porteur, porteur qui s'échappe."""
    return [p for p in players if p.team != holder.team
            and stand_radius_m <= holder.position.distance_to(p.position) < SLIDE_RADIUS_M
            and separation_speed_mps(p, holder) > 0.0]


def _tackle_chances(tackler: PlayerState, holder: PlayerState, sliding: bool) -> tuple[float, float]:
    """(réussite, faute brute avant plafond et avant l'issue) d'un tacle tenté."""
    success_factor, foul_factor = tackle_approach_factors(tackler, holder)
    if sliding:
        success_factor *= _interpolate(holder.position.distance_to(tackler.position),
                                       tuple(p[0] for p in SLIDE_DISTANCE_POINTS),
                                       tuple(p[1] for p in SLIDE_DISTANCE_POINTS))
        foul_factor *= SLIDE_FOUL_FACTOR
    success = tackle_success_probability(tackler, holder) * success_factor
    return success, foul_probability(effective_rating(tackler, "Aggression")) * foul_factor / TACKLE_FOUL_APPROACH_MEAN


def tackle_probabilities(tackler: PlayerState, holder: PlayerState, sliding: bool = False) -> tuple[float, float]:
    """(réussite, faute) d'un tacle tenté : attributs (`tackle_success_probability`, `foul_probability`) modulés par
    l'approche (`tackle_approach_factors`, ticket 11d) ; faute plafonnée à `TACKLE_FOUL_MAX`, avant l'issue du tacle
    (la faute tirée dépend de l'issue : `tackle_foul_given_outcome`, ticket L152). `sliding` : tacle glissé (ticket 04j,
    voir `SLIDE_RADIUS_M`)."""
    success, raw_foul = _tackle_chances(tackler, holder, sliding)
    return success, min(TACKLE_FOUL_MAX, raw_foul)


def tackle_foul_given_outcome(raw_foul: float, won: bool) -> float:
    """Chance de faute d'un tacle selon l'issue de son tirage de réussite (ticket v2-realisme/L152, voir
    `TACKLE_FOUL_OUTCOME_RATIO`) : faute brute x facteur gagné ou raté, plafonnée une seule fois à `TACKLE_FOUL_MAX`."""
    return min(TACKLE_FOUL_MAX, raw_foul * (TACKLE_FOUL_WON_FACTOR if won else TACKLE_FOUL_LOST_FACTOR))


def resolve_tackle(tackler: PlayerState, holder: PlayerState, sliding: bool = False) -> TackleResult:
    """Résout un tacle déjà tenté (voir `should_attempt_tackle`) : jamais une issue garantie,
    même à écart d'attributs extrême (règle "jamais binaire" du guide, voir `duel_probability`). Une faute annule le
    gain du ballon. Réussite et faute dépendent aussi de l'angle d'approche et de la vitesse (ticket 11d). `sliding` :
    tacle glissé (ticket 04j). Tacle gagné : possession propre ou ballon contré (`clean_tackle_share`, ticket 11u), lu
    sur le même tirage que la réussite (gagné de loin : propre), sans tirage ajouté : même graine, même gagnant. Faute
    selon l'issue de ce tirage (`tackle_foul_given_outcome`, ticket v2-realisme/L152)."""
    success, raw_foul = _tackle_chances(tackler, holder, sliding)
    draw = DUEL.random()
    won = draw < success
    foul = DUEL.random() < tackle_foul_given_outcome(raw_foul, won)
    return TackleResult(won=won and not foul, foul=foul,
                        clean=draw < success * clean_tackle_share(success, sliding))


# Tacle gagné : possession propre ou ballon contré (ticket v2-realisme/11u, lot L22 ; valeurs proposées le 08/12/2026
# et validées par délégation du propriétaire). Part des tacles gagnés où le tacleur maîtrise le ballon : sa chance de
# réussite elle-même (`tackle_probabilities` : Tackling contre Strength, approche ; « net pour un écart large, contré pour
# un écart serré », 11w), sans nouvel effet d'attribut (R1) : Tackling 55 contre Strength 55, de face, 0,50 ; Tackling
# 90, 0,87 ; Tackling 11, 0,10 ; jamais 1 (plafond de la courbe de duel, 0,90). Tacle glissé : x `SLIDE_CLEAN_FACTOR`
# (au sol, il touche le ballon plus qu'il ne le garde). Contré : le ballon part selon la déviation au contact
# (`possession.deflect`, 05d) contre la jambe du tacleur, qui va à la vitesse du tacleur plus `TACKLE_LEG_SPEED_MPS` vers
# le ballon (jambe qui se tend) ; direction et vitesse viennent de l'angle d'approche (11d) et de la course du tacleur
# (glissé : plus vite). Chiffres réels : non trouvés (part des tacles réussis où l'équipe du tacleur garde le ballon ;
# vitesse du pied au tacle, ordre de grandeur).
SLIDE_CLEAN_FACTOR = 0.5
TACKLE_LEG_SPEED_MPS = 3.0
TACKLE_LEG_RADIUS_M = 0.5  # portée minimale de la jambe pour la géométrie du contact (ballon à ses pieds)


def clean_tackle_share(success: float, sliding: bool = False) -> float:
    """Part des tacles gagnés où le tacleur maîtrise le ballon, pour une chance de réussite `success` (voir plus haut)."""
    return success * (SLIDE_CLEAN_FACTOR if sliding else 1.0)


def tackle_deflection(tackler: PlayerState, ball_position: Vec2, ball_velocity: Vec2, rng) -> Vec2:
    """Vitesse du ballon contré par un tacle gagné (ticket 11u) : déviation au contact (05d) dans le repère de la jambe
    du tacleur, puis vitesse de la jambe ajoutée (choc contre un corps en mouvement)."""
    toward = ball_position - tackler.position
    reach = max(toward.length(), TACKLE_LEG_RADIUS_M)
    leg = tackler.velocity + (toward.normalized() * TACKLE_LEG_SPEED_MPS if toward.length() > 1e-9 else Vec2(0.0, 0.0))
    relative = ball_velocity - leg
    return leg + deflect(relative, ball_position, tackler.position, reach, rng)


# Duel d'épaule à la course (ticket v2-realisme/11c, constantes validées par le propriétaire le 15/11/2026) : deux
# adversaires au contact, côte à côte, courant vers le même ballon libre. Strength décide le gagnant (courbe partagée) ;
# le perdant est décalé de sa course puis subit le contact perdu du 12c (Balance : vitesse et délai), sans double
# comptage. Faute de charge possible, selon l'Aggression du gagnant. Fréquence réelle des duels d'épaule : non trouvée.
SHOULDER_MIN_SPEED_MPS = 3.0  # les deux courent
SHOULDER_CONTACT_MARGIN_M = 0.3  # distance au plus égale à la somme des rayons + cette marge
SHOULDER_MAX_HEADING_GAP_DEG = 45.0  # courses dans le même sens
SHOULDER_MIN_SIDE_ANGLE_DEG = 60.0  # contact par le côté : axe des deux joueurs à au moins 60° de la course
SHOULDER_BALL_MAX_M = 20.0  # ballon libre à moins de 20 m devant les deux
SHOULDER_BALL_MAX_ANGLE_DEG = 30.0  # « devant » : au plus 30° de la course de chacun
SHOULDER_COOLDOWN_S = 1.0  # au plus un duel par paire toutes les 1,0 s
SHOULDER_PUSH_M = 0.5  # décalage latéral du perdant, à l'opposé du gagnant
SHOULDER_PUSH_STEPS = 3  # réparti sur 3 pas (0,3 s au pas du produit), pas en un saut (réserve A2 de l'expert, propriétaire)
SHOULDER_FOUL_FACTOR = 0.15  # part de la probabilité de faute d'un tacle (même Aggression)


def _angle_deg(u, v) -> float:
    lu, lv = math.hypot(u.x, u.y), math.hypot(v.x, v.y)
    if lu < 1e-9 or lv < 1e-9:
        return 180.0
    cos = max(-1.0, min(1.0, (u.x * v.x + u.y * v.y) / (lu * lv)))
    return math.degrees(math.acos(cos))


def shoulder_contact(a: PlayerState, b: PlayerState, ball_position) -> bool:
    """Vrai si `a` et `b` (adversaires) sont au contact, côte à côte, et courent tous deux vers `ball_position`."""
    if a.team == b.team:
        return False
    if math.hypot(a.velocity.x, a.velocity.y) < SHOULDER_MIN_SPEED_MPS or \
            math.hypot(b.velocity.x, b.velocity.y) < SHOULDER_MIN_SPEED_MPS:
        return False
    axis = b.position - a.position
    if math.hypot(axis.x, axis.y) > a.radius_m + b.radius_m + SHOULDER_CONTACT_MARGIN_M:
        return False
    if _angle_deg(a.velocity, b.velocity) > SHOULDER_MAX_HEADING_GAP_DEG:
        return False
    run = a.velocity + b.velocity
    side = _angle_deg(axis, run)
    if min(side, 180.0 - side) < SHOULDER_MIN_SIDE_ANGLE_DEG:
        return False
    for p in (a, b):
        to_ball = ball_position - p.position
        if math.hypot(to_ball.x, to_ball.y) > SHOULDER_BALL_MAX_M or _angle_deg(to_ball, p.velocity) > SHOULDER_BALL_MAX_ANGLE_DEG:
            return False
    return True


def shoulder_win_probability(a: PlayerState, b: PlayerState) -> float:
    """Chance que `a` gagne le duel d'épaule face à `b` : Strength seule, courbe partagée (`duel_probability`)."""
    return duel_probability(effective_rating(a, "Strength"), effective_rating(b, "Strength"))


def shoulder_foul_probability(charger: PlayerState, in_own_box: bool = False) -> float:
    """Chance que la charge du gagnant soit une faute : `SHOULDER_FOUL_FACTOR` x celle d'un tacle (Aggression) ; dans
    la surface que défend le chargeur (`in_own_box`), multipliée par sa prudence de surface (ticket v2-realisme/21c1)."""
    probability = SHOULDER_FOUL_FACTOR * foul_probability(effective_rating(charger, "Aggression"))
    return probability * box_prudence(charger) if in_own_box else probability


@dataclass(frozen=True)
class ShoulderResult:
    winner: PlayerState
    loser: PlayerState
    foul: bool
    issue: str  # « plus fort », « plus faible » ou « égalité » : Strength du gagnant face au perdant (mesure du banc)


def resolve_shoulder_duel(a: PlayerState, b: PlayerState) -> ShoulderResult:
    """Tire le gagnant (flux DUEL) puis la faute de charge du gagnant ; la surface est jugée au lieu de la faute, la
    position du perdant (comme le coup de pied de réparation de `restart.foul_restart`, ticket v2-realisme/21c1)."""
    a_wins = DUEL.random() < shoulder_win_probability(a, b)
    winner, loser = (a, b) if a_wins else (b, a)
    gap = effective_rating(winner, "Strength") - effective_rating(loser, "Strength")
    issue = "plus fort" if gap > 0 else "plus faible" if gap < 0 else "égalité"
    in_own_box = in_penalty_area(loser.team, loser.position)  # surface que défend le chargeur
    return ShoulderResult(winner, loser, DUEL.random() < shoulder_foul_probability(winner, in_own_box), issue)


# Contournement (ticket v2-realisme/04g, lot L18 ; constantes proposées le 07/12/2026 et validées par délégation du
# propriétaire, « Considère que je valide toujours tes recommandations », 03/12/2026). Face à un adversaire de champ à
# moins de `TAKE_ON_RANGE_M`, devant lui (à au plus `TAKE_ON_FRONT_DEG` de son sens d'attaque), le porteur peut tenter
# de le passer d'un côté en accélérant : il vise un point `TAKE_ON_BEYOND_M` derrière le défenseur dans l'axe et
# `TAKE_ON_SIDE_M` sur le côté. Réussite : Dribbling contre Tackling sur la courbe de duel partagée, centrée sur
# `TAKE_ON_BASELINE` à notes égales, multipliée par la vitesse relative dans l'axe porteur -> défenseur : + 6 % par m/s
# au-dessus de 2 m/s, - 6 % en dessous (0,7 à 1,3) : porteur lancé sur un défenseur arrêté ou qui vient vers lui, plus ;
# défenseur qui recule à l'allure du porteur, moins. Aucun autre attribut (R1) : Pace et Acceleration agissent par la
# vitesse réelle, Strength par la collision au passage (11b), Agility par le retour du battu (12a, 12b, 07f). Réussi : le
# défenseur est déséquilibré `TAKE_ON_BEATEN_S` (ni tacle ni contact du ballon ; état généralisé au 04r) ; raté : ballon
# perdu selon le 04b. Repère réel : environ 18 dribbles tentés par équipe et par match en Premier League, réussite
# environ 37 % depuis 2022-23 (Opta, The Analyst), 51 à 56 % avant (définition changée).
TAKE_ON_RANGE_M = 2.0
TAKE_ON_FRONT_DEG = 60.0
TAKE_ON_BEYOND_M = 2.0
TAKE_ON_SIDE_M = 1.5
# Essai au lot L18b (réserve A1 de l'expert au L18a) : 0,30 au lieu de 0,45 (100 matchs) : réussite 73 -> 59 %, mais
# volume 8,3 -> 2,6 par équipe et par match : le porteur ne tente plus que les cas presque sûrs. La réussite haute vient
# du gain sous-évalué du geste (seul le point visé, 3,5 m devant, compte, pas l'espace derrière le défenseur : `04n`,
# lot L76) : 0,45 gardé, recalage au L76 et au L80.
TAKE_ON_BASELINE = 0.45
TAKE_ON_SPEED_REF_MPS = 2.0
TAKE_ON_SPEED_PER_MPS = 0.06
TAKE_ON_SPEED_BOUNDS = (0.7, 1.3)
TAKE_ON_BEATEN_S = 0.5
# Le défenseur face au dribble (ticket v2-realisme/04r, lot L18b ; constantes proposées le 07/12/2026 et validées par
# délégation du propriétaire, même citation). Sa vulnérabilité au moment du geste multiplie la chance de chaque geste
# (`take_on_vulnerability`, bornée 0,6 à 1,4), lue sur son état réel :
# - distance au porteur : trop près il se fait passer, à bonne distance il voit venir (0,5 m -> 1,15 ; 1,2 m -> 1,0 ;
#   2 m -> 0,9 ; interpolé), neutre à la distance d'arrêt médiane du presseur (1,2 m à Aggression 55 : 0,8 m à 99 ->
#   1,06, 1,6 m à 11 -> 0,95) ; premier essai centré sur 1,5 m (100 matchs) : réussite 64 -> 77 %, volume 6,1 -> 10,6
#   par équipe, presque tous les presseurs comptés « trop près » ; Aggression règle déjà cette distance, sans autre effet ;
# - appuis : sa vitesse latérale vers le côté du geste le couvre (- 6 % par m/s), vers l'autre côté il est pris à
#   contre-pied (+ 6 % par m/s), borné 0,8 à 1,2 ; son élan dans l'axe reste à la vitesse relative du 04g (pas de double
#   compte) ;
# - orientation du corps (07a) : face au porteur 1,0, de côté 1,1, dos tourné 1,25 (interpolé) ;
# - lecture du geste : contexte « lire le geste du porteur » (Anticipation 0,6, Decisions 0,4 ; Concentration quand elle
#   sera livrée), 11 -> 1,15, 55 -> 1,0, 99 -> 0,85, un seul contexte partagé par tous les gestes du duel (R1).
# Défenseur battu : un seul état « déséquilibré » (`ball_state.BallState.beaten`), direction et fin : pendant
# `TAKE_ON_BEATEN_S`, il garde sa course dans cette direction (son élan, ou le côté opposé au geste s'il était arrêté :
# il a mordu), sans nouvelle cible ; il ne peut ni tacler ni toucher le ballon ni être recontourné tant que le porteur
# n'a pas atteint son point visé (temps de passage, `match._take_on_passage_s`). La suite vient de la physique (freinage,
# virage, rotation selon Agility), pas d'un délai lu sur une note. Chiffres réels : non trouvés (ordres de grandeur).
TAKE_ON_DISTANCE_POINTS = ((0.5, 1.15), (1.2, 1.0), (2.0, 0.9))
TAKE_ON_LATERAL_PER_MPS = 0.06
TAKE_ON_LATERAL_BOUNDS = (0.8, 1.2)
TAKE_ON_FACING_POINTS = ((0.0, 1.0), (90.0, 1.1), (180.0, 1.25))
TAKE_ON_READING_POINTS = ((11.0, 1.15), (55.0, 1.0), (99.0, 0.85))
TAKE_ON_VULNERABILITY_BOUNDS = (0.6, 1.4)
TAKE_ON_MAX = 0.95  # plafond de la chance, celui des duels (`duel_probability`)
_MOVING_MPS = 1.0  # en deçà, son élan ne donne plus de direction : constante de calcul


def take_on_defender(holder: PlayerState, opponents: list[PlayerState],
                     beaten: frozenset[str] = frozenset()) -> PlayerState | None:
    """Adversaire de champ que le porteur peut contourner : le plus proche à moins de `TAKE_ON_RANGE_M`, devant lui
    (à au plus `TAKE_ON_FRONT_DEG` de son sens d'attaque), hors défenseurs déjà battus (`beaten`, ticket 04r) ; `None`
    sinon."""
    forward = Vec2(1.0 if holder.team == "home" else -1.0, 0.0)
    near = [o for o in opponents if o.team != holder.team and o.poste != "GK" and o.name not in beaten
            and holder.position.distance_to(o.position) < TAKE_ON_RANGE_M
            and _angle_deg(forward, o.position - holder.position) <= TAKE_ON_FRONT_DEG]
    return min(near, key=lambda o: holder.position.distance_to(o.position), default=None)


def _axis(holder: PlayerState, defender: PlayerState) -> Vec2:
    axis = defender.position - holder.position
    return axis.normalized() if axis.length() > 1e-9 else Vec2(1.0 if holder.team == "home" else -1.0, 0.0)


def take_on_point(holder: PlayerState, defender: PlayerState, side: int) -> Vec2:
    """Point visé du contournement du côté `side` (1 : à gauche de l'axe porteur -> défenseur, -1 : à droite)."""
    d = _axis(holder, defender)
    return defender.position + d * TAKE_ON_BEYOND_M + Vec2(-d.y, d.x) * (side * TAKE_ON_SIDE_M)


def take_on_side(holder: PlayerState, defender: PlayerState, point: Vec2) -> int:
    """Côté (1 ou -1) du point visé `point` par rapport à l'axe porteur -> défenseur."""
    d, to_point = _axis(holder, defender), point - holder.position
    return 1 if d.x * to_point.y - d.y * to_point.x >= 0.0 else -1


def _lerp(x: float, points: tuple[tuple[float, float], ...]) -> float:
    return _interpolate(x, tuple(p[0] for p in points), tuple(p[1] for p in points))


def take_on_vulnerability(holder: PlayerState, defender: PlayerState, side: int) -> float:
    """Vulnérabilité du défenseur au geste vers le côté `side` (ticket 04r, voir `TAKE_ON_DISTANCE_POINTS`) : distance,
    appuis latéraux, orientation du corps, lecture du geste ; produit borné."""
    d = _axis(holder, defender)
    n = Vec2(-d.y, d.x) * side
    distance = _lerp(holder.position.distance_to(defender.position), TAKE_ON_DISTANCE_POINTS)
    covering = defender.velocity.x * n.x + defender.velocity.y * n.y
    low, high = TAKE_ON_LATERAL_BOUNDS
    lateral = min(high, max(low, 1.0 - TAKE_ON_LATERAL_PER_MPS * covering))
    facing = _lerp(_angle_deg(defender.facing, holder.position - defender.position), TAKE_ON_FACING_POINTS)
    reading = _lerp(contextual_rating(defender, LIRE_LE_GESTE), TAKE_ON_READING_POINTS)
    low, high = TAKE_ON_VULNERABILITY_BOUNDS
    return min(high, max(low, distance * lateral * facing * reading))


def beaten_direction(holder: PlayerState, defender: PlayerState, side: int) -> Vec2:
    """Direction du déséquilibre du battu (ticket 04r) : son élan s'il court, sinon le côté opposé au geste (il a
    mordu)."""
    speed = defender.velocity.length()
    if speed >= _MOVING_MPS:
        return defender.velocity * (1.0 / speed)
    d = _axis(holder, defender)
    return Vec2(d.y, -d.x) * side


def take_on_axis_speed_mps(holder: PlayerState, defender: PlayerState) -> float:
    """Vitesse relative du porteur vers le défenseur, dans leur axe (négative si le défenseur s'éloigne plus vite)."""
    axis = defender.position - holder.position
    if axis.length() < 1e-9:
        return 0.0
    u = axis.normalized()
    relative = holder.velocity - defender.velocity
    return relative.x * u.x + relative.y * u.y


def take_on_probability(holder: PlayerState, defender: PlayerState, side: int) -> float:
    """Chance que le contournement vers le côté `side` réussisse (voir `TAKE_ON_RANGE_M`), vulnérabilité du défenseur
    comprise (ticket 04r) : même fonction à la décision et à la résolution."""
    base = duel_probability(effective_rating(holder, "Dribbling"), effective_rating(defender, "Tackling"),
                            baseline=TAKE_ON_BASELINE)
    low, high = TAKE_ON_SPEED_BOUNDS
    speed = min(high, max(low, 1.0 + TAKE_ON_SPEED_PER_MPS * (take_on_axis_speed_mps(holder, defender)
                                                               - TAKE_ON_SPEED_REF_MPS)))
    return min(TAKE_ON_MAX, base * speed * take_on_vulnerability(holder, defender, side))


def gesture_outcome(probability: float) -> tuple[bool, bool]:
    """Tirage du contournement ou du crochet (flux DUEL), un seul tirage `u` (ticket v2-realisme/L151, DEC-049) :
    (réussi, ballon maîtrisé par le défenseur visé). Réussi si u < `probability`. Raté : le défenseur visé a gagné le
    duel avec la chance q = 1 - `probability` ; comme au tacle gagné (ticket 11u), il maîtrise le ballon avec la part
    `clean_tackle_share(q)` = q de ses gains, sur le même tirage ((1 - u) < q x q), sinon le ballon est contré sur sa
    jambe. Aucun attribut lu ici : la marge du duel déjà joué décide."""
    draw = DUEL.random()
    if draw < probability:
        return True, False
    defender_win = 1.0 - probability
    return False, (1.0 - draw) < defender_win * clean_tackle_share(defender_win)


def take_on_succeeds(holder: PlayerState, defender: PlayerState, side: int) -> tuple[bool, bool]:
    """Tirage du contournement (flux DUEL) : (réussi, ballon maîtrisé par le défenseur s'il est raté), `gesture_outcome`."""
    return gesture_outcome(take_on_probability(holder, defender, side))


# Le crochet (ticket v2-realisme/04h, lot L19 ; constantes proposées et validées par le propriétaire le 07/12/2026, avec
# le facteur de rotation : « la même qualité physique (Agility) qui s'exprime d'abord en réaction, puis en
# récupération »). Face au même défenseur que le contournement (`take_on_defender`), le porteur coupe sa course de
# `HOOK_ANGLE_DEG` d'un côté de l'axe porteur -> défenseur (intérieur ou extérieur) vers un point à `HOOK_DISTANCE_M` :
# il ne passe pas le défenseur, il gagne l'espace de côté. Réussite : Dribbling contre Tackling sur la courbe de duel,
# centrée sur `HOOK_BASELINE` à notes égales (au-dessus du contournement : gain plus petit), multipliée par :
# - l'élan du défenseur vers le porteur : + 8 % par m/s au-dessus de 2 m/s, - 8 % en dessous, borné 0,8 à 1,3 (lancé,
#   il passe dans le vide ; s'il recule en temporisant, il suit) ;
# - son temps de rotation vers la nouvelle course (angle entre son cap et la direction du crochet, à la vitesse angulaire
#   d'Agility, 07f) : neutre à 0,25 s (90° à Agility 55), + 8 % par 0,1 s de plus, borné 0,85 à 1,2 ; Agility joue
#   ensuite dans son retour, par la physique (même qualité, en réaction puis en récupération : pas de double compte) ;
# - la vulnérabilité du 04r vers ce côté (distance, appuis, orientation, lecture du geste).
# Réussi : le défenseur est battu, même état que le contournement (04r) ; raté : ballon perdu selon le 04b. Chiffres
# réels : non trouvés (crochets non distingués des dribbles dans les données publiques).
HOOK_ANGLE_DEG = 90.0
HOOK_DISTANCE_M = 3.0
HOOK_BASELINE = 0.50
HOOK_MOMENTUM_REF_MPS = 2.0
HOOK_MOMENTUM_PER_MPS = 0.08
HOOK_MOMENTUM_BOUNDS = (0.8, 1.3)
HOOK_TURN_REF_S = 0.25
HOOK_TURN_PER_S = 0.8  # + 8 % par 0,1 s
HOOK_TURN_BOUNDS = (0.85, 1.2)


def hook_direction(holder: PlayerState, defender: PlayerState, side: int) -> Vec2:
    """Direction du crochet du côté `side` (1 : à gauche de l'axe porteur -> défenseur, -1 : à droite) : l'axe tourné de
    `HOOK_ANGLE_DEG`."""
    d, a = _axis(holder, defender), math.radians(HOOK_ANGLE_DEG) * side
    return Vec2(d.x * math.cos(a) - d.y * math.sin(a), d.x * math.sin(a) + d.y * math.cos(a))


def hook_point(holder: PlayerState, defender: PlayerState, side: int) -> Vec2:
    """Point visé du crochet du côté `side`."""
    return holder.position + hook_direction(holder, defender, side) * HOOK_DISTANCE_M


def hook_turn_s(holder: PlayerState, defender: PlayerState, side: int) -> float:
    """Temps qu'il faut au défenseur pour tourner son corps vers la nouvelle course du porteur (07a, 07f)."""
    angle = math.radians(_angle_deg(defender.facing, hook_direction(holder, defender, side)))
    return angle / turn_rate_rad_s(effective_rating(defender, "Agility"))


def hook_probability(holder: PlayerState, defender: PlayerState, side: int) -> float:
    """Chance que le crochet vers le côté `side` réussisse (voir `HOOK_ANGLE_DEG`) : même fonction à la décision et à la
    résolution."""
    base = duel_probability(effective_rating(holder, "Dribbling"), effective_rating(defender, "Tackling"),
                            baseline=HOOK_BASELINE)
    toward = holder.position - defender.position
    closing = 0.0 if toward.length() < 1e-9 else (defender.velocity.x * toward.x + defender.velocity.y * toward.y) \
        / toward.length()
    low, high = HOOK_MOMENTUM_BOUNDS
    momentum = min(high, max(low, 1.0 + HOOK_MOMENTUM_PER_MPS * (closing - HOOK_MOMENTUM_REF_MPS)))
    low, high = HOOK_TURN_BOUNDS
    turn = min(high, max(low, 1.0 + HOOK_TURN_PER_S * (hook_turn_s(holder, defender, side) - HOOK_TURN_REF_S)))
    return min(TAKE_ON_MAX, base * momentum * turn * take_on_vulnerability(holder, defender, side))


def hook_succeeds(holder: PlayerState, defender: PlayerState, side: int) -> tuple[bool, bool]:
    """Tirage du crochet (flux DUEL) : (réussi, ballon maîtrisé par le défenseur s'il est raté), `gesture_outcome`."""
    return gesture_outcome(hook_probability(holder, defender, side))
