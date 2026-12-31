"""Gardien et défenseurs centraux balle au pied (lot v2-realisme/L94, validé par le propriétaire le 08/12/2026) : le
gardien ne tente ni contournement ni crochet hors de sa surface. Retirées au `L140a` (règle « Aucune rustine » du
propriétaire, 14/12/2026) : la perte de la conduite du gardien hors de sa surface comptée devant son but vide (R5) et
l'exception du dernier défenseur, qui jugeait ses conduites en conservation ; tout porteur compte sa perte là où il est
et pèse ses conduites avec la transition de son équipe."""

from __future__ import annotations

import pytest

from tests.scenes import Scene, player, run
from v2engine.cerveau import keeper_reception_target
from v2engine.danger import danger, loss_cost
from v2engine.decision import (CONTRE_ATTAQUE, choose_action, dribble_options, hook_options, keep_ball_probability,
                               option_value, own_box, take_on_options)
from v2engine.flux import seed_streams
from v2engine.geometry import Vec2
from v2engine.possession import pressure

GOAL = Vec2(105.0, 34.0)


def test_own_box() -> None:
    keeper, away = player("G", "home", 10.0, 34.0, "GK"), player("G2", "away", 95.0, 34.0, "GK")
    assert own_box(keeper, Vec2(16.0, 34.0)) and not own_box(away, Vec2(16.0, 34.0))
    assert not own_box(keeper, Vec2(20.0, 34.0)) and own_box(away, Vec2(90.0, 34.0))


@pytest.mark.parametrize("poste", ["GK", "DC"])
def test_carry_out_of_his_box_loses_where_he_is_whatever_his_post(poste: str) -> None:
    """`L140a` (R5 retirée) : la conduite du gardien qui sort de sa surface compte sa perte là où il est, comme pour
    tout porteur ; plus de perte comptée devant son but vide."""
    holder = player("G", "home", 14.0, 34.0, poste, Dribbling=35)
    rival = player("X", "away", 60.0, 34.0, "BU")
    gene = pressure(holder, [rival])
    forward = dribble_options(holder, [rival], gene, None, 1.0)[2]  # direction 0° : il sort de sa surface
    assert not own_box(holder, forward.point)
    keep = keep_ball_probability(holder, gene)
    reached = danger(forward.point, "home")
    assert forward.value == pytest.approx(option_value(holder, None, keep, reached, holder.position))
    assert forward.value > option_value(holder, None, keep, reached, Vec2(0.0, 34.0))
    assert loss_cost(Vec2(0.0, 34.0), "home") > loss_cost(holder.position, "home")


@pytest.mark.parametrize("gesture", [take_on_options, hook_options])
def test_keeper_no_duel_gesture_out_of_his_box(gesture) -> None:
    rival = player("X", "away", 31.5, 34.0, "BU")
    outside = player("G", "home", 30.0, 34.0, "GK", Dribbling=60)
    assert gesture(outside, [rival], pressure(outside, [rival]), None) == []
    centre = player("D", "home", 30.0, 34.0, "DC", Dribbling=60)
    assert gesture(centre, [rival], pressure(centre, [rival]), None) != []  # un central peut encore
    inside_rival = player("X", "away", 11.5, 34.0, "BU")
    inside = player("G", "home", 10.0, 34.0, "GK", Dribbling=60)  # adversaire déjà sur lui dans sa surface
    assert gesture(inside, [inside_rival], pressure(inside, [inside_rival]), None) != []


def test_keeper_free_plays_his_centre_back_rather_than_carrying_out() -> None:
    """Scène du ticket : gardien avec ballon, central libre à 12 m, aucun adversaire à 20 m : il joue le central le
    plus souvent. Depuis le `L140a` (R5 retirée), il sort de nouveau balle au pied hors de sa surface au niveau d'avant
    le `L94` (6 %) : défaut d'origine accepté par le propriétaire (14/12/2026, « c'est le moteur final qui m'importe »),
    à corriger à la cause (prudence du porteur selon le coût de la perte) ; ce test garde qu'il ne dépasse pas ce
    niveau, à resserrer par ce ticket."""
    keeper = player("G", "home", 14.0, 34.0, "GK", Dribbling=35, Decisions=60, Passing=55)
    players = [keeper, player("D1", "home", 18.0, 22.5, "DC"), player("D2", "home", 18.0, 45.5, "DC"),
               player("M", "home", 34.0, 34.0, "MDC"),
               player("X1", "away", 39.0, 30.0, "BU"), player("X2", "away", 41.0, 40.0, "SA")]
    out_of_box = passes = 0
    for seed in range(400):
        seed_streams(seed)
        action = choose_action(keeper, players, GOAL, None)
        out_of_box += action.kind == "dribble" and not own_box(keeper, action.point)
        passes += action.kind == "pass"
    # avant le L94 : 6 % ; avec R5 (L94 à L140a) : 0,25 % ; 9,5 % au format-court/03b, accepté provisoirement par le propriétaire
    # (31/12/2026, « Oui, provisoirement ») : le format-court/03h doit le ramener sous 7 %
    assert out_of_box / 400 <= 0.10
    assert passes / 400 >= 0.8


def _count(holder, players, n: int = 400) -> dict[str, int]:
    counts: dict[str, int] = {}
    for seed in range(n):
        seed_streams(seed)
        kind = choose_action(holder, players, GOAL, None).kind
        counts[kind] = counts.get(kind, 0) + 1
    return counts


@pytest.mark.parametrize("mode", [None, CONTRE_ATTAQUE])
def test_last_centre_back_decides_like_any_holder(mode) -> None:
    """`L140a` (exception du dernier défenseur retirée) : le central, dernier joueur de champ dans sa moitié, décide
    comme un milieu défensif à la même place et aux mêmes notes, dans la transition de son équipe."""
    def scene(poste: str):
        last = player("D", "home", 20.0, 34.0, poste, Dribbling=55, Decisions=60, Passing=60)
        return last, [last, player("G", "home", 4.0, 34.0, "GK"), player("D2", "home", 24.0, 22.0, "LB"),
                      player("M", "home", 40.0, 34.0, "MC"), player("X1", "away", 30.0, 30.0, "BU"),
                      player("X2", "away", 45.0, 40.0, "SA")]
    def actions(poste: str) -> list:
        holder, players = scene(poste)
        out = []
        for seed in range(100):
            seed_streams(seed)
            action = choose_action(holder, players, GOAL, None, mode)
            out.append((action.kind, action.point, action.target.name if action.target else None))
        return out
    assert actions("DC") == actions("MDC")


def test_pressed_centre_back_without_short_solution_does_not_dribble() -> None:
    """Scène du ticket : central pressé, sans solution courte sûre : jamais un contournement dans son tiers. Depuis le
    `L140a` (exception du dernier défenseur retirée), il conduit de nouveau au niveau d'avant le `L94` (31 %, contre
    18 % avec l'exception) : défaut d'origine accepté par le propriétaire (14/12/2026), à corriger à la cause ; ce test
    garde qu'il ne dépasse pas ce niveau."""
    centre = player("D", "home", 22.0, 34.0, "DC", Dribbling=55, Decisions=60, Composure=60, Flair=40, Passing=60)
    players = [centre, player("G", "home", 4.0, 34.0, "GK"), player("D2", "home", 24.0, 22.0, "DC"),
               player("M", "home", 40.0, 34.0, "MC"), player("W", "home", 55.0, 60.0, "AD"),
               player("X1", "away", 23.8, 34.0, "BU"), player("X2", "away", 26.0, 23.0, "SA"),
               player("X3", "away", 41.0, 36.0, "MC"), player("X4", "away", 55.0, 58.0, "LB")]
    counts = _count(centre, players)
    assert counts.get("take_on", 0) == 0 and counts.get("hook", 0) == 0
    assert counts.get("dribble", 0) / 400 <= 0.33  # avant le L94 : 31 % ; avec l'exception : 18 %


def test_ball_playing_centre_back_can_still_carry_into_space() -> None:
    """Scène du ticket : central à Dribbling, Composure et Flair élevés, espace libre devant lui : il peut encore
    conduire (profil visible), plus qu'un central aux notes faibles."""
    def scene(note: int):
        centre = player("D", "home", 30.0, 34.0, "DC", Dribbling=note, Composure=note, Flair=note, Decisions=70,
                        Passing=60)
        return centre, [centre, player("G", "home", 4.0, 34.0, "GK"), player("D2", "home", 32.0, 20.0, "DC"),
                        player("M", "home", 45.0, 34.0, "MC"), player("X1", "away", 70.0, 30.0, "BU"),
                        player("X2", "away", 70.0, 40.0, "SA"), player("X3", "away", 47.0, 38.0, "MC")]
    strong, weak = _count(*scene(85)), _count(*scene(40))
    assert strong.get("dribble", 0) / 400 >= 0.25
    assert strong.get("dribble", 0) > weak.get("dribble", 0)


def test_keeper_reception_target_stops_at_his_box_edge() -> None:
    assert keeper_reception_target(player("G", "home", 10.0, 30.0, "GK")) == Vec2(16.5, 30.0)
    assert keeper_reception_target(player("G", "away", 98.0, 40.0, "GK")) == Vec2(88.5, 40.0)
    outside = player("G", "home", 25.0, 34.0, "GK")
    assert keeper_reception_target(outside) == outside.position  # déjà hors de sa surface : il n'avance plus


def test_keeper_does_not_walk_out_of_his_box_while_receiving() -> None:
    """Scène : gardien qui vient de prendre le ballon au pied dans sa surface, personne autour : pendant ses 3,5 s de
    réception, il avance au pas mais reste dans sa surface (avant le L94 : une dizaine de mètres au-delà)."""
    keeper = player("G", "home", 12.0, 34.0, "GK")
    players = [keeper, player("D", "home", 20.0, 20.0, "DC"), player("X", "away", 60.0, 34.0, "BU")]
    scene = Scene.full(players, holder="G")
    scene.ball.receiving, scene.ball.next_decision_s = True, 3.5
    run(scene, 3.4)
    g = next(p for p in scene.players if p.name == "G")
    assert scene.ball.holder == "G"
    assert g.position.x <= 16.5 + 0.5
