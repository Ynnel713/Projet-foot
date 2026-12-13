"""Le tacle glissé (ticket v2-realisme/04j, lot L19) : portée, porteur qui s'échappe, réussite à distance, faute,
défenseur au sol."""

from __future__ import annotations

from dataclasses import replace

from scenes import player
from v2engine.ball_state import BallState
from v2engine.duel import (SLIDE_DOWN_S, SLIDE_FOUL_FACTOR, SLIDE_RADIUS_M, TACKLE_FOUL_MAX, slide_candidates,
                           tackle_probabilities)
from v2engine.flux import seed_streams
from v2engine.geometry import Vec2
from v2engine.match import TACKLE_RADIUS_M, _step_ball, _step_player
from v2engine.trace import TACLE_CONTRE, TACLE_GLISSE, EventLog


def _chase(gap: float, holder_v: float = 6.0, defender_v: float = 5.0, tackling: int = 60, aggression: int = 60):
    """Porteur (domicile) qui file vers x croissant à (50, 34) ; défenseur `gap` m derrière lui, qui le poursuit."""
    holder = replace(player("Porteur", "home", 50.0, 34.0), velocity=Vec2(holder_v, 0.0), facing=Vec2(1.0, 0.0))
    defender = replace(player("Défenseur", "away", 50.0 - gap, 34.0, poste="DC", Tackling=tackling,
                              Aggression=aggression), velocity=Vec2(defender_v, 0.0), facing=Vec2(1.0, 0.0))
    return holder, defender


def test_slide_only_beyond_the_standing_tackle_up_to_its_reach_on_an_escaping_holder() -> None:
    holder, defender = _chase(2.0)
    assert slide_candidates(holder, [defender], TACKLE_RADIUS_M) == [defender]  # porteur à 2 m qui s'échappe : glissé
    assert slide_candidates(holder, [replace(defender, position=Vec2(49.0, 34.0))], TACKLE_RADIUS_M) == []  # debout
    assert slide_candidates(holder, [replace(defender, position=Vec2(50.0 - SLIDE_RADIUS_M - 0.1, 34.0))],
                            TACKLE_RADIUS_M) == []
    closing = replace(defender, velocity=Vec2(8.0, 0.0))  # il revient sur le porteur : pas de dernier recours
    assert slide_candidates(holder, [closing], TACKLE_RADIUS_M) == []
    mate = replace(defender, team="home")
    assert slide_candidates(holder, [mate], TACKLE_RADIUS_M) == []


def test_slide_wins_less_from_further_and_fouls_more_than_a_standing_tackle() -> None:
    near_h, near_d = _chase(1.5)
    far_h, far_d = _chase(2.4)
    near_win, near_foul = tackle_probabilities(near_d, near_h, sliding=True)
    far_win, _ = tackle_probabilities(far_d, far_h, sliding=True)
    stand_win, stand_foul = tackle_probabilities(near_d, near_h)
    assert far_win < near_win and abs(near_win - stand_win) < 1e-9  # x 1,0 à 1,5 m
    assert abs(near_foul - min(TACKLE_FOUL_MAX, stand_foul * SLIDE_FOUL_FACTOR)) < 1e-9 and near_foul > stand_foul
    assert abs(far_win / stand_win - (1.0 - 0.4 * 0.9)) < 1e-6  # 2,4 m : interpolé entre 1,0 (1,5 m) et 0,6 (2,5 m)


def test_tackling_sets_the_slide_success_never_binary() -> None:
    good = tackle_probabilities(_chase(2.0, tackling=99)[1], _chase(2.0)[0], sliding=True)[0]
    poor = tackle_probabilities(_chase(2.0, tackling=11)[1], _chase(2.0)[0], sliding=True)[0]
    assert good > poor and 0.0 < poor and good < 1.0


def _slides(seeds: int = 300):
    """Tirages sur la scène de poursuite à 2 m, défenseur très agressif : événements glissés."""
    events = []
    for seed in range(seeds):
        seed_streams(seed)
        holder, defender = _chase(2.0, aggression=99)
        ball = BallState(position=Vec2(50.3, 34.0), velocity=Vec2(0.0, 0.0), holder="Porteur", next_decision_s=99.0)
        ball.log = EventLog([])
        _step_ball(ball, 10.0, [holder, defender], 10.0)  # exposition longue : tirage fréquent
        events += [(e, ball) for e in ball.log.events if e.kind == TACLE_GLISSE]
    return events


def test_slide_is_attempted_traced_and_a_missed_one_leaves_him_down() -> None:
    events = _slides()
    assert events, "aucun glissé tenté sur 300 tirages"
    details = {e.detail for e, _ in events}
    assert details <= {"gagné", "raté", "faute"} and "raté" in details
    for event, ball in events:
        assert event.other == "Défenseur" and event.player == "Porteur"
        if event.detail == "gagné" and ball.holder is not None:  # possession propre
            assert ball.holder == "Défenseur"
        elif event.detail == "gagné":  # ballon contré (ticket v2-realisme/11u) : libre, le glisseur au sol
            assert any(e.kind == TACLE_CONTRE for e in ball.log.events)
            assert ball.down_until_s["Défenseur"] == 10.0 + SLIDE_DOWN_S
        else:
            assert ball.down_until_s["Défenseur"] == 10.0 + SLIDE_DOWN_S
            assert ball.unsettled_until_s["Défenseur"] >= 10.0 + SLIDE_DOWN_S
            assert ball.tackle_ban_until_s["Défenseur"] == 10.0 + SLIDE_DOWN_S


def _run_m(down: bool) -> tuple[float, float]:
    """Distance parcourue en 1,5 s par le défenseur lancé à 5 m/s derrière le porteur, et sa vitesse finale."""
    holder, defender = _chase(2.0)
    start = defender.position
    ball = BallState(position=Vec2(50.3, 34.0), velocity=Vec2(0.0, 0.0), holder="Porteur")
    if down:
        ball.down_until_s["Défenseur"] = 10.0 + SLIDE_DOWN_S
    seed_streams(0)
    for step in range(15):
        defender = _step_player(defender, ball, 0.1, (10.0 + 0.1 * step) / 60.0, [holder, defender])
        # le porteur file vraiment à sa vitesse, ballon au pied (ticket v2-realisme/L134 : arrivé sur une cible qui
        # bouge, le défenseur va à sa vitesse ; un porteur figé à 6 m/s déclarés le laissait en attente devant lui)
        holder = replace(holder, position=holder.position + holder.velocity * 0.1)
        ball.position = ball.position + holder.velocity * 0.1
    return defender.position.distance_to(start), defender.velocity.length()


def test_a_downed_defender_brakes_on_his_run_and_does_not_chase() -> None:
    down_m, down_v = _run_m(True)
    up_m, up_v = _run_m(False)
    assert down_m < up_m and down_v < 0.5 < up_v  # il glisse sur sa lancée puis s'arrête, sans téléportation
    assert down_m > 1.0
