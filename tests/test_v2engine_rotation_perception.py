"""Renoncer à la passe après la rotation quand l'adversaire apparaît (ticket v2-realisme/46, R1) : la chance gardée à la
décision est celle que le porteur croyait, sur les adversaires qu'il percevait ; en se retournant, il découvre dans sa
ligne un adversaire qu'il ne voyait pas et renonce. Une passe risquée choisie en voyant le danger part toujours."""

from __future__ import annotations

from dataclasses import replace

import v2engine.match as match
from v2engine.ball_state import BallState
from v2engine.decision import LANE_CLOSED_DROP, OPEN_LANE_PROBABILITY, Action
from v2engine.geometry import Vec2
from v2engine.match import _step_ball
from tests.scenes import player


class _Memory:
    """Mémoire de perception réduite : chaque adversaire est perçu à la place donnée (sinon à sa vraie place)."""

    def __init__(self, places: dict[str, Vec2]) -> None:
        self.places = places

    def perceived_opponents(self, observer, opponents, now_s, real=None):
        return [replace(o, position=self.places.get(o.name, o.position)) for o in opponents]


def _scene(monkeypatch, cutter_seen_at: Vec2 | None):
    """Porteur face au but adverse, coéquipier dans son dos à 15 m, adversaire dans la ligne à mi-chemin (dans son dos,
    hors de son champ). `cutter_seen_at` : où le porteur croit cet adversaire (None : à sa vraie place)."""
    holder = replace(player("P", x=50.0, y=34.0), facing=Vec2(1.0, 0.0))
    behind = player("Derriere", x=35.0, y=34.0)
    cutter = player("Coupeur", "away", x=42.0, y=34.0)
    players = [holder, behind, cutter]
    monkeypatch.setattr(match, "dribble_lost", lambda *args, **kwargs: False)
    monkeypatch.setattr(match, "should_attempt_tackle", lambda *args, **kwargs: False)
    monkeypatch.setattr(match, "choose_action", lambda *args, **kwargs: Action("pass", 1.0, behind, rotation_s=0.25))
    memory = _Memory({} if cutter_seen_at is None else {"Coupeur": cutter_seen_at})
    ball = BallState(position=holder.position, velocity=Vec2(0.0, 0.0), holder=holder.name)
    _step_ball(ball, 0.1, players, 0.0, memory=memory)
    assert ball.pending is not None  # il se retourne d'abord
    monkeypatch.setattr(match, "choose_action", lambda *args, **kwargs: Action("dribble", 1.0))  # s'il redécide
    _step_ball(ball, 0.1, players, 0.3, memory=memory)
    return ball


def test_hidden_cutter_discovered_after_the_turn_drops_the_pass(monkeypatch) -> None:
    ball = _scene(monkeypatch, cutter_seen_at=Vec2(42.0, 50.0))  # cru loin de la ligne (vu il y a longtemps)
    assert ball.holder == "P" and ball.receiver is None and ball.pending is None  # il renonce et redécide


def test_cutter_seen_at_the_decision_lets_the_risky_pass_leave(monkeypatch) -> None:
    ball = _scene(monkeypatch, cutter_seen_at=None)  # perçu à sa vraie place : risque connu
    assert ball.holder is None and ball.receiver == "Derriere"  # elle part, comme avant le ticket


def test_believed_chance_is_kept_at_the_decision(monkeypatch) -> None:
    """La chance gardée pendant la rotation est celle qu'il croyait : haute si l'adversaire est cru loin, basse s'il
    est perçu dans la ligne."""
    holder = replace(player("P", x=50.0, y=34.0), facing=Vec2(1.0, 0.0))
    behind, cutter = player("Derriere", x=35.0, y=34.0), player("Coupeur", "away", x=42.0, y=34.0)
    players = [holder, behind, cutter]
    monkeypatch.setattr(match, "dribble_lost", lambda *args, **kwargs: False)
    monkeypatch.setattr(match, "should_attempt_tackle", lambda *args, **kwargs: False)
    monkeypatch.setattr(match, "choose_action", lambda *args, **kwargs: Action("pass", 1.0, behind, rotation_s=0.25))
    far = BallState(position=holder.position, velocity=Vec2(0.0, 0.0), holder=holder.name)
    _step_ball(far, 0.1, players, 0.0, memory=_Memory({"Coupeur": Vec2(42.0, 50.0)}))
    near = BallState(position=holder.position, velocity=Vec2(0.0, 0.0), holder=holder.name)
    _step_ball(near, 0.1, players, 0.0, memory=_Memory({}))
    # écart à la mesure de la ligne qui se ferme, pas de valeurs absolues (réserve A3 du ticket 46)
    assert near.pending[3] < OPEN_LANE_PROBABILITY and far.pending[3] - near.pending[3] >= LANE_CLOSED_DROP
