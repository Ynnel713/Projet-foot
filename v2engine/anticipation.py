"""Anticipation (Phase 5, ticket v2-cerveau-joueurs/04) : réagir AVANT l'action. Deux effets
(Guide_attributs_joueurs.pdf, Anticipation) : un adversaire proche de la trajectoire d'une passe peut la
« lire » et courir vers le point où il la coupe ; sur un ballon libre, un joueur vise l'endroit où le
ballon va s'arrêter plutôt que sa position actuelle. L'interception elle-même reste un contrôle du ballon
(First Touch, `possession.attempt_control`)."""

from __future__ import annotations

import math
from dataclasses import dataclass, replace
from typing import NamedTuple

from v2engine import freinage, hauteur
from v2engine.attributes import success_probability
from v2engine.condition import effective_rating
from v2engine.flux import PERCEPTION
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2, clamp_to_pitch
from v2engine.movement import (PlayerState, can_be_at, first_within_s, reachable_speed_mps, time_to_reach_s)
from v2engine.portee import (CONTROL_RADIUS_M, can_touch_from_s, first_reachable_s, player_body_ceiling_m, player_ceiling_m,
                             reach_radius_m)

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


def reading_point(start: Vec2, velocity: Vec2, aim: Vec2, opponent: PlayerState) -> Vec2 | None:
    """Point de la passe au sol partant de `start` vers `aim` à `velocity` où `opponent` peut la couper, sans le tirage
    de lecture : son projeté sur la trajectoire, s'il est dans le couloir (`READING_LANE_M`) et peut y être avant le
    ballon (critère strict) ; sinon `None`. Joueur : temps d'arrivée commun (`movement.time_to_reach_s`, élan, montée
    en vitesse, réserves ; sans délai : Anticipation est lue par le tirage, R1) ; ballon : trajectoire freinée au sol
    (`freinage.travel_time_s`) ; arrêté avant le point, il n'y arrive jamais (ticket v2-realisme/L164b, DEC-210)."""
    path = aim - start
    length = path.length()
    speed = velocity.length()
    if length < 1e-9 or speed < 1e-9:
        return None
    direction = path * (1.0 / length)
    rel = opponent.position - start
    along = min(length, max(0.0, rel.x * direction.x + rel.y * direction.y))
    point = start + direction * along
    if opponent.position.distance_to(point) > READING_LANE_M:
        return None
    ball_s = freinage.travel_time_s(along, speed)
    if ball_s is not None and time_to_reach_s(opponent, point) > ball_s:
        return None
    return point


def pass_readers(start: Vec2, velocity: Vec2, aim: Vec2, opponents: list[PlayerState]) -> dict[str, Vec2]:
    """Adversaires qui lisent une passe au sol partant de `start` vers `aim` à `velocity`, avec le point de la
    trajectoire où chacun court la couper : il faut pouvoir la couper à temps (`reading_point`) et la lire (tirage
    piloté par Anticipation)."""
    readers = {}
    for opponent in opponents:
        point = reading_point(start, velocity, aim, opponent)
        if point is None:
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


# Premier contact sur le vrai vol du ballon (ticket v2-realisme/L101) : calcul seulement, pas des constantes produit.
TRACK_STEP_S = 0.1  # pas du moteur
TRACK_HORIZON_S = 10.0


@dataclass(frozen=True)
class BallTrack:
    """Vol prévu d'un ballon libre : (instant, place, hauteur du bas) à chaque pas, jusqu'à l'arrêt, la sortie du terrain ou
    `TRACK_HORIZON_S` ; `stops` : il s'arrête sur le terrain, au dernier point."""
    points: list[tuple[float, Vec2, float]]
    stops: bool


def ball_track(ball) -> BallTrack:
    """Vol de `ball` si personne ne le touche, avec les lois du moteur (freinage, chute, rebonds), sans l'effet (`effet`)."""
    place, velocity, z, vz, t = ball.position, ball.velocity, ball.z, ball.vz, 0.0
    points = [(t, place, z)]
    while velocity.length() > 0.0 or z > 0.0 or vz > 0.0:
        if t >= TRACK_HORIZON_S:
            return BallTrack(points, False)
        place = place + velocity * TRACK_STEP_S
        if not (0.0 <= place.x <= PITCH_LENGTH_M and 0.0 <= place.y <= PITCH_WIDTH_M):
            return BallTrack(points, False)
        velocity = freinage.step_velocity(velocity, TRACK_STEP_S, z > 0.0 or vz > 0.0)
        height = hauteur.step_height(z, vz, TRACK_STEP_S)
        z, vz, velocity, t = height.z, height.vz, velocity * height.horizontal_keep, t + TRACK_STEP_S
        points.append((t, place, z))
    return BallTrack(points, True)


def first_touch(player: PlayerState, ball, track: BallTrack, until_s: float = math.inf,
                now_s: float = math.inf) -> tuple[float, Vec2] | None:
    """Premier instant, `until_s` au plus, où `player` peut toucher le ballon sur son vol `track`, et la place du ballon :
    à sa portée de contact (`portee.reach_radius_m`) à cet instant, lancé ou non (`movement.first_within_s`), à une hauteur
    qu'il atteint là (`portee.player_ceiling_m`) ; ballon arrêté, dès qu'il l'atteint. Le passeur ne compte qu'une fois sa
    passe sortie de sa portée, comme `match._contacts`. `None` : personne ne l'attend, il n'y est jamais à temps. `now_s` :
    instant du match ; il ne touche rien avant de le pouvoir (`portee.can_touch_from_s`), et à terre il ne court qu'une fois
    relevé (`BallState.down_until_s`) ; par défaut, rien ne l'en empêche."""
    down_s = max(0.0, ball.down_until_s.get(player.name, 0.0) - now_s)
    from_s = max(down_s, can_touch_from_s(player, ball) - now_s)
    if down_s > 0.0:
        player = replace(player, velocity=Vec2(0.0, 0.0))
    radius = reach_radius_m(player, ball)
    top_mps = max(player.velocity.length(), reachable_speed_mps(player))
    leaving = player.name == ball.released_by
    before = None
    for t, place, z in track.points:
        if leaving:
            leaving = player.position.distance_to(place) < CONTROL_RADIUS_M
        elif before is None:
            if from_s <= 0.0 and player.position.distance_to(place) <= radius and z <= player_ceiling_m(player, place):
                return t, place
        elif t > from_s:
            t0, start, z0 = before
            if t0 > until_s:
                return None
            if t0 < from_s:  # il ne peut le toucher que sur la fin du pas
                share = (from_s - t0) / (t - t0)
                t0, start, z0 = from_s, start + (place - start) * share, z0 + share * (z - z0)
            segment = place - start
            if player.position.distance_to(place) <= t * top_mps + radius + segment.length():  # sinon hors d'atteinte
                hit_s = first_within_s(player, start, place, t0 - down_s, t - down_s, radius)
                hit_s = None if hit_s is None else hit_s + down_s
                for when in () if hit_s is None else (hit_s, t):  # trop haut au premier instant : le ballon a pu descendre
                    share = (when - t0) / (t - t0)
                    where = start + segment * share
                    if z0 + share * (z - z0) <= player_ceiling_m(player, where) \
                            and (when == hit_s or can_be_at(player, where, when - down_s, radius)):
                        return (when, where) if when <= until_s else None
        before = (t, place, z)
    if not track.stops:
        return None
    t, place, _ = track.points[-1]
    t = max(t, from_s, down_s + (player.position.distance_to(place) - radius) / top_mps)  # jamais avant
    while t <= until_s:
        hit_s = first_within_s(player, place, place, t - down_s, t - down_s + TRACK_STEP_S, radius)
        if hit_s is not None:
            return (hit_s + down_s, place) if hit_s + down_s <= until_s else None
        t += TRACK_STEP_S
    return None


# Point d'attaque d'un ballon aérien (ticket v2-realisme/15a1). Constantes validées au ticket 15a (27/11/2026) : marge
# d'arrivée 0 s, critère strict comme `pass_readers` ; `ARRIVAL_EPSILON_S` est une tolérance de calcul flottant, pas une
# constante produit.
AERIAL_SAMPLE_S = 0.1  # pas d'échantillonnage de la trajectoire
ARRIVAL_EPSILON_S = 1e-6


@dataclass(frozen=True)
class AerialReach:
    """Point d'attaque aérien de `aerial_attack` : le point, l'instant (s, depuis maintenant) où le bas du ballon y passe
    sous le plafond, l'instant où le joueur peut y être (temps d'arrivée commun, movement.time_to_reach_s, ticket L164b), et s'il y est à temps (`on_time`, marge
    nulle à `ARRIVAL_EPSILON_S` près). Pas à temps nulle part : le point de chute, à l'instant de la chute."""
    point: Vec2
    contact_s: float
    arrival_s: float
    on_time: bool

    @property
    def margin_s(self) -> float:
        """Avance du joueur sur le ballon au point (s) ; négative s'il n'y est pas à temps."""
        return self.contact_s - self.arrival_s


def aerial_attack(player: PlayerState, position: Vec2, velocity: Vec2, z: float, vz: float,
                  ceiling: float | None = None) -> AerialReach:
    """Point du premier vol d'un ballon en l'air (`z`, `vz`, convention de `hauteur`) où `player` peut le jouer : le
    premier instant où le bas du ballon passe sous `ceiling` (par défaut son plafond, la tête en saut :
    `portee.player_ceiling_m`) et où il peut être, au temps d'arrivée commun (movement.time_to_reach_s, ticket L164b), au plus tard quand le ballon y passe. Horizontal :
    traînée seule (`freinage.distance_after(..., airborne=True)`, ticket 14a2b) ; vertical : chute libre jusqu'au sol.
    Aucun point atteignable : le point de chute (`on_time` faux). Ticket v2-realisme/15a1 ; marge et instants exposés
    pour la sélection du 15a2 (report `fusion-sur-main/04a2`)."""
    flight = hauteur.time_to_ground(z, vz)
    speed, direction = velocity.length(), velocity.normalized()
    ceiling = player_ceiling_m(player) if ceiling is None else ceiling

    def at(t: float) -> Vec2:
        return position + direction * freinage.distance_after(speed, t, airborne=True)

    times = [i * AERIAL_SAMPLE_S for i in range(int(flight / AERIAL_SAMPLE_S) + 1)]
    back_under = first_reachable_s(z, vz, ceiling, 0.0, flight)  # instant exact où il repasse sous le plafond
    times = sorted(set(times + ([back_under] if back_under is not None else []) + [flight]))
    for t in times:
        if hauteur.height_at(z, vz, t)[0] > ceiling:
            continue  # au-dessus de lui : le ballon passe
        point = at(t)
        arrival = time_to_reach_s(player, point)
        if arrival <= t + ARRIVAL_EPSILON_S:
            return AerialReach(clamp_to_pitch(point), t, arrival, True)  # borné au terrain (ticket v2-collectif/29)
    landing = at(flight)
    return AerialReach(clamp_to_pitch(landing), flight, time_to_reach_s(player, landing), False)


def aerial_attack_point(player: PlayerState, position: Vec2, velocity: Vec2, z: float, vz: float,
                        ceiling: float | None = None) -> Vec2:
    """Point d'attaque aérien de `player` (`aerial_attack`) : le premier point du vol où il peut jouer le ballon à
    temps, sinon le point de chute."""
    return aerial_attack(player, position, velocity, z, vz, ceiling).point


class Course(NamedTuple):
    """Course d'un receveur au départ de la passe : sa place et sa vitesse à l'instant `start_s`, tenues."""
    name: str
    place: Vec2
    velocity: Vec2
    start_s: float = 0.0

    def at(self, t_s: float) -> Vec2:
        return self.place + self.velocity * t_s


class Meeting(NamedTuple):
    """Rendez-vous du receveur `name` avec le ballon : la place et le temps qui reste (s)."""
    name: str
    place: Vec2
    in_s: float


def staying_point(course: Course, elapsed_s: float, player: PlayerState, ball, rivals: list[PlayerState],
                  now_s: float = math.inf) -> Meeting | None:
    """Où le receveur prend une passe au sol en gardant sa course (ticket v2-realisme/L190c, DEC-334) : parmi les places du
    ballon qu'il peut avoir à sa portée, de là où il est, avant le premier contact possible de tout adversaire de `rivals`
    (`first_touch`, gardien compris), la plus proche de sa course au même instant, `elapsed_s` après le départ de la passe ;
    à écart égal, la plus tôt. `None` : aucune, il doit aller au ballon."""
    track, limit = ball_track(ball), math.inf
    for rival in rivals:
        hit = first_touch(rival, ball, track, limit, now_s)
        if hit is not None:
            limit = min(limit, hit[0])
    best, least_m, radius = None, math.inf, reach_radius_m(player, ball)
    for t, place, _ in track.points:
        if t >= limit:
            break
        if can_be_at(player, place, t, radius):
            apart_m = course.at(elapsed_s + t).distance_to(place)
            if apart_m < least_m - 1e-9:  # tolérance de calcul flottant
                best, least_m = Meeting(player.name, clamp_to_pitch(place), t), apart_m
    return best


def meeting(ball, players: list[PlayerState], memory, now_s: float, dt: float) -> Meeting | None:
    """Rendez-vous du receveur visé au début du pas `now_s` (`staying_point`), face aux adversaires qu'il perçoit (`memory` ;
    sans mémoire : où ils sont). `None` : pas de passe au sol en cours vers un joueur de champ, ou aucun point ne convient."""
    course = ball.receiver_course
    if course is None or ball.holder is not None or ball.receiver != course.name:
        return None
    player = next(p for p in players if p.name == course.name)
    rivals = [p for p in players if p.team != player.team]
    seen = rivals if memory is None else memory.perceived_opponents(player, rivals, now_s)
    return staying_point(course, now_s - dt - course.start_s, player, ball, seen, now_s)  # passe partie à la fin de son pas


def pace_to_meet(player: PlayerState, meet: Meeting) -> float:
    """Part de sa vitesse qu'il faut à `player` pour être au rendez-vous en même temps que le ballon."""
    return min(1.0, player.position.distance_to(meet.place) / max(meet.in_s, TRACK_STEP_S) / reachable_speed_mps(player))


def receiving_point(player: PlayerState, ball) -> Vec2:
    """Point où le receveur va chercher la passe : sur le premier vol d'un ballon en l'air, son point d'attaque aérien
    (`aerial_attack_point`, ticket v2-realisme/15a1) à hauteur de poitrine (`portee.player_body_ceiling_m` : le receveur
    que personne ne conteste amortit le ballon plutôt que de le jouer de la tête, décision du propriétaire du
    27/11/2026 ; le point sous la tête sert au ballon disputé, ticket 15a2 ; centre de coup de pied arrêté dans la
    surface, `ball.set_piece_cross` : sous la tête, option 2 du propriétaire du 28/11/2026) ; sinon (ballon
    au sol, ou après son premier contact au sol : `ball.landed`, ticket v2-hauteur-ballon/02c), son premier contact réel,
    à sa portée et au passage, celui du gardien qui sort (`first_touch`, ticket v2-realisme/L204, DEC-326) ; s'il ne peut
    le toucher nulle part, le dernier point du vol sur le terrain. Passe au sol vers un joueur de champ : son rendez-vous du
    pas s'il en a un (`ball.meeting`, il garde sa course, ticket v2-realisme/L190c). Lu par le receveur, la défense, l'attaque de la surface
    et le gardien."""
    if not ball.landed and hauteur.time_to_ground(ball.z, ball.vz) > 0.0:
        # il laisse descendre le ballon (ticket v2-realisme/43i) : à hauteur de poitrine, même si le ballon est disputé
        head = ball.head_for_receiver and player.name not in ball.let_drop
        ceiling = player_ceiling_m(player) if head else player_body_ceiling_m(player)
        return aerial_attack_point(player, ball.position, ball.velocity, ball.z, ball.vz, ceiling)
    if ball.meeting is not None and ball.meeting.name == player.name:
        return ball.meeting.place
    track = ball_track(ball)
    contact = first_touch(player, ball, track)
    return clamp_to_pitch(track.points[-1][1] if contact is None else contact[1])
