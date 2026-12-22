"""Diagnostic de la prudence du porteur (ticket v2-realisme/L148a) : tiers et tranches, contexte d'une perte, et rejeu
exact (moteur inchangé par la sonde, vrai choix retrouvé par la réplique)."""

from __future__ import annotations

from types import SimpleNamespace

from scripts.diagnostic_prudence_porteur import (aggregate, behind_band, gene_band, kaplan_meier_loss, loss_context,
                                                 play, tables_from, third)
from v2engine.geometry import Vec2


def test_thirds_and_bands() -> None:
    assert [third("home", x) for x in (10.0, 50.0, 90.0)] == ["déf", "méd", "off"]
    assert [third("away", x) for x in (10.0, 50.0, 90.0)] == ["off", "méd", "déf"]
    assert [gene_band(g) for g in (0.0, 0.2, 0.5)] == ["libre", "faible", "forte"]
    assert [behind_band(n) for n in (0, 1, 4)] == ["0", "1", "2+"]


def test_kaplan_meier_treats_voluntary_release_as_censoring() -> None:
    # sortie à 0,2 s (passe), perte à 0,5 s sur 3 encore observés, puis deux conduites gardées : 1 - 2/3
    observations = [(0.5, True), (1.0, False), (1.5, False), (0.2, False)]
    assert abs(kaplan_meier_loss(observations, 1.5) - 1.0 / 3.0) < 1e-12
    assert kaplan_meier_loss(observations, 0.4) == 0.0
    brute = sum(lost for _, lost in observations) / len(observations)
    assert kaplan_meier_loss(observations, 1.5) >= brute


def test_loss_context_counts_keeper_and_field_players_behind() -> None:
    players = [SimpleNamespace(team="home", poste="GK", position=Vec2(5.0, 34.0)),
               SimpleNamespace(team="home", poste="DC", position=Vec2(20.0, 30.0)),
               SimpleNamespace(team="home", poste="MC", position=Vec2(40.0, 30.0)),
               SimpleNamespace(team="away", poste="BU", position=Vec2(25.0, 34.0))]
    assert loss_context("home", Vec2(30.0, 34.0), players) == ("déf", True, "1")


def test_probe_leaves_the_match_unchanged_and_replays_the_real_choice() -> None:
    plain = play(0, 8.0, probe=False)
    first = play(0, 8.0)
    tables = {"ratio de perte": {"libre|méd": 2.0}, "coût réalisé": {"déf|gardien|tous": 0.05},
              "facteur de coût": {"déf|gardien|tous": 2.0}}
    replayed = play(0, 8.0, tables=tables)
    assert plain["empreinte"] == first["empreinte"] == replayed["empreinte"]
    assert replayed["décisions"] and all(d["réplique"] for d in replayed["décisions"])
    assert set(tables_from([first])) >= {"ratio de perte", "coût réalisé", "facteur de coût", "contrôle de la survie"}
    out = aggregate([replayed], replays=True)
    assert out["réplique : vrai choix retrouvé"].startswith("100.0000%")
