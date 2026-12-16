"""Fin de la rotation (ticket v2-realisme/46, R1, repris au ticket v2-realisme/L156, repli (B), DEC-056) : le
renoncement à la ligne fermée (marge de 0,3 posée pour un volume) est retiré ; la passe décidée part, que l'adversaire
découvert dans la ligne en se retournant ait été vu ou non à la décision. Défaut rendu (passes jouées dans une ligne
fermée), corrigé à la cause en phase 4 : redécider sur ce qu'il voit."""

from __future__ import annotations

from dataclasses import replace

import v2engine.match as match
from v2engine.ball_state import BallState
from v2engine.decision import Action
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
    assert ball.pending is not None and len(ball.pending) == 3  # il se retourne d'abord ; plus de chance gardée
    calls = []
    monkeypatch.setattr(match, "choose_action", lambda *args, **kwargs: calls.append(1) or Action("dribble", 1.0))
    _step_ball(ball, 0.1, players, 0.3, memory=memory)
    return ball, calls


def test_hidden_cutter_discovered_after_the_turn_no_longer_drops_the_pass(monkeypatch) -> None:
    ball, calls = _scene(monkeypatch, cutter_seen_at=Vec2(42.0, 50.0))  # cru loin de la ligne (vu il y a longtemps)
    assert ball.holder is None and ball.receiver == "Derriere" and not calls  # elle part, sans redécision


def test_cutter_seen_at_the_decision_lets_the_risky_pass_leave(monkeypatch) -> None:
    ball, calls = _scene(monkeypatch, cutter_seen_at=None)  # perçu à sa vraie place : risque connu
    assert ball.holder is None and ball.receiver == "Derriere" and not calls  # elle part, comme avant le ticket


def test_no_chance_is_kept_for_the_end_of_the_turn(monkeypatch) -> None:
    """Remplace le test de la chance crue gardée à la décision (ticket 46) : le geste en attente ne porte plus que le
    porteur, l'action et son échéance, que l'adversaire soit cru loin ou perçu dans la ligne."""
    holder = replace(player("P", x=50.0, y=34.0), facing=Vec2(1.0, 0.0))
    behind, cutter = player("Derriere", x=35.0, y=34.0), player("Coupeur", "away", x=42.0, y=34.0)
    players = [holder, behind, cutter]
    monkeypatch.setattr(match, "dribble_lost", lambda *args, **kwargs: False)
    monkeypatch.setattr(match, "should_attempt_tackle", lambda *args, **kwargs: False)
    monkeypatch.setattr(match, "choose_action", lambda *args, **kwargs: Action("pass", 1.0, behind, rotation_s=0.25))
    for places in ({"Coupeur": Vec2(42.0, 50.0)}, {}):
        ball = BallState(position=holder.position, velocity=Vec2(0.0, 0.0), holder=holder.name)
        _step_ball(ball, 0.1, players, 0.0, memory=_Memory(places))
        assert ball.pending[0] == "P" and ball.pending[1].target.name == "Derriere" and ball.pending[2] == 0.25
        assert len(ball.pending) == 3

