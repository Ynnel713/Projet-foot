"""Diagnostic de l'entonnoir (lot v2-collectif/L43a) : zones saturées, renversements, passes qui cassent une ligne, et
moteur inchangé par le relevé."""

from __future__ import annotations

from scripts.diagnostic_entonnoir import aggregate, crowd, depth, play
from tests.scenes import player
from v2engine.geometry import Vec2


def test_depth_and_crowd() -> None:
    assert depth("home", 30.0) == 30.0 and depth("away", 30.0) == 75.0
    rivals = [player(f"X{k}", "away", 50.0 + k, 34.0, "MC") for k in range(3)] + [player("G", "away", 100.0, 34.0, "GK")]
    assert crowd(Vec2(50.0, 34.0), "home", rivals) == 3
    assert crowd(Vec2(50.0, 50.0), "home", rivals) == 0


def test_engine_unchanged_by_the_probe() -> None:
    probed, plain = play(0, 8.0, probe=True), play(0, 8.0, probe=False)
    assert probed["empreinte"] == plain["empreinte"]
    assert any("renversement" in d for d in probed["décisions"])
    assert aggregate([probed])["matchs"] == 1
