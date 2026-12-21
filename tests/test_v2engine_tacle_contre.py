"""Tacle gagné : possession propre ou ballon contré (ticket v2-realisme/11u, lot L22) : part de possession propre selon
la chance de réussite (Tackling), même gagnant qu'avant à graine égale, ballon dévié libre et tracé."""

from __future__ import annotations

from dataclasses import replace

from scenes import player
from v2engine import flux
from v2engine.ball_state import BallState
from v2engine.duel import (SLIDE_CLEAN_FACTOR, TackleResult, clean_tackle_share, resolve_tackle, tackle_deflection,
                           tackle_foul_given_outcome, tackle_probabilities)
from v2engine.flux import seed_streams
from v2engine.geometry import Vec2
from v2engine.match import _step_ball
from v2engine.possession import MISS_RETRY_S
from v2engine.trace import PERTE, TACLE_CONTRE, EventLog


def _face(tackling: int):
    """Porteur (domicile) en (50, 34) qui va vers x croissant ; défenseur de face à 1 m, immobile."""
    holder = replace(player("Porteur", "home", 50.0, 34.0, Strength=55), velocity=Vec2(5.0, 0.0), facing=Vec2(1.0, 0.0))
    defender = replace(player("Défenseur", "away", 51.0, 34.0, poste="DC", Tackling=tackling, Aggression=11),
                       facing=Vec2(-1.0, 0.0))
    return holder, defender


def _clean_share(tackling: int, draws: int = 4000) -> float:
    holder, defender = _face(tackling)
    seed_streams(1)
    results = [resolve_tackle(defender, holder) for _ in range(draws)]
    won = [r for r in results if r.won]
    return sum(r.clean for r in won) / len(won)


def test_tackling_raises_the_clean_share_never_to_one() -> None:
    """Scène du ticket : Tackling 90 contre 40, même tacle gagné : possession propre plus fréquente à 90, jamais 100 %."""
    high, low = _clean_share(90), _clean_share(40)
    assert high > low + 0.25
    assert high < 0.97 and low > 0.05
    holder, defender = _face(90)
    success = tackle_probabilities(defender, holder)[0]
    assert abs(high - clean_tackle_share(success)) < 0.03  # part propre = chance de réussite


def test_slide_is_clean_less_often() -> None:
    assert clean_tackle_share(0.6, sliding=True) == 0.6 * SLIDE_CLEAN_FACTOR < clean_tackle_share(0.6)


def test_same_seed_same_winner_as_before() -> None:
    """Sans tirage ajouté : gagné ou non, faute ou non, comme le tirage d'avant le 11u (réussite, puis faute) ; la faute
    est lue selon l'issue du premier tirage depuis le ticket v2-realisme/L152."""
    holder, defender = _face(55)
    success, foul_p = tackle_probabilities(defender, holder)
    seed_streams(7)
    new = [resolve_tackle(defender, holder) for _ in range(500)]
    seed_streams(7)
    old = []
    for _ in range(500):
        won = flux.DUEL.random() < success
        foul = flux.DUEL.random() < tackle_foul_given_outcome(foul_p, won)
        old.append((won and not foul, foul))
    assert [(r.won, r.foul) for r in new] == old
    assert all(r.won for r in new if r.clean and not r.foul)


def test_deflection_depends_on_the_tackler_run() -> None:
    """De face, défenseur immobile : le ballon repart vers le porteur. Glissé lancé par le côté : il part dans le sens
    du glissé, plus vite."""
    import random

    holder, defender = _face(55)
    ball_at, ball_v = Vec2(50.5, 34.0), Vec2(5.0, 0.0)
    front = tackle_deflection(defender, ball_at, ball_v, random.Random(0))
    assert front.x < 0.0
    slider = replace(defender, position=Vec2(50.5, 35.0), velocity=Vec2(0.0, -7.0))
    side = tackle_deflection(slider, ball_at, ball_v, random.Random(0))
    assert side.y < -3.0 and side.length() > front.length()


def test_a_deflected_tackle_leaves_the_ball_loose_and_traced(monkeypatch) -> None:
    holder, defender = _face(55)
    defender = replace(defender, position=Vec2(51.0, 34.0), velocity=Vec2(-2.0, 0.0))
    monkeypatch.setattr("v2engine.match.resolve_tackle",
                        lambda tackler, h, **kw: TackleResult(won=True, foul=False, clean=False))
    monkeypatch.setattr("v2engine.match.should_attempt_tackle", lambda *a: True)
    seed_streams(3)
    ball = BallState(position=Vec2(50.3, 34.0), velocity=Vec2(5.0, 0.0), holder="Porteur", next_decision_s=99.0)
    ball.log = EventLog([])
    _step_ball(ball, 0.1, [holder, defender], 10.0)
    kinds = [e.kind for e in ball.log.events]
    assert TACLE_CONTRE in kinds and PERTE not in kinds
    event = next(e for e in ball.log.events if e.kind == TACLE_CONTRE)
    assert (event.player, event.other, event.detail) == ("Porteur", "Défenseur", "debout")
    assert ball.holder is None and ball.velocity.length() > 1.0
    assert ball.last_toucher == "Défenseur"
    assert ball.control_ban_until_s["Défenseur"] == 10.0 + MISS_RETRY_S
    assert ball.unsettled_until_s.get("Porteur", 0.0) > 10.0  # tacle subi : il dispute le ballon après son délai


def test_a_side_tackle_on_a_running_holder_keeps_the_ball_going_forward(monkeypatch) -> None:
    """Réserve A2 de l'expert : en match, le ballon tenu a une vitesse nulle ; le contré part avec la course du
    porteur (sa touche, sinon sa vitesse) : tacle de côté sur un porteur lancé, le ballon garde une part vers l'avant."""
    holder, defender = _face(55)
    defender = replace(defender, position=Vec2(50.3, 35.0), velocity=Vec2(0.0, -2.0), facing=Vec2(0.0, -1.0))
    monkeypatch.setattr("v2engine.match.resolve_tackle",
                        lambda tackler, h, **kw: TackleResult(won=True, foul=False, clean=False))
    monkeypatch.setattr("v2engine.match.should_attempt_tackle", lambda *a: True)
    seed_streams(3)
    ball = BallState(position=Vec2(50.3, 34.0), velocity=Vec2(0.0, 0.0), holder="Porteur", next_decision_s=99.0)
    ball.log = EventLog([])
    _step_ball(ball, 0.1, [holder, defender], 10.0)
    assert ball.holder is None
    assert ball.velocity.x > 1.0 and ball.velocity.y < -1.0  # vers l'avant du porteur et dans le sens du tacle


def test_possession_three_seconds_after_a_deflected_tackle_reads_the_holder() -> None:
    """Réserve A3 de l'expert : ballon contré ramassé par l'équipe du tacleur puis conduit plus de 3 s, sans passe ni
    tir : compté pour l'équipe du tacleur (relevé du porteur à chaque pas, pas seulement les événements)."""
    from scripts.v2_indicators import team_holding_after
    from v2engine.trace import TraceEvent

    contre = TraceEvent(id=0, minute=1.0, kind=TACLE_CONTRE, team="home", player="Porteur", detail="debout",
                        other="Défenseur", cause=None)
    holders = [(0.0, "home"), (60.0, None), (60.8, "away")]  # contré à 60 s, ramassé par « away » à 60,8 s
    assert team_holding_after([contre], contre, holders=holders) == "away"
    assert team_holding_after([contre], contre) is None  # sans relevé : aucun événement ne tranche
    loose = [(0.0, "home"), (60.0, None), (61.0, "away"), (62.0, None)]  # libre à 63 s : dernier porteur depuis
    assert team_holding_after([contre], contre, holders=loose) == "away"


def test_a_clean_tackle_still_gives_the_ball(monkeypatch) -> None:
    holder, defender = _face(55)
    monkeypatch.setattr("v2engine.match.resolve_tackle",
                        lambda tackler, h, **kw: TackleResult(won=True, foul=False, clean=True))
    monkeypatch.setattr("v2engine.match.should_attempt_tackle", lambda *a: True)
    seed_streams(3)
    ball = BallState(position=Vec2(50.3, 34.0), velocity=Vec2(5.0, 0.0), holder="Porteur", next_decision_s=99.0)
    ball.log = EventLog([])
    _step_ball(ball, 0.1, [holder, defender], 10.0)
    assert ball.holder == "Défenseur" and ball.velocity.length() == 0.0
