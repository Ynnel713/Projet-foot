"""Centre vers les coureurs qui arrivent (ticket v2-realisme/43g) : le centreur compte aussi comme cible un attaquant de
surface désigné encore hors de la surface, à son point de réception, s'il l'atteint en 2 s et si sa Vision lit la
course ; le centre vise alors ce point. Un coéquipier immobile hors de la surface n'est toujours pas une cible."""

from __future__ import annotations

import random

import pytest

from tests.scenes import player
from v2engine import attaque_surface, decision, match
from v2engine.attaque_surface import BoxAttacker, BoxTrigger, reception_spots, zone_spot
from v2engine.ball_state import BallState
from v2engine.decision import CROSS_RUNNER_HORIZON_S, Action, evaluate_options
from v2engine.flux import seed_streams
from v2engine.geometry import Vec2
from v2engine.match import _step_ball
from v2engine.movement import accel_tau_s, distance_covered_m, max_speed_mps
from v2engine.trace import EventLog

GOAL = Vec2(105.0, 34.0)
SPOT = Vec2(94.0, 34.0)  # point de penalty (11 m), dans la surface (qui commence à 88,5 m)


def test_constant_validated_by_the_owner() -> None:
    assert CROSS_RUNNER_HORIZON_S == 2.0


def _scene(runner_x: float = 88.0):
    """Ailier dans la zone de centre ; coureur en attente 6 m en retrait du point de penalty, hors de la surface."""
    ailier = player("Ailier", "home", 96.0, 7.0, "AD", Crossing=80, Vision=99)
    coureur = player("Coureur", "home", runner_x, 34.0, "BU")
    keeper = player("Gardien", "away", 103.5, 34.0, "GK")
    rivals = [player("DC", "away", 99.0, 38.0, "DC"), player("C1", "away", 95.0, 15.0, "DC"),
              player("C2", "away", 94.5, 24.0, "DC")]
    return ailier, coureur, keeper, [ailier, coureur, keeper, *rivals]


def _crosses_to(options, name: str):
    return [o for o in options if o.cross and o.target is not None and o.target.name == name]


def test_a_waiting_runner_outside_the_box_is_a_cross_target_at_his_spot(monkeypatch) -> None:
    seed_streams(1)
    monkeypatch.setattr(decision, "key_pass_spot_probability", lambda vision: 1.0)  # il lit la course
    ailier, coureur, keeper, players = _scene()
    found = _crosses_to(evaluate_options(ailier, players, GOAL, keeper, box_runners={"Coureur": SPOT}), "Coureur")
    assert len(found) == 1
    assert found[0].target is coureur and found[0].spot == SPOT  # visé à son point, receveur réel


def test_a_still_mate_outside_the_box_is_not_a_target() -> None:
    seed_streams(1)
    ailier, _, keeper, players = _scene()
    assert not _crosses_to(evaluate_options(ailier, players, GOAL, keeper), "Coureur")  # pas désigné


def test_a_runner_too_far_from_his_spot_is_not_a_target(monkeypatch) -> None:
    seed_streams(1)
    monkeypatch.setattr(decision, "key_pass_spot_probability", lambda vision: 1.0)
    ailier, _, keeper, players = _scene(runner_x=60.0)  # 34 m de son point : plus de 2 s de course
    assert not _crosses_to(evaluate_options(ailier, players, GOAL, keeper, box_runners={"Coureur": SPOT}), "Coureur")


def test_distance_covered_follows_the_engine_acceleration() -> None:
    """Réserve A1 de l'expert : montée en vitesse de `movement.step` intégrée ; depuis l'arrêt, environ 8,8 m en 2 s à
    Pace et Acceleration 55 (8,55 m/s, τ = 1,2 s) ; déjà lancé, vmax x 2 s."""
    vmax, tau = max_speed_mps(55.0), accel_tau_s(55.0)
    assert distance_covered_m(0.0, vmax, tau, 2.0) == pytest.approx(8.8, abs=0.3)
    assert distance_covered_m(vmax, vmax, tau, 2.0) == pytest.approx(2.0 * vmax)


def test_a_still_runner_14_m_away_is_not_a_target_but_a_launched_one_is(monkeypatch) -> None:
    """Réserve A1 : même distance (14 m de son point), arrêté il n'arrive pas en 2 s, lancé vers son point il arrive."""
    monkeypatch.setattr(decision, "key_pass_spot_probability", lambda vision: 1.0)
    for speed, expected in ((0.0, False), (8.0, True)):
        seed_streams(1)
        ailier, coureur, keeper, players = _scene(runner_x=80.0)  # point de penalty à 94 m : 14 m
        coureur.velocity = Vec2(speed, 0.0)  # vers son point
        found = _crosses_to(evaluate_options(ailier, players, GOAL, keeper, box_runners={"Coureur": SPOT}), "Coureur")
        assert bool(found) is expected


def test_a_crosser_who_does_not_read_the_run_does_not_see_the_runner(monkeypatch) -> None:
    seed_streams(1)
    monkeypatch.setattr(decision, "key_pass_spot_probability", lambda vision: 0.0)
    ailier, _, keeper, players = _scene()
    assert not _crosses_to(evaluate_options(ailier, players, GOAL, keeper, box_runners={"Coureur": SPOT}), "Coureur")


def test_vision_reads_the_run_more_often() -> None:
    """Courbe de la passe clé (Vision) : 99 -> 90 %, 11 -> 10 % ; un tirage par coureur et par décision."""
    def seen(vision: int) -> float:
        seed_streams(5)
        ailier, _, keeper, players = _scene()
        ailier.attributes["Vision"] = vision
        return sum(bool(_crosses_to(evaluate_options(ailier, players, GOAL, keeper, box_runners={"Coureur": SPOT}),
                                    "Coureur")) for _ in range(200)) / 200
    low, high = seen(11), seen(99)
    assert low < 0.25 and high > 0.75


def test_the_cross_is_aimed_at_the_reception_spot(monkeypatch) -> None:
    random.seed(3)
    seed_streams(3)
    ailier, coureur, _, players = _scene()
    ball = BallState(position=ailier.position, velocity=Vec2(0.0, 0.0), holder="Ailier")
    ball.log = EventLog([])
    aimed_at = []
    real_launch = match.pass_launch

    def launch(passer, target, *args, **kwargs):
        aimed_at.append((target.name, target.position, target.velocity))
        return real_launch(passer, target, *args, **kwargs)
    monkeypatch.setattr(match, "pass_launch", launch)
    monkeypatch.setattr(match, "should_attempt_tackle", lambda *args: False)
    monkeypatch.setattr(match, "choose_action", lambda *args, **kwargs: Action("pass", 1.0, coureur, lofted=True,
                                                                               cross=True, spot=SPOT))
    _step_ball(ball, 0.1, players, 0.0)
    assert aimed_at == [("Coureur", SPOT, Vec2(0.0, 0.0))]  # son point, pas sa position (88 m)
    assert ball.receiver == "Coureur" and ball.set_piece_cross  # centre dans la surface : il garde sa tête


def _ball_with_runners(onside: dict[str, bool]) -> BallState:
    """Ballon à 80 m, derrière le défenseur : la ligne du hors-jeu est la sienne (ballon devant lui : celle du ballon)."""
    ball = BallState(position=Vec2(80.0, 7.0), velocity=Vec2(0.0, 0.0), holder="Ailier")
    ball.box_triggers = {"home": BoxTrigger(start_s=0.0, last_s=0.0, count=2, side=-1.0)}
    ball.box_attack = {"Coureur": BoxAttacker("home", 0.0, 0, zone=attaque_surface.PENALTY_SPOT),
                       "Autre": BoxAttacker("away", 0.0, 0, zone=attaque_surface.FAR_POST)}
    ball.box_onside = onside
    return ball


def test_reception_spots_are_the_zones_brought_back_to_the_line() -> None:
    keeper = player("Gardien", "away", 104.0, 34.0, "GK")
    dc = player("DC", "away", 92.0, 30.0, "DC")  # avant-dernier défenseur : ligne à 92 m, avant le point de penalty
    players = [player("Ailier", "home", 80.0, 7.0, "AD"), keeper, dc]
    zone = zone_spot("home", attaque_surface.PENALTY_SPOT, -1.0)
    spots = reception_spots("home", _ball_with_runners({}), players)
    assert set(spots) == {"Coureur"}  # seulement ceux de l'équipe
    assert spots["Coureur"].x <= 92.0 + 1e-9 and spots["Coureur"].y == zone.y  # ramené à la ligne
    free = reception_spots("home", _ball_with_runners({"Coureur": False}), players)
    assert free["Coureur"] == zone  # il ne respecte pas la ligne : sa zone telle quelle
    no_trigger = _ball_with_runners({})
    no_trigger.box_triggers = {}
    assert reception_spots("home", no_trigger, players) == {}
