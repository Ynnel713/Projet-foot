"""Laisser descendre au lieu d'amortir de la tête (ticket v2-realisme/43i, option A du propriétaire du 01/12/2026) :
seul sous un ballon à hauteur de tête, un joueur de champ ne le touche pas de la tête et le contrôle plus bas, à la
poitrine ; disputé, il joue toujours un geste de la tête ; plus aucun contrôle dans la tranche de la tête."""

from __future__ import annotations

from collections import Counter
from dataclasses import replace

from tests.scenes import player, seed_scene
from v2engine import match, portee
from v2engine.anticipation import receiving_point
from v2engine.ball_state import BallState
from v2engine.decision import Action, header_gesture, header_options
from v2engine.geometry import Vec2
from v2engine.match import _contact_ceiling, _ground, _step_ball
from v2engine.trace import EventLog, HeaderRecord, ReceptionEvent

GOAL = Vec2(105.0, 34.0)


def _ball(x: float, z: float, speed: float, vz: float = 0.0) -> BallState:
    ball = BallState(position=Vec2(x, 34.0), velocity=Vec2(speed, 0.0))
    ball.z, ball.vz = z, vz
    ball.last_pass_team = "home"
    ball.log = EventLog([])
    return ball


def test_alone_under_a_ball_at_head_height_he_lets_it_drop_and_takes_it_on_the_chest(monkeypatch) -> None:
    """Seul à 20 m du but (pas de tir de la tête), aucun coéquipier pour une remise : il ne touche pas le ballon de la
    tête, puis le contrôle à la poitrine quand il descend (contrôle réussi imposé : on juge le geste)."""
    monkeypatch.setattr(match, "attempt_control", lambda *a, **k: True)
    seed_scene(3)
    attaquant = player("Attaquant", "home", 85.0, 34.0, "BU")
    ball = _ball(84.6, 1.9, 1.0)
    headers: list[HeaderRecord] = []
    receptions: list[ReceptionEvent] = []
    _step_ball(ball, 0.1, [attaquant], 10.0, headers=headers, receptions=receptions)
    assert headers == [] and receptions == [] and ball.let_drop == {"Attaquant"} and ball.holder is None
    for i in range(1, 10):
        if receptions:
            break
        _step_ball(ball, 0.1, [attaquant], 10.0 + 0.1 * i, headers=headers, receptions=receptions)
    assert headers == [] and [r.band for r in receptions] == [portee.CORPS]  # contrôle de la poitrine, pas de la tête
    assert ball.holder == "Attaquant" and ball.let_drop == set()


def test_challenged_at_head_height_he_always_plays_a_header() -> None:
    """Un défenseur dispute le ballon : pas d'amorti ni de « laisser descendre », toujours un geste de la tête."""
    gestures = Counter()
    for seed in range(20):
        seed_scene(seed)
        attaquant = player("Attaquant", "home", 85.0, 34.0, "BU")
        defenseur = player("Defenseur", "away", 85.3, 34.3, "DC")
        ball = _ball(84.5, 1.9, 10.0)
        headers: list[HeaderRecord] = []
        _step_ball(ball, 0.1, [replace(attaquant), replace(defenseur)], 10.0, headers=headers)
        assert ball.let_drop == set()
        if not headers:  # faute aérienne sifflée (15b2) : ballon mort avant tout geste
            assert ball.restart is not None
            gestures["faute"] += 1
            continue
        assert len(headers) == 1 and headers[0].gesture != "amorti"
        gestures[headers[0].gesture] += 1
    assert gestures["faute"] < 10 and sum(gestures.values()) == 20


def test_without_cushion_only_header_gestures_and_no_clearance_in_the_opponent_half() -> None:
    attaquant = player("Attaquant", "home", 85.0, 34.0, "BU")
    dribble = Action("dribble", 0.30, point=Vec2(88.0, 34.0))
    shot = Action("shot", 0.10)
    free = header_options(attaquant, [dribble], GOAL, None, [attaquant], Vec2(10.0, 0.0))
    assert [o.kind for o in free] == ["dribble"]  # seul : l'amorti reste (joué en laissant descendre)
    near = player("Proche", "home", 95.0, 34.0, "BU")  # 10 m du but : tir de la tête à portée
    contested = header_options(near, [dribble, shot], GOAL, None, [near], Vec2(10.0, 0.0), cushion=False)
    assert [o.kind for o in contested] == ["shot"]  # pas d'amorti, pas de dégagement vers la ligne de but adverse
    # disputé à 20 m, ni tir ni remise à portée : la remise la moins mauvaise sans limite de distance, jamais un tir de la
    # tête au-delà de 16 m (réserve A2 de l'expert), pas de dégagement vers la ligne de but adverse
    mate = player("Loin", "home", 60.0, 34.0, "MC")  # 25 m : au-delà de la portée d'une remise de la tête (20 m)
    remise = Action("pass", 0.05, mate, one_touch=True)
    far = header_options(attaquant, [dribble, shot, remise], GOAL, None, [attaquant, mate], Vec2(10.0, 0.0),
                         cushion=False)
    assert [o.kind for o in far] == ["pass"] and far[0].target is mate
    # dans sa moitié : le dégagement reste offert
    defenseur = player("Defenseur", "home", 20.0, 34.0, "DC")
    own = header_options(defenseur, [dribble], GOAL, None, [defenseur], Vec2(10.0, 0.0), cushion=False)
    assert [o.kind for o in own] == ["clearance"]


def test_contact_ceiling_and_reception_point_are_the_chest_while_he_lets_it_drop() -> None:
    attaquant = player("Attaquant", "home", 85.0, 34.0, "BU")
    # ballon plus haut qu'avant le L164b (2,5 m, descendant) : parti arrêté (temps d'arrivée commun), il n'atteignait
    # le ballon qu'une fois celui-ci déjà sous la poitrine, et les deux plafonds donnaient le même point
    ball = _ball(80.0, 3.0, 10.0)
    ball.set_piece_cross = True  # ballon qu'il prendrait de la tête (receveur d'un centre dans la surface)
    ball.receiver = "Attaquant"
    assert _contact_ceiling(attaquant, ball, True) == portee.player_ceiling_m(attaquant)
    head_point = receiving_point(attaquant, ball)
    ball.let_drop = {"Attaquant"}
    assert _contact_ceiling(attaquant, ball, True) == portee.player_body_ceiling_m(attaquant)
    chest_point = receiving_point(attaquant, ball)
    assert chest_point.x > head_point.x  # le ballon passe plus bas plus loin : il se place plus loin sous lui


def test_let_drop_ends_at_the_first_contact() -> None:
    ball = _ball(80.0, 2.0, 10.0)
    ball.let_drop = {"Attaquant"}
    _ground(ball)
    assert ball.let_drop == set()
