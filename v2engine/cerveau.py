"""Cerveau du joueur (ADR 0001, ticket v2-collectif/02) : à chaque tick, chaque joueur passe par quatre temps --
perception (ce qu'il détecte), interprétation (son rôle), décision (action, cible, intensité), puis exécution
(le mouvement et les gestes, résolus hors d'ici : `movement.step`, `possession`, `shooting`, `duel`). La sortie
est une `Intention`, seule chose que l'exécution lit, et qui est enregistrée dans la trace pour la relecture.

Premier passage : reprend à l'identique les règles de déplacement d'avant le ticket (même ordre de tirages
aléatoires, donc mêmes matchs). Les tickets suivants ajoutent des rôles et des raisons ici, pas dans la boucle
de match."""

from __future__ import annotations

import math
from dataclasses import dataclass, replace
from functools import partial

from v2engine.jeu_aerien import BALLON_AERIEN
from v2engine.anticipation import loose_ball_target, reaction_delay_s, receiving_point
from v2engine.attaque_surface import cross_coming, guard_place, staging_spot, timing_probability, zone_spot
from v2engine.ball_state import BallState
from v2engine.bloc import Bloc, holds_place, return_share
from v2engine.decision import CONTRE_ATTAQUE, DRIBBLE_REACH_M, dribble_speed_factor
from v2engine.defense import (COMPENSATION, COUVERTURE, MARQUAGE, PRESSEUR, ZONE_SURFACE,
                              DefensiveRoles, arrival_time_s, own_goal, replacement_intensity, follow_intensity,
                              end_threat_episode, leave_probability, rest_defense_count, retreat_intensity,
                              retreat_urgent)
from v2engine.condition import effective_rating
from v2engine.flux import DECISION, DEFENSE
from v2engine.gardien import FACE_A_FACE, GARDIEN, INTERVENTION, PLACEMENT, RELANCE, SORTIE
from v2engine import conduite, gardien
from v2engine.geometry import PENALTY_AREA_DEPTH_M, PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2, clamp_to_pitch
from v2engine.movement import PlayerState, max_speed_mps, reachable_speed_mps, way_to
from v2engine.couloirs import half_space, into_lane
from v2engine.off_ball import (COUNTER_RUN_DEPTH_M, RUN_INTERVAL_S, SPACE_HOLD_MAX_S, SPACE_REACHED_M,
                               HALF_SPACE_ROLES, arc_point, arc_side, choose_space, depth_run, full_lanes, holder_ready,
                               player_call_delay_s, run_intensity)
from v2engine.offside import HESITATION_INTENSITY, clamp_to_onside, hold_onside, offside_line, respects_the_line
from v2engine.possession import RECEPTION_SPEED_FACTOR, pressure
from v2engine.restart import KICKOFF, REPLACING_INTENSITY, place
from v2engine.roles import DEFAULT_ROLE
from v2engine.situation import (DEFENSE_PLACEE, DERNIER_TIERS, POSSESSION_INSTALLEE, TRANSITION_DEFENSIVE,
                                TRANSITION_OFFENSIVE)
from v2engine.transition import TransitionPlay

GOAL_CENTER_Y = PITCH_WIDTH_M / 2.0
OPPONENT_GOAL = {"home": Vec2(PITCH_LENGTH_M, GOAL_CENTER_Y), "away": Vec2(0.0, GOAL_CENTER_Y)}
# Distance en dessous de laquelle un joueur va vers le ballon plutôt que vers sa position de
# formation -- IA placeholder (D-V08), pas une vraie prise de décision.
CHASE_RADIUS_M = 15.0
# Joueur sorti du bloc (Teamwork) quand un presseur est déjà affecté au porteur : il couvre derrière lui, à cette distance
# du porteur sur l'axe porteur -> son propre but, au lieu de viser le porteur (ticket v2-realisme/11g, valeur validée par
# le propriétaire le 15/11/2026 ; chiffre réel : non trouvé).
COVER_BEHIND_PRESSER_M = 3.0

# Rôles (GLOSSARY.md) et actions.
# Rôles défensifs (presseur, couverture, marquage) : `defense.py` (ticket v2-collectif/07).
PORTEUR, APPEL, SOUTIEN, RECEVEUR, LECTURE, BALLON_LIBRE, REPLACEMENT = (
    "porteur", "appel", "soutien", "receveur visé", "lecture de passe", "ballon libre", "replacement")
# En possession, le joueur qui ne fait pas d'appel tient sa place de référence (ticket v2-realisme/02f).
TENIR = "tenir sa place"
# Qui fait un appel (ticket v2-realisme/02g ; constantes proposées par Claude, validées par délégation du propriétaire,
# chiffres réels non trouvés sauf le repère de 5,5 à 19,2 appels par 90 min selon le poste, CIES 2023) : à chaque
# instant de possession, au plus CALLER_CAP[situation] coéquipiers devant le ballon appellent, choisis parmi les rôles
# de projection (CALLER_ROLES) puis, à défaut, parmi les rôles intermédiaires (CALLER_IF_FREE) ; tous les autres
# tiennent leur place. Sans situation (tests) : tous appellent, comme avant.
CALLER_CAP = {POSSESSION_INSTALLEE: 2, DERNIER_TIERS: 3, TRANSITION_OFFENSIVE: 3}
CALLER_ROLES = frozenset({"ailier de couloir", "ailier intérieur", "piston", "meneur excentré", "second attaquant",
                          "avant-centre", "buteur axial", "milieu offensif", "mezzala", "box to box"})
CALLER_IF_FREE = frozenset({"latéral", "milieu relayeur", "meneur", "pivot"})  # le latéral : ballon du côté opposé
# Le délai d'Off the Ball ne joue qu'en construction : une contre-attaque (11) se déclenche déjà au délai de réaction.
CALL_DELAY_SITUATIONS = (POSSESSION_INSTALLEE, DERNIER_TIERS)
# Un appelant choisi garde sa place (sans nouveau délai) tant qu'il reste éligible ; absent plus d'une seconde, il est
# oublié et repasse par la sélection (réserve A2 de l'expert au 02f : pas d'alternance APPEL / TENIR).
CALLER_MEMORY_S = 1.0
CALLER_BEHIND_M = 3.0  # le ballon qui dépasse de moins de 3 m un appelant choisi ne lui retire pas son appel
# Hors-jeu sifflé : l'attaquant fautif recule le temps de la remise en jeu (ticket v2-collectif/23).
HORS_JEU = "hors-jeu"
# Transition défensive (ticket v2-collectif/10) : le joueur sans rôle devant le ballon revient dans le bloc.
REPLI = "repli"
# Ballon mort (ticket v2-collectif/29) : le preneur va jouer la remise en jeu.
REMISE = "remise en jeu"
# Attaque de la surface quand un coéquipier peut centrer (ticket v2-realisme/31b1) : désignés par
# `attaque_surface.select_box_attackers`, comptés à part des appelants (CALLER_CAP).
ATTAQUE_SURFACE = "attaque de la surface"
# Garde derrière le ballon pendant l'attaque de la surface (ticket v2-realisme/31e) : désignés par
# `attaque_surface.select_box_guard`, ils ne font pas d'appel et couvrent les attaquants adverses restés haut.
GARDE = "garde derrière le ballon"
_OFFENSIVE_ROLES = (PORTEUR, APPEL, SOUTIEN, RECEVEUR, TENIR, ATTAQUE_SURFACE, GARDE)


@dataclass(frozen=True)
class Intention:
    role: str
    action: str  # "contrôler", "conduire", "se démarquer", "venir au ballon", "couper la passe", "aller au ballon", "se replacer"
    target: Vec2
    intensity: float = 1.0  # part de la vitesse max
    mate: str | None = None  # joueur visé, le cas échéant (porteur pressé, passeur dont on coupe la passe…)
    reason: str = ""  # raison lisible, sans chiffre (stable tant que le rôle dure)
    distance_m: float | None = None  # distance utile à la raison (au ballon, au point d'interception…)
    situation: str | None = None  # situation de jeu de son équipe telle qu'il la perçoit (ticket v2-collectif/03)
    # vitesse de la cible quand elle bouge (le porteur qu'il presse ou soutient) : la loi d'arrivée de
    # `movement.step` porte alors sur la vitesse de rapprochement (ticket v2-collectif/25)
    target_velocity: Vec2 = Vec2(0.0, 0.0)
    reaction_s: float = 0.0  # délai de réaction qui borne sa vitesse d'approche (`movement.step`, ticket v2-realisme/L206)

    def explain(self) -> str:
        """Raison lisible avec sa distance (formatée à la lecture seulement : le match n'en paie pas le coût)."""
        return f"{self.reason} ({self.distance_m:.0f} m)" if self.distance_m is not None else self.reason


@dataclass(frozen=True)
class Perception:
    """Ce que le joueur détecte à cet instant."""
    holder: PlayerState | None  # porteur du ballon, s'il y en a un
    is_receiver: bool  # receveur visé de la passe en cours
    read_point: Vec2 | None  # point où couper la passe en cours, s'il l'a lue (Anticipation, `pass_readers`)
    ball_distance: float


def _aerial_read_point(player: PlayerState, ball: BallState) -> Vec2 | None:
    """Défenseur retenu sur un ballon aérien adverse (ticket v2-realisme/15a2) : il lit le ballon à son point d'attaque
    (rôle `LECTURE`), sans entrer dans `ball.readers` (son rayon de contact reste le sien)."""
    attacker = ball.aerial_attackers.get(player.name)
    if attacker is None or attacker.team == ball.last_pass_team:
        return None
    return attacker.point


def perceive(player: PlayerState, ball: BallState, players: list[PlayerState]) -> Perception:
    loose = ball.holder is None
    return Perception(
        holder=None if loose else next((p for p in players if p.name == ball.holder), None),
        is_receiver=loose and player.name == ball.receiver,
        read_point=(ball.readers.get(player.name) or _aerial_read_point(player, ball)) if loose else None,
        ball_distance=ball.position.distance_to(player.position),
    )


def nearest_of_team(player: PlayerState, ball: BallState, players: list[PlayerState]) -> bool:
    """Sur un ballon libre, le plus proche de chaque équipe y va toujours, même au-delà de CHASE_RADIUS_M.
    Calculé seulement quand le rôle en dépend (coût : une boucle sur l'équipe)."""
    return ball.holder is None and player is min(
        (p for p in players or [player] if p.team == player.team), key=lambda p: p.position.distance_to(ball.position))


def _first_to_ball(field: list[PlayerState], ball: BallState) -> tuple[str, dict[str, float]]:
    """Joueur de `field` qui arrive le premier au point du ballon (`defense.arrival_time_s` : distance, Pace,
    Acceleration ; à égalité, le nom) et le temps d'arrivée de chacun."""
    times = {p.name: arrival_time_s(p, ball.position) for p in field}
    return min(times, key=lambda name: (times[name], name)), times


def designate_chasers(ball: BallState, players: list[PlayerState]) -> dict[str, str]:
    """Chasseur désigné de chaque équipe sur un ballon libre (ticket v2-realisme/11l, lot L22), une fois par pas : le
    joueur de champ qui arrive le premier au point du ballon ; celui en place (`ball.chasers`) le reste tant qu'aucun
    coéquipier n'arrive avant lui, son propre délai de réaction compris (ticket v2-realisme/L117, Anticipation, à la
    place d'une marge fixe de 0,3 s : le chasseur en place est engagé, celui qui le déloge doit d'abord s'en rendre
    compte). Ballon tenu ou mort : aucun."""
    if ball.holder is not None or ball.restart is not None:
        return {}
    chasers: dict[str, str] = {}
    for team in ("home", "away"):
        field = [p for p in players if p.team == team and p.poste != "GK"]
        if not field:
            continue
        best, times = _first_to_ball(field, ball)
        incumbent = ball.chasers.get(team)
        challenger = next(p for p in field if p.name == best)
        held = incumbent in times and times[incumbent] <= times[best] + reaction_delay_s(challenger)
        chasers[team] = incumbent if held else best
    return chasers


def pass_holder(player: PlayerState, ball: BallState, defense: DefensiveRoles | None) -> PlayerState | None:
    """Pendant une passe ADVERSE en vol qui a un receveur, le porteur sur lequel la défense de `player` est organisée :
    le receveur à son point de réception, tel que `defense.update` l'a construit (`pressed_holder`, source unique,
    réserve A2 du ticket 09) ; sinon None. Le ballon n'est pas libre : personne ne le poursuit sans l'avoir lu (ticket
    v2-realisme/L188, DEC-213) ; il le redevient au contact (`match.py`, receveur effacé) ou s'il meurt."""
    if defense is None or ball.holder is not None or ball.receiver is None \
            or ball.last_pass_team in (None, player.team):
        return None
    holder = defense.pressed_holder
    return holder if holder is not None and holder.team != player.team else None


def nearest_field_player(player: PlayerState, ball: BallState, players: list[PlayerState]) -> bool:
    """Sur un ballon libre, le chasseur désigné de son équipe (ticket 11g) : celui de `designate_chasers` (11l), lu dans
    `ball.chasers` ; hors de la boucle du match (scènes), le premier arrivé au ballon, sans maintien. Le gardien n'en
    fait pas partie : il ne sort que s'il arrive avant l'attaquant (`gardien.race`) ; s'il comptait, un gardien proche
    qui ne sort pas laisserait le ballon sans défenseur (rejet A1 de l'expert)."""
    if player.poste == "GK" or ball.holder is not None:
        return False
    chaser = ball.chasers.get(player.team)
    if chaser is None:
        field = [p for p in players or [player] if p.team == player.team and p.poste != "GK"]
        chaser = _first_to_ball(field, ball)[0]
    return player.name == chaser


def _call_rank(p: PlayerState, ball: BallState, runs: dict, now_s: float, forward: float) -> tuple | None:
    """Rang d'un coéquipier pour l'appel (plus petit = prioritaire), ou None s'il ne peut pas appeler : d'abord le
    joueur du plan de passe (A3), puis celui dont l'appel est en cours (A2, pas d'alternance), puis les rôles de
    projection avant les rôles intermédiaires, puis le plus proche du ballon (ticket v2-realisme/02g)."""
    dist = p.position.distance_to(ball.position)
    plan = ball.plan
    if plan is not None and plan[1] == p.name and plan[0] in (ball.holder, ball.receiver):
        return (0, 0, 0, dist, p.name)
    role = p.role or DEFAULT_ROLE.get(p.poste, "")
    if role in CALLER_ROLES:
        tier = 0
    elif role in CALLER_IF_FREE:
        if role == "latéral" and ((p.position.y - GOAL_CENTER_Y) * (ball.position.y - GOAL_CENTER_Y) >= 0.0
                                  or p.team in ball.box_triggers):  # attaque de la surface : il reste (ticket 31e)
            return None
        tier = 1
    else:
        return None
    run, chosen = runs.get(p.name), ball.callers.get(p.name)
    running = run is not None and run[1] > now_s and p.position.distance_to(run[0]) > SPACE_REACHED_M
    kept = running or (chosen is not None and now_s - chosen[1] <= CALLER_MEMORY_S)
    # devant le ballon ; un appelant déjà choisi n'est évincé que s'il est resté plus de CALLER_BEHIND_M derrière lui
    if forward * (p.position.x - ball.position.x) <= (-CALLER_BEHIND_M if kept else 0.0):
        return None
    return (1, 0 if kept else 1, tier, dist, p.name)


def _runs_or_holds(player: PlayerState, ball: BallState, players: list[PlayerState], situation: str | None,
                   runs: dict | None, now_s: float) -> str:
    """Rôle du coéquipier du porteur : ATTAQUE_SURFACE s'il est désigné pour attaquer la surface (ticket
    v2-realisme/31b1), une fois son délai d'appel écoulé ; sinon APPEL s'il fait partie des CALLER_CAP[situation]
    premiers au classement de `_call_rank` (désignés exclus), et que son délai (Off the Ball, `call_delay_s`) est
    écoulé ; sinon TENIR (ticket v2-realisme/02g)."""
    guard = ball.box_guard.get(player.name)
    if guard is not None and guard.stays:  # garde derrière le ballon (ticket 31e) : pas d'appel
        ball.callers.pop(player.name, None)
        return GARDE
    box = ball.box_attack.get(player.name)
    if box is not None:  # attaque de la surface (ticket 31b1) : après son délai, sauf s'il appelait déjà
        ball.callers.pop(player.name, None)  # compté à part des appelants
        # il lit que le centre devient probable : délai de réaction d'Anticipation (ticket 31d), à la place du délai
        # d'appel d'Off the Ball
        ready = box.was_caller or situation not in CALL_DELAY_SITUATIONS \
            or now_s - box.since_s >= reaction_delay_s(player)
        return ATTAQUE_SURFACE if ready else TENIR
    # Sa situation perçue peut retarder sur la réalité (délai de réaction, `SituationTracker.perceived`) : tant qu'il croit
    # encore défendre alors que son équipe a le ballon, il suit la règle de la transition offensive.
    cap = CALLER_CAP.get(TRANSITION_OFFENSIVE if situation in (DEFENSE_PLACEE, TRANSITION_DEFENSIVE) else situation)
    if cap is None or runs is None:
        return APPEL
    forward = 1.0 if player.team == "home" else -1.0
    mine = _call_rank(player, ball, runs, now_s, forward)
    better = 0
    if mine is not None:
        for p in players:
            if (p is not player and p.team == player.team and p.poste != "GK" and p.name != ball.holder
                    and p.name != ball.receiver and p.name not in ball.box_attack  # désignés : à part (31b1)
                    and not (p.name in ball.box_guard and ball.box_guard[p.name].stays)):  # garde (31e)
                other = _call_rank(p, ball, runs, now_s, forward)
                if other is not None and other < mine:
                    better += 1
                    if better >= cap:
                        break
    if mine is None or better >= cap:
        ball.callers.pop(player.name, None)
        return TENIR
    chosen = ball.callers.get(player.name)
    since = chosen[0] if chosen is not None and now_s - chosen[1] <= CALLER_MEMORY_S else now_s
    ball.callers[player.name] = (since, now_s)
    if mine[0] == 0 or situation not in CALL_DELAY_SITUATIONS:  # plan de passe, ou contre-attaque : pas de délai
        return APPEL
    if mine[1] == 0 and not (chosen is not None and now_s - chosen[1] <= CALLER_MEMORY_S):
        return APPEL  # appel déjà en cours (sa course) : il ne repasse pas par le délai
    return APPEL if now_s - since >= player_call_delay_s(player) else TENIR


def interpret(player: PlayerState, ball: BallState, seen: Perception, runs_enabled: bool,
              players: list[PlayerState], defense: DefensiveRoles | None = None, now_s: float = 0.0,
              situation: str | None = None, runs: dict | None = None) -> str:
    """Rôle du joueur à cet instant. Avec `defense` (ticket v2-collectif/07), le joueur de champ dont l'adversaire a le
    ballon prend le rôle que son équipe lui a attribué ; sans rôle, il tient le bloc, sauf s'il le quitte (Teamwork).
    Avec `situation` (ticket v2-realisme/02f), le coéquipier du porteur appelle ou tient sa place."""
    if player.poste == "GK":  # le gardien ne passe plus par la règle générale (ticket v2-realisme/03a)
        return GARDIEN
    if player.name == ball.holder:
        return PORTEUR
    if runs_enabled and seen.holder is not None and seen.holder.team == player.team and player.poste != "GK":
        return _runs_or_holds(player, ball, players, situation, runs, now_s)
    if seen.is_receiver:
        return RECEVEUR
    # ballon aérien de son équipe : le coéquipier retenu va à son point d'attaque (ticket v2-realisme/15a2)
    if ball.holder is None and player.name in ball.aerial_attackers and ball.last_pass_team == player.team:
        return BALLON_AERIEN
    if runs_enabled and ball.holder is None and ball.receiver is not None and ball.last_pass_team == player.team \
            and player.poste != "GK":
        # passe de son équipe en l'air : il poursuit son appel, sans courir au ballon (ticket 06) ; qui appelle se
        # juge sur le ballon en vol (02f)
        return _runs_or_holds(player, ball, players, situation, runs, now_s)
    if seen.read_point is not None:
        return LECTURE
    # passe adverse en vol : le receveur, à son point de réception, tient lieu de porteur (réserve A2, ticket 09) ; avec
    # ou sans rôle attribué, le joueur suit la même branche que si le receveur avait le ballon, au lieu de poursuivre la
    # passe comme un ballon libre (ticket v2-realisme/L188, DEC-213)
    opponent = seen.holder if seen.holder is not None else pass_holder(player, ball, defense)
    if defense is not None and opponent is not None and opponent.team != player.team and player.poste != "GK":
        assigned = defense.assignments.get(player.name)
        if assigned is not None:
            return assigned.role
        distance = seen.ball_distance if seen.holder is not None else player.position.distance_to(opponent.position)
        if (distance < CHASE_RADIUS_M and not defense.resting(player, now_s)  # il souffle (ticket 08)
                and defense.leaves_the_bloc(player, now_s)):
            return PRESSEUR
        return REPLACEMENT
    if seen.ball_distance >= CHASE_RADIUS_M and not nearest_field_player(player, ball, players):
        return REPLACEMENT
    if ball.holder is None:  # un seul chasseur de champ par équipe : le plus proche ; les autres se replacent (11g)
        return BALLON_LIBRE if nearest_field_player(player, ball, players) else REPLACEMENT
    # porteur proche : un adversaire le presse ; un coéquipier sans appel (le gardien, par exemple) vient en soutien
    return SOUTIEN if seen.holder is not None and seen.holder.team == player.team else PRESSEUR


def stays_behind(player: PlayerState) -> bool:
    """Le défenseur d'équilibre dont l'appel le mènerait devant le ballon reste-t-il derrière ? Teamwork (ticket 06)."""
    return DEFENSE.random() >= leave_probability(player)


def _rest_defenders(team: list[PlayerState], holder: PlayerState, forward: float, count: int) -> list[PlayerState]:
    """Les `count` joueurs de champ les plus reculés de l'équipe, porteur exclu (ticket v2-collectif/06 ; `count` :
    `defense.rest_defense_count`, ticket v2-realisme/09g)."""
    field_players = [p for p in team if p is not holder and p.poste != "GK"]
    return sorted(field_players, key=lambda p: forward * p.position.x)[:count]


# poids de l'écart à l'adversaire au contact, contre 1 pour l'avant : collé à lui, il s'en détourne ; nul à 5 m (`pressure`)
CONTROL_AWAY_SHARE = 2.0


def control_target(player: PlayerState, players: list[PlayerState]) -> Vec2:
    """Où va un joueur de champ pendant son contrôle (`format-court/03a`) : vers l'avant, sans quitter son couloir loin du but, puis
    droit au but à la surface ; il s'écarte de l'adversaire le plus proche, d'autant plus qu'il en est gêné (`pressure`)."""
    goal = OPPONENT_GOAL[player.team]
    away = max(abs(goal.x - player.position.x), PENALTY_AREA_DEPTH_M)
    ahead = Vec2(goal.x, player.position.y + (goal.y - player.position.y) * PENALTY_AREA_DEPTH_M / away) - player.position
    way = ahead.normalized() if ahead.length() > 1e-9 else Vec2(0.0, 0.0)
    rivals = [p for p in players if p.team != player.team]
    if rivals:
        nearest = min(rivals, key=lambda p: p.position.distance_to(player.position))
        off = player.position - nearest.position
        if off.length() > 1e-9:
            way = way + off.normalized() * (CONTROL_AWAY_SHARE * pressure(player, rivals))
    return clamp_to_pitch(player.position + way * DRIBBLE_REACH_M) if way.length() > 1e-9 else player.position


def decide(player: PlayerState, role: str, ball: BallState, seen: Perception, players: list[PlayerState],
           minute: float, runs: dict[str, tuple[Vec2, float] | tuple[Vec2, float, str]] | None, situation: str | None = None,
           bloc: Bloc | None = None, defense: DefensiveRoles | None = None,
           transition: TransitionPlay | None = None) -> Intention:
    """Action, cible et intensité selon le rôle (règles d'avant le ticket v2-collectif/02 ; avec `bloc`, le
    replacement et les appels partent de la place du joueur dans le bloc, ticket v2-collectif/04 ; avec `transition`,
    l'appel dans la profondeur d'une contre-attaque, ticket v2-collectif/11)."""
    make = partial(Intention, situation=situation)  # situation perçue, portée par l'intention (ticket 03)
    if role == GARDIEN:
        return _keeper(player, ball, seen, players, minute, runs, situation, bloc, defense, transition)
    if role == PORTEUR:
        if ball.receiving:  # pendant sa réception, il avance au pas de contrôle (v2-socle/06)
            # le gardien contrôle sur place (`format-court/03h` : 995 vraies prises de balle, il avance de 0,4 m en médiane)
            aim = player.position if player.poste == "GK" else control_target(player, players)
            return make(role, "contrôler", aim, RECEPTION_SPEED_FACTOR,
                             reason="temps de réception, il lève la tête")
        if ball.pending is not None and ball.pending[0] == player.name:  # ticket v2-realisme/07e
            return make(role, "se retourner", player.position, RECEPTION_SPEED_FACTOR,
                        reason="il se retourne avant de passer ou de tirer")
        # vitesse balle au pied : la même fonction et la même gêne qu'à l'évaluation de la conduite (ticket v2-realisme/04d)
        speed = dribble_speed_factor(player, pressure(player, [p for p in players if p.team != player.team]))
        # direction choisie à sa dernière décision (ticket v2-collectif/33), sinon droit au but
        free = ball.dribble is not None and ball.dribble[0] == player.name
        aim = ball.dribble[1] if free else OPPONENT_GOAL[player.team]
        touch = ball.touch
        if touch is not None and touch.carrier == player.name:
            # ballon poussé devant lui (lot v2-realisme/L17b, ticket 04f) ; hors de portée de sa jambe, touche finie sans
            # l'avoir rejoint (il a freiné, tourné) ou ballon dépassé : droit sur le ballon qui roule
            now_s = minute * 60.0
            if player.position.distance_to(ball.position) > conduite.FOOT_REACH_M and (
                    conduite.touch_due(touch, now_s) or not conduite.behind_ball(touch, player.position, ball.position)):
                reason = "conduite vers l'espace libre" if free else "conduite vers le but"
                return make(role, "conduire", ball.position, speed, reason=reason,
                            target_velocity=conduite.ball_velocity(touch, now_s))
            if conduite.rolling(touch) and not conduite.touch_due(touch, now_s):
                # ballon qui roule : il court au rendez-vous de sa touche (son pied derrière le ballon en fin de touche), à
                # la vitesse qu'il veut balle au pied (`speed`, ticket v2-realisme/04d2 ; avant : celle de la touche, qui
                # l'empêchait d'accélérer pendant la touche), sans freiner pour y arriver ; plus rapide que la touche, il
                # rejoint le ballon plus tôt et le rejoue (`match._place_at_foot`) ; dans un virage, il tourne avec son
                # ballon. Ballon arrêté (départ) : il conduit vers son point, comme avant, et rejoue le ballon en l'atteignant
                reason = "conduite vers l'espace libre" if free else "conduite vers le but"
                wanted_mps = max_speed_mps(effective_rating(player, "Pace")) * speed
                return make(role, "conduire", conduite.meeting_point(touch), speed, reason=reason,
                            target_velocity=touch.direction * wanted_mps)
        if free:
            return make(role, "conduire", aim, speed, reason="conduite vers l'espace libre")
        return make(role, "conduire", aim, speed, reason="conduite vers le but")
    if role == APPEL:
        now_s = minute * 60.0
        # 3e terme : porteur d'un appel dans le dos (16) ; 4e : il règle sa course, appel en arc (09i) ; 5e : côté de son
        # attente, fixé au lancement de l'appel (lot L06b, réserve A1 de l'expert)
        target, next_s, *held = runs.get(player.name, (None, 0.0))
        forward = 1.0 if player.team == "home" else -1.0
        # Contre-attaque (ticket v2-collectif/11) : dès qu'il a perçu la récupération (Anticipation, délai de réaction),
        # le coéquipier devant le ballon lance un nouvel appel, dans la profondeur.
        counter = transition is not None and transition.mode.get(player.team) == CONTRE_ATTAQUE \
            and situation == TRANSITION_OFFENSIVE and forward * (player.position.x - ball.position.x) > 0.0
        launch = counter and player.name not in transition.launched
        # Plan de passe (ticket v2-collectif/14) : la suite prévue par le passeur relance son appel une fois, à la passe,
        # vers un espace où le receveur le trouve.
        plan = ball.plan
        planned_by = plan[0] if plan is not None and plan[1] == player.name \
            and plan[0] in (ball.holder, ball.receiver) else None
        relaunch = planned_by is not None and next_s - SPACE_HOLD_MAX_S < plan[2]  # appel choisi avant la passe
        # Il garde son espace jusqu'à y être (au moins RUN_INTERVAL_S), au plus SPACE_HOLD_MAX_S (ticket v2-collectif/06).
        reached = target is not None and player.position.distance_to(target) <= SPACE_REACHED_M \
            and now_s >= next_s - SPACE_HOLD_MAX_S + RUN_INTERVAL_S
        if target is None or now_s >= next_s or reached or launch or relaunch:
            opponents = [p for p in players if p.team != player.team]
            anchor = bloc.reference(player, ball.position, situation, now_s) if bloc and situation else None
            if counter:
                transition.launched.add(player.name)
                anchor = (player.home_target if anchor is None else anchor) + Vec2(forward * COUNTER_RUN_DEPTH_M, 0.0)
            mates = [p for p in players if p.team == player.team and p is not player]
            # positions des coéquipiers et espaces qu'ils visent en ce moment (appel encore en cours)
            spots = [m.position for m in mates] + [runs[m.name][0] for m in mates
                                                   if m.name in runs and runs[m.name][1] > now_s]
            passer = seen.holder if planned_by is None else next((p for p in players if p.name == planned_by), None)
            line = offside_line(player.team, ball.position, opponents)
            # Appel dans le dos (ticket v2-collectif/16), sinon un espace libre autour de sa place.
            # Un appel dans le dos lancé est tenu, sans nouveau tirage, tant qu'il reste possible.
            # L'appel tenu ne survit pas à une perte de balle : trop ancien, il est retiré au sort.
            held_for = held[0] if held and now_s - next_s <= SPACE_HOLD_MAX_S else None
            deep = line is not None and depth_run(player, anchor or player.home_target, ball.position, line, passer,
                                                  forward, spots, held_for)
            if situation == POSSESSION_INSTALLEE and bloc is not None:  # largeur (ticket v2-realisme/09b)
                hold, full = bloc.width_lane(player), full_lanes(player.team, [m.position.y for m in mates
                                                                               if m.poste != "GK"])
            else:
                hold, full = None, frozenset()
            if hold is None and situation in (POSSESSION_INSTALLEE, DERNIER_TIERS) and player.role in HALF_SPACE_ROLES:
                hold = half_space(player.team, player.home_target.y, ball.position.y)  # demi-espace (ticket 09c)
                anchor = into_lane(player.team, anchor or player.home_target, hold)  # cherché depuis son demi-espace
            target = deep or choose_space(player, opponents, forward, anchor, passer, spots, hold, full)
            # Équilibre (ticket v2-collectif/06) : en possession installée et au dernier tiers (ticket v2-realisme/09g),
            # les joueurs de champ les plus reculés, un de plus que les attaquants adverses restés haut (au moins deux,
            # au plus quatre), restent derrière le ballon, sauf l'indiscipliné qui monte quand même (Teamwork, ticket 07).
            if situation in (POSSESSION_INSTALLEE, DERNIER_TIERS) and forward * (target.x - ball.position.x) > 0.0 \
                    and player in _rest_defenders(mates + [player], seen.holder, forward,
                                                  rest_defense_count(player.team, ball.position, players)) \
                    and stays_behind(player):
                target, deep = Vec2(ball.position.x, target.y), False  # appel annulé : il n'est pas tenu
            # Hors-jeu (ticket 23) : l'attaquant règle son appel sur la ligne, d'autant plus qu'il a de l'Off the
            # Ball. Un joueur à faible Off the Ball part au-delà et se fait prendre. Un seul tirage par appel.
            if line is not None and respects_the_line(player):
                target = clamp_to_onside(player.team, target, line)
            if deep:  # appel en arc (ticket 09i) : un tirage d'Off the Ball par appel, gardé tant qu'il le tient
                timed = held[1] if held_for is not None and len(held) > 1 \
                    else DECISION.random() < timing_probability(effective_rating(player, "Off the Ball"))
                side = held[2] if held_for is not None and len(held) > 2 else arc_side(target, ball.position.y)
            runs[player.name] = (target, now_s + SPACE_HOLD_MAX_S) if not deep \
                else (target, now_s + SPACE_HOLD_MAX_S, passer.name if passer is not None else held_for, timed, side)
        mate = seen.holder.name if seen.holder is not None else ball.receiver  # passe en l'air : le receveur
        run = runs.get(player.name, ())
        deep = len(run) >= 3  # appel dans le dos tenu (3e terme)
        # vitesse selon l'urgence (ticket v2-realisme/L108a) : sprint en contre-attaque ou quand le porteur peut servir
        # l'appel dans le dos, ou que la passe en l'air est pour lui ; tenu sans porteur prêt, allure d'attente ; sinon
        # allure de soutien
        urgent = counter or (deep and (ball.receiver == player.name or (
            seen.holder is not None and holder_ready(seen.holder, ball, target))))
        waiting = deep and not urgent
        why = "appel vers un espace libre"
        # Passe en l'air vers un autre coéquipier (lot L06b, réserve A4 du L06) : il garde son point d'arc au lieu de
        # sprinter vers son point d'appel pour revenir en arrière à la réception. Une fois plongé, il ne revient plus en
        # arc pour cet appel (4e terme remis à faux, gardé tant que l'appel est tenu).
        elsewhere = seen.holder is None and ball.receiver is not None and ball.receiver != player.name
        if not counter and len(run) >= 4 and run[3] and (seen.holder is not None or elsewhere):  # appel en arc (09i)
            if seen.holder is not None and holder_ready(seen.holder, ball, target):
                why = "appel en arc : il plonge, le porteur peut jouer"
                runs[player.name] = (*run[:3], False, *run[4:])
            else:  # il longe la ligne en retrait, à allure d'appel, en attendant que le porteur soit prêt
                side = run[4] if len(run) > 4 else arc_side(target, ball.position.y)  # côté fixé au lancement
                target, urgent, waiting = arc_point(target, forward, side, player.position.x), False, False
                why = "appel en arc : il longe la ligne, le porteur n'est pas prêt" if seen.holder is not None \
                    else "appel en arc : il longe la ligne, la passe va à un autre"
        return make(role, "se démarquer", target, run_intensity(urgent, waiting), mate=mate,
                    reason=why)  # intensité selon l'urgence (ticket v2-realisme/L108a)
    if role == ATTAQUE_SURFACE:
        # Ticket v2-realisme/31b1 : vers sa zone de la surface (ticket 31c : premier poteau, second poteau, point de
        # penalty, retrait, côté du centreur), recalculée à chaque pas car la ligne recule devant lui ; ramenée à la ligne
        # du hors-jeu s'il la respecte (un tirage par désignation, Off the Ball).
        box = ball.box_attack[player.name]
        trigger = ball.box_triggers.get(player.team)
        target = zone_spot(player.team, box.zone, trigger.side if trigger is not None else 1.0)
        # Ticket 31d (Off the Ball) : qui règle sa course attend en retrait tant que le centre n'est pas encore arrivé
        # (conduite vers la zone de centre), puis attaque sa zone lancé et le reste jusqu'à la fin de sa désignation, vol du
        # centre compris (réserve A1 de l'expert) ; sinon il y va tout de suite
        waiting = box.timed and not (box.launched or cross_coming(player.team, ball, players))
        launched = box.timed and not waiting
        if waiting:
            target = staging_spot(player.team, target)
        line = offside_line(player.team, ball.position, [p for p in players if p.team != player.team])
        if line is not None:
            if player.name not in ball.box_onside:
                ball.box_onside[player.name] = respects_the_line(player)
            if ball.box_onside[player.name]:
                target = clamp_to_onside(player.team, target, line)
        if runs is not None:  # son ancien appel n'occupe plus d'espace et ne le rend pas prioritaire ensuite
            runs.pop(player.name, None)
        forward = 1.0 if player.team == "home" else -1.0
        # sprint en contre-attaque, devant le ballon seulement, comme un appel (décision du propriétaire du 30/11/2026)
        counter = transition is not None and transition.mode.get(player.team) == CONTRE_ATTAQUE \
            and situation == TRANSITION_OFFENSIVE and forward * (player.position.x - ball.position.x) > 0.0
        mate = seen.holder.name if seen.holder is not None else ball.receiver
        why = f"il règle sa course, il attend que le centre arrive ({box.zone})" if waiting else \
            f"le centre arrive, il attaque sa zone lancé ({box.zone})" if launched else \
            f"centre possible, il attaque la surface ({box.zone})"
        return make(role, "attaquer la surface", target, run_intensity(counter or launched), mate=mate,
                    reason=why, distance_m=player.position.distance_to(target))
    if role == GARDE:  # ticket v2-realisme/31e : sa place dans le bloc, derrière le ballon, côté but des attaquants restés haut
        now_s = minute * 60.0
        base = bloc.reference(player, ball.position, situation, now_s) if bloc is not None and situation is not None \
            else player.home_target
        target, covered = guard_place(player, base, ball, players)
        if covered is not None:  # il couvre comme un défenseur couvre (allure de l'attaquant suivi, ticket 18d)
            rival = next(p for p in players if p.name == covered)
            return make(role, "couvrir", target, follow_intensity(player, rival.velocity), mate=covered,
                        reason="attaque de la surface, il couvre l'attaquant resté haut",
                        distance_m=player.position.distance_to(target), target_velocity=rival.velocity)
        if target == base and bloc is not None and situation is not None:  # rien à corriger : il tient sa place (02f)
            place = bloc.replacement(player, ball.position, situation, now_s)  # loi de retour (ticket L119)
            return make(role, "tenir sa place" if holds_place(player, place) else "se replacer", place,
                        replacement_intensity(player, True) * return_share(player, place),
                        reason="attaque de la surface, il garde sa place derrière le ballon",
                        distance_m=player.position.distance_to(place))
        # place ramenée derrière le ballon ou côté but de l'adversaire le plus avancé : il y court (course sans ballon)
        return make(role, "se replacer", target, replacement_intensity(player, target == base),
                    reason="attaque de la surface, il reste derrière le ballon",
                    distance_m=player.position.distance_to(target))
    if role == TENIR:  # ticket v2-realisme/02f : même seuil de Teamwork que sans ballon (`Bloc.replacement`)
        if bloc is None or situation is None:  # sans bloc (tests unitaires) : sa place de départ
            return make(role, "se replacer", player.home_target, replacement_intensity(player, True),
                        reason="en possession, il rejoint sa place")
        # loi de retour à la place (ticket v2-realisme/L119) : allure selon l'écart, même loi que sans ballon
        place = bloc.replacement(player, ball.position, situation, minute * 60.0)
        # il n'attend pas hors-jeu (loi 11, `format-court/1.13`) : partir trop tôt est une faute d'appel, pas de place ; chacun garde son rang (1.13b)
        line = offside_line(player.team, ball.position, [p for p in players if p.team != player.team])
        if line is not None:
            place = hold_onside(player.team, place, line)
        phase = _build_up_note(bloc, player)  # phase de construction tracée (ticket v2-realisme/25b)
        holding = holds_place(player, place)
        return make(role, "tenir sa place" if holding else "se replacer", place,
                    replacement_intensity(player, True) * return_share(player, place),
                    reason=f"en possession, il {'tient' if holding else 'rejoint'} sa place dans le bloc{phase}",
                    distance_m=player.position.distance_to(place))
    if role == RECEVEUR:
        point = receiving_point(player, ball)  # point d'attaque aérien sur le premier vol (ticket v2-realisme/15a1)
        if ball.misread is not None and ball.misread[0] == player.name and minute * 60.0 < ball.misread[1]:
            # passe d'anticipation non lue (lot v2-collectif/L40b) : il l'attendait dans les pieds, réagit en retard
            return make(role, "attendre le ballon dans les pieds", player.position,
                        reason="mésentente : il attendait le ballon dans les pieds, il réagit en retard")
        if ball.through_pass:  # passe en profondeur dans sa course (lot v2-collectif/L40a), affichée à l'écran
            return make(role, "venir au ballon", point, reason="passe en profondeur dans sa course, il file vers le ballon")
        return make(role, "venir au ballon", point, reason="passe pour lui, il va à sa rencontre")
    if role == BALLON_AERIEN:
        if player.name in ball.let_drop:  # il laisse descendre (ticket v2-realisme/43i) : sous la poitrine, pas la tête
            point = receiving_point(player, ball)
            return make(role, "laisser descendre le ballon", point,
                        reason="seul sous le ballon, il le laisse descendre pour le contrôler de la poitrine",
                        distance_m=player.position.distance_to(point))
        point = ball.aerial_attackers[player.name].point
        return make(role, "attaquer le ballon", point, reason="ballon aérien de son équipe, il va à son point d'attaque",
                    distance_m=player.position.distance_to(point))
    if role == LECTURE:
        return make(role, "couper la passe", seen.read_point, reason="passe lue, il court l'intercepter",
                         distance_m=player.position.distance_to(seen.read_point))
    forward = 1.0 if player.team == "home" else -1.0
    if role == REPLACEMENT and situation == TRANSITION_DEFENSIVE and bloc is not None \
            and forward * (player.position.x - ball.position.x) > 0.0:
        # Repli (ticket v2-collectif/10) : devant le ballon à la perte, il rejoint sa place dans le bloc sans attendre
        # l'écart toléré (Teamwork), à l'allure de son Work Rate (courbe du presseur ; Teamwork retiré de l'allure au
        # ticket v2-realisme/L138b, DEC-035).
        place = bloc.target(player, ball.position, situation, minute * 60.0)
        # urgence décidée par lui, course contre la menace (ticket v2-realisme/L108b)
        urgent = retreat_urgent(player, ball, players, place, retreat_intensity(player, False), minute * 60.0)
        return make(REPLI, "se replier", place, retreat_intensity(player, urgent),
                    reason="ballon perdu, la menace va plus vite que son retour : il sprinte vers le bloc" if urgent
                    else "ballon perdu, il a le temps : il revient dans le bloc sans sprinter",
                    distance_m=player.position.distance_to(place))
    if role == REPLACEMENT:
        if bloc is None or situation is None:  # sans bloc (tests unitaires) : sa place de départ
            return make(role, "se replacer", player.home_target, replacement_intensity(player, False),
                        reason="loin du ballon, il rejoint sa place")
        # loi de retour à la place (ticket v2-realisme/L119) : allure selon l'écart, sans seuil ni point tenu
        place = bloc.replacement(player, ball.position, situation, minute * 60.0)  # ticket v2-collectif/04
        phase = _build_up_note(bloc, player)  # ticket v2-realisme/25b
        urgent = retreat_urgent(player, ball, players, place, replacement_intensity(player, False, False),
                                minute * 60.0, proportional=True)  # course contre la menace (ticket v2-realisme/L108b)
        holding = holds_place(player, place)
        return make(role, "tenir sa place" if holding else "se replacer", place,
                    replacement_intensity(player, False, urgent) * return_share(player, place),
                    reason=f"loin du ballon, il {'tient' if holding else 'rejoint'} sa place dans le bloc{phase}",
                    distance_m=player.position.distance_to(place))
    if role == BALLON_LIBRE:
        point = loose_ball_target(player, ball.position, ball.velocity)
        return make(role, "aller au ballon", point, reason="ballon libre, il va le chercher",
                         distance_m=seen.ball_distance)
    if role == SOUTIEN:
        return make(role, "aller au ballon", ball.position, mate=ball.holder, reason="soutien de son porteur",
                         distance_m=seen.ball_distance, target_velocity=seen.holder.velocity)
    assigned = defense.assignments.get(player.name) if defense is not None else None
    if role in (COUVERTURE, MARQUAGE):
        why = "couvre son presseur, entre le porteur et le but" if role == COUVERTURE else "marque un attaquant dangereux, côté but"
        return make(role, "couvrir" if role == COUVERTURE else "marquer", assigned.target,
                    follow_intensity(player, assigned.target_velocity), mate=assigned.mate,
                    reason=why, distance_m=player.position.distance_to(assigned.target),
                    target_velocity=assigned.target_velocity)
    if role == COMPENSATION:  # ticket v2-collectif/09
        return make(role, "compenser", assigned.target, mate=assigned.mate,
                    reason="comble la place laissée par un coéquipier",
                    distance_m=player.position.distance_to(assigned.target))
    if role == ZONE_SURFACE:  # ticket v2-realisme/10f
        return make(role, "tenir sa zone", assigned.target, mate=assigned.mate,
                    reason=f"ballon sur l'aile, il tient la zone du {assigned.mate}",
                    distance_m=player.position.distance_to(assigned.target))
    if role == PRESSEUR and assigned is not None:  # course orientée, à l'intensité de son Work Rate (ticket 08)
        return make(role, "presser", assigned.target, assigned.intensity, mate=assigned.mate,
                    reason="presse le porteur adverse", distance_m=seen.ball_distance,
                    target_velocity=assigned.target_velocity, reaction_s=assigned.reaction_s)
    # porteur vu, ou pendant une passe adverse en vol le receveur à son point de réception (ticket v2-realisme/L188)
    opponent = seen.holder if seen.holder is not None else pass_holder(player, ball, defense)
    if defense is not None and opponent is not None and assigned is None and player.poste != "GK":
        pressed = any(a.role == PRESSEUR and a.mate == opponent.name for a in defense.assignments.values())
        if pressed:  # un seul presseur sur le porteur (ticket 11g) : il couvre derrière le presseur affecté
            behind = own_goal(player.team) - opponent.position  # borné au but et au terrain (réserve A3)
            cover = opponent.position if behind.length() < 1e-9 else clamp_to_pitch(
                opponent.position + behind.normalized() * min(COVER_BEHIND_PRESSER_M, behind.length()))
            return make(role, "couvrir", cover, mate=opponent.name,
                        reason="quitte le bloc, couvre derrière le presseur", distance_m=seen.ball_distance,
                        target_velocity=opponent.velocity)
        why = "quitte le bloc pour aller au ballon"  # indiscipline (Teamwork, ticket v2-collectif/07)
        if seen.holder is None:  # passe adverse en vol : il va au receveur, à son point de réception, pas au ballon
            return make(role, "aller au ballon", opponent.position, mate=opponent.name,
                        reason="quitte le bloc, va au receveur de la passe adverse",
                        distance_m=player.position.distance_to(opponent.position), target_velocity=opponent.velocity)
    else:
        why = "presse le porteur adverse" if seen.holder is not None else "va au porteur"
    moving = seen.holder.velocity if seen.holder is not None else Vec2(0.0, 0.0)
    return make(role, "aller au ballon", ball.position, mate=ball.holder, reason=why, distance_m=seen.ball_distance,
                target_velocity=moving)


def _keeper_course(player: PlayerState, ball: BallState, holder: PlayerState | None, now_s: float,
                   place: Vec2) -> tuple[Vec2, float]:
    """Cible et allure du gardien vers sa place `place`, en placement comme en face-à-face (tickets L35c, 03n, L100b) :
    justesse selon Positioning, erreur gardée tant que le porteur arme, dans sa surface ; pleine allure, puis petits pas près de sa place quand le porteur arme."""
    error = gardien.placement_error(player, holder, now_s, ball.keeper_errors)
    if error.length() > 0.0:
        place = gardien.in_area(player.team, place + error)
    return place, gardien.SET_INTENSITY if gardien.sets_for_the_shot(player, holder, place) else 1.0


def _keeper(player: PlayerState, ball: BallState, seen: Perception, players: list[PlayerState], minute: float,
            runs: dict | None, situation: str | None, bloc: Bloc | None, defense: DefensiveRoles | None,
            transition: TransitionPlay | None) -> Intention:
    """Intention du gardien (ticket v2-realisme/03a) : son état (`gardien.state`) et, hors placement, le geste de la règle
    générale correspondante (porteur, receveur visé, passe lue) ; sur un ballon libre, sa propre course (`gardien.race`). Il ne presse plus et ne vient plus en soutien."""
    # ticket 03d : la passe de son équipe en vol n'est pas un ballon libre pour lui (son receveur va la prendre)
    own_pass = ball.receiver is not None and ball.last_pass_team == player.team
    # ticket 03k : un tir en vol (qui entre ou à côté) ne peut pas être pris, le gardien garde sa place pour l'arrêt.
    # Ticket L101 : il se pose la question sur tout ballon libre, où qu'il soit, une fois la passe adverse lue (Anticipation)
    seen_pass = gardien.has_read_pass(player, ball, minute * 60.0)
    reach = ball.holder is None and not own_pass and not ball.shot_in_flight and seen_pass
    # ticket v2-realisme/03d : sort-il avant l'attaquant ? Ticket L35b : déjà sorti, il ne renonce que s'il est clairement battu
    engaged = player.name in ball.keeper_rushes
    course = gardien.race(player, ball, players, engaged, now_s=minute * 60.0) if reach else None
    # ticket v2-attributs-restants/03b3b : sur un ballon que la course lui refuse, l'excentrique tente parfois sa chance
    whim = course is not None and not course.rush and gardien.whim(player, course, ball)
    if course is None:
        ball.keeper_whims.pop(player.name, None)  # fin de l'action : le prochain ballon libre aura son propre tirage
    one_on_one = gardien.face_to_face(player, seen.holder, players)  # ticket v2-realisme/03e : un attaquant seul face à lui
    state = gardien.state(player, ball, seen.is_receiver, seen.read_point is not None,
                          course is not None and (course.rush or whim), one_on_one)
    if state == SORTIE and course.rush:  # ticket L35b : sortie engagée, gardée jusqu'à la fin de l'action ou au renoncement
        ball.keeper_rushes.add(player.name)
    else:
        ball.keeper_rushes.discard(player.name)
    inner = {RELANCE: PORTEUR, INTERVENTION: RECEVEUR if seen.is_receiver else LECTURE}.get(state)
    line = bloc.lines.get(player.team) if bloc else None  # ligne du bloc à l'instant même, sans retard (ticket 03c)
    flight = ball.shot_flight
    if flight is not None and flight.team != player.team and flight.keeper_from is not None:
        # Réserve A1 du 05b (ticket v2-realisme/05h) : pendant le vol, il reste sur ses appuis de la frappe ; l'arrêt se
        # joue sur sa portée (`shooting.keeper_reach_m`), son déplacement n'est pas compté deux fois.
        if flight.keeper_moves_s > 0.0:  # il recule sur une frappe qui le loberait (`match._falls_back`)
            return Intention(GARDIEN, "se replacer", flight.keeper_from if flight.elapsed_s >= flight.keeper_moves_s else player.position,
                             reason=f"{PLACEMENT} : tir en vol : il recule vers sa ligne, la frappe passerait au-dessus de lui",
                             situation=situation)
        return Intention(GARDIEN, "se replacer", flight.keeper_from,
                         reason=f"{PLACEMENT} : tir en vol : il reste sur ses appuis de la frappe, l'arrêt se joue sur sa portée",
                         situation=situation)
    if state == FACE_A_FACE:  # ticket L100b : place plus sortie, mais même allure et même justesse qu'en placement
        depth = gardien.face_depth(ball.position.distance_to(gardien.own_goal(player.team)))
        place, intensity = _keeper_course(player, ball, seen.holder, minute * 60.0,
                                          gardien.bisector_point(player, ball.position, line, depth))
        why = "il va sur la bissectrice fermer l'angle" + (
            ", sur ses appuis : le porteur arme" if intensity < 1.0 else "")
        return Intention(GARDIEN, "fermer l'angle", place, intensity, reason=f"{FACE_A_FACE} : {why}", situation=situation)
    if inner is None and state != SORTIE:  # PLACEMENT
        why = "il se place sur la bissectrice ballon-poteaux"
        if ball.shot_in_flight:
            why = "tir en vol : il garde sa place pour l'arrêt, le ballon ne peut pas être pris"
        if course is not None:  # ballon libre à sa portée, mais il ne sort pas : trop loin de son but, ou l'adversaire arrive avant
            if course.point.distance_to(gardien.own_goal(player.team)) > gardien.rush_max_from_goal_m(gardien.rushing_out(player)):
                why = "le ballon est trop loin de son but, il garde sa place"
            elif math.isinf(course.keeper_s):
                why = "le ballon ne passe pas à sa portée, il garde sa place"
            elif course.mate_first:  # ticket v2-realisme/L101
                why = "un partenaire arrive avant lui, il garde sa place"
            else:
                why = f"l'adversaire arrive avant lui ({course.rival_s:.1f} s contre {course.keeper_s:.1f} s), il garde sa place"
        # ticket v2-realisme/03n (lot L35) : passe d'approche lue, puis appuis posés quand le porteur arme
        anchor = None if ball.shot_in_flight else gardien.approach_anchor(player, ball, players)
        if anchor is not None and not engaged:  # déjà sorti : la raison garde la course qu'il abandonne
            why = "passe vers un receveur en position de tir : il prend déjà la bissectrice du point de réception"
        place = gardien.placement(player, ball.position if anchor is None else anchor, line)
        place, intensity = _keeper_course(player, ball, seen.holder, minute * 60.0, place)
        if intensity < 1.0:
            why += ", sur ses appuis : le porteur arme"
        return Intention(GARDIEN, "se replacer", place, intensity, reason=f"{PLACEMENT} : {why}", situation=situation)
    if state == SORTIE:  # il court là où il touchera le ballon (ticket L101) ; décision tracée avec les temps d'arrivée
        target, running = course.point, Vec2(0.0, 0.0)
        if course.passing:  # lancé, sans freiner, son élan de côté compensé : la course que suppose `race`
            way = way_to(player, course.point, course.keeper_s)
            target, running = player.position + way, way.normalized() * reachable_speed_mps(player)
        rival = "aucun adversaire avant lui" if math.isinf(course.rival_s) else f"l'adversaire en {course.rival_s:.1f} s"
        why = (f"ballon libre, il va le prendre (il arrive en {course.keeper_s:.1f} s, {rival}"
               f"{', sortie inattendue : il tente sa chance' if whim else ''})")
        return Intention(GARDIEN, "aller au ballon", target, reason=f"{SORTIE} : {why}", distance_m=seen.ball_distance,
                         situation=situation, target_velocity=running)
    moved = decide(player, inner, ball, seen, players, minute, runs, situation, bloc, defense, transition)
    return replace(moved, role=GARDIEN, reason=f"{state} : {moved.reason}")


def _build_up_note(bloc: Bloc | None, player: PlayerState) -> str:
    """Mention de la phase de construction dans la raison (ticket v2-realisme/25b) : sa place de référence en dépend."""
    return " (construction)" if bloc is not None and bloc.in_build_up(player.team) else ""


def think(player: PlayerState, ball: BallState, players: list[PlayerState], minute: float,
          runs: dict[str, tuple[Vec2, float] | tuple[Vec2, float, str]] | None, situation: str | None = None, bloc: Bloc | None = None,
          defense: DefensiveRoles | None = None, transition: TransitionPlay | None = None,
          previous: Intention | None = None, scanning: bool = False) -> Intention:
    """Perception, interprétation, décision : l'intention du joueur à cet instant. `situation` : situation de jeu
    perçue (ticket v2-collectif/03) ; avec `bloc`, elle donne la forme du bloc où il se replace (ticket 04) ; avec
    `defense`, les rôles défensifs attribués par son équipe (ticket 07) ; `previous` : son intention au tick
    précédent (ticket 10). `scanning` : il tourne la tête (scan, ticket v2-realisme/08c) ; en défense d'un ballon tenu, il
    ne suit plus le ballon le temps du scan et garde son intention précédente (ticket v2-realisme/08e), sauf le gardien."""
    now_s = minute * 60.0
    end_threat_episode(player, ball, players)  # son équipe a le ballon : lecture de la menace oubliée (ticket L108b)
    if ball.restart is not None:
        # Ballon mort (ticket v2-collectif/29) : le preneur va au point de remise, les autres se replacent en trottinant
        # (place dans le bloc ; à l'engagement, place de départ dans leur camp), à distance réglementaire.
        restart = ball.restart
        if player.name == restart.taker:
            return Intention(REMISE, "aller tirer la remise", restart.spot, REPLACING_INTENSITY,
                             reason=f"{restart.kind} pour son équipe, il la joue", situation=situation)
        wanted = player.home_target if restart.kind == KICKOFF or bloc is None or situation is None \
            else bloc.target(player, restart.spot, situation, now_s)
        phase = _build_up_note(bloc, player) if restart.kind != KICKOFF else ""  # ticket v2-realisme/25b
        return Intention(REPLACEMENT, "se replacer", place(player, restart, wanted), REPLACING_INTENSITY,
                         reason=f"ballon mort ({restart.kind}), il se replace{phase}", situation=situation)
    if now_s < ball.offside_out_until.get(player.name, 0.0):
        # Hors-jeu sifflé (ticket v2-collectif/23) : l'attaquant fautif recule le temps que la défense se replace.
        return Intention(HORS_JEU, "reculer", player.home_target, HESITATION_INTENSITY,
                         reason="hors-jeu sifflé, il recule vers sa place", situation=situation)
    seen = perceive(player, ball, players)
    if scanning and player.poste != "GK" and previous is not None and seen.holder is not None \
            and seen.holder.team != player.team:
        return previous  # tête tournée : le ballon n'est pas suivi pendant ce tour de tête (08e) ; pas le gardien
    # Réaction à la perte (ticket v2-collectif/10) : tant qu'il ne l'a pas perçue (délai de réaction d'Anticipation,
    # `SituationTracker.perceived`), il poursuit son action offensive.
    if previous is not None and previous.role in _OFFENSIVE_ROLES \
            and situation not in (None, DEFENSE_PLACEE, TRANSITION_DEFENSIVE) \
            and seen.holder is not None and seen.holder.team != player.team:
        return previous
    role = interpret(player, ball, seen, runs is not None, players, defense, now_s, situation, runs)
    intention = decide(player, role, ball, seen, players, minute, runs, situation, bloc, defense, transition)
    if now_s < ball.hesitation.get(player.name, 0.0):
        # « Play the whistle » : le défenseur qui a vu le drapeau lève la main et attend, sans s'arrêter de jouer.
        return replace(intention, intensity=min(intention.intensity, HESITATION_INTENSITY),
                       reason="il lève la main, il attend le sifflet")
    return intention
