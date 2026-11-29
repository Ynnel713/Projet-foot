"""Anticipation (Phase 5, ticket v2-cerveau-joueurs/04) : réagir AVANT l'action. Deux effets
(Guide_attributs_joueurs.pdf, Anticipation) : un adversaire proche de la trajectoire d'une passe peut la
« lire » et courir vers le point où il la coupe ; sur un ballon libre, un joueur vise l'endroit où le
ballon va s'arrêter plutôt que sa position actuelle. L'interception elle-même reste un contrôle du ballon
(First Touch, `possession.attempt_control`)."""

from __future__ import annotations

from functools import cmp_to_key

from v2engine import freinage, hauteur
from v2engine.attributes import success_probability
from v2engine.condition import effective_rating
from v2engine.flux import PERCEPTION
from v2engine.geometry import Vec2, clamp_to_pitch
from v2engine.movement import PlayerState, max_speed_mps
from v2engine.portee import first_reachable_s, player_body_ceiling_m, player_ceiling_m

# Constantes produit validées par le propriétaire (24/10/2026), courbe partagée du guide.
_READ_PASS = (0.40, 0.40, 0.10, 0.80)  # baseline, amplitude, min, max : 99 -> 80 %, 55 -> 40 %, 11 -> 10 %
READING_LANE_M = 8.0  # seuls les adversaires à moins de 8 m de la trajectoire peuvent lire la passe
_LOOSE_BALL_LEAD = (0.5, 0.5, 0.0, 1.0)  # part du chemin vers le point d'arrêt : 99 -> 100 %, 55 -> 50 %, 11 -> 0 %


def _curve(note: float, params: tuple[float, float, float, float]) -> float:
    baseline, amplitude, low, high = params
    return success_probability(note, baseline=baseline, amplitude=amplitude, min_prob=low, max_prob=high)


# Délai de réaction à un changement de situation (ticket v2-collectif/03, validé le 26/10/2026) : 99 -> 0,4 s,
# 55 -> 0,7 s, 11 -> 1,0 s. Réf. : 0,7 s, temps de réaction par défaut du modèle de pression Unravel Sports (tracking).
_REACTION_S = (0.7, 0.3, 0.4, 1.0)  # baseline, amplitude, min, max (inversé : bonne note = délai court)
MAX_REACTION_S = _REACTION_S[3]


def reaction_delay_s(player: PlayerState) -> float:
    """Temps pour qu'un joueur se rende compte d'un changement de situation de son équipe (perte, récupération)."""
    _, _, low, high = _REACTION_S
    return low + high - _curve(effective_rating(player, "Anticipation"), _REACTION_S)


def read_pass_probability(anticipation: float) -> float:
    return _curve(anticipation, _READ_PASS)


def loose_ball_lead(anticipation: float) -> float:
    return _curve(anticipation, _LOOSE_BALL_LEAD)


def pass_readers(start: Vec2, velocity: Vec2, aim: Vec2, opponents: list[PlayerState]) -> dict[str, Vec2]:
    """Adversaires qui lisent une passe partant de `start` vers `aim` à `velocity`, avec le point de la
    trajectoire où chacun court la couper. Il faut être dans le couloir (`READING_LANE_M`), pouvoir y être
    avant le ballon (vitesse de pointe, ballon supposé à vitesse constante -- critère strict), et la lire
    (tirage piloté par Anticipation)."""
    path = aim - start
    length = path.length()
    speed = velocity.length()
    if length < 1e-9 or speed < 1e-9:
        return {}
    direction = path * (1.0 / length)
    readers = {}
    for opponent in opponents:
        rel = opponent.position - start
        along = min(length, max(0.0, rel.x * direction.x + rel.y * direction.y))
        point = start + direction * along
        if opponent.position.distance_to(point) > READING_LANE_M:
            continue
        if opponent.position.distance_to(point) / max_speed_mps(effective_rating(opponent, "Pace")) > along / speed:
            continue
        if PERCEPTION.random() < read_pass_probability(effective_rating(opponent, "Anticipation")):
            readers[opponent.name] = point
    return readers


def loose_ball_target(player: PlayerState, ball_position: Vec2, ball_velocity: Vec2) -> Vec2:
    """Point visé sur un ballon libre : entre sa position actuelle et son point d'arrêt (`freinage.stop_position`),
    selon Anticipation."""
    stop = freinage.stop_position(ball_position, ball_velocity)
    # borné au terrain : au-delà de la ligne, le ballon est sorti (ticket v2-collectif/29)
    return clamp_to_pitch(ball_position + (stop - ball_position) * loose_ball_lead(effective_rating(player, "Anticipation")))


def meeting_point(player: PlayerState, ball_position: Vec2, ball_velocity: Vec2) -> Vec2:
    """Point de la trajectoire RÉELLE du ballon (freinée, `freinage.position_after`) que `player` peut
    atteindre le plus tôt, à sa vitesse de pointe -- là où un receveur vient couper le ballon (ticket
    v2-socle/01). S'il ne peut l'atteindre nulle part en route, son point d'arrêt."""
    speed = max_speed_mps(effective_rating(player, "Pace"))
    horizon = freinage.time_to_slow(ball_velocity.length(), 0.0)  # jusqu'à l'arrêt réel (ticket v2-realisme/14a2a)
    t = 0.0
    while t < horizon:
        point = freinage.position_after(ball_position, ball_velocity, t)
        if player.position.distance_to(point) <= speed * t:
            return clamp_to_pitch(point)  # borné au terrain (ticket v2-collectif/29)
        t += 0.1
    return clamp_to_pitch(freinage.stop_position(ball_position, ball_velocity))


# Point d'attaque d'un ballon aérien (ticket v2-realisme/15a1). Constantes validées au ticket 15a (27/11/2026) : marge
# d'arrivée 0 s, critère strict comme `pass_readers` ; `ARRIVAL_EPSILON_S` est une tolérance de calcul flottant, pas une
# constante produit.
AERIAL_SAMPLE_S = 0.1  # pas d'échantillonnage de la trajectoire, celui de `meeting_point`
ARRIVAL_EPSILON_S = 1e-6


def aerial_attack_point(player: PlayerState, position: Vec2, velocity: Vec2, z: float, vz: float,
                        ceiling: float | None = None) -> Vec2:
    """Point du premier vol d'un ballon en l'air (`z`, `vz`, convention de `hauteur`) où `player` peut le jouer : le
    premier instant où le bas du ballon passe sous `ceiling` (par défaut son plafond, la tête en saut :
    `portee.player_ceiling_m`) et où il peut être, à sa vitesse de pointe, au plus tard quand le ballon y passe. Horizontal : traînée seule (`freinage.distance_after(...,
    airborne=True)`, ticket 14a2b) ; vertical : chute libre jusqu'au sol. Aucun point atteignable : le point de chute."""
    return _aerial_attack(player, position, velocity, z, vz, ceiling)[0]


def _aerial_attack(player: PlayerState, position: Vec2, velocity: Vec2, z: float, vz: float,
                   ceiling: float | None = None) -> tuple[Vec2, float | None]:
    """`aerial_attack_point` et la marge d'arrivée du joueur en ce point (s, temps du ballon moins temps du joueur ;
    None s'il n'atteint aucun point du vol à temps : point de chute)."""
    flight = hauteur.time_to_ground(z, vz)
    speed, direction = velocity.length(), velocity.normalized()
    ceiling = player_ceiling_m(player) if ceiling is None else ceiling
    pace = max_speed_mps(effective_rating(player, "Pace"))

    def at(t: float) -> Vec2:
        return position + direction * freinage.distance_after(speed, t, airborne=True)

    times = [i * AERIAL_SAMPLE_S for i in range(int(flight / AERIAL_SAMPLE_S) + 1)]
    back_under = first_reachable_s(z, vz, ceiling, 0.0, flight)  # instant exact où il repasse sous le plafond
    times = sorted(set(times + ([back_under] if back_under is not None else []) + [flight]))
    for t in times:
        if hauteur.height_at(z, vz, t)[0] > ceiling:
            continue  # au-dessus de lui : le ballon passe
        point = at(t)
        arrival = player.position.distance_to(point) / pace
        if arrival <= t + ARRIVAL_EPSILON_S:
            return clamp_to_pitch(point), t - arrival  # borné au terrain (ticket v2-collectif/29)
    return clamp_to_pitch(at(flight)), None


# Sélection des joueurs qui attaquent un ballon aérien (ticket v2-realisme/15a2). Constantes validées au ticket 15a
# (27/11/2026) : au plus deux joueurs de champ par équipe, éligibles au point d'attaque sous la tête (marge 0 s), classés
# par marge ; à marge égale à `ARRIVAL_EPSILON_S` près, départage par le nom ; gardien exclu.
AERIAL_ATTACKERS_PER_TEAM = 2


def _by_margin(a: tuple[str, Vec2, float], b: tuple[str, Vec2, float]) -> int:
    """Plus grande marge d'abord ; à `ARRIVAL_EPSILON_S` près, ordre des noms (jamais `hash()`)."""
    if abs(a[2] - b[2]) > ARRIVAL_EPSILON_S:
        return -1 if a[2] > b[2] else 1
    return (a[0] > b[0]) - (a[0] < b[0])


def aerial_selection(players: list[PlayerState], team: str, position: Vec2, velocity: Vec2, z: float, vz: float,
                     receiver: str | None = None, passer: str | None = None) -> list[tuple[str, Vec2, float]]:
    """Joueurs de champ de `team` qui attaquent le premier vol d'un ballon aérien : (nom, point d'attaque sous la tête,
    marge en s), au plus `AERIAL_ATTACKERS_PER_TEAM`, éligibles seulement (point du vol atteint à temps, critère de
    `aerial_attack_point`). Le `receiver` éligible est toujours retenu, en tête ; non éligible, il ne prend pas de place
    (décision du propriétaire du 27/11/2026). Le `passer` n'en fait pas partie : il ne touche pas sa passe."""
    eligible = []
    for player in players:
        if player.team != team or player.poste == "GK" or player.name == passer:
            continue
        point, margin = _aerial_attack(player, position, velocity, z, vz)
        if margin is not None:
            eligible.append((player.name, point, margin))
    eligible.sort(key=cmp_to_key(_by_margin))
    first = [e for e in eligible if e[0] == receiver]
    return (first + [e for e in eligible if e[0] != receiver])[:AERIAL_ATTACKERS_PER_TEAM]


def receiving_point(player: PlayerState, ball) -> Vec2:
    """Point où le receveur va chercher la passe : sur le premier vol d'un ballon en l'air, son point d'attaque aérien
    (`aerial_attack_point`, ticket v2-realisme/15a1) à hauteur de poitrine (`portee.player_body_ceiling_m` : le receveur
    que personne ne conteste amortit le ballon plutôt que de le jouer de la tête, décision du propriétaire du
    27/11/2026 ; le point sous la tête sert au ballon disputé, ticket 15a2 ; centre de coup de pied arrêté dans la
    surface, `ball.set_piece_cross` : sous la tête, option 2 du propriétaire du 28/11/2026 ; ballon disputé,
    `ball.aerial_contested` : sous la tête, décision du propriétaire du 28/11/2026, ticket 15a2) ; sinon `meeting_point`
    (ballon au sol, ou après son premier contact au sol : `ball.landed`, ticket v2-hauteur-ballon/02c). Lu par le
    receveur et par la défense."""
    if not ball.landed and hauteur.time_to_ground(ball.z, ball.vz) > 0.0:
        # ballon disputé (un adversaire retenu y arrive au plus tard avec lui, ticket 15a2) : il l'attaque de la tête
        ceiling = player_ceiling_m(player) if ball.set_piece_cross or ball.aerial_contested \
            else player_body_ceiling_m(player)
        return aerial_attack_point(player, ball.position, ball.velocity, ball.z, ball.vz, ceiling)
    return meeting_point(player, ball.position, ball.velocity)


# Seconds ballons (ticket v2-realisme/15e, recommandation du 29/11/2026, validée par délégation du propriétaire : « Considère
# que je valide automatiquement toutes tes recommandations ») : au lancement d'un ballon aérien que les deux équipes
# attaquent (15a2), chacune envoie son joueur de champ le plus proche qui n'est ni retenu, ni receveur, ni passeur, ni
# gardien, à `SECOND_BALL_MAX_RUN_M` au plus, vers la zone de retombée probable : `SECOND_BALL_BACK_M` en deçà du point du
# duel, côté passeur (la tête du défenseur, le plus souvent gagnant, renvoie le ballon d'où il vient ; la remise de
# l'attaquant passe par la sélection aérienne suivante). Distance réelle de retombée d'un second ballon : non trouvée
# (consigne d'entraînement courante : milieux à 8 à 12 m du duel, ordre de grandeur).
SECOND_BALL_BACK_M = 10.0
SECOND_BALL_MAX_RUN_M = 25.0


def second_ball_point(duel_point: Vec2, velocity: Vec2) -> Vec2:
    """Zone de retombée probable d'un second ballon : `SECOND_BALL_BACK_M` en deçà du point du duel, dans le sens inverse
    du vol (côté passeur), ramenée dans le terrain."""
    speed = velocity.length()
    if speed < 1e-9:
        return duel_point
    return clamp_to_pitch(duel_point - velocity * (SECOND_BALL_BACK_M / speed))


def second_ball_player(players: list[PlayerState], team: str, point: Vec2, excluded: set[str]) -> str | None:
    """Joueur de champ de `team` qui va au second ballon : le plus proche de `point` (puis le nom), hors `excluded`, à
    `SECOND_BALL_MAX_RUN_M` au plus ; `None` sinon."""
    best = None
    for player in players:
        if player.team != team or player.poste == "GK" or player.name in excluded:
            continue
        distance = player.position.distance_to(point)
        if distance <= SECOND_BALL_MAX_RUN_M and (best is None or (distance, player.name) < best[0]):
            best = ((distance, player.name), player.name)
    return None if best is None else best[1]

