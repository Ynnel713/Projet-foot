"""Sonde des changements de rôle et des sauts de place (ticket v2-realisme/L98b) : moteur inchangé avec la sonde,
analyse et comparaison lisibles sur un match court."""

from __future__ import annotations

from scripts import mesure_recuperations, sonde_bascules


def test_switch_probe_leaves_the_engine_unchanged() -> None:
    result = sonde_bascules.play(0, 8.0)
    assert result["empreinte"] == mesure_recuperations.play(0, 8.0, probe=False)["empreinte"]
    out = sonde_bascules.analyse([result])
    assert out["changements de rôle par joueur et par minute"] > 0.0
    assert "saut de la place au changement de situation" in out
    assert sonde_bascules.compare([result], [result])
