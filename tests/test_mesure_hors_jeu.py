"""Relevés de `.scratch/format-court/mesures/hors_jeu.py` qui portent les critères du `format-court/1.13b` : rang des attaquants et attaquants à plat."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

PATH = Path(__file__).resolve().parents[1] / ".scratch" / "format-court" / "mesures" / "hors_jeu.py"


@pytest.fixture(scope="module")
def tool():
    spec = importlib.util.spec_from_file_location("hors_jeu_mesure", PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _scene(team: str, attackers: list[float], holder: float = 50.0, role: str = "tenir sa place") -> list[tuple]:
    """Joueurs (équipe, x, gardien, rôle, porteur), distances au but de `team` ; neuf défenseurs, avant-dernier à 80 m."""
    x = (lambda v: v) if team == "home" else (lambda v: 105.0 - v)
    rival = "away" if team == "home" else "home"
    return [(team, x(holder), False, "", True), *((team, x(a), False, role, False) for a in attackers),
            (rival, x(103.0), True, "", False), *((rival, x(80.0 - i), False, "", False) for i in range(8))]


@pytest.mark.parametrize("team", ["home", "away"])
def test_the_rank_is_the_signed_distance_to_the_offside_line(tool, team: str) -> None:
    ranks = tool.du_rang(_scene(team, [82.0, 79.0, 74.0, 60.0]), team)
    assert [round(d, 6) for d, _ in ranks] == [-2.0, 1.0, 6.0, 20.0]  # 2 m hors-jeu : distance négative
    assert tool.du_rang(_scene(team, [79.0], holder=10.0), team) is None  # ballon à plus de 85 m du but adverse : non lu


@pytest.mark.parametrize("team", ["home", "away"])
def test_three_attackers_within_half_a_metre_near_the_line_are_flat(tool, team: str) -> None:
    def flat(attackers: list[float], role: bool = True) -> tuple:
        return tool.a_plat([(t, x, gk, role and r == "tenir sa place", h) for t, x, gk, r, h in _scene(team, attackers)], team)[1:3]
    assert flat([79.0, 78.8, 78.6]) == (True, True)
    assert flat([79.0, 78.8, 78.6], role=False) == (True, False)  # à plat, mais aucun ne tient sa place
    assert flat([79.0, 78.8, 77.9]) == (False, False)  # le troisième est à plus de 0,5 m
    assert flat([70.0, 69.8, 69.6]) == (False, False)  # alignés, mais loin de la ligne
