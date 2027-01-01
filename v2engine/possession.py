"""Contrôle et passe (Phase 2, docs/PLAN_V2.md ; refonte ticket v2-socle/04) : chaque passe et chaque
contrôle ont une DIFFICULTÉ, calculée sur la situation réelle, sur la même échelle que les attributs ; la
réussite compare la note (Passing, First Touch) à cette difficulté -- quasi certaine sur une action facile
pour tout le monde, décidée par la note sur une action difficile (docs/REVUE_ATTRIBUTS_V2.md). Le DOSAGE
d'une passe réussie (vitesse d'arrivée, passe dans la course) dépend de Passing et rend le contrôle du
receveur plus ou moins difficile. Composure réduit la part de difficulté due à la pression, et elle seule."""

from __future__ import annotations

import math
import random
from collections.abc import Sequence

from v2engine.attributes import duel_probability, success_probability
from v2engine.condition import effective_rating
from v2engine import freinage, hauteur
from v2engine.contextes import REMISE_DE_LA_TETE, contextual_rating
from v2engine.flux import PASSE
from v2engine.reception import DE_FACE, DE_PROFIL, DOS_AU_JEU
from v2engine.geometry import Vec2, in_penalty_area
from v2engine.movement import PlayerState, time_to_reach_s
from v2engine.tete import S_REF, header_max_speed_mps, sensitivity

PRESSURE_RADIUS_M = 5.0  # gêne maximale au contact, nulle à 5 m (validé, ticket v2-cerveau-joueurs/01)
BALL_STOPPED_MPS = 0.5  # en dessous, une passe est considérée morte (ballon quasi arrêté)

# --- Constantes validées par le propriétaire (25/10/2026, ticket v2-socle/04) ---------------------------------
_BASE_DIFFICULTY = 10.0  # contrôle le plus facile
# Passe longue en l'air (ticket v2-collectif/15a) : au-delà de `LONG_PASS_M`, une passe peut partir en l'air (même seuil
# que les remises jouées long, `restart.LONG_RESTART_M`) ; sa précision suit la loi d'écart commune (lot v2-realisme/L38a,
# qui remplace la difficulté au mètre `LONG_BALL_DIFFICULTY_PER_M` du 15a).
LONG_PASS_M = 25.0
# Relance au pied du gardien (ticket v2-attributs-restants/03c1 ; chiffres réels non trouvés pour la relation note-distance,
# ordres de grandeur : dégagement et sortie de but d'un gardien de haut niveau, 50 à 65 m ; constantes proposées par Claude
# et validées par délégation du propriétaire le 23/11/2026). Kicking (exécution) remplace Passing dans la précision d'un
# long ballon du gardien en l'air (relance longue en jeu, sortie de but jouée long) et règle sa vitesse de frappe
# plafond : `MAX_PASS_MPS` à la référence `KICKING_REFERENCE_NOTE` (médiane des 50 gardiens notés de Ligue 1 de la base,
# de 35 à 80), + `KICK_SPEED_PER_POINT_MPS` par point, bornée à `KICK_SPEED_BOUNDS_MPS` : portée 72 m à 35, 77,5 m à 60,
# 82 m à 80, 86 m à 99 avec la loi de freinage de la base (52,9 à 65,4 m sous le frottement de la branche d'origine ; report
# fusion-sur-main/02b, vitesses inchangées). Un gardien sans note ou sans cette colonne vaut la référence.
KICKING_REFERENCE_NOTE = 60.0
KICK_SPEED_PER_POINT_MPS = 0.1
KICK_SPEED_BOUNDS_MPS = (26.5, 34.0)
# Relance à la main (ticket v2-attributs-restants/03c2 ; ordres de grandeur : lancer à la main d'un gardien de haut niveau,
# 30 à 40 m, relation note-distance non trouvée ; constantes proposées par Claude et validées par délégation du
# propriétaire le 23/11/2026). Ballon en main (`PlayerState.in_hands`), une passe au sol vers un coéquipier à portée de
# bras se joue à la main : Throwing (exécution) remplace Passing dans sa précision. Portée : `THROW_RANGE_M` à la
# référence `THROWING_REFERENCE_NOTE` (médiane des 50 gardiens notés de Ligue 1 de la base, de 25 à 80), +
# `THROW_RANGE_PER_POINT_M` par point, bornée à `THROW_RANGE_BOUNDS_M` (21 m à 25, 37,5 m à 80). Au-delà, il dégage au pied
# (long ballon en l'air, Kicking) ou pose le ballon et passe au pied (Passing). Le choix du receveur ne change pas (ADR
# 0002) : la valeur d'une passe lit la même précision que l'exécution.
THROWING_REFERENCE_NOTE = 55.0
THROW_RANGE_M = 30.0
THROW_RANGE_PER_POINT_M = 0.3
THROW_RANGE_BOUNDS_M = (20.0, 40.0)
_PRESSURE_DIFFICULTY = 15.0  # adversaire au contact du joueur, nulle à `PRESSURE_RADIUS_M`
_CONTROL_DIFFICULTY_PER_MPS = 1.0  # contrôle : +1 par m/s d'écart à la vitesse d'arrivée idéale
# Réussite = note contre difficulté (courbe partagée) : à égalité 50 %, 40 points d'avance ou plus ~97 %.
_SUCCESS = dict(baseline=0.5, amplitude=0.47, min_prob=0.05, max_prob=0.98)
IDEAL_ARRIVAL_MPS = 8.0  # dosage : vitesse du ballon en arrivant au receveur (6 avant le `format-court/03b`, nos passes roulaient 17 %
# trop lentement ; à 8, la vitesse moyenne suit celle de 7 500 vraies passes au sol de 10 à 35 m, à 0,4 m/s près ; trop vite de
# 1,6 m/s de 5 à 10 m)
MAX_PASS_MPS = 30.0
# Loi d'écart de la passe (lot v2-realisme/L38a, ticket 23a ; constantes proposées le 06/12/2026, retenues par délégation
# du propriétaire du 03/12/2026 ; chiffres réels non trouvés, calées sur le moteur : sonde de 49 541 passes de 38 matchs,
# `.scratch/v2-realisme/mesures/L38a-analyse-1.txt`). Fin du tout ou
# rien (passe précise, ou ratée de 25 à 50 % de sa longueur dans une direction au hasard, `_MISS_SHARE` du 18h, et erreur
# de vitesse uniforme `_DOSAGE_ERROR`) : le point visé idéal (lecture du jeu, `dosage_quality`) est tourné d'un angle
# gaussien d'écart-type `PASS_DIRECTION_SIGMA_DEG` et sa distance multipliée par 1 + un écart gaussien
# `PASS_LENGTH_SIGMA`, bornés à `PASS_ERROR_BOUND_SIGMAS` écarts-types ; la vitesse découle de la distance du point tiré.
# Écarts selon la note de l'exécution (`execution_note`, linéaires par 11 / 55 / 99), plus larges sous pression
# (`PASS_ERROR_PRESSURE_GAIN`, pression atténuée par Composure, comme le tir) et pour une talonnade
# (`BACKHEEL_ERROR_FACTOR`, équivalent des + 20 de difficulté d'avant) ; de première, divisés par `one_touch_precision`.
# Ni la distance (un angle fixe fait déjà croître l'écart latéral) ni le receveur marqué (il agit par la coupe physique,
# réserve A2) ne les élargissent ; la passe en l'air suit la même loi (à 50 m : 47 / 64 / 80 % de passes précises à
# Passing 40 / 55 / 70, contre 47 / 69 / 87 % validés au 15a, sans facteur propre). La passe est précise quand le ballon
# arrive dans la zone du receveur (`receiver_zone_m`) : sa portée (`RECEIVER_ZONE_REACH_M`, celle de
# `match.RECEIVER_REACH_M`) plus ce qu'il rattrape en venant au ballon, `RECEIVER_CATCH_MPS` par seconde de trajet (ajusté
# sur la sonde : part gardée 0,87 dans la zone, 0,82 hors zone). Niveau : précision moyenne des passes jouées gardée
# (0,90 au sol avec l'ancien modèle), d'où 0,75 fois les valeurs indicatives du 23a (8 / 4 / 2° et 0,17 / 0,10 / 0,03).
PASS_DIRECTION_SIGMA_DEG = ((11.0, 6.0), (55.0, 3.0), (99.0, 1.5))
PASS_LENGTH_SIGMA = ((11.0, 0.13), (55.0, 0.075), (99.0, 0.0225))
PASS_ERROR_PRESSURE_GAIN = 1.0
BACKHEEL_ERROR_FACTOR = 1.8
# Passe en profondeur dans la course d'un appel (lot v2-collectif/L40a ; facteur proposé par Claude et validé par le
# propriétaire le 08/12/2026, « les excellents passeurs font la différence sur le timing, la précision et le dosage » ;
# chiffre réel non trouvé) : geste plus difficile qu'une passe au pied d'un partenaire, écarts élargis de ce facteur.
# Première série : 4 points de réussite seulement entre les passeurs à moins de 50 et à plus de 70 de Passing.
THROUGH_ERROR_FACTOR = 1.5
# Ballon levé, centres exclus (lot v2-collectif/L40c ; validée par le propriétaire le 08/12/2026 ; chiffre réel non trouvé) :
# écarts de direction et de longueur d'une passe au sol, élargis d'autant. Codée au `format-court/03d`.
LOB_ERROR_FACTOR = 1.3
PASS_ERROR_BOUND_SIGMAS = 3.0
RECEIVER_ZONE_REACH_M = 1.0
RECEIVER_CATCH_MPS = 0.8
# Contrôle raté (ticket v2-collectif/25, validé le 29/10/2026 ; données réelles : non trouvé) : le ballon s'échappe
# dans sa direction, dévié de +/- 20° (contrôle facile) à +/- 60° (le plus difficile), à la moitié de sa vitesse, et
# le même joueur ne peut retenter qu'après `MISS_RETRY_S`.
MISS_DEVIATION_MIN_DEG = 20.0
MISS_DEVIATION_MAX_DEG = 60.0
MISS_SPEED_SHARE = 0.5
MISS_RETRY_S = 0.5
# difficulté du contrôle le plus dur : ballon à la vitesse max d'une passe, adversaire au contact, Composure 11
_HARDEST_CONTROL = _BASE_DIFFICULTY + _CONTROL_DIFFICULTY_PER_MPS * (MAX_PASS_MPS - IDEAL_ARRIVAL_MPS) + _PRESSURE_DIFFICULTY

# --- Coupe en vol dans la chance évaluée (ticket v2-realisme/18g, constantes validées le 12/11/2026) ---------------------
# La coupe d'une passe n'est pas tirée à part : elle se joue physiquement (adversaires qui touchent le ballon en vol,
# lecteurs d'`anticipation.pass_readers`). La chance ÉVALUÉE en tient compte avec une table mesurée sur le moteur (26
# matchs, 23 187 passes ; vérifiée sur 24 autres, pire écart 4,3 points par tranche) : chance qu'un adversaire touche le
# ballon le premier, selon sa distance à la trajectoire, près du passeur (avancée jusqu'à `_NEAR_PASSER_M`) ou sur le
# trajet. Données réelles : non trouvé (la table décrit le moteur ; à remesurer si le mouvement change, indicateur de
# calibration de `scripts/v2_indicators.py`). Remplace le terme de couloir (`_LANE_DIFFICULTY`, + 12 par adversaire),
# qui sous-comptait la coupe (évaluée 0,96, reçue 0,56 avec un adversaire dans le couloir). Remesurée au ticket 18j
# (portée du défenseur qui lit la passe, `match.READER_REACH_M`) : 50 matchs, ajustement sur 27 220 passes, contrôle sur
# 24 945 (écart prévu / non perdue + 0,1 point au total ; `.scratch/v2-realisme/mesures/18j-ajustement.txt`), validé par
# délégation du propriétaire le 12/11/2026.
_NEAR_PASSER_M = 3.0
# Près du passeur, cinq tranches au lieu de trois (ticket v2-realisme/47, constante validée par le propriétaire le
# 03/12/2026) : remesurée sur 100 matchs (120 706 passes au sol, part des adversaires premiers au contact par tranche,
# `.scratch/v2-realisme/mesures/47-avant-releve.txt`) ; la tranche unique de 1 à 6 m (0,02) sous-estimait l'adversaire
# à 1-1,5 m de la ligne (0,07 mesuré) et surestimait celui à 2 m et plus (0,004).
# Remesure du lot v2-realisme/L38b (07/12/2026, PC, constantes retenues par délégation du propriétaire du 03/12/2026) sur
# la loi d'écart continue du L38a : sonde de 100 matchs (129 349 passes au sol, `.scratch/v2-realisme/mesures/L38b-*`),
# ajustement par maximum de vraisemblance sur l'issue de la passe (la méthode du 18j, part des cas où l'adversaire de la
# tranche touche le premier, supposait les adversaires indépendants : chance évaluée trop basse avec trois adversaires ou
# plus, trop haute avec un seul ; avec elle, 4 tranches de chance sur 7 hors de l'intervalle de confiance, 0 ainsi).
# Remesure du `format-court/03b` (passes à la vitesse des vraies, donc bien moins coupées), même méthode que le L38b : 96 matchs, 37 766
# passes au sol, ajustement sur la moitié et contrôle sur l'autre (gardées 0,955, prévues 0,954 ; 0,936 avec l'ancienne table), puis sur tout
# (`.scratch/format-court/mesures/03b-coupes.log`).
_CUT_NEAR_PASSER = ((0.5, 0.44), (1.0, 0.19), (1.5, 0.045), (2.0, 0.014), (6.0, 0.004))  # (écart max en m, chance de coupe)
_CUT_ON_PATH = ((1.0, 0.30), (2.0, 0.16), (3.0, 0.091), (4.0, 0.043), (5.0, 0.016), (6.0, 0.008))
# Près du receveur (L38b) : adversaire au-delà du receveur (dans son dos, sur l'axe de la passe prolongé), à moins de 1 m
# ou de 2 m de lui ; compté nul jusque-là (le marquage, retiré de l'écart au L38a, agit par la coupe physique).
_CUT_NEAR_RECEIVER = ((1.0, 0.047), (2.0, 0.049))  # (distance max au receveur en m, chance de coupe)
# Ombre (L38b) : un seul adversaire touche le ballon le premier ; le k-ième (par chance de coupe décroissante, k = 0 pour
# le premier) pèse `CUT_SHADOW ** k` dans le produit des (1 - coupe). Essayé 1,0 / 0,9 / 0,8 / 0,7 : 0,8 ajuste le mieux.
CUT_SHADOW = 0.8
# passe précise : adversaires qui croisent la trajectoire sans y être au départ (0,05 au 18g, 0,01 du 18i au L38a ;
# 0,0085 ajustée au L38b, 0,014 au `format-court/03b`)
UNFORESEEN_CUT = 0.014
# passe imprécise (hors de la zone du receveur) non perdue, hors coupe de la table, selon la longueur de la passe
# (tickets 18h, 18i, 18j : 0,85 / 0,69 sur l'ancien modèle) ; L38b : 0,69 / 0,92 sur la loi continue (une passe courte
# ratée est plus souvent perdue : l'adversaire est près). Indexée sur l'écart hors zone attendu (écart-type en travers
# rapporté à la zone) : moins bon ajustement, la longueur est gardée ; selon l'écart tiré au-delà de la zone, la part
# non perdue baisse peu (0,85 sous 0,5 m, 0,77 au-delà de 4 m, de 10 à 25 m).
_MISS_NOT_LOST = ((10.0, 0.82), (math.inf, 0.97))  # (longueur max en m, part non perdue)
# Talonnade (ticket v2-realisme/07e, constantes recommandées et validées par délégation du propriétaire, 13/11/2026) :
# passe courte vers un coéquipier dans le dos, sans se retourner. Geste difficile : Technique remplace Passing dans la
# loi de précision (docs/CARTE_ATTRIBUTS_V2.md : Technique = gestes difficiles), son écart est élargi de
# `BACKHEEL_ERROR_FACTOR` (lot v2-realisme/L38a ; + 20 de difficulté auparavant). Portée : au plus `BACKHEEL_MAX_M` (StatsBomb, 80 matchs des cinq grands championnats 2015-16 :
# passes « Other », ni pied ni tête, borne haute des talonnades, longueur médiane 7,8 m, réussite 83 %).
BACKHEEL_MAX_M = 10.0
# Passe de première (ticket v2-collectif/31a, valeurs proposées et validées par le propriétaire le 13/11/2026) : sans
# contrôle, la chance que la passe parte juste est multipliée par une précision du geste selon Technique (0,85 à 11,
# 0,93 à 55, 0,98 à 99 ; chiffre réel non trouvé). La pression élargit déjà l'écart de toute passe
# (`pass_error_sigmas`) : rien de plus ici. La difficulté selon l'arrivée du ballon (fort, de côté, de dos) est au ticket 36a.
_ONE_TOUCH_PRECISION_POINTS: tuple[tuple[float, float], ...] = ((11.0, 0.85), (55.0, 0.93), (99.0, 0.98))


def pressure(player: PlayerState, opponents: Sequence[PlayerState]) -> float:
    """Gêne subie par `player` (0 à 1) : 1 au contact de l'adversaire le plus proche, 0 à `PRESSURE_RADIUS_M`."""
    if not opponents:
        return 0.0
    nearest = min(player.position.distance_to(o.position) for o in opponents)
    return max(0.0, 1.0 - nearest / PRESSURE_RADIUS_M)


def composure_factor(player: PlayerState) -> float:
    """Part de la difficulté due à la pression qui reste après Composure : 99 -> 0,5, 55 -> 0,75, 11 -> 1."""
    return 1.5 - success_probability(effective_rating(player, "Composure"), baseline=0.75, amplitude=0.25,
                                     min_prob=0.5, max_prob=1.0)


def dosage_quality(passer: PlayerState, cross: bool = False) -> float:
    """Qualité du dosage (0 à 1) selon Passing : 99 -> 1 (passe dans la course), 11 -> 0 (dans les pieds). Centre
    (`cross`, ticket v2-attributs-restants/01) : selon Crossing, à la place de Passing (même loi)."""
    note = effective_rating(passer, "Crossing") if cross else effective_rating(passer, "Passing")
    return success_probability(note, baseline=0.5, amplitude=0.5, min_prob=0.0, max_prob=1.0)


def _cut_chance(start: Vec2, end: Vec2, opponent: PlayerState) -> float:
    """Chance (table du 18g, remesurée au L38b) que `opponent` touche le premier une passe de `start` vers `end` : près du
    passeur, sur le trajet, ou au-delà du receveur, près de lui (L38b)."""
    # en flottants, sans `Vec2` intermédiaires (ticket acceleration-v2/01b : 570 000 appels par quart d'heure) : mêmes
    # opérations, dans le même ordre, que `end - start`, `path * (1 / length)`, `start + direction * along`
    sx, sy = start.x, start.y
    px, py = end.x - sx, end.y - sy
    length = math.hypot(px, py)
    if length < 1e-9:
        return 0.0
    inverse = 1.0 / length
    dx, dy = px * inverse, py * inverse
    ox, oy = opponent.position.x, opponent.position.y
    along = (ox - sx) * dx + (oy - sy) * dy
    if along >= length:  # au-delà du receveur : près de lui seulement (lot L38b)
        behind = math.hypot(ox - end.x, oy - end.y)
        return next((chance for limit, chance in _CUT_NEAR_RECEIVER if behind < limit), 0.0)
    if along <= 0.0:
        return 0.0
    gap = math.hypot(ox - (sx + dx * along), oy - (sy + dy * along))
    table = _CUT_NEAR_PASSER if along <= _NEAR_PASSER_M else _CUT_ON_PATH
    return next((chance for limit, chance in table if gap < limit), 0.0)


def one_touch_precision(passer: PlayerState) -> float:
    """Part de la précision gardée par une passe jouée de première, selon Technique (ticket v2-collectif/31a)."""
    note = min(max(effective_rating(passer, "Technique"), _ONE_TOUCH_PRECISION_POINTS[0][0]),
               _ONE_TOUCH_PRECISION_POINTS[-1][0])
    for (n0, v0), (n1, v1) in zip(_ONE_TOUCH_PRECISION_POINTS, _ONE_TOUCH_PRECISION_POINTS[1:]):
        if note <= n1:
            return v0 + (note - n0) / (n1 - n0) * (v1 - v0)
    return _ONE_TOUCH_PRECISION_POINTS[-1][1]


def kicking(keeper: PlayerState) -> float:
    """Note de Kicking du gardien (ticket v2-attributs-restants/03c1) ; la référence s'il n'a pas de notes ou pas cette
    colonne."""
    if not keeper.attributes or "Kicking" not in keeper.attributes:
        return KICKING_REFERENCE_NOTE
    return float(effective_rating(keeper, "Kicking"))


def keeper_kick(passer: PlayerState, lofted: bool) -> bool:
    """Vrai pour un long ballon du gardien au pied, en l'air (ticket 03c1) : Kicking règle sa précision et sa portée."""
    return lofted and passer.poste == "GK"


def throwing(keeper: PlayerState) -> float:
    """Note de Throwing du gardien (ticket 03c2) ; la référence s'il n'a pas de notes ou pas cette colonne."""
    if not keeper.attributes or "Throwing" not in keeper.attributes:
        return THROWING_REFERENCE_NOTE
    return float(effective_rating(keeper, "Throwing"))


def throw_range_m(note: float = THROWING_REFERENCE_NOTE) -> float:
    """Portée (m) d'une relance à la main du gardien de Throwing `note` (`THROW_RANGE_M` à la référence)."""
    reach = THROW_RANGE_M + THROW_RANGE_PER_POINT_M * (note - THROWING_REFERENCE_NOTE)
    return min(THROW_RANGE_BOUNDS_M[1], max(THROW_RANGE_BOUNDS_M[0], reach))


def keeper_throw(passer: PlayerState, receiver: PlayerState, lofted: bool) -> bool:
    """Vrai pour une relance à la main (ticket 03c2) : gardien ballon en main, passe au sol, receveur à portée de bras."""
    return passer.in_hands and not lofted and passer.poste == "GK" \
        and passer.position.distance_to(receiver.position) <= throw_range_m(throwing(passer))


def kick_speed_cap_mps(note: float = KICKING_REFERENCE_NOTE) -> float:
    """Vitesse de frappe plafond (m/s) d'un long ballon du gardien de Kicking `note` (`MAX_PASS_MPS` à la référence)."""
    speed = MAX_PASS_MPS + KICK_SPEED_PER_POINT_MPS * (note - KICKING_REFERENCE_NOTE)
    return min(KICK_SPEED_BOUNDS_MPS[1], max(KICK_SPEED_BOUNDS_MPS[0], speed))


def _speed_cap_mps(passer: PlayerState, lofted: bool) -> float:
    return kick_speed_cap_mps(kicking(passer)) if keeper_kick(passer, lofted) else MAX_PASS_MPS


def launch_speed_mps(distance_m: float) -> float:
    """Vitesse de départ d'une passe de champ de `distance_m` (`_launch_speed`, plafond `MAX_PASS_MPS`) ; dégagement de
    la tête (ticket v2-realisme/15c1)."""
    return _launch_speed(distance_m, MAX_PASS_MPS)


def execution_note(passer: PlayerState, receiver: PlayerState, backheel: bool = False, lofted: bool = False,
                   cross: bool = False) -> float:
    """Note qui règle la précision de CETTE passe : Technique pour une talonnade (ticket v2-realisme/07e), Kicking pour un
    long ballon du gardien en l'air (03c1), Throwing pour sa relance à la main (03c2), Crossing pour un centre
    (v2-attributs-restants/01), Passing sinon."""
    return effective_rating(passer, "Technique") if backheel else kicking(passer) if keeper_kick(passer, lofted) \
        else throwing(passer) if keeper_throw(passer, receiver, lofted) \
        else effective_rating(passer, "Crossing") if cross else effective_rating(passer, "Passing")


def header_pass_note(passer: PlayerState) -> float:
    """Note qui règle la précision d'une remise de la tête (ticket v2-realisme/L55a, DEC-229) : contexte « remise de la
    tête » (Heading 0,7, Passing 0,3)."""
    return contextual_rating(passer, REMISE_DE_LA_TETE)


def header_spread(passer: PlayerState, target: Vec2, ball_velocity: Vec2, cap_mps: float) -> float:
    """Facteur de l'écart de direction d'une remise de la tête vers `target` (ticket v2-realisme/L55b, DEC-230) :
    `tete.sensitivity` / `tete.S_REF`, sortie voulue vers `target` à la vitesse de la passe (`_launch_speed`, plafond du
    choc `cap_mps`), ballon reçu `ball_velocity`, élan du corps. Même fonction pour la décision et l'exécution."""
    offset = target - passer.position
    distance = offset.length()
    if distance < 1e-9:
        return 1.0
    out = offset * (_launch_speed(distance, cap_mps) / distance)
    return sensitivity(ball_velocity, out, passer.velocity) / S_REF


def header_clearance_reach(player: PlayerState, direction: Vec2, ball_velocity: Vec2, z0: float) -> tuple[float, float]:
    """Vitesse totale (m/s) et portée (m) au sol d'un dégagement de la tête vers `direction` (ticket v2-realisme/L57b,
    DEC-249) : toute la force du choc (`tete.header_max_speed_mps`), à l'angle de portée maximale déjà validé
    (`hauteur.MAX_LAUNCH_ANGLE_DEG`), depuis la hauteur du contact `z0` ; la distance en découle, traînée seule en vol.
    Même fonction pour la valeur (`decision.header_options`) et pour l'exécution (`header_clearance_launch`)."""
    speed = header_max_speed_mps(ball_velocity, direction, player)
    angle = math.radians(hauteur.MAX_LAUNCH_ANGLE_DEG)
    flight = hauteur.time_to_ground(z0, speed * math.sin(angle))
    return speed, freinage.distance_after(speed * math.cos(angle), flight, airborne=True)


def header_clearance_launch(player: PlayerState, direction: Vec2, ball_velocity: Vec2, z0: float,
                            opponents: Sequence[PlayerState]) -> tuple[Vec2, float]:
    """Vitesse horizontale et vitesse verticale d'un dégagement de la tête vers `direction` (ticket v2-realisme/L57b) :
    `header_clearance_reach`, plus l'écart d'exécution de la remise de la tête (`pass_error_sigmas`, `header`) lu sur
    Heading seul (décision du propriétaire du 23/12/2026 : « Heading seul (Recommandé) ») ; difficulté du geste comme
    `header_spread`, à la vitesse du choc. L'écart de longueur retire de la force, il n'en ajoute jamais au choc (portée
    comme V²). Tirages sur le flux `PASSE`, bornés comme ceux de la passe."""
    speed, _ = header_clearance_reach(player, direction, ball_velocity, z0)
    out = direction.normalized() * speed
    sigma_angle, sigma_length = pass_error_sigmas(
        player, player, opponents, header=True, header_note=effective_rating(player, "Heading"),
        header_spread=sensitivity(ball_velocity, out, player.velocity) / S_REF)
    turn, stretch = (min(PASS_ERROR_BOUND_SIGMAS * s, max(-PASS_ERROR_BOUND_SIGMAS * s, PASSE.gauss(0.0, s)))
                     for s in (sigma_angle, sigma_length))
    out = out * math.sqrt(min(1.0, max(0.0, 1.0 + stretch)))  # plancher : tirage extrême (ticket L56b)
    cos_a, sin_a = math.cos(turn), math.sin(turn)
    angle = math.radians(hauteur.MAX_LAUNCH_ANGLE_DEG)
    return (Vec2(out.x * cos_a - out.y * sin_a, out.x * sin_a + out.y * cos_a) * math.cos(angle),
            out.length() * math.sin(angle))


def pass_error_sigmas(passer: PlayerState, receiver: PlayerState, opponents: Sequence[PlayerState],
                      backheel: bool = False, one_touch: bool = False, lofted: bool = False,
                      cross: bool = False, through: bool = False, header: bool = False,
                      header_spread: float = 1.0, header_note: float | None = None) -> tuple[float, float]:
    """Écarts-types de la passe (lot v2-realisme/L38a) : direction (rad) et longueur (part de la distance). Note de
    l'exécution, pression sur le passeur (atténuée par Composure) et geste (talonnade, première) ; ni la distance ni le
    marquage du receveur. `header` : remise de la tête (ticket v2-realisme/L55a) : note du contexte « remise de la tête »
    (`header_pass_note`), sans la part de précision du jeu de première (Technique) : la précision de la tête n'est
    calculée qu'une fois ; état au contact (ticket L55b, DEC-230) : geste en déséquilibre, direction et longueur
    × (1 + `off_balance`), comme la frappe ; difficulté du geste, direction × `header_spread` (`header_spread`).
    `header_note` : dégagement de la tête, Heading seul à la place de cette note (ticket L57b, `header_clearance_launch`)."""
    note = header_note if header_note is not None else header_pass_note(passer) if header \
        else execution_note(passer, receiver, backheel, lofted, cross)
    factor = 1.0 + PASS_ERROR_PRESSURE_GAIN * pressure(passer, opponents) * composure_factor(passer)
    if backheel:
        factor *= BACKHEEL_ERROR_FACTOR
    if through:  # passe en profondeur dans la course (lot v2-collectif/L40a)
        factor *= THROUGH_ERROR_FACTOR
    if lofted and not cross:  # ballon levé (lot v2-collectif/L40c)
        factor *= LOB_ERROR_FACTOR
    if one_touch and not header:
        factor /= one_touch_precision(passer)
    spread = 1.0
    if header:  # remise de la tête : état au contact (L55b)
        factor *= 1.0 + passer.off_balance
        spread = header_spread
    return (math.radians(_linear(note, PASS_DIRECTION_SIGMA_DEG)) * factor * spread,
            _linear(note, PASS_LENGTH_SIGMA) * factor)


def pass_travel_s(distance_m: float, cap_mps: float = MAX_PASS_MPS, arrival_mps: float = IDEAL_ARRIVAL_MPS,
                  lofted: bool = False) -> float:
    """Durée (s) du trajet d'une passe de `distance_m` lancée pour arriver à `arrival_mps` (`IDEAL_ARRIVAL_MPS`, ou la
    vitesse du coureur pour une passe en profondeur dans sa course, lot v2-collectif/L40a) (`pass_aim`). `lofted` : passe en
    l'air, même vitesse de départ, freinée par l'air seul : 10 à 15 % plus courte (`format-court/03d`, D-121)."""
    speed = _launch_speed(distance_m, cap_mps, arrival_mps)
    if lofted:
        return freinage.travel_time_s(distance_m, speed, airborne=True)
    arrival = max(BALL_STOPPED_MPS, freinage.arrival_speed(speed, distance_m))  # moins si plafonnée (passe > ~66 m)
    return freinage.time_to_slow(speed, arrival)


def receiver_zone_m(distance_m: float, cap_mps: float = MAX_PASS_MPS, arrival_mps: float = IDEAL_ARRIVAL_MPS) -> float:
    """Demi-largeur (m) de la zone où le receveur prend une passe de `distance_m` : sa portée, plus ce qu'il rattrape en
    venant au ballon pendant le trajet."""
    return RECEIVER_ZONE_REACH_M + RECEIVER_CATCH_MPS * pass_travel_s(distance_m, cap_mps, arrival_mps)


def pass_accuracy_probability(passer: PlayerState, receiver: PlayerState, opponents: Sequence[PlayerState],
                              backheel: bool = False, one_touch: bool = False, lofted: bool = False,
                              cross: bool = False, arrival_mps: float = IDEAL_ARRIVAL_MPS, through: bool = False,
                              header_cap_mps: float | None = None, header_spread: float = 1.0) -> float:
    """Chance que la passe arrive dans la zone du receveur (`receiver_zone_m`), avec la loi d'écart que tire `pass_aim`
    (`pass_error_sigmas`, lot v2-realisme/L38a) : part d'un écart gaussien en travers et en longueur qui reste dans la
    zone, comme `shooting._inside`. `arrival_mps` : vitesse d'arrivée visée (passe en profondeur, lot L40a).
    `header_cap_mps` : remise de la tête (ticket v2-realisme/L55a), vitesse plafond du choc (`tete`) ;
    `header_spread` : difficulté du geste (L55b, `header_spread`)."""
    distance = max(1e-6, passer.position.distance_to(receiver.position))
    header = header_cap_mps is not None
    direction, length = pass_error_sigmas(passer, receiver, opponents, backheel, one_touch, lofted, cross, through,
                                          header, header_spread)
    cap = header_cap_mps if header else _speed_cap_mps(passer, lofted)
    zone = receiver_zone_m(distance, cap, arrival_mps) / distance
    root2 = math.sqrt(2.0)
    return math.erf(zone / (root2 * direction)) * math.erf(zone / (root2 * length))


def pass_success_probability(passer: PlayerState, receiver: PlayerState, opponents: Sequence[PlayerState],
                             backheel: bool = False, one_touch: bool = False, lofted: bool = False,
                             cross: bool = False, arrival_mps: float = IDEAL_ARRIVAL_MPS, through: bool = False,
                             header_cap_mps: float | None = None, header_spread: float = 1.0) -> float:
    """Chance que la passe ne soit pas perdue (tickets v2-realisme/18g et 18h) : aucun adversaire ne touche le ballon le
    premier, et le ballon ne sort pas (ni n'est sifflé) avec remise pour l'adversaire ; même risque que celui que la passe
    court en jeu. C'est le sens que lui donne la décision (`decision.option_value` :
    garder, sinon perdre le ballon), comme le risque de perte de la conduite (04a). Coupe par adversaire : table du 18g
    (remesurée au L38b), les adversaires après le premier atténués par `CUT_SHADOW` ;
    précise, `UNFORESEEN_CUT` en plus ; imprécise, `_MISS_NOT_LOST` selon la longueur. Le contrôle du receveur n'y entre
    pas : raté, le ballon reste libre près de lui, ce n'est pas une perte. `lofted` : centre, que personne ne touche en
    vol : ni coupe ni coupe imprévue, seule la précision compte ; la retombée disputée n'y entre pas
    (`decision.LONG_BALL_WON`). Les autres passes en l'air ont leur loi (`decision.AERIAL_WON`, `format-court/03d`). `header_cap_mps` : remise de la tête (ticket
    v2-realisme/L55a), jugée comme une passe au sol (coupes comprises) avec sa note et son plafond ; un plafond qui ne
    mène pas le ballon jusqu'au receveur (il meurt avant) la rend perdue."""
    length = passer.position.distance_to(receiver.position)
    if header_cap_mps is not None and header_cap_mps < freinage.launch_speed(length, BALL_STOPPED_MPS):
        return 0.0
    not_lost = next(share for limit, share in _MISS_NOT_LOST if length < limit)
    if lofted:  # centre compris (`cross`, Crossing ; ticket v2-attributs-restants/01)
        accurate = pass_accuracy_probability(passer, receiver, opponents, lofted=True, cross=cross)
        return accurate + (1.0 - accurate) * not_lost
    keep = 1.0
    cuts = [c for c in (_cut_chance(passer.position, receiver.position, o) for o in opponents) if c > 0.0]
    if cuts:
        cuts.sort(reverse=True)
        weight = 1.0
        for cut in cuts:  # ombre (lot L38b) : un seul adversaire touche le premier
            keep *= (1.0 - cut) ** weight
            weight *= CUT_SHADOW
    accurate = pass_accuracy_probability(passer, receiver, opponents, backheel, one_touch, arrival_mps=arrival_mps,
                                         through=through, header_cap_mps=header_cap_mps, header_spread=header_spread)
    return keep * (accurate * (1.0 - UNFORESEEN_CUT) + (1.0 - accurate) * not_lost)


def control_difficulty(player: PlayerState, ball_velocity: Vec2, opponents: Sequence[PlayerState]) -> float:
    difficulty = _BASE_DIFFICULTY + _CONTROL_DIFFICULTY_PER_MPS * abs(ball_velocity.length() - IDEAL_ARRIVAL_MPS)
    return difficulty + _PRESSURE_DIFFICULTY * pressure(player, opponents) * composure_factor(player)


def attempt_control(player: PlayerState, ball_velocity: Vec2 = Vec2(0.0, 0.0),
                    opponents: Sequence[PlayerState] = ()) -> bool:
    """Un joueur au contact du ballon tente de le contrôler : First Touch contre la difficulté du ballon reçu
    (vitesse par rapport au ballon idéal, pression). Jamais garanti (règle « jamais binaire » du guide)."""
    return PASSE.random() < control_probability(player, ball_velocity, opponents)


def control_probability(player: PlayerState, ball_velocity: Vec2 = Vec2(0.0, 0.0),
                        opponents: Sequence[PlayerState] = ()) -> float:
    """Chance que `attempt_control` réussisse (même loi) ; lue aussi par le choix du geste de la tête (15c1). Juste
    après un contact perdu, réduite de la pénalité du geste en déséquilibre (`PlayerState.off_balance`, ticket
    v2-attributs-contextes/06)."""
    difficulty = control_difficulty(player, ball_velocity, opponents)
    return duel_probability(effective_rating(player, "First Touch"), difficulty, **_SUCCESS) * (1.0 - player.off_balance)


def missed_control_velocity(player: PlayerState, ball_velocity: Vec2, opponents: Sequence[PlayerState] = ()) -> Vec2:
    """Vitesse du ballon après un contrôle raté : il continue dans sa direction, dévié d'un angle d'autant plus
    grand que le contrôle était difficile, à `MISS_SPEED_SHARE` de sa vitesse. Un ballon quasi arrêté que le
    joueur percute en courant part devant lui."""
    base = ball_velocity if ball_velocity.length() >= BALL_STOPPED_MPS else player.velocity
    if base.length() < 1e-9:
        base = Vec2(1.0, 0.0)  # ni ballon ni joueur en mouvement : direction fixe
    hardness = (control_difficulty(player, ball_velocity, opponents) - _BASE_DIFFICULTY) / (_HARDEST_CONTROL - _BASE_DIFFICULTY)
    limit = MISS_DEVIATION_MIN_DEG + (MISS_DEVIATION_MAX_DEG - MISS_DEVIATION_MIN_DEG) * min(1.0, max(0.0, hardness))
    angle = math.radians(PASSE.uniform(-limit, limit))
    speed = max(MISS_SPEED_SHARE * base.length(), 1.0)  # jamais collé au pied : au moins 1 m/s
    direction = base.normalized()
    cos_a, sin_a = math.cos(angle), math.sin(angle)
    return Vec2(direction.x * cos_a - direction.y * sin_a, direction.x * sin_a + direction.y * cos_a) * speed


def _launch_speed(distance_m: float, cap_mps: float = MAX_PASS_MPS, arrival_mps: float = IDEAL_ARRIVAL_MPS) -> float:
    """Vitesse de départ pour que le ballon, freiné, arrive à `arrival_mps` après `distance_m` (plafond `cap_mps`,
    long ballon du gardien selon Kicking, ticket v2-attributs-restants/03c1)."""
    return min(cap_mps, freinage.launch_speed(distance_m, arrival_mps))


def max_pass_reach_m(cap_mps: float = MAX_PASS_MPS) -> float:
    """Distance la plus longue qu'une passe frappée au plafond (`MAX_PASS_MPS`, ou `cap_mps`) parcourt avant d'être morte
    (`BALL_STOPPED_MPS`) : environ 77,5 m (`freinage`, ticket v2-realisme/14a2a)."""
    return freinage.distance_to_slow(cap_mps, BALL_STOPPED_MPS)


def keeper_kick_reach_m(keeper: PlayerState) -> float:
    """Portée (m) d'un long ballon du gardien `keeper` selon son Kicking (ticket 03c1) : 77,5 m à la référence (loi de
    freinage de la base ; 58 m sous le frottement de la branche d'origine)."""
    return max_pass_reach_m(kick_speed_cap_mps(kicking(keeper)))


def pass_aim(passer: PlayerState, target: PlayerState, opponents: Sequence[PlayerState] = (),
             backheel: bool = False, one_touch: bool = False, lofted: bool = False, cross: bool = False,
             arrival_mps: float = IDEAL_ARRIVAL_MPS, through: bool = False,
             header_cap_mps: float | None = None, header_spread: float = 1.0) -> Vec2:
    """Point visé par une passe de `passer` vers `target` : là où le receveur VA être, d'autant plus précisément que le
    dosage est bon (lecture du jeu), puis l'écart d'exécution (lot v2-realisme/L38a) : angle et longueur gaussiens
    (`pass_error_sigmas`), bornés à `PASS_ERROR_BOUND_SIGMAS`, tirés sur le flux `PASSE`. `header_cap_mps` : remise de
    la tête (ticket v2-realisme/L55a), plafond du choc et note de la tête ; `header_spread` : difficulté du geste (L55b)."""
    distance = passer.position.distance_to(target.position)
    header = header_cap_mps is not None
    travel_s = pass_travel_s(distance, header_cap_mps if header else _speed_cap_mps(passer, lofted), arrival_mps, lofted)
    ideal = target.position + target.velocity * (travel_s * dosage_quality(passer, cross))  # dans la course, selon le dosage
    direction, length = pass_error_sigmas(passer, target, opponents, backheel, one_touch, lofted, cross, through,
                                          header, header_spread)
    bound = PASS_ERROR_BOUND_SIGMAS
    angle = min(bound * direction, max(-bound * direction, PASSE.gauss(0.0, direction)))
    stretch = 1.0 + min(bound * length, max(-bound * length, PASSE.gauss(0.0, length)))
    offset = ideal - passer.position
    cos_a, sin_a = math.cos(angle), math.sin(angle)
    return passer.position + Vec2(offset.x * cos_a - offset.y * sin_a, offset.x * sin_a + offset.y * cos_a) * stretch


def pass_velocity(passer: PlayerState, target: PlayerState, opponents: Sequence[PlayerState] = (),
                  backheel: bool = False, one_touch: bool = False, lofted: bool = False) -> Vec2:
    """Vitesse du ballon au départ d'une passe vers `pass_aim` : de quoi y arriver à ~8 m/s (plafond 30 m/s)."""
    return pass_launch(passer, target, opponents, backheel, one_touch, lofted)[0]


def pass_launch(passer: PlayerState, target: PlayerState, opponents: Sequence[PlayerState] = (),
                backheel: bool = False, one_touch: bool = False, lofted: bool = False,
                cross: bool = False, arrival_mps: float = IDEAL_ARRIVAL_MPS,
                through: bool = False, header_cap_mps: float | None = None,
                header_spread: float = 1.0) -> tuple[Vec2, Vec2]:
    """`pass_velocity` et le point visé (`pass_aim`) : une passe en l'air retombe sur ce point (ticket
    v2-hauteur-ballon/02a1). `cross` : centre (ticket v2-attributs-restants/01), passe en l'air dont Crossing règle la
    précision et le dosage. La vitesse découle de la distance du point tiré (lot v2-realisme/L38a). `arrival_mps` :
    vitesse d'arrivée visée, celle du coureur pour une passe en profondeur dans sa course (lot v2-collectif/L40a).
    `header_cap_mps` : remise de la tête (ticket v2-realisme/L55a), vitesse plafonnée par le choc (`tete`) ;
    `header_spread` : difficulté du geste (L55b)."""
    aim = pass_aim(passer, target, opponents, backheel, one_touch, lofted or cross, cross, arrival_mps, through,
                   header_cap_mps, header_spread)
    # long ballon du gardien : plafond selon Kicking (ticket 03c1) ; remise de la tête : plafond du choc (L55a)
    cap = header_cap_mps if header_cap_mps is not None else _speed_cap_mps(passer, lofted)
    speed = _launch_speed(passer.position.distance_to(aim), cap, arrival_mps)
    return (aim - passer.position).normalized() * speed, aim


# --- Rythme : temps entre la réception et la première décision (ticket v2-socle/06, validé le 25/10/2026) -----
# Réel : 2,49 s en moyenne par possession de joueur, 4,61 s pour un gardien (arXiv 2308.05460). Jusqu'au ticket
# v2-collectif/31b, First Touch réglait ce temps directement (99 -> 1,7 s, 55 -> 2,3 s, 11 -> 2,9 s, niveau
# calé sur 20 matchs le 25/10/2026, fourchette validée 1,7-2,5 s pour 55) ; la pression le réduit jusqu'à moitié
# au contact ; un gardien sans pression ne joue jamais avant 3,5 s.
# Contrôle orienté (ticket v2-collectif/31b, valeurs proposées et validées par le propriétaire le 13/11/2026) : First
# Touch ne règle plus directement ce temps mais la chance d'orienter son contrôle (25 % à 11, 50 % à 55, 75 % à 99,
# linéaire) ; orienté, le temps de base est x 0,6 (le premier contact place le ballon et le corps vers le jeu), sinon
# x 1,4. Moyenne attendue : 2,76 s à 11, 2,3 s à 55, 1,84 s à 99, proche des repères d'avant (2,9 / 2,3 / 1,7 s) : le rythme
# calé reste le même, le temps devient bimodal. Chiffres réels (part des contrôles orientés, durée selon l'orientation) :
# non trouvés. Technique et vitesse du ballon : ticket 31c ; orientation du corps à la réception : `v2-realisme/07d`.
# Ramené de 2,3 à 1,7 s (ticket v2-realisme/L206, DEC-353) : le repère de 2,49 s ci-dessus est la durée d'une possession
# entière, pas du contrôle. Calé sur la durée de possession après une passe : 1,62 s dans 20 vrais matchs (SkillCorner),
# 2,03 s chez nous à 2,3 s, 1,63 s à l'essai (x 0,75). Le contrôle seul n'est pas observable au réel. Toutes les durées
# citées plus haut pour 2,3 s se lisent x 0,74 ; la forme (First Touch, orientation, pression) ne change pas.
RECEPTION_CALM_S = 1.7
RECEPTION_MIN_SHARE = 0.5  # part de ce temps qu'il lui faut toujours, même pressé (v2-socle/06 ; nommée au `format-court/1.04`)
ORIENTED_FACTOR = 0.6
UNORIENTED_FACTOR = 1.4
_ORIENTED_POINTS: tuple[tuple[float, float], ...] = ((11.0, 0.25), (55.0, 0.50), (99.0, 0.75))
# Ballon dur à orienter (ticket v2-collectif/31c, loi proposée et validée par le propriétaire le 13/11/2026) : la chance
# d'orienter baisse avec la dureté du ballon reçu, (vitesse - 8) / (30 - 8) bornée à [0, 1] (`IDEAL_ARRIVAL_MPS`,
# `MAX_PASS_MPS`) ; Technique (geste difficile, contrôle en pleine course) en compense une part : 0,2 à 11, 0,5 à 55,
# 0,8 à 99 (linéaire, non trouvée). Ballon à 8 m/s ou moins (`IDEAL_ARRIVAL_MPS`) : rien ne change. Cumul First Touch x Technique (A17).
_HARD_BALL_TECHNIQUE_POINTS: tuple[tuple[float, float], ...] = ((11.0, 0.2), (55.0, 0.5), (99.0, 0.8))
# Orientation du corps au contact (ticket v2-realisme/07d, facteurs proposés et validés par le propriétaire le
# 13/11/2026) : un contrôle NON orienté dure plus ou moins selon le type de réception (07c) ; de profil, corps ouvert,
# x 0,85 ; de face (corps vers le but adverse, ballon souvent reçu de dos), x 0,95 ; dos au jeu, x 1,35. Facteur moyen
# pondéré 1,01 sur la répartition mesurée (60 % de face, 19 % de profil, 21 % dos au jeu, 4 matchs) : rythme gardé.
# Un contrôle orienté (31b) est le geste qui se retourne : il n'en dépend pas (pas de double comptage). Ballon reçu dans
# le dos d'un joueur non lancé (contrôle à l'aveugle, `reception.blind_reception`) : compté dos au jeu, sans renormaliser
# (option validée le 13/11/2026 : moyenne attendue d'environ 1,11). Chiffres réels : non trouvés.
RECEPTION_KIND_FACTORS: dict[str, float] = {DE_PROFIL: 0.85, DE_FACE: 0.95, DOS_AU_JEU: 1.35}
_KEEPER_MIN_RECEPTION_S = 3.5
# Pendant ce temps, il avance à 40 % de sa vitesse max (~3 m/s pour un joueur moyen) : réel ~2,9 m/s à la
# réception, Ligue 1 (UCLan, eprint 12267) ; validé le 25/10/2026.
RECEPTION_SPEED_FACTOR = 0.4


def _linear(note: float, points: tuple[tuple[float, float], ...]) -> float:
    note = min(max(note, points[0][0]), points[-1][0])
    for (n0, v0), (n1, v1) in zip(points, points[1:]):
        if note <= n1:
            return v0 + (note - n0) / (n1 - n0) * (v1 - v0)
    return points[-1][1]


def hard_ball_share(ball_velocity: Vec2) -> float:
    """Dureté du ballon reçu (ticket v2-collectif/31c) : 0 jusqu'à `IDEAL_ARRIVAL_MPS`, 1 à `MAX_PASS_MPS`."""
    return min(1.0, max(0.0, (ball_velocity.length() - IDEAL_ARRIVAL_MPS) / (MAX_PASS_MPS - IDEAL_ARRIVAL_MPS)))


def hard_ball_technique_share(player: PlayerState) -> float:
    """Part de la gêne d'un ballon dur que Technique compense (ticket v2-collectif/31c)."""
    return _linear(effective_rating(player, "Technique"), _HARD_BALL_TECHNIQUE_POINTS)


def oriented_control_probability(player: PlayerState, ball_velocity: Vec2 = Vec2(0.0, 0.0)) -> float:
    """Chance que son contrôle soit orienté (ticket v2-collectif/31b) : First Touch, moins la gêne d'un ballon dur que
    Technique ne compense pas (ticket 31c)."""
    base = _linear(effective_rating(player, "First Touch"), _ORIENTED_POINTS)
    return base * (1.0 - hard_ball_share(ball_velocity) * (1.0 - hard_ball_technique_share(player)))


def orients_control(player: PlayerState, ball_velocity: Vec2 = Vec2(0.0, 0.0)) -> bool:
    """Tirage (flux passe, contrôle) : son contrôle est-il orienté (tickets v2-collectif/31b et 31c) ?"""
    return PASSE.random() < oriented_control_probability(player, ball_velocity)


def reception_delay_s(player: PlayerState, opponents: Sequence[PlayerState] = (), oriented: bool | None = None,
                      kind: str | None = None) -> float:
    """Temps entre la prise du ballon et la première décision (v2-socle/06) : orienté ou non (ticket v2-collectif/31b) ;
    `None` (ballon gagné au tacle, remise en jeu, gardien...) : sa moyenne attendue, sans tirage. Non orienté, selon le
    type de réception au contact `kind` (ticket v2-realisme/07d). Joueur de champ (`format-court/1.04`) : il joue avant que l'adversaire
    n'arrive sur lui. Son temps va de la moitié à la totalité de ce que son contrôle demande ; entre les deux, c'est le temps d'arrivée du
    premier des `opponents`, tels qu'il les perçoit. Mauvais contrôle, ou adversaire pas vu : il est encore occupé quand on lui tombe
    dessus. Gardien : la pression réduit son temps jusqu'à moitié au contact ; un
    gardien sans pression ne joue jamais avant 3,5 s, ballon en main ou dans sa surface : hors de sa surface, ballon au
    pied, il décide comme un joueur de champ (lot v2-realisme/L94, validé par le propriétaire le 08/12/2026)."""
    if oriented is None:
        share = oriented_control_probability(player)
        factor = share * ORIENTED_FACTOR + (1.0 - share) * UNORIENTED_FACTOR
    elif oriented:
        factor = ORIENTED_FACTOR
    else:
        factor = UNORIENTED_FACTOR * (RECEPTION_KIND_FACTORS[kind] if kind is not None else 1.0)
    calm = RECEPTION_CALM_S * factor
    own_box = in_penalty_area("away" if player.team == "home" else "home", player.position)
    if player.poste == "GK" and (player.in_hands or own_box):
        calm = max(calm, _KEEPER_MIN_RECEPTION_S)
    if player.poste == "GK":
        return calm * (1.0 - (1.0 - RECEPTION_MIN_SHARE) * pressure(player, opponents))
    arrival = min((time_to_reach_s(o, player.position) for o in opponents), default=math.inf)
    return max(RECEPTION_MIN_SHARE * calm, min(calm, arrival))


# Déviation au contact d'un corps (ticket v2-realisme/05d, proposé le 09/11/2026, validé par délégation du propriétaire).
# Le corps (ou la jambe tendue) est un cylindre vertical de rayon `radius_m` : le ballon le touche au point où il entre
# dans ce rayon ; la normale en ce point dépend du décalage latéral du ballon par rapport au centre. La composante
# normale de la vitesse est renvoyée avec le coefficient de restitution `DEFLECTION_RESTITUTION`, la composante
# tangentielle est gardée (ballon effleuré : presque pas dévié) ; puis un écart tiré dans ±`DEFLECTION_NOISE_DEG`
# (surface du corps irrégulière, rotation du ballon absente avant le 14c). Restitution ballon contre corps humain : non
# trouvée (ordre de grandeur 0,3 à 0,5, corps mou et jambe qui amortit) ; écart : ordre de grandeur.
DEFLECTION_RESTITUTION = 0.4
DEFLECTION_NOISE_DEG = 15.0


def deflect(velocity: Vec2, ball_at: Vec2, body_at: Vec2, radius_m: float, rng: random.Random) -> Vec2:
    """Vitesse du ballon après le contact d'un corps centré en `body_at` (portée `radius_m`), le ballon allant à
    `velocity` et passant en `ball_at` au plus près du corps. Contact dans l'axe : renvoyé vers d'où il vient, à
    `DEFLECTION_RESTITUTION` de sa vitesse ; contact excentré : dévié du côté de l'impact, d'autant moins qu'il est
    effleuré. `rng` : flux du geste qui dévie (tir, passe...)."""
    speed = velocity.length()
    if speed < 1e-9:
        return velocity
    d = velocity * (1.0 / speed)
    offset = ball_at - body_at
    side = offset - d * (offset.x * d.x + offset.y * d.y)  # décalage latéral du ballon, perpendiculaire à sa course
    u = min(1.0, side.length() / radius_m) if radius_m > 1e-9 else 0.0
    perp = side.normalized() if side.length() > 1e-9 else Vec2(0.0, 0.0)
    normal = perp * u - d * math.sqrt(max(0.0, 1.0 - u * u))  # du centre du corps vers le point d'impact
    along = velocity.x * normal.x + velocity.y * normal.y  # négatif : le ballon rentre dans le corps
    out = velocity - normal * ((1.0 + DEFLECTION_RESTITUTION) * along) if along < 0.0 else velocity
    turn = math.radians(rng.uniform(-DEFLECTION_NOISE_DEG, DEFLECTION_NOISE_DEG))
    c, s = math.cos(turn), math.sin(turn)
    return Vec2(out.x * c - out.y * s, out.x * s + out.y * c)
