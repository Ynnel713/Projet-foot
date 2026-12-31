"""Aérer le jeu (`format-court/03a`) : contenir loin de son but, ne presser en équipe que si l'on gêne, laisser venir le ballon,
avancer pendant son contrôle en s'écartant de l'adversaire."""

from __future__ import annotations

import random
from dataclasses import replace

import pytest

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from v2engine import cerveau, defense, rendez_vous
from v2engine.anticipation import receiving_point
from v2engine.ball_state import BallState
from v2engine.bloc import with_ball_line
from v2engine.defense import COUVERTURE, COVER_DEPTH_M, DefensiveRoles, contain_margin_m, TRIGGER_S, stop_distance_m
from v2engine.geometry import PITCH_LENGTH_M, Vec2
from v2engine.match import simulate_match
from v2engine.movement import PlayerState

STILL = Vec2(0.0, 0.0)
HOME_GOAL, AWAY_GOAL = Vec2(0.0, 34.0), Vec2(PITCH_LENGTH_M, 34.0)


def _p(name: str, team: str = "home", x: float = 50.0, y: float = 34.0, poste: str = "MC", velocity: Vec2 = STILL,
       **notes: float) -> PlayerState:
    return PlayerState(name=name, team=team, poste=poste, position=Vec2(x, y), velocity=velocity, pace=70.0, acceleration=70.0,
                       stamina=70.0, home_target=Vec2(x, y), facing=Vec2(1.0 if team == "home" else -1.0, 0.0),
                       attributes={"Anticipation": 62.0, "Aggression": 62.0, "Teamwork": 99.0, **notes})


# --- Contenir ---------------------------------------------------------------------------------------------------------

def test_he_contains_further_from_the_carrier_the_further_his_goal_is() -> None:
    presser = _p("D")
    margins = [contain_margin_m(presser, _p("H", "away", x=x), HOME_GOAL) for x in (0.0, 15.0, 35.0, 52.5, 80.0)]
    assert margins[0] == 0.0 and margins[0] < margins[1] < margins[2] < margins[3] == margins[4]
    # avec sa distance d'arrêt, à moins de 1 m du réel (3,3 m à 15 m du but, 5,3 à 35 m)
    assert stop_distance_m(presser) + margins[1] == pytest.approx(3.3, abs=1.0)
    assert stop_distance_m(presser) + margins[2] == pytest.approx(5.3, abs=1.0)


def test_the_exact_margin() -> None:
    presser = _p("D", Aggression=62.0)  # note médiane : distance d'arrêt de base, 1,2 m
    assert stop_distance_m(presser) == pytest.approx(1.2)
    assert contain_margin_m(presser, _p("H", "away", x=40.0), HOME_GOAL) == pytest.approx(4.0)
    close = _p("A", Aggression=99.0)
    assert contain_margin_m(close, _p("H", "away", x=40.0), HOME_GOAL) == pytest.approx(4.0 * stop_distance_m(close) / 1.2)


def test_an_aggressive_player_contains_closer() -> None:
    holder = _p("H", "away", x=45.0)
    margins = [contain_margin_m(_p("D", Aggression=note), holder, HOME_GOAL) for note in (11.0, 62.0, 99.0)]
    assert margins[0] > margins[1] > margins[2] > 0.0


@pytest.mark.parametrize("team, x, goal", [("home", 60.0, HOME_GOAL), ("away", 45.0, AWAY_GOAL)])
def test_he_stands_off_unless_his_team_presses(team, x, goal) -> None:
    other = "away" if team == "home" else "home"
    side = -1.0 if team == "home" else 1.0
    holder, presser = _p("H", other, x=x), _p("D", team, x=x + side * 15.0)
    ball = BallState(position=holder.position, velocity=STILL, holder="H")

    def gap(pressing):
        roles = DefensiveRoles()
        if pressing:
            roles.trigger_until[team] = 1e9
        roles.update([holder, presser], ball, None, 100.0)
        target = roles.assignments["D"].target
        assert target.distance_to(goal) < holder.position.distance_to(goal)  # toujours côté but
        return target.distance_to(holder.position)
    assert gap(False) == pytest.approx(gap(True) + contain_margin_m(presser, holder, goal), abs=0.1)


def test_he_attacks_a_ball_he_reaches_first() -> None:
    holder, presser = _p("H", "away", x=60.0), _p("D", x=50.0)
    roles = DefensiveRoles()
    roles.update([holder, presser], BallState(position=Vec2(52.0, 34.0), velocity=STILL, holder="H"), None, 100.0)
    assert roles.assignments["D"].target.distance_to(holder.position) == pytest.approx(stop_distance_m(presser), abs=0.05)


def test_the_covering_player_stands_behind_the_one_who_contains() -> None:
    def cover_gap(pressing):
        holder, presser, coverer = _p("H", "away", x=45.0), _p("D", x=43.0), _p("C", x=30.0)
        roles = DefensiveRoles()
        if pressing:
            roles.trigger_until["home"] = 1e9
        roles.update([holder, presser, coverer], BallState(position=holder.position, velocity=STILL, holder="H"), None, 100.0)
        assert roles.assignments["C"].role == COUVERTURE and roles.assignments["C"].target.x < roles.assignments["D"].target.x
        return holder.position.distance_to(roles.assignments["C"].target), contain_margin_m(presser, holder, HOME_GOAL)
    (contained, margin), (pressed, _) = cover_gap(False), cover_gap(True)
    assert pressed == pytest.approx(COVER_DEPTH_M) and contained == pytest.approx(COVER_DEPTH_M + margin)


# --- Pressing d'équipe ------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("gap, starts", [(3.0, True), (4.9, True), (5.1, False), (12.0, False)])
def test_a_forward_pass_starts_the_team_press_only_if_the_receiver_is_bothered(gap, starts) -> None:
    passer, receiver, rival = _p("A", x=30.0), _p("B", x=45.0), _p("D", "away", x=45.0 + gap)
    roles = DefensiveRoles()
    for name, now in (("A", 10.0), ("B", 11.0)):
        at = passer.position if name == "A" else receiver.position
        roles.update([passer, receiver, rival], BallState(position=at, velocity=STILL, holder=name), None, now)
    assert (roles.trigger_until.get("away", 0.0) > 11.0) is starts


@pytest.mark.parametrize("gap, speed, starts", [(3.0, -3.0, True), (12.0, -3.0, False), (3.0, 3.0, False), (3.0, 0.0, False)])
def test_a_receiver_backing_towards_his_goal_starts_it_too_only_if_bothered(gap, speed, starts) -> None:
    """Passe en retrait : seule la course du receveur vers son propre but peut lancer le pressing (`format-court/03c`)."""
    passer, receiver = _p("A", x=80.0), _p("B", x=60.0, velocity=Vec2(speed, 0.0))
    rival, roles = _p("D", "away", x=60.0 + gap), DefensiveRoles()
    for player, now in ((passer, 10.0), (receiver, 11.0)):
        roles.update([passer, receiver, rival], BallState(position=player.position, velocity=STILL, holder=player.name), None, now)
    assert (roles.trigger_until.get("away", 0.0) > 11.0) is starts


def test_the_team_press_lasts_three_seconds() -> None:
    """Engagement bref au réel (1,5 à 2 s, `format-court/03c`) : le pressing s'éteint si rien ne le relance."""
    passer, receiver, rival = _p("A", x=30.0), _p("B", x=45.0), _p("D", "away", x=48.0)
    roles = DefensiveRoles()
    for player, now in ((passer, 10.0), (receiver, 11.0), (receiver, 12.0)):
        roles.update([passer, receiver, rival], BallState(position=player.position, velocity=STILL, holder=player.name), None, now)
    assert roles.trigger_until["away"] == pytest.approx(14.0) == 11.0 + TRIGGER_S


def test_a_goalkeeper_nearby_is_not_a_presser() -> None:
    passer, receiver, keeper = _p("A", x=30.0), _p("B", x=45.0), _p("G", "away", x=47.0, poste="GK")
    roles = DefensiveRoles()
    for name, now in (("A", 10.0), ("B", 11.0)):
        at = passer.position if name == "A" else receiver.position
        roles.update([passer, receiver, keeper, _p("D", "away", x=80.0)], BallState(position=at, velocity=STILL, holder=name), None, now)
    assert roles.trigger_until.get("away", 0.0) <= 11.0


# --- Laisser venir le ballon ------------------------------------------------------------------------------------------

def _pass(receiver: PlayerState, speed: float = 13.0) -> BallState:
    """Passe au sol partie de l'axe vers l'ailier `receiver`."""
    start = Vec2(60.0, 34.0)
    return BallState(position=start, velocity=(receiver.position - start).normalized() * speed, receiver=receiver.name, last_pass_team="home")


def test_a_free_winger_lets_the_ball_come_and_stays_wide() -> None:
    winger = _p("W", x=62.0, y=60.0)
    ball = _pass(winger)
    first = receiving_point(winger, ball)
    rendez_vous.update(ball, [winger, _p("D", "away", x=95.0, y=20.0)], 1.0)
    assert ball.waiting is not None and receiving_point(winger, ball) == ball.waiting[1]
    assert ball.waiting[1].distance_to(winger.position) < 1.0 < first.distance_to(winger.position)


def test_the_meeting_is_the_receivers_only() -> None:
    winger, mate = _p("W", x=62.0, y=60.0), _p("M", x=62.0, y=45.0)
    ball = _pass(winger)
    before = receiving_point(mate, ball)
    rendez_vous.update(ball, [winger, mate], 1.0)
    assert ball.waiting is not None and receiving_point(mate, ball) == before


def test_the_match_reads_the_meeting_before_the_defence_with_what_he_sees(monkeypatch) -> None:
    clubs, calls, waited = load_clubs(CLUBS_PATH, "Ligue 1"), [], []
    meet, defend = rendez_vous.update, DefensiveRoles.update

    def spy_meet(ball, players, now_s, memory=None):
        meet(ball, players, now_s, memory)
        calls.append("rendez-vous")
        waited.append(ball.waiting is not None)
        assert memory is not None

    def spy_defend(self, *args, **kwargs):
        calls.append("défense")
        return defend(self, *args, **kwargs)
    monkeypatch.setattr(rendez_vous, "update", spy_meet)
    monkeypatch.setattr(DefensiveRoles, "update", spy_defend)
    random.seed(5)
    simulate_match(clubs[0], clubs[1], duration_minutes=1.0)
    assert calls[:4] == ["rendez-vous", "défense"] * 2 and calls.count("rendez-vous") == calls.count("défense")
    assert any(waited)  # la règle sert en jeu


def test_a_marked_winger_goes_to_the_ball() -> None:
    winger = _p("W", x=62.0, y=60.0)
    ball = _pass(winger)
    rendez_vous.update(ball, [winger, _p("D", "away", x=64.0, y=61.0)], 1.0)
    assert ball.waiting is None


def test_the_closer_the_rival_the_sooner_he_takes_the_ball() -> None:
    winger = _p("W", x=62.0, y=60.0)

    def taken(x):
        ball = _pass(winger)
        rendez_vous.update(ball, [winger, _p("D", "away", x=x, y=60.0)], 1.0)
        return receiving_point(winger, ball).distance_to(winger.position)
    gaps = [taken(x) for x in (95.0, 78.0, 74.0, 68.0)]
    assert gaps == sorted(gaps) and gaps[0] < gaps[-1]


def test_a_rival_already_running_at_him_bothers_him_sooner() -> None:
    place = Vec2(60.0, 34.0)
    coming, leaving = (_p("D", "away", x=75.0, velocity=Vec2(v, 0.0)) for v in (-6.0, 6.0))
    times = [t / 10 for t in range(80)]

    def first(rival):
        return next(t for t in times if rendez_vous._bothers(rival, place, t))
    assert 0.5 < first(coming) < first(leaving)
    assert rendez_vous._bothers(_p("D", "away", x=64.9), place, 0.0) and not rendez_vous._bothers(_p("D", "away", x=65.1), place, 0.0)


def test_no_meeting_outside_a_ground_pass_to_an_outfield_teammate() -> None:
    winger = _p("W", x=62.0, y=60.0)
    for change in ({"holder": "X"}, {"receiver": None}, {"last_pass_team": "away"}, {"z": 1.0}, {"through_pass": True}):
        ball = replace(_pass(winger), waiting=("W", STILL), **change)
        rendez_vous.update(ball, [winger], 1.0)
        assert ball.waiting is None, change
    keeper = replace(winger, poste="GK")
    ball = _pass(keeper)
    rendez_vous.update(ball, [keeper], 1.0)
    assert ball.waiting is None


def test_no_meeting_on_a_ball_that_bounces_up_or_that_he_cannot_reach_or_without_him() -> None:
    winger = _p("W", x=62.0, y=60.0)
    ball = replace(_pass(winger), vz=2.0)  # au sol, mais il décolle d'un rebond
    rendez_vous.update(ball, [winger], 1.0)
    assert ball.waiting is None
    ball = replace(_pass(winger), waiting=("W", STILL))  # receveur sorti du terrain (exclu, remplacé)
    rendez_vous.update(ball, [_p("X")], 1.0)
    assert ball.waiting is None
    leaving = replace(_pass(winger), position=Vec2(100.0, 5.0), velocity=Vec2(20.0, -20.0))  # il file dehors, loin de lui
    rendez_vous.update(leaving, [winger], 1.0)
    assert leaving.waiting is None and rendez_vous.waiting_point(winger, leaving, []) is None


def test_he_only_counts_the_rivals_he_sees() -> None:
    winger, rival = _p("W", x=62.0, y=60.0), _p("D", "away", x=64.0, y=61.0)

    class Blind:
        def perceived_opponents(self, observer, opponents, now_s):
            assert observer.name == "W" and [o.name for o in opponents] == ["D"]
            return []
    ball = _pass(winger)
    rendez_vous.update(ball, [winger, rival], 1.0, Blind())
    assert ball.waiting is not None


# --- Pendant son contrôle ---------------------------------------------------------------------------------------------

def _way(player: PlayerState, *others: PlayerState) -> Vec2:
    return (cerveau.control_target(player, [player, *others]) - player.position).normalized()


@pytest.mark.parametrize("team, forward", [("home", 1.0), ("away", -1.0)])
def test_alone_he_moves_forward_and_stays_in_his_lane(team, forward) -> None:
    way = _way(_p("W", team, x=52.5, y=60.0))
    assert way.x * forward > 0.98 and -0.2 < way.y < 0.0


def test_in_the_box_he_heads_for_goal() -> None:
    player = _p("S", x=93.0, y=44.0)
    assert _way(player).distance_to((AWAY_GOAL - player.position).normalized()) < 1e-6


def test_he_turns_away_from_a_close_rival_and_ignores_a_far_one() -> None:
    player = _p("M", x=50.0)
    ahead = _way(player)
    assert _way(player, _p("D", "away", x=56.0)) == ahead  # au-delà de 5 m, aucun effet
    turns = [_way(player, _p("D", "away", x=50.0 + gap)).x for gap in (4.0, 2.0, 1.0)]
    assert ahead.x > 0.99 and turns[-1] < 0.0 < turns[0]  # au contact, il recule ; à 4 m, il avance encore
    assert _way(player, _p("D", "away", x=52.0, y=36.0)).y < -0.1  # adversaire à sa gauche : il part à droite
    assert _way(player, _p("mate", x=51.0)) == ahead  # un partenaire ne compte pas


def test_pushed_towards_the_touchline_he_stays_on_the_pitch() -> None:
    player = _p("W", x=50.0, y=67.0)
    target = cerveau.control_target(player, [player, _p("D", "away", x=50.0, y=66.0)])
    assert 67.0 < target.y <= 68.0 and target.x > 50.0


def test_a_rival_who_cancels_his_way_leaves_him_on_the_spot() -> None:
    player = _p("M", x=50.0)  # à 2,5 m, droit devant : l'écart annule exactement l'avancée
    assert cerveau.control_target(player, [player, _p("D", "away", x=52.5)]).distance_to(player.position) < 1e-9
    scorer = _p("S", x=PITCH_LENGTH_M)  # sur la ligne, au centre du but
    assert cerveau.control_target(scorer, [scorer]).distance_to(scorer.position) < 1e-9
    assert cerveau.control_target(player, [player, _p("D", "away", x=50.0)]).x > player.position.x  # superposés : aucune direction


def test_the_receiver_uses_it_and_the_keeper_keeps_his_own_target() -> None:
    player, rival = _p("M", x=50.0), _p("D", "away", x=52.0, y=36.0)
    ball = BallState(position=player.position, velocity=STILL, holder="M", receiving=True)
    assert cerveau.think(player, ball, [player, rival], 1.0, None).target == cerveau.control_target(player, [player, rival])
    keeper = _p("G", x=8.0, poste="GK")
    ball = BallState(position=keeper.position, velocity=STILL, holder="G", receiving=True)
    assert cerveau.think(keeper, ball, [keeper, rival], 1.0, None).target != cerveau.control_target(keeper, [keeper, rival])


def test_the_back_line_stands_higher_with_the_ball() -> None:
    assert with_ball_line("home", PITCH_LENGTH_M / 2.0) == pytest.approx(47.0)
    assert with_ball_line("home", 40.0) == pytest.approx(47.0 - 0.65 * 12.5)  # elle suit le ballon
    assert defense.CONTAIN_SLOPE == pytest.approx(0.1)
