"""Rendez-vous du receveur avec une passe au sol (`format-court/03a`) : gêné, il va au premier contact (`receiving_point`) ; libre, il
laisse venir le ballon et garde sa place. Lu à chaque pas, sur les adversaires qu'il perçoit (`PerceptionMemory`), sans tirage."""

from __future__ import annotations

from collections.abc import Sequence

from v2engine.anticipation import ball_track, first_touch
from v2engine.ball_state import BallState
from v2engine.geometry import Vec2, clamp_to_pitch
from v2engine.movement import PlayerState, time_to_reach_s
from v2engine.possession import PRESSURE_RADIUS_M


def waiting_point(receiver: PlayerState, ball, opponents: Sequence[PlayerState]) -> Vec2 | None:
    """Où un receveur que personne ne gêne laisse venir une passe au sol (`format-court/03a`) : parmi les places du ballon à partir de
    son premier contact, la plus proche de lui où aucun des `opponents` ne peut être à `PRESSURE_RADIUS_M` quand le ballon y arrive.
    `None` : il va au premier contact. Un ailier libre reste donc sur son aile au lieu de rentrer chercher le ballon."""
    if receiver.poste == "GK" or ball.z > 0.0 or ball.vz > 0.0 or ball.through_pass:
        return None
    track = ball_track(ball)
    contact = first_touch(receiver, ball, track)
    if contact is None:
        return None
    best, least = None, contact[1].distance_to(receiver.position)
    for t, place, _ in track.points:
        gap = place.distance_to(receiver.position)
        if t >= contact[0] and gap < least and not any(_bothers(o, place, t) for o in opponents):
            best, least = place, gap
    return None if best is None else clamp_to_pitch(best)


def _bothers(opponent: PlayerState, place: Vec2, t: float) -> bool:
    """`opponent` peut-il être à `PRESSURE_RADIUS_M` ou moins de `place` dans `t` secondes ?"""
    way = place - opponent.position
    distance = way.length()
    return distance <= PRESSURE_RADIUS_M or time_to_reach_s(
        opponent, opponent.position + way * ((distance - PRESSURE_RADIUS_M) / distance)) <= t


def update(ball: BallState, players: list[PlayerState], now_s: float, memory=None) -> None:
    """Rendez-vous du receveur de la passe en vol, à relire à chaque pas ; aucun hors d'une passe."""
    ball.waiting = None
    if ball.holder is not None or ball.receiver is None:
        return
    receiver = next((p for p in players if p.name == ball.receiver), None)
    if receiver is None or ball.last_pass_team != receiver.team:
        return
    rivals = [p for p in players if p.team != receiver.team]
    point = waiting_point(receiver, ball, memory.perceived_opponents(receiver, rivals, now_s) if memory is not None else rivals)
    ball.waiting = None if point is None else (receiver.name, point)
