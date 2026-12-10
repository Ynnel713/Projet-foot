"""Sonde de trace du déplacement sans ballon (ticket v2-realisme/L112) : moteur inchangé avec la sonde, causes
relevées et analyse lisible sur un match court."""

from __future__ import annotations

from scripts import mesure_recuperations, sonde_trace_sans_ballon


def test_trace_probe_leaves_the_engine_unchanged() -> None:
    result = sonde_trace_sans_ballon.play(0, 8.0)
    assert result["empreinte"] == mesure_recuperations.play(0, 8.0, probe=False)["empreinte"]
    assert result["rôles par cause"] and result["arrêts par cause"] and result["écarts"]
    out = sonde_trace_sans_ballon.analyse([result])
    assert "arrêts, par ce qui les précède" in out
