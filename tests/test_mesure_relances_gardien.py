"""Relevé des relances longues du gardien (ticket v2-collectif/15e2a) : zones, rattachement à la décision, origine du
ballon, premier joueur au contact, cause d'une perte, et moteur inchangé par le relevé."""

from __future__ import annotations

from types import SimpleNamespace

from scripts.mesure_relances_gardien import (ADVERSAIRE, CIBLE, COEQUIPIER, PERSONNE, aggregate, first_contact,
                                             keeper_ball_origin, landing_zone, linked, loss_cause, play)
from scripts.v2_indicators import long_ball_kept, long_ball_settler
from v2engine.match import RELANCE_LONGUE
from v2engine.trace import ARRET, DUEL_EPAULE, PASSE, PERTE, TraceEvent


def _event(i: int, kind: str, team: str | None, who: str | None, cause: int | None, detail: str | None = None,
           other: str | None = None) -> TraceEvent:
    return TraceEvent(i, i / 60.0, kind, team, who, cause, detail, other)


def test_landing_zones_by_side() -> None:
    assert landing_zone("home", 40.0) == "sa moitié"
    assert landing_zone("away", 65.0) == "sa moitié"  # l'extérieur défend x = 105
    assert landing_zone("home", 60.0) == "moitié adverse, avant 35 m du but"
    assert landing_zone("home", 75.0) == "à 35 m du but adverse ou moins"


def test_a_pass_is_linked_to_the_latest_decision_towards_the_same_target() -> None:
    table = {("G", 10.0): {"cible": "BU"}, ("G", 11.5): {"cible": "BU"}, ("G", 12.0): {"cible": "LB"},
             ("DC", 12.4): {"cible": "BU"}}
    assert linked(table, "G", 12.5, "BU") is table[("G", 11.5)]  # la rotation retarde le départ de la passe
    assert linked(table, "G", 12.5) is table[("G", 12.0)]
    assert linked(table, "G", 16.0, "BU") is None  # plus de 3 s avant


def test_keeper_ball_origin_skips_non_ball_events() -> None:
    events = [_event(0, ARRET, "home", "G", None, "capté"), _event(1, DUEL_EPAULE, "away", "A", 0),
              _event(2, PASSE, "home", "G", 1, RELANCE_LONGUE, "BU")]
    assert keeper_ball_origin(events, events[2]) == "arrêt (capté)"
    back = [_event(0, PASSE, "home", "DC", None), _event(1, PASSE, "home", "G", 0, RELANCE_LONGUE, "BU")]
    assert keeper_ball_origin(back, back[1]) == "passe d'un coéquipier"


def test_settler_agrees_with_the_15e1_indicator() -> None:
    kick = _event(0, PASSE, "home", "G", None, RELANCE_LONGUE, "BU")
    events = [kick, _event(1, PERTE, "home", "G", 0, "passe interceptée", "DC")]
    kept, settler = long_ball_settler(events, kick)
    assert kept is False and settler is events[1] and long_ball_kept(events, kick) is False


def test_first_contact_is_the_earliest_touch_before_possession_is_settled() -> None:
    kick = _event(0, PASSE, "home", "G", None, RELANCE_LONGUE, "BU")
    tick = SimpleNamespace(players=[SimpleNamespace(name=n, team=t) for n, t in
                                    (("G", "home"), ("BU", "home"), ("DC", "away"))])
    trace = SimpleNamespace(ticks=[tick], receptions=[SimpleNamespace(minute=3 / 60.0, player="BU", team="home")],
                            headers=[], events=[kick, _event(2, PERTE, "home", "G", 0, "passe interceptée", "DC")],
                            aerial_duels=[SimpleNamespace(minute=2.5 / 60.0, winner="DC", team="away")])
    assert first_contact(trace, kick, 3.0) == ("DC", "away")  # le duel (2,5 s) avant la réception (3 s)
    assert first_contact(trace, kick, 1.0) == (None, None)


def test_loss_causes() -> None:
    base = {"premier au contact": ADVERSAIRE, "duel aérien": False, "duel gagné": False, "écart au point visé": 8.0,
            "retombée": "sa moitié"}
    assert loss_cause(dict(base, **{"retombée": None, "écart au point visé": None})).startswith("contré au départ")
    assert loss_cause(dict(base, **{"premier au contact": PERSONNE})).startswith("personne")
    assert loss_cause(dict(base, **{"duel aérien": True})) == "duel aérien perdu"
    assert loss_cause(base) == "adversaire seul au contact, retombée imprécise"
    assert loss_cause(dict(base, **{"écart au point visé": 3.0})) == "adversaire seul au contact, retombée précise"
    assert loss_cause(dict(base, **{"premier au contact": CIBLE})) == "son équipe au contact, puis perdu"
    assert loss_cause(dict(base, **{"premier au contact": COEQUIPIER})) == "son équipe au contact, puis perdu"


def test_probe_leaves_the_match_unchanged() -> None:
    """Mêmes empreintes avec et sans relevé : les branchements ne tirent rien et ne changent rien (8 min de jeu)."""
    probed = play(0, duration_minutes=8.0, probe=True)
    plain = play(0, duration_minutes=8.0, probe=False)
    assert probed["empreinte"] == plain["empreinte"]
    summary = aggregate([probed])
    assert summary["matchs"] == 1 and "gardien en jeu" in summary
