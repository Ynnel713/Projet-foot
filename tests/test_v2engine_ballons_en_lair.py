"""Lot `format-court/03d` : passe lobée par-dessus une ligne fermée, ballon piqué dans la course, retombée jugée selon la gêne du
receveur, durée de vol d'un ballon en l'air."""

from __future__ import annotations

import pytest

from scripts import v2_indicators
from tests.scenes import player
from v2engine import decision, match, possession, shooting
from v2engine.ball_state import BallState
from v2engine.decision import LOB_MIN_M, THROUGH_RACE_MARGIN_S, Action, evaluate_options, through_spot
from v2engine.geometry import Vec2
from v2engine.movement import accel_tau_s, max_speed_mps, time_to_cover_s
from v2engine.possession import IDEAL_ARRIVAL_MPS, LOB_ERROR_FACTOR, THROUGH_ERROR_FACTOR, pass_error_sigmas, pass_travel_s, pressure
from v2engine.trace import PASSE, EventLog

GOAL = Vec2(105.0, 34.0)
BACK = [player("K", "away", 103.0, 34.0, "GK"), player("F", "away", 95.0, 5.0, "DC")]  # personne n'est hors-jeu


def _options(holder, mates, rivals, **fields):
    return evaluate_options(holder, [holder, *mates, *rivals], GOAL, None, **fields)


def _lobs(options):
    return [o for o in options if o.lob]


def test_he_lifts_the_ball_over_someone_and_plays_on_the_ground_when_the_lane_is_open() -> None:
    """Aucun seuil : la lobée vers un partenaire vu est toujours pesée ; moins précise, elle ne gagne que par-dessus quelqu'un."""
    holder, mate = player("H", "home", 40.0, 34.0, "MC"), player("M", "home", 62.0, 34.0, "MC")
    for rivals, lifted in ((BACK, False), ([*BACK, player("X", "away", 51.0, 34.0, "MC")], True)):
        options = _options(holder, [mate], rivals)
        [lob] = _lobs(options)
        ground = next(o for o in options if o.kind == "pass" and not o.lofted)
        assert lob.lofted and not lob.cross and lob.target.name == "M" and (lob.value > ground.value) is lifted


def test_a_lifted_ball_is_less_precise_and_the_passer_knows_it() -> None:
    """Écarts élargis de `LOB_ERROR_FACTOR` (propriétaire, 01/01/2027, DEC-393), d'autant plus pour un ballon piqué dans la course ; un centre garde les
    siens. Un bon passeur lève nettement mieux le ballon, et le sait."""
    mate, rivals = player("M", "home", 66.0, 34.0, "MC"), [*BACK, player("X", "away", 51.0, 34.0, "MC")]
    holder = player("H", "home", 40.0, 34.0, "MC")
    plain = pass_error_sigmas(holder, mate, [])
    assert LOB_ERROR_FACTOR == 2.6
    for fields, factor in ((dict(lofted=True), LOB_ERROR_FACTOR), (dict(lofted=True, through=True), LOB_ERROR_FACTOR * THROUGH_ERROR_FACTOR),
                           (dict(lofted=True, cross=True), 1.0)):
        assert pass_error_sigmas(holder, mate, [], **fields) == pytest.approx([sigma * factor for sigma in plain])
    values = [_lobs(_options(player("H", "home", 40.0, 34.0, "MC", Passing=note), [mate], rivals))[0].value for note in (11, 55, 99)]
    assert values[0] < values[1] < values[2] and values[2] - values[0] > 0.1 * values[2]


def test_no_lob_first_time_to_the_keeper_too_close_or_offside() -> None:
    holder, cutter = player("H", "home", 40.0, 34.0, "MC"), player("X", "away", 47.0, 34.0, "MC")
    near = player("M", "home", 40.0 + LOB_MIN_M - 0.5, 34.0, "MC")
    assert not _lobs(_options(holder, [near], [cutter]))
    far = player("M", "home", 40.0 + LOB_MIN_M + 0.5, 34.0, "MC")
    assert _lobs(_options(holder, [far], [cutter])) and not _lobs(_options(holder, [far], [cutter], one_touch=True))
    keeper, behind = player("G", "home", 15.0, 34.0, "GK"), player("X", "away", 28.0, 34.0, "BU")
    assert not _lobs(_options(holder, [keeper], [behind]))
    ahead, last = player("M", "home", 64.0, 34.0, "BU"), player("L", "away", 57.0, 20.0, "DC")
    goalkeeper = BACK[0]
    assert _lobs(_options(holder, [ahead], [*BACK, cutter]))
    assert not _lobs(_options(holder, [ahead], [goalkeeper, last, cutter]))  # hors-jeu évident


def test_the_landing_is_judged_on_who_will_be_there_when_the_ball_falls(monkeypatch) -> None:
    """Un adversaire encore à 9 m du receveur au départ du ballon sera sur lui à la retombée : il garde moins souvent le ballon. La
    gêne n'est comptée qu'une fois : elle est déjà dans la part gardée, mesurée 3 s après la réception."""
    for precise, missed in (decision.AERIAL_WON, decision.AERIAL_MISSED):
        assert 0.0 < missed < precise < 1.0
    assert all(won > lost for won, lost in zip(decision.AERIAL_WON, decision.AERIAL_MISSED))  # précise, mieux gardée
    holder, mate = player("H", "home", 40.0, 34.0, "MC"), player("M", "home", 70.0, 34.0, "MC")

    def value(gap: float) -> float:
        return _lobs(_options(holder, [mate], [BACK[0], player("D", "away", 70.0 + gap, 34.0, "DC")]))[0].value
    assert pressure(mate, [player("D", "away", 79.0, 34.0, "DC")]) == 0.0
    assert value(1.0) < value(9.0) - 1e-4 < value(25.0) - 2e-4
    before = value(1.0)
    monkeypatch.setattr(decision, "PRESSURE_KEEP_SHARE", 0.9)
    assert value(1.0) == before


def test_he_chooses_the_lob_on_what_he_perceives_and_the_journal_keeps_the_real_value() -> None:
    holder, mate = player("H", "home", 40.0, 34.0, "MC"), player("M", "home", 62.0, 34.0, "MC")
    cutter, marker = player("X", "away", 51.0, 34.0, "MC"), player("D", "away", 63.0, 34.0, "DC")
    believed = player("D", "away", 90.0, 34.0, "DC")  # il croit son partenaire seul
    [lob] = _lobs(_options(holder, [mate], [*BACK, cutter, marker], seen_opponents=[*BACK, cutter, believed]))
    assert lob.seen_value > lob.value
    [seen] = _lobs(_options(holder, [mate], [*BACK, cutter, marker]))
    assert seen.seen_value is None and seen.value == pytest.approx(lob.value)


def test_a_ball_in_the_air_arrives_sooner_than_one_on_the_ground() -> None:
    for distance in (15.0, 25.0, 40.0):
        assert 0.8 < pass_travel_s(distance, lofted=True) / pass_travel_s(distance) < 0.95


def test_the_chip_waits_for_the_runner_farther_than_the_ground_pass_and_lands_softly() -> None:
    holder = player("H", "home", 50.0, 34.0, "MC")
    runner = player("R", "home", 64.0, 40.0, "BU", Pace=70, Acceleration=70)
    runner.velocity = Vec2(6.0, 0.0)
    ground, chip = (through_spot(holder, runner, [], GOAL, None, 66.0, lofted=lofted) for lofted in (False, True))
    assert chip[1] == IDEAL_ARRIVAL_MPS < ground[1]
    assert chip[0].x > ground[0].x + 0.5  # il retombe plus loin devant lui
    for spot, arrival, lofted in ((*ground, False), (*chip, True)):  # le ballon arrive avec lui ou juste avant
        assert spot.x > 66.0
        flight = pass_travel_s(holder.position.distance_to(spot), arrival_mps=arrival, lofted=lofted)
        assert through_spot(holder, runner, [player("D", "away", spot.x, spot.y, "DC")], GOAL, None, 66.0, lofted=lofted) is None
        assert flight + THROUGH_RACE_MARGIN_S < 5.0


@pytest.mark.parametrize("fields, label", [(dict(lob=True), match.PASSE_LOBEE), (dict(through=True), match.BALLON_PIQUE),
                                           (dict(), match.RELANCE_LONGUE), (dict(cross=True), match.CENTRE)])
def test_each_lifted_ball_flies_and_is_named_in_the_log(monkeypatch, fields, label) -> None:
    monkeypatch.setattr("v2engine.flux.PASSE.gauss", lambda mu, sigma: 0.0)
    holder, mate = player("H", "home", 40.0, 34.0, "MC"), player("M", "home", 65.0, 34.0, "MC")
    ball = BallState(position=holder.position, velocity=Vec2(0.0, 0.0), holder=holder.name)
    ball.log = EventLog([])
    match._execute(ball, holder, Action("pass", 1.0, mate, lofted=True, **fields), [holder, mate], [], GOAL, None, 0.0, False, None, None, False)
    assert ball.log.events[-1].detail == label and ball.vz > 3.0


def test_the_chip_falls_where_the_runner_arrives_with_it() -> None:
    """Premier mètre de sa course où le ballon, en vol, arrive avec lui : ni avant (il passerait devant), ni plus loin."""
    holder, runner = player("H", "home", 50.0, 34.0, "MC"), player("R", "home", 64.0, 40.0, "BU", Pace=70, Acceleration=70)
    runner.velocity = Vec2(6.0, 0.0)
    spot, arrival = through_spot(holder, runner, [], GOAL, None, 64.0, lofted=True)

    def late_s(point: Vec2) -> float:  # retard du ballon sur le coureur
        run = time_to_cover_s(6.0, max_speed_mps(70.0), accel_tau_s(70.0), runner.position.distance_to(point))
        return pass_travel_s(holder.position.distance_to(point), arrival_mps=arrival, lofted=True) - run
    assert late_s(spot) <= 0.0 < late_s(Vec2(spot.x - 1.0, spot.y))


def test_a_run_in_behind_can_be_chipped_over_the_defence(monkeypatch) -> None:
    monkeypatch.setattr("v2engine.flux.DECISION.random", lambda: 0.0)  # il voit l'appel
    holder, runner = player("H", "home", 50.0, 34.0, "MC", Vision=90, Passing=90), player("R", "home", 66.0, 36.0, "BU", Pace=90, Acceleration=90)
    runner.velocity = Vec2(7.0, 0.0)
    rivals = [BACK[0], player("D1", "away", 67.0, 28.0, "DC"), player("D2", "away", 60.0, 34.6, "MC")]
    options = _options(holder, [runner], rivals, deep_runners={"R"})
    chips = [o for o in options if o.through and o.lofted]
    assert len(chips) == 1 and chips[0].target is not None and chips[0].spot.x > 67.0
    # un bon passeur seulement : un passeur moyen garde le ballon au sol depuis le `format-court/1.04`
    ground = [o for o in options if o.through and not o.lofted and not o.anticipation]
    assert all(chips[0].value > o.value for o in ground)  # un adversaire ferme la passe au sol


def test_a_long_goal_kick_or_a_cross_is_not_offered_twice() -> None:
    builder, striker = player("B", "home", 20.0, 34.0, "DC"), player("S", "home", 55.0, 34.0, "BU")
    rivals = [*BACK, player("X", "away", 40.0, 34.0, "MC"), player("D", "away", 57.0, 34.0, "DC")]
    lofted = [o for o in _options(builder, [striker], rivals, build_up=True) if o.lofted]
    assert len(lofted) == 1 and not lofted[0].lob
    winger, box = player("W", "home", 92.0, 8.0, "AD"), player("S", "home", 96.0, 33.0, "BU")
    rivals = [*BACK[:1], player("D", "away", 94.5, 20.0, "DC"), player("L", "away", 99.0, 40.0, "DC"), player("M", "away", 98.5, 30.0, "DC")]
    lofted = [o for o in _options(winger, [box], rivals) if o.lofted]
    assert len(lofted) == 1 and lofted[0].cross


def test_a_lifted_ball_is_aimed_at_where_the_receiver_will_be_when_it_lands(monkeypatch) -> None:
    monkeypatch.setattr("v2engine.flux.PASSE.gauss", lambda mu, sigma: 0.0)
    passer, mate = player("H", "home", 40.0, 34.0, "MC"), player("M", "home", 60.0, 20.0, "MC")
    mate.velocity = Vec2(0.0, 5.0)
    low, high = (possession.pass_aim(passer, mate, [], lofted=lofted) for lofted in (False, True))
    assert mate.position.y < high.y < low.y - 0.3  # le vol est plus court : moins d'avance


def test_no_chip_closer_than_the_shortest_lifted_ball(monkeypatch) -> None:
    monkeypatch.setattr("v2engine.flux.DECISION.random", lambda: 0.0)
    runner = player("R", "home", 66.0, 36.0, "BU", Pace=90, Acceleration=90)
    runner.velocity = Vec2(7.0, 0.0)
    rivals = [BACK[0], player("D1", "away", 67.0, 28.0, "DC")]
    holder = player("H", "home", 58.0, 34.0, "MC", Vision=90)

    def chips():
        return [o for o in _options(holder, [runner], rivals, deep_runners={"R"}) if o.through and o.lofted]
    [chip] = chips()
    length = holder.position.distance_to(chip.spot)
    for limit, offered in ((length - 0.1, 1), (length + 0.1, 0)):
        monkeypatch.setattr(decision, "LOB_MIN_M", limit)
        assert len(chips()) == offered


def test_the_keeper_falls_back_only_on_balls_above_his_hands(monkeypatch) -> None:
    """Vu du tireur, un gardien qui recule instantanément récupère les ballons plus hauts que ses mains, et eux seuls : la même part du
    but sur toute sa portée. Ceux qui passent trop loin de côté restent des buts."""
    shooter, keeper = player("S", "home", 79.0, 34.0, "BU"), player("K", "away", 101.0, 34.0, "GK")

    def above() -> list[float]:
        return sorted({round(part, 6) for _, _, part in shooting._goal_angles(shooter, GOAL, keeper, 0.05)[1]})
    monkeypatch.setattr(shooting, "keeper_return_s", lambda who, depth: 1e9)
    near, far = above()
    monkeypatch.setattr(shooting, "keeper_return_s", lambda who, depth: 0.0)
    near_back, far_back = above()
    assert 0.0 < near < far and near_back == 0.0 and far_back == pytest.approx(far - near, abs=1e-5)


def test_a_chip_is_judged_riskier_than_a_lob_to_the_same_spot(monkeypatch) -> None:
    """Même point, même défense : dans la course, il est moins précis (`THROUGH_ERROR_FACTOR`, comme à l'exécution) et file après sa chute
    (`CHIP_KEPT`) ; chaque effet est vu seul."""
    holder, mate = player("H", "home", 40.0, 34.0, "MC"), player("M", "home", 66.0, 34.0, "MC")
    args = (holder, mate, BACK, [], "home", None, 0.0, None, 0.0, 0.0, 0.0, 0.0, False)

    def gap() -> float:
        lob, chip = (decision._pass_option(*args, lofted=True, through=through).value for through in (False, True))
        return lob - chip
    assert gap() > 1e-4
    monkeypatch.setattr(decision, "CHIP_KEPT", 1.0)
    precision = gap()
    assert precision > 1e-5
    monkeypatch.setattr(decision, "CHIP_KEPT", 0.5)
    monkeypatch.setattr(possession, "THROUGH_ERROR_FACTOR", 1.0)
    assert gap() > precision


def test_half_a_marker_at_the_landing_counts_for_a_quarter(monkeypatch) -> None:
    """La gêne à la retombée compte au carré (`03d-loi.log`) : à moitié gêné, il garde presque autant de ballons que libre."""
    holder, mate = player("H", "home", 40.0, 34.0, "MC"), player("M", "home", 66.0, 34.0, "MC")
    args = (holder, mate, BACK, [], "home", None, 0.0, None, 0.0, 0.0, 0.0, 0.0, False)
    monkeypatch.setattr(decision, "pressure_on_arrival", lambda *_: 0.5)
    half = decision._pass_option(*args, lofted=True).value
    for name in ("AERIAL_WON", "AERIAL_MISSED"):
        free, tight = getattr(decision, name)
        monkeypatch.setattr(decision, name, (free - (free - tight) / 4.0,) * 2)
    assert half == pytest.approx(decision._pass_option(*args, lofted=True).value)


@pytest.mark.parametrize("detail, anticipated", [(match.PASSE_EN_PROFONDEUR, 0), (match.BALLON_PIQUE, 0), (match.PASSE_D_ANTICIPATION, 1)])
def test_a_chip_counts_as_a_through_ball_not_as_an_anticipated_pass(detail, anticipated) -> None:
    collector, events = v2_indicators.Collector(), []
    log = EventLog(events)
    log.add(1.0, PASSE, "home", "H", detail=detail, other="R")
    log.add(1.1, PASSE, "home", "R", other="H")
    collector.on_events(events)
    assert collector.count["passes en profondeur jouées"] == 1
    assert collector.count["passes d'anticipation"] == anticipated


def test_an_extreme_draw_never_sends_the_pass_behind_the_passer(monkeypatch) -> None:
    """`format-court/1.04` : mauvais passeur au contact, ballon levé, tirage de longueur extrême : au pire dans ses pieds."""
    draws = iter((0.0, -9.0))  # direction, puis longueur : seule la longueur est extrême
    monkeypatch.setattr("v2engine.flux.PASSE.gauss", lambda mu, sigma: next(draws) * sigma)
    passer, mate = player("H", "home", 40.0, 34.0, "MC", Passing=11, Composure=11), player("M", "home", 60.0, 34.0, "MC")
    rival = player("X", "away", 40.3, 34.0, "MC")
    assert pass_error_sigmas(passer, mate, [rival], lofted=True)[1] > 1.0 / 3.0  # sans plancher, le ballon partirait derrière lui
    velocity, aim = possession.pass_launch(passer, mate, [rival], lofted=True)
    assert (aim.x, aim.y) == (40.0, 34.0) and velocity.length() == 0.0
