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
    urgent = result["replacements urgents"]  # part des replacements jugés urgents (L121a)
    decisions = sum(v for k, v in urgent.items() if k.endswith("|décisions"))
    sprints = sum(v for k, v in urgent.items() if k.endswith("|urgentes"))
    assert decisions > 0 and 0 < sprints < decisions
    assert "replacements sans ballon jugés urgents (part du temps de décision)" in out


def test_keeper_restart_probe_leaves_the_engine_unchanged() -> None:
    result = sonde_relances_gardien.play(0, 8.0)
    assert result["empreinte"] == mesure_recuperations.play(0, 8.0, probe=False)["empreinte"]
    assert isinstance(sonde_relances_gardien.analyse([result]), dict)


def test_urgent_share_counts_replacements_without_the_ball_only() -> None:  # A2 de l'expert (L121a)
    from types import SimpleNamespace

    from v2engine.cerveau import REPLACEMENT
    from v2engine.situation import DEFENSE_PLACEE, POSSESSION_INSTALLEE
    probe = sonde_bloc.Probe()
    ball = SimpleNamespace(threat_reads={"a": SimpleNamespace(sprinting=True)})
    player = SimpleNamespace(name="a", poste="DC")
    for situation in (DEFENSE_PLACEE, POSSESSION_INSTALLEE):
        intention = SimpleNamespace(role=REPLACEMENT, action="se replacer", intensity=1.0, situation=situation,
                                    target=None)
        probe.think(lambda *args, **kwargs: intention)(player, ball)
    assert probe.urgent == {"DC|décisions": 1, "DC|urgentes": 1}  # la décision en possession n'est pas comptée
