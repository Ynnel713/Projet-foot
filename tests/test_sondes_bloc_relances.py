"""Sondes de diagnostic du bloc (ticket v2-realisme/L98) et des relances du gardien (ticket v2-realisme/L111) :
moteur inchangé avec la sonde, analyse lisible sur un match court."""

from __future__ import annotations

from scripts import mesure_recuperations, sonde_bloc, sonde_relances_gardien


def test_block_probe_leaves_the_engine_unchanged() -> None:
    result = sonde_bloc.play(0, 8.0)
    assert result["empreinte"] == mesure_recuperations.play(0, 8.0, probe=False)["empreinte"]
    out = sonde_bloc.analyse([result])
    assert out["matchs"] == 1 and "délai jusqu'au premier pas vers sa place" in out
    assert any(key.startswith("distance à sa place, défense placée") for key in out)
    assert any(key.startswith("revenants (replacement, repli)") for key in out)  # bascule des revenants (L105)


def test_keeper_restart_probe_leaves_the_engine_unchanged() -> None:
    result = sonde_relances_gardien.play(0, 8.0)
    assert result["empreinte"] == mesure_recuperations.play(0, 8.0, probe=False)["empreinte"]
    assert isinstance(sonde_relances_gardien.analyse([result]), dict)
