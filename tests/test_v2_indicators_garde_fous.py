"""Garde-fous de la frappe (lot v2-attributs-restants/L37, ticket v2-realisme/32) : suivi des occasions franches.
Une passe en vol ne ferme pas l'épisode : la suite est lue sur le prochain porteur (partenaire : passe ; adversaire :
perte), ou au coup de sifflet."""

from __future__ import annotations

from types import SimpleNamespace

import scripts.v2_indicators as ind
from tests.scenes import player
from v2engine.cerveau import OPPONENT_GOAL

GOAL = OPPONENT_GOAL["home"]
SIDE = 1.0 if GOAL.x > 50.0 else -1.0


def _players():
    holder = player("A", "home", GOAL.x - SIDE * 8.0, GOAL.y, "BU")  # seul à 8 m, face au but
    mate = player("B", "home", GOAL.x - SIDE * 14.0, GOAL.y - 6.0, "MC")
    rival = player("D", "away", GOAL.x - SIDE * 30.0, GOAL.y + 20.0, "DC")
    return [holder, mate, rival]


def _play(holders: list[str | None], restart_at: int | None = None) -> dict:
    c, players = ind.Collector(), _players()
    for tick, holder in enumerate(holders):
        ball = SimpleNamespace(holder=holder, restart=object() if tick == restart_at else None)
        c._guard_open_chance(tick * 0.1, players, ball)
    return {k.split("garde-fous : ")[1]: v for k, v in c.count.items() if k.startswith("garde-fous : occasions")}


def test_a_pass_in_flight_is_counted_as_a_pass_when_the_mate_receives_it() -> None:
    counts = _play(["A", "A", None, None, "B"])
    assert counts == {"occasions franches": 1, "occasions franches refusées, passe": 1}


def test_a_ball_won_by_an_opponent_is_a_loss_and_a_whistle_ends_the_episode() -> None:
    assert _play(["A", None, "D"])["occasions franches refusées, perte"] == 1
    assert _play(["A", None, None], restart_at=2)["occasions franches refusées, ballon libre ou arrêt de jeu"] == 1
    assert "occasions franches" not in _play(["A", None, None])  # ballon encore en jeu : épisode ouvert


def test_a_shot_closes_the_episode_as_taken() -> None:
    c, players = ind.Collector(), _players()
    c._guard_open_chance(0.0, players, SimpleNamespace(holder="A", restart=None))
    c._guard_shot = {"A": 0.1}
    c._guard_open_chance(0.1, players, SimpleNamespace(holder=None, restart=None))
    assert c.count["garde-fous : occasions franches tirées"] == 1
    assert c.count["garde-fous : occasions franches"] == 1
