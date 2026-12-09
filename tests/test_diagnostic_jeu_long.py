"""Diagnostic du jeu long des défenseurs (lot v2-collectif/L43b) : relevé sans effet sur le jeu."""

from __future__ import annotations

from scripts.diagnostic_jeu_long import aggregate, play


def test_engine_unchanged_by_the_probe() -> None:
    assert play(0, duration_minutes=6.0)["empreinte"] == play(0, duration_minutes=6.0, probe=False)["empreinte"]


def test_records_defenders_in_their_build_up_zone() -> None:
    result = play(1, duration_minutes=10.0)
    rows = result["décisions"]
    assert rows
    assert all(r["famille"] in ("central", "latéral") and r["sûres"] in (0, 1, 2) for r in rows)
    assert all("perdue 5 s" in r for r in rows)
    out = aggregate([result])
    assert out["matchs"] == 1 and "choix, mode contre-attaque" in out
