"""Lecteurs de la défense et du receveur sur le temps d'arrivée commun (ticket v2-realisme/L164b, DEC-210) : la lecture
de passe (`anticipation.reading_point`, `pass_readers`), le point de rencontre (`meeting_point`), le point d'attaque
aérien (`aerial_attack`) et l'instrument des grosses occasions (`occasion._arrival_s`) lisent `movement.time_to_reach_s`
(élan, montée en vitesse selon Acceleration, réserves) au lieu de distance / vitesse de pointe ; côté ballon de la
lecture, la trajectoire freinée au sol (`freinage.travel_time_s`)."""

from __future__ import annotations

from v2engine import freinage, occasion
from v2engine.anticipation import aerial_attack, pass_readers, reading_point
from v2engine.condition import PlayerCondition, effective_rating
from v2engine.geometry import Vec2
from v2engine.movement import PlayerState, max_speed_mps, time_to_reach_s
from v2engine.portee import LEG_REACH_M
from tests.scenes import reception_on_the_ground as meeting_point

START = Vec2(0.0, 34.0)
AIM = Vec2(30.0, 34.0)


def _player(x: float, y: float, acceleration: int = 60, velocity: Vec2 = Vec2(0.0, 0.0)) -> PlayerState:
    return PlayerState(name="D", team="away", poste="DC", position=Vec2(x, y), velocity=velocity, pace=60,
                       acceleration=acceleration, stamina=60, home_target=Vec2(x, y))


def _old_criterion(player: PlayerState, along: float, speed: float, offset: float) -> bool:
    """Ancien filtre de `pass_readers` (avant le L164b) : vitesse de pointe contre ballon à vitesse constante."""
    return not (offset / max_speed_mps(effective_rating(player, "Pace")) > along / speed)


def test_a_standing_defender_3_m_from_the_pass_no_longer_reads_it() -> None:
    """Arrêté à 3 m de la trajectoire, 6 m après le passeur, passe à 15 m/s : l'ancien critère l'admettait (0,34 s
    contre 0,40 s) ; parti arrêté, il lui faut environ 1 s, le ballon y passe en 0,44 s."""
    defender = _player(6.0, 37.0)
    assert _old_criterion(defender, 6.0, 15.0, 3.0)
    assert reading_point(START, Vec2(15.0, 0.0), AIM, defender) is None
    assert time_to_reach_s(defender, Vec2(6.0, 34.0)) > freinage.travel_time_s(6.0, 15.0)


def test_a_defender_reads_a_slowing_pass_he_would_miss_at_constant_speed() -> None:
    """Passe à 10 m/s, défenseur à 7 m de la trajectoire, 15 m après le passeur : à vitesse constante le ballon y serait
    en 1,5 s, il lui faut 1,7 s ; le ballon freiné n'y arrive qu'en 2,1 s : il la lit (côté ballon, DEC-210)."""
    defender = _player(15.0, 41.0)
    reach = time_to_reach_s(defender, Vec2(15.0, 34.0))
    assert 15.0 / 10.0 < reach < freinage.travel_time_s(15.0, 10.0)
    assert reading_point(START, Vec2(10.0, 0.0), AIM, defender) == Vec2(15.0, 34.0)


def test_a_pass_that_stops_before_the_point_is_always_reachable() -> None:
    """Passe molle à 5 m/s, arrêtée vers 8,4 m : le ballon n'atteint jamais le point du défenseur, à 20 m ; il y est
    avant lui (`travel_time_s` vaut `None`)."""
    defender = _player(20.0, 41.0)
    assert freinage.travel_time_s(20.0, 5.0) is None
    assert reading_point(START, Vec2(5.0, 0.0), AIM, defender) == Vec2(20.0, 34.0)


def test_a_defender_behind_the_passer_is_not_a_reader() -> None:
    """Derrière le passeur (avancée bornée à 0) : le ballon est au point à l'instant 0, il n'y est pas."""
    assert reading_point(START, Vec2(15.0, 0.0), AIM, _player(-2.0, 35.0)) is None


def test_pass_readers_keeps_the_reading_draw_for_eligible_defenders_only() -> None:
    eligible, late = _player(15.0, 41.0), _player(6.0, 37.0)
    late.name = "L"
    readers = pass_readers(START, Vec2(10.0, 0.0), AIM, [eligible, late])
    assert "L" not in readers
    assert set(readers) <= {"D"}


def test_acceleration_99_reads_a_pass_that_acceleration_11_cannot_reach() -> None:
    """Attribut 99 contre 11 (Acceleration, `movement.accel_tau_s`) : arrêté à 3 m d'une passe à 12 m/s, 10 m après le
    passeur ; le ballon y est en 1,00 s ; Acceleration 99 y est en 0,96 s, Acceleration 11 en 1,15 s (Pace égale)."""
    fast, slow = _player(10.0, 37.0, acceleration=99), _player(10.0, 37.0, acceleration=11)
    ball_s = freinage.travel_time_s(10.0, 12.0)
    assert time_to_reach_s(fast, Vec2(10.0, 34.0)) <= ball_s < time_to_reach_s(slow, Vec2(10.0, 34.0))
    assert reading_point(START, Vec2(12.0, 0.0), AIM, fast) == Vec2(10.0, 34.0)
    assert reading_point(START, Vec2(12.0, 0.0), AIM, slow) is None


def test_a_running_defender_reads_what_a_standing_one_cannot() -> None:
    """À 3 m d'une passe à 15 m/s, 8 m après le passeur : arrêté, il n'y est pas à temps ; lancé vers la trajectoire à\n    6 m/s, son élan le rend lecteur (le temps d'arrivée commun le compte)."""
    standing, running = _player(8.0, 37.0), _player(8.0, 37.0, velocity=Vec2(0.0, -6.0))
    assert reading_point(START, Vec2(15.0, 0.0), AIM, standing) is None
    assert reading_point(START, Vec2(15.0, 0.0), AIM, running) == Vec2(8.0, 34.0)


def test_a_standing_receiver_meets_the_ball_further_than_at_top_speed() -> None:
    """Receveur arrêté à 3 m de la trajectoire : le ballon y vient à sa portée de contact au temps d'arrivée commun
    (depuis le `L195` ; avant, il fallait que son centre l'atteigne), et plus loin que celui de l'ancienne loi (vitesse
    de pointe dès le premier instant)."""
    receiver = _player(45.0, 37.0)
    ball_position, ball_velocity = Vec2(30.0, 34.0), Vec2(15.0, 0.0)
    point = meeting_point(receiver, ball_position, ball_velocity)
    vmax = max_speed_mps(effective_rating(receiver, "Pace"))
    t = 0.0
    while receiver.position.distance_to(freinage.position_after(ball_position, ball_velocity, t)) > vmax * t:
        t += 0.1
    old = freinage.position_after(ball_position, ball_velocity, t)
    assert point.x > old.x + 0.5
    t_new = freinage.travel_time_s(point.x - ball_position.x, ball_velocity.length())
    gap = point - receiver.position
    assert time_to_reach_s(receiver, point - gap * (LEG_REACH_M / gap.length())) <= t_new + 1e-6


def test_aerial_arrival_is_the_common_arrival_time() -> None:
    """Ballon aérien : l'instant d'arrivée exposé (`AerialReach.arrival_s`) est le temps d'arrivée commun au point."""
    player = _player(20.0, 40.0)
    reach = aerial_attack(player, Vec2(0.0, 34.0), Vec2(16.0, 0.0), 0.5, 7.0)
    assert reach.arrival_s == time_to_reach_s(player, reach.point)
    if reach.on_time:
        assert reach.arrival_s <= reach.contact_s + 1e-6


def test_occasion_arrival_is_the_common_arrival_time_to_touch_range() -> None:
    """Instrument des grosses occasions : temps d'arrivée commun jusqu'au point à `TOUCH_M` du ballon sur la ligne du
    joueur ; 0 s'il est déjà à portée."""
    player = _player(10.0, 34.0)
    point = Vec2(20.0, 34.0)
    assert occasion._arrival_s(player, point) == time_to_reach_s(player, Vec2(20.0 - occasion.TOUCH_M, 34.0))
    assert occasion._arrival_s(player, Vec2(10.3, 34.0)) == 0.0

def test_reaches_by_is_the_exact_comparison_on_a_grid_of_cases() -> None:
    """Optimisation exacte (L164b, DEC-211) : `movement.reaches_by` rend `time_to_reach_s(...) <= t` sur une grille de cas
    (arrêté, lancé vers le point ou à l'opposé, plus rapide que sa vitesse atteignable, réserves vides) ; idem pour
    `occasion._arrives_by` contre `_arrival_s(...) <= t`."""
    import itertools

    from v2engine.movement import reaches_by

    for (vx, vy), (energy, sprint), acc, dist, t in itertools.product(
            ((0.0, 0.0), (6.0, 0.0), (-6.0, 0.0), (0.0, 5.0), (11.0, 0.0)), ((1.0, 1.0), (0.2, 0.0)), (11, 60, 99),
            (0.0, 0.3, 0.41, 2.0, 7.5, 20.0), (0.0, 0.05, 0.4, 1.0, 1.7, 3.0, 8.0)):
        p = _player(0.0, 34.0, acceleration=acc, velocity=Vec2(vx, vy))
        p.condition = PlayerCondition(energy=energy, sprint_energy=sprint)
        point = Vec2(dist, 34.0)
        assert reaches_by(p, point, t) == (time_to_reach_s(p, point) <= t)
        assert occasion._arrives_by(p, point, t) == (occasion._arrival_s(p, point) <= t)
