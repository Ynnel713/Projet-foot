"""Positioning en défense (ticket v2-attributs-contextes/04b, lot L15) : deux contextes du registre, Positioning 0,6 et
Anticipation 0,4. Couverture de la profondeur lue (le couvreur du 10c ne recule que s'il lit la menace : 11 -> 40 %,
62 -> 65 %, 99 -> 90 %) et placement sur une ligne de passe (un défenseur sans rôle, près de la ligne porteur-receveur,
va s'y placer : 11 -> 15 %, 62 -> 40 %, 99 -> 65 %). Effets probabilistes, jamais binaires."""

from __future__ import annotations

import random

import pytest

import v2engine.flux as flux
from v2engine.ball_state import BallState
from v2engine.bloc import (ARRIVAL_M, LANE_FROM_PLACE_M, LANE_REACH_M, Bloc, depth_read_probability, holds_place, lane_point,
                          lane_read_probability, return_share)
from v2engine.contextes import COUVERTURE_DE_LA_PROFONDEUR, LIGNE_DE_PASSE
from v2engine.geometry import Vec2
from v2engine.situation import DEFENSE_PLACEE, POSSESSION_INSTALLEE, TRANSITION_DEFENSIVE
from tests.scenes import player


def _rated(name: str, note: int, x: float, y: float, poste: str = "DC", team: str = "home"):
    return player(name, team, x, y, poste, Positioning=note, Anticipation=note)


def test_both_contexts_share_positioning_and_anticipation() -> None:
    for contexte in (COUVERTURE_DE_LA_PROFONDEUR, LIGNE_DE_PASSE):
        assert contexte.poids == (("Positioning", 0.6), ("Anticipation", 0.4))
        assert contexte.temps == "perception"


@pytest.mark.parametrize("note, depth, lane", [(11, 0.40, 0.15), (62, 0.65, 0.40), (99, 0.90, 0.65)])
def test_read_curves_hit_their_reference_points(note: int, depth: float, lane: float) -> None:
    me = _rated("D", note, 20.0, 34.0)
    assert depth_read_probability(me) == pytest.approx(depth, abs=1e-9)
    assert lane_read_probability(me) == pytest.approx(lane, abs=1e-9)


def test_read_curves_grow_with_each_attribute() -> None:
    low = player("D", Positioning=40, Anticipation=40)
    for better in (player("D", Positioning=80, Anticipation=40), player("D", Positioning=40, Anticipation=80)):
        assert depth_read_probability(better) > depth_read_probability(low)
        assert lane_read_probability(better) > lane_read_probability(low)


# --- couverture de la profondeur lue ---------------------------------------------------------------------------------

def _depth_scene(note: int) -> tuple[Bloc, list]:
    """Scène du 10c (`test_v2engine_profondeur`) : quatre défenseurs à x = 18, porteur adverse libre à droite (y = 60),
    avant-centre loin ; le défenseur gauche D0 est le couvreur désigné."""
    team = ([player("GK", "home", 5, 34, "GK")]
            + [_rated(f"D{i}", note, 18, y) for i, y in enumerate((16, 28, 40, 52))]
            + [player(f"M{i}", "home", 32, y) for i, y in enumerate((16, 28, 40, 52))])
    players = [*team, player("H", "away", 52.5, 60.0), player("S", "away", 100.0, 34.0, "BU")]
    return Bloc.from_players(players), players


def _depth_share(note: int, draws: int = 400) -> float:
    flux.PLACEMENT.seed(20261207)
    covered = 0
    for _ in range(draws):
        bloc, players = _depth_scene(note)
        bloc.update(players, BallState(position=Vec2(52.5, 60.0), velocity=Vec2(0.0, 0.0), holder="H"))
        covered += bloc.depth_cover.get("home") == "D0"
    return covered / draws


def test_depth_cover_read_grows_with_the_context_and_is_never_certain() -> None:
    low, high = _depth_share(11), _depth_share(99)
    assert 0.30 < low < 0.50 and 0.82 < high < 0.97  # 40 % et 90 % attendus, 400 tirages
    assert high - low >= 0.30


def test_depth_cover_read_is_drawn_once_per_cover_and_holder() -> None:
    flux.PLACEMENT.seed(1)
    bloc, players = _depth_scene(55)
    ball = BallState(position=Vec2(52.5, 60.0), velocity=Vec2(0.0, 0.0), holder="H")
    bloc.update(players, ball)
    first = (dict(bloc.depth_reads), dict(bloc.depth_cover))
    for _ in range(20):
        bloc.update(players, ball)
        assert (bloc.depth_reads, bloc.depth_cover) == first
    ball.position = Vec2(52.5, 8.0)  # ballon de l'autre côté : D3 couvre, un tirage pour lui
    bloc.update(players, ball)
    ball.position = Vec2(52.5, 60.0)  # retour : D0 garde son tirage (réserve C1 de la relecture)
    bloc.update(players, ball)
    assert bloc.depth_reads[("home", "D0", "H")] == first[0][("home", "D0", "H")]
    assert set(bloc.depth_reads) == {("home", "D0", "H"), ("home", "D3", "H")}


# --- placement sur une ligne de passe --------------------------------------------------------------------------------

def test_lane_point_needs_a_reachable_lane_between_holder_and_receiver() -> None:
    holder, receiver = Vec2(50.0, 34.0), player("R", "away", 30.0, 34.0)  # passe de 20 m vers x décroissant
    found = lane_point(Vec2(40.0, 36.0), holder, [receiver])
    assert found is not None and found[0] == "R" and found[1].distance_to(Vec2(40.0, 34.0)) < 1e-9
    on = lane_point(Vec2(40.0, 34.0 + ARRIVAL_M / 2.0), holder, [receiver])  # déjà sur la ligne : il la tient
    assert on is not None and on[1].distance_to(Vec2(40.0, 34.0)) < 1e-9
    assert lane_point(Vec2(40.0, 34.0 + LANE_REACH_M + 0.5), holder, [receiver]) is None  # trop loin
    assert lane_point(Vec2(48.0, 36.0), holder, [receiver]) is None  # collé au porteur (10 % de la ligne)
    far = player("F", "away", 10.0, 34.0)  # 40 m : hors de portée de passe courte
    assert lane_point(Vec2(30.0, 36.0), holder, [far]) is None


def _lane_scene(note: int) -> tuple[Bloc, list, BallState]:
    """Porteur adverse en (50, 34), receveur en (30, 34) ; le milieu M, sans rôle, à 2 m de la ligne en (40, 36)."""
    players = [player("GK", "home", 5, 34, "GK"), _rated("M", note, 40.0, 36.0, "MC"),
               player("D", "home", 18, 34, "DC"),
               player("H", "away", 50.0, 34.0), player("R", "away", 30.0, 34.0)]
    ball = BallState(position=Vec2(50.0, 34.0), velocity=Vec2(0.0, 0.0), holder="H")
    return Bloc.from_players(players), players, ball


def _lane_share(note: int, draws: int = 400) -> float:
    flux.PLACEMENT.seed(20261208)
    closed = 0
    for _ in range(draws):
        bloc, players, ball = _lane_scene(note)
        bloc.update(players, ball)
        closed += "M" in bloc.lanes
    return closed / draws


def test_lane_read_grows_with_the_context_and_is_never_certain() -> None:
    low, high = _lane_share(11), _lane_share(99)
    assert 0.08 < low < 0.23 and 0.57 < high < 0.73  # 15 % et 65 % attendus, 400 tirages
    assert high - low >= 0.35


def test_a_read_lane_is_closed_without_ball_only() -> None:
    random.seed(0)
    flux.PLACEMENT.seed(3)
    for _ in range(50):  # jusqu'à une lecture
        bloc, players, ball = _lane_scene(99)
        bloc.update(players, ball)
        if "M" in bloc.lanes:
            break
    me = next(p for p in players if p.name == "M")
    bloc.target = lambda *args: Vec2(40.0, 37.0)  # sa place du bloc, près de la ligne (la petite scène la met loin)
    assert bloc.lanes["M"].distance_to(Vec2(40.0, 34.0)) < 1e-9
    assert bloc.replacement(me, ball.position, DEFENSE_PLACEE, 0.0) == bloc.lanes["M"]
    assert bloc.replacement(me, ball.position, POSSESSION_INSTALLEE, 0.0) != bloc.lanes["M"]
    assert bloc.replacement(me, ball.position, TRANSITION_DEFENSIVE, 0.0) != bloc.lanes["M"]  # il revient d'abord
    me.position = Vec2(40.0, 34.5)  # arrivé sur la ligne : il la tient (L119 : il la vise toujours, allure selon l'écart)
    assert bloc.replacement(me, ball.position, DEFENSE_PLACEE, 0.0) == bloc.lanes["M"]
    assert holds_place(me, bloc.lanes["M"]) and return_share(me, bloc.lanes["M"]) <= 0.5  # à 0,5 m (L128 : sur 1 m)


def test_lane_reads_are_kept_for_a_holder_and_forgotten_when_it_changes() -> None:
    flux.PLACEMENT.seed(5)
    bloc, players, ball = _lane_scene(55)
    bloc.update(players, ball)
    reads = dict(bloc.lane_reads)
    assert reads and all(key[1] == "H" for key in reads)
    for _ in range(10):
        bloc.update(players, ball)
        assert bloc.lane_reads == reads
    ball.holder = "R"
    ball.position = Vec2(30.0, 34.0)
    bloc.update(players, ball)
    assert all(key[1] == "R" for key in bloc.lane_reads)


def test_no_lane_when_the_ball_is_loose_or_with_the_keeper() -> None:
    bloc, players, ball = _lane_scene(99)
    ball.holder = None
    bloc.update(players, ball)
    assert bloc.lanes == {} and bloc.lane_reads == {}


def test_a_lane_far_from_his_place_in_the_block_is_ignored() -> None:
    flux.PLACEMENT.seed(3)
    for _ in range(50):
        bloc, players, ball = _lane_scene(99)
        bloc.update(players, ball)
        if "M" in bloc.lanes:
            break
    me = next(p for p in players if p.name == "M")
    place = bloc.target(me, ball.position, DEFENSE_PLACEE, 0.0)
    assert bloc.lanes["M"].distance_to(place) > LANE_FROM_PLACE_M  # sa place du bloc est loin de cette ligne
    assert bloc.replacement(me, ball.position, DEFENSE_PLACEE, 0.0) != bloc.lanes["M"]
