"""Jeu de tête (ticket v2-realisme/15c) : le gagnant d'un duel aérien qui touche le ballon de la tête le joue aussitôt
(tête au but, remise, dégagement), avec une précision et une puissance réglées par Heading ; la tête au but passe par la
résolution physique du tir (05a). Réserve A2 du 15b : le receveur visé qu'un adversaire peut disputer attaque le ballon
de la tête. Voir .scratch/v2-realisme/issues/15c-qualite-de-la-tete.md."""

from __future__ import annotations

import math
from dataclasses import replace

import pytest

from v2engine import match
from v2engine.ball_state import BallState
from v2engine.decision import Action
from v2engine.flux import seed_streams
from v2engine.geometry import PITCH_LENGTH_M, Vec2
from v2engine.match import TICK_SECONDS, _HeaderShot, _execute, _step_ball
from v2engine.shooting import shot_error_sigma
from v2engine.tete import (DEGAGEMENT, REMISE, TETE_AU_BUT, choose_header, clearance_distance_m,
                           header_direction_sigma_rad, header_speed_mps)
from v2engine.trace import ReceptionEvent
from tests.scenes import player

TRIALS = 300
CADRES = ("but", "capté", "repoussé", "claqué")


@pytest.fixture(autouse=True)
def _sans_deviation(monkeypatch) -> None:
    """La tête jouée du 15c, sans la déviation du duel du 15e (testée dans `test_v2_seconds_ballons.py`)."""
    monkeypatch.setattr(match, "deflected_in_duel", lambda probability: False)


def _pair(x: float, y: float = 34.0, **home_attributes: int):
    """Deux adversaires de même taille côte à côte sous le ballon (le duel a lieu)."""
    home = replace(player("H", "home", x=x + 0.3, y=y + 0.2, poste="BU", **home_attributes), height_m=1.85)
    away = replace(player("A", "away", x=x + 0.3, y=y - 0.2, poste="DC"), height_m=1.85)
    return home, away


def _falling(x: float, y: float = 34.0, headers: list | None = None, duels: list | None = None) -> BallState:
    """Ballon qui retombe sur les deux joueurs (3 m, 5 m/s vers le bas, 2 m/s vers eux), sans passe en cours."""
    ball = BallState(position=Vec2(x, y), velocity=Vec2(2.0, 0.0))
    ball.z, ball.vz = 3.0, -5.0
    ball.header_log, ball.aerial_duel_log = headers, duels
    return ball


def _first_contact(players, ball, shots=None, receptions=None) -> None:
    for tick in range(10):
        _step_ball(ball, TICK_SECONDS, players, tick * TICK_SECONDS, shots=shots, receptions=receptions)
        if ball.last_toucher is not None:
            return


def test_le_gagnant_du_duel_joue_de_la_tete_sans_controler() -> None:
    headers, duels, receptions = [], [], []
    seed_streams(1)
    home, away = _pair(50.0)
    ball = _falling(50.0, headers=headers, duels=duels)
    _first_contact([home, away], ball, receptions=receptions)
    assert len(duels) == 1 and len(headers) == 1
    assert headers[0].player == duels[0].winner == ball.last_toucher
    assert ball.holder is None and receptions == []  # pas de contrôle
    assert ball.velocity.length() > 0.0 and ball.released_by == headers[0].player  # le ballon repart, joué


def test_sans_rival_la_tete_reste_un_controle() -> None:
    headers, receptions = [], []
    seed_streams(1)
    home = replace(player("H", "home", x=50.3, y=34.2), height_m=1.85)
    ball = _falling(50.0, headers=headers)
    _first_contact([home], ball, receptions=receptions)
    assert headers == [] and ball.holder == "H"


def test_choix_du_geste_selon_le_lieu() -> None:
    attacker = player("H", "home", x=PITCH_LENGTH_M - 8.0, y=34.0, poste="BU")
    assert choose_header(attacker, [attacker], [])[0] == TETE_AU_BUT  # dans la surface qu'il attaque
    edge = player("H", "home", x=PITCH_LENGTH_M - 15.0, y=44.0, poste="BU")  # dans la surface, à plus de 12 m du but
    assert choose_header(edge, [edge], [])[0] == DEGAGEMENT  # personne à servir : pas de tête au but de si loin
    inside = player("N", "home", x=PITCH_LENGTH_M - 8.0, y=36.0)
    assert choose_header(edge, [edge, inside], []) == (REMISE, inside)  # il remet vers le but
    defender = player("H", "home", x=8.0, y=34.0, poste="DC")
    assert choose_header(defender, [defender], [])[0] == DEGAGEMENT  # dans sa surface
    mid = player("H", "home", x=50.0, y=34.0)
    near = player("N", "home", x=55.0, y=30.0)
    far = player("F", "home", x=65.0, y=36.0)
    too_far = player("T", "home", x=75.0, y=34.0)  # à plus de 20 m
    assert choose_header(mid, [mid, near, far, too_far], []) == (REMISE, far)  # le plus avancé, à portée
    marker = player("M", "away", x=65.5, y=36.0)  # à moins de 2 m de F
    assert choose_header(mid, [mid, near, far], [marker]) == (REMISE, near)
    assert choose_header(mid, [mid], [marker]) == (DEGAGEMENT, None)  # personne à servir


def test_reperes_de_heading() -> None:
    weak, mean, strong = (player("P", Heading=n) for n in (11, 55, 99))
    assert [header_speed_mps(p) for p in (weak, mean, strong)] == [19.0, 22.0, 25.0]
    assert [round(math.degrees(header_direction_sigma_rad(p)), 6) for p in (weak, mean, strong)] == [20.0, 12.0, 5.0]
    assert [clearance_distance_m(p) for p in (weak, mean, strong)] == [20.0, 28.0, 35.0]


def test_la_tete_au_but_lit_heading_pas_finishing() -> None:
    goal = match._OPPONENT_GOAL["home"]
    spot = dict(x=PITCH_LENGTH_M - 9.0, y=34.0, poste="BU")
    base = player("B", "home", Heading=60, Finishing=60, **spot)
    finisher = player("B", "home", Heading=60, Finishing=99, **spot)
    header = player("B", "home", Heading=99, Finishing=60, **spot)
    assert shot_error_sigma(finisher, goal, [], header=True) == shot_error_sigma(base, goal, [], header=True)
    assert shot_error_sigma(header, goal, [], header=True) < shot_error_sigma(base, goal, [], header=True)
    assert shot_error_sigma(base, goal, [], header=True) > shot_error_sigma(base, goal, [])  # moins précise qu'au pied


def _head_shots(heading: int, header: bool = True) -> list:
    """Têtes (ou frappes) au but depuis 9 m, face au but, gardien à 1 m de sa ligne, sans défenseur."""
    shots = []
    for seed in range(TRIALS):
        seed_streams(seed)
        shooter = player("B", "home", PITCH_LENGTH_M - 9.0, 35.0, "BU", Heading=heading)
        keeper = player("G", "away", PITCH_LENGTH_M - 1.0, 34.0, "GK")
        ball = BallState(position=shooter.position, velocity=Vec2(0.0, 0.0))
        _execute(ball, shooter, _HeaderShot() if header else Action("shot", 1.0), [shooter, keeper], [keeper],
                 match._OPPONENT_GOAL["home"], keeper, 0.0, False, None, shots, lost=False)
        for t in range(40):
            if _step_ball(ball, TICK_SECONDS, [shooter, keeper], TICK_SECONDS * (t + 1), shots=shots) is not None:
                break
            if ball.shot_flight is None:
                break
    return shots


def test_heading_99_contre_11_tetes_cadrees_plus_souvent() -> None:
    strong, weak = _head_shots(99), _head_shots(11)
    assert all(s.header for s in strong + weak)
    on_strong = sum(s.outcome in CADRES for s in strong) / TRIALS
    on_weak = sum(s.outcome in CADRES for s in weak) / TRIALS
    assert on_strong > on_weak + 0.15, (on_strong, on_weak)
    goals_strong = sum(s.outcome == "but" for s in strong) / TRIALS
    goals_weak = sum(s.outcome == "but" for s in weak) / TRIALS
    assert goals_strong > goals_weak, (goals_strong, goals_weak)


def test_la_tete_part_moins_vite_et_marque_moins_qu_une_frappe() -> None:
    seed_streams(0)
    shooter = player("B", "home", PITCH_LENGTH_M - 9.0, 34.0, "BU")
    ball = BallState(position=shooter.position, velocity=Vec2(0.0, 0.0))
    _execute(ball, shooter, _HeaderShot(), [shooter], [], match._OPPONENT_GOAL["home"], None, 0.0, False, None, [],
             lost=False)
    assert math.isclose(ball.velocity.length(), header_speed_mps(shooter)) and ball.shot_flight is not None
    heads = sum(s.outcome == "but" for s in _head_shots(60)) / TRIALS
    feet = sum(s.outcome == "but" for s in _head_shots(60, header=False)) / TRIALS
    assert 0.25 * feet < heads < 0.85 * feet, (heads, feet)  # repère : environ la moitié à lieu égal (StatsBomb)


def test_tete_au_but_dans_la_surface_apres_un_duel() -> None:
    shots, headers = [], []
    x = PITCH_LENGTH_M - 8.0
    for seed in range(40):
        seed_streams(seed)
        home, away = _pair(x)
        ball = _falling(x, headers=headers)
        _first_contact([home, away], ball, shots=shots)
    by_home = [h for h in headers if h.player == "H"]
    assert by_home and all(h.kind == TETE_AU_BUT for h in by_home)
    assert len([s for s in shots if s.header]) == len(by_home)
    assert all(h.kind == DEGAGEMENT for h in headers if h.player == "A")  # le défenseur, dans sa surface, dégage


def _clearances(heading: int) -> list[float]:
    """Distances (m, au premier rebond) des dégagements de la tête du défenseur dans sa surface."""
    out = []
    for seed in range(120):
        seed_streams(seed)
        defender = replace(player("D", "home", x=9.0, y=34.0, poste="DC", Heading=heading, Strength=99), height_m=1.95)
        rival = replace(player("A", "away", x=9.0, y=33.6, poste="BU", Strength=1), height_m=1.70)
        headers = []
        ball = _falling(8.7, headers=headers)
        _first_contact([defender, rival], ball)
        if not headers or headers[0].player != "D":
            continue
        start = ball.position
        for t in range(60):
            _step_ball(ball, TICK_SECONDS, [], TICK_SECONDS * (t + 20))
            if ball.landed:
                break
        assert ball.position.x > start.x  # vers l'avant, à l'opposé de son but
        out.append(ball.position.distance_to(start))
    return out


def test_heading_99_degage_plus_loin_que_11() -> None:
    strong, weak = _clearances(99), _clearances(11)
    assert len(strong) > 60 and len(weak) > 60
    assert sum(strong) / len(strong) > sum(weak) / len(weak) + 8.0


def test_reception_disputee_se_fait_de_la_tete_reserve_a2() -> None:
    # passe lobée vers R ; un adversaire peut lui disputer le ballon : R l'attaque de la tête (plus de contact poitrine)
    chest, head = 0, 0
    for seed in range(60):
        seed_streams(seed)
        receiver = replace(player("R", "home", x=50.3, y=34.2, poste="BU"), height_m=1.85)
        rival = replace(player("A", "away", x=50.3, y=33.8, poste="DC"), height_m=1.85)
        headers, receptions, duels = [], [], []
        ball = _falling(50.0, headers=headers, duels=duels)
        ball.receiver, ball.last_pass_team, ball.pass_from = "R", "home", Vec2(30.0, 34.0)
        _first_contact([receiver, rival], ball, receptions=receptions)
        assert len(duels) == 1  # disputé : duel joué (le drapeau « disputé » retombe au contact)
        chest += sum(r.player == "R" and r.band == "corps" for r in receptions)
        head += sum(h.player == "R" for h in headers)
    assert chest == 0 and head > 10


def test_receveur_seul_garde_sa_poitrine() -> None:
    seed_streams(0)
    receiver = replace(player("R", "home", x=50.3, y=34.2, poste="BU"), height_m=1.85)
    receptions: list[ReceptionEvent] = []
    ball = _falling(50.0)
    ball.receiver, ball.last_pass_team, ball.pass_from = "R", "home", Vec2(30.0, 34.0)
    _first_contact([receiver], ball, receptions=receptions)
    assert not ball.aerial_contested and receptions and receptions[0].band == "corps"


def test_determinisme_a_graine_fixee() -> None:
    def run() -> tuple:
        seed_streams(7)
        home, away = _pair(50.0)
        mate = player("N", "home", x=60.0, y=30.0)
        headers = []
        ball = _falling(50.0, headers=headers)
        _first_contact([home, away, mate], ball)
        return tuple(headers), ball.velocity.x, ball.velocity.y, ball.vz
    assert run() == run()


def test_le_battu_du_duel_ne_contre_pas_la_tete_au_but() -> None:
    # le défenseur qui perd le duel est encore en l'air, collé au tireur : il ne contre pas cette tête (sans la règle, il
    # en contrait plus de la moitié dans cette scène)
    blocked, head_shots = 0, 0
    x = PITCH_LENGTH_M - 9.0
    for seed in range(150):
        seed_streams(seed)
        home, away = _pair(x)
        keeper = player("G", "away", PITCH_LENGTH_M - 1.0, 34.0, "GK")
        shots = []
        ball = _falling(x)
        _first_contact([home, away, keeper], ball, shots=shots)
        for t in range(40):
            if _step_ball(ball, TICK_SECONDS, [home, away, keeper], 1.0 + t * TICK_SECONDS, shots=shots) is not None:
                break
            if ball.shot_flight is None:
                break
        head_shots += sum(s.header for s in shots)
        blocked += sum(s.header and s.outcome == "contré" for s in shots)
    assert head_shots > 50 and blocked == 0
