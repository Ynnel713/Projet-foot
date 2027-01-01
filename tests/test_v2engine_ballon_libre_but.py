"""Ballon libre qui franchit une ligne (ticket v2-realisme/L205) : les joueurs qui l'atteignent avant la ligne le jouent ;
entre les poteaux et sous la barre, c'est un but, quel que soit le dernier geste ; ailleurs, il sort."""

from __future__ import annotations

import pytest

from ligue1sim.clubs import load_clubs
from ligue1sim.pitch_geometry import GOAL_HEIGHT_M, GOAL_WIDTH_M
from ligue1sim.season import CLUBS_PATH
from v2engine import hauteur, match
from v2engine.ball_state import BallState, ShotFlight
from v2engine.decision import Action
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2
from v2engine.match import _step_ball
from v2engine.movement import PlayerState
from v2engine.restart import CORNER, FREE_KICK, GOAL_KICK, KICKOFF, THROW_IN, Restart, award
from v2engine.shooting import FLYING, TIPPED
from v2engine.trace import EventLog, FoulEvent, MatchTrace, ShotEvent

DT, MID = 0.1, PITCH_WIDTH_M / 2.0


def _p(name: str, x: float, y: float, team: str = "home", poste: str = "MC", vx: float = 0.0, vy: float = 0.0) -> PlayerState:
    return PlayerState(name=name, team=team, poste=poste, position=Vec2(x, y), velocity=Vec2(vx, vy), pace=60, acceleration=60,
                       stamina=60, home_target=Vec2(x, y))


def _men(*more: PlayerState) -> list[PlayerState]:
    """Deux équipes loin du ballon ; les joueurs de `more` remplacent leurs homonymes."""
    named = {p.name for p in more}
    return [*more, *(p for p in (_p("G", 5, 5, poste="GK"), _p("H", 50, 60), _p("H2", 45, 60), _p("K", 100, 5, "away", "GK"),
                                 _p("A", 55, 60, "away"), _p("A2", 60, 60, "away")) if p.name not in named)]


def _loose(x: float, y: float, vx: float, vy: float = 0.0, toucher: str = "H", **state) -> BallState:
    return BallState(position=Vec2(x, y), velocity=Vec2(vx, vy), last_toucher=toucher, log=EventLog([]), **state)


def _run(ball: BallState, players: list[PlayerState], steps: int = 30, **kwargs) -> str | None:
    """Pas du ballon, joueurs immobiles, jusqu'à un but, un arrêt de jeu ou une prise."""
    for i in range(steps):
        team = _step_ball(ball, DT, players, 1.0 + i * DT, **kwargs)
        if team is not None or ball.restart is not None or ball.holder is not None:
            return team
    raise AssertionError("ballon encore en jeu")


@pytest.mark.parametrize("x, vx, toucher, team", [
    (104.5, 8.0, "H", "home"), (0.5, -8.0, "A", "away"),  # ballon libre dans le but adverse
    (0.5, -8.0, "H", "away"), (104.5, 8.0, "A", "home")])  # et dans le sien
def test_loose_ball_under_the_bar_is_a_goal(x, vx, toucher, team) -> None:
    ball = _loose(x, MID + 1.0, vx, toucher=toucher)
    assert _run(ball, _men()) == team
    assert ball.restart.kind == KICKOFF and ball.restart.team != team
    assert ball.position == Vec2(PITCH_LENGTH_M if vx > 0 else 0.0, MID + 1.0) and ball.log.events[-1].team == team


@pytest.mark.parametrize("y, z", [(MID + GOAL_WIDTH_M / 2.0 + 0.1, 0.0), (MID - 10.0, 0.0), (MID, GOAL_HEIGHT_M), (MID, GOAL_HEIGHT_M - 0.1)])
def test_loose_ball_beside_or_over_the_goal_goes_out(y, z) -> None:
    ball = _loose(104.9, y, 20.0, z=z, vz=0.5 if z else 0.0)
    assert _run(ball, _men()) is None and ball.restart.kind == GOAL_KICK


def test_the_height_is_read_when_the_ball_crosses_the_line_not_at_the_end_of_the_step() -> None:
    """Il passe au-dessus de la barre et retombe derrière le but dans le même pas ; puis l'inverse, un ballon qui monte."""
    falling = _loose(104.9, MID, 10.0, z=2.45, vz=-6.0)
    assert hauteur.step_height(2.45, -6.0, DT).z < 1.9 and _run(falling, _men()) is None
    rising = _loose(104.9, MID, 10.0, z=2.1, vz=6.0)
    assert hauteur.step_height(2.1, 6.0, DT).z > GOAL_HEIGHT_M and _run(rising, _men()) == "home"


def test_back_pass_nobody_reaches_is_an_own_goal() -> None:
    keeper = _p("G", 3.0, MID + 3.0, poste="GK")
    ball = _loose(6.0, MID, -9.0, receiver="G", released_by="H", last_pass_team="home")
    assert _run(ball, _men(keeper)) == "away" and ball.last_toucher == "H" and ball.receiver is None


def test_opponent_and_mate_who_reach_the_ball_before_the_line_play_it(monkeypatch) -> None:
    """Même pas : le ballon passe à sa portée puis franchirait la ligne (dette D-108), but, sortie de but ou touche."""
    monkeypatch.setattr(match, "attempt_control", lambda *a, **k: True)
    for ball, man in ((_loose(103.5, MID, 20.0), _p("K", 104.3, MID + 0.2, "away", "GK")),
                      (_loose(103.5, MID + 15.0, 20.0), _p("A", 104.3, MID + 15.2, "away")),
                      (_loose(50.0, 1.5, 0.0, -20.0), _p("H2", 50.2, 0.8))):
        assert _step_ball(ball, DT, _men(man), 1.0) is None
        assert ball.restart is None and (ball.holder, ball.last_toucher) == (man.name, man.name)


def test_missed_control_before_the_line_leaves_the_ball_in_play(monkeypatch) -> None:
    monkeypatch.setattr(match, "attempt_control", lambda *a, **k: False)
    ball = _loose(103.5, MID, 20.0)
    assert _step_ball(ball, DT, _men(_p("K", 104.3, MID + 0.2, "away", "GK")), 1.0) is None
    assert ball.restart is None and ball.last_toucher == "K" and 0.0 <= ball.position.x <= PITCH_LENGTH_M


def test_a_man_who_only_reaches_it_behind_the_line_does_not_play_it(monkeypatch) -> None:
    monkeypatch.setattr(match, "attempt_control", lambda *a, **k: True)
    ball = _loose(50.0, 0.2, 15.0, -4.0)  # sort à x = 50,75, au milieu du pas
    late = _p("A", 50.75 + match.CONTROL_RADIUS_M + 0.2, 0.0, "away")
    assert match._contacts(ball.position, ball.position + ball.velocity * DT, DT, [late])[0][0] > 0.5
    assert _step_ball(ball, DT, _men(late), 1.0) is None
    assert ball.restart.kind == THROW_IN and ball.last_toucher == "H"


def test_ball_stopped_exactly_on_the_line_is_still_in_play(monkeypatch) -> None:
    monkeypatch.setattr(match, "attempt_control", lambda *a, **k: True)
    ball = _loose(PITCH_LENGTH_M, MID, 7.0)
    assert _step_ball(ball, DT, _men(_p("K", 104.9, MID, "away", "GK")), 1.0) is None and ball.holder == "K"
    alone = _loose(PITCH_LENGTH_M, MID, 7.0)
    assert _step_ball(alone, DT, _men(), 1.0) == "home"


def test_offside_man_who_touches_it_before_the_line_is_penalised_inside_the_pitch() -> None:
    ball, offsides = _loose(103.5, MID, 20.0), []
    ball.offside_watch = {"H2"}
    assert _step_ball(ball, DT, _men(_p("H2", 104.3, MID + 0.2)), 1.0, offsides=offsides) is None
    assert ball.restart is None and ball.holder in ("K", "A", "A2") and len(offsides) == 1  # coup franc joué par l'adversaire
    assert offsides[0].x == PITCH_LENGTH_M


def _shot(on_target: bool) -> tuple[BallState, list[ShotEvent]]:
    """Tir de H, de 6 m, contré par A à 3 m du but."""
    shots = [ShotEvent(0.0, "home", "H", 99.0, MID, 0.4, FLYING, "passe au sol")]
    ball = _loose(99.0, MID, 28.0, released_by="H", shot_wide=not on_target)
    ball.shot_flight = ShotFlight("home", Vec2(99.0, MID), 0.0, 0, 0.4, on_target)
    return ball, shots


def _block(monkeypatch, on_target: bool, out: Vec2 = Vec2(20.0, 1.0)) -> tuple[BallState, list[ShotEvent], list[PlayerState]]:
    monkeypatch.setattr(match, "BLOCK_CHANCE", 1.0)
    monkeypatch.setattr(match, "deflect", lambda *a, **k: out)
    ball, shots = _shot(on_target)
    players = _men(_p("H", 98.0, MID), _p("A", 102.0, MID, "away"))
    while ball.shot_flight is not None:
        assert _step_ball(ball, DT, players, 1.0, shots=shots) is None
    assert ball.last_toucher == "A" and shots[0].outcome == "contré"
    return ball, shots, players


def test_blocked_shot_on_target_that_still_goes_in_belongs_to_the_shooter(monkeypatch) -> None:
    ball, shots, players = _block(monkeypatch, on_target=True)
    block = shots[0].block_x
    assert _run(ball, players, shots=shots) == "home"
    assert shots[0].outcome == "but" and shots[0].block_x == block and block is not None and shots[0].block_exit_deg is not None
    assert (ball.goal_by, ball.last_toucher) == ("H", "A") and ball.log.events[-1].player == "H"
    assert _step_ball(ball, DT, players, 5.0) is None and ball.deflected is None


def test_blocked_shot_off_target_deflected_in_is_an_own_goal(monkeypatch) -> None:
    ball, shots, players = _block(monkeypatch, on_target=False)
    assert _run(ball, players, shots=shots) == "home"
    assert shots[0].outcome == "contré" and ball.goal_by is None and ball.log.events[-1].player == "A"


def test_a_second_touch_after_the_block_takes_the_goal_from_the_shooter(monkeypatch) -> None:
    ball, shots, players = _block(monkeypatch, on_target=True, out=Vec2(9.0, 0.0))
    monkeypatch.setattr(match, "attempt_control", lambda *a, **k: False)
    monkeypatch.setattr(match, "missed_control_velocity", lambda *a, **k: Vec2(12.0, 0.0))
    players[1:1] = [_p("H2", 103.6, MID + 0.3)]
    assert _run(ball, players[:4] + [p for p in players[4:] if p.name != "H2"], shots=shots) == "home"
    assert ball.last_toucher == "H2" and shots[0].outcome == "contré" and ball.goal_by is None


def test_the_match_records_the_shooter_and_keeps_the_last_toucher() -> None:
    trace = MatchTrace(home="H", away="A", tick_seconds=DT)
    trace.record_goal("home", 12.0, "H", False, "A")
    trace.record_goal("home", 13.0, "A", True)
    assert [(g.scorer, g.last_toucher, g.own_goal) for g in trace.goals] == [("H", "A", False), ("A", "A", True)]


@pytest.mark.parametrize("distance", [0.0, 0.3, 1.0, 4.0, 9.0])
def test_tipped_ball_between_the_posts_passes_over_the_bar(distance) -> None:
    ball = _loose(PITCH_LENGTH_M - distance, MID - 1.0, 9.0, toucher="K")
    match._over_the_bar(ball)
    x, y = ball.position.x, ball.position.y
    if distance > 0.0:
        out_at = distance / 9.0
        assert hauteur.step_height(ball.z, ball.vz, out_at).z == pytest.approx(GOAL_HEIGHT_M, abs=0.35)
    assert _run(ball, _men()) is None and (x, y) == (PITCH_LENGTH_M - distance, MID - 1.0)
    assert ball.restart.kind == CORNER and ball.restart.team == "home"


def test_tipped_ball_beside_the_goal_stays_on_the_ground() -> None:
    for vx, vy in ((6.0, 12.0), (-6.0, 2.0)):  # à côté du poteau ; vers le terrain
        ball = _loose(104.0, MID + 2.0, vx, vy, toucher="K")
        match._over_the_bar(ball)
        assert (ball.z, ball.vz) == (0.0, 0.0)


def test_tipped_save_really_flies_over_the_bar_in_the_match_loop(monkeypatch) -> None:
    keeper = _p("K", PITCH_LENGTH_M - 1.0, MID - 1.0, "away", "GK")
    ball = _loose(90.0, MID, 0.0, toucher="H")
    match._keeper_save(ball, keeper, TIPPED, Vec2(90.0, MID), Vec2(PITCH_LENGTH_M, MID), "home", [keeper], 1.0,
                       Vec2(104.0, MID - 1.0), 23.0)
    assert ball.velocity.x > 0.0 and ball.vz > 0.0 and ball.last_toucher == "K"
    heights = []
    while ball.restart is None:
        assert _step_ball(ball, DT, _men(keeper), 1.0) is None
        heights.append(ball.z)
    assert ball.restart.kind == CORNER


def _taken(kind: str, team: str, taker: PlayerState, spot: Vec2) -> BallState:
    ball = BallState(position=spot, velocity=Vec2(0.0, 0.0), log=EventLog([]))
    ball.restart = Restart(kind, team, spot, taker.name, 0.0, 0.0)
    return ball


@pytest.mark.parametrize("target_x, vx, kind, to", [(PITCH_LENGTH_M, 12.0, GOAL_KICK, "away"), (0.0, -12.0, CORNER, "away")])
def test_no_goal_directly_from_a_throw_in(monkeypatch, target_x, vx, kind, to) -> None:
    spot = Vec2(abs(target_x - 3.0), 0.0)
    taker, mate = _p("H", spot.x, 0.0), _p("H2", abs(target_x - 12.0), 8.0)
    ball = _taken(THROW_IN, "home", taker, spot)
    players = _men(taker, mate)
    assert _step_ball(ball, DT, players, 1.0) is None
    assert (ball.restart, ball.holder, ball.direct, ball.receiver) == (None, None, THROW_IN, "H2")
    ball.position, ball.velocity, ball.z, ball.vz = Vec2(abs(target_x - 0.5), MID), Vec2(vx, 0.0), 0.0, 0.0
    assert _run(ball, players) is None
    assert (ball.restart.kind, ball.restart.team) == (kind, to)
    again = _loose(abs(target_x - 0.5), MID, vx, toucher="H", direct=None)
    assert _run(again, players) == ("home" if vx > 0 else "away")


@pytest.mark.parametrize("kind", [CORNER, FREE_KICK, GOAL_KICK, KICKOFF])
def test_other_restarts_score_directly_against_the_opponent_only(kind) -> None:
    ball = _loose(104.5, MID, 12.0, toucher="H", direct=kind)
    assert _run(ball, _men()) == "home"
    own = _loose(0.5, MID, -12.0, toucher="H", direct=kind)
    assert _run(own, _men()) is None and (own.restart.kind, own.restart.team) == (CORNER, "away")


def test_free_kick_pass_is_marked_direct_and_a_pass_in_play_is_not(monkeypatch) -> None:
    taker, mate = _p("H", 50.0, 34.0), _p("H2", 60.0, 34.0)
    for set_piece in (True, False):
        ball = BallState(position=taker.position, velocity=Vec2(0.0, 0.0), holder="H", log=EventLog([]))
        players = _men(taker, mate)
        rivals = [p for p in players if p.team == "away"]
        match._execute(ball, taker, Action("pass", 1.0, mate), players, rivals, Vec2(PITCH_LENGTH_M, MID), rivals[0], 1.0, set_piece,
                       None, None, lost=False)
        assert ball.direct == (FREE_KICK if set_piece else None)


def test_a_touch_ends_the_direct_restart_and_the_deflected_shot(monkeypatch) -> None:
    monkeypatch.setattr(match, "attempt_control", lambda *a, **k: False)
    ball = _loose(60.0, 20.0, 10.0, direct=THROW_IN, deflected=("H", 0))
    assert _step_ball(ball, DT, _men(_p("A", 60.5, 20.1, "away")), 1.0) is None
    assert ball.last_toucher == "A" and ball.direct is None and ball.deflected is None


def test_own_goal_during_his_own_advantage_goes_back_to_the_foul() -> None:
    foul = FoulEvent(0.0, "away", "A", "H", 80.0, 20.0, 0.1, "avantage")
    ball = _loose(0.5, MID, -12.0, toucher="H")
    ball.advantage = (foul, 100.0)
    assert _run(ball, _men()) is None and ball.restart.kind == FREE_KICK and ball.restart.team == "home"
    scored = _loose(104.5, MID, 12.0, toucher="H")
    scored.advantage = (foul, 100.0)
    assert _run(scored, _men()) == "home"


def test_award_gives_the_restarts_the_laws_ask_for_a_refused_goal() -> None:
    assert award("but", Vec2(PITCH_LENGTH_M, MID), _p("H", 50, 34), _men(), 0.0).kind == GOAL_KICK
    assert award("but", Vec2(0.0, MID), _p("H", 50, 34), _men(), 0.0).kind == CORNER


def test_high_ball_that_only_comes_down_to_him_behind_the_line_is_not_played(monkeypatch) -> None:
    """Il est sous le ballon avant la ligne, mais le ballon ne descend à sa portée qu'après."""
    monkeypatch.setattr(match, "_jump_ceiling", lambda *a, **k: 2.6)
    played = []
    monkeypatch.setattr(match, "_head_instant", lambda player, ceiling, first_s, *a, **k: played.append(first_s) or first_s)
    ball, man = _loose(50.0, 0.4, 0.0, -6.0, z=3.0, vz=-4.6), _p("A", 50.0, 0.3, "away")  # sur la ligne à 0,067 s, à 2,6 m à 0,08 s
    assert _step_ball(ball, DT, _men(man), 1.0) is None
    assert played and 0.4 / 6.0 < played[0] < DT and ball.restart.kind == THROW_IN and ball.last_toucher == "H"


def test_chest_control_happens_before_the_line_or_not_at_all(monkeypatch) -> None:
    monkeypatch.setattr(match, "attempt_control", lambda *a, **k: True)
    monkeypatch.setattr(match, "_header_choice", lambda *a, **k: None)  # il laisse descendre le ballon
    monkeypatch.setattr(match, "_head_instant", lambda player, ceiling, first_s, *a, **k: first_s)
    for chest_s, holder in ((0.02, "A"), (0.08, None)):  # la ligne est franchie à 0,04 s
        monkeypatch.setattr(match, "_chest_instant", lambda *a, chest_s=chest_s, **k: chest_s)
        ball = _loose(50.0, 0.4, 0.0, -10.0, z=1.75, vz=-1.0)
        assert _step_ball(ball, DT, _men(_p("A", 50.0, 0.3, "away")), 1.0) is None
        assert ball.holder == holder and (ball.restart is None) == (holder is not None)


def test_aerial_foul_on_the_line_leaves_the_ball_inside_the_pitch(monkeypatch) -> None:
    monkeypatch.setattr(match, "_aerial_foul", lambda *a, **k: True)
    ball = _loose(50.0, 0.4, 0.0, -10.0, z=1.75, vz=-1.0)
    assert _step_ball(ball, DT, _men(_p("A", 50.0, 0.3, "away"), _p("H2", 50.3, 0.4)), 1.0) is None
    assert ball.position == Vec2(50.0, 0.0) and ball.last_toucher == "H"


def test_the_match_loop_gives_the_goal_to_the_shooter_once(monkeypatch) -> None:
    """Deux buts : tir contré qui entre (buteur posé par le ballon), puis but d'un joueur contre son camp."""
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    ticks = []

    def step(ball, dt, players, *a, **k):
        ticks.append(1)
        home, away = (next(p.name for p in players if p.team == t and p.poste != "GK") for t in ("home", "away"))
        ball.last_toucher = away
        if len(ticks) == 2:
            ball.goal_by = home
        return "home" if len(ticks) in (2, 4) else None

    monkeypatch.setattr(match, "_step_ball", step)
    goals = match.simulate_match(clubs[0], clubs[1], duration_minutes=0.02, tick_seconds=DT).goals
    assert len(goals) == 2 and goals[0].scorer != goals[0].last_toucher and not goals[0].own_goal
    assert goals[1].scorer == goals[1].last_toucher == goals[0].last_toucher and goals[1].own_goal
