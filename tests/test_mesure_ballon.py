"""Relevé de la physique du ballon (ticket v2-realisme/14d, lot L29) : trajets relevés par type, résumé cohérent."""

from __future__ import annotations

from scripts.mesure_ballon import KINDS, play, report


def test_releve_court() -> None:
    rows = play(0, duration_minutes=4.0)
    assert rows
    assert {r["type"] for r in rows} <= set(KINDS)
    assert any(r["type"] == "passe au sol" for r in rows)
    for r in rows:
        assert r["distance"] >= 1.0 and r["duree"] >= 0.0 and r["v0"] > 0.0
        assert r["ecart_lateral"] >= 0.0
    summary = report(rows)
    assert sum(e["n"] for e in summary.values()) == len(rows)
    ground = summary["passe au sol"]
    assert ground["distance"]["p50"] <= ground["distance"]["p90"] <= ground["distance"]["max"]
