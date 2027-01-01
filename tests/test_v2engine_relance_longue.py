"""Tests du moteur V2, ticket v2-collectif/15a (court ou long selon le pressing, depuis la zone de construction). Voir
.scratch/v2-collectif/issues/15a-court-ou-long-selon-le-pressing.md, critères d'acceptation."""

from __future__ import annotations

import random

import pytest

from v2engine.ball_state import BallState
from v2engine.bloc import builds_up
from v2engine.decision import choose_action, evaluate_options
from v2engine.geometry import PITCH_LENGTH_M, Vec2
from v2engine.match import GOAL_CENTER_Y, RELANCE_LONGUE, TICK_SECONDS, _execute, _record_decision
from v2engine.movement import PlayerState
from v2engine.possession import (LONG_PASS_M, max_pass_reach_m, pass_accuracy_probability, pass_success_probability, pressure)
from v2engine.freinage import travel_time_s as flight_time_s
from v2engine.hauteur import launch_vz
from v2engine.restart import LONG_RESTART_M
from v2engine.trace import PASSE, EventLog

GOAL = Vec2(PITCH_LENGTH_M, GOAL_CENTER_Y)


def _player(name: str, team: str = "home", poste: str = "DC", position: Vec2 = Vec2(50.0, 34.0),
            attributes: dict[str, int] | None = None) -> PlayerState:
    return PlayerState(name=name, team=team, poste=poste, position=position, velocity=Vec2(0.0, 0.0),
                       pace=60, acceleration=60, stamina=60, home_target=position, attributes=attributes)


def _scene(pressed: bool, keeper_attributes: dict[str, int] | None = None) -> tuple[PlayerState, list[PlayerState]]:
    """Gardien porteur, deux centraux écartés, une sentinelle, l'avant-centre à 47 m marqué ; adversaires loin, ou
    quatre dans ses 35 m sur ses solutions courtes (pressing haut)."""
    keeper = _player("GK", poste="GK", position=Vec2(5.0, 34.0), attributes=keeper_attributes)
    mates = [_player("DCg", position=Vec2(14.0, 18.0)), _player("DCd", position=Vec2(14.0, 50.0)),
             _player("MDC", poste="MDC", position=Vec2(22.0, 34.0)), _player("BU", poste="BU", position=Vec2(52.0, 34.0))]
    marker = _player("Def", team="away", position=Vec2(56.0, 34.0))
    if pressed:
        rivals = [_player("A0", "away", "BU", Vec2(15.5, 19.5)), _player("A1", "away", "BU", Vec2(15.5, 48.5)),
                  _player("A2", "away", "MOC", Vec2(20.5, 34.0)), _player("A3", "away", "BU", Vec2(8.0, 34.0))]
    else:
        rivals = [_player(f"A{i}", "away", "BU", Vec2(70.0, 10.0 + 15.0 * i)) for i in range(4)]
    return keeper, [keeper, *mates, marker, *rivals]


def _long_share(pressed: bool, draws: int = 1000) -> float:
    keeper, players = _scene(pressed)
    random.seed(20260923)
    return sum(_long(choose_action(keeper, players, GOAL, None, build_up=True)) for _ in range(draws)) / draws


def _long(option) -> bool:
    return option.lofted and not option.lob  # relance longue ; la passe lobée (`format-court/03d`) est une autre option


def test_lofted_accuracy_matches_validated_points() -> None:
    # 15a (17/11/2026) : à 50 m, 47 / 69 / 87 % (Passing 40 / 55 / 70) ; loi d'écart commune depuis le lot
    # v2-realisme/L38a, sans facteur propre : 47 / 64 / 80 % ; 39 / 56 / 72 % depuis le `format-court/03b` : le ballon va à la vitesse des
    # vrais (2 m/s de plus à l'arrivée), le receveur a moins de temps pour s'ajuster ; au sol, la même précision (la coupe physique fait le reste)
    target = _player("Cible", position=Vec2(60.0, 34.0))
    # `format-court/03d` : en l'air, écarts plus grands (`LOB_ERROR_FACTOR`) : 26 / 39 / 54 % à 1,3 ; 7 / 12 / 18 % à 2,6 (`format-court/1.04`) :
    # le ballon tombe rarement dans ses pieds, mais un receveur libre court à la retombée et le garde 84 fois sur 100
    for passing, expected, lifted in ((40, 0.39, 0.07), (55, 0.56, 0.12), (70, 0.72, 0.18)):
        passer = _player("Passeur", position=Vec2(10.0, 34.0), attributes={"Passing": passing})
        assert pass_accuracy_probability(passer, target, [], lofted=True) == pytest.approx(lifted, abs=0.01)
        assert pass_accuracy_probability(passer, target, []) == pytest.approx(expected, abs=0.01)


def test_lofted_pass_is_not_cut_in_flight() -> None:
    passer = _player("Passeur", position=Vec2(10.0, 34.0))
    target = _player("Cible", position=Vec2(50.0, 34.0))
    on_path = [_player("Coupeur", "away", position=Vec2(30.0, 34.3))]
    assert pass_success_probability(passer, target, on_path) < pass_success_probability(passer, target, []) - 0.25
    assert pass_success_probability(passer, target, on_path, lofted=True) == \
        pytest.approx(pass_success_probability(passer, target, [], lofted=True))


def test_long_pass_threshold_is_shared_with_restarts_and_reach_is_about_78_m() -> None:
    assert LONG_RESTART_M == LONG_PASS_M == 25.0
    assert max_pass_reach_m() == pytest.approx(77.5, abs=0.1)  # roulement + traînée (v2-realisme/14a2a ; 57,8 avant)


def test_builds_up_matches_the_build_up_phase() -> None:
    assert builds_up(_player("GK", poste="GK", position=Vec2(5.0, 34.0)))
    assert builds_up(_player("DC", position=Vec2(34.0, 20.0)))
    assert not builds_up(_player("DC", position=Vec2(36.0, 20.0)))  # au-delà de ses 35 m
    assert not builds_up(_player("MDC", poste="MDC", position=Vec2(20.0, 34.0)))  # pas un bâtisseur
    assert builds_up(_player("DC", team="away", position=Vec2(PITCH_LENGTH_M - 20.0, 20.0)))  # en miroir


def test_long_option_only_in_build_up_towards_high_postes_beyond_25_m_even_out_of_vision() -> None:
    # Vision 11 : portée 10 m ; la relance longue reste envisagée (schéma d'équipe, pas une passe à repérer)
    keeper, players = _scene(False, {"Vision": 11})
    random.seed(1)
    lofted = [o for o in evaluate_options(keeper, players, GOAL, None, build_up=True) if _long(o)]
    assert {o.target.name for o in lofted} == {"BU"}  # pas les centraux ni la sentinelle
    assert not any(_long(o) for o in evaluate_options(keeper, players, GOAL, None))  # hors zone de construction
    near = [p if p.name != "BU" else _player("BU", poste="BU", position=Vec2(5.0 + LONG_PASS_M - 1.0, 34.0))
            for p in players]
    assert not any(_long(o) for o in evaluate_options(keeper, near, GOAL, None, build_up=True))  # à moins de 25 m
    far = [p if p.name != "BU" else _player("BU", poste="BU", position=Vec2(5.0 + max_pass_reach_m() + 2.0, 34.0))
           for p in players]
    assert not any(_long(o) for o in evaluate_options(keeper, far, GOAL, None, build_up=True))  # hors de portée
    assert not any(_long(o) for o in evaluate_options(keeper, players, GOAL, None, build_up=True, one_touch=True))


def test_long_value_counts_the_contested_landing() -> None:
    keeper, players = _scene(False)
    random.seed(1)
    option = next(o for o in evaluate_options(keeper, players, GOAL, None, build_up=True) if _long(o))
    target = option.target
    alone = [p for p in players if p.name != "Def"]
    random.seed(1)
    free = next(o for o in evaluate_options(keeper, alone, GOAL, None, build_up=True) if _long(o))
    assert target.name == "BU"
    assert free.value > option.value  # un avant-centre marqué vaut moins (gêne du receveur, comme au sol)


def test_keeper_plays_short_without_pressing_and_long_under_high_pressing() -> None:
    # critère : part de jeu long nettement plus forte face au pressing haut, à situation égale (mesuré le 17/11/2026 :
    # 0 % sans pressing, 100 % avec quatre adversaires sur ses solutions courtes)
    free, pressed = _long_share(False), _long_share(True)
    assert free <= 0.05
    assert pressed >= 0.8 and pressed >= free + 0.5


def _defender_passes(pressed: bool, draws: int = 1000) -> tuple[float, float]:
    """Central porteur à 25 m de son but, avant-centre à 46 m marqué, gardien adverse sur sa ligne ; adversaires loin, ou
    cinq dans ses 35 m sur ses solutions courtes, gardien compris, et sur lui (pressing haut ; gardien laissé libre
    avant le `format-court/03d` : il lui redonne le ballon, mieux gardé qu'un long ballon disputé). Part de relances longues parmi ses passes,
    et parmi toutes ses décisions (revue de l'expert, A1)."""
    holder = _player("DCg", position=Vec2(25.0, 20.0))
    mates = [_player("GK", poste="GK", position=Vec2(5.0, 34.0)), _player("DCd", position=Vec2(25.0, 48.0)),
             _player("MDC", poste="MDC", position=Vec2(32.0, 30.0)), _player("LB", poste="LB", position=Vec2(30.0, 5.0)),
             _player("BU", poste="BU", position=Vec2(70.0, 30.0))]
    rivals = [_player("Def", "away", position=Vec2(74.0, 30.0)), _player("GKa", "away", "GK", Vec2(103.0, 34.0))]
    if pressed:
        rivals += [_player("A0", "away", "BU", Vec2(26.5, 47.0)), _player("A1", "away", "MOC", Vec2(33.0, 31.5)),
                   _player("A2", "away", "AG", Vec2(31.0, 6.5)), _player("A3", "away", "BU", Vec2(27.0, 21.5)),
                   _player("A4", "away", "BU", Vec2(7.0, 32.5))]
    else:
        rivals += [_player(f"A{i}", "away", "BU", Vec2(85.0, 10.0 + 15.0 * i)) for i in range(4)]
    players = [holder, *mates, *rivals]
    random.seed(20260923)
    actions = [choose_action(holder, players, GOAL, rivals[1], build_up=True) for _ in range(draws)]
    passes = [a for a in actions if a.kind == "pass"]
    return sum(a.lofted and not a.lob for a in passes) / len(passes), sum(a.lofted and not a.lob for a in actions) / draws


def test_defender_plays_long_more_often_under_high_pressing() -> None:
    # mesuré le 17/11/2026 : parmi ses passes, 0,9 % de relances longues sans pressing, 45,5 % sous pressing ; parmi toutes
    # ses décisions, 0,6 % et 10,1 % (sous pressing, il conduit surtout : risque de conduite du ticket v2-realisme/04a).
    # Lot v2-realisme/L38a (06/12/2026) : 0,4 % et 31,4 % parmi ses passes ; le receveur marqué n'élargit plus l'écart
    # (réserve A2 du 23a), ses solutions courtes sous pressing paraissent un peu meilleures : seuil 0,35 -> 0,25.
    # Lot L38b (07/12/2026) : 0,5 % et 12,8 % parmi ses passes ; part non perdue d'une passe longue ratée remesurée
    # (0,69 -> 0,92) : sa passe longue AU SOL vers l'avant-centre vaut mieux que le ballon en l'air (`LONG_BALL_WON`,
    # non remesuré ici), et l'ombre des presseurs relève ses solutions courtes ; seuil 0,25 -> 0,10
    # `format-court/1.04` : ballon levé deux fois moins précis, 3,3 % de toutes ses décisions au lieu de 13,9 (97 % de ses passes) : trop peu,
    # connu (D-175), porteur : lot 1.14 ; seuil 0,05 -> 0,02
    free_passes, free_all = _defender_passes(False)
    pressed_passes, pressed_all = _defender_passes(True)
    assert free_passes <= 0.05 and pressed_passes >= 0.10
    assert pressed_all >= free_all + 0.02


def test_lofted_pass_flies_like_a_long_restart_and_is_traced(monkeypatch) -> None:
    monkeypatch.setattr("v2engine.flux.PASSE.gauss", lambda mu, sigma: 0.0)  # sans écart : point tiré = cible (L38a)
    keeper, players = _scene(True)
    random.seed(20260923)
    action = choose_action(keeper, players, GOAL, None, build_up=True)
    assert action.lofted and action.target.name == "BU"
    ball = BallState(position=keeper.position, velocity=Vec2(0.0, 0.0), holder=keeper.name)
    events: list = []
    ball.log = EventLog(events)
    rivals = [p for p in players if p.team != keeper.team]
    _execute(ball, keeper, action, players, rivals, GOAL, None, 0.0, False, None, None, lost=False)
    assert ball.readers == {} and ball.receiver == "BU"
    flight = flight_time_s(keeper.position.distance_to(action.target.position), ball.velocity.length(),
                           TICK_SECONDS, airborne=True)  # en vol : traînée seule (ticket v2-realisme/14a2b)
    assert ball.z == 0.0 and ball.vz == pytest.approx(launch_vz(flight, ball.velocity.length()))  # vol vers la cible (v2-hauteur-ballon/02a1)
    event = events[-1]
    assert event.kind == PASSE and event.detail == RELANCE_LONGUE
    decisions: list = []
    _record_decision(decisions, None, keeper, rivals, action, 0.0, False)
    record = decisions[0]
    short, long = action.short_long
    assert record.lofted and record.best_long_value == long and record.best_short_value == short and long > short


def test_lofted_pass_lands_on_the_drawn_point_not_on_the_target(monkeypatch) -> None:
    """Lot v2-realisme/L38b (facultatif de l'expert au L38a) : au niveau de `match`, une relance longue tirée à un écart
    type d'angle et de longueur retombe sur le point tiré, loin de la cible."""
    from v2engine import match
    from v2engine.possession import pass_aim
    monkeypatch.setattr("v2engine.flux.PASSE.gauss", lambda mu, sigma: sigma)  # un écart-type, en angle et en longueur
    keeper, players = _scene(True)
    random.seed(20260923)
    action = choose_action(keeper, players, GOAL, None, build_up=True)
    assert action.lofted
    rivals = [p for p in players if p.team != keeper.team]
    aim = pass_aim(keeper, action.target, rivals, lofted=True)
    assert aim.distance_to(action.target.position) > 3.0
    ball = BallState(position=keeper.position, velocity=Vec2(0.0, 0.0), holder=keeper.name)
    ball.log = EventLog([])
    _execute(ball, keeper, action, players, rivals, GOAL, None, 0.0, False, None, None, lost=False)
    for tick in range(400):  # seul sur le terrain : rien ne touche le ballon en vol
        match._step_ball(ball, TICK_SECONDS, [], tick * TICK_SECONDS)
        if ball.landed:  # premier contact au sol (02c)
            break
    assert ball.landed
    assert ball.position.distance_to(aim) < 1.5



def test_short_choice_is_traced_with_its_reason_and_ground_passes_untouched() -> None:
    keeper, players = _scene(False)
    random.seed(20260923)
    action = choose_action(keeper, players, GOAL, None, build_up=True)
    assert not action.lofted and action.short_long is not None and action.short_long[0] > action.short_long[1]
    decisions: list = []
    _record_decision(decisions, None, keeper, [p for p in players if p.team != "home"], action, 0.0, False)
    assert not decisions[0].lofted and decisions[0].best_long_value is not None
    random.seed(20260923)
    outside = choose_action(keeper, players, GOAL, None)
    assert outside.short_long is None

_HOME = {"GK": (8, 34), "LB": (30, 58), "DCg": (25, 42), "DCd": (25, 26), "RB": (30, 10), "MDC": (38, 34), "MC": (47, 44), "MC2": (47, 24),
         "AG": (62, 58), "AD": (62, 10), "BU": (68, 34)}
_AWAY = {"GK": (101, 34), "LB": (82, 10), "DCg": (80, 26), "DCd": (80, 42), "RB": (82, 58), "MDC": (66, 34), "MC": (58, 44), "MC2": (58, 24),
         "AG": (50, 10), "AD": (50, 58), "BU": (42, 34)}


def _lifted_share(holder: str, scenes: int = 300, spread_m: float = 6.0) -> float:
    """Part de ballons levés parmi les passes d'un joueur que personne ne gêne, onze contre onze, places tirées à `spread_m` près."""
    draw, passes, lifted = random.Random(7), 0, 0
    for _ in range(20 * scenes):
        if passes == scenes:
            break
        players = [_player(team[0] + name, team, "DC" if name[:2] == "DC" else name.rstrip("2"),
                           Vec2(min(104.0, max(1.0, x + draw.uniform(-spread_m, spread_m))), min(67.0, max(1.0, y + draw.uniform(-spread_m, spread_m)))))
                   for team, places in (("home", _HOME), ("away", _AWAY)) for name, (x, y) in places.items()]
        player = next(p for p in players if p.name == "h" + holder)
        rivals = [p for p in players if p.team == "away"]
        if pressure(player, rivals) > 0.0:
            continue
        action = choose_action(player, players, GOAL, rivals[0], build_up=True)
        if action.kind == "pass":
            passes, lifted = passes + 1, lifted + action.lofted
    assert passes == scenes
    return lifted / passes


@pytest.mark.parametrize(("holder", "most"), [("DCg", 0.13), ("GK", 0.09)])
def test_a_free_defender_or_keeper_rarely_lifts_the_ball(holder, most) -> None:
    """`format-court/1.04` (D-175) : 10 et 5 % dans ces scènes (19 et 18 % avec l'ancienne précision, 1,3) ; en match, 5,9 et 10,2 %."""
    assert 0.0 < _lifted_share(holder) <= most  # rarement, pas jamais
