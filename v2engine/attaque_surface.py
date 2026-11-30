"""Attaque de la surface quand un coéquipier peut centrer (ticket v2-realisme/31b1 ; constantes et précisions validées
par le propriétaire le 30/11/2026, après les mesures des tickets 31a et 31b0 : la défense recule devant le porteur
entré dans la zone de centre, mais personne n'entre dans la surface qui s'ouvre).

Une fois par pas, avant les joueurs (comme `jeu_aerien.select_attackers`), chaque équipe désigne ses attaquants de
surface, sans tirage :
- déclenchement : un coéquipier porte le ballon dans la zone de centre (`decision.in_cross_zone`), ou y va en conduite
  (direction de conduite décidée qui le rapproche de la zone) à `APPROACH_M` ou moins, ou une passe de son équipe part
  vers un receveur dont le point de réception est dans la zone ; tenu `HOLD_S` après la fin du déclenchement, rendu
  tout de suite à la perte du ballon ou au ballon mort ; le tireur d'une touche ou d'un corner qui garde le ballon ne
  déclenche pas (décision du propriétaire du 30/11/2026 : touche ou corner joués courts vers la zone, oui ; coup franc
  excentré, oui) ;
- nombre, fixé au déclenchement : `BASE_COUNT`, ou `BASE_COUNT + 1` quand l'équipe a plus de joueurs de champ dans la
  surface adverse ou à sa lisière (`EDGE_DEPTH_M` ou moins de la ligne de but, dans la largeur de la surface) que
  l'adversaire n'a de joueurs de champ dans cette surface ;
- priorité : avant-centre (postes BU et ATT, puis SA), puis ailier du côté opposé au ballon, puis milieu offensif
  (poste MOC, puis rôles mezzala et box to box) ; dans chaque rang, le plus proche de la surface ; un poste manquant
  laisse la place au suivant ; jamais le porteur, le receveur, le gardien ni un joueur écarté pour hors-jeu. Un désigné
  garde sa place tant que le déclenchement dure et qu'il reste éligible.

Le rôle et la course sont dans `cerveau` (« attaque de la surface »), comptés à part des appelants (`CALLER_CAP`)."""

from __future__ import annotations

import math
from dataclasses import dataclass

from ligue1sim.pitch_geometry import PENALTY_AREA_DEPTH_M, PENALTY_AREA_WIDTH_M
from v2engine.anticipation import meeting_point
from v2engine.ball_state import BallState
from v2engine.decision import CROSS_ZONE_DEPTH_M, in_cross_zone
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2, in_penalty_area
from v2engine.movement import PlayerState
from v2engine.off_ball import player_call_delay_s
from v2engine.possession import BALL_FRICTION_PER_S
from v2engine.restart import CORNER, THROW_IN
from v2engine.roles import DEFAULT_ROLE

APPROACH_M = 15.0  # conduite vers la zone de centre, à cette distance ou moins
HOLD_S = 2.0  # maintien après la fin du déclenchement
BASE_COUNT = 2  # attaquants de surface ; un de plus quand l'équipe a le nombre près de la surface
EDGE_DEPTH_M = 22.0  # lisière : jusqu'à 22 m de la ligne de but, dans la largeur de la surface
BOX_INNER_MARGIN_M = 2.0  # cible provisoire (jusqu'au 31c) : 2 m à l'intérieur de la surface

STRIKER_POSTES = ("BU", "ATT")
WINGER_POSTES = ("AG", "AD")
MIDFIELD_ROLES = ("mezzala", "box to box")
OPPONENT_GOAL_X = {"home": PITCH_LENGTH_M, "away": 0.0}


@dataclass(frozen=True)
class BoxAttacker:
    """Désigné pour attaquer la surface : `team`, instant de la désignation (`since_s`, son délai d'appel court à partir de
    là), `rank` dans l'équipe, et `was_caller` s'il appelait déjà (il part sans nouveau délai)."""
    team: str
    since_s: float
    rank: int
    was_caller: bool = False


@dataclass
class BoxTrigger:
    """Déclenchement d'une équipe : début, dernier instant où il était vrai, nombre fixé à son début."""
    start_s: float
    last_s: float
    count: int


def depth(team: str, position: Vec2) -> float:
    """Distance à la ligne du but que `team` attaque."""
    return abs(OPPONENT_GOAL_X[team] - position.x)


def cross_zone_distance(team: str, position: Vec2) -> float:
    """Distance (m) à la zone de centre que `team` attaque (0 dedans) : `CROSS_ZONE_DEPTH_M` derniers mètres, hors de la
    largeur de la surface (même zone que `decision.in_cross_zone`)."""
    if in_cross_zone(position, Vec2(OPPONENT_GOAL_X[team], PITCH_WIDTH_M / 2.0)):
        return 0.0
    deep = max(0.0, depth(team, position) - CROSS_ZONE_DEPTH_M)
    wide = max(0.0, PENALTY_AREA_WIDTH_M / 2.0 - abs(position.y - PITCH_WIDTH_M / 2.0))
    return math.hypot(deep, wide)


def box_distance(team: str, position: Vec2) -> float:
    """Distance (m) à la surface que `team` attaque (0 dedans)."""
    deep = max(0.0, depth(team, position) - PENALTY_AREA_DEPTH_M)
    wide = max(0.0, abs(position.y - PITCH_WIDTH_M / 2.0) - PENALTY_AREA_WIDTH_M / 2.0)
    return math.hypot(deep, wide)


def box_target(team: str, position: Vec2) -> Vec2:
    """Point le plus proche de `position` dans la surface que `team` attaque, réduite de `BOX_INNER_MARGIN_M` de chaque
    côté (cible provisoire, jusqu'aux cibles du ticket 31c)."""
    m = BOX_INNER_MARGIN_M
    d = min(max(depth(team, position), m), PENALTY_AREA_DEPTH_M - m)
    half = PENALTY_AREA_WIDTH_M / 2.0 - m
    y = min(max(position.y, PITCH_WIDTH_M / 2.0 - half), PITCH_WIDTH_M / 2.0 + half)
    return Vec2(OPPONENT_GOAL_X[team] - d if team == "home" else d, y)


def near_box(team: str, position: Vec2) -> bool:
    """Dans la surface que `team` attaque ou à sa lisière (`EDGE_DEPTH_M` ou moins, dans la largeur de la surface)."""
    return depth(team, position) <= EDGE_DEPTH_M and abs(position.y - PITCH_WIDTH_M / 2.0) <= PENALTY_AREA_WIDTH_M / 2.0


def _reception_point(ball: BallState, receiver: PlayerState) -> Vec2:
    """Point où le receveur visé recevra la passe en cours : point de contact d'une passe en l'air (15a), sinon point de
    rencontre sur la trajectoire au sol (même calcul que son rôle de receveur)."""
    aerial = ball.aerial_attackers.get(receiver.name)
    if aerial is not None:
        return aerial.point
    return meeting_point(receiver, ball.position, ball.velocity, BALL_FRICTION_PER_S)


def triggered(team: str, ball: BallState, players: list[PlayerState]) -> bool:
    """Un coéquipier peut-il centrer, ou va-t-il le pouvoir (porteur dans la zone, conduite vers elle, passe vers elle) ?"""
    goal = Vec2(OPPONENT_GOAL_X[team], PITCH_WIDTH_M / 2.0)
    if ball.holder is not None:
        holder = next((p for p in players if p.name == ball.holder), None)
        if holder is None or holder.team != team or holder.poste == "GK" or holder.name == ball.box_restart_taker:
            return False
        if in_cross_zone(holder.position, goal):
            return True
        here = cross_zone_distance(team, holder.position)
        if ball.dribble is None or ball.dribble[0] != holder.name or here > APPROACH_M:
            return False
        return cross_zone_distance(team, ball.dribble[1]) < here  # sa conduite le rapproche de la zone
    if ball.receiver is None or ball.last_pass_team != team:
        return False
    receiver = next((p for p in players if p.name == ball.receiver), None)
    return receiver is not None and in_cross_zone(_reception_point(ball, receiver), goal)


def _possession(ball: BallState, players: list[PlayerState]) -> str | None:
    """Équipe qui a le ballon (porteur, ou passe en cours de son équipe), sinon None (ballon libre)."""
    if ball.holder is not None:
        holder = next((p for p in players if p.name == ball.holder), None)
        return holder.team if holder is not None else None
    return ball.last_pass_team if ball.receiver is not None else None


def _priority(p: PlayerState, team: str, ball: BallState, kept: bool = False) -> tuple | None:
    """Rang de priorité (plus petit = d'abord), ou None hors de la liste. Le côté de l'ailier ne compte qu'à la
    désignation : un ailier déjà désigné (`kept`) la garde quand le ballon change de côté."""
    role = p.role or DEFAULT_ROLE.get(p.poste, "")
    if p.poste in STRIKER_POSTES:
        tier = 0
    elif p.poste == "SA":
        tier = 1
    elif p.poste in WINGER_POSTES and (kept or (p.position.y - PITCH_WIDTH_M / 2.0)
                                       * (ball.position.y - PITCH_WIDTH_M / 2.0) < 0.0):
        tier = 2  # ailier du côté opposé au ballon
    elif p.poste == "MOC":
        tier = 3
    elif role in MIDFIELD_ROLES:
        tier = 4
    else:
        return None
    return (tier, box_distance(team, p.position), p.name)


def select_box_attackers(ball: BallState, players: list[PlayerState], now_s: float) -> dict[str, BoxAttacker]:
    """Désignés de chaque équipe (par nom) à `now_s` ; met à jour `ball.box_triggers`. Sans tirage."""
    from v2engine.cerveau import (
        CALLER_MEMORY_S,  # import local : `cerveau` importe ce module
    )
    previous = ball.box_attack
    if ball.restart is not None:  # tireur d'une touche ou d'un corner : il ne déclenche pas tant qu'il garde le ballon
        ball.box_restart_taker = ball.restart.taker if ball.restart.kind in (THROW_IN, CORNER) else None
    elif ball.box_restart_taker is not None and ball.holder != ball.box_restart_taker:
        ball.box_restart_taker = None
    owner = _possession(ball, players)
    chosen: dict[str, BoxAttacker] = {}
    for team in ("home", "away"):
        trigger = ball.box_triggers.get(team)
        if ball.restart is not None or (owner is not None and owner != team):
            ball.box_triggers.pop(team, None)  # ballon mort ou perdu : rendu tout de suite
            continue
        if triggered(team, ball, players):
            if trigger is None or now_s - trigger.last_s > HOLD_S:
                near = sum(1 for p in players if p.team == team and p.poste != "GK" and near_box(team, p.position))
                held = sum(1 for p in players if p.team != team and p.poste != "GK"
                           and in_penalty_area(team, p.position))
                trigger = BoxTrigger(now_s, now_s, BASE_COUNT + (1 if near > held else 0))
                ball.box_triggers[team] = trigger
            else:
                trigger.last_s = now_s
        elif trigger is None or now_s - trigger.last_s > HOLD_S:
            ball.box_triggers.pop(team, None)
            continue
        candidates = []
        for p in players:
            if p.team != team or p.poste == "GK" or p.name in (ball.holder, ball.receiver) \
                    or now_s < ball.offside_out_until.get(p.name, 0.0):
                continue
            rank = _priority(p, team, ball, p.name in previous)
            if rank is not None:
                candidates.append((p, rank))
        kept = sorted((c for c in candidates if c[0].name in previous), key=lambda c: previous[c[0].name].rank)
        fresh = sorted((c for c in candidates if c[0].name not in previous), key=lambda c: c[1])
        for p, _ in (kept + fresh)[:trigger.count]:
            rank = sum(1 for a in chosen.values() if a.team == team)
            if p.name in previous:
                chosen[p.name] = BoxAttacker(team, previous[p.name].since_s, rank, previous[p.name].was_caller)
            else:
                # il appelait déjà (choisi, délai écoulé, encore récent) : il part sans nouveau délai
                call = ball.callers.get(p.name)
                was_caller = call is not None and now_s - call[1] <= CALLER_MEMORY_S \
                    and now_s - call[0] >= player_call_delay_s(p)
                chosen[p.name] = BoxAttacker(team, now_s, rank, was_caller)
    for name in [n for n in ball.box_onside if n not in chosen]:  # tirage du hors-jeu : un par désignation
        del ball.box_onside[name]
    return chosen
