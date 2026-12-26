"""Sortie du gardien jugée au premier contact (ticket v2-realisme/L101) : une seule règle pour tous les ballons libres. Il
sort s'il touche le ballon, sur son vrai vol, avant tout adversaire (avec sa marge) et avant tout partenaire ; sur une passe
adverse, il se pose la question une fois son temps de réaction écoulé (Anticipation), où que soit le ballon."""

from __future__ import annotations

from dataclasses import replace

import pytest

from tests.scenes import Scene, player, run, seed_scene
from v2engine import anticipation, cerveau, freinage, gardien, match, movement, portee
from v2engine.ball_state import BallState
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2


def _through(rival_x: float = 45.0, speed: float = 16.0, keeper_note: dict | None = None, mate_x: float | None = None):
    """Passe adverse au sol dans le dos de la défense : de (50, 34) vers le but de `home`, à `speed` m/s ; attaquant visé
    en (`rival_x`, 38), passeur en (50,5, 34), gardien en (10, 34)."""
    keeper = player("G", "home", 10.0, 34.0, "GK")
    keeper = keeper if keeper_note is None else replace(keeper, attributes=keeper_note)
    players = [keeper, player("P", "away", 50.5, 34.0, "MC"), player("A", "away", rival_x, 38.0, "BU")]
    if mate_x is not None:
        players.append(player("D", "home", mate_x, 34.0, "DC"))
    ball = BallState(position=Vec2(50.0, 34.0), velocity=Vec2(-speed, 0.0), receiver="A", released_by="P", last_pass_team="away")
    return keeper, ball, players


def _think(keeper, ball, players, seconds: float):
    return cerveau.think(keeper, ball, players, seconds / 60.0, {})


def test_he_goes_to_the_contact_point_once_the_pass_is_read_although_a_defender_is_nearer_the_ball() -> None:
    keeper, ball, players = _through(mate_x=52.0)  # le défenseur, derrière le ballon, en est le plus proche
    assert keeper.position.distance_to(ball.position) > cerveau.CHASE_RADIUS_M
    assert not cerveau.nearest_of_team(keeper, ball, players)
    assert _think(keeper, ball, players, 0.0).reason.startswith("placement")  # il la voit partir
    delay = anticipation.reaction_delay_s(keeper)
    assert _think(keeper, ball, players, delay - 0.05).reason.startswith("placement")
    out = _think(keeper, ball, players, delay)
    course = gardien.race(keeper, ball, players)
    assert out.reason.startswith("sortie") and out.target == course.point
    assert course.passing and out.target_velocity.length() > 0.0  # le ballon passe : il ne freine pas avant lui


def test_the_better_reader_leaves_earlier_and_aims_at_the_same_point() -> None:
    aims = {}
    for note in (40, 85):
        keeper, ball, players = _through(keeper_note={"Anticipation": note})
        first = next(k for k in range(12) if _think(keeper, ball, players, 0.1 * k).reason.startswith("sortie"))
        aims[note] = (first, gardien.race(keeper, ball, players).point)
    assert aims[85][0] < aims[40][0] and aims[85][1] == aims[40][1]


def test_a_new_pass_restarts_the_reaction_and_a_deflected_ball_needs_none() -> None:
    keeper, ball, players = _through()
    _think(keeper, ball, players, 0.0)
    assert gardien.has_read_pass(keeper, ball, 2.0)
    ball.released_by = "A"  # autre passeur : autre passe
    assert not gardien.has_read_pass(keeper, ball, 2.0)
    ball.released_by = None  # déviée : plus une passe
    assert gardien.has_read_pass(keeper, ball, 2.0) and ball.keeper_reads == {}


def test_he_stays_when_the_attacker_or_a_defender_touches_it_first() -> None:
    keeper, ball, players = _through(rival_x=28.0)
    course = gardien.race(keeper, ball, players)
    assert not course.rush and course.rival_s < course.keeper_s + gardien.rush_margin_s()
    keeper, ball, players = _through(mate_x=30.0)
    course = gardien.race(keeper, ball, players)
    assert not course.rush and course.mate_first and not gardien.whim_window(keeper, course)
    ball.receiver = None  # sans receveur visé : la raison dit la course, pas la passe d'approche
    _think(keeper, ball, players, 0.0)
    assert "un partenaire arrive avant lui" in _think(keeper, ball, players, 1.0).reason


def test_the_passer_is_no_rival_while_his_pass_leaves_him() -> None:
    keeper, ball, players = _through()
    track = anticipation.ball_track(ball)
    passer = replace(players[1], position=Vec2(50.2, 34.0))
    hit = anticipation.first_touch(passer, ball, track)
    assert hit is None or hit[0] > 1.0  # il ne la touche pas en la lâchant : il devrait la rattraper
    ball.released_by = None
    assert anticipation.first_touch(passer, ball, track)[0] == 0.0  # sans passe, il a le ballon au pied


def test_the_contact_is_on_the_real_path_and_reached_in_time() -> None:
    keeper, ball, players = _through()
    track = anticipation.ball_track(ball)
    when, where = anticipation.first_touch(keeper, ball, track)
    assert abs(where.y - 34.0) < 1e-9 and 10.0 < where.x < 50.0
    from v2engine.movement import time_to_reach_s
    assert time_to_reach_s(keeper, where) <= when + 0.1  # à sa portée de contact près
    assert anticipation.first_touch(keeper, ball, track, when - 0.05) is None


def test_the_track_follows_the_engine_step_by_step() -> None:
    ball = BallState(position=Vec2(60.0, 30.0), velocity=Vec2(-14.0, 3.0), z=0.0, vz=6.0)
    track = anticipation.ball_track(ball)
    for t, place, z in track.points[1:30]:
        match._step_ball(ball, 0.1, [], 1.0)
        assert ball.position.distance_to(place) < 1e-6 and ball.z == pytest.approx(z, abs=1e-6), t


def test_a_player_between_two_instants_of_the_path_is_seen() -> None:
    fast = BallState(position=Vec2(50.0, 34.0), velocity=Vec2(-25.0, 0.0))
    on_path = player("A", "away", 48.75, 34.0, "BU")  # entre deux pas du ballon (2,5 m)
    when, where = anticipation.first_touch(on_path, fast, anticipation.ball_track(fast))
    assert when < 0.1 and where.x == pytest.approx(48.75 + portee.CONTROL_RADIUS_M, abs=0.01)  # à l'entrée dans sa portée


def test_the_height_he_reaches_is_judged_where_he_would_play_the_ball() -> None:
    keeper = player("G", "home", 20.0, 34.0, "GK")  # hors de sa surface
    inside, outside = Vec2(12.0, 34.0), Vec2(22.0, 34.0)
    assert portee.player_ceiling_m(keeper, inside) > portee.player_ceiling_m(keeper, outside) == portee.player_ceiling_m(keeper)


def test_he_stops_at_a_still_ball_and_the_race_is_mirrored() -> None:
    keeper = player("G", "home", 5.0, 34.0, "GK")
    still = BallState(position=Vec2(25.0, 34.0), velocity=Vec2(0.0, 0.0))
    course = gardien.race(keeper, still, [keeper])
    assert course.rush and not course.passing and course.point == still.position
    keeper, ball, players = _through()
    home = gardien.race(keeper, ball, players)

    def flip(p: Vec2) -> Vec2:
        return Vec2(PITCH_LENGTH_M - p.x, PITCH_WIDTH_M - p.y)
    turned = [replace(p, team="away" if p.team == "home" else "home", position=flip(p.position)) for p in players]
    other = BallState(position=flip(ball.position), velocity=ball.velocity * -1.0, receiver="A", released_by="P", last_pass_team="home")
    away = gardien.race(turned[0], other, turned)
    assert away.rush is home.rush and away.keeper_s == pytest.approx(home.keeper_s)
    assert away.point.distance_to(flip(home.point)) < 1e-6


def test_a_keeper_at_full_speed_touches_the_ball_as_it_passes_and_does_not_turn_back() -> None:
    # cas vu en match pendant le ticket : lancé à 7,6 m/s, à un mètre du ballon qui vient vers lui, son élan le porte à
    # portée 0,1 s plus tard ; exiger un point exact au bord de sa portée lui annonçait 3 s, et il faisait demi-tour.
    keeper = replace(player("G", "home", 22.5, 40.2, "GK"), velocity=Vec2(5.1, 5.7))
    ball = BallState(position=Vec2(23.5, 40.7), velocity=Vec2(-6.2, 0.5), released_by="P", last_pass_team="away")
    touched = anticipation.first_touch(keeper, ball, anticipation.ball_track(ball))
    assert touched is not None and touched[0] < 0.2
    assert gardien.race(keeper, ball, [keeper, player("A", "away", 32.0, 40.0, "BU")], engaged=True).rush


def _run_out(keeper, ball, dt: float = 0.1) -> tuple[bool, float]:
    """Course entière du gardien, décidée par `cerveau.think` et jouée par `movement.step` : (il touche le ballon, plus
    grand saut (s) de son temps d'arrivée d'un pas à l'autre)."""
    previous, jump = None, 0.0
    for k in range(60):
        course = gardien.race(keeper, ball, [keeper], engaged=k > 0)
        if previous is not None:
            jump = max(jump, course.keeper_s - (previous - dt))
        previous = course.keeper_s
        out = cerveau.think(keeper, ball, [keeper], k * dt / 60.0, {})
        if not out.reason.startswith("sortie"):
            return False, jump
        before, start, track = keeper.position, ball.position, anticipation.ball_track(ball)
        keeper = movement.step(keeper, dt, out.target, 1.0, out.intensity, out.target_velocity, look_at=ball.position)
        ball.position = track.points[1][1]
        ball.velocity = freinage.step_velocity(ball.velocity, dt, False)
        if match._contacts(start, ball.position, dt, [keeper]):
            return True, jump
        assert before != keeper.position or k == 0
    return False, jump


@pytest.mark.parametrize("sideways", [-4.0, -2.0, 0.0, 2.0, 4.0])
def test_running_sideways_at_the_start_he_still_reaches_the_ball_he_judged_his(sideways: float) -> None:
    # il court dans la direction que suppose son temps d'arrivée, élan de côté compensé ; droit vers le point, il dérivait,
    # manquait le ballon de peu et faisait demi-tour (9 demi-tours sur 10 relus, `L101-demi-tours.log`)
    for y in (24.0, 34.0, 44.0):
        keeper = replace(player("G", "home", 10.0, 34.0, "GK"), velocity=Vec2(1.0, sideways))
        ball = BallState(position=Vec2(42.0, y), velocity=(Vec2(14.0, 38.0) - Vec2(42.0, y)).normalized() * 14.0)
        assert gardien.race(keeper, ball, [keeper]).rush
        touched, jump = _run_out(keeper, ball)
        assert touched and jump < 0.3, (sideways, y, jump)


def test_a_keeper_who_just_missed_his_control_is_not_already_at_the_ball() -> None:
    # vu en match : à 0,2 m du ballon mais interdit de contact 0,2 s, il « arrivait » en 0,0 s, sortait, puis renonçait
    keeper = player("G", "home", 16.5, 19.8, "GK")
    ball = BallState(position=Vec2(16.9, 19.8), velocity=Vec2(-7.0, 0.0))
    track = anticipation.ball_track(ball)
    assert anticipation.first_touch(keeper, ball, track, now_s=100.0)[0] == 0.0
    for name in ("control_ban_until_s", "unsettled_until_s", "offside_out_until"):
        held = replace(ball, **{name: {"G": 100.2}})
        assert portee.can_touch_from_s(keeper, held) == 100.2
        hit = anticipation.first_touch(keeper, held, track, now_s=100.0)
        assert hit is None or hit[0] >= 0.2 - 1e-9
        assert anticipation.first_touch(keeper, held, track, now_s=100.2)[0] == 0.0  # le délai passé, il le peut
    waiting = replace(ball, velocity=Vec2(0.0, 0.0), control_ban_until_s={"G": 100.2})
    assert anticipation.first_touch(keeper, waiting, anticipation.ball_track(waiting), now_s=100.0)[0] == pytest.approx(0.2)


def test_a_player_on_the_ground_runs_only_once_up_and_the_keeper_goes_against_a_grounded_attacker() -> None:
    keeper, attacker = player("G", "home", 10.0, 34.0, "GK"), player("A", "away", 30.0, 34.0, "BU")
    ball = BallState(position=Vec2(22.0, 34.0), velocity=Vec2(0.0, 0.0))
    track, players = anticipation.ball_track(ball), [keeper, attacker]
    free = anticipation.first_touch(attacker, ball, track, now_s=100.0)[0]
    assert not gardien.race(keeper, ball, players, now_s=100.0).rush
    ball.down_until_s = ball.unsettled_until_s = {"A": 101.5}
    assert anticipation.first_touch(attacker, ball, track, now_s=100.0)[0] == pytest.approx(free + 1.5, abs=1e-3)
    assert gardien.race(keeper, ball, players, now_s=100.0).rush


def _lob() -> tuple[BallState, tuple[float, Vec2]]:
    """Passe adverse levée dans le dos de la défense, et (instant, place) où elle retombe."""
    ball = BallState(position=Vec2(54.0, 34.0), velocity=Vec2(-16.0, 0.0), vz=9.0, released_by="P", last_pass_team="away")
    return ball, next((t, place) for t, place, z in anticipation.ball_track(ball).points if t > 0.5 and z <= 0.3)


@pytest.mark.parametrize(("gap_m", "goes"), [(6.0, True), (-3.0, False)])
def test_long_ball_behind_the_defence_he_takes_it_unless_the_attacker_is_ahead(gap_m: float, goes: bool) -> None:
    # scène de la fiche : gardien à 18 m de son but, passe levée dans le dos ; quand elle retombe, l'attaquant lancé (7 m/s) est
    # 6 m derrière le point de chute (elle est trop longue pour lui) ou 3 m devant
    keeper = player("G", "home", 18.0, 34.0, "GK")
    ball, (when, landing) = _lob()
    assert 20.0 < landing.x < 22.0
    attacker = replace(player("A", "away", landing.x + gap_m + 7.0 * when, 34.0, "BU"), velocity=Vec2(-7.0, 0.0))
    players = [keeper, attacker]
    _think(keeper, ball, players, 0.0)
    assert _think(keeper, ball, players, anticipation.reaction_delay_s(keeper)).reason.startswith("sortie") is goes


def test_the_search_step_is_the_step_of_the_engine() -> None:
    assert anticipation.TRACK_STEP_S == match.TICK_SECONDS
    # l'horizon n'est jamais atteint : un ballon à 30 m/s, la passe la plus rapide, s'arrête avant
    assert anticipation.ball_track(BallState(position=Vec2(1.0, 34.0), velocity=Vec2(30.0, 0.0))).points[-1][0] < anticipation.TRACK_HORIZON_S


def _path(*points: tuple[float, float, float], stops: bool = False) -> anticipation.BallTrack:
    """Vol écrit à la main, de l'instant 0 au dernier point par pas de 0,1 s : (instant, x, hauteur), sur l'axe y = 34."""
    out = []
    for (t0, x0, z0), (t1, x1, z1) in zip(points, points[1:]):
        steps = round((t1 - t0) / anticipation.TRACK_STEP_S)
        out += [(t0 + k * 0.1, Vec2(x0 + (x1 - x0) * k / steps, 34.0), z0 + (z1 - z0) * k / steps) for k in range(steps)]
    t, x, z = points[-1]
    return anticipation.BallTrack(out + [(t, Vec2(x, 34.0), z)], stops)


def test_a_ball_over_his_head_is_his_only_once_it_has_come_down() -> None:
    keeper, field = player("G", "home", 10.0, 34.0, "GK"), player("D", "home", 10.0, 34.0, "DC")
    loose = BallState(position=Vec2(10.0, 34.0), velocity=Vec2(0.0, 0.0))
    over = _path((0.0, 10.0, 6.0), (1.0, 10.0, 6.0))  # à sa place, mais bien au-dessus de lui
    assert anticipation.first_touch(keeper, loose, over) is None
    falling = _path((0.0, 10.0, 6.0), (2.0, 10.0, 0.0))  # 3 m/s : ses mains le prennent plus haut, donc plus tôt, qu'une tête
    hands, head = (anticipation.first_touch(p, loose, falling)[0] for p in (keeper, field))
    for p, when in ((keeper, hands), (field, head)):
        assert 6.0 - 3.0 * when <= portee.player_ceiling_m(p) + 1e-9 < 6.0 - 3.0 * (when - 0.1)
    assert hands < head


@pytest.mark.parametrize(("contact_x", "touches"), [(15.5, True), (18.5, False)])
def test_his_hands_count_at_the_place_of_the_contact_not_where_he_stands(contact_x: float, touches: bool) -> None:
    keeper = player("G", "home", 17.0, 34.0, "GK")  # un demi-mètre hors de sa surface, à 1,5 m des deux ballons
    inside, outside = Vec2(15.5, 34.0), Vec2(18.5, 34.0)
    height = (portee.player_ceiling_m(keeper, inside) + portee.player_ceiling_m(keeper, outside)) / 2  # mains seulement
    loose = BallState(position=Vec2(contact_x, 34.0), velocity=Vec2(0.0, 0.0))
    hit = anticipation.first_touch(keeper, loose, _path((0.0, contact_x, height), (3.0, contact_x, height)))
    assert (hit is not None) is touches


def test_a_ball_that_leaves_the_pitch_is_not_waited_for() -> None:
    # il file en sortie de but à 25 m/s, à 24 m du gardien ; le même dernier point, ballon arrêté, serait à lui
    keeper = player("G", "home", 4.0, 34.0, "GK")
    out = BallState(position=Vec2(12.0, 10.0), velocity=Vec2(-25.0, 0.0), last_pass_team="away")
    track = anticipation.ball_track(out)
    assert not track.stops and 0.0 <= track.points[-1][1].x < 2.5
    assert anticipation.first_touch(keeper, out, track) is None
    assert anticipation.first_touch(keeper, out, replace(track, stops=True)) is not None
    decision = _think(keeper, out, [keeper], 0.0)
    assert decision.reason == "placement : le ballon ne passe pas à sa portée, il garde sa place"
    side = BallState(position=Vec2(30.0, 60.0), velocity=Vec2(0.0, 20.0), last_pass_team="away")  # en touche
    assert not anticipation.ball_track(side).stops and not gardien.race(keeper, side, [keeper]).rush
    still = BallState(position=Vec2(30.0, 34.0), velocity=Vec2(-6.0, 0.0))
    assert anticipation.ball_track(still).stops


def test_a_grounded_player_has_lost_his_speed_and_a_ban_ends_inside_a_step() -> None:
    attacker = replace(player("A", "away", 30.0, 34.0, "BU"), velocity=Vec2(-7.0, 0.0))
    ball = BallState(position=Vec2(22.0, 34.0), velocity=Vec2(0.0, 0.0), down_until_s={"A": 101.5}, unsettled_until_s={"A": 101.5})
    track = anticipation.ball_track(ball)
    from_rest = anticipation.first_touch(replace(attacker, velocity=Vec2(0.0, 0.0)), ball, track, now_s=101.5)[0]
    assert anticipation.first_touch(attacker, ball, track, now_s=100.0)[0] == pytest.approx(1.5 + from_rest, abs=1e-3)
    keeper = player("G", "home", 10.0, 34.0, "GK")
    rolling = BallState(position=Vec2(10.3, 34.0), velocity=Vec2(-1.0, 0.0), control_ban_until_s={"G": 100.25})
    when, where = anticipation.first_touch(keeper, rolling, anticipation.ball_track(rolling), now_s=100.0)
    assert when == pytest.approx(0.25, abs=1e-6)  # entre deux pas du calcul
    assert keeper.position.distance_to(where) <= portee.CONTROL_RADIUS_M


@pytest.mark.parametrize(("gap_m", "taker"), [(6.0, "G"), (-3.0, "A")])
def test_long_ball_played_out_by_the_engine_the_first_to_the_ball_takes_it(gap_m: float, taker: str) -> None:
    # même scène que la précédente, jouée par le moteur entier jusqu'au premier contact, l'attaquant courant avec son vrai cerveau
    ball, (when, landing) = _lob()
    attacker = replace(player("A", "away", landing.x + gap_m + 7.0 * when, 34.0, "BU"), velocity=Vec2(-7.0, 0.0))
    for seed in range(5):
        scene = Scene.full([player("G", "home", 18.0, 34.0, "GK"), attacker])
        scene.ball = _lob()[0]
        seed_scene(seed)
        assert run(scene, 8.0, until=lambda s: s.ball.last_toucher in ("G", "A")), seed
        assert scene.ball.last_toucher == scene.ball.holder == taker, (seed, scene.now_s)
