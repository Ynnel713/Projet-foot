"""Tests du moteur V2, ticket v2-socle/01 (le receveur vient au-devant de la passe). Voir
.scratch/v2-socle/issues/01-receveur-vient-au-ballon.md."""

from __future__ import annotations

from v2engine.ball_state import BallState
from v2engine.geometry import Vec2
from v2engine.match import _step_ball, _step_player
from v2engine.movement import PlayerState
from tests.scenes import reception_on_the_ground as meeting_point


def _player(name: str, team: str = "home", position: Vec2 = Vec2(50.0, 34.0)) -> PlayerState:
    return PlayerState(
        name=name, team=team, poste="MC", position=position, velocity=Vec2(0.0, 0.0),
        pace=60, acceleration=60, stamina=60, home_target=position,
    )


def test_meeting_point_is_on_the_ball_path_and_reachable_in_time() -> None:
    # 3 m de la trajectoire (6 m avant le L164b) : parti arrêté, au temps d'arrivée commun, il ne coupe plus avant sa
    # hauteur un ballon à 15 m/s qui passe à 6 m de lui
    receiver = _player("Receveur", position=Vec2(45.0, 37.0))
    point = meeting_point(receiver, Vec2(30.0, 34.0), Vec2(15.0, 0.0))
    assert abs(point.y - 34.0) < 1e-9  # sur la trajectoire réelle du ballon
    assert 30.0 < point.x < 45.0  # il coupe le ballon avant qu'il n'arrive à sa hauteur



def test_meeting_point_searches_the_whole_path_until_the_ball_stops() -> None:
    """Ticket v2-realisme/14a2a : la recherche suit la trajectoire jusqu'à l'arrêt réel (plus de 8 s pour un ballon à
    30 m/s), et non plus 4 s. Receveur au bord du terrain, à 34 m de la ligne : il ne la rejoint qu'après 4 s, avant l'arrêt."""
    from v2engine import freinage
    start, velocity = Vec2(10.0, 34.0), Vec2(30.0, 0.0)
    stop = freinage.stop_position(start, velocity)
    receiver = _player("Receveur", position=Vec2(85.0, 68.0))
    point = meeting_point(receiver, start, velocity)
    assert abs(point.y - 34.0) < 1e-9
    reached = freinage.position_after(start, velocity, 4.0)
    assert reached.x < point.x < stop.x - 0.5  # coupé sur la trajectoire, après 4 s et avant le point d'arrêt


def test_receiver_runs_to_meet_the_pass_instead_of_his_space() -> None:
    receiver = _player("Receveur", position=Vec2(45.0, 40.0))
    ball = BallState(position=Vec2(30.0, 34.0), velocity=Vec2(15.0, 0.0), receiver="Receveur")
    moved = _step_player(receiver, ball, 0.1, 0.0, [receiver], {})
    assert moved.position.y < receiver.position.y  # descend vers la trajectoire


def test_receiver_is_cleared_once_someone_controls_the_ball(monkeypatch) -> None:
    receiver = _player("Receveur", position=Vec2(30.0, 34.0))
    ball = BallState(position=Vec2(30.0, 34.0), velocity=Vec2(0.0, 0.0), receiver="Receveur")
    monkeypatch.setattr("v2engine.match.attempt_control", lambda player, *args: True)
    _step_ball(ball, 0.1, [receiver])
    assert ball.holder == "Receveur" and ball.receiver is None


def test_receiver_is_released_when_the_pass_dies_or_control_fails(monkeypatch) -> None:
    receiver = _player("Receveur", position=Vec2(60.0, 34.0))
    dead = BallState(position=Vec2(30.0, 34.0), velocity=Vec2(0.1, 0.0), receiver="Receveur")
    _step_ball(dead, 0.1, [receiver])
    assert dead.receiver is None

    receiver = _player("Receveur", position=Vec2(30.5, 34.0))  # là où le ballon arrive ce tick
    missed = BallState(position=Vec2(30.0, 34.0), velocity=Vec2(5.0, 0.0), receiver="Receveur")
    monkeypatch.setattr("v2engine.match.attempt_control", lambda player, *args: False)
    _step_ball(missed, 0.1, [receiver])
    assert missed.receiver is None


def test_nearest_player_of_each_team_always_goes_for_a_loose_ball() -> None:
    far = _player("Loin", position=Vec2(10.0, 34.0))  # 40 m du ballon, mais le plus proche de son équipe
    ball = BallState(position=Vec2(50.0, 34.0), velocity=Vec2(0.0, 0.0))
    moved = _step_player(far, ball, 0.1, 0.0, [far], {})
    assert moved.position.x > far.position.x
