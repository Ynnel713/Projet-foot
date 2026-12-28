"""Plongeon du gardien dans les pieds du porteur (ticket v2-realisme/L100a1, DEC-303) : quand il part, ce qu'il en fait,
ce qu'il lit, et ce qu'il ne fait plus (tacler)."""

from __future__ import annotations

from collections import Counter
from dataclasses import replace
from types import SimpleNamespace

import pytest

from tests.scenes import player
from v2engine import conduite, gardien, match
from v2engine.ball_state import BallState
from v2engine.flux import seed_streams
from v2engine.geometry import PITCH_LENGTH_M, Vec2
from v2engine.match import DIVE_MISSED, _dive_contact, _resolve_player_collisions, _step_ball
from v2engine.shooting import FUMBLED, HELD, PARRIED
from v2engine.trace import PLONGEON, TACLE_CONTRE, EventLog

NOW, DT = 10.0, 0.1


def _holder(x: float = 96.0, speed: float = 6.0, y: float = 34.0, **notes):
    return replace(player("Porteur", "home", x, y, "BU", **{"Dribbling": 70, **notes}), velocity=Vec2(speed, 0.0),
                   facing=Vec2(1.0 if speed >= 0.0 else -1.0, 0.0))


def _keeper(x: float = 97.3, y: float = 34.0, **notes):
    return replace(player("Gardien", "away", x, y, "GK", **{"One_on_Ones": 70, "Handling": 70, **notes}),
                   facing=Vec2(-1.0, 0.0))


def _ball(x: float = 96.41, y: float = 34.0) -> BallState:
    ball = BallState(position=Vec2(x, y), velocity=Vec2(0.0, 0.0), holder="Porteur", next_decision_s=99.0)
    ball.log = EventLog([])
    return ball


def _dives(ball: BallState) -> list:
    return [e for e in ball.log.events if e.kind == PLONGEON]


def _outcomes(draws: int = 1000, holder=None, keeper=None) -> Counter:
    seed_streams(1)
    out: Counter = Counter()
    for _ in range(draws):
        ball = _ball()
        _step_ball(ball, DT, [holder or _holder(), replace(keeper or _keeper())], NOW)
        out.update(e.detail for e in _dives(ball))
    return out


def test_straight_at_the_keeper_no_outcome_is_certain() -> None:
    """Scène du ticket : porteur seul qui conduit droit sur le gardien, 1 000 tirages, quatre issues, aucune certaine."""
    out = _outcomes()
    assert sum(out.values()) == 1000 and set(out) == {DIVE_MISSED, HELD, PARRIED, FUMBLED}
    assert max(out.values()) < 800
    assert out[DIVE_MISSED] == pytest.approx(500, abs=50)  # notes égales


def test_one_on_ones_against_dribbling_decides_who_wins() -> None:
    missed = {(one, dribble): _outcomes(600, _holder(Dribbling=dribble), _keeper(One_on_Ones=one))[DIVE_MISSED]
              for one, dribble in ((85, 70), (60, 70), (70, 85), (70, 50))}
    assert missed[85, 70] < missed[60, 70] - 60
    assert missed[70, 85] > missed[70, 50] + 60


def test_handling_decides_what_he_does_with_a_ball_he_wins() -> None:
    sure, weak = (_outcomes(1000, keeper=_keeper(Handling=note)) for note in (90, 30))
    assert sure[HELD] > weak[HELD] + 60
    assert abs(sure[DIVE_MISSED] - weak[DIVE_MISSED]) < 60  # Handling ne donne pas le ballon


@pytest.mark.parametrize("outcome", [HELD, FUMBLED, PARRIED, DIVE_MISSED])
def test_state_after_each_outcome(monkeypatch, outcome) -> None:
    """Capté : en main, debout, possession nettoyée. Relâché, repoussé : ballon libre, gardien au sol. Raté : le porteur
    garde le ballon sans contact subi, gardien au sol. Une seule trace, jamais un tacle contré."""
    monkeypatch.setattr(gardien, "dive_win_probability", lambda *a: 0.0 if outcome == DIVE_MISSED else 1.0)
    monkeypatch.setattr(match, "save_shares", lambda *a: (0.0 if outcome == PARRIED else 1.0, 0.0, 0.0))
    monkeypatch.setattr(match, "fumbles", lambda *a: outcome == FUMBLED)
    seed_streams(1)
    holder, keeper, ball = _holder(), _keeper(), _ball()
    ball.dribble = ("Porteur", Vec2(105.0, 34.0))
    ball.offside_watch = {"Porteur"}
    _step_ball(ball, DT, [holder, keeper], NOW)
    (event,) = _dives(ball)
    assert (event.team, event.player, event.other, event.detail) == ("away", "Gardien", "Porteur", outcome)
    assert TACLE_CONTRE not in [e.kind for e in ball.log.events]
    assert (ball.down_until_s.get("Gardien", 0.0) > NOW) == (outcome != HELD)
    if outcome == DIVE_MISSED:
        assert ball.holder == "Porteur" and ball.dribble is not None
        assert ball.unsettled_until_s.get("Porteur", 0.0) <= NOW and ball.next_decision_s == 99.0
        return
    assert ball.touch is None and ball.dribble is None and ball.pending is None and ball.offside_watch == set()
    assert ball.holder == ("Gardien" if outcome == HELD else None)
    assert keeper.in_hands == (outcome == HELD)
    if outcome != HELD:
        assert ball.last_toucher == "Gardien" and ball.velocity.length() > 0.0
    if outcome == FUMBLED:
        assert ball.velocity.x < 0.0  # vers le terrain, pas dans son but


def test_holder_going_away_from_the_goal_is_left_alone() -> None:
    """Ballon à moins d'un mètre du gardien, à portée debout : seul le sens de la course change."""
    for speed, dives in ((-6.0, 0), (6.0, 1)):
        ball = _ball()
        holder, keeper = _holder(speed=speed), _keeper(x=97.0)
        assert (match._keeper_dive(ball, holder, [holder, keeper], ball.position, DT, NOW, None) is not None) == bool(dives)
        assert len(_dives(ball)) == dives


def test_first_control_at_the_standing_reach_only() -> None:
    """Contrôle en cours (pas de touche) : à 0,9 m du ballon il plonge, à 1,5 m non."""
    for gap, dives in ((0.9, 1), (1.5, 0)):
        ball = _ball()
        ball.receiving = True
        _step_ball(ball, DT, [_holder(speed=0.0), _keeper(x=96.41 + gap)], NOW)
        assert len(_dives(ball)) == dives


def test_reach_grows_with_the_time_since_the_touch_or_since_he_got_up() -> None:
    """Touche partie depuis 0,6 s, ballon à 2 m : à portée ; le même gardien relevé à l'instant : pas encore."""
    holder, keeper, ball = _holder(), _keeper(x=98.4), _ball()
    ball.touch = conduite.new_touch(holder, NOW - 0.6, ball.position, Vec2(105.0, 34.0), match.CONTROL_RADIUS_M)
    assert _dive_contact(ball, holder, keeper, ball.position, DT, NOW) is not None
    ball.touch = replace(ball.touch, carrier="Un autre")  # touche d'un porteur précédent : pas la sienne, portée debout
    assert _dive_contact(ball, holder, keeper, ball.position, DT, NOW) is None
    ball.touch = replace(ball.touch, carrier="Porteur")
    ball.unsettled_until_s["Gardien"] = NOW
    assert _dive_contact(ball, holder, keeper, ball.position, DT, NOW) is None
    ball.unsettled_until_s["Gardien"] = NOW + 0.1  # encore au sol
    near = _keeper(x=96.6)
    assert _dive_contact(ball, holder, near, ball.position, DT, NOW) is None


def test_no_dive_on_a_keeper_a_ball_in_hands_or_a_free_kick() -> None:
    holder = replace(_holder(), poste="GK")
    ball = _ball()
    assert match._keeper_dive(ball, holder, [holder, _keeper()], ball.position, DT, NOW, None) is None
    holder = _holder()
    holder.in_hands = True
    assert match._keeper_dive(ball, holder, [holder, _keeper()], ball.position, DT, NOW, None) is None
    holder = _holder()
    ball.set_piece = SimpleNamespace(taker="Porteur")
    assert match._keeper_dive(ball, holder, [holder, _keeper()], ball.position, DT, NOW, None) is None
    ball.set_piece = SimpleNamespace(taker="Un autre")  # témoin : la même scène, sans être le tireur
    assert match._keeper_dive(ball, holder, [holder, _keeper()], ball.position, DT, NOW, None) is not None


def test_a_team_without_a_keeper_does_not_dive() -> None:
    holder, ball = _holder(), _ball()
    defender = player("Défenseur", "away", 97.3, 34.0, "DC")
    assert match._keeper_dive(ball, holder, [holder, defender], ball.position, DT, NOW, None) is None
    _step_ball(ball, DT, [holder, defender], NOW)
    assert not _dives(ball)


def test_a_missed_dive_takes_the_step_and_the_next_one_goes_on(monkeypatch) -> None:
    """Plongeon raté : ni tacle ni décision du porteur pendant ce pas (0,1 s), ballon toujours à lui ; un défenseur peut tacler
    au pas suivant, le gardien est au sol."""
    asked = []
    monkeypatch.setattr(gardien, "dive_win_probability", lambda *a: 0.0)
    monkeypatch.setattr(match, "best_placed_tackler", lambda h, players, r, *a: asked.append([p.name for p in players]))
    players = [_holder(), player("Défenseur", "away", 97.0, 35.0, "DC"), _keeper()]
    ball = _ball()
    _step_ball(ball, DT, players, NOW)
    assert [e.detail for e in _dives(ball)] == [DIVE_MISSED] and ball.holder == "Porteur" and not asked
    _step_ball(ball, DT, players, NOW + DT)
    assert len(_dives(ball)) == 1 and asked and all("Gardien" not in names for names in asked)


def test_outside_his_box_he_never_uses_his_hands() -> None:
    seed_streams(1)
    out: Counter = Counter()
    for _ in range(300):
        ball = _ball(80.41)
        _step_ball(ball, DT, [_holder(80.0), _keeper(81.3)], NOW)
        out.update(e.detail for e in _dives(ball))
    assert set(out) == {DIVE_MISSED, PARRIED}


def test_ball_crossing_the_line_in_the_same_step(monkeypatch) -> None:
    """Le ballon passe à portée puis franchit la ligne pendant le pas : gagné, pas de but ; raté, but."""
    for chance, goal in ((1.0, None), (0.0, "home")):
        monkeypatch.setattr(gardien, "dive_win_probability", lambda *a, p=chance: p)
        seed_streams(1)
        ball = _ball(104.7)
        scored = _step_ball(ball, DT, [_holder(PITCH_LENGTH_M - 0.2), _keeper(104.6, 34.6)], NOW)
        assert len(_dives(ball)) == 1 and scored == goal


def test_a_defender_who_touches_the_ball_first_leaves_no_dive(monkeypatch) -> None:
    defender = player("Défenseur", "away", 97.0, 34.0, "DC")
    monkeypatch.setattr(match, "_touch_intercepted", lambda *a: defender)
    holder, ball = _holder(), _ball()
    ball.touch = conduite.new_touch(holder, NOW - 0.1, ball.position, Vec2(105.0, 34.0), match.CONTROL_RADIUS_M)
    _step_ball(ball, DT, [holder, defender, _keeper()], NOW)
    assert not _dives(ball)


def test_the_keeper_never_tackles(monkeypatch) -> None:
    """Ni debout ni glissé : Tackling et Aggression du gardien ne sont plus lus face au porteur."""
    asked = []
    monkeypatch.setattr(match, "best_placed_tackler", lambda h, players, r, *a: asked.extend(p.name for p in players))
    monkeypatch.setattr(match, "_keeper_dive", lambda *a: None)
    _step_ball(_ball(), DT, [_holder(), player("Défenseur", "away", 97.0, 35.0, "DC"), _keeper()], NOW)
    assert "Défenseur" in asked and "Gardien" not in asked
    monkeypatch.undo()
    monkeypatch.setattr(match, "_keeper_dive", lambda *a: None)  # sans plongeon, le meilleur tacleur du monde ne prend rien
    seed_streams(1)
    for _ in range(300):
        ball = _ball()
        _step_ball(ball, DT, [_holder(), _keeper(Tackling=99, Aggression=99)], NOW)
        assert ball.holder == "Porteur"


def test_he_tries_again_once_up_and_not_before(monkeypatch) -> None:
    monkeypatch.setattr(gardien, "dive_win_probability", lambda *a: 0.0)
    holder, keeper, ball = _holder(speed=0.0), _keeper(), _ball()
    times = [NOW + DT * k for k in range(25)]
    for now in times:
        _step_ball(ball, DT, [holder, keeper], now)
    dives = [e.minute * 60.0 for e in _dives(ball)]
    assert len(dives) >= 2 and min(b - a for a, b in zip(dives, dives[1:])) >= gardien.ground_time_s(keeper) - 1e-6


def test_a_keeper_on_the_ground_does_not_stop_the_holder() -> None:
    """Après un plongeon raté, le porteur passe : le corps du gardien au sol le dévie, ne le bloque pas."""
    holder, keeper = _holder(96.6), _keeper(97.3, 34.1)
    for _ in range(12):
        holder.velocity = Vec2(6.0, holder.velocity.y)  # il continue sa course
        holder.position = holder.position + holder.velocity * DT
        _resolve_player_collisions([holder, keeper])
        keeper.velocity = Vec2(0.0, 0.0)
    assert holder.position.x > keeper.position.x + 1.0


def test_same_seed_same_dives() -> None:
    assert _outcomes(200) == _outcomes(200)


def test_five_points_per_step_decide_like_two_hundred(monkeypatch) -> None:
    """Constante de calcul `_DIVE_SAMPLES` : même décision qu'une recherche 40 fois plus fine, point de contact à moins de 0,2 m
    (20 000 situations tirées au hasard : `mesures/l100a1_points.py`)."""
    contacts = 0
    for k in range(600):
        keeper = _keeper(x=96.6 + 0.04 * (k % 40), y=34.0 + 0.08 * (k // 40))
        speed = 1.0 + k % 7  # premier avec 40 : toutes les places à toutes les vitesses
        found = []
        for samples in (match._DIVE_SAMPLES, 200):
            monkeypatch.setattr(match, "_DIVE_SAMPLES", samples)
            found.append(_dive_contact(_ball(), _holder(speed=speed), keeper, Vec2(96.41 - speed * DT, 34.0), DT, NOW))
            monkeypatch.undo()
        assert (found[0] is None) == (found[1] is None)
        if found[0] is not None:
            contacts += 1
            assert found[0].distance_to(found[1]) < 0.2
    assert 100 < contacts < 500  # les deux cas sont joués
