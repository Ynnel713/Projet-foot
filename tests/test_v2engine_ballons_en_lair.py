"""Lot `format-court/03d` : passe lobée par-dessus une ligne fermée, ballon piqué dans la course, retombée jugée selon la gêne du
receveur, durée de vol d'un ballon en l'air."""

from __future__ import annotations

import pytest

from tests.scenes import player
from v2engine import decision, match
from v2engine.ball_state import BallState
from v2engine.decision import LOB_GROUND_MAX, LOB_MIN_M, THROUGH_RACE_MARGIN_S, Action, evaluate_options, through_spot
from v2engine.geometry import Vec2
from v2engine.possession import IDEAL_ARRIVAL_MPS, pass_success_probability, pass_travel_s
from v2engine.trace import EventLog

GOAL = Vec2(105.0, 34.0)
BACK = [player("K", "away", 103.0, 34.0, "GK"), player("F", "away", 95.0, 5.0, "DC")]  # personne n'est hors-jeu


def _options(holder, mates, rivals, **fields):
    return evaluate_options(holder, [holder, *mates, *rivals], GOAL, None, **fields)


def _lobs(options):
    return [o for o in options if o.lob]


def test_he_lifts_the_ball_only_over_someone_and_then_it_is_his_best_way_to_that_mate() -> None:
    holder, mate = player("H", "home", 40.0, 34.0, "MC"), player("M", "home", 62.0, 34.0, "MC")
    cutter = player("X", "away", 51.0, 34.0, "MC")
    assert not _lobs(_options(holder, [mate], []))  # ligne ouverte : au sol
    options = _options(holder, [mate], [cutter])
    [lob] = _lobs(options)
    ground = next(o for o in options if o.kind == "pass" and not o.lofted)
    assert lob.lofted and not lob.cross and lob.target.name == "M" and lob.value > ground.value
    assert pass_success_probability(holder, mate, [cutter]) < LOB_GROUND_MAX


def test_no_lob_first_time_to_the_keeper_too_close_or_offside() -> None:
    holder, cutter = player("H", "home", 40.0, 34.0, "MC"), player("X", "away", 47.0, 34.0, "MC")
    near = player("M", "home", 40.0 + LOB_MIN_M - 0.5, 34.0, "MC")
    assert not _lobs(_options(holder, [near], [cutter]))
    far = player("M", "home", 40.0 + LOB_MIN_M + 0.5, 34.0, "MC")
    assert _lobs(_options(holder, [far], [cutter])) and not _lobs(_options(holder, [far], [cutter], one_touch=True))
    keeper, behind = player("G", "home", 15.0, 34.0, "GK"), player("X", "away", 28.0, 34.0, "BU")
    assert not _lobs(_options(holder, [keeper], [behind]))
    ahead, last = player("M", "home", 64.0, 34.0, "BU"), player("L", "away", 57.0, 20.0, "DC")
    goalkeeper = BACK[0]
    assert _lobs(_options(holder, [ahead], [*BACK, cutter]))
    assert not _lobs(_options(holder, [ahead], [goalkeeper, last, cutter]))  # hors-jeu évident


def test_the_landing_is_judged_on_how_tightly_the_receiver_is_marked() -> None:
    """Un receveur serré à la retombée gagne moins souvent le ballon ; il le garde quand même plus d'une fois sur deux."""
    free, tight = decision.AERIAL_WON
    assert 0.5 < tight < free < 1.0
    holder, mate = player("H", "home", 40.0, 34.0, "MC"), player("M", "home", 62.0, 34.0, "MC")
    values = []
    for gap in (1.0, 6.0, 20.0):
        rivals = [*BACK, player("D", "away", 62.0 + gap, 34.0, "DC"), player("X", "away", 51.0, 34.0, "MC")]
        values.append(_lobs(_options(holder, [mate], rivals))[0].value)
    assert values == sorted(values) and values[0] < values[2]


def test_he_chooses_the_lob_on_what_he_perceives_and_the_journal_keeps_the_real_value() -> None:
    holder, mate = player("H", "home", 40.0, 34.0, "MC"), player("M", "home", 62.0, 34.0, "MC")
    cutter, marker = player("X", "away", 51.0, 34.0, "MC"), player("D", "away", 63.0, 34.0, "DC")
    believed = player("D", "away", 90.0, 34.0, "DC")  # il croit son partenaire seul
    [lob] = _lobs(_options(holder, [mate], [*BACK, cutter, marker], seen_opponents=[*BACK, cutter, believed]))
    assert lob.seen_value > lob.value
    [seen] = _lobs(_options(holder, [mate], [*BACK, cutter, marker]))
    assert seen.seen_value is None and seen.value == pytest.approx(lob.value)


def test_a_ball_in_the_air_arrives_sooner_than_one_on_the_ground() -> None:
    for distance in (15.0, 25.0, 40.0):
        assert 0.8 < pass_travel_s(distance, lofted=True) / pass_travel_s(distance) < 0.95


def test_the_chip_waits_for_the_runner_farther_than_the_ground_pass_and_lands_softly() -> None:
    holder = player("H", "home", 50.0, 34.0, "MC")
    runner = player("R", "home", 64.0, 40.0, "BU", Pace=70, Acceleration=70)
    runner.velocity = Vec2(6.0, 0.0)
    ground, chip = (through_spot(holder, runner, [], GOAL, None, 66.0, lofted=lofted) for lofted in (False, True))
    assert chip[1] == IDEAL_ARRIVAL_MPS < ground[1]
    for spot, arrival, lofted in ((*ground, False), (*chip, True)):  # le ballon arrive avec lui ou juste avant
        assert spot.x > 66.0
        flight = pass_travel_s(holder.position.distance_to(spot), arrival_mps=arrival, lofted=lofted)
        assert through_spot(holder, runner, [player("D", "away", spot.x, spot.y, "DC")], GOAL, None, 66.0, lofted=lofted) is None
        assert flight + THROUGH_RACE_MARGIN_S < 5.0


@pytest.mark.parametrize("fields, label", [(dict(lob=True), match.PASSE_LOBEE), (dict(through=True), match.BALLON_PIQUE),
                                           (dict(), match.RELANCE_LONGUE), (dict(cross=True), match.CENTRE)])
def test_each_lifted_ball_flies_and_is_named_in_the_log(monkeypatch, fields, label) -> None:
    monkeypatch.setattr("v2engine.flux.PASSE.gauss", lambda mu, sigma: 0.0)
    holder, mate = player("H", "home", 40.0, 34.0, "MC"), player("M", "home", 65.0, 34.0, "MC")
    ball = BallState(position=holder.position, velocity=Vec2(0.0, 0.0), holder=holder.name)
    ball.log = EventLog([])
    match._execute(ball, holder, Action("pass", 1.0, mate, lofted=True, **fields), [holder, mate], [], GOAL, None, 0.0, False, None, None, False)
    assert ball.log.events[-1].detail == label and ball.vz > 3.0
