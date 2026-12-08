"""Passe d'anticipation, entente passeur-receveur et mésententes (lot v2-collectif/L40b) : le porteur joue dans l'espace
derrière la ligne vers un coéquipier près de la ligne qui n'a pas lancé son appel ; le receveur lit l'intention selon
l'entente du duo, sinon il attend le ballon dans les pieds et réagit en retard."""

from __future__ import annotations

import random

import pytest

from tests.scenes import player
from v2engine import cerveau, decision, match
from v2engine.ball_state import BallState
from v2engine.contextes import CONTEXTES, LIRE_L_INTENTION, contextual_rating
from v2engine.decision import ANTICIPATION_LINE_M, Action, evaluate_options
from v2engine.entente import (MISREAD_TURN_S, NEIGHBOUR_BONUS, READ_BOUNDS, neighbours, read_probability,
                              team_automatisms, understanding_note)
from v2engine.flux import seed_streams
from v2engine.geometry import Vec2
from v2engine.match import ANTICIPATION_NON_LUE, PASSE_D_ANTICIPATION, _step_ball
from v2engine.trace import PASSE, EventLog

GOAL = Vec2(105.0, 34.0)


def test_constants_validated_by_the_owner() -> None:
    assert MISREAD_TURN_S == 0.5 and NEIGHBOUR_BONUS == 8.0 and ANTICIPATION_LINE_M == 5.0
    assert dict(LIRE_L_INTENTION.poids) == {"Anticipation": 0.4, "Off the Ball": 0.4, "Teamwork": 0.2}
    assert CONTEXTES["lire l'intention du passeur"] is LIRE_L_INTENTION
    # courbe plus raide (décision du propriétaire du 08/12/2026) : 20 % à 45, 85 % à 80, bornée entre 10 et 95 %
    assert read_probability(45.0) == pytest.approx(0.20) and read_probability(80.0) == pytest.approx(0.85)
    assert READ_BOUNDS == (0.10, 0.95)
    assert read_probability(0.0) == pytest.approx(0.10) and read_probability(120.0) == pytest.approx(0.95)


def _reader(name: str, note: int, poste: str = "BU", x: float = 78.0):
    return player(name, "home", x, 34.0, poste, Anticipation=note, Off_the_Ball=note, Teamwork=note, pace=80,
                  acceleration=80)


def test_understanding_note_weighs_receiver_team_and_neighbours() -> None:
    meneur = player("Meneur", "home", 60.0, 34.0, "MC")
    fort, faible = _reader("Fort", 90), _reader("Faible", 30)
    team = [meneur, fort, faible]
    base = contextual_rating(meneur, LIRE_L_INTENTION)  # notes par défaut de la scène
    assert team_automatisms(team) == pytest.approx((base + 90.0 + 30.0) / 3.0)
    assert team_automatisms(team + [player("G", "home", 5.0, 34.0, "GK", Anticipation=1)]) \
        == pytest.approx(team_automatisms(team))  # le gardien n'entre pas
    assert understanding_note(meneur, fort, team) == pytest.approx(0.6 * 90.0 + 0.4 * team_automatisms(team))
    assert understanding_note(meneur, fort, team) > understanding_note(meneur, faible, team)
    assert neighbours("LB", "AG") and neighbours("AD", "RB") and neighbours("MOC", "BU") and neighbours("MC", "MDC")
    assert not neighbours("LB", "AD") and not neighbours("DC", "BU")
    moc = player("Moc", "home", 60.0, 34.0, "MOC")
    assert understanding_note(moc, fort, team) == pytest.approx(understanding_note(meneur, fort, team) + NEIGHBOUR_BONUS)


def _scene(note: int = 80, receiver_x: float = 78.0):
    """Meneur à 60 m dans l'axe ; avant-centre arrêté à `receiver_x`, près de la ligne (deux centraux à 80 m, écartés)."""
    meneur = player("Meneur", "home", 60.0, 34.0, "MOC", Vision=99, Passing=80, Decisions=80)
    meneur.facing = Vec2(1.0, 0.0)
    avant = _reader("Avant", note, x=receiver_x)
    keeper = player("Gardien", "away", 103.0, 34.0, "GK")
    dc1 = player("DC1", "away", 80.0, 18.0, "DC")
    dc2 = player("DC2", "away", 80.0, 50.0, "DC")
    return meneur, avant, keeper, [meneur, avant, keeper, dc1, dc2]


@pytest.fixture
def sees_the_space(monkeypatch):
    monkeypatch.setattr(decision, "key_pass_spot_probability", lambda vision: 1.0)


def _anticipations(options):
    return [o for o in options if o.anticipation]


def test_an_anticipation_pass_is_offered_into_the_space_behind(sees_the_space) -> None:
    seed_streams(1)
    meneur, avant, keeper, players = _scene()
    found = _anticipations(evaluate_options(meneur, players, GOAL, keeper))
    assert len(found) == 1
    option = found[0]
    assert option.through and option.target.name == "Avant" and option.spot.x > 80.0  # derrière la ligne
    assert option.arrival_mps > 6.0  # dosée pour sa vitesse au point, pas pour un joueur arrêté


def test_no_anticipation_far_from_the_line_or_for_a_launched_run(sees_the_space) -> None:
    seed_streams(1)
    meneur, _, keeper, players = _scene(receiver_x=80.0 - ANTICIPATION_LINE_M - 2.0)
    assert not _anticipations(evaluate_options(meneur, players, GOAL, keeper))  # trop loin de la ligne
    meneur, _, keeper, players = _scene()
    # appel déjà lancé : passe en profondeur du L40a, pas d'anticipation
    assert not _anticipations(evaluate_options(meneur, players, GOAL, keeper, deep_runners=frozenset({"Avant"})))


def test_the_passer_values_a_well_understood_anticipation_more(sees_the_space) -> None:
    seed_streams(1)
    meneur, _, keeper, strong = _scene(note=95)
    high = _anticipations(evaluate_options(meneur, strong, GOAL, keeper))[0].value
    seed_streams(1)
    meneur, _, keeper, weak = _scene(note=25)
    low = _anticipations(evaluate_options(meneur, weak, GOAL, keeper))[0].value
    assert high > low


def _launch(monkeypatch, note: int, seed: int) -> BallState:
    random.seed(seed)
    seed_streams(seed)
    meneur, avant, _, players = _scene(note=note)
    action = Action("pass", 1.0, avant, spot=Vec2(86.0, 34.0), through=True, arrival_mps=12.0, anticipation=True)
    ball = BallState(position=meneur.position, velocity=Vec2(0.0, 0.0), holder=meneur.name)
    ball.log = EventLog([])
    monkeypatch.setattr(match, "should_attempt_tackle", lambda *args: False)
    monkeypatch.setattr(match, "choose_action", lambda *args, **kwargs: action)
    _step_ball(ball, 0.1, players, 0.0)
    return ball


def test_a_strong_understanding_reads_the_pass_far_more_often(monkeypatch) -> None:
    def misreads(note: int) -> int:
        return sum(_launch(monkeypatch, note, seed).misread is not None for seed in range(200))
    strong, weak = misreads(95), misreads(25)
    assert strong < 30 and weak > 150  # 95 % et 10 % de chances de lire (bornes)
    assert strong * 4 < weak


def test_a_misread_pass_is_traced_and_the_receiver_waits(monkeypatch) -> None:
    seed = next(s for s in range(200) if _launch(monkeypatch, 25, s).misread is not None)
    ball = _launch(monkeypatch, 25, seed)
    name, until = ball.misread
    assert name == "Avant" and until > MISREAD_TURN_S  # délai de réaction plus le temps de se retourner
    passes = [e for e in ball.log.events if e.kind == PASSE]
    assert [(e.detail, e.other) for e in passes] == [(ANTICIPATION_NON_LUE, "Avant")]
    _, avant, _, players = _scene(note=25)
    seen = cerveau.perceive(avant, ball, players)
    waiting = cerveau.decide(avant, cerveau.RECEVEUR, ball, seen, players, 0.0, None)
    assert waiting.action == "attendre le ballon dans les pieds" and "mésentente" in waiting.reason
    later = cerveau.decide(avant, cerveau.RECEVEUR, ball, seen, players, until / 60.0 + 0.01, None)
    assert later.action == "venir au ballon"  # il réagit enfin


def test_a_read_pass_is_traced_without_misunderstanding(monkeypatch) -> None:
    seed = next(s for s in range(200) if _launch(monkeypatch, 95, s).misread is None)
    ball = _launch(monkeypatch, 95, seed)
    assert [e.detail for e in ball.log.events if e.kind == PASSE] == [PASSE_D_ANTICIPATION]
