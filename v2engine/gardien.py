"""Gardien (ticket v2-realisme/03a) : sous-système propre. Le gardien ne passe plus par la règle générale du cerveau (qui en
faisait un presseur à moins de 15 m d'un porteur adverse et un soutien à moins de 15 m du sien) : son rôle est `GARDIEN`
et ses états sont tracés dans la raison de son intention.

États : `placement` (il se tient sur la bissectrice de l'angle ballon-poteaux, ticket 03b), `sortie` (ballon libre à
sa portée : il va le chercher, comme avant), `intervention` (passe pour lui, ou passe qu'il a lue), `relance` (il a le
ballon). Attributs lus ici : Rushing Out (tendance, ticket v2-attributs-restants/03b3a), qui règle la hauteur quand le
ballon est loin et les sorties sur ballon libre, et Eccentricity (tendance, ticket 03b3b), qui lui fait tenter parfois
une sortie qu'il ne devrait pas disputer ; les notes de l'arrêt sont lues dans `shooting`."""

from __future__ import annotations

import math
from dataclasses import dataclass, replace

from ligue1sim.pitch_geometry import GOAL_WIDTH_M

from v2engine import conduite
from v2engine.anticipation import ball_track, first_touch, reaction_delay_s, receiving_point
from v2engine.attributes import duel_probability
from v2engine.ball_state import BallState
from v2engine.condition import effective_rating
from v2engine.flux import CAPRICE
from v2engine.flux import PLACEMENT as FLUX_PLACEMENT
from v2engine.geometry import PENALTY_AREA_DEPTH_M, PENALTY_AREA_WIDTH_M, PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2
from v2engine.movement import PlayerState, decel_max_mps2, max_speed_mps, reachable_speed_mps, step, time_to_reach_s
from v2engine.portee import CONTROL_RADIUS_M
from v2engine.shooting import KEEPER_DIVE_REACH_M, ONE_ON_ONE_RANGE_M, keeper_profile, keeper_reach_m, one_on_one

# Placement sur la bissectrice (ticket v2-realisme/03b ; chiffres réels non trouvés, ordres de grandeur, constantes
# proposées par Claude et validées par délégation du propriétaire le 06/11/2026) : le gardien se tient sur la bissectrice
# de l'angle ballon-poteaux, à une distance de sa ligne qui croît avec la distance du ballon à son but : `DEPTH_M[0]`
# quand le ballon est à `BALL_DISTANCE_M[0]` ou moins, `DEPTH_M[1]` à `BALL_DISTANCE_M[1]` ou plus (de la distance de tir
# aux abords de la surface : près de sa ligne ; loin : avancé), toujours dans sa surface. Écart toléré à la bissectrice au
# moment des tirs, seuil de contrôle du banc : `BISECTOR_TOLERANCE_M`.
DEPTH_M = (1.5, 8.0)
BALL_DISTANCE_M = (12.0, 40.0)
BISECTOR_TOLERANCE_M = 2.0

# Hauteur selon la ligne défensive (ticket v2-realisme/03c ; chiffres réels non trouvés, ordres de grandeur, constantes
# proposées par Claude et validées par délégation du propriétaire le 07/11/2026) : quand le ballon est loin, le gardien
# couvre l'espace derrière la ligne. Profondeur visée = `LINE_RATIO` x hauteur de la ligne (depuis son but), plafonnée à
# `DEPTH_LINE_MAX_M` (dans la surface, 16,5 m) ; elle ne compte que si elle dépasse la profondeur de 03b, et d'autant
# plus que le ballon est loin (même pente de 12 m à 40 m). Aucun retard : il lit la ligne du bloc à l'instant même.
LINE_RATIO = 0.4
DEPTH_LINE_MAX_M = 16.0

# Sortie sur un ballon libre (ticket v2-realisme/03d ; chiffres réels non trouvés, ordres de grandeur, constantes
# proposées par Claude et validées par délégation du propriétaire le 07/11/2026) : le gardien sort s'il touche le ballon
# libre, sur son vrai vol, au moins `RUSH_MARGIN_S` avant tout adversaire de champ, et avant tout partenaire, à
# `RUSH_MAX_FROM_GOAL_M` ou moins de son but ; sinon il reste en placement (`race`). Jugé au premier contact de chacun
# depuis le ticket v2-realisme/L101 (règle validée par le propriétaire le 26/12/2026) ; avant, au point visé.
RUSH_MARGIN_S = 0.5
RUSH_MAX_FROM_GOAL_M = 35.0

# Sortie engagée (ticket v2-realisme/L35b ; chiffres réels non trouvés, ordre de grandeur d'un temps de réaction, constante
# proposée par Claude et validée par délégation du propriétaire du 03/12/2026) : une fois sorti, le gardien ne recalcule
# plus sa course contre la marge de sortie (sans quoi il fait demi-tour à chaque fluctuation de son avance) ; il n'y
# renonce que si un adversaire de champ touchera le ballon plus de `ABANDON_LEAD_S` avant lui à son point de contact, ou
# si ce point sort de sa portée (distance maximale de sortie plus `WHIM_EXTRA_M`). Hystérésis : pour sortir, il lui faut
# sa marge (`rush_margin_s`) ; pour renoncer, être clairement battu.
ABANDON_LEAD_S = 0.3

# Style du gardien : Rushing Out (ticket v2-attributs-restants/03b3a ; chiffres réels non trouvés, ordres de grandeur,
# constantes proposées par Claude et validées par délégation du propriétaire le 22/11/2026). Tendance : elle change le
# style, jamais le niveau. Référence `RUSHING_OUT_REFERENCE_NOTE` : médiane des 50 gardiens notés de Ligue 1 de la base
# (de 25 à 90) ; à la référence (et sans note), tout reste comme avant. Quand le ballon est loin, la hauteur au-delà de
# `DEPTH_M[0]` est multipliée par 1 + `RUSH_DEPTH_PER_POINT` par point (bornes `RUSH_DEPTH_BOUNDS` ; ballon loin, sans
# ligne : 6,1 m à 25, 10,3 m à 90), toujours dans la surface ; près du ballon (`BALL_DISTANCE_M[0]`), rien ne change.
# Sur ballon libre, la marge de sortie baisse de `RUSH_MARGIN_PER_POINT_S` par point (bornes `RUSH_MARGIN_BOUNDS_S` :
# 0,80 s à 25, 0,15 s à 90) et la distance maximale de sortie croît de `RUSH_MAX_PER_POINT_M` par point (bornes
# `RUSH_MAX_BOUNDS_M` : 26 m à 25, 45 m à 90). Le risque d'être lobé est mesuré au ticket 10b.
RUSHING_OUT_REFERENCE_NOTE = 55.0
RUSH_DEPTH_PER_POINT = 0.01
RUSH_DEPTH_BOUNDS = (0.6, 1.4)
RUSH_MARGIN_PER_POINT_S = 0.01
RUSH_MARGIN_BOUNDS_S = (0.15, 0.85)
RUSH_MAX_PER_POINT_M = 0.3
RUSH_MAX_BOUNDS_M = (25.0, 45.0)

# Sorties inattendues : Eccentricity (ticket v2-attributs-restants/03b3b ; chiffres réels non trouvés, ordres de
# grandeur, constantes proposées par Claude et validées par délégation du propriétaire le 22/11/2026). Tendance : goût du
# risque, jamais le niveau. Référence `ECCENTRICITY_REFERENCE_NOTE` : médiane des 50 gardiens notés de Ligue 1 de la
# base (de 25 à 85) ; à la référence, en dessous et sans note, rien ne change (aucun tirage). Sur un ballon libre que la
# course (`race`) lui refuse, mais encore disputé (il n'arrive pas plus de `WHIM_LATE_S` après l'adversaire : un 50/50,
# et le point est à moins de `WHIM_EXTRA_M` au-delà de sa distance maximale de sortie), le gardien tente sa chance avec
# la probabilité `WHIM_PER_POINT` par point au-dessus de la référence (plafond `WHIM_MAX` : 0,08 à 50, 0,32 à 80). Réglage
# du 22/11/2026 après une première série (0,3 s de retard toléré, 0,006 par point) : 11 sorties sur 19 partaient en
# retard sur l'attaquant, à 4-18 m du but, 4 ballons gagnés sur 45 à Eccentricity 80 : un suicide, pas un pari. Un seul
# tirage par action (`BallState.keeper_whims`, vidé quand le ballon n'est plus libre à sa portée) : il ne change pas
# d'avis en route. Imprévisible : il arrive parfois à temps, parfois laisse son but vide.
ECCENTRICITY_REFERENCE_NOTE = 40.0
WHIM_PER_POINT = 0.008
WHIM_MAX = 0.4
WHIM_LATE_S = 0.1
WHIM_EXTRA_M = 8.0

# Face-à-face (ticket v2-realisme/03e ; chiffres réels non trouvés, seul repère : une consigne d'entraîneur de 1 à 6 m de
# sa ligne, sans étude ; ordres de grandeur, constantes proposées par Claude et validées par délégation du propriétaire le
# 07/11/2026) : un adversaire de champ porte le ballon à `FACE_RANGE_M` ou moins de son but, sans coéquipier du gardien
# (hors lui) sur la ligne de tir (`shooting.block_probability` nulle). Le gardien avance sur la bissectrice à
# `FACE_ADVANCE_SHARE` de la distance du porteur à son but (plafond `FACE_DEPTH_MAX_M`), jamais moins que son placement
# normal. Allure et justesse : celles du placement (ticket v2-realisme/L100b, propriétaire, 27/12/2026) : il court tant qu'il
# est loin de sa place, puis petits pas (`FACE_CREEP_INTENSITY` de sa vitesse max, environ 1 m/s) quand le porteur arme ;
# avant, il marchait dès que le porteur était à 16 m ou moins de lui, même loin de sa place. Seuil de contrôle du banc :
# arrêté = sous `FACE_STOPPED_MPS` au moment du tir.
FACE_RANGE_M = ONE_ON_ONE_RANGE_M  # défini dans `shooting` depuis le ticket v2-attributs-restants/03b1 (arrêt)
FACE_ADVANCE_SHARE = 0.25
FACE_DEPTH_MAX_M = 6.0
FACE_CREEP_INTENSITY = 0.12
FACE_STOPPED_MPS = 1.5

# Placement fin avant la frappe (ticket v2-realisme/03n, lot L35 ; chiffres réels non trouvés : seul repère, la consigne
# d'entraîneur « ne jamais se faire battre au premier poteau », sans mesure publique de suivi ; ordres de grandeur proposés
# par Claude et validés par délégation du propriétaire du 03/12/2026, lancement du 06/12/2026).
# - Angle fermé : ballon à `NEAR_POST_RANGE_M` ou moins de son but, hors de l'axe des poteaux, le gardien se décale vers
#   le premier poteau, de 0 (ballon dans l'axe d'un poteau) à `NEAR_POST_SHIFT_M` (ballon à `NEAR_POST_FULL_M` ou plus de
#   l'axe du but), sans quitter sa surface : un demi-mètre ferme le premier poteau sans ouvrir grand le second.
# - Passe d'approche : passe adverse en cours vers un receveur dont le point de réception est à `APPROACH_RANGE_M` ou
#   moins de son but : il prend déjà la bissectrice du point situé à `APPROACH_SHARE` du chemin ballon-réception.
# - Se poser : porteur adverse de champ à `SET_RANGE_M` ou moins de son but, qui ne s'en éloigne pas (il arme) ; le
#   gardien à `SET_RADIUS_M` ou moins de sa place ne fait plus que de petits pas (`SET_INTENSITY`, celle du face-à-face),
#   sur ses appuis au départ du tir ; loin de sa place, il y court et garde son élan (03f, contre-pied possible).
NEAR_POST_RANGE_M = 30.0  # = `shooting.SHOOTING_RANGE_M`
NEAR_POST_SHIFT_M = 0.5
NEAR_POST_FULL_M = 16.0
APPROACH_RANGE_M = 25.0  # = `ONE_ON_ONE_RANGE_M` (portée de tir du face-à-face)
APPROACH_SHARE = 0.7
SET_RANGE_M = 25.0
SET_RADIUS_M = 1.5
SET_INTENSITY = FACE_CREEP_INTENSITY

# Justesse du placement selon Positioning (ticket v2-realisme/L35c, reprise du changement 3 du lot L35 ; constantes du
# L35, médiane des 50 gardiens notés de la base, validées par délégation du propriétaire du 03/12/2026) : erreur moyenne
# `KEEPER_ERROR_AT_REFERENCE_M` à la note `KEEPER_ERROR_REFERENCE_NOTE`, − `KEEPER_ERROR_SLOPE_M` par point, bornée
# (11 / 55 / 99 : 0,95 / 0,55 / 0,15 m) ; distance uniforme de 0 au double, direction au hasard, gardée
# `KEEPER_ERROR_REDRAW_S` et tant que le porteur adverse arme (`shooter_arms`), place toujours dans la surface. Sans
# notes : aucune erreur. Le tireur lit la vraie place du gardien, erreur comprise (ticket v2-realisme/L100c).
KEEPER_ERROR_REFERENCE_NOTE = 60.0
KEEPER_ERROR_AT_REFERENCE_M = 0.5
KEEPER_ERROR_SLOPE_M = 0.01
KEEPER_ERROR_BOUNDS_M = (0.15, 0.95)
KEEPER_ERROR_REDRAW_S = 3.0

# Temps au sol après un plongeon (ticket v2-attributs-restants/L37b, constantes verrouillées par le propriétaire le
# 09/12/2026 : « Oui, verrouille » ; chiffre réel non trouvé, ordres de grandeur). `GROUND_TIME_AT_REFERENCE_S` à
# Agility `GROUND_TIME_REFERENCE_NOTE`, − `GROUND_TIME_PER_POINT_S` par point, borné (25 / 45 / 85 / 99 : 1,28 / 1,04 /
# 0,56 / 0,5 s) ; temps pour se relever compris, il repart ensuite de l'arrêt. Après un plongeon sur un tir (plongeon ou
# contre-pied), sauf ballon capté ; même loi pour le plongeon dans les pieds (`L100a1`). Pendant ce temps il ne se
# déplace pas et ne joue pas le ballon (`match`) ; sur un second tir, le temps restant s'ajoute à sa réaction
# (`shooting.keeper_profile`), pour le tireur comme pour l'arrêt. Agility : second rôle, après la vitesse du plongeon.
GROUND_TIME_REFERENCE_NOTE = 65.0
GROUND_TIME_AT_REFERENCE_S = 0.8
GROUND_TIME_PER_POINT_S = 0.012
GROUND_TIME_BOUNDS_S = (0.5, 1.3)

# Prévision du contact entre le plongeon et une conduite (`dive_ahead`, ticket v2-realisme/L100e) : constantes de calcul, pas de
# jeu. Le pas est celui du match (`match.TICK_SECONDS`) ; la borne arrête le calcul d'un porteur qui n'avancerait plus.
DIVE_STEP_S = 0.1
DIVE_HORIZON_S = 10.0

GARDIEN = "gardien"


def ground_time_s(keeper: PlayerState) -> float:
    """Temps au sol du gardien après un plongeon (ticket L37b) ; la référence sans note d'Agility (effectif
    synthétique, scènes)."""
    if not keeper.attributes or "Agility" not in keeper.attributes:
        return GROUND_TIME_AT_REFERENCE_S
    note = float(effective_rating(keeper, "Agility"))
    return _clamp(GROUND_TIME_AT_REFERENCE_S - GROUND_TIME_PER_POINT_S * (note - GROUND_TIME_REFERENCE_NOTE),
                  GROUND_TIME_BOUNDS_S)


def on_the_ground(keeper: PlayerState | None, down_until_s: dict[str, float], now_s: float) -> PlayerState | None:
    """Le gardien tel que le jugent le tireur et la frappe (ticket L37b) : copie qui porte son temps au sol restant
    (`PlayerState.down_s`) ; le vrai gardien s'il est debout."""
    if keeper is None:
        return None
    remaining = down_until_s.get(keeper.name, 0.0) - now_s
    return replace(keeper, down_s=remaining) if remaining > 0.0 else keeper


def _clamp(value: float, bounds: tuple[float, float]) -> float:
    return min(bounds[1], max(bounds[0], value))


def rushing_out(keeper: PlayerState | None) -> float:
    """Note de Rushing Out du gardien (ticket 03b3a) ; la référence s'il n'a pas de notes (`None`, effectif synthétique,
    dictionnaire vide : copie neutre de l'xG) ou pas cette colonne (et non le défaut générique 60 de `player_attribute`)."""
    if keeper is None or not keeper.attributes or "Rushing Out (Tendency)" not in keeper.attributes:
        return RUSHING_OUT_REFERENCE_NOTE
    return float(effective_rating(keeper, "Rushing Out (Tendency)"))


def depth_factor(note: float = RUSHING_OUT_REFERENCE_NOTE) -> float:
    """Facteur de la hauteur du gardien au-delà de `DEPTH_M[0]` selon son Rushing Out `note` (1 à la référence)."""
    return _clamp(1.0 + RUSH_DEPTH_PER_POINT * (note - RUSHING_OUT_REFERENCE_NOTE), RUSH_DEPTH_BOUNDS)


def rush_margin_s(note: float = RUSHING_OUT_REFERENCE_NOTE) -> float:
    """Avance (s) que le gardien demande sur l'adversaire pour sortir sur un ballon libre (`RUSH_MARGIN_S` à la référence)."""
    return _clamp(RUSH_MARGIN_S - RUSH_MARGIN_PER_POINT_S * (note - RUSHING_OUT_REFERENCE_NOTE), RUSH_MARGIN_BOUNDS_S)


def rush_max_from_goal_m(note: float = RUSHING_OUT_REFERENCE_NOTE) -> float:
    """Distance maximale (m) de son but où le gardien sort sur un ballon libre (`RUSH_MAX_FROM_GOAL_M` à la référence)."""
    return _clamp(RUSH_MAX_FROM_GOAL_M + RUSH_MAX_PER_POINT_M * (note - RUSHING_OUT_REFERENCE_NOTE), RUSH_MAX_BOUNDS_M)


def eccentricity(keeper: PlayerState | None) -> float:
    """Note d'Eccentricity du gardien (ticket 03b3b) ; la référence s'il n'a pas de notes ou pas cette colonne."""
    if keeper is None or not keeper.attributes or "Eccentricity" not in keeper.attributes:
        return ECCENTRICITY_REFERENCE_NOTE
    return float(effective_rating(keeper, "Eccentricity"))


def whim_probability(note: float = ECCENTRICITY_REFERENCE_NOTE) -> float:
    """Probabilité qu'un gardien d'Eccentricity `note` tente une sortie que la course lui refuse (nulle à la référence
    et en dessous)."""
    return min(WHIM_MAX, max(0.0, WHIM_PER_POINT * (note - ECCENTRICITY_REFERENCE_NOTE)))


def whim_window(player: PlayerState, course: "Race") -> bool:
    """Vrai si le ballon libre que la course `course` refuse au gardien `player` reste jouable pour un coup de tête : il
    n'arrive pas plus de `WHIM_LATE_S` après l'adversaire, à moins de `WHIM_EXTRA_M` au-delà de sa distance maximale.
    Jugé au premier contact de chacun (ticket L101) ; un ballon qu'un partenaire touche avant lui n'est pas disputé."""
    if course.rush or course.mate_first or math.isinf(course.keeper_s):
        return False
    reach_m = rush_max_from_goal_m(rushing_out(player)) + WHIM_EXTRA_M
    return (course.keeper_s <= course.rival_s + WHIM_LATE_S
            and course.point.distance_to(own_goal(player.team)) <= reach_m)


def whim(player: PlayerState, course: "Race", ball: BallState) -> bool:
    """Sortie inattendue du gardien `player` (ticket 03b3b) sur le ballon libre `ball` que la course `course` lui refuse :
    un tirage (flux `caprice`, à part : un tirage sans effet ne décale aucun autre flux) la première fois que ce ballon entre dans sa fenêtre (`whim_window`), puis la même réponse
    jusqu'à la fin de l'action (`BallState.keeper_whims`). Aucun tirage si sa probabilité est nulle."""
    if player.name in ball.keeper_whims:
        return ball.keeper_whims[player.name]
    chance = whim_probability(eccentricity(player))
    if chance <= 0.0 or not whim_window(player, course):
        return False
    ball.keeper_whims[player.name] = CAPRICE.random() < chance
    return ball.keeper_whims[player.name]


PLACEMENT, SORTIE, INTERVENTION, RELANCE, FACE_A_FACE = "placement", "sortie", "intervention", "relance", "face-à-face"


def face_to_face(keeper: PlayerState, holder: PlayerState | None, players: list[PlayerState]) -> bool:
    """Vrai si `holder` (porteur du ballon) est seul face au gardien `keeper` : adversaire de champ, à `FACE_RANGE_M` ou
    moins du but du gardien, sans coéquipier du gardien sur sa ligne de tir ni assez près pour le mettre sous pression
    (`shooting.one_on_one`, ticket v2-realisme/L153). Un défenseur resté loin derrière lui ne compte pas."""
    if holder is None or holder.team == keeper.team or holder.poste == "GK":
        return False
    return one_on_one(holder, own_goal(keeper.team), [p for p in players if p.team == keeper.team])


def face_depth(holder_distance_m: float) -> float:
    """Distance à sa ligne (m) où le gardien se met face à un porteur seul à `holder_distance_m` de son but."""
    return min(FACE_DEPTH_MAX_M, FACE_ADVANCE_SHARE * holder_distance_m)


def face_place(player: PlayerState, ball: Vec2, line_m: float | None = None) -> Vec2:
    """Place visée face à un porteur seul (`face_to_face`) dont le ballon est en `ball` : sur la bissectrice, à `face_depth`."""
    return bisector_point(player, ball, line_m, face_depth(ball.distance_to(own_goal(player.team))))


def state(player: PlayerState, ball: BallState, is_receiver: bool, has_read: bool, loose_in_reach: bool,
          one_on_one: bool = False) -> str:
    """État du gardien : `loose_in_reach` vaut vrai si le ballon est libre et qu'il sort le prendre (`race`, ou une
    sortie inattendue, `whim`) ; `one_on_one` : un adversaire est seul face
    à lui avec le ballon (`face_to_face`)."""
    if player.name == ball.holder:
        return RELANCE
    if is_receiver or has_read:
        return INTERVENTION
    if loose_in_reach:
        return SORTIE
    return FACE_A_FACE if one_on_one else PLACEMENT


@dataclass(frozen=True)
class Race:
    """Course au ballon libre, chacun jugé à son premier contact possible sur le vrai vol (ticket v2-realisme/L101) : `rush`
    vaut vrai si le gardien sort ; `keeper_s` l'instant où il touche le ballon (`inf` : jamais dans sa zone) et `point` cet
    endroit, où il court ; `rival_s` l'instant de l'adversaire de champ le plus rapide, `inf` si aucun n'y est avant lui ou
    dans sa marge ; `mate_first` : un partenaire de champ le touche avant lui. `passing` : le ballon passe au point sans
    lui laisser le temps de s'y arrêter, il y court sans freiner."""
    rush: bool
    keeper_s: float
    rival_s: float
    point: Vec2
    mate_first: bool = False
    passing: bool = False


def has_read_pass(player: PlayerState, ball: BallState, now_s: float) -> bool:
    """Le gardien peut-il juger ce ballon libre (ticket v2-realisme/L101) ? Une passe adverse, une fois son temps de réaction
    écoulé depuis qu'il l'a vue partir (`anticipation.reaction_delay_s`, Anticipation) ; un ballon sans passeur (rebond,
    contrôle raté, déviation) : aussitôt. Anticipation ne règle ici que ce moment, jamais l'endroit où il court."""
    if ball.holder is not None or ball.released_by is None or ball.last_pass_team == player.team:
        ball.keeper_reads.pop(player.name, None)
        return True
    seen = ball.keeper_reads.get(player.name)
    if seen is None or seen[0] != ball.released_by:
        seen = ball.keeper_reads[player.name] = (ball.released_by, now_s)
    return now_s - seen[1] >= reaction_delay_s(player) - 1e-9


def race(player: PlayerState, ball: BallState, players: list[PlayerState], engaged: bool = False,
         rival_lead_s: float = 0.0, now_s: float = math.inf) -> Race:
    """Course du gardien `player` sur le ballon libre `ball` (ticket v2-realisme/L101, une seule règle pour tous les ballons
    libres) : il sort s'il touche le ballon avant tout adversaire de champ, avec sa marge (`rush_margin_s`), et avant tout
    partenaire, à sa distance maximale de son but au plus (`rush_max_from_goal_m`, Rushing Out). Remplace la course au point
    visé (03d) et la coupe au contact (03m), qui le faisaient reculer sur un ballon qu'il prenait le premier.
    `engaged` (ticket L35b) : déjà sorti sur ce ballon, il poursuit tant qu'aucun adversaire ne le touche plus de
    `ABANDON_LEAD_S` avant lui et que le point reste jouable, sans plus exiger sa marge. `rival_lead_s` (banc) : cherche
    l'adversaire jusqu'à cette avance du gardien, sans effet sur la décision. `now_s` : instant du match ; un joueur à terre
    ou qui vient de rater son contrôle ne touche pas encore le ballon (`anticipation.first_touch`)."""
    note = rushing_out(player)
    margin, cap, goal = rush_margin_s(note), rush_max_from_goal_m(note), own_goal(player.team)
    track = ball_track(ball)
    near = any(place.distance_to(goal) <= cap + WHIM_EXTRA_M for _, place, _ in track.points)  # sinon, rien à chercher
    mine = first_touch(player, ball, track, now_s=now_s) if near else None
    if mine is None or mine[1].distance_to(goal) > cap + WHIM_EXTRA_M:
        return Race(False, math.inf, math.inf, track.points[-1][1] if mine is None else mine[1])
    keeper_s, point = mine
    rival_s = math.inf
    for rival in players:
        if rival.team != player.team and rival.poste != "GK":
            hit = first_touch(rival, ball, track, min(rival_s, keeper_s + max(margin, rival_lead_s)), now_s)
            rival_s = hit[0] if hit is not None else rival_s
    mate_first = not engaged and any(
        (hit := first_touch(mate, ball, track, keeper_s, now_s)) is not None and hit[0] < keeper_s
        for mate in players if mate.team == player.team and mate.poste != "GK")
    if engaged:
        rush = rival_s >= keeper_s - ABANDON_LEAD_S
    else:
        rush = point.distance_to(goal) <= cap and keeper_s + margin <= rival_s and not mate_first
    # il passe sans freiner si le ballon y est avant qu'il ait pu s'y arrêter ; ballon arrêté : il s'y arrête
    stop_s = reachable_speed_mps(player) / (2.0 * decel_max_mps2(effective_rating(player, "Agility")))
    waits = track.stops and keeper_s >= track.points[-1][0]
    passing = not waits and keeper_s < time_to_reach_s(player, point) + stop_s
    return Race(rush, keeper_s, rival_s, point, mate_first, passing)


def own_goal(team: str) -> Vec2:
    """Centre du but défendu par `team` (domicile : x = 0)."""
    return Vec2(0.0 if team == "home" else PITCH_LENGTH_M, PITCH_WIDTH_M / 2.0)


def bisector_direction(ball: Vec2, goal: Vec2) -> Vec2:
    """Direction unitaire, du ballon vers le but, de la bissectrice de l'angle sous lequel le ballon voit les deux poteaux
    (repli : droit vers le centre du but, si le ballon est sur la ligne de but entre les poteaux)."""
    half = GOAL_WIDTH_M / 2.0
    first = (Vec2(goal.x, goal.y - half) - ball).normalized()
    second = (Vec2(goal.x, goal.y + half) - ball).normalized()
    bisector = Vec2(first.x + second.x, first.y + second.y)
    return bisector.normalized() if bisector.length() > 1e-6 else (goal - ball).normalized()


def depth_for_ball(distance_m: float, line_m: float | None = None, factor: float = 1.0) -> float:
    """Distance à sa ligne de but (m) du gardien, selon la distance du ballon à son but : `DEPTH_M` (ticket 03b). Avec la
    hauteur de la ligne défensive `line_m` (ticket 03c), il avance au-delà de `DEPTH_M[1]` vers `LINE_RATIO x line_m`
    (plafond `DEPTH_LINE_MAX_M`), au prorata de l'éloignement du ballon : près du ballon, rien ne change. `factor`
    (`depth_factor`, Rushing Out, ticket 03b3a) étire ou réduit la hauteur au-delà de `DEPTH_M[0]`."""
    near, far = BALL_DISTANCE_M
    share = min(1.0, max(0.0, (distance_m - near) / (far - near)))
    depth = DEPTH_M[0] + (DEPTH_M[1] - DEPTH_M[0]) * share
    if line_m is not None:
        depth += share * max(0.0, min(DEPTH_LINE_MAX_M, LINE_RATIO * line_m) - DEPTH_M[1])
    return DEPTH_M[0] + (depth - DEPTH_M[0]) * factor


def bisector_point(player: PlayerState, ball: Vec2, line_m: float | None = None, depth_m: float | None = None) -> Vec2:
    """Point de la bissectrice ballon-poteaux à la distance de sa ligne que demande la distance du ballon (ou `depth_m`,
    face-à-face, ticket 03e, sans jamais reculer derrière le placement que demande `line_m`, ticket 03g), dans sa surface
    de réparation. Si le ballon est plus près de la ligne que cette distance
    (près de la ligne de but), le point est pris à la distance minimale `DEPTH_M[0]` ; sur la ligne même, le gardien va
    au ballon."""
    goal = own_goal(player.team)
    inward = 1.0 if player.team == "home" else -1.0
    direction = bisector_direction(ball, goal)
    reach = ball.distance_to(goal)
    if abs(direction.x) > 1e-6:
        depth = depth_for_ball(reach, line_m, depth_factor(rushing_out(player)))
        if depth_m is not None:
            depth = max(depth_m, depth)
        along = (goal.x + inward * depth - ball.x) / direction.x  # distance, sur la bissectrice, jusqu'à cette profondeur
        if along < 0.0:  # le ballon est plus près de la ligne que `depth`
            along = (goal.x + inward * DEPTH_M[0] - ball.x) / direction.x
        reach = min(reach, max(0.0, along))
    point = ball + direction * reach
    depth_now = min(abs(point.x - goal.x), PENALTY_AREA_DEPTH_M)
    side = min(max(point.y - goal.y, -PENALTY_AREA_WIDTH_M / 2.0), PENALTY_AREA_WIDTH_M / 2.0)
    return Vec2(goal.x + inward * depth_now, goal.y + side)


def near_post_shift_m(ball: Vec2, goal: Vec2) -> float:
    """Décalage latéral (m, signé : vers le côté du ballon, donc vers le premier poteau) du gardien sur un angle fermé
    (ticket 03n) : nul au-delà de `NEAR_POST_RANGE_M` ou ballon dans l'axe d'un poteau, `NEAR_POST_SHIFT_M` à
    `NEAR_POST_FULL_M` ou plus de l'axe du but, linéaire entre les deux."""
    lateral = ball.y - goal.y
    if ball.distance_to(goal) > NEAR_POST_RANGE_M:
        return 0.0
    half = GOAL_WIDTH_M / 2.0
    share = _clamp((abs(lateral) - half) / (NEAR_POST_FULL_M - half), (0.0, 1.0))
    return math.copysign(NEAR_POST_SHIFT_M * share, lateral)


def placement(player: PlayerState, ball: Vec2, line_m: float | None = None) -> Vec2:
    """Place visée en état `placement` (tickets v2-realisme/03b et 03c) : le point de la bissectrice ballon-poteaux, à la
    profondeur que demandent la distance du ballon et la hauteur de la ligne défensive `line_m` (sans elle : 03b) ;
    décalé vers le premier poteau sur un angle fermé (ticket 03n, `near_post_shift_m`), dans sa surface."""
    point = bisector_point(player, ball, line_m)
    goal = own_goal(player.team)
    side = point.y - goal.y + near_post_shift_m(ball, goal)
    return Vec2(point.x, goal.y + min(max(side, -PENALTY_AREA_WIDTH_M / 2.0), PENALTY_AREA_WIDTH_M / 2.0))


def approach_anchor(player: PlayerState, ball: BallState, players: list[PlayerState]) -> Vec2 | None:
    """Passe d'approche (ticket 03n) : sur une passe adverse en cours vers un receveur dont le point de réception
    (`anticipation.receiving_point`) est à `APPROACH_RANGE_M` ou moins du but du gardien, le point du chemin
    ballon-réception (à `APPROACH_SHARE`) dont il prend déjà la bissectrice ; `None` sinon (il suit le ballon)."""
    if ball.holder is not None or ball.receiver is None or ball.last_pass_team in (None, player.team):
        return None
    receiver = next((p for p in players if p.name == ball.receiver), None)
    if receiver is None or receiver.team == player.team:
        return None
    reception = receiving_point(receiver, ball)
    if reception.distance_to(own_goal(player.team)) > APPROACH_RANGE_M:
        return None
    return ball.position + (reception - ball.position) * APPROACH_SHARE


def not_leaving_goal(player: PlayerState, holder: PlayerState) -> bool:
    """Vrai si le porteur `holder` ne s'éloigne pas du but du gardien `player` (immobile compris)."""
    to_goal = own_goal(player.team) - holder.position
    return holder.velocity.x * to_goal.x + holder.velocity.y * to_goal.y >= 0.0


def shooter_arms(player: PlayerState, holder: PlayerState | None) -> bool:
    """Vrai si `holder` est un porteur adverse de champ qui arme face au gardien `player` (ticket 03n) : à `SET_RANGE_M`
    ou moins de son but, sans s'en éloigner."""
    if holder is None or holder.team == player.team or holder.poste == "GK":
        return False
    return (own_goal(player.team) - holder.position).length() <= SET_RANGE_M and not_leaving_goal(player, holder)


def sets_for_the_shot(player: PlayerState, holder: PlayerState | None, target: Vec2) -> bool:
    """Se poser (ticket 03n) : vrai si un porteur adverse arme (`shooter_arms`) et que le gardien est à `SET_RADIUS_M` ou
    moins de sa place `target` : il n'y va plus qu'à petits pas."""
    return shooter_arms(player, holder) and player.position.distance_to(target) <= SET_RADIUS_M


def pace_to_place(player: PlayerState, holder: PlayerState | None, place: Vec2) -> float:
    """Allure du gardien vers sa place `place`, part de sa vitesse max : à petits pas quand il se pose, sinon il y court."""
    return SET_INTENSITY if sets_for_the_shot(player, holder, place) else 1.0


def dive_win_probability(keeper: PlayerState, holder: PlayerState) -> float:
    """Chance que le gardien gagne son plongeon dans les pieds de `holder` (tickets v2-realisme/L100a1 et L100e) : One on Ones
    contre Dribbling. Seule loi de ce duel, lue par son issue (`match._keeper_dive`) et par le choix du porteur."""
    return duel_probability(effective_rating(keeper, "One on Ones"), effective_rating(holder, "Dribbling"))


def dive_reaches(keeper: PlayerState, holder: PlayerState, ball: Vec2, elapsed_s: float) -> bool:
    """Le plongeon atteint-il le ballon de `holder` en `ball`, `elapsed_s` après la touche en cours (ou depuis que le gardien
    peut rejouer) ? Portée d'arrêt, élan nul (`shooting.keeper_reach_m`), porteur qui ne s'éloigne pas du but. Seule loi de ce
    contact, lue par son exécution (`match._dive_contact`) et par sa prévision (ticket v2-realisme/L100e)."""
    gap = keeper.position.distance_to(ball)
    return gap <= KEEPER_DIVE_REACH_M and not_leaving_goal(keeper, holder) \
        and gap <= keeper_reach_m(elapsed_s, 0.0, *keeper_profile(keeper, False))


def dive_ahead(holder: PlayerState, keeper: PlayerState, heading: Vec2, length_m: float, speed_mps: float,
               mates: list[PlayerState], until_s: float) -> tuple[float, Vec2] | None:
    """Où et quand le plongeon de `keeper` atteindra le ballon si `holder` conduit dans la direction `heading` sur `length_m`, à
    `speed_mps` au plus (ticket v2-realisme/L100e) : (instant, ballon), `None` s'il n'y arrive pas. Pas à pas, sans tirage, avec les
    lois du match : course (`movement.step`), touches (`conduite`), place et allure du gardien, portée du plongeon (`dive_reaches`).
    Au moins jusqu'à `until_s`, sa prochaine décision. Encore au sol (`down_s`), le gardien ne bouge ni ne plonge. `mates` : ses
    partenaires, qui décident s'il est en face-à-face. Son erreur de placement à venir n'est pas connue du porteur."""
    guard = replace(keeper, down_s=0.0) if keeper.down_s > 0.0 else keeper
    side = [*mates, guard]
    carrier, intensity = holder, speed_mps / max_speed_mps(effective_rating(holder, "Pace"))
    ahead = heading * 20.0  # loin devant : seule la direction compte
    touch = conduite.new_touch(carrier, 0.0, holder.position + heading * CONTROL_RADIUS_M, holder.position + ahead, CONTROL_RADIUS_M)
    for k in range(round(DIVE_HORIZON_S / DIVE_STEP_S)):
        t = k * DIVE_STEP_S
        if k:
            carrier = step(carrier, DIVE_STEP_S, holder.position + ahead, 0.0, intensity, look_at=conduite.ball_at(touch, t))
        if t > until_s + 1e-9 and holder.position.distance_to(carrier.position) > length_m:
            return None
        if k and conduite.touch_due(touch, t):
            touch = conduite.new_touch(carrier, t, conduite.ball_at(touch, t), carrier.position + ahead, CONTROL_RADIUS_M)
        ball = conduite.ball_at(touch, t)
        if k and t > keeper.down_s:
            place = face_place(guard, ball) if face_to_face(guard, carrier, side) else placement(guard, ball)
            guard = step(guard, DIVE_STEP_S, place, 0.0, pace_to_place(guard, carrier, place), look_at=ball)
        if t >= keeper.down_s and dive_reaches(guard, carrier, ball, t - max(keeper.down_s, touch.start_s)):
            return t, ball
    return None


def positioning_error_m(keeper: PlayerState) -> float:
    """Erreur moyenne de placement du gardien (ticket L35c, Positioning) : 0,5 m à 60, − 0,01 m par point, bornée
    0,15-0,95 m ; 0 sans notes ou sans cette colonne (effectif synthétique, scènes), comme `rushing_out`."""
    if not keeper.attributes or "Positioning" not in keeper.attributes:
        return 0.0
    note = float(effective_rating(keeper, "Positioning"))
    return _clamp(KEEPER_ERROR_AT_REFERENCE_M - KEEPER_ERROR_SLOPE_M * (note - KEEPER_ERROR_REFERENCE_NOTE),
                  KEEPER_ERROR_BOUNDS_M)


def placement_error(keeper: PlayerState, holder: PlayerState | None, now_s: float,
                    store: dict[str, tuple[Vec2, float]]) -> Vec2:
    """Erreur de placement du moment (ticket L35c) : tirée toutes les `KEEPER_ERROR_REDRAW_S`, gardée tant que le porteur
    adverse arme (`shooter_arms`) ; `store` : gardien -> (erreur, prochain tirage), état du match (`BallState`)."""
    error, next_s = store.get(keeper.name, (None, 0.0))
    if error is None or (now_s >= next_s and not shooter_arms(keeper, holder)):
        mean = positioning_error_m(keeper)
        angle = FLUX_PLACEMENT.uniform(0.0, 2.0 * math.pi) if mean > 0.0 else 0.0
        distance = FLUX_PLACEMENT.uniform(0.0, 2.0 * mean) if mean > 0.0 else 0.0
        error = Vec2(math.cos(angle) * distance, math.sin(angle) * distance)
        store[keeper.name] = (error, now_s + KEEPER_ERROR_REDRAW_S)
    return error


def in_area(team: str, point: Vec2) -> Vec2:
    """`point` ramené dans la surface de réparation du gardien de `team` (ticket L35c : erreur de placement bornée)."""
    goal = own_goal(team)
    inward = 1.0 if goal.x < PITCH_LENGTH_M / 2.0 else -1.0
    depth = min(max((point.x - goal.x) * inward, 0.0), PENALTY_AREA_DEPTH_M)
    side = min(max(point.y - goal.y, -PENALTY_AREA_WIDTH_M / 2.0), PENALTY_AREA_WIDTH_M / 2.0)
    return Vec2(goal.x + inward * depth, goal.y + side)
