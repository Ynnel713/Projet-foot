"""Passe en profondeur, timing et passe en retrait (lot v2-collectif/L40a) : le porteur vise un appel dans le dos au
point où le coureur arrive derrière la ligne ; il lit la course avec un retard selon le contexte « timing de la passe en
profondeur » (Vision, Passing, Decisions) : en retard, il sert un coureur déjà hors-jeu ; la passe en retrait est
reconnue et tracée."""

from __future__ import annotations

import random

import pytest

from tests.scenes import player
from v2engine import decision, match
from v2engine.ball_state import BallState
from v2engine.contextes import CONTEXTES, TIMING_DE_LA_PROFONDEUR
from v2engine.decision import (THROUGH_RACE_MARGIN_S, THROUGH_READ_LAG_S, THROUGH_SPACE_M, Action, choose_action,
                               evaluate_options, race_arrival_s, through_read_lag_s)
from v2engine.flux import seed_streams
from v2engine.geometry import Vec2
from v2engine.match import PASSE_EN_PROFONDEUR, PASSE_EN_RETRAIT, _deep_runners, _step_ball
from v2engine.offside import offside_at_pass
from v2engine.possession import THROUGH_ERROR_FACTOR, pass_error_sigmas, pass_success_probability
from v2engine.trace import PASSE, EventLog

GOAL = Vec2(105.0, 34.0)
LINE_X = 80.0  # ligne défensive : les deux centraux


def test_constants_validated_by_the_owner() -> None:
    assert THROUGH_SPACE_M == 8.0 and THROUGH_RACE_MARGIN_S == 0.3
    assert THROUGH_READ_LAG_S == ((11.0, 0.5), (55.0, 0.25), (99.0, 0.05))
    assert dict(TIMING_DE_LA_PROFONDEUR.poids) == {"Vision": 0.4, "Passing": 0.3, "Decisions": 0.3}
    assert CONTEXTES["timing de la passe en profondeur"] is TIMING_DE_LA_PROFONDEUR


def test_a_ball_in_the_stride_is_less_accurate_than_a_pass_to_feet() -> None:
    """Facteur 1,5 (validé le 08/12/2026) : écarts de direction et de longueur élargis, d'autant plus en mètres que
    Passing est bas."""
    assert THROUGH_ERROR_FACTOR == 1.5
    passer, receiver = player("P", Passing=55), player("R", x=80.0)
    plain = pass_error_sigmas(passer, receiver, [])
    through = pass_error_sigmas(passer, receiver, [], through=True)
    assert through == pytest.approx((plain[0] * 1.5, plain[1] * 1.5))
    assert pass_success_probability(passer, receiver, [], through=True) < pass_success_probability(passer, receiver, [])


def test_read_lag_follows_the_timing_context() -> None:
    def lag(note: int) -> float:
        return through_read_lag_s(player("P", Vision=note, Passing=note, Decisions=note))
    assert lag(11) == pytest.approx(0.5) and lag(55) == pytest.approx(0.25) and lag(99) == pytest.approx(0.05)
    assert lag(11) > lag(55) > lag(99)


def _scene(runner_x: float = 78.0, runner_speed: float = 8.0, passing: int = 80, decisions: int = 80,
           cb_velocity: Vec2 = Vec2(0.0, 0.0)):
    """Meneur à 60 m dans l'axe ; coureur lancé vers le but, juste en deçà de la ligne (deux centraux à 80 m)."""
    meneur = player("Meneur", "home", 60.0, 34.0, "MOC", Vision=99, Passing=passing, Decisions=decisions)
    meneur.facing = Vec2(1.0, 0.0)
    coureur = player("Coureur", "home", runner_x, 31.0, "BU")
    coureur.velocity = Vec2(runner_speed, 0.0)
    keeper = player("Gardien", "away", 103.0, 34.0, "GK")
    dc1 = player("DC1", "away", LINE_X, 24.0, "DC")
    dc2 = player("DC2", "away", LINE_X, 44.0, "DC")
    for dc in (dc1, dc2):
        dc.velocity = cb_velocity
    return meneur, coureur, keeper, [meneur, coureur, keeper, dc1, dc2]


def _through(options, name: str = "Coureur"):
    return [o for o in options if o.through and o.target is not None and o.target.name == name]


@pytest.fixture
def reads_the_run(monkeypatch):
    monkeypatch.setattr(decision, "key_pass_spot_probability", lambda vision: 1.0)


def test_a_run_in_behind_is_served_in_his_stride(reads_the_run) -> None:
    seed_streams(1)
    meneur, coureur, keeper, players = _scene()
    found = _through(evaluate_options(meneur, players, GOAL, keeper, deep_runners=frozenset({"Coureur"})))
    assert len(found) == 1
    option = found[0]
    assert option.target is coureur and option.kind == "pass" and not option.lofted
    assert option.spot.x > LINE_X + 5.0  # derrière la ligne, dans sa course, pas à ses pieds
    assert abs(GOAL.x - option.spot.x) >= THROUGH_SPACE_M


def test_no_through_ball_without_a_run(reads_the_run) -> None:
    seed_streams(1)
    meneur, _, keeper, players = _scene()
    # pas d'appel dans le dos lancé : pas de passe en profondeur du L40a (la passe d'anticipation du L40b, avant l'appel,
    # est testée dans `test_v2engine_entente.py`)
    assert not [o for o in _through(evaluate_options(meneur, players, GOAL, keeper)) if not o.anticipation]


def test_no_through_ball_without_space_behind(reads_the_run) -> None:
    seed_streams(1)
    meneur, _, keeper, players = _scene(runner_x=94.0)
    keeper.position = Vec2(104.5, 34.0)
    players[3].position, players[4].position = Vec2(96.0, 24.0), Vec2(96.0, 44.0)  # ligne à 96 m
    assert not _through(evaluate_options(meneur, players, GOAL, keeper, deep_runners=frozenset({"Coureur"})))


def test_no_through_ball_when_the_defender_wins_the_race(reads_the_run) -> None:
    seed_streams(1)
    meneur, _, keeper, players = _scene(cb_velocity=Vec2(8.0, 0.0))  # centraux déjà lancés vers leur but
    players[3].position = Vec2(LINE_X, 30.0)  # l'un d'eux dans la course du coureur
    assert not _through(evaluate_options(meneur, players, GOAL, keeper, deep_runners=frozenset({"Coureur"})))


def test_a_still_defender_starts_slower_than_his_top_speed() -> None:
    """La course compte la montée en vitesse (comme le coureur) : arrêté, il met plus que distance / vitesse max."""
    defender = player("DC", "away", 80.0, 30.0, "DC")
    still = race_arrival_s(defender, Vec2(92.0, 30.0))
    defender.velocity = Vec2(8.0, 0.0)
    launched = race_arrival_s(defender, Vec2(92.0, 30.0))
    assert still > decision.arrival_s(player("DC", "away", 80.0, 30.0, "DC"), Vec2(92.0, 30.0))
    assert launched < still


def test_a_late_reader_serves_a_runner_already_offside(reads_the_run) -> None:
    """Coureur déjà 1,5 m au-delà de la ligne, lancé à 8 m/s : le passeur au timing faible le lit encore en jeu (retard
    0,3 s : 2,4 m plus tôt) et le sert ; l'arbitre siffle au départ, sur les vraies positions. Le bon passeur (0,05 s) le
    voit hors-jeu et ne le sert pas."""
    for note, served in ((11, True), (99, False)):
        seed_streams(2)
        meneur, coureur, keeper, players = _scene(runner_x=LINE_X + 1.5, passing=note, decisions=note)
        found = _through(evaluate_options(meneur, players, GOAL, keeper, deep_runners=frozenset({"Coureur"})))
        assert bool(found) is served
    opponents = [p for p in players if p.team == "away"]
    assert offside_at_pass("home", meneur.position, [coureur], opponents) == {"Coureur"}


def test_deep_runners_are_launched_runs_still_held() -> None:
    runs = {
        "Plonge": (Vec2(80.0, 30.0), 10.0, "Meneur", False, 1.0),  # appel en arc : il a plongé
        "Attend": (Vec2(80.0, 30.0), 10.0, "Meneur", True, 1.0),  # il longe encore la ligne
        "Fini": (Vec2(80.0, 30.0), 4.0, "Meneur", False, 1.0),  # appel tenu jusqu'à 4 s
        "Espace": (Vec2(70.0, 30.0), 10.0),  # appel vers un espace libre, pas dans le dos
        "Direct": (Vec2(80.0, 30.0), 10.0, "Meneur"),  # appel dans le dos sans arc
    }
    assert _deep_runners(runs, 5.0) == frozenset({"Plonge", "Direct"})
    assert _deep_runners(None, 5.0) == frozenset()


def _execute(monkeypatch, action: Action, players) -> BallState:
    random.seed(3)
    seed_streams(3)
    holder = players[0]
    ball = BallState(position=holder.position, velocity=Vec2(0.0, 0.0), holder=holder.name)
    ball.log = EventLog([])
    monkeypatch.setattr(match, "should_attempt_tackle", lambda *args: False)
    monkeypatch.setattr(match, "choose_action", lambda *args, **kwargs: action)
    _step_ball(ball, 0.1, players, 0.0)
    return ball


def test_the_through_ball_is_aimed_at_the_spot_and_traced(monkeypatch) -> None:
    meneur, coureur, _, players = _scene()
    spot = Vec2(92.0, 31.0)
    aimed_at = []
    real_launch = match.pass_launch

    def launch(passer, target, *args, **kwargs):
        aimed_at.append((target.name, target.position, target.velocity))
        return real_launch(passer, target, *args, **kwargs)
    monkeypatch.setattr(match, "pass_launch", launch)
    ball = _execute(monkeypatch, Action("pass", 1.0, coureur, spot=spot, through=True), players)
    assert aimed_at == [("Coureur", spot, Vec2(0.0, 0.0))]  # son point dans la course, pas sa position (78 m)
    assert ball.receiver == "Coureur" and ball.through_pass
    passes = [e for e in ball.log.events if e.kind == PASSE]
    assert [(e.detail, e.other) for e in passes] == [(PASSE_EN_PROFONDEUR, "Coureur")]


def test_a_backward_pass_is_traced(monkeypatch) -> None:
    meneur = player("Meneur", "home", 60.0, 34.0, "MC")
    libero = player("Libéro", "home", 50.0, 34.0, "DC")
    ball = _execute(monkeypatch, Action("pass", 1.0, libero), [meneur, libero, player("A", "away", 70.0, 34.0, "BU")])
    assert [e.detail for e in ball.log.events if e.kind == PASSE] == [PASSE_EN_RETRAIT]
    assert not ball.through_pass


def test_a_square_pass_is_not_a_backward_pass(monkeypatch) -> None:
    meneur = player("Meneur", "home", 60.0, 34.0, "MC")
    voisin = player("Voisin", "home", 58.0, 20.0, "MC")  # 2 m plus bas seulement : sous le seuil de 3 m
    ball = _execute(monkeypatch, Action("pass", 1.0, voisin), [meneur, voisin, player("A", "away", 70.0, 34.0, "BU")])
    assert [e.detail for e in ball.log.events if e.kind == PASSE] == [None]


def _backward_share(pressed: bool, draws: int = 300) -> float:
    """Part des décisions où le milieu joue en retrait vers son défenseur, avec ou sans pression à l'avant."""
    seed_streams(7)
    chosen = 0
    for _ in range(draws):
        milieu = player("Milieu", "home", 50.0, 34.0, "MC")
        milieu.facing = Vec2(1.0, 0.0)
        defenseur = player("Défenseur", "home", 38.0, 30.0, "DC")
        attaquant = player("Attaquant", "home", 66.0, 36.0, "BU")
        rivals = [player("Garde", "away", 70.0, 36.0, "DC"), player("Gardien", "away", 103.0, 34.0, "GK")]
        if pressed:  # deux adversaires au contact devant lui, un sur l'attaquant
            rivals += [player("P1", "away", 51.2, 34.5, "MC"), player("P2", "away", 52.0, 32.5, "MC"),
                       player("M1", "away", 67.0, 35.5, "DC")]
        action = choose_action(milieu, [milieu, defenseur, attaquant, *rivals], GOAL, rivals[1])
        chosen += action.kind == "pass" and action.target is not None and action.target.name == "Défenseur"
    return chosen / draws


def test_backward_pass_is_more_frequent_under_pressure_in_front() -> None:
    calm, pressed = _backward_share(False), _backward_share(True)
    assert pressed > calm + 0.15
