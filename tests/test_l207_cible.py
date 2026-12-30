"""Sonde de stabilité de la cible du premier défenseur (ticket v2-realisme/L207)."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from types import SimpleNamespace

from tests.scenes import player
from v2engine import defense, match
from v2engine.geometry import Vec2

PATH = Path(__file__).resolve().parent.parent / ".scratch" / "v2-realisme" / "mesures" / "l207_cible.py"
spec = importlib.util.spec_from_file_location("l207_cible", PATH)
probe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)


def test_compte_les_changements_de_cote_et_les_sauts(monkeypatch):
    """Cibles posées à la main : devant, devant, derrière (saut), derrière, puis un autre porteur, puis plus de ballon."""
    men = [player("D", x=40.0, y=34.0), player("P", team="away", x=50.0, y=34.0), player("Q", team="away", x=60.0, y=34.0)]
    script = [("P", 48.0), ("P", 48.5), ("P", 52.0), ("P", 52.0), ("Q", 58.0), (None, 58.0), ("P", 48.0)]

    def simulate(*args, **named):
        roles = defense.DefensiveRoles()
        for who, x in script:
            order = defense.Assignment(defense.PRESSEUR, Vec2(x, 34.0), who or "P", Vec2(0.0, 0.0))
            monkeypatch.setattr(roles, "assignments", {"D": order})
            roles.update(men, SimpleNamespace(holder=who))
    real = lambda self, *args, **named: None
    monkeypatch.setattr(defense.DefensiveRoles, "update", real)
    monkeypatch.setattr(match, "simulate_match", simulate)
    got = probe.play(3)
    assert got == {"graine": 3, "pas": 6, "porteurs": 3, "côté but": 4, "changements de côté": 1, "sauts": 1}
    assert defense.DefensiveRoles.update is real
