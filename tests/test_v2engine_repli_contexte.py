"""Tests du moteur V2, ticket v2-attributs-contextes/03 réduit (repli après la perte mis au registre : Work Rate 0,7,
Teamwork 0,3, courbe du presseur inchangée). Voir .scratch/v2-attributs-contextes/issues/03-work-rate-offensif.md.
Ticket v2-realisme/L138b (DEC-035) : contexte retiré, l'allure du repli suit Work Rate seul ; Teamwork n'y agit plus
(il agit sur le repli par le retard de sa ligne, `bloc.line_lag_s`)."""

from __future__ import annotations

import pytest

from v2engine.ball_state import BallState
from v2engine.bloc import Bloc
from v2engine.cerveau import REPLI, think
from v2engine.contextes import CONTEXTES
from v2engine.defense import DefensiveRoles, press_intensity, retreat_intensity
from v2engine.geometry import Vec2
from v2engine.situation import TRANSITION_DEFENSIVE
from tests.scenes import player


def test_retreat_follows_the_press_curve_on_work_rate_alone() -> None:
    # ticket v2-realisme/L138b : courbe du presseur sur Work Rate seul, quel que soit Teamwork
    assert "repli après la perte" not in CONTEXTES
    for note in (11, 55, 99):
        for teamwork in (11, 99):
            p = player("P", Work_Rate=note, Teamwork=teamwork)
            assert retreat_intensity(p) == pytest.approx(press_intensity(p))
    assert retreat_intensity(player("P", Work_Rate=11)) < retreat_intensity(player("P", Work_Rate=99))


def test_teamwork_no_longer_speeds_up_the_retreat_at_equal_work_rate() -> None:
    disciplined, loose = player("P", Work_Rate=55, Teamwork=99), player("P", Work_Rate=55, Teamwork=11)
    for urgent in (True, False):  # en urgence (courbe du presseur) et hors urgence (course de retour)
        assert retreat_intensity(disciplined, urgent) == pytest.approx(retreat_intensity(loose, urgent))
    # Work Rate règle seul l'allure : 99 / 11 plus vite que 11 / 99
    assert retreat_intensity(player("P", Work_Rate=99, Teamwork=11)) > \
        retreat_intensity(player("P", Work_Rate=11, Teamwork=99))
    # le pressing, lui, reste à Work Rate seul
    assert press_intensity(disciplined) == pytest.approx(press_intensity(loose))


def test_the_retreating_player_runs_at_his_work_rate_intensity() -> None:
    intensities = {}
    for teamwork in (99, 11):
        ahead = player("Devant", x=80, y=34, Work_Rate=55, Teamwork=teamwork)
        holder = player("Porteur", team="away", x=60, y=34)
        players = [ahead, player("D", x=30, y=34), holder, player("A2", team="away", x=90, y=34)]
        ball = BallState(position=holder.position, velocity=Vec2(0.0, 0.0), holder="Porteur")
        intention = think(ahead, ball, players, 1.0, {}, TRANSITION_DEFENSIVE, Bloc.from_players(players),
                          DefensiveRoles())
        assert intention.role == REPLI
        intensities[teamwork] = intention.intensity
    assert intensities[99] == pytest.approx(intensities[11])  # Teamwork n'y est plus (L138b)
