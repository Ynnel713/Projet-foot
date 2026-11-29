"""Duel aérien (ticket v2-realisme/15b) : deux joueurs de champ adverses qui peuvent toucher le même ballon aérien à
moins de `AERIAL_DUEL_WINDOW_S` l'un de l'autre se le disputent ; chance de gagner selon la hauteur atteinte (taille +
détente), Strength et l'élan, bornée à [10 %, 90 %]. Le perdant laisse passer le ballon. Scènes A/B en tirages répétés
(flux DUEL ressemé à chaque essai). Voir .scratch/v2-realisme/issues/15b-duel-aerien.md."""

from __future__ import annotations

import math
from dataclasses import replace

from v2engine.ball_state import BallState
from v2engine.duel import (AERIAL_DUEL_MAX_PROB, AERIAL_DUEL_MIN_PROB, aerial_duel_probability,
                           aerial_momentum_mps)
from v2engine.flux import seed_streams
from v2engine.geometry import Vec2
from v2engine.match import TICK_SECONDS, _step_ball
from v2engine.portee import jump_m, player_ceiling_m
from tests.scenes import player

TRIALS = 400


def _tall(name: str = "T", team: str = "home", **attributes: int):
    return replace(player(name, team=team, x=50.3, y=34.2, **attributes), height_m=1.95)


def _short(name: str = "S", team: str = "away", **attributes: int):
    return replace(player(name, team=team, x=50.3, y=33.8, **attributes), height_m=1.70)


def _falling_ball(log: list | None = None) -> BallState:
    """Ballon qui retombe sur les deux joueurs (3 m, 5 m/s vers le bas, 2 m/s vers eux), sans passe en cours."""
    ball = BallState(position=Vec2(50.0, 34.0), velocity=Vec2(2.0, 0.0))
    ball.z, ball.vz = 3.0, -5.0
    ball.aerial_duel_log = log
    return ball


def _first_toucher(make_players, seed: int, log: list | None = None) -> str | None:
    seed_streams(seed)
    players = make_players()
    ball = _falling_ball(log)
    for tick in range(10):
        _step_ball(ball, TICK_SECONDS, players, tick * TICK_SECONDS)
        if ball.last_toucher is not None:
            return ball.last_toucher
    return None


def _tall_share(make_players) -> float:
    touches = [_first_toucher(make_players, seed) for seed in range(TRIALS)]
    assert None not in touches  # le ballon est toujours joué par l'un des deux
    return touches.count("T") / TRIALS


def test_probabilite_reperes_valides() -> None:
    a, b = player("A"), player("B", team="away")
    assert math.isclose(aerial_duel_probability(a, b, 2.54, 2.29, 0.0, 0.0), 0.75)  # 0,25 m : 75 %
    assert math.isclose(aerial_duel_probability(player("A", Strength=70), b, 2.4, 2.4, 0.0, 0.0), 0.55)  # 10 points
    assert math.isclose(aerial_duel_probability(a, b, 2.4, 2.4, 1.0, 0.0), 0.53)  # 1 m/s d'élan
    # symétrie, jamais 0 ni 100 %
    p = aerial_duel_probability(a, b, 2.6, 2.3, 3.0, 0.0)
    assert math.isclose(p + aerial_duel_probability(b, a, 2.3, 2.6, 0.0, 3.0), 1.0)
    assert aerial_duel_probability(a, b, 3.5, 1.5, 7.0, 0.0) == AERIAL_DUEL_MAX_PROB
    assert aerial_duel_probability(b, a, 1.5, 3.5, 0.0, 7.0) == AERIAL_DUEL_MIN_PROB


def test_elan_vers_le_ballon_plafonne() -> None:
    runner = replace(player("A", x=40.0, y=34.0), velocity=Vec2(9.0, 0.0))
    assert aerial_momentum_mps(runner, Vec2(50.0, 34.0)) == 7.0
    backwards = replace(player("A", x=40.0, y=34.0), velocity=Vec2(-3.0, 0.0))
    assert aerial_momentum_mps(backwards, Vec2(50.0, 34.0)) == 0.0


def test_le_grand_gagne_plus_souvent_jumping_reach_99_reduit_l_ecart() -> None:
    # 1,95 m contre 1,70 m, autres notes égales : chance 75 %
    equal = _tall_share(lambda: [_tall(), _short()])
    assert 0.68 <= equal <= 0.82
    # Jumping Reach 99 pour le petit (détente 0,75 m contre 0,59) : écart de hauteur 0,09 m, chance 60 %
    gap = 0.25 - (jump_m(99) - jump_m(60))
    assert math.isclose(gap, 0.0908, abs_tol=1e-3)
    reduced = _tall_share(lambda: [_tall(), _short(Jumping_Reach=99)])
    assert 0.52 <= reduced <= 0.68
    assert reduced < equal - 0.08
    # le plus petit gagne encore parfois : jamais 0 ni 100 %
    assert equal < 0.9


def test_strength_au_contact_compte() -> None:
    # même taille ; Strength 99 contre 40 : 59 points, chance logistique 0,0201 x 59 -> 76 %
    def scene():
        return [replace(_tall(Strength=99), height_m=1.80), replace(_short(Strength=40), height_m=1.80)]
    share = _tall_share(scene)
    assert 0.68 <= share <= 0.84


def test_duel_trace_et_perdant_battu() -> None:
    log: list = []
    toucher = _first_toucher(lambda: [_tall(), _short()], 3, log)
    assert len(log) == 1
    event = log[0]
    assert event.first == "T" and event.rival == "S"  # le grand atteint le ballon le premier
    assert math.isclose(event.probability, 0.75)
    assert event.winner == toucher
    assert math.isclose(event.first_reach_m - event.rival_reach_m, 0.25)


def test_deterministe_a_graine_fixee() -> None:
    first = [_first_toucher(lambda: [_tall(), _short()], seed) for seed in range(40)]
    second = [_first_toucher(lambda: [_tall(), _short()], seed) for seed in range(40)]
    assert first == second


def test_pas_de_duel_entre_coequipiers_ni_avec_le_gardien_ni_au_pied() -> None:
    log: list = []
    _first_toucher(lambda: [_tall(), _short(team="home")], 0, log)
    assert log == []  # coéquipiers : pas de duel
    _first_toucher(lambda: [_tall(), replace(_short(), poste="GK")], 0, log)
    assert log == []  # gardien exclu (mains au 03b, sorties aériennes au v2-attributs-restants/03a)
    seed_streams(0)
    players = [_tall(), _short()]
    ball = BallState(position=Vec2(50.0, 34.0), velocity=Vec2(2.0, 0.0))
    ball.z, ball.vz, ball.aerial_duel_log = 0.4, -1.0, log  # ballon à hauteur de pied
    _step_ball(ball, TICK_SECONDS, players, 0.0)
    assert log == []


def test_seul_sous_le_ballon_pas_de_duel() -> None:
    log: list = []
    assert _first_toucher(lambda: [_tall(), replace(_short(), position=Vec2(60.0, 34.0))], 0, log) == "T"
    assert log == []
    assert player_ceiling_m(_tall()) > player_ceiling_m(_short())


def test_le_battu_laisse_passer_le_ballon_jusqu_au_rebond_du_pas() -> None:
    # réserve A3 de l'expert : le battu (S) est sous le ballon dès le début du pas, le gagnant (T) l'atteint plus loin ;
    # le ballon rebondit en fin de pas (0,09 s). S ne le touche pas avant le rebond ; liste des battus vidée après.
    seed_streams(0)
    beaten = replace(player("S", team="away", x=50.0, y=34.0), height_m=1.70)
    winner = replace(player("T", x=50.6, y=34.0), height_m=1.95)
    ball = BallState(position=Vec2(50.0, 34.0), velocity=Vec2(10.0, 0.0))
    ball.z, ball.vz = 0.9, -9.0
    ball.aerial_beaten = {"S"}
    _step_ball(ball, TICK_SECONDS, [beaten, winner], 0.0)
    assert ball.last_toucher == "T"
    assert ball.aerial_beaten == set()
