"""Diagnostic de la prudence balle au pied par poste (lot v2-realisme/L94) : familles, zones, mètres conduits, et
moteur inchangé par le relevé."""

from __future__ import annotations

from types import SimpleNamespace

from scripts.diagnostic_prudence_defenseurs import (aggregate, beyond_halfway, carried_metres, family, in_own_box,
                                                    play)
from v2engine.geometry import Vec2


def test_families_and_zones() -> None:
    assert [family(p) for p in ("GK", "DC", "LB", "MDC", "BU", "AG")] == ["GK", "DC", "LAT", "MIL", "ATT", "ATT"]
    assert in_own_box("home", 10.0, 34.0) and not in_own_box("home", 20.0, 34.0)
    assert in_own_box("away", 95.0, 34.0) and not in_own_box("away", 10.0, 34.0)
    assert beyond_halfway("home", 60.0) and not beyond_halfway("away", 60.0)


def test_carried_metres_counts_keeper_outside_his_box() -> None:
    track = [SimpleNamespace(holder="G", position=Vec2(x, 34.0), dead=False) for x in (10.0, 14.0, 18.0, 24.0)]
    trace = SimpleNamespace(ball_track=track,
                            ticks=[SimpleNamespace(players=[SimpleNamespace(name="G", team="home")])])
    out = carried_metres(trace, {"G": "GK"})["GK"]
    assert out["possessions"] == 1
    assert out["mètres"] == 14.0
    assert out["mètres hors zone"] == 10.0  # de 18 à 24 m (6), et le pas qui finit à 18 m, hors de la surface (16,5)


def test_engine_unchanged_by_the_probe() -> None:
    probed, plain = play(0, 8.0, probe=True), play(0, 8.0, probe=False)
    assert probed["empreinte"] == plain["empreinte"]
    assert any(d["type"] == "dribble" for d in probed["décisions"])
    out = aggregate([probed])
    assert set(out) >= {"GK", "DC", "LAT", "MIL", "ATT"}
