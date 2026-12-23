"""Critère « arrivable » de la sonde du ticket v2-realisme/L57c, comparé au mouvement du moteur."""
import importlib
import sys
from dataclasses import replace
from pathlib import Path

import pytest

from v2engine.movement import PlayerState, Vec2, time_to_reach_s

M = str(Path(__file__).resolve().parents[1] / ".scratch" / "v2-realisme" / "mesures")
sys.path.insert(0, M)
try:
    sonde = importlib.import_module("l57c_sonde")
finally:
    sys.path.remove(M)


@pytest.fixture
def player():
    here = Vec2(50.0, 34.0)
    return PlayerState(name="A", team="home", poste="MC", position=here, velocity=Vec2(0.0, 0.0), pace=60.0,
                       acceleration=60.0, stamina=60.0, home_target=here)


def test_instant_exact_au_rayon_de_contact(player):
    point = Vec2(60.0, 34.0)
    arrival = time_to_reach_s(player, Vec2(60.0 - sonde.RADIUS, 34.0), 0.6)
    assert sonde.reaches(player, point, arrival + 0.01, 0.6)
    assert not sonde.reaches(player, point, arrival - 0.01, 0.6)


def test_avant_sa_reaction_seul_son_elan_compte(player):
    assert not sonde.reaches(player, Vec2(52.0, 34.0), 0.5, 0.6)
    running = replace(player, velocity=Vec2(4.0, 0.0))
    assert sonde.reaches(running, Vec2(52.0, 34.0), 0.5, 0.6)
    assert not sonde.reaches(running, Vec2(48.0, 34.0), 0.5, 0.6)


def test_deja_sur_place(player):
    assert sonde.reaches(player, player.position, 0.1, 0.6)
    assert sonde.reaches(player, player.position, 2.0, 0.6)


def test_le_delai_retarde(player):
    point = Vec2(56.0, 34.0)
    t = time_to_reach_s(player, point, 0.0)
    assert sonde.reaches(player, point, t, 0.0)
    assert not sonde.reaches(player, point, t, 0.8)
