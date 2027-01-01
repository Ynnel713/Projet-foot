"""Dégagement au pied (lot v2-collectif/L43b) : un joueur de champ pressé dans sa zone de construction peut envoyer le
ballon loin devant ; la monnaie commune décide, jamais à coup sûr."""

from __future__ import annotations

from tests.scenes import player
from v2engine.ball_state import BallState
from v2engine.decision import (CLEARANCE_KEEP_SHARE, choose_action, clearance_point, evaluate_options,
                               foot_clearance_options, option_value)
from v2engine.danger import danger
from v2engine.flux import seed_streams
from v2engine.geometry import Vec2
from v2engine.match import DEGAGEMENT_PIED, _execute
from v2engine.trace import DEGAGEMENT, EventLog

GOAL = Vec2(105.0, 34.0)


def _pressed_in_front_of_box() -> tuple:
    """Central à 18 m de son but, cerné (trois adversaires à 3 m, aucune conduite possible), l'axe couvert, ses
    solutions courtes (gardien compris) marquées de près."""
    holder = player("D", "home", 18.0, 34.0, "DC", Passing=55, Decisions=60)
    mates = [player("D2", "home", 16.0, 50.0, "DC"), player("L", "home", 24.0, 12.0, "LB"),
             player("M", "home", 30.0, 34.0, "MDC"), player("A", "home", 60.0, 34.0, "BU"),
             player("G", "home", 3.0, 34.0, "GK")]
    rivals = [player("X1", "away", 20.5, 34.5, "BU"), player("X2", "away", 28.0, 33.0, "MOC"),
              player("X3", "away", 22.0, 48.0, "AG"), player("X4", "away", 26.0, 13.0, "AD"),
              player("X5", "away", 31.0, 37.0, "MC"), player("X6", "away", 17.0, 48.5, "SA"),
              player("X7", "away", 10.0, 35.0, "ATT"), player("X8", "away", 16.0, 31.0, "MC"),
              player("X9", "away", 16.0, 37.5, "MOC")]
    return holder, [holder, *mates, *rivals]


def test_offered_only_when_pressed_in_the_build_up_zone() -> None:
    holder, players = _pressed_in_front_of_box()
    [option] = foot_clearance_options(holder, players, None)
    assert option.kind == "clearance" and option.point == clearance_point(holder)
    assert option.value == option_value(holder, None, CLEARANCE_KEEP_SHARE, danger(option.point, "home"),
                                        option.point)
    alone = [p for p in players if p.name not in ("X1", "X8", "X9")]
    assert foot_clearance_options(holder, alone, None) == []  # personne sur lui : il a le temps
    high = player("D", "home", 45.0, 34.0, "DC")
    assert foot_clearance_options(high, [high, player("X", "away", 47.0, 34.0)], None) == []  # hors de ses 35 m
    keeper = player("G", "home", 10.0, 34.0, "GK")
    assert foot_clearance_options(keeper, [keeper, player("X", "away", 12.0, 34.0)], None) == []  # gardien : L94


def test_pressed_defender_values_the_clearance_above_every_risky_pass() -> None:
    """Scène du `15c` (volet du 24/11/2026) : pressé de près devant sa surface, axe couvert, solutions courtes
    marquées : le dégagement vaut plus que toute passe dans l'axe ou en retrait ; écarter vers le latéral vaut un peu mieux
    (`format-court/03d` : 21 % des dégagements repris par son équipe, mesuré ; 40 % supposés avant). La conduite d'un pas, elle,
    vaut encore plus : un pas de conduite ne compte pas le risque des suivants (myopie de la conduite, critère du `L97`) ;
    en match, le dégagement reste un choix minoritaire (diagnostic du L43b)."""
    holder, players = _pressed_in_front_of_box()
    seed_streams(1)
    options = evaluate_options(holder, players, GOAL, None)
    [clearance] = foot_clearance_options(holder, players, None)
    passes = [o for o in options if o.kind == "pass"]
    risky = [o for o in passes if o.target.name != "L"]
    assert {o.target.name for o in risky} == {"D2", "M", "G"} and all(clearance.value > o.value for o in risky)
    assert any(abs(o.target.position.y - 34.0) < 8.0 for o in passes)  # la passe dans l'axe est bien envisagée


def test_no_foot_clearance_on_a_set_piece_or_first_time() -> None:
    holder, players = _pressed_in_front_of_box()
    for seed in range(50):
        seed_streams(seed)
        assert choose_action(holder, players, GOAL, None, set_piece=True).kind != "clearance"
        seed_streams(seed)
        assert choose_action(holder, players, GOAL, None, one_touch=True).kind != "clearance"


def test_foot_clearance_is_launched_in_the_air_and_traced() -> None:
    """Exécution (`match._execute`) : le ballon part en l'air vers le point visé, sans receveur, origine « dégagement
    au pied », tracé « dégagement / pied » (réserve A2 de l'expert : plus de dépendance au tirage d'un match)."""
    holder, players = _pressed_in_front_of_box()
    [action] = foot_clearance_options(holder, players, None)
    ball = BallState(position=holder.position, velocity=Vec2(0.0, 0.0), holder=holder.name)
    events: list = []
    ball.log = EventLog(events)
    rivals = [p for p in players if p.team != holder.team]
    _execute(ball, holder, action, players, rivals, GOAL, None, 0.0, False, None, None, lost=False)
    assert ball.holder is None and ball.receiver is None and ball.readers == {}
    assert ball.vz > 0.0 and ball.velocity.x > 0.0  # en l'air, vers l'avant
    assert ball.aerial_kind == DEGAGEMENT_PIED
    assert events[-1].kind == DEGAGEMENT and events[-1].detail == "pied" and events[-1].player == holder.name
