"""Ticket v2-realisme/L164d (dette D-98, DEC-288) : rejoindre une cible en mouvement. Le presseur en place est comparé au
candidat sur le temps pour rejoindre le porteur là où il sera (`movement.time_to_meet_s`), sans marge ni coefficient."""

from __future__ import annotations

import math
import random

import pytest

from v2engine import match, movement
from v2engine.defense import COUVERTURE, PRESSEUR, DefensiveRoles, arrival_time_s
from v2engine.geometry import PITCH_LENGTH_M, Vec2, clamp_to_pitch
from v2engine.movement import PlayerState, can_be_at, time_to_meet_s, time_to_reach_s

STILL = Vec2(0.0, 0.0)


def _player(velocity=(0.0, 0.0), x: float = 50.0, y: float = 34.0, name: str = "A", team: str = "home",
            **notes) -> PlayerState:
    notes = {"Pace": 60, "Acceleration": 60, "Agility": 60, "Stamina": 60, "Anticipation": 60, **notes}
    return PlayerState(name=name, team=team, poste="DC", position=Vec2(x, y), velocity=Vec2(*velocity), pace=notes["Pace"],
                       acceleration=notes["Acceleration"], stamina=60, home_target=Vec2(x, y), attributes=notes)


def _fastest_real_run(player: PlayerState, place: Vec2, velocity: Vec2) -> float:
    """Meilleure course du vrai `step` jusqu'à la cible (0,15 m près) : direction constante, puis cible visée."""
    best = math.inf
    for k in range(72):
        aim = Vec2(math.cos(math.pi * k / 36), math.sin(math.pi * k / 36))
        for hold in (0.0, 0.4, 99.0):
            state, t = player, 0.0
            while t < min(best, 9.0):
                target = state.position + aim * 40.0 if t < hold else clamp_to_pitch(place + velocity * t)
                state = movement.step(state, 0.05, target, 0.0, target_velocity=STILL if t < hold else velocity)
                t += 0.05
                if state.position.distance_to(clamp_to_pitch(place + velocity * t)) <= 0.15:
                    best = t
    return best


def test_search_step_is_the_engine_tick() -> None:
    assert movement.MEETING_STEP_S == match.TICK_SECONDS


def test_a_still_target_gives_the_common_arrival_time() -> None:
    """Cible immobile : à l'identique ; presque immobile : le même temps, par la recherche."""
    rng = random.Random(1)
    for _ in range(200):
        player = _player((rng.uniform(-7, 7), rng.uniform(-5, 5)), Agility=rng.randint(20, 95))
        point = Vec2(50.0 + rng.uniform(-12, 12), 34.0 + rng.uniform(-12, 12))
        assert arrival_time_s(player, point) == time_to_meet_s(player, point, STILL) == time_to_reach_s(player, point)
        assert time_to_meet_s(player, point, Vec2(1e-7, 0.0)) == pytest.approx(time_to_reach_s(player, point), abs=1e-4)


@pytest.mark.parametrize("velocity, place, run", [
    ((-5.0, 0.0), (51.5, 34.0), (-6.0, 0.0)),  # il recule devant le porteur
    ((-6.0, 0.0), (51.5, 35.0), (-6.0, 0.0)),  # il court avec lui
    ((0.0, 0.0), (48.0, 34.0), (-7.0, 0.0)),  # le porteur l'a dépassé
    ((0.0, 0.0), (60.0, 34.0), (-6.0, 0.0)),  # le porteur vient sur lui
])
def test_the_meeting_follows_the_real_run(velocity, place, run) -> None:
    player, place, run = _player(velocity), Vec2(*place), Vec2(*run)
    assert time_to_meet_s(player, place, run) == pytest.approx(_fastest_real_run(player, place, run), abs=0.2)


def test_the_meeting_is_the_first_instant_he_can_be_there() -> None:
    """Contre un balayage à 0,002 s : ni plus tard, ni plus tôt."""
    rng = random.Random(2)
    for _ in range(100):
        player = _player((rng.uniform(-7, 7), rng.uniform(-5, 5)), Agility=rng.randint(20, 95))
        place = Vec2(50.0 + rng.uniform(-12, 12), 34.0 + rng.uniform(-12, 12))
        run, t = Vec2(rng.uniform(-7, 7), rng.uniform(-5, 5)), 0.0
        while not can_be_at(player, clamp_to_pitch(place + run * t), t):
            t += 0.002
        assert t - 0.0021 <= time_to_meet_s(player, place, run) <= t + 1e-6


def test_a_brief_crossing_between_two_steps_is_found() -> None:
    """Cible toute proche, qui croise le joueur moins d'un pas de recherche puis lui échappe : ce passage compte. Contre un
    balayage à 0,001 s ; au moins 5 cas où une recherche au seul pas de 0,1 s l'aurait manqué."""
    rng, brief = random.Random(5), 0
    for _ in range(1500):
        player = _player((rng.uniform(-6, 6), rng.uniform(-6, 6)), Agility=rng.randint(11, 99), Pace=rng.randint(11, 99))
        place = Vec2(50.0 + rng.uniform(-1, 1), 34.0 + rng.uniform(-1, 1))
        run = Vec2(rng.uniform(-6, 6), rng.uniform(-6, 6))
        found, t = time_to_meet_s(player, place, run), 0.0
        while t < found - 0.001 and not can_be_at(player, clamp_to_pitch(place + run * t), t):
            t += 0.001
        assert found == pytest.approx(t, abs=0.0021)
        assert can_be_at(player, clamp_to_pitch(place + run * found), found)  # jamais trop tôt
        step = 0.0
        while not can_be_at(player, clamp_to_pitch(place + run * step), step):
            step += movement.MEETING_STEP_S
        brief += step > found + movement.MEETING_STEP_S
    assert brief >= 5


def test_having_passed_the_point_before_is_not_being_there() -> None:
    """Lancé à 8 m/s, il passe tôt à 0,5 m devant lui ; une seconde plus tard il en est loin et n'a pas pu revenir."""
    player, point = _player((8.0, 0.0), Agility=20), Vec2(50.5, 34.0)
    assert time_to_reach_s(player, point) < 0.1
    assert can_be_at(player, point, time_to_reach_s(player, point)) and not can_be_at(player, point, 0.6)


def test_a_faster_target_still_gives_a_finite_time() -> None:
    """Porteur plus rapide que lui : il ne le rejoint qu'au bord du terrain, en un temps fini."""
    slow = _player(Pace=20)
    met = time_to_meet_s(slow, Vec2(52.0, 34.0), Vec2(12.0, 0.0))
    assert met >= (PITCH_LENGTH_M - 52.0) / 12.0 and math.isfinite(met)
    assert met == pytest.approx(time_to_reach_s(slow, Vec2(PITCH_LENGTH_M, 34.0)), abs=1e-3)


def _presser(incumbent: PlayerState, best: PlayerState, place: Vec2, velocity: Vec2, role: str = PRESSEUR) -> str:
    roles = DefensiveRoles()
    return roles._keep({(role, "P"): incumbent.name}, role, "P", [incumbent, best], place, best, velocity).name


def test_the_defender_backing_off_keeps_the_press() -> None:
    """Scène de D-98 : le presseur recule à 5 m/s devant un porteur lancé à 6 m/s, un partenaire arrêté est à 2 m. Vers la
    place du porteur à cet instant, il paraissait en retard et cédait son rôle ; il le garde."""
    place, run = Vec2(51.5, 34.0), Vec2(-6.0, 0.0)
    backing, mate = _player((-5.0, 0.0), name="recule"), _player(x=51.5, y=36.0, name="partenaire")
    assert _presser(backing, mate, place, STILL) == "partenaire"
    assert _presser(backing, mate, place, run) == "recule"


def test_the_beaten_defender_gives_way_to_a_closer_partner() -> None:
    """Dépassé par le porteur, il cède au partenaire plus proche, placé devant."""
    place, run = Vec2(48.0, 34.0), Vec2(-7.0, 0.0)
    beaten, mate = _player(x=50.0, name="dépassé"), _player(x=46.5, y=34.0, name="devant")
    assert _presser(beaten, mate, place, run) == "devant"


def test_only_the_presser_reads_the_carrier_speed(monkeypatch) -> None:
    """Couvreur, compensation et zones : point fixe, comme avant (DEC-288)."""
    from v2engine import defense
    seen = []
    real = DefensiveRoles._keep

    def keep(self, previous, role, mate, free, point, best, velocity=STILL):
        seen.append((role, velocity.length() > 0.0))
        return real(self, previous, role, mate, free, point, best, velocity)
    monkeypatch.setattr(defense.DefensiveRoles, "_keep", keep)
    from ligue1sim.clubs import load_clubs
    from ligue1sim.season import CLUBS_PATH
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    random.seed(20260923)
    match.simulate_match(clubs[0], clubs[1], duration_minutes=2.0)
    assert (PRESSEUR, True) in seen and any(role == COUVERTURE for role, _ in seen)
    assert not any(moving for role, moving in seen if role != PRESSEUR)
