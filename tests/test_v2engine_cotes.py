"""Jeu sur les côtés (`format-court/03b`) : la gêne d'un receveur, ou du porteur qui conduit, est lue là où et quand le ballon arrive ; passes à
la vitesse des vraies."""

from __future__ import annotations

from dataclasses import replace

import pytest

from tests.scenes import player, seed_streams
from v2engine import decision
from v2engine.decision import PRESSURE_KEEP_SHARE, REACTION_S, choose_action, dribble_options, evaluate_options, pressure_on_arrival
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2
from v2engine.movement import reach_in_m
from v2engine.possession import PRESSURE_RADIUS_M, pass_accuracy_probability, pass_success_probability, pass_travel_s, pressure

GOAL = Vec2(PITCH_LENGTH_M, PITCH_WIDTH_M / 2.0)


def _p(name, x, y, team="home", poste="MC", **notes):
    return player(name, team, x, y, poste, **notes)


# --- Gêne à l'arrivée du ballon ---------------------------------------------------------------------------------------

def test_without_flight_it_is_the_pressure_of_now() -> None:
    mate = _p("R", 50.0, 34.0)
    for gap in (0.5, 2.0, 4.9, 5.1, 9.0):
        rival = [_p("D", 50.0 + gap, 34.0, "away")]
        for flight in (0.0, REACTION_S):  # il n'a pas encore réagi
            assert pressure_on_arrival(mate, rival, flight) == pytest.approx(pressure(mate, rival))


def test_it_grows_with_the_flight_by_what_the_rival_runs() -> None:
    mate, rival = _p("R", 50.0, 34.0), _p("D", 59.0, 34.0, "away")
    values = [pressure_on_arrival(mate, [rival], t) for t in (0.5, 1.0, 1.3, 1.6, 2.0, 4.0)]
    assert values == sorted(values) and values[0] == 0.0 and values[-1] == 1.0
    run = reach_in_m(rival, mate.position, 1.6 - REACTION_S)
    assert 0.0 < values[3] < 1.0 and values[3] == pytest.approx(1.0 - (9.0 - run) / PRESSURE_RADIUS_M)


def test_the_closest_in_time_counts_not_the_closest_in_metres() -> None:
    mate = _p("R", 50.0, 34.0)
    slow, fast = _p("Lent", 56.0, 34.0, "away", Pace=11, Acceleration=11), _p("Vite", 43.0, 34.0, "away", Pace=99, Acceleration=99)
    assert pressure_on_arrival(mate, [slow, fast], 1.5) == pressure_on_arrival(mate, [fast], 1.5) > pressure_on_arrival(mate, [slow], 1.5)
    assert pressure_on_arrival(mate, [], 3.0) == 0.0


# --- Ce qu'il change au choix ------------------------------------------------------------------------------------------

def _value(players, name):
    return next(o for o in evaluate_options(players[0], players, GOAL, None) if o.kind == "pass" and not o.lofted and o.target.name == name).value


def test_the_free_wide_mate_gains_on_a_central_one_about_to_be_closed_down(monkeypatch) -> None:
    """Deux partenaires libres au départ (personne à 5 m), à la même distance ; deux adversaires arrivent sur celui de l'axe."""
    players = [_p("P", 45.0, 34.0, Decisions=99, Vision=99), _p("Axe", 63.0, 34.0), _p("Aile", 45.0, 52.0), _p("Couverture", 40.0, 20.0),
               _p("D1", 69.0, 31.0, "away"), _p("D2", 69.0, 37.0, "away")]
    after = _value(players, "Aile") - _value(players, "Axe")
    monkeypatch.setattr(decision, "pressure_on_arrival", lambda mate, rivals, flight_s: pressure(mate, rivals))
    assert after > _value(players, "Aile") - _value(players, "Axe") + 1e-4


def test_a_lofted_ball_is_judged_once_where_it_lands(monkeypatch) -> None:
    """La gêne à la retombée règle la part gagnée (`AERIAL_WON`, `format-court/03d`), à l'heure du vol ; une passe en profondeur au
    sol n'en a pas."""
    seen = []
    monkeypatch.setattr(decision, "pressure_on_arrival", lambda mate, rivals, flight_s: seen.append(flight_s) or 0.0)
    players = [_p("P", 20.0, 34.0, poste="DC"), _p("Bu", 60.0, 34.0, poste="BU"), _p("D", 66.0, 34.0, "away")]
    args = (players[0], players[1], players[2:], players, "home", None, 0.0, None, 0.0, 0.0, 0.0, 0.0, False)
    decision._pass_option(*args, lofted=True)
    decision._pass_option(*args, through=True)
    decision._pass_option(*args, lofted=True, cross=True)
    assert seen == [pytest.approx(pass_travel_s(40.0, lofted=True))] and seen[0] < pass_travel_s(40.0)
    decision._pass_option(*args)
    assert seen[1:] == [pytest.approx(pass_travel_s(40.0))]


@pytest.mark.parametrize("gap", [6.0, 9.0])
def test_carrying_towards_a_rival_costs_the_same_as_passing_to_a_bothered_mate(gap, monkeypatch) -> None:
    holder = _p("P", 30.0, 34.0, poste="DC")
    rival = [_p("D", 30.0 + gap, 34.0, "away")]
    ahead = dribble_options(holder, rival, 0.0, None, 1.0)[0]
    monkeypatch.setattr(decision, "pressure_on_arrival", lambda mate, rivals, flight_s: 0.0)
    free = dribble_options(holder, rival, 0.0, None, 1.0)[0]
    assert ahead.point == free.point and ahead.value < free.value
    monkeypatch.setattr(decision, "pressure_on_arrival", lambda mate, rivals, flight_s: 1.0)
    worst = dribble_options(holder, rival, 0.0, None, 1.0)[0]
    assert worst.value < ahead.value


def test_the_weight_is_the_one_lost_balls_show_on_real_matches(monkeypatch) -> None:
    """Au contact à l'arrivée, il ne garde plus que 70 % de sa chance (`PRESSURE_KEEP_SHARE` 0,3 : 23 points sur 89 au réel, `L27a`)."""
    assert PRESSURE_KEEP_SHARE == 0.3
    players = [_p("P", 45.0, 34.0), _p("R", 60.0, 34.0)]
    kept = []
    monkeypatch.setattr(decision, "option_value", lambda holder, mode, keep, reached, lost_at: kept.append(keep) or 0.0)
    args = (players[0], players[1], [], players, "home", None, 0.0, None, 0.0, 0.0, 0.0, 0.0, False)
    for bother in (0.0, 0.5, 1.0):
        monkeypatch.setattr(decision, "pressure_on_arrival", lambda mate, rivals, flight_s: bother)
        decision._pass_option(*args)
    assert [k / kept[0] for k in kept] == pytest.approx([1.0, 0.85, 0.7])


def test_a_short_missed_pass_is_lost_more_often_than_a_long_one() -> None:
    """Table remesurée : passe imprécise non perdue 0,82 à moins de 10 m, 0,97 au-delà."""
    for length, kept in ((9.0, 0.82), (12.0, 0.97)):
        passer, mate = _p("P", 45.0, 34.0, Passing=11), _p("R", 45.0 + length, 34.0)
        accurate = pass_accuracy_probability(passer, mate, [])
        assert accurate < 0.9 and pass_success_probability(passer, mate, []) == pytest.approx(accurate * (1 - 0.014) + (1 - accurate) * kept)


def test_the_carry_is_judged_where_and_when_he_arrives(monkeypatch) -> None:
    calls = []
    real = decision.pressure_on_arrival
    monkeypatch.setattr(decision, "pressure_on_arrival", lambda mate, rivals, flight_s: calls.append((mate.position, flight_s)) or real(mate, rivals, flight_s))
    holder = _p("P", 30.0, 34.0)
    options = dribble_options(holder, [_p("D", 60.0, 34.0, "away")], 0.0, None, 1.0)
    assert [c[0] for c in calls] == [o.point for o in options]
    speed = decision.max_speed_mps(holder.pace) * decision.dribble_speed_factor(holder, 0.0)
    assert all(t == pytest.approx(holder.position.distance_to(where) / speed) for where, t in calls)


def test_a_centre_back_carries_less_when_a_rival_can_close_him_down() -> None:
    def carries(x):
        players = [_p("DC", 30.0, 34.0, poste="DC", Decisions=99), _p("L", 28.0, 14.0, poste="LB"), _p("X", x, 34.0, "away", "BU")]
        n = 0
        for seed in range(200):
            seed_streams(seed)
            n += choose_action(players[0], players, GOAL, None).kind == "dribble"
        return n
    assert carries(42.0) < carries(75.0)


# --- Vitesse des passes ------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("length, real", [(12.5, 9.7), (17.5, 11.1), (22.5, 12.0), (27.5, 12.7), (32.5, 12.7)])
def test_ground_passes_roll_at_the_speed_of_real_ones(length, real) -> None:
    """Médianes de 20 vrais matchs SkillCorner, `03b-vitesse-passes.log`."""
    assert length / pass_travel_s(length) == pytest.approx(real, abs=0.5)
