"""Sonde du suivi de sa place (ticket v2-realisme/L98c, réserve A1 du L98b) : moteur inchangé avec la sonde,
analyse et comparaison lisibles sur un match court."""

from __future__ import annotations

from scripts import mesure_recuperations, sonde_suivi_place


def test_place_following_probe_leaves_the_engine_unchanged() -> None:
    result = sonde_suivi_place.play(0, 8.0)
    assert result["empreinte"] == mesure_recuperations.play(0, 8.0, probe=False)["empreinte"]
    assert result["replacement"]
    out = sonde_suivi_place.analyse([result])
    assert "coulissement sur 5 s" in out
    assert sonde_suivi_place.compare([result], [result])
