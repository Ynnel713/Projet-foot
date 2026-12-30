"""Sonde de la pression sur le receveur (ticket v2-realisme/L206)."""

from __future__ import annotations

import math
from types import SimpleNamespace

import numpy as np
import pytest

from scripts import sonde_pression_porteur as sp
from scripts.sonde_espace_receveur import Man
from v2engine.geometry import Vec2

NAN = math.nan


def _players(gap: float, keeper_gap: float = 50.0) -> list:
    man = lambda n, t, x, p="MC": SimpleNamespace(name=n, team=t, poste=p, position=Vec2(x, 34.0), velocity=Vec2(0.0, 0.0))  # noqa: E731
    return [man("A", "home", 50.0), man("B", "home", 60.0), man("G", "away", 60.0 + keeper_gap, "GK"), man("D", "away", 60.0 + gap)]


def _run(script: list[tuple]) -> list[sp.Row]:
    """(porteur, en réception, écart du défenseur au joueur B, arrêt de jeu) à chaque pas."""
    probe = sp.Probe()
    for k, (holder, receiving, gap, dead) in enumerate(script):
        probe(k / 10.0, _players(gap, 1.0), SimpleNamespace(holder=holder, receiving=receiving, restart="touche" if dead else None), None)
    probe.close()
    return probe.rows


def test_a_received_pass_is_read_at_0_1_and_2_seconds_keeper_left_out() -> None:
    script = [("A", False, 9.0, False)] * 3 + [(None, False, 9.0, False)] * 5 + [("B", k < 10, 8.0 - 0.2 * k, False) for k in range(25)]
    (row,) = _run(script)
    assert (row.d0, row.d1, row.d2, row.duration_s) == pytest.approx((8.0, 6.0, 4.0, 2.5))


def test_a_ball_released_early_has_no_later_distance() -> None:
    (row,) = _run([("A", False, 9.0, False), (None, False, 9.0, False)] + [("B", True, 5.0, False)] * 8 + [(None, False, 5.0, False)])
    assert row.duration_s == pytest.approx(0.8) and row.d0 == 5.0 and math.isnan(row.d1)


@pytest.mark.parametrize("before", ([("D", False, 9.0, False)], [("A", False, 9.0, False), (None, False, 9.0, True)], []))
def test_ball_won_or_first_ball_after_a_stoppage_is_not_a_reception(before) -> None:
    assert _run([*before, (None, False, 9.0, False), *[("B", True, 5.0, False)] * 12]) == []


def test_a_stoppage_ends_the_possession() -> None:
    (row,) = _run([("A", False, 9.0, False)] + [("B", True, 5.0, False)] * 6 + [("B", False, 5.0, True)] + [("B", False, 5.0, False)] * 9)
    assert row.duration_s == pytest.approx(0.6)


def _event(start: int, end: int, who: str = "B", kind: str = "pass_reception", stopped: str = "") -> dict:
    return {"frame_start": str(start), "frame_end": str(end), "player_id": who, "start_type": kind, "game_interruption_before": stopped,
            "team_in_possession_phase_type": "build_up"}


def test_real_possessions_use_the_same_definitions() -> None:
    frames = {k: {"B": Man("home", 60.0, 34.0, False, True), "D": Man("away", 68.0 - 0.2 * k, 34.0, False, True), "G": Man("away", 61.0, 34.0, True, True)} for k in range(40)}
    rows = sp.real_rows([_event(0, 15), _event(0, 15, kind="recovery"), _event(0, 15, stopped="throw_in_for"), _event(0, 15, who="G")], frames)
    assert len(rows) == 1
    assert rows[0][:2] == pytest.approx((8.0, 6.0)) and math.isnan(rows[0].d2) and rows[0].duration_s == 1.5


def _games(d0: list[float], d1: list[float], duration: float = 1.6) -> list[dict]:
    return [{"réceptions": [[a, b, b, duration] for a, b in zip(d0, d1)]}] * 3


def test_pressure_is_compared_at_the_real_mix_of_starting_distances() -> None:
    """Nous : trois départs serrés pour un lointain ; au réel, l'inverse."""
    rows = np.array([[1.0, 1.0, NAN, 1.0]] * 3 + [[8.0, 7.0, NAN, 1.0]])
    weights = sp.shares(np.array([[1.0, 1.0, NAN, 1.0]] + [[8.0, 7.0, NAN, 1.0]] * 3 + [[1.0, NAN, NAN, 0.5]] * 9))
    assert sp.pressed(rows) == 0.75 and sp.pressed(rows, weights) == pytest.approx(0.25)


def test_verdicts_follow_the_written_formulas() -> None:
    starts = [1.0, 1.0, 1.0, 1.0, 3.0, 3.0, 5.0, 5.0, 9.0, 9.0]
    real = _games(starts, [1.4, 1.4, 1.4, 2.5, 1.8, 1.8, 3.4, 3.4, 6.5, 6.5])
    base = _games(starts, [1.0, 1.0, 1.0, 1.0, 1.1, 1.1, 1.3, 1.3, 3.0, 3.0], 2.0)
    good = _games(starts, [1.4, 1.4, 1.4, 2.2, 2.4, 2.4, 2.4, 2.4, 5.0, 5.0])

    def held(cand: list[dict]) -> dict[str, bool]:
        text = sp.report(real, base, cand)
        return {line[:2]: "TENU" in line for line in text.splitlines() if line[2:5] == " : "}
    assert held(good) == dict.fromkeys(("B1", "A1", "A2", "A3", "A4"), True)
    assert held(base) == {"B1": False, "A1": False, "A2": False, "A3": True, "A4": True}
    loose = _games(starts, [2.4, 2.4, 1.4, 1.4, 2.6, 2.6, 3.4, 3.4, 6.5, 6.5])
    assert held(loose) == {"B1": True, "A1": True, "A2": True, "A3": False, "A4": False}


def test_an_uncertain_drop_in_pressure_is_not_accepted() -> None:
    true = dict.fromkeys(sp.reads(np.array(_games([1.0, 3.0, 5.0], [1.0, 1.8, 3.4])[0]["réceptions"]), np.array([1.0, 0, 0, 0, 0])), 0.16)
    base, cand = {**true, "A1, à répartition réelle": 0.54}, {**true, "A1, à répartition réelle": 0.33}
    spread = {"A1, à répartition réelle": (0.30, 0.36)}
    assert not sp.verdicts(true, base, cand, spread)["A1"][0]
    assert sp.verdicts(true, base, cand, {"A1, à répartition réelle": (0.30, 0.345)})["A1"][0]


def test_the_fixture_is_the_one_of_the_bench(monkeypatch) -> None:
    """Jouée en commun avec le banc : une autre affiche changerait toute la série."""
    seen: dict[str, list] = {}
    monkeypatch.setattr(sp.match, "simulate_match", lambda home, away, **k: seen.setdefault("nous", [home.name, away.name]) and SimpleNamespace(home_goals=0, away_goals=0))
    monkeypatch.setattr(sp, "fingerprint", lambda trace: "")
    sp.play(12)
    clubs = sp.load_clubs(sp.CLUBS_PATH, "Ligue 1")
    assert seen["nous"] == [clubs[24 % len(clubs)].name, clubs[25 % len(clubs)].name]


def test_a_short_match_gives_readable_rows() -> None:
    got = sp.play(3, 3.0)
    rows = np.array(got["réceptions"])
    assert len(rows) > 5 and np.isfinite(rows[:, 0]).all() and (rows[:, 3] > 0).all()
    assert (np.isfinite(rows[:, 1]) == (rows[:, 3] > 1.0 + 1e-9)).all()
