"""Appels en arc et appels temporisés (lot v2-realisme/L06, ticket 09i) : le coureur d'un appel dans le dos qui règle sa
course longe la ligne en retrait tant que le porteur n'est pas prêt, puis plonge au sprint quand il peut jouer."""

from __future__ import annotations

import pytest

from scripts import v2_indicators as ind
from v2engine.ball_state import BallState
from v2engine.cerveau import APPEL, decide, perceive
from v2engine.geometry import Vec2
from v2engine.movement import PlayerState
from v2engine.off_ball import (ARC_BACK_M, ARC_SIDE_M, ARC_TOUCH_MARGIN_M, DEEP_RUN_INTENSITY, arc_point, arc_side,
                               holder_ready, run_intensity)


def _p(name: str, team: str = "home", x: float = 50.0, y: float = 34.0, poste: str = "MC",
       facing: Vec2 = Vec2(1.0, 0.0)) -> PlayerState:
    return PlayerState(name=name, team=team, poste=poste, position=Vec2(x, y), velocity=Vec2(0.0, 0.0), pace=60,
                       acceleration=60, stamina=60, home_target=Vec2(x, y), facing=facing)


def _ball(**kw) -> BallState:
    return BallState(position=Vec2(50.0, 34.0), velocity=Vec2(0.0, 0.0), **kw)


@pytest.mark.parametrize(("facing", "expected"), [
    (Vec2(1.0, 0.0), True),  # tourné vers le but adverse : il voit l'appel
    (Vec2(0.0, -1.0), True),  # de profil (90 degrés) : encore prêt
    (Vec2(-1.0, 0.0), False),  # dos au jeu
])
def test_the_holder_is_ready_when_he_has_the_ball_and_faces_the_run(facing: Vec2, expected: bool) -> None:
    holder = _p("H", facing=facing)
    assert holder_ready(holder, _ball(holder="H"), Vec2(80.0, 34.0)) is expected


def test_the_holder_is_not_ready_while_receiving_or_turning_or_without_the_ball() -> None:
    holder, run = _p("H"), Vec2(80.0, 34.0)
    assert holder_ready(holder, _ball(holder="H", receiving=True), run) is False
    assert holder_ready(holder, _ball(holder="H", pending=("H", None, 0.0, 0.0)), run) is False
    assert holder_ready(holder, _ball(holder=None), run) is False


@pytest.mark.parametrize(("target", "forward", "side", "from_x", "expected"), [
    (Vec2(80.0, 20.0), 1.0, -1.0, 70.0, Vec2(80.0 - ARC_BACK_M, 20.0 - ARC_SIDE_M)),  # en retrait, à l'opposé du ballon
    (Vec2(25.0, 50.0), -1.0, 1.0, 35.0, Vec2(25.0 + ARC_BACK_M, 50.0 + ARC_SIDE_M)),  # équipe qui attaque vers x = 0
    (Vec2(80.0, 20.0), 1.0, -1.0, 79.0, Vec2(79.0, 20.0 - ARC_SIDE_M)),  # déjà plus avancé : il ne recule pas (L06b)
    (Vec2(80.0, 20.0), 1.0, -1.0, 82.0, Vec2(80.0 - ARC_BACK_M, 20.0 - ARC_SIDE_M)),  # au-delà du point d'appel : retrait
    (Vec2(80.0, 2.0), 1.0, -1.0, 70.0, Vec2(80.0 - ARC_BACK_M, ARC_TOUCH_MARGIN_M)),  # borné près de la touche
])
def test_the_arc_point_is_behind_the_run_point_and_to_the_side_away_from_the_ball(
        target: Vec2, forward: float, side: float, from_x: float, expected: Vec2) -> None:
    assert arc_point(target, forward, side, from_x) == expected


def test_the_waiting_side_is_away_from_the_ball() -> None:
    assert arc_side(Vec2(80.0, 20.0), 34.0) == -1.0
    assert arc_side(Vec2(80.0, 50.0), 34.0) == 1.0


def _scene(holder_facing: Vec2, timed: bool) -> tuple:
    """Appel dans le dos déjà lancé et tenu (point d'appel sur la ligne, x = 80) ; le porteur H a le ballon."""
    holder, runner = _p("H", x=50.0, facing=holder_facing), _p("R", x=70.0, y=20.0, poste="BU")
    players = [holder, runner, _p("GKA", "away", 104.0, poste="GK"), _p("D1", "away", 80.5, 25.0, poste="DC"),
               _p("D2", "away", 80.5, 45.0, poste="DC")]
    ball = BallState(position=holder.position, velocity=Vec2(0.0, 0.0), holder="H")
    run_point = Vec2(80.0, 20.0)
    runs = {"R": (run_point, 10.0 * 60.0 + 2.0, "H", timed)}
    intent = decide(runner, APPEL, ball, perceive(runner, ball, players), players, 10.0, runs)
    return intent, runner, run_point


def test_a_timed_runner_skirts_the_line_until_the_holder_is_ready_then_dives_at_full_speed() -> None:
    waiting, runner, run_point = _scene(Vec2(-1.0, 0.0), timed=True)  # porteur dos au jeu
    assert waiting.target == arc_point(run_point, 1.0, arc_side(run_point, 34.0), 70.0)
    assert waiting.intensity == pytest.approx(run_intensity(False))  # allure de soutien, pas le sprint (L108a)
    assert waiting.reason.startswith(ind.ARC_WAIT)
    diving, _, _ = _scene(Vec2(1.0, 0.0), timed=True)  # porteur tourné vers le jeu : il plonge
    assert diving.target == run_point
    assert diving.intensity == pytest.approx(DEEP_RUN_INTENSITY)
    assert diving.reason.startswith(ind.ARC_DIVE)


def test_a_runner_who_does_not_time_his_run_goes_straight_as_before() -> None:
    straight, _, run_point = _scene(Vec2(-1.0, 0.0), timed=False)
    assert straight.target == run_point
    # porteur dos au jeu : appel dans le dos tenu à l'allure d'attente, sprint quand il peut servir (L108a)
    assert straight.intensity == pytest.approx(run_intensity(False, waiting=True))
    ready, _, _ = _scene(Vec2(1.0, 0.0), timed=False)
    assert ready.intensity == pytest.approx(DEEP_RUN_INTENSITY)
    assert straight.reason == "appel vers un espace libre"


def test_once_he_has_dived_he_does_not_go_back_to_the_arc_for_this_run() -> None:
    """Lot L06b : après la plongée, le porteur qui se retourne ne le renvoie plus en arc (pas d'aller-retour)."""
    runner, run_point = _p("R", x=70.0, y=20.0, poste="BU"), Vec2(80.0, 20.0)
    runs = {"R": (run_point, 10.0 * 60.0 + 2.0, "H", True)}
    for facing, expected, pace in ((Vec2(1.0, 0.0), ind.ARC_DIVE, DEEP_RUN_INTENSITY),
                                   (Vec2(-1.0, 0.0), "appel vers un espace libre", run_intensity(False, waiting=True))):
        holder = _p("H", x=50.0, facing=facing)
        players = [holder, runner, _p("GKA", "away", 104.0, poste="GK"), _p("D1", "away", 80.5, 25.0, poste="DC"),
                   _p("D2", "away", 80.5, 45.0, poste="DC")]
        ball = BallState(position=holder.position, velocity=Vec2(0.0, 0.0), holder="H")
        intent = decide(runner, APPEL, ball, perceive(runner, ball, players), players, 10.0, runs)
        assert intent.reason.startswith(expected)
        assert intent.target == run_point
        assert intent.intensity == pytest.approx(pace)  # porteur retourné : allure d'attente (L108a)
    assert runs["R"][3] is False


def _in_flight_scene(receiver: str) -> tuple:
    """Appel dans le dos réglé et tenu ; une passe est en l'air vers `receiver` (lot L06b, réserve A4 du L06)."""
    holder, runner = _p("H", x=50.0), _p("R", x=70.0, y=20.0, poste="BU")
    players = [holder, runner, _p("M", x=60.0, y=50.0), _p("GKA", "away", 104.0, poste="GK"),
               _p("D1", "away", 80.5, 25.0, poste="DC"), _p("D2", "away", 80.5, 45.0, poste="DC")]
    ball = BallState(position=Vec2(55.0, 42.0), velocity=Vec2(5.0, 8.0), holder=None, receiver=receiver)
    run_point = Vec2(80.0, 20.0)
    runs = {"R": (run_point, 10.0 * 60.0 + 2.0, "H", True)}
    return decide(runner, APPEL, ball, perceive(runner, ball, players), players, 10.0, runs), ball, run_point


def test_a_timed_runner_keeps_his_arc_point_while_the_pass_goes_to_another_mate() -> None:
    waiting, ball, run_point = _in_flight_scene("M")
    assert waiting.target == arc_point(run_point, 1.0, arc_side(run_point, ball.position.y), 70.0)
    assert waiting.reason.startswith(ind.ARC_WAIT)
    diving, _, run_point = _in_flight_scene("R")  # la passe est pour lui : il attaque son point d'appel
    assert diving.target == run_point
    assert diving.intensity == pytest.approx(DEEP_RUN_INTENSITY)


def test_the_waiting_side_is_fixed_when_the_run_starts_even_if_the_ball_crosses_his_axis() -> None:
    """Lot L06b, réserve A1 de l'expert : ballon qui oscille de part et d'autre de l'axe du coureur ; son point
    d'attente ne bascule pas d'un côté à l'autre (côté fixé au lancement de l'appel, 5e terme)."""
    runner, run_point = _p("R", x=70.0, y=34.0, poste="BU"), Vec2(80.0, 34.0)
    runs = {"R": (run_point, 10.0 * 60.0 + 2.0, "H", True, 1.0)}
    targets = set()
    for ball_y in (33.5, 34.5, 33.5, 34.5):
        holder = _p("H", x=50.0, y=ball_y, facing=Vec2(-1.0, 0.0))  # dos au jeu : il attend
        players = [holder, runner, _p("GKA", "away", 104.0, poste="GK"), _p("D1", "away", 80.5, 25.0, poste="DC"),
                   _p("D2", "away", 80.5, 45.0, poste="DC")]
        ball = BallState(position=holder.position, velocity=Vec2(0.0, 0.0), holder="H")
        intent = decide(runner, APPEL, ball, perceive(runner, ball, players), players, 10.0, runs)
        assert intent.reason.startswith(ind.ARC_WAIT)
        targets.add((intent.target.x, intent.target.y))
    assert targets == {(80.0 - ARC_BACK_M, 34.0 + ARC_SIDE_M)}


def test_the_bench_counts_arcs_and_dives() -> None:
    c = ind.Collector()
    c.on_target("R", Vec2(77.0, 20.0), "se démarquer", ind.ARC_WAIT + ", le porteur n'est pas prêt")
    c.on_target("R", Vec2(77.0, 20.0), "se démarquer", ind.ARC_WAIT + ", le porteur n'est pas prêt")  # même arc
    c.on_target("R", Vec2(80.0, 20.0), "se démarquer", ind.ARC_DIVE + ", le porteur peut jouer")
    c.on_target("S", Vec2(80.0, 20.0), "se démarquer", ind.ARC_DIVE + ", le porteur peut jouer")  # sans arc avant
    assert c.count["appels en arc"] == 1
    assert c.count["appels en arc, plongées"] == 1
