"""Qualité de contact balle-corps (`v2engine/contact.py`, demande du propriétaire du 01/01/2027)."""

from __future__ import annotations

import ast
import math
from pathlib import Path

import pytest

from tests.scenes import player
from v2engine import contact as module
from v2engine import tete
from v2engine.contact import PIED, TETE, contact
from v2engine.geometry import Vec2

GOAL = Vec2(1.0, 0.0)  # direction jouée
STILL = Vec2(0.0, 0.0)
HEAD_MPS, FOOT_MPS = 4.0, 18.0  # vitesse du geste d'un joueur moyen


def _from(angle_deg: float, speed: float = 15.0) -> Vec2:
    """Ballon qui arrive à `angle_deg` de la cible : 0, de face ; 90, de côté ; 180, de derrière."""
    a = math.radians(angle_deg)
    return Vec2(-math.cos(a) * speed, math.sin(a) * speed)


def _head(angle_deg: float, **fields):
    return contact(_from(angle_deg), STILL, GOAL, HEAD_MPS, TETE, **fields)


def _foot(angle_deg: float, **fields):
    return contact(_from(angle_deg), STILL, GOAL, FOOT_MPS, PIED, **fields)


def test_a_cross_from_behind_gives_a_weak_header() -> None:
    front, behind = _head(0.0), _head(160.0)
    assert behind.glanced and behind.face_deg == 90.0  # le front ne pousse plus le ballon, il l'effleure
    assert behind.speed_mps < 0.35 * front.speed_mps and behind.power < 0.8
    assert behind.precision < 0.5 * front.precision


def test_a_ball_coming_from_the_front_gives_a_powerful_strike() -> None:
    for struck, still in ((_foot(0.0), contact(STILL, STILL, GOAL, FOOT_MPS)),
                          (_head(0.0), contact(STILL, STILL, GOAL, HEAD_MPS, TETE))):
        assert struck.speed_mps > still.speed_mps and struck.power > 1.05 and not struck.glanced
        assert struck.face_deg == pytest.approx(0.0, abs=1.0) and struck.precision > 0.9


@pytest.mark.parametrize("strike", [_head, _foot])
def test_the_more_it_comes_from_the_side_or_behind_the_worse_the_contact(strike) -> None:
    series = [strike(a) for a in (0.0, 30.0, 60.0, 90.0, 120.0, 150.0, 180.0)]
    for near, far in zip(series, series[1:]):
        assert far.speed_mps <= near.speed_mps + 1.0 and far.precision <= near.precision + 0.03
    assert series[3].precision < 0.75 * series[0].precision  # de côté
    assert series[-1].power < 0.7 * series[0].power and series[-1].precision < 0.6 * series[0].precision


def test_a_still_ball_keeps_the_whole_gesture() -> None:
    """Penalty : ni le produit des vitesses ni leur projection ne doivent annuler la frappe d'un ballon arrêté."""
    shot = contact(STILL, STILL, GOAL, FOOT_MPS)
    assert shot.power == pytest.approx(1.0) and shot.precision == pytest.approx(1.0)
    assert shot.speed_mps == pytest.approx((1.0 + PIED.rebound) * FOOT_MPS, abs=0.01)


def test_only_the_speed_seen_by_the_player_counts() -> None:
    """Courir vers un ballon arrêté ou l'attendre quand il vient : même choc, à la course près."""
    running = contact(STILL, Vec2(6.0, 0.0), GOAL, FOOT_MPS)
    waiting = contact(Vec2(-6.0, 0.0), STILL, GOAL, FOOT_MPS)
    assert running.relative_mps == waiting.relative_mps and running.incidence_deg == waiting.incidence_deg
    assert running.speed_mps == pytest.approx(waiting.speed_mps + 6.0, abs=0.05)
    assert running.centred == pytest.approx(waiting.centred)
    with_him = contact(Vec2(6.0, 0.0), Vec2(6.0, 0.0), GOAL, FOOT_MPS)  # ballon poussé devant soi, à son allure
    assert with_him.relative_mps == 0.0 and with_him.precision == pytest.approx(1.0)


def test_left_and_right_are_the_same_and_nothing_jumps() -> None:
    for angle in (20.0, 75.0, 130.0):
        a, b = _foot(angle), _foot(-angle)
        assert a.speed_mps == pytest.approx(b.speed_mps) and a.precision == pytest.approx(b.precision)
    curve = [_foot(float(a)) for a in range(0, 181, 2)]
    assert all(abs(x.speed_mps - y.speed_mps) < 1.0 and abs(x.precision - y.precision) < 0.06 for x, y in zip(curve, curve[1:]))


def test_the_body_and_the_eyes_matter() -> None:
    facing, sideways = _foot(0.0), _foot(0.0, facing=Vec2(0.0, 1.0))
    assert sideways.speed_mps < facing.speed_mps  # il frappe sans être tourné vers la cible
    blind = contact(_from(0.0), STILL, GOAL, FOOT_MPS, facing=Vec2(-1.0, 0.0))  # dos au ballon
    assert blind.precision < 0.8 * facing.precision


def test_better_timing_saves_a_difficult_ball_and_changes_nothing_on_a_still_one() -> None:
    sharp, clumsy = _foot(90.0, timing_s=0.002), _foot(90.0, timing_s=0.008)
    assert sharp.speed_mps > 1.3 * clumsy.speed_mps and sharp.precision > 1.5 * clumsy.precision
    assert contact(STILL, STILL, GOAL, FOOT_MPS, timing_s=0.002) == contact(STILL, STILL, GOAL, FOOT_MPS, timing_s=0.008)


def test_same_shock_as_the_header_law_already_in_the_engine() -> None:
    """Une seule physique de la tête : avant la part perdue au centrage, la vitesse de `tete.header_max_speed_mps`."""
    header = player("A", "home", 90.0, 34.0, "BU", Heading=70)
    header.facing = GOAL
    limb = tete.head_speed_mps(header)
    for angle in (0.0, 40.0, 80.0):
        mine = contact(_from(angle), STILL, GOAL, limb, TETE, timing_s=0.0)
        assert mine.centred == 1.0
        assert mine.speed_mps == pytest.approx(tete.header_max_speed_mps(_from(angle), GOAL, header), rel=0.03)


def test_every_ball_gives_a_finite_answer() -> None:
    for surface, limb in ((PIED, FOOT_MPS), (TETE, HEAD_MPS), (PIED, 0.0)):
        for angle in range(0, 360, 45):
            for speed in (0.0, 0.5, 12.0, 35.0):
                c = contact(_from(float(angle), speed), Vec2(3.0, 4.0), Vec2(2.0, -1.0), limb, surface)
                assert all(math.isfinite(v) for v in (c.speed_mps, c.power, c.precision)) and c.speed_mps >= 0.0
                assert 0.0 <= c.precision <= 1.0 and 0.0 <= c.centred <= 1.0


def test_the_module_reads_no_rating_and_draws_nothing() -> None:
    names = {n.attr if isinstance(n, ast.Attribute) else n.id for n in ast.walk(ast.parse(Path(module.__file__).read_text(encoding="utf-8")))
             if isinstance(n, (ast.Attribute, ast.Name))}
    assert not names & {"attributes", "effective_rating", "random", "gauss", "flux"}
