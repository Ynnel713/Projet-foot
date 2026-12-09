"""Diagnostic des buts en transition (ticket v2-realisme/L110) : définition du but en transition reprise du banc,
découpe d'un but, agrégation sur des lignes construites, moteur inchangé avec la sonde."""

from __future__ import annotations

from types import SimpleNamespace

from scripts import mesure_recuperations, sonde_transitions
from scripts.sonde_transitions import (FAMILIES, KEEPER, LIVE, RESTART, Probe, _band, _goal_side, analyse,
                                       headline)
from v2engine import match
from v2engine.geometry import Vec2


def _player(name: str, team: str, poste: str, x: float, y: float = 34.0):
    return SimpleNamespace(name=name, team=team, poste=poste, position=Vec2(x, y), velocity=Vec2(1.0, 0.0),
                           home_target=Vec2(x, y), condition=SimpleNamespace(energy=0.9))


def _ball(holder, x: float, restart=None):
    return SimpleNamespace(holder=holder, position=Vec2(x, 34.0), restart=restart, set_piece=None)


def test_goal_side_depends_on_the_defended_goal() -> None:
    assert _goal_side("home", 10.0, 50.0) and not _goal_side("home", 60.0, 50.0)  # `home` défend x = 0
    assert _goal_side("away", 60.0, 50.0) and not _goal_side("away", 10.0, 50.0)


def _players():
    # `home` défend x = 0 ; deux défenseurs de `home` derrière le ballon (x < 30), un devant
    return [_player("h_gk", "home", "GK", 2.0), _player("h1", "home", "DC", 20.0), _player("h2", "home", "DC", 25.0),
            _player("h3", "home", "MC", 50.0), _player("a1", "away", "BU", 35.0), _player("a_gk", "away", "GK", 103.0)]


def test_transition_goal_follows_the_bench_definition() -> None:
    probe, players = Probe(), _players()
    probe(0.0, players, _ball("h3", 50.0), None)
    probe(1.0, players, _ball("a1", 30.0), None)  # `away` récupère à 30 m du but de `home`, dans le jeu
    rec = probe.recoveries[-1]
    assert (rec["équipe"], rec["perd"], rec["genre"], rec["poste du perdant"]) == ("away", "home", LIVE, "MC")
    assert rec["profondeur"] == 35.0 and rec["derrière"] == 2  # profondeur lue à la place du porteur (x = 35)
    probe(6.0, players, _ball(None, 30.0), "away")  # but 5 s après : en transition
    assert probe.goals[-1]["transition"] and rec["but"] == 1
    assert rec["derrière + 5 s"] == 2 and rec["derrière + 10 s"] is None  # relevé à + 10 s après le but : sans objet
    probe(10.0, players, _ball("h1", 52.5), None)  # engagement : la possession a été close au but, pas de récupération
    assert len(probe.recoveries) == 1
    probe(12.0, players, _ball("a1", 40.0, restart=SimpleNamespace(kind="touche")), None)  # touche pour `away`
    assert probe.recoveries[-1]["genre"] == RESTART and probe.recoveries[-1]["remise"] == "touche"
    probe(30.0, players, _ball(None, 0.0), "away")  # but 18 s après la récupération : pas en transition
    assert not probe.goals[-1]["transition"]


def test_keeper_recovery_and_passes() -> None:
    probe, players = Probe(), _players()
    probe(0.0, players, _ball("a1", 35.0), None)
    probe(1.0, players, _ball("h_gk", 2.0), None)
    assert probe.recoveries[-1]["genre"] == KEEPER
    probe(2.0, players, _ball("h1", 20.0), None)
    probe(3.0, players, _ball("h3", 50.0), None)
    assert probe.passes == 2 and len(set(probe.carriers)) == 3


def test_families_by_recovery_depth() -> None:
    assert [_band(d, FAMILIES) for d in (5.0, 25.0, 70.0)] == [lab for _, _, lab in FAMILIES]


def _match(m: int) -> dict:
    # récupérations : [genre, mode, profondeur, derrière, + 5 s, + 10 s, tir, but, poste du perdant]
    recs = [[LIVE, "passe interceptée", 10.0, 1, 2, 3, 1, 1, "GK"], [LIVE, "tacle", 50.0, 6, 5, 6, 1, 0, "MC"],
            [RESTART, "touche", 70.0, 7, None, None, 0, 0, "LB"], [LIVE, "conduite", 30.0, 4, 3, None, 0, 0, "DC"]]
    goals = [{"t": 100.0, "équipe": "home", "transition": True, "profondeur": 10.0, "poste du perdant": "GK",
              "passes": 0, "porteurs": 1, "genre": LIVE, "mode": "passe interceptée", "rôle du perdant": "gardien",
              "derrière": 1, "derrière au tir": 0, "attaquants près du but": 1, "défenseurs près du but": 3,
              "défenseurs": []},
             {"t": 900.0, "équipe": "away", "transition": False}]
    return {"match": m, "buts": goals, "récupérations": recs}


def test_headline_on_built_rows() -> None:
    out = {k: v[0] for k, v in headline([_match(m) for m in range(4)]).items()}
    assert out["buts par match"] == 2.0 and out["buts en transition par match"] == 1.0
    assert out["part des buts en transition"] == 0.5
    assert out[f"buts en transition par match : {FAMILIES[0][2]}"] == 1.0
    assert out["buts en transition par match : perte du gardien"] == 1.0
    assert out["part des récupérations suivies d'un tir en 15 s"] == 0.5
    assert out["conversion des tirs en transition"] == 0.5
    assert out["derrière le ballon à + 5 s (dans le jeu)"] == (2 + 5 + 3) / 3
    assert out["derrière le ballon à + 10 s (dans le jeu)"] == (3 + 6) / 2
    assert analyse([_match(m) for m in range(2)])["par poste du joueur qui perd le ballon"]["GK"].startswith(
        "1.0 récup./match, tir 100.0%, but 100.00%")


def test_engine_unchanged_with_the_probe() -> None:
    real = match.think
    probed = sonde_transitions.play(0, 8.0)
    assert match.think is real  # enveloppe retirée après le match
    plain = mesure_recuperations.play(0, 8.0, probe=False)
    assert probed["empreinte"] == plain["empreinte"]
    assert probed["récupérations"]
