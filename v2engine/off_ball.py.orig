"""Déplacement sans ballon de l'équipe en possession (Phase 5, ticket v2-cerveau-joueurs/03, Off the Ball) :
au lieu de foncer sur le ballon, chaque coéquipier du porteur cherche un espace libre autour de sa place de
formation, surtout vers l'avant (appel), parfois en décrochage. Off the Ball règle jusqu'où il cherche et la
probabilité qu'il trouve le meilleur espace (Guide_attributs_joueurs.pdf, Off the Ball).

Soutien du porteur (ticket v2-collectif/06) : un bon espace est d'abord trouvable par une passe du porteur, et pas
collé à un coéquipier."""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import replace

from v2engine import personnalite
from v2engine.attributes import success_probability
from v2engine.condition import effective_rating
from v2engine.couloirs import lane, lane_counts
from v2engine.flux import DECISION, PLACEMENT
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2, clamp_to_pitch
from v2engine.movement import PlayerState
from v2engine.offside import ONSIDE_MARGIN_M
from v2engine.possession import pass_success_probability

# Constantes produit validées par le propriétaire (30/10/2026, ticket v2-collectif/06).
OPEN_LANE_PROBABILITY = 0.7  # espace trouvable : passe au moins aussi sûre qu'une passe moyenne du moteur (69,8 %)
SPACING_MIN_M = 8.0  # écart minimal à un coéquipier (sa position ou l'espace qu'il vise)
SPACE_REACHED_M = 2.0  # espace atteint : il en cherche un autre (pas avant RUN_INTERVAL_S)
SPACE_HOLD_MAX_S = 3.0  # au plus tard, il en cherche un autre
# Contre-attaque (ticket v2-collectif/11, validé le 01/11/2026) : un coéquipier devant le ballon cherche son espace
# 15 m plus loin vers l'avant que sa place dans le bloc, sans dépasser la ligne du hors-jeu s'il la respecte.
COUNTER_RUN_DEPTH_M = 15.0
# Limite par couloir (ticket v2-realisme/09b, lot L04 ; proposée par Claude et retenue par délégation du propriétaire le
# 04/12/2026 ; chiffre réel non trouvé) : en possession installée, un appel ne vise pas un couloir qui compte déjà
# `LANE_LIMIT` coéquipiers de champ (positions, porteur compris).
LANE_LIMIT = 4
# Demi-espaces selon le rôle (ticket v2-realisme/09c, lot L05 ; proposé par Claude et retenu par délégation du
# propriétaire le 04/12/2026 ; chiffre réel non trouvé) : en possession installée et au dernier tiers, ces rôles cherchent
# leur espace d'abord dans leur demi-espace (`couloirs.half_space`) ; le joueur qui tient la largeur (09b) garde son couloir.
HALF_SPACE_ROLES = frozenset({"milieu relayeur", "mezzala", "meneur", "ailier intérieur"})
# Appel en arc (ticket v2-realisme/09i, lot L06 ; proposé par Claude, retenu par délégation du propriétaire le
# 05/12/2026 ; chiffre réel non trouvé) : le coureur d'un appel dans le dos qui règle sa course (Off the Ball, courbe
# `attaque_surface.timing_probability` du 31d) longe la ligne `ARC_BACK_M` en retrait de son point d'appel tant que le
# porteur n'est pas prêt, puis plonge au sprint. Porteur prêt : il a le ballon, hors réception et hors demi-tour (07e),
# et son cap fait au plus `READY_ANGLE_DEG` avec la direction du point d'appel (il n'a pas le dos au coureur).
ARC_BACK_M = 3.0
READY_ANGLE_DEG = 90.0
# Arc latéral (lot v2-realisme/L06b, réserve A3 du L06 ; proposé par Claude, retenu par délégation du propriétaire le
# 05/12/2026, chiffre réel non trouvé) : le point d'attente est aussi décalé de `ARC_SIDE_M` le long de la ligne, à
# l'opposé du ballon, à `ARC_TOUCH_MARGIN_M` au moins de la ligne de touche ; le coureur déjà plus avancé que ce point
# ne recule pas, il garde sa hauteur et longe la ligne. La plongée vers le point d'appel est alors une diagonale.
ARC_SIDE_M = 4.0
ARC_TOUCH_MARGIN_M = 1.0


def holder_ready(holder: PlayerState, ball, target: Vec2) -> bool:
    """Le porteur `holder` peut-il servir l'appel vers `target` (ticket v2-realisme/09i) ?"""
    if ball.holder != holder.name or ball.receiving or (ball.pending is not None and ball.pending[0] == holder.name):
        return False
    to = target - holder.position
    size = to.length() * holder.facing.length()
    if size == 0.0:
        return True
    cos = (holder.facing.x * to.x + holder.facing.y * to.y) / size
    return cos >= math.cos(math.radians(READY_ANGLE_DEG)) - 1e-9


def arc_side(target: Vec2, ball_y: float) -> float:
    """Côté de l'attente d'un appel en arc, à l'opposé du ballon (+1 : y croissants) ; fixé au lancement de l'appel."""
    return 1.0 if target.y >= ball_y else -1.0


def arc_point(target: Vec2, forward: float, side: float, from_x: float) -> Vec2:
    """Point d'attente de l'appel en arc (ticket 09i, lot L06b) : `ARC_BACK_M` en retrait de `target`, vers son propre
    but, sans reculer derrière `from_x` (abscisse du coureur), et `ARC_SIDE_M` du côté `side` (`arc_side`, fixé au
    lancement de l'appel), borné à `ARC_TOUCH_MARGIN_M` des lignes de touche."""
    back = target.x - forward * ARC_BACK_M
    x = from_x if forward * (from_x - back) > 0.0 and forward * (target.x - from_x) >= 0.0 else back
    y = min(max(target.y + side * ARC_SIDE_M, ARC_TOUCH_MARGIN_M), PITCH_WIDTH_M - ARC_TOUCH_MARGIN_M)
    return Vec2(x, y)


def full_lanes(team: str, mate_ys: Sequence[float]) -> frozenset[int]:
    """Couloirs, vus par `team`, où se trouvent déjà `LANE_LIMIT` coéquipiers ou plus (`mate_ys` : leurs y)."""
    return frozenset(i for i, n in enumerate(lane_counts(team, mate_ys)) if n >= LANE_LIMIT)

# Appel dans le dos (ticket v2-collectif/16, validé le 02/11/2026). Volonté du coureur (Off the Ball), par recherche
# d'espace : baseline, amplitude, min, max -> 99 : 60 %, 55 : 35 %, 11 : 10 %.
_DEPTH_RUN = (0.35, 0.25, 0.10, 0.60)
# Le porteur peut-il l'exploiter : il voit l'appel (Vision) et sait le servir (Passing), trois probabilités distinctes
# multipliées (règle R2, pas de moyenne) ; même courbe pour les deux -> produit à notes égales 99 : 95 %, 55 : 70 %, 11 : 47 % (45 % proposé).
_EXPLOIT = (0.8367, 0.152, 0.05, 0.975)
DEPTH_REACH_M = 20.0  # place dans le bloc à 20 m ou moins de la ligne du hors-jeu
DEPTH_LANE_M = 15.0  # pas d'appel dans le dos à moins de 15 m (en largeur) d'un coéquipier posté ou parti sur la ligne

# Constantes produit validées par le propriétaire (24/10/2026).
# Intensité de l'appel selon l'urgence (ticket v2-realisme/L108a, constantes écrites au ticket avant le code,
# direction validée par le propriétaire le 09/12/2026 ; remplace la courbe Off the Ball du 12d) : Off the Ball décide de
# l'appel (volonté, moment, espace, ligne du hors-jeu), jamais de sa vitesse. Appel urgent (contre-attaque, appel dans
# le dos quand le porteur peut jouer, attaque de la surface lancée) au sprint ; appel dans le dos tenu tant que le
# porteur n'est pas prêt à `DEEP_WAIT_INTENSITY` (cible de calibration 0,70-0,90) ; appel de soutien (espace libre,
# arc qui longe la ligne, surface en attente) à `SUPPORT_RUN_INTENSITY` (cible de calibration 0,50-0,70). Repère réel :
# attaquants 2 341 m de course à haute intensité par match (Bradley 2009, résumé), le moteur en faisait ≈ 2,9 fois plus.
DEEP_RUN_INTENSITY = 1.0
DEEP_WAIT_INTENSITY = 0.75
SUPPORT_RUN_INTENSITY = 0.55
RUN_INTERVAL_S = 1.0  # délai minimal avant de chercher un autre espace (ticket 06 : garde jusqu'à l'atteindre)
_SEARCH_RADIUS_M = (8.0, 7.0, 2.0, 15.0)  # baseline, amplitude, min, max : 99 -> 15 m, 55 -> 8 m, 11 -> 2 m
_CALL_DELAY_S = (0.65, 0.35, 0.3, 1.0)  # baseline, amplitude, min, max (ticket v2-realisme/02g)
_FORWARD_SHARE = 2.0 / 3.0  # part du rayon cherchée vers l'avant ; le reste (1/3) en arrière
# Choisir le meilleur espace : 99 -> 95 %, 55 -> 70 %, 11 -> 45 % (même courbe que Decisions).
_BEST_SPACE_BASELINE = 0.70
_BEST_SPACE_AMPLITUDE = 0.25

# Grille de points candidats, en fractions du rayon : avant/arrière x latéral. Pas une constante produit.
_FORWARD_STEPS = (-1.0 / 3.0, 0.0, 1.0 / 3.0, _FORWARD_SHARE)
_LATERAL_STEPS = (-0.5, 0.0, 0.5)


def run_intensity(urgent: bool, waiting: bool = False) -> float:
    """Part de sa vitesse atteignable pendant l'appel (ticket v2-realisme/L108a) : sprint s'il est `urgent`, allure
    d'attente d'un appel dans le dos (`waiting`), sinon allure de soutien. Aucun attribut : Pace et Acceleration règlent
    la vitesse atteinte, Off the Ball la décision."""
    if urgent:
        return DEEP_RUN_INTENSITY
    return DEEP_WAIT_INTENSITY if waiting else SUPPORT_RUN_INTENSITY


def search_radius_m(off_the_ball: float) -> float:
    baseline, amplitude, low, high = _SEARCH_RADIUS_M
    return success_probability(off_the_ball, baseline=baseline, amplitude=amplitude, min_prob=low, max_prob=high)


def call_delay_s(off_the_ball: float) -> float:
    """Délai entre le moment où un coéquipier est choisi pour appeler et le début de son appel (ticket v2-realisme/02g) :
    Off the Ball 99 -> 0,3 s, 55 -> 0,65 s, 11 -> 1,0 s (ordre de grandeur d'un temps de réaction, chiffre réel non trouvé)."""
    baseline, amplitude, low, high = _CALL_DELAY_S
    return low + high - success_probability(off_the_ball, baseline=baseline, amplitude=amplitude, min_prob=low,
                                            max_prob=high)


def player_call_delay_s(player: PlayerState) -> float:
    """`call_delay_s` de la note d'Off the Ball du joueur."""
    return call_delay_s(effective_rating(player, "Off the Ball"))


def best_space_probability(off_the_ball: float) -> float:
    return success_probability(off_the_ball, baseline=_BEST_SPACE_BASELINE, amplitude=_BEST_SPACE_AMPLITUDE)


def depth_run_probability(runner: PlayerState, holder: PlayerState) -> float:
    """Chance qu'un coureur tente l'appel dans le dos : sa volonté (Off the Ball) fois la capacité du porteur à
    l'exploiter (Vision, puis Passing). Un porteur faible fait renoncer même un excellent coureur (ticket 16)."""
    baseline, amplitude, low, high = _DEPTH_RUN
    will = success_probability(effective_rating(runner, "Off the Ball"), baseline=baseline, amplitude=amplitude,
                               min_prob=low, max_prob=high)
    baseline, amplitude, low, high = _EXPLOIT
    sees = success_probability(effective_rating(holder, "Vision"), baseline=baseline, amplitude=amplitude,
                               min_prob=low, max_prob=high)
    delivers = success_probability(effective_rating(holder, "Passing"), baseline=baseline, amplitude=amplitude,
                                   min_prob=low, max_prob=high)
    if runner.personality is not None:  # son style l'y pousse ou l'en détourne (format-court/02)
        will = min(1.0, will * max(0.0, 1.0 + personnalite.FORCE_SANS_BALLON * runner.personality.depth))
    return will * sees * delivers


# Une-deux (`format-court/03`) : après une passe d'appui courte, le passeur repart et le receveur sait qu'il peut le servir (plan
# de passe, `ball.plan`). Off the Ball décide de l'idée ; le style la pousse ou l'en détourne (`personnalite`).
ONE_TWO_MAX_M = 16.0
_ONE_TWO = (0.20, 0.18, 0.04, 0.40)  # baseline, amplitude, min, max : 11 -> 4 %, 55 -> 20 %, 99 -> 38 %


def one_two_probability(passer: PlayerState) -> float:
    """Chance que le passeur enchaîne sa course pour un une-deux."""
    baseline, amplitude, low, high = _ONE_TWO
    idea = success_probability(effective_rating(passer, "Off the Ball"), baseline=baseline, amplitude=amplitude, min_prob=low,
                               max_prob=high)
    depth = passer.personality.depth if passer.personality is not None else 0.0
    return min(1.0, idea * max(0.0, 1.0 + personnalite.FORCE_SANS_BALLON * depth))


def depth_run(player: PlayerState, anchor: Vec2, ball: Vec2, line: float, holder: PlayerState | None,
              forward: float, mate_targets: Sequence[Vec2], held_for: str | None = None) -> Vec2 | None:
    """Point d'un appel dans le dos (ticket v2-collectif/16), ou None. `line` : ligne du hors-jeu, en distance au but
    de l'équipe du joueur (`offside.offside_line`). Candidat : devant le ballon, place dans le bloc à `DEPTH_REACH_M`
    ou moins de la ligne, aucun coéquipier, posté ou visant déjà la ligne, à moins de `DEPTH_LANE_M` en largeur. Il vise la ligne elle-même, à la
    largeur de sa place ; c'est ensuite la règle du hors-jeu qui le règle juste derrière (ticket 23).

    `held_for` : porteur pour qui il a déjà lancé cet appel. Il le tient sans nouveau tirage tant qu'il reste candidat
    et que ce porteur a le ballon, ou que la passe est en l'air ; un nouveau porteur le fait retirer au sort."""
    def depth(x: float) -> float:  # distance à son propre but
        return x if forward > 0 else PITCH_LENGTH_M - x

    holding = held_for is not None and (holder is None or holder.name == held_for)
    if (holder is None and not holding) or forward * (player.position.x - ball.x) <= 0.0 \
            or depth(anchor.x) < line - DEPTH_REACH_M:
        return None
    if any(depth(t.x) >= line - ONSIDE_MARGIN_M - SPACE_REACHED_M and abs(t.y - anchor.y) < DEPTH_LANE_M
           for t in mate_targets):
        return None  # profondeur déjà prise dans ce couloir : il ne double pas l'appel
    if not holding and PLACEMENT.random() >= depth_run_probability(player, holder):
        return None
    return clamp_to_pitch(Vec2(line if forward > 0 else PITCH_LENGTH_M - line, anchor.y))


def choose_space(player: PlayerState, opponents: list[PlayerState], forward: float, anchor: Vec2 | None = None,
                 holder: PlayerState | None = None, mates: Sequence[Vec2] = (), hold_lane: int | None = None,
                 crowded_lanes: frozenset[int] = frozenset()) -> Vec2:
    """Point libre visé par `player` (coéquipier du porteur), autour de `anchor` (sa place dans le bloc, ticket
    v2-collectif/04 ; à défaut, sa place de formation). `forward` : +1 si son équipe attaque vers x croissant, -1
    sinon. Un espace à moins de `SPACING_MIN_M` d'un point de `mates` (coéquipiers et espaces qu'ils visent) est
    écarté, sauf s'il n'en reste aucun ; un espace trouvable par une passe de `holder` passe avant les autres
    (ticket v2-collectif/06). Puis un espace vaut sa distance à l'adversaire le plus proche ; à égalité, le plus
    avancé gagne.

    Largeur (ticket v2-realisme/09b) : un espace hors de `hold_lane` (couloir extérieur qu'il tient), puis un espace
    dans un couloir de `crowded_lanes` (déjà à la limite), sont écartés de la même façon, sauf s'il n'en reste aucun."""
    radius = search_radius_m(effective_rating(player, "Off the Ball"))
    origin = player.home_target if anchor is None else anchor
    if player.personality is not None:  # il se projette ou décroche selon son style (format-court/02)
        origin = clamp_to_pitch(origin + Vec2(forward * personnalite.FORCE_SANS_BALLON * player.personality.push_m, 0.0))
    candidates = [
        clamp_to_pitch(origin + Vec2(forward * fx * radius, ly * radius))
        for fx in _FORWARD_STEPS
        for ly in _LATERAL_STEPS
    ]
    spaced = [c for c in candidates if all(c.distance_to(m) >= SPACING_MIN_M for m in mates)]
    candidates = spaced or candidates
    if hold_lane is not None:
        candidates = [c for c in candidates if lane(player.team, c.y) == hold_lane] or candidates
    if crowded_lanes:
        candidates = [c for c in candidates if lane(player.team, c.y) not in crowded_lanes] or candidates

    def openness(point: Vec2) -> tuple[bool, float]:
        reachable = holder is None or pass_success_probability(
            holder, replace(player, position=point), opponents) >= OPEN_LANE_PROBABILITY
        nearest = min((point.distance_to(o.position) for o in opponents), default=0.0)
        return reachable, nearest + 0.01 * forward * point.x

    ranked = sorted(candidates, key=openness, reverse=True)
    if DECISION.random() < best_space_probability(effective_rating(player, "Off the Ball")) or len(ranked) == 1:
        return ranked[0]
    return DECISION.choice(ranked[1:])
