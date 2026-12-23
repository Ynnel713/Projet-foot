"""Laisser descendre au lieu d'amortir de la tête (ticket v2-realisme/43i, option A du propriétaire du 01/12/2026) :
seul sous un ballon à hauteur de tête, un joueur de champ ne le touche pas de la tête et le contrôle plus bas, à la
poitrine ; disputé, il joue toujours un geste de la tête ; plus aucun contrôle dans la tranche de la tête."""

from __future__ import annotations

from collections import Counter
from dataclasses import replace

from tests.scenes import player, seed_scene
from v2engine import hauteur, match, portee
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


def _alone(speed: float, dt: float = 0.1, z: float = 1.9, vz: float = 0.0, steps: int = 12):
    """Seul à 20 m du but, ballon qui vient sur lui : (laissé descendre, têtes, réceptions)."""
    seed_scene(3)
    attaquant = player("Attaquant", "home", 85.0, 34.0, "BU")
    mate = player("Appui", "home", 80.0, 40.0, "MC")
    ball = _ball(85.0 - 0.3 * speed * dt, z, speed, vz)
    headers: list[HeaderRecord] = []
    receptions: list[ReceptionEvent] = []
    dropped = False
    for i in range(round(steps * 0.1 / dt)):
        _step_ball(ball, dt, [attaquant, mate], 10.0 + dt * i, headers=headers, receptions=receptions)
        dropped = dropped or "Attaquant" in ball.let_drop
        if headers or receptions:
            break
    return dropped, headers, receptions


def test_ball_too_fast_to_reach_his_chest_is_headed(monkeypatch) -> None:
    """Ticket L57a : à 9 m/s, le ballon sort de sa portée avant de descendre à sa poitrine : il le joue de la tête au lieu
    de le laisser filer."""
    monkeypatch.setattr(match, "attempt_control", lambda *a, **k: True)
    dropped, headers, receptions = _alone(9.0)
    assert not dropped and receptions == []
    assert [h.player for h in headers] == ["Attaquant"] and headers[0].gesture != "amorti"


def test_chest_instant_is_exact_and_does_not_depend_on_the_step() -> None:
    """Ticket L57a : instant de la chute libre jusqu'à la poitrine, `None` si le ballon sort de sa portée avant ; même
    réponse quel que soit le pas."""
    attaquant = player("Attaquant", "home", 85.0, 34.0, "BU")
    chest = portee.player_body_ceiling_m(attaquant)
    fall = ((1.9 - chest) * 2.0 / 9.81) ** 0.5
    for speed, expected in ((1.0, True), (9.0, False)):
        got = []
        for dt in (0.1, 0.05, 0.02):
            ball = _ball(85.0, 1.9, speed)
            got.append(match._chest_instant(attaquant, ball, Vec2(85.0, 34.0), Vec2(85.0 + speed * dt, 34.0), dt, 1.9,
                                            0.0, 0.0))
        if expected:
            assert all(abs(t - fall) < 1e-3 for t in got)
        else:
            assert got == [None, None, None]


def test_chest_reached_within_the_step_is_taken_in_that_step(monkeypatch) -> None:
    """Ticket L57a : ballon qui tombe vite et arrive à sa poitrine avant la fin du pas : pris à cet instant, de la poitrine
    et non de la tête (avant, il sortait de sa portée entre deux pas)."""
    monkeypatch.setattr(match, "attempt_control", lambda *a, **k: True)
    monkeypatch.setattr(match, "_header_choice", lambda *a, cushion=True, **k: None if cushion else 1 / 0)
    _, headers, receptions = _alone(3.0, z=1.9, vz=-8.0, steps=1)
    assert headers == [] and [r.band for r in receptions] == [portee.CORPS]


def test_chest_taken_once_whatever_the_rounding(monkeypatch) -> None:
    """Ticket L57a (contrôle qualité) : à l'instant calculé, l'arrondi peut laisser le ballon un rien au-dessus de la
    poitrine ; le joueur n'est jugé qu'une fois de la tête, puis le prend de la poitrine, jamais remis en boucle."""
    monkeypatch.setattr(match, "attempt_control", lambda *a, **k: True)
    judged: list[str] = []

    def let_drop(p, *args, cushion=True, **kwargs):
        assert cushion and p.name not in judged  # une seconde fois : boucle sans fin
        judged.append(p.name)

    monkeypatch.setattr(match, "_header_choice", let_drop)
    above = 0
    for height in (1.65, 1.78, 1.83, 1.97):
        attaquant = replace(player("Attaquant", "home", 85.0, 34.0, "BU"), height_m=height)
        chest = portee.player_body_ceiling_m(attaquant)
        for i in range(60):
            z, vz = chest + 0.05 + 0.005 * i, -6.0 - 0.07 * i
            instant = portee.first_reachable_s(z, vz, chest, 0.0, 0.1)
            above += portee.player_band(attaquant, hauteur.step_height(z, vz, instant).z) == portee.TETE
            seed_scene(3)
            judged.clear()
            receptions: list[ReceptionEvent] = []
            _step_ball(_ball(84.9, z, 1.0, vz), 0.1, [attaquant], 10.0, receptions=receptions)
            assert judged == ["Attaquant"] and [r.band for r in receptions] == [portee.CORPS]
    assert above > 20  # le balayage contient bien des arrondis au-dessus de la poitrine
