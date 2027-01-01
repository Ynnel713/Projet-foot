"""Scènes de garde de la frappe (lot v2-attributs-restants/L37, ticket v2-realisme/32) : tests permanents que chaque
ticket du chantier de la frappe garde verts. Seul à 8 m, le porteur tire ; de loin, avec un partenaire démarqué dans la
surface et une passe sûre, il passe ; une frappe facile n'est jamais sûre même pour un très bon tireur, une frappe
difficile jamais impossible même pour un mauvais (« jamais binaire »)."""

from __future__ import annotations

import pytest

from tests.scenes import player
from v2engine.decision import evaluate_options
from v2engine.gardien import placement
from v2engine.geometry import PITCH_LENGTH_M, Vec2
from v2engine.match import GOAL_CENTER_Y
from v2engine.shooting import physical_shot_chance

GOAL = Vec2(PITCH_LENGTH_M, GOAL_CENTER_Y)
KEEPER = player("Gardien", "away", PITCH_LENGTH_M - 1.0, GOAL_CENTER_Y, "GK")


def test_alone_at_eight_metres_he_shoots() -> None:
    holder = player("Buteur", "home", PITCH_LENGTH_M - 8.0, GOAL_CENTER_Y, "BU")
    best = evaluate_options(holder, [holder, KEEPER], GOAL, KEEPER)[0]
    assert best.kind == "shot"


@pytest.mark.parametrize("distance_m", [28.0, 35.0])
def test_from_far_with_a_free_team_mate_in_the_box_he_passes(distance_m) -> None:
    holder = player("Milieu", "home", PITCH_LENGTH_M - distance_m, GOAL_CENTER_Y, "MC")
    free = player("Avant", "home", PITCH_LENGTH_M - 12.0, GOAL_CENTER_Y + 3.0, "BU")
    wide = player("Défenseur", "away", PITCH_LENGTH_M - 6.0, GOAL_CENTER_Y - 18.0, "DC")  # loin, ne coupe rien
    options = evaluate_options(holder, [holder, free, KEEPER, wide], GOAL, KEEPER)
    assert options[0].kind == "pass"
    shots = [o for o in options if o.kind == "shot"]
    assert all(o.value < 0.5 * options[0].value for o in shots)  # le tir, s'il est à portée, vaut bien moins


def test_never_binary() -> None:
    for finishing in (20, 99):  # frappe facile, seul à 8 m : jamais sûre, jamais ratée d'avance
        easy = player("Buteur", "home", PITCH_LENGTH_M - 8.0, GOAL_CENTER_Y + 2.0, "BU", Finishing=finishing)
        assert 0.1 < physical_shot_chance(easy, GOAL, KEEPER, [KEEPER]) < 0.9
    for long_shots in (20, 99):  # frappe difficile, à 28 m : jamais impossible, jamais probable
        hard = player("Buteur", "home", PITCH_LENGTH_M - 28.0, GOAL_CENTER_Y, "BU", Long_Shots=long_shots)
        placed = player("Gardien", "away", 0.0, 0.0, "GK")  # à sa place pour ce ballon (2,8 m ; `format-court/03j`)
        placed.position = placement(placed, hard.position)
        assert 0.005 < physical_shot_chance(hard, GOAL, placed, [placed]) < 0.3
