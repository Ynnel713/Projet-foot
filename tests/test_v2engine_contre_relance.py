"""Contre au départ d'une relance (ticket v2-collectif/15e2b) : R1, une relance lâchée des mains par le gardien n'est
touchée par aucun adversaire à moins de `HANDS_RELEASE_PROTECTED_M` de son point de lâcher (Loi 12) ; R2, la décision
compte le contre d'un adversaire placé devant la frappe dans la valeur d'une relance longue en l'air. La physique du
contre au pied ne change pas."""

from __future__ import annotations

import math
import random

import pytest

from tests.scenes import player
from v2engine import match
from v2engine.ball_state import BallState
from v2engine.decision import (LAUNCH_BLOCK_CONE_DEG, LAUNCH_BLOCK_M, LAUNCH_BLOCK_PROBABILITY, Action,
                               evaluate_options, launch_blocked)
from v2engine.flux import seed_streams
from v2engine.geometry import Vec2
from v2engine.match import HANDS_RELEASE_PROTECTED_M, _step_ball
from v2engine.trace import EventLog


def test_the_constants() -> None:
    assert HANDS_RELEASE_PROTECTED_M == 2.0
    assert (LAUNCH_BLOCK_M, LAUNCH_BLOCK_CONE_DEG, LAUNCH_BLOCK_PROBABILITY) == (2.0, 30.0, 0.9)


def _first_toucher(monkeypatch, in_hands: bool, distance_m: float = 0.5, angle_deg: float = 0.0,
                   lofted: bool = True) -> str | None:
    """Le gardien (10, 34) relance vers un avant-centre à 40 m ; un adversaire est à `distance_m`, à `angle_deg` de
    l'axe de la frappe. Premier joueur autre que le gardien à toucher le ballon."""
    random.seed(3)
    seed_streams(3)
    keeper = player("G", "home", 10.0, 34.0, "GK")
    keeper.in_hands = in_hands
    target = player("BU", "home", 50.0, 34.0, "BU")
    a = math.radians(angle_deg)
    rival = player("Pr", "away", 10.0 + distance_m * math.cos(a), 34.0 + distance_m * math.sin(a), "BU")
    players = [keeper, target, rival]
    ball = BallState(position=keeper.position, velocity=Vec2(0.0, 0.0), holder="G")
    ball.log = EventLog([])
    monkeypatch.setattr(match, "should_attempt_tackle", lambda *args, **kwargs: False)
    monkeypatch.setattr(match, "choose_action", lambda *args, **kwargs: Action("pass", 1.0, target, lofted=lofted))
    for i in range(60):
        _step_ball(ball, 0.1, players, i * 0.1)
        if ball.last_toucher not in (None, "G"):
            return ball.last_toucher
    return None


def test_a_release_from_the_hands_is_not_blocked(monkeypatch) -> None:
    assert _first_toucher(monkeypatch, in_hands=True) != "Pr"  # relance au pied depuis les mains
    assert _first_toucher(monkeypatch, in_hands=True, lofted=False) != "Pr"  # relance à la main, au sol


def test_a_kick_from_the_feet_can_still_be_blocked(monkeypatch) -> None:
    assert _first_toucher(monkeypatch, in_hands=False) == "Pr"  # physique du contre inchangée
    assert _first_toucher(monkeypatch, in_hands=False, distance_m=1.0) == "Pr"


def test_the_hands_release_is_only_protected_near_its_point() -> None:
    ball = BallState(position=Vec2(10.0, 34.0), velocity=Vec2(20.0, 0.0))
    ball.hands_release = ("home", Vec2(10.0, 34.0))
    rival = player("Pr", "away", 10.2, 34.0, "BU")
    assert match._ball_contacts(Vec2(10.0, 34.0), Vec2(12.0, 34.0), 0.1, [rival], ball) == []
    far = player("Pr", "away", 12.6, 34.0, "BU")
    assert match._ball_contacts(Vec2(12.0, 34.0), Vec2(14.0, 34.0), 0.1, [far], ball)  # au-delà de 2 m : touché


def test_launch_blocked_reads_distance_angle_and_hands() -> None:
    keeper = player("G", "home", 10.0, 34.0, "GK")
    aim = Vec2(50.0, 34.0)
    front = player("Pr", "away", 11.0, 34.0, "BU")
    assert launch_blocked(keeper, aim, [front])
    assert launch_blocked(keeper, aim, [player("Pr", "away", 11.5, 34.8, "BU")])  # 28° de l'axe, 1,7 m
    assert not launch_blocked(keeper, aim, [player("Pr", "away", 11.0, 35.0, "BU")])  # 45° de l'axe
    assert not launch_blocked(keeper, aim, [player("Pr", "away", 9.0, 34.0, "BU")])  # derrière
    assert not launch_blocked(keeper, aim, [player("Pr", "away", 12.5, 34.0, "BU")])  # à 2,5 m
    keeper.in_hands = True
    assert not launch_blocked(keeper, aim, [front])  # ballon en main : Loi 12


def _long_value(rival_x: float) -> float:
    keeper = player("G", "home", 10.0, 34.0, "GK")
    target = player("BU", "home", 50.0, 34.0, "BU")
    rival = player("Pr", "away", rival_x, 34.0, "BU")
    options = evaluate_options(keeper, [keeper, target, rival], Vec2(105.0, 34.0), None, build_up=True)
    return next(o.value for o in options if o.kind == "pass" and getattr(o, "lofted", False) and o.target is target)


def test_the_decision_counts_a_block_in_front_of_the_kick(monkeypatch) -> None:
    """Réussite × (1 − 0,9) devant la frappe : la valeur (qui compte aussi le danger du ballon perdu) baisse ; derrière
    le porteur, rien ne change par rapport à la même scène sans le contre (`launch_blocked` neutralisé)."""
    behind, front = _long_value(9.0), _long_value(11.0)
    assert front < behind - 0.01
    monkeypatch.setattr("v2engine.decision.launch_blocked", lambda *args: False)
    assert _long_value(9.0) == pytest.approx(behind)
    assert _long_value(11.0) > front + 0.01
