"""Tests du moteur V2, Phase 1 (déplacement) -- voir docs/PLAN_V2.md, critères d'acceptation.
Lecture seule de la V1 (`ligue1sim.clubs`/`ligue1sim.players`) : aucun fichier protégé importé."""

from __future__ import annotations

import pytest

from ligue1sim.clubs import load_clubs
from ligue1sim.players import Player
from ligue1sim.season import CLUBS_PATH

from v2engine.attributes import player_attribute
from v2engine.ball_state import BallState
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2
from v2engine.match import CONTROL_RADIUS_M, PLAYER_RADIUS_M, _resolve_player_collisions, _step_ball, simulate_match
from v2engine.movement import (ACCELERATION_COST_M, AEROBIC_SPEED_MPS, FAST_RUN_COST, KMH_TO_MS, SPRINT_SPEED_MPS,
                               WALK_SPEED_MPS, PlayerState, accel_tau_s, energy_factor, max_speed_mps, spend_energy,
                               step)


def _player_state(name: str = "P", pace: float = 60, acceleration: float = 60, stamina: float = 60,
                   position: Vec2 = Vec2(0.0, 0.0), attributes: dict[str, int] | None = None) -> PlayerState:
    return PlayerState(
        name=name, team="home", poste="BU", position=position, velocity=Vec2(0.0, 0.0),
        pace=pace, acceleration=acceleration, stamina=stamina, home_target=position, attributes=attributes,
    )


def _run_toward_target(state: PlayerState, target: Vec2, *, dt: float = 0.1, n_ticks: int = 50, minute: float = 0.0) -> PlayerState:
    for _ in range(n_ticks):
        state = step(state, dt, target, minute)
    return state


def test_higher_pace_covers_more_distance_in_same_time() -> None:
    target = Vec2(100.0, 0.0)
    slow = _run_toward_target(_player_state(pace=10), target)
    fast = _run_toward_target(_player_state(pace=99), target)

    assert fast.position.distance_to(Vec2(0.0, 0.0)) > slow.position.distance_to(Vec2(0.0, 0.0))


def test_higher_acceleration_reaches_max_speed_sooner() -> None:
    assert accel_tau_s(99) < accel_tau_s(5)


def _sprint_then_walk(stamina: float, sprint_s: float = 60.0, walk_s: float = 60.0) -> tuple[float, float, float]:
    """Ticket v2-realisme/12e : réserve après `sprint_s` au sprint (cible lointaine), puis après `walk_s` sur place."""
    state = _player_state(stamina=stamina)
    state = _run_toward_target(state, Vec2(10_000.0, 0.0), n_ticks=int(sprint_s / 0.1))
    after_sprint, speed = state.condition.energy, state.velocity.length()
    state = _run_toward_target(state, state.position, n_ticks=int(walk_s / 0.1))
    return after_sprint, speed, state.condition.energy


def test_a_long_sprint_empties_the_reserve_and_walking_refills_it_partly(monkeypatch) -> None:
    """Scène du ticket 12e, durée revue au L109 (coût au carré de l'excès : 60 s ne suffisent plus) : 5 min à fond,
    vitesse max réduite ; 60 s de marche, remontée partielle. Réserve rapide (ticket 12f) neutralisée : la scène isole la
    réserve lente du 12e (l'interaction est testée à part)."""
    monkeypatch.setattr("v2engine.movement.SPRINT_RESERVE_M", float("inf"))
    after_sprint, speed, after_walk = _sprint_then_walk(55, sprint_s=300.0)
    assert after_sprint < 0.8 and speed < max_speed_mps(60) * 0.98  # réserve sous le genou : vitesse max réduite
    assert after_sprint < after_walk < 1.0  # remontée partielle


def test_high_stamina_tires_later_and_recovers_faster(monkeypatch) -> None:
    """Stamina 99 contre 11 : baisse plus tardive, recharge plus rapide ; le début du match ne dépend plus de la
    minute (la réserve est pleine). Réserve rapide (ticket 12f) neutralisée : la scène isole la réserve lente du 12e."""
    monkeypatch.setattr("v2engine.movement.SPRINT_RESERVE_M", float("inf"))
    low, high = _sprint_then_walk(11, 200.0), _sprint_then_walk(99, 200.0)  # L109 : 40 s ne fatiguent plus
    assert high[0] > low[0] and high[1] > low[1]
    assert high[2] - high[0] > low[2] - low[0]
    assert energy_factor(1.0) == 1.0 and energy_factor(0.0) < energy_factor(0.4) < 1.0


def test_a_long_sprint_is_held_at_the_sprint_threshold_and_spares_the_slow_reserve(monkeypatch) -> None:
    """Interaction des tickets 12e et 12f : 60 s de course à fond, la réserve rapide vidée plafonne la vitesse au seuil
    de sprint (25 km/h) ; la réserve lente se vide donc moins qu'avec une réserve rapide infinie."""
    after_sprint, speed, _ = _sprint_then_walk(55)
    assert speed == pytest.approx(SPRINT_SPEED_MPS, abs=0.1)
    monkeypatch.setattr("v2engine.movement.SPRINT_RESERVE_M", float("inf"))
    unbounded, _, _ = _sprint_then_walk(55)
    assert after_sprint > unbounded


def test_a_busy_player_has_less_reserve_than_a_thrifty_one_with_the_same_stamina() -> None:
    """Complément de l'audit (12e) : même Stamina, 70 minutes ; l'un fait un sprint de 6 s par minute, l'autre trotte
    (L109 : le trot est neutre, il ne recharge pas le sprinteur entre deux efforts)."""
    busy, thrifty = 1.0, 1.0
    for _ in range(70):
        for _ in range(60):
            busy = spend_energy(busy, 60, 8.0, 0.1)  # 6 s au sprint
        for _ in range(540):
            busy = spend_energy(busy, 60, 3.0, 0.1)
            thrifty = spend_energy(thrifty, 60, 3.0, 0.1)
        for _ in range(60):
            thrifty = spend_energy(thrifty, 60, 3.0, 0.1)
    assert busy < 0.7 < thrifty == 1.0


def test_missing_attributes_fall_back_to_neutral_default() -> None:
    no_attributes = Player(prenom="A", nom="N", nationalite="FRA", age=25, poste="BU", note=65.0,
                            club="C", championnat="Ligue 1", attributes=None)
    assert player_attribute(no_attributes, "Pace") == 60

    partial_attributes = Player(prenom="B", nom="N", nationalite="FRA", age=25, poste="BU", note=65.0,
                                 club="C", championnat="Ligue 1", attributes={"Finishing": 80})
    assert player_attribute(partial_attributes, "Pace") == 60
    assert player_attribute(partial_attributes, "Finishing") == 80


def test_step_keeps_player_attributes() -> None:
    # Régression : `step` reconstruisait le joueur sans ses attributs, qui retombaient tous à la valeur par défaut
    # (60) dès le 2ᵉ tick -- passes, contrôles, tacles et tirs ignoraient alors les vraies notes.
    state = _run_toward_target(_player_state(attributes={"Passing": 90}), Vec2(10.0, 0.0), n_ticks=3)
    assert player_attribute(state, "Passing") == 90


def test_overlapping_players_are_pushed_apart() -> None:
    a = _player_state(name="A", position=Vec2(50.0, 34.0))
    b = _player_state(name="B", position=Vec2(50.1, 34.0))  # chevauchement (rayon 0.3 m chacun)
    players = [a, b]

    _resolve_player_collisions(players)

    assert players[0].position.distance_to(players[1].position) >= 2 * PLAYER_RADIUS_M - 1e-6


def test_ball_at_contact_either_held_or_deflected_never_stuck_overlapping(monkeypatch) -> None:
    """Depuis la Phase 2 (contact/contrôle), un ballon à portée d'un joueur est soit contrôlé
    (tenu exactement à sa position -- comportement voulu, voir test_v2engine_possession.py), soit
    dévié s'il rate son contrôle -- jamais figé en superposition sans que l'un ou l'autre se
    produise."""
    runner = _player_state(position=Vec2(50.0, 34.0))
    runner.velocity = Vec2(5.0, 0.0)
    ball = BallState(position=Vec2(50.0, 34.0), velocity=Vec2(0.0, 0.0))  # superposé au joueur

    monkeypatch.setattr("v2engine.match.attempt_control", lambda player, *args: False)
    _step_ball(ball, 0.1, [runner])

    assert ball.holder is None
    assert ball.velocity.length() > 0.0  # a reçu une vitesse de l'interaction, pas resté immobile
    assert ball.position.distance_to(runner.position) >= CONTROL_RADIUS_M - 1e-6


def test_full_short_match_runs_without_crashing() -> None:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    trace = simulate_match(clubs[0], clubs[1], duration_minutes=2.0, tick_seconds=0.2, record_every=5)

    assert len(trace.ticks) > 0
    first_tick = trace.ticks[0]
    assert len(first_tick.players) == 22
    for snapshot in first_tick.players:
        assert 0.0 <= snapshot.position.x <= PITCH_LENGTH_M
        assert 0.0 <= snapshot.position.y <= PITCH_WIDTH_M
    assert 0.0 <= first_tick.ball.position.x <= PITCH_LENGTH_M
    # réserve d'énergie tracée par joueur (ticket v2-realisme/12e) : bornée, et entamée par quelqu'un en 2 minutes
    energies = [s.energy for s in trace.ticks[-1].players]
    assert all(0.0 <= e <= 1.0 for e in energies) and min(energies) < 1.0


def _cost(speed_mps: float, dt: float = 1.0, gain: float = 0.0, stamina: float = 55.0) -> float:
    """Réserve dépensée (m) en `dt` secondes à `speed_mps` (négatif : recharge)."""
    from v2engine.movement import EFFORT_SCALE, _RESERVE_POINTS, _lerp
    return (1.0 - spend_energy(1.0 - 0.5, stamina, speed_mps, dt, gain) - 0.5) * _lerp(stamina, _RESERVE_POINTS) / EFFORT_SCALE


def test_a_sprint_costs_far_more_than_a_fast_run() -> None:
    """Ticket v2-realisme/L109 : coût au carré de l'excès au-dessus de 14,4 km/h ; un sprint à 30 km/h coûte environ
    11 fois plus par seconde qu'une course à 19 km/h (3,3 fois avec le coût linéaire du 12e)."""
    sprint, run = _cost(30.0 * KMH_TO_MS), _cost(19.0 * KMH_TO_MS)
    assert sprint == pytest.approx(FAST_RUN_COST * (30.0 * KMH_TO_MS - AEROBIC_SPEED_MPS) ** 2)
    assert 11.0 < sprint / run < 12.0


def test_effort_and_rest_count_as_on_ninety_minutes_in_a_short_match() -> None:
    """`format-court/01` : la fatigue d'un match de 90 min tient dans le match court ; sans ce facteur, un attaquant finit
    à 0,87 au lieu de 0,64. Le facteur suit la durée jouée (`format-court/03i`) : 3 pour 26,4 minutes, 2,75 pour 28,8.
    Stamina 55 : réserve de 1 000 m."""
    from v2engine.horloge import MATCH_MINUTES
    from v2engine.movement import EFFORT_SCALE
    assert EFFORT_SCALE * MATCH_MINUTES == pytest.approx(3.0 * 26.4)
    sprint = 1.0 - spend_energy(1.0, 55.0, 8.0, 1.0)
    assert sprint == pytest.approx(2.75 * FAST_RUN_COST * (8.0 - AEROBIC_SPEED_MPS) ** 2 / 1000.0)
    assert spend_energy(0.5, 55.0, 1.0, 1.0) - 0.5 == pytest.approx(2.75 * 0.075 / 1000.0)


def test_the_trot_is_neutral_and_only_walking_recovers() -> None:
    """L109 : de 7,2 à 14,4 km/h, ni coût ni recharge ; sous 7,2 km/h sans accélérer, recharge (moitié du 12e)."""
    assert _cost(3.0) == pytest.approx(0.0) and _cost(AEROBIC_SPEED_MPS) == pytest.approx(0.0)
    assert _cost(WALK_SPEED_MPS) == pytest.approx(0.0)
    assert _cost(1.0) == pytest.approx(-0.075)  # Stamina 55 : 0,075 m/s
    assert _cost(1.0, gain=0.2) == pytest.approx(ACCELERATION_COST_M * 0.2)  # accélérer en marchant ne recharge pas


def test_each_acceleration_costs_its_speed_gain() -> None:
    """L109 : chaque m/s gagné coûte 0,1 m de réserve, quelle que soit l'allure ; freiner ne coûte rien."""
    assert _cost(3.0, dt=0.1, gain=1.0) == pytest.approx(ACCELERATION_COST_M)
    assert _cost(6.0, dt=0.1, gain=1.0) == pytest.approx(ACCELERATION_COST_M + FAST_RUN_COST * 4.0 * 0.1)
    assert _cost(3.0, dt=0.1, gain=-1.0) == pytest.approx(0.0)


def test_arrived_on_a_moving_target_he_runs_at_its_speed() -> None:  # ticket v2-realisme/L134 (DEC-027)
    moving = _player_state(position=Vec2(50.0, 30.0))
    moving.velocity, moving.facing = Vec2(1.5, 0.0), Vec2(1.0, 0.0)
    after = step(moving, 0.1, Vec2(50.05, 30.0), 0.0, 1.0, Vec2(1.5, 0.0))
    assert abs(after.velocity.x - 1.5) < 1e-9 and abs(after.velocity.y) < 1e-9  # à sa vitesse, sans freiner
    still = step(moving, 0.1, Vec2(50.05, 30.0), 0.0, 1.0)  # cible immobile : il s'arrête, comme avant
    assert still.velocity.length() < moving.velocity.length()
