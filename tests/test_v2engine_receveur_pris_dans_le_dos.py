"""Receveur pris dans le dos (ticket v2-realisme/L20a1) : un adversaire qui peut être au contact (1,5 m, décision du
propriétaire du 19/12/2026) dans son dos à l'arrivée du ballon l'empêche de s'ouvrir vers le but pendant le vol (il regarde
le ballon). Le blocage du contrôle orienté à la réception a été retiré (réserve A3, décision du propriétaire du
20/12/2026)."""

from __future__ import annotations

from v2engine.anticipation import receiving_point
from v2engine.ball_state import BallState
from v2engine.geometry import Vec2
from v2engine.match import TACKLE_RADIUS_M, _step_player
from v2engine.perception_memory import PerceptionMemory
from v2engine.reception import facing_to_goal_deg, pinned_from_behind
from tests.scenes import player

# « home » attaque vers x = 105 : côté but = x plus grand que le receveur
POINT = Vec2(70.0, 34.0)


def test_opponent_already_in_contact_behind_pins_him_even_with_no_time_left() -> None:
    receiver = player("R", x=70.0)
    assert pinned_from_behind(receiver, POINT, [player("D", "away", x=71.0)], 0.0, TACKLE_RADIUS_M)


def test_opponent_in_front_of_him_never_pins_him() -> None:
    receiver = player("R", x=70.0)
    assert not pinned_from_behind(receiver, POINT, [player("D", "away", x=69.0)], 2.0, TACKLE_RADIUS_M)


def test_opponent_behind_but_too_far_for_the_flight_does_not_pin_him() -> None:
    receiver = player("R", x=70.0)
    far = player("D", "away", x=80.0)
    assert not pinned_from_behind(receiver, POINT, [far], 0.5, TACKLE_RADIUS_M)
    assert not pinned_from_behind(receiver, POINT, [far], 0.0, TACKLE_RADIUS_M)


def test_opponent_behind_who_can_close_in_time_pins_him() -> None:
    receiver = player("R", x=70.0)
    assert pinned_from_behind(receiver, POINT, [player("D", "away", x=74.0)], 3.0, TACKLE_RADIUS_M)


def test_goalkeeper_is_not_a_marker_behind() -> None:
    receiver = player("R", x=70.0)
    assert not pinned_from_behind(receiver, POINT, [player("G", "away", x=71.0, poste="GK")], 1.0, TACKLE_RADIUS_M)


def _turn_while_ball_flies(with_marker: bool) -> float:
    """Receveur tourné vers le passeur (dos au but), passe au sol qui arrive de derrière lui (x plus petit) : son cap après
    une seconde de vol, en angle au but adverse."""
    receiver = player("R", x=70.0)
    receiver.facing = Vec2(-1.0, 0.0)
    passer = player("P", x=50.0)
    ball = BallState(position=Vec2(55.0, 34.0), velocity=Vec2(14.0, 0.0), receiver="R", last_pass_team="home")
    for _ in range(10):
        # il vient au-devant du ballon ; le marqueur le suit, collé à 1 m côté but de son point de réception
        point = receiving_point(receiver, ball)
        others = [receiver, passer] + ([player("D", "away", x=point.x + 1.0, y=point.y, poste="DC")] if with_marker else [])
        receiver = _step_player(receiver, ball, 0.1, 10.0, players=others)
    return facing_to_goal_deg(receiver.facing, receiver.position, receiver.team)


def test_receiver_with_a_marker_in_his_back_keeps_facing_the_ball() -> None:
    assert _turn_while_ball_flies(with_marker=True) > 120.0  # dos au jeu
    assert _turn_while_ball_flies(with_marker=False) <= 90.0  # sans marqueur, il s'ouvre (07c)


def test_defender_reaction_runs_from_the_pass_departure() -> None:
    """Seconde version (avis de Fred) : le délai de réaction court depuis le départ de la passe, il n'est pas recompté."""
    receiver = player("R", x=70.0)
    defender = player("D", "away", x=73.5)
    from v2engine.anticipation import reaction_delay_s
    from v2engine.movement import time_to_reach_s
    run = time_to_reach_s(defender, Vec2(71.5, 34.0))
    remaining = run + 0.5 * reaction_delay_s(defender)
    assert not pinned_from_behind(receiver, POINT, [defender], remaining, TACKLE_RADIUS_M)
    assert pinned_from_behind(receiver, POINT, [defender], remaining, TACKLE_RADIUS_M, reacted_s=reaction_delay_s(defender))


def test_reading_is_held_until_his_next_scan() -> None:
    """Lue au départ de la passe, la lecture tient jusqu'au prochain tour de tête : le défenseur parti, il regarde encore
    le ballon ; après un tour de tête, il s'ouvre de nouveau."""
    receiver = player("R", x=70.0)
    receiver.facing = Vec2(-1.0, 0.0)
    ball = BallState(position=Vec2(55.0, 34.0), velocity=Vec2(14.0, 0.0), receiver="R", last_pass_team="home")
    point = receiving_point(receiver, ball)
    receiver = _step_player(receiver, ball, 0.1, 10.0, players=[receiver, player("D", "away", x=point.x + 1.0, poste="DC")])
    assert ball.receiver_pinned is not None and ball.receiver_pinned[2]
    receiver = _step_player(receiver, ball, 0.1, 10.0, players=[receiver])
    assert ball.receiver_pinned[2]
    receiver = _step_player(receiver, ball, 0.1, 10.0, players=[receiver], scanning=True)
    assert not ball.receiver_pinned[2]


def test_felt_defender_closes_him_only_if_he_can_reach_the_contact_in_time() -> None:
    """Réserve A2 (acceptée le 20/12/2026) : entre deux tours de tête, la même loi est relue sur ce qu'il perçoit ; un
    défenseur senti entre 1,5 et 2 m qui ne peut pas être au contact du point de réception avant le ballon ne le ferme
    pas ; un défenseur qui le peut le ferme, à sens unique."""
    receiver = player("R", x=70.0)
    receiver.facing = Vec2(-1.0, 0.0)
    ball = BallState(position=Vec2(55.0, 34.0), velocity=Vec2(14.0, 0.0), receiver="R", last_pass_team="home")
    receiver = _step_player(receiver, ball, 0.1, 10.0, players=[receiver, player("D", "away", x=90.0, poste="DC")])
    assert ball.receiver_pinned is not None and not ball.receiver_pinned[2]
    late = player("D", "away", x=receiver.position.x + 1.8, poste="DC")  # senti, mais loin du point de réception
    receiver = _step_player(receiver, ball, 0.1, 10.0, players=[receiver, late])
    assert not ball.receiver_pinned[2]
    point = receiving_point(receiver, ball)
    receiver = _step_player(receiver, ball, 0.1, 10.0,
                            players=[receiver, player("D", "away", x=point.x + 1.0, y=point.y, poste="DC")])
    assert ball.receiver_pinned[2]
    receiver = _step_player(receiver, ball, 0.1, 10.0, players=[receiver, player("D", "away", x=90.0, poste="DC")])
    assert ball.receiver_pinned[2]  # sens unique : il reste fermé sans tour de tête


def _receiver_reading(defender_at, memory_s: float | None) -> bool:
    receiver = player("R", x=70.0)
    receiver.facing = Vec2(1.0, 0.0)  # tourné vers le but adverse : le ballon et le point de réception sont dans son dos
    far = player("D", "away", x=90.0, poste="DC")
    memory = None if memory_s is None else PerceptionMemory([receiver, far], memory_s)  # vu une fois, loin
    # passe partie de x = 45 (55 avant le L164b) : parti arrêté, au temps d'arrivée commun, le receveur rencontre le
    # ballon près de lui (67,5 m pour une passe de x = 55) ; un défenseur au contact de ce point serait senti (2 m ou
    # moins) ; de x = 45, le point est à 63,2 m et le défenseur au contact du point reste à plus de 2 m de lui
    ball = BallState(position=Vec2(45.0, 34.0), velocity=Vec2(14.0, 0.0), receiver="R", last_pass_team="home")
    receiver = _step_player(receiver, ball, 0.1, 10.0, players=[receiver, far], memory=memory)
    assert not ball.receiver_pinned[2]
    defender = player("D", "away", poste="DC", **defender_at(receiver, receiving_point(receiver, ball)))
    _step_player(receiver, ball, 0.1, 10.0, players=[receiver, defender], memory=memory)
    return ball.receiver_pinned[2]


def test_unseen_defender_is_read_where_last_seen_unless_felt() -> None:
    """Facultatif A5 du passage 2 : chemin réel, avec la mémoire de perception. Un défenseur au contact du point de
    réception, hors du champ de vision du receveur et à plus de 2 m de lui, est lu à sa dernière position vue (loin) : il
    ne le ferme pas, alors qu'à sa vraie place il le fermerait ; senti à 2 m ou moins, il est lu à sa vraie place (même
    lecture qu'avec des adversaires vus tels quels)."""
    def at_point(receiver, point):
        return {"x": point.x + 1.0, "y": point.y}
    def felt(receiver, point):
        return {"x": receiver.position.x - 1.0, "y": receiver.position.y}
    assert _receiver_reading(at_point, None)  # à sa vraie place : fermé
    assert not _receiver_reading(at_point, 590.0)  # vu il y a 10 s à x = 90, ni vu ni senti : libre
    assert _receiver_reading(felt, 590.0) == _receiver_reading(felt, None)  # senti à 1 m dans son dos : vraie place
