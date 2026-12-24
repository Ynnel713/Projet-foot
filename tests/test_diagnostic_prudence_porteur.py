"""Diagnostic de la prudence du porteur (ticket v2-realisme/L148a) : tiers et tranches, contexte d'une perte, et rejeu
exact (moteur inchangé par la sonde, vrai choix retrouvé par la réplique)."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from scripts.diagnostic_prudence_porteur import (VARIANT_SETS, Patches, aggregate, ball_origin, behind_band,
                                                 gene_band, kaplan_meier_loss, loss_context, losses, open_goal_factor,
                                                 play, tables_from, third, wilson)
from v2engine.danger import loss_cost
from v2engine.geometry import Vec2
from v2engine.trace import BUT


def test_thirds_and_bands() -> None:
    assert [third("home", x) for x in (10.0, 50.0, 90.0)] == ["déf", "méd", "off"]
    assert [third("away", x) for x in (10.0, 50.0, 90.0)] == ["off", "méd", "déf"]
    assert [gene_band(g) for g in (0.0, 0.2, 0.5)] == ["libre", "faible", "forte"]
    assert [behind_band(n) for n in (0, 1, 4)] == ["0", "1", "2+"]


def test_kaplan_meier_treats_voluntary_release_as_censoring() -> None:
    # sortie à 0,2 s (passe), perte à 0,5 s sur 3 encore observés, puis deux conduites gardées : 1 - 2/3
    observations = [(0.5, True), (1.0, False), (1.5, False), (0.2, False)]
    assert abs(kaplan_meier_loss(observations, 1.5) - 1.0 / 3.0) < 1e-12
    assert kaplan_meier_loss(observations, 0.4) == 0.0
    brute = sum(lost for _, lost in observations) / len(observations)
    assert kaplan_meier_loss(observations, 1.5) >= brute


def test_loss_context_counts_keeper_and_field_players_behind() -> None:
    players = [SimpleNamespace(team="home", poste="GK", position=Vec2(5.0, 34.0)),
               SimpleNamespace(team="home", poste="DC", position=Vec2(20.0, 30.0)),
               SimpleNamespace(team="home", poste="MC", position=Vec2(40.0, 30.0)),
               SimpleNamespace(team="away", poste="BU", position=Vec2(25.0, 34.0))]
    assert loss_context("home", Vec2(30.0, 34.0), players) == ("déf", True, "1")


def test_probe_leaves_the_match_unchanged_and_replays_the_real_choice() -> None:
    plain = play(0, 8.0, probe=False)
    first = play(0, 8.0)
    tables = {"ratio de perte": {"libre|méd": 2.0}, "coût réalisé": {"déf|gardien|tous": 0.05},
              "facteur de coût": {"déf|gardien|tous": 2.0}}
    replayed = play(0, 8.0, tables=tables)
    assert plain["empreinte"] == first["empreinte"] == replayed["empreinte"]
    assert replayed["décisions"] and all(d["réplique"] for d in replayed["décisions"])
    assert set(tables_from([first])) >= {"ratio de perte", "coût réalisé", "facteur de coût", "contrôle de la survie"}
    out = aggregate([replayed], replays=True)
    assert out["réplique : vrai choix retrouvé"].startswith("100.0000%")


def test_scoped_variants_only_reprice_the_losses_they_target() -> None:
    def squad(keeper_x: float) -> list:
        return [SimpleNamespace(team="home", poste="GK", position=Vec2(keeper_x, 34.0)),
                SimpleNamespace(team="away", poste="BU", position=Vec2(60.0, 34.0))]
    patches = Patches({"ratio de perte": {}, "coût réalisé": {}, "facteur de coût": {
        "déf|gardien|tous": 2.0, "déf|sans gardien|tous": 3.0, "méd|gardien|tous": 0.5, "méd|sans gardien|tous": 0.4}})
    deep, high = Vec2(28.0, 34.0), Vec2(50.0, 34.0)

    def factors(scope: str | None) -> list[float]:
        out = []
        for keeper_x in (5.0, 25.0):  # dans sa surface, puis sorti
            patches.players = squad(keeper_x)
            patches.apply(False, "mult", scope)()  # portée posée, moteur remis tel quel
            out += [round(patches.loss(p, "home") / loss_cost(p, "home"), 9) for p in (deep, high)]
        return out
    assert factors(None) == [2.0, 0.5, 3.0, 0.4]
    assert factors("déf") == [2.0, 1.0, 3.0, 1.0]
    assert factors("sorti") == [1.0, 1.0, 3.0, 1.0]
    assert factors("sorti partout") == [1.0, 1.0, 3.0, 0.4]


def test_full_action_horizon_ends_when_the_ball_changes_side_again() -> None:
    def point(second: float, holder: str | None, dead: bool = False) -> SimpleNamespace:
        return SimpleNamespace(minute=second / 60.0, holder=holder, dead=dead, position=Vec2(50.0, 34.0))
    men = [SimpleNamespace(name=n, team=t, poste="MC", position=Vec2(50.0, 34.0)) for n, t in (("h", "home"), ("a", "away"))]

    def outcome(track: list, goal_s: float) -> list[tuple[bool, bool]]:
        trace = SimpleNamespace(ball_track=track, ticks=[SimpleNamespace(minute=0.0, players=men)],
                                events=[SimpleNamespace(kind=BUT, minute=goal_s / 60.0, team="away")])
        return [(x["but 15 s"], x["but action"]) for x in losses(trace)]
    # longue action adverse : but à 30 s, hors des 15 s, dans l'action
    assert outcome([point(0, "h"), point(1, "a"), point(20, "a"), point(30, None, True)], 30.0) == [(False, True)]
    # ballon repris à 5 s, reperdu, but à 12 s : dans les 15 s de la première perte, dans l'action de la seconde seule
    assert outcome([point(0, "h"), point(1, "a"), point(5, "h"), point(6, "a"), point(12, None, True)], 12.0) \
        == [(True, False), (False, False), (True, True)]


@pytest.mark.parametrize("name", ["L148b", "L148b-geo"])
def test_l148b_variants_replay_the_real_choice(name: str) -> None:
    tables = {"ratio de perte": {}, "coût réalisé": {}, "facteur de coût": {"déf|gardien|tous": 2.0},
              "facteur de coût, action complète": {"déf|gardien|tous": 2.0}}
    variants = VARIANT_SETS[name]
    result = play(0, 8.0, tables=tables, variants=variants)
    assert result["empreinte"] == play(0, 8.0, probe=False)["empreinte"]
    assert all(d["réplique"] and set(d["variantes"]) == set(variants) for d in result["décisions"])
    assert set(aggregate([result], replays=True, variants=variants)["baisse relative d'I1 par variante"]["DC"]["déf"]) \
        == set(variants)


def test_open_goal_factor_grows_when_the_keeper_leaves_his_goal() -> None:
    def keeper(x: float) -> list:
        return [SimpleNamespace(team="home", poste="GK", position=Vec2(x, 34.0))]
    point = Vec2(28.0, 34.0)
    assert open_goal_factor("home", point, []) == 1.0
    assert open_goal_factor("home", point, keeper(28.0)) > 1.2  # il perd lui-même le ballon : personne devant le but
    assert open_goal_factor("home", point, keeper(4.0)) < open_goal_factor("home", point, keeper(28.0))
    mirror = [SimpleNamespace(team="away", poste="GK", position=Vec2(77.0, 34.0))]
    assert abs(open_goal_factor("away", Vec2(77.0, 34.0), mirror) - open_goal_factor("home", point, keeper(28.0))) < 1e-9


def test_keeper_ball_origin() -> None:
    def origin(steps: list, team: dict) -> str:  # (porteur, x, ballon mort), un pas par seconde
        track = SimpleNamespace(t=[float(i) for i in range(len(steps))], holder=[s[0] for s in steps],
                                pos=[Vec2(s[1], 34.0) for s in steps], team=team)
        return ball_origin(track, [s[2] for s in steps], len(steps) - 1.0, "g")
    team = {"g": "home", "d": "home", "a": "away"}
    assert origin([("d", 20, False), ("g", 10, False), (None, 15, False), ("g", 20, False)], team) == "sorti en conduisant"
    assert origin([("d", 40, False), (None, 30, False), ("g", 22, False)], team) == "passe reçue dehors"
    assert origin([("a", 40, False), (None, 30, False), ("g", 22, False)], team) == "ballon gagné dehors"
    assert origin([("d", 40, False), (None, 22, True), ("g", 22, False)], team) == "remise en jeu"


def test_wilson_interval() -> None:
    low, high = wilson(19, 203)
    assert (round(low, 3), round(high, 3)) == (0.061, 0.142)
