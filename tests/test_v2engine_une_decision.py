"""Une seule décision par ballon (ticket v2-realisme/11g) : sur un ballon libre, un seul chasseur par équipe (le plus
proche), les autres se replacent ; le joueur sorti du bloc couvre derrière le presseur affecté (voir
`test_v2engine_defense.py`)."""

from __future__ import annotations

import pytest

from v2engine import cerveau
from v2engine.ball_state import BallState
from v2engine.geometry import Vec2
from tests.scenes import player


def _loose(ball_at: Vec2):
    return BallState(position=ball_at, velocity=Vec2(0.0, 0.0), holder=None)


def test_only_the_nearest_teammate_chases_a_loose_ball() -> None:
    ball = _loose(Vec2(50.0, 34.0))
    near, mid, far = player("N", "home", 52.0, 34.0), player("M", "home", 55.0, 36.0), player("F", "home", 60.0, 30.0)
    rival = player("R", "away", 47.0, 34.0)  # l'adversaire le plus proche de son équipe y va aussi
    players = [near, mid, far, rival]
    roles = {p.name: cerveau.think(p, ball, players, 1.0, None).role for p in players}
    assert roles == {"N": cerveau.BALLON_LIBRE, "M": cerveau.REPLACEMENT, "F": cerveau.REPLACEMENT,
                     "R": cerveau.BALLON_LIBRE}


def test_the_chaser_changes_when_another_teammate_becomes_nearest() -> None:
    ball = _loose(Vec2(50.0, 34.0))
    a, b = player("A", "home", 53.0, 34.0), player("B", "home", 51.0, 34.0)
    players = [a, b]
    assert cerveau.think(a, ball, players, 1.0, None).role == cerveau.REPLACEMENT
    assert cerveau.think(b, ball, players, 1.0, None).role == cerveau.BALLON_LIBRE


def test_keeper_who_does_not_come_out_does_not_take_the_loose_ball_from_the_defender() -> None:
    """Rejet A1 de l'expert : gardien à 3 m qui ne sort pas (l'attaquant, à 2 m, arrive avant lui), défenseur à 4 m :
    le défenseur reste le chasseur désigné de son équipe (avant la correction, personne n'y allait)."""
    from tests.scenes import Scene

    ball_at = Vec2(10.0, 34.0)
    keeper = player("G", "home", 7.0, 34.0, "GK")
    defender = player("D", "home", 10.0, 30.0, "DC")
    attacker = player("A", "away", 12.0, 34.0, "BU")
    scene = Scene.full([keeper, defender, attacker], ball_at=ball_at)
    intentions = {p.name: cerveau.think(p, scene.ball, scene.players, 1.0, None, None, scene.bloc, scene.defense,
                                        scene.transition) for p in scene.players}
    assert intentions["G"].action != "aller au ballon"  # il ne sort pas
    assert intentions["D"].role == cerveau.BALLON_LIBRE
    assert intentions["A"].role == cerveau.BALLON_LIBRE


def test_keeper_coming_out_leaves_a_single_field_chaser() -> None:
    """Gardien qui sort (attaquant loin, défenseurs plus loin du ballon que lui : `v2-realisme/L101`, il laisse le ballon au
    partenaire qui y est avant lui) : il va au ballon ; un seul joueur de champ de son équipe est désigné."""
    from tests.scenes import Scene

    keeper = player("G", "home", 4.0, 34.0, "GK")
    d1, d2 = player("D1", "home", 24.0, 30.0, "DC"), player("D2", "home", 26.0, 38.0, "DC")
    scene = Scene.full([keeper, d1, d2, player("A", "away", 40.0, 34.0, "BU")], ball_at=Vec2(12.0, 34.0))
    intentions = {p.name: cerveau.think(p, scene.ball, scene.players, 1.0, None, None, scene.bloc, scene.defense,
                                        scene.transition) for p in scene.players}
    assert intentions["G"].action == "aller au ballon"
    assert [n for n in ("D1", "D2") if intentions[n].role == cerveau.BALLON_LIBRE] == ["D1"]


# --- chasseur désigné stable (ticket v2-realisme/11l, lot L22) ---

def test_chaser_is_the_first_to_arrive_not_the_nearest() -> None:
    """Le plus rapide, un peu plus loin, arrive avant : c'est lui le chasseur (temps d'arrivée, pas distance)."""
    from v2engine.defense import arrival_time_s

    ball = _loose(Vec2(50.0, 34.0))
    slow = player("L", "home", 53.0, 34.0, pace=20, acceleration=20)
    fast = player("V", "home", 54.0, 34.0, pace=95, acceleration=95)
    assert arrival_time_s(fast, ball.position) < arrival_time_s(slow, ball.position)
    assert cerveau.designate_chasers(ball, [slow, fast]) == {"home": "V"}
    assert cerveau.nearest_field_player(fast, ball, [slow, fast])  # hors du match (sans désignation) : même choix


def test_incumbent_chaser_is_kept_within_the_margin_and_replaced_beyond() -> None:
    # ticket v2-realisme/L117 : marge = délai de réaction (Anticipation) de celui qui déloge le chasseur en place
    from v2engine.anticipation import reaction_delay_s
    from v2engine.defense import arrival_time_s

    ball = _loose(Vec2(50.0, 34.0))
    ball.chasers = {"home": "A"}
    a = player("A", "home", 60.0, 34.0)
    near = player("B", "home", 59.5, 34.0)  # un peu plus près : moins d'avance que son délai de réaction (L117)
    assert 0.0 < arrival_time_s(a, ball.position) - arrival_time_s(near, ball.position) < reaction_delay_s(near)
    assert cerveau.designate_chasers(ball, [a, near]) == {"home": "A"}
    ball.chasers = {"home": "A"}
    assert cerveau.nearest_field_player(a, ball, [a, near]) and not cerveau.nearest_field_player(near, ball, [a, near])
    clear = player("B", "home", 51.0, 34.0)  # avant lui de plus que son délai de réaction : il prend la place
    assert arrival_time_s(a, ball.position) - arrival_time_s(clear, ball.position) > reaction_delay_s(clear)
    assert cerveau.designate_chasers(ball, [a, clear]) == {"home": "B"}


@pytest.mark.parametrize(("anticipation", "takes"), [(99, True), (11, False)])
def test_who_takes_over_the_chase_pays_his_own_reaction_delay(anticipation: int, takes: bool) -> None:
    """Ticket v2-realisme/L117 : même règle pour le chasseur du ballon libre ; B arrive environ 0,7 s avant A."""
    from v2engine.anticipation import reaction_delay_s
    from v2engine.defense import arrival_time_s

    ball = _loose(Vec2(50.0, 34.0))
    ball.chasers = {"home": "A"}
    a = player("A", "home", 60.0, 34.0)
    b = player("B", "home", 53.9, 34.0)
    b.attributes = {"Anticipation": anticipation}
    gap = arrival_time_s(a, ball.position) - arrival_time_s(b, ball.position)
    assert 0.4 < gap < 1.0 and (reaction_delay_s(b) < gap) is takes
    assert cerveau.designate_chasers(ball, [a, b]) == {"home": "B" if takes else "A"}


def test_designation_excludes_the_keeper_and_is_empty_when_the_ball_is_held() -> None:
    ball = _loose(Vec2(10.0, 34.0))
    keeper, defender = player("G", "home", 9.0, 34.0, "GK"), player("D", "home", 20.0, 34.0, "DC")
    assert cerveau.designate_chasers(ball, [keeper, defender]) == {"home": "D"}
    ball.holder = "D"
    assert cerveau.designate_chasers(ball, [keeper, defender]) == {}
