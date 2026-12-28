"""Contrôle court de la ligne 2 (lot v2-realisme/L203) : ancienne loi, substitution à un seul lecteur, sonde du point, lecture."""
import importlib
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from v2engine import defense, movement
from v2engine.geometry import Vec2
from v2engine.movement import PlayerState

sys.path.insert(0, str(Path(__file__).parents[1] / ".scratch/v2-realisme/mesures"))
lecteurs = importlib.import_module("l203_lecteurs")
releve = importlib.import_module("l203_point")
lire = importlib.import_module("l203_lire")


def _player(name="R", x=50.0, y=34.0, vx=0.0, vy=0.0, team="home", poste="MC"):
    return PlayerState(name=name, team=team, poste=poste, position=Vec2(x, y), velocity=Vec2(vx, vy),
                       home_target=Vec2(x, y), pace=60.0, acceleration=60.0, stamina=60.0)


def test_the_former_law_ignores_the_momentum_that_leads_away():
    still, away, ahead = _player(), _player(vx=-6.0), _player(vx=6.0)
    goal = Vec2(60.0, 34.0)
    assert lecteurs.former_s(away, goal) == lecteurs.former_s(still, goal) > lecteurs.former_s(ahead, goal)
    assert lecteurs.former_s(still, goal) == pytest.approx(movement.time_to_reach_s(still, goal))  # sans élan : même temps
    assert movement.time_to_reach_s(away, goal) > lecteurs.former_s(away, goal)
    assert lecteurs.former_s(still, still.position, 0.3) == 0.3


def test_only_the_rewired_copy_reads_the_former_law():
    away, goal = _player(vx=-6.0), Vec2(60.0, 34.0)
    before = movement.reaches_by(away, goal, lecteurs.former_s(away, goal))
    copy = lecteurs.rewired(movement.reaches_by, time_to_reach_s=lecteurs.former_s)
    assert copy(away, goal, lecteurs.former_s(away, goal)) and not before
    assert movement.reaches_by(away, goal, lecteurs.former_s(away, goal)) == before
    with pytest.raises(AssertionError):
        lecteurs.rewired(movement.reaches_by, nom_absent=1)


def test_without_a_variant_nothing_is_replaced():
    assert lecteurs.VARIANTE == "aucun" and lecteurs.substitutions("aucun") == []
    with pytest.raises(AssertionError):
        lecteurs.substitutions("inconnu")


def _ball(receiver="R", holder=None, z=0.0):
    return SimpleNamespace(receiver=receiver, holder=holder, last_pass_team="home", z=z, vz=0.0)


def _probe():
    """Nouvelle loi : vise 2 m trop loin, puis juste ; ancienne : 1 m trop loin aux deux pas. Contact en (40, 34)."""
    points = iter([Vec2(42.0, 34.0), Vec2(41.0, 34.0), Vec2(40.0, 34.0), Vec2(41.0, 34.0)])
    return releve.Probe((lambda *_: next(points), lambda *_: next(points)))


def _touch(probe, player, ball):
    hits = probe.contacts(lambda *_: [(0.5, 0.0, player)])
    hits(Vec2(39.0, 34.0), Vec2(41.0, 34.0), 0.1, [player], ball)
    probe.received(lambda *_: "passe")(ball, player, False)


def test_a_received_pass_is_measured_against_the_real_contact():
    probe, receiver, ball = _probe(), _player(), _ball()
    mate = _player("M", x=42.0 - defense.FOLLOW_M)  # à 15 m du premier point, puis à 13 m
    probe(0.1, [receiver, mate], ball, None)
    probe(0.2, [receiver, mate], ball, None)
    _touch(probe, receiver, ball)
    (row,) = probe.passes
    assert row["pas"] == 2 and not row["vol"] and probe.lost == 0
    assert row["nouvelle"] == {"erreur": 1.0, "depart": 2.0, "fin": 1.0, "avant": 0.0, "chemin": 2.0, "sauts": 1, "bascules": 0}
    assert row["ancienne"] == {"erreur": 1.0, "depart": 1.0, "fin": 1.0, "avant": 0.0, "chemin": 0.0, "sauts": 0, "bascules": 0}
    assert row["ecart_lois"] == 1.0
    total = releve.summary([row, row])["sol"]
    assert total["passes"] == 2 and total["nouvelle"]["depart"] == 4.0 and total["lois_differentes"] == 2


def test_a_mate_who_crosses_the_fifteen_metres_is_counted():
    probe, receiver, ball = _probe(), _player(), _ball()
    mate = _player("M", x=41.0 - defense.FOLLOW_M)  # hors des 15 m du premier point, dedans au second
    probe(0.1, [receiver, mate], ball, None)
    probe(0.2, [receiver, mate], ball, None)
    _touch(probe, receiver, ball)
    assert probe.passes[0]["nouvelle"]["bascules"] == 1 and probe.passes[0]["ancienne"]["bascules"] == 0


def test_a_pass_cut_or_abandoned_is_not_measured():
    receiver, rival = _player(), _player("A", team="away")
    cut = _probe()
    cut(0.1, [receiver, rival], _ball(), None)
    _touch(cut, rival, _ball())
    dead = _probe()
    dead(0.1, [receiver], _ball(), None)
    dead(0.2, [receiver], _ball(receiver=None), None)
    assert (cut.passes, cut.lost, dead.passes, dead.lost) == ([], 1, [], 1)


def test_naming_a_danger_in_flight_does_not_end_the_pass():
    probe, receiver, ball = _probe(), _player(), _ball()
    probe(0.1, [receiver], ball, None)
    received = probe.received(lambda *_: "passe")
    assert probe.origin(lambda b, p: received(b, p, False))(ball, receiver) == "passe"
    probe(0.2, [receiver], ball, None)
    _touch(probe, receiver, ball)
    assert probe.lost == 0 and probe.passes[0]["pas"] == 2


def test_the_last_half_second_is_read_apart():
    places = iter([Vec2(43.0, 34.0)] * 3 + [Vec2(41.0, 34.0)] * 5)
    probe, receiver, ball = releve.Probe((lambda *_: next(places), lambda *_: Vec2(40.0, 34.0))), _player(), _ball()
    for k in range(8):
        probe(0.1 * k, [receiver], ball, None)
    _touch(probe, receiver, ball)  # contact 0,05 s après le dernier pas : cinq pas à 0,45 s ou moins
    row = probe.passes[0]
    assert row["longue"] and row["nouvelle"]["avant"] == 3.0 and row["nouvelle"]["fin"] == 1.0
    assert releve.summary([row])["sol"]["longues"] == 1


def _matches(level):
    return {i: level + 0.02 * (i % 5) for i in range(100)}


def _shifted(base, by):
    return {i: v + by + 0.01 * (-1) ** i for i, v in base.items()}


@pytest.mark.parametrize("by, expected", [(-0.20, True), (-0.10, False), (0.20, False)])
def test_a_reader_is_named_from_five_points_down(by, expected):
    base = _matches(2.75)
    assert lire.named(lire.step(base, _shifted(base, by), 2.527)) is expected


def test_a_large_but_noisy_fall_names_nobody():
    assert not lire.named((-0.08, -0.17, 0.01)) and lire.named((-0.05, -0.07, -0.03))


def test_seeds_must_match():
    with pytest.raises(AssertionError):
        lire.step({1: 2.0, 2: 2.1}, {1: 2.0, 3: 2.1}, 2.5)


@pytest.mark.parametrize("fall, error, positive", [((-0.08, -0.1, -0.06), (0.1, 0.05, 0.15), True),
                                                   ((-0.08, -0.1, -0.06), (0.1, -0.05, 0.25), False),
                                                   ((-0.03, -0.05, -0.01), (0.1, 0.05, 0.15), False)])
def test_both_conditions_are_needed_for_a_fix(fall, error, positive):
    changes = {"reception": fall, "lecteurs": (-0.09, -0.1, -0.08), "defense": (0.0, -0.01, 0.01)}
    assert lire.outcome(changes, error).startswith("POSITIF") is positive


def test_error_per_pass_pools_the_two_kinds():
    match = {"genres": {"sol": {"passes": 3, "nouvelle": {"erreur": 6.0}}, "vol": {"passes": 1, "nouvelle": {"erreur": 4.0}}}}
    assert lire.per_pass(match, "nouvelle", "erreur") == 2.5 and lire.per_pass(match, "nouvelle", "erreur", ("vol",)) == 4.0
