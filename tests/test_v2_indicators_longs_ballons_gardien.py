"""Indicateur de la série : longs ballons du gardien gardés par son équipe (ticket v2-collectif/15e1), sorties de but
jouées long et relances longues en jeu séparées. Gardé si la première action qui tranche la possession après le long
ballon revient à son équipe (`scripts.v2_indicators.long_ball_kept`)."""

from __future__ import annotations

from scripts.v2_indicators import Collector, long_ball_kept
from v2engine.match import RELANCE_LONGUE
from v2engine.restart import GOAL_KICK, THROW_IN
from v2engine.trace import CONTROLE_RATE, PASSE, PERTE, REMISE, RestartEvent, TraceEvent


def _event(i: int, kind: str, team: str | None, who: str | None, cause: int | None, detail: str | None = None,
           other: str | None = None) -> TraceEvent:
    return TraceEvent(i, i / 60.0, kind, team, who, cause, detail, other)


def test_long_ball_kept_reads_the_first_action_that_settles_possession() -> None:
    kick = _event(0, PASSE, "home", "G", None, RELANCE_LONGUE, "BU")
    kept = [kick, _event(1, CONTROLE_RATE, "home", "BU", 0), _event(2, PASSE, "home", "MC", 1)]
    lost = [kick, _event(1, PERTE, "home", "BU", 0, "passe interceptée", "DC")]
    won_back = [kick, _event(1, PERTE, "away", "DC", 0, "contrôle", "BU")]
    out = [kick, _event(1, REMISE, "away", "LB", 0, THROW_IN)]
    unsettled = [kick, _event(1, CONTROLE_RATE, "home", "BU", 0), _event(2, REMISE, "away", "BU", None, "engagement")]
    assert long_ball_kept(kept, kick) is True
    assert long_ball_kept(lost, kick) is False
    assert long_ball_kept(won_back, kick) is True
    assert long_ball_kept(out, kick) is False
    assert long_ball_kept(unsettled, kick) is None
    assert long_ball_kept([kick], kick) is None


def test_the_collector_counts_long_keeper_balls_by_origin() -> None:
    c = Collector()
    c.poste = {"G": "GK", "DC": "DC", "BU": "BU"}
    for long in (False, True):  # une sortie de but courte puis une longue, dans l'ordre du journal
        c.on_restart(RestartEvent(1.0, GOAL_KICK, "home", 5.0, 34.0, None, 20.0, long, "BU"))
    events = [_event(0, REMISE, "home", "G", None, GOAL_KICK, "DC"), _event(1, PASSE, "home", "DC", 0),
              _event(2, PERTE, "home", "BU", 1, "passe interceptée"), _event(3, REMISE, "home", "G", 2, GOAL_KICK, "BU"),
              _event(4, PERTE, "home", "BU", 3, "passe interceptée"), _event(5, PASSE, "away", "X", 4),
              _event(6, PASSE, "home", "G", 5, RELANCE_LONGUE, "BU"), _event(7, PASSE, "home", "BU", 6),
              _event(8, PASSE, "home", "DC", 7, RELANCE_LONGUE, "BU"), _event(9, PASSE, "home", "BU", 8)]
    c.on_events(events)
    assert c.count["longs ballons du gardien : sortie de but"] == 1  # la courte n'est pas comptée
    assert c.count["longs ballons du gardien gardés : sortie de but"] == 0
    assert c.count["longs ballons du gardien : en jeu"] == 1  # la relance longue du central n'est pas comptée
    assert c.count["longs ballons du gardien gardés : en jeu"] == 1
    assert c.goal_kicks_long == []  # remis à zéro pour le match suivant
