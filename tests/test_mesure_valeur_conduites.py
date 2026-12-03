"""Relevé de la valeur des conduites (ticket v2-realisme/53) : valeur réalisée lue dans la piste du ballon, conduite,
réception d'une passe, et moteur inchangé par le relevé."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from scripts.mesure_valeur_conduites import Track, ValueProbe, aggregate, kind_of, play
from tests.scenes import player
from v2engine.danger import danger, loss_cost
from v2engine.geometry import Vec2
from v2engine.trace import BUT


def _trace(points, goals=()):
    """Piste construite : `points` = (seconde, porteur, x, y) ; A et B à domicile, X à l'extérieur."""
    track = [SimpleNamespace(minute=t / 60.0, holder=h, position=Vec2(x, y)) for t, h, x, y in points]
    players = [SimpleNamespace(name=n, team=team) for n, team in (("A", "home"), ("B", "home"), ("X", "away"))]
    events = [SimpleNamespace(kind=BUT, minute=t / 60.0, team=team) for t, team in goals]
    return SimpleNamespace(ball_track=track, ticks=[SimpleNamespace(players=players)], events=events)


def test_realized_kept_lost_goal_and_unresolved() -> None:
    kept = Track(_trace([(0.0, "A", 50, 34), (1.0, "A", 55, 34), (3.0, "B", 70, 34)]))
    assert kept.realized(0.0, 3.0, "home") == pytest.approx(danger(Vec2(70, 34), "home"))
    lost = Track(_trace([(0.0, "A", 50, 34), (1.0, "X", 52, 30), (3.0, "X", 40, 30)]))
    assert lost.realized(0.0, 3.0, "home") == pytest.approx(-loss_cost(Vec2(52, 30), "home"))
    goal = Track(_trace([(0.0, "A", 95, 34), (1.0, None, 105, 34)], goals=[(1.0, "home")]))
    assert goal.realized(0.0, 3.0, "home") == 1.0
    # en l'air à l'horizon : un coéquipier le reçoit ensuite (danger à l'horizon), ou personne (non résolue)
    flying = Track(_trace([(0.0, "A", 50, 34), (2.9, None, 60, 34), (3.0, None, 62, 34), (4.0, "B", 70, 34)]))
    assert flying.realized(0.0, 3.0, "home") == pytest.approx(danger(Vec2(62, 34), "home"))
    nobody = Track(_trace([(0.0, "A", 50, 34), (3.0, None, 62, 34)]))
    assert nobody.realized(0.0, 3.0, "home") is None


def test_carry_and_reception() -> None:
    track = Track(_trace([(0.0, "A", 50, 34), (0.5, "A", 53, 34), (1.0, "X", 54, 34)]))
    assert track.carry(0.0, "A") == (True, Vec2(53, 34), True)  # dépossédé pendant sa conduite
    track = Track(_trace([(0.0, "A", 50, 34), (1.5, "A", 58, 34)]))
    assert track.carry(0.0, "A") == (False, Vec2(58, 34), False)  # conduite tenue 1,5 s
    track = Track(_trace([(0.0, "A", 50, 34), (0.5, None, 55, 34), (1.5, "B", 70, 34)]))
    lost, last, ended = track.carry(0.0, "A")
    assert not lost and ended and last == Vec2(50, 34)  # passe : la conduite n'est pas perdue
    assert track.received(0.0, "home", "A") is True
    assert Track(_trace([(0.0, "A", 50, 34), (0.5, None, 55, 34), (1.5, "X", 70, 34)])).received(0.0, "home", "A") \
        is False


def test_kind_of() -> None:
    assert kind_of(SimpleNamespace(kind="dribble")) == "conduite"
    assert kind_of(SimpleNamespace(kind="pass", lofted=True, cross=False)) == "passe en l'air"
    assert kind_of(SimpleNamespace(kind="pass", lofted=False, cross=False)) == "passe au sol"
    assert kind_of(SimpleNamespace(kind="pass", lofted=True, cross=True)) is None
    assert kind_of(SimpleNamespace(kind="shot")) is None


def test_announced_danger_without_free_point() -> None:
    """Réserve A1 du ticket 53 : sans point libre, danger annoncé au porteur et distance nulle, comme le moteur."""
    holder = player("Porteur", "home", 50.0, 34.0)
    glued = player("Def", "away", 51.0, 34.0)
    action = SimpleNamespace(kind="dribble", value=0.0, point=Vec2(55.0, 34.0))
    rec = ValueProbe.announce(holder, [glued], action, 0.0, None)
    assert rec["danger annoncé"] == pytest.approx(danger(holder.position, "home"))
    assert rec["distance annoncée"] == 0.0


def test_engine_unchanged_by_the_probe() -> None:
    probed, plain = play(0, 8.0, probe=True), play(0, 8.0, probe=False)
    assert probed["empreinte"] == plain["empreinte"]
    assert any(r["type"] == "conduite" for r in probed["décisions"])
    out = aggregate([probed])
    assert out["décisions relevées"] == len(probed["décisions"])
