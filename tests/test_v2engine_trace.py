"""Tests du lot rendu V2 (US-29, docs/PLAN_V2.md Phase 4) : buts horodatés dans la trace et route
API `/api/v2/matches`."""

from __future__ import annotations

import pytest
from fastapi import HTTPException

from api.routers.v2 import SimulateV2Request, create_match
from v2engine.trace import GoalEvent, MatchTrace


def test_record_goal_keeps_score_and_minute_of_each_goal() -> None:
    trace = MatchTrace(home="A", away="B", tick_seconds=1.0)
    trace.record_goal("home", 12.5)
    trace.record_goal("away", 80.0)
    assert (trace.home_goals, trace.away_goals) == (1, 1)
    assert trace.goals == [GoalEvent(minute=12.5, team="home"), GoalEvent(minute=80.0, team="away")]


def test_live_match_exposes_ticks_while_the_simulation_runs(monkeypatch) -> None:
    # Rejeu en direct : l'écran lit les images déjà calculées pendant que le calcul continue, puis le reste à la fin.
    import threading

    from api.routers import v2
    from v2engine.trace import BallSnapshot, PlayerSnapshot
    from v2engine.geometry import Vec2

    reached_two, may_finish = threading.Event(), threading.Event()

    def fake_simulate(home, away, **kwargs):
        trace = MatchTrace(home=home.name, away=away.name, tick_seconds=1.0)
        kwargs["on_start"](trace)
        for i in range(2):
            trace.record(float(i), [PlayerSnapshot("A", "home", "BU", Vec2(1.0, 2.0))], BallSnapshot(Vec2(1.0, 2.0), "A"))
        reached_two.set()
        may_finish.wait(5)
        trace.record_goal("home", 1.0)
        trace.record(2.0, [PlayerSnapshot("A", "home", "BU", Vec2(1.0, 2.0))], BallSnapshot(Vec2(1.0, 2.0)))
        return trace

    class _Club:
        def __init__(self, name):
            self.name = name

    monkeypatch.setattr(v2, "simulate_match", fake_simulate)
    monkeypatch.setattr(v2, "_find_club", lambda name: _Club(name))
    job_id = v2.start_match(SimulateV2Request(home="X", away="Y")).id
    assert reached_two.wait(5)

    partial = v2.match_progress(job_id, 0)
    assert not partial.done and len(partial.ticks) == 2 and partial.ticks[0].ball.holder == "A"
    assert partial.decisions == [] and partial.intentions == []

    may_finish.set()
    for _ in range(100):
        final = v2.match_progress(job_id, 2)
        if final.done:
            break
        threading.Event().wait(0.05)
    assert final.done and final.first_tick == 2 and len(final.ticks) == 1  # seulement les images nouvelles
    assert final.home_goals == 1 and final.ticks[0].ball.holder is None


def test_starting_a_new_live_match_cancels_the_previous_computation(monkeypatch) -> None:
    # Un seul écran : relancer un match arrête le calcul du précédent au lieu de les empiler (revue expert, réserve A2).
    import threading

    from api.routers import v2

    started = threading.Event()

    def endless_simulate(home, away, **kwargs):
        kwargs["on_start"](MatchTrace(home=home.name, away=away.name, tick_seconds=1.0))
        started.set()
        for i in range(10_000):
            kwargs["observer"](float(i), [], None, None)
            threading.Event().wait(0.01)
        raise AssertionError("calcul jamais annulé")

    class _Club:
        def __init__(self, name):
            self.name = name

    monkeypatch.setattr(v2, "simulate_match", endless_simulate)
    monkeypatch.setattr(v2, "_find_club", lambda name: _Club(name))
    first = v2.start_match(SimulateV2Request(home="X", away="Y")).id
    assert started.wait(5)
    v2.start_match(SimulateV2Request(home="X", away="Y"))
    for _ in range(100):
        progress = v2.match_progress(first, 0)
        if progress.done:
            break
        threading.Event().wait(0.05)
    assert progress.done and progress.error == "annulé"


def test_v2_match_route_rejects_unknown_club() -> None:
    with pytest.raises(HTTPException) as error:
        create_match(SimulateV2Request(home="Club inexistant", away="Autre inexistant"))
    assert error.value.status_code == 404


def test_numbered_lineup_keeper_first_then_bench_from_12() -> None:
    # Feuille de match V2 : gardien 1, onze numérotés 1 à 11, au plus 9 remplaçants dont un gardien, à partir de 12.
    from api.routers.v2 import numbered_lineup
    from ligue1sim.clubs import Club
    from ligue1sim.players import Player

    postes = ["GK"] * 3 + ["DC"] * 5 + ["LB", "RB"] * 2 + ["MC"] * 5 + ["MDC", "MOC"] * 2 + ["AG", "AD", "BU"] * 2
    players = [Player(prenom=f"p{i}", nom="", nationalite="France", age=25, poste=poste, note=60.0 + i % 7, club="T",
                      championnat="TEST") for i, poste in enumerate(postes)]
    lineup = numbered_lineup(Club(name="T", players=players))
    assert [p.number for p in lineup.starters] == list(range(1, 12))
    assert lineup.starters[0].poste == "GK"
    assert len(lineup.bench) == 9 and [p.number for p in lineup.bench] == list(range(12, 21))
    assert sum(p.poste == "GK" for p in lineup.bench) == 1
    assert not {p.name for p in lineup.bench} & {p.name for p in lineup.starters}


def test_lineup_route_gives_club_kit_colors() -> None:
    # Couleurs de maillot dans la feuille de match V2 (ticket v2-ecran-match/02) : le PSG a son kit dédié.
    from api.routers.v2 import club_lineup

    lineup = club_lineup("Paris Saint-Germain")
    # couleurs réelles extraites des packs de kits (chantier kits-maillots, KM-02), domicile et extérieur
    assert (lineup.color, lineup.secondary, lineup.known_kit) == ("#293657", "#7d2537", True)
    assert (lineup.away_color, lineup.away_secondary) == ("#f1f1f1", "#c51c1c")
    # les autres champs de la route sont inchangés : mêmes clés qu'avant, plus les couleurs
    assert set(lineup.model_dump()) == {"club", "formation", "coach", "starters", "bench", "color", "secondary", "known_kit",
                                        "away_color", "away_secondary"}
    assert lineup.club == "Paris Saint-Germain" and [p.number for p in lineup.starters] == list(range(1, 12))


def test_lineup_without_kit_falls_back_to_default_grey() -> None:
    # Club sans kit dédié : gris du kit par défaut, signalé par `known_kit` faux (ticket v2-ecran-match/02).
    from api.routers.v2 import numbered_lineup
    from ligue1sim.clubs import Club
    from ligue1sim.players import Player

    postes = ["GK"] * 2 + ["DC"] * 4 + ["LB", "RB"] + ["MC"] * 4 + ["AG", "AD", "BU"] * 2
    players = [Player(prenom=f"p{i}", nom="", nationalite="France", age=25, poste=poste, note=60.0, club="Sans kit",
                      championnat="TEST") for i, poste in enumerate(postes)]
    lineup = numbered_lineup(Club(name="Sans kit", players=players))
    assert (lineup.color, lineup.secondary, lineup.known_kit) == ("#6b7280", "#d1d5db", False)
    assert (lineup.away_color, lineup.away_secondary) == (None, None)


def test_lineup_route_rejects_unknown_club() -> None:
    from api.routers.v2 import club_lineup

    with pytest.raises(HTTPException) as error:
        club_lineup("Club inexistant")
    assert error.value.status_code == 404


def test_tick_out_serialises_ball_mode_and_dead_for_every_image() -> None:
    # Ticket v2-hauteur-ballon/01 (repris de v2-correctifs-ecran/02) : l'écran dessine le ballon aérien et le ballon mort.
    from api.routers.v2 import _tick_out
    from v2engine.geometry import Vec2
    from v2engine.trace import BallSnapshot, PlayerSnapshot, Tick

    players = (PlayerSnapshot(name="A", team="home", poste="GK", position=Vec2(1.0, 2.0)),)
    for ball, expected in [
        (BallSnapshot(Vec2(10.0, 20.0)), ("sol", False)),
        (BallSnapshot(Vec2(10.0, 20.0), mode="aérien"), ("aérien", False)),
        (BallSnapshot(Vec2(10.0, 20.0), mode="sol", dead=True), ("sol", True)),
    ]:
        out = _tick_out(Tick(minute=1.0, players=players, ball=ball)).ball
        assert (out.mode, out.dead) == expected
        assert (out.x, out.y) == (10.0, 20.0)


def test_ball_height_is_sent_to_the_screen_to_the_centimetre() -> None:
    # Ticket v2-hauteur-ballon/02b1 : l'API transmet la hauteur du bas du ballon (images et piste), au centimètre, pour
    # que l'écran dessine sa taille et son ombre ; aucun autre champ ne change.
    from api.routers.v2 import _ball_track_out, _tick_out
    from v2engine.geometry import Vec2
    from v2engine.trace import BallPoint, BallSnapshot, PlayerSnapshot, Tick

    players = (PlayerSnapshot(name="A", team="home", poste="GK", position=Vec2(1.0, 2.0)),)
    for z, expected in [(0.0, 0.0), (12.3456, 12.35), (0.004, 0.0)]:
        out = _tick_out(Tick(minute=1.0, players=players, ball=BallSnapshot(Vec2(10.0, 20.0), mode="aérien", z=z))).ball
        assert out.z == expected
        assert (out.x, out.y, out.mode, out.dead, out.holder) == (10.0, 20.0, "aérien", False, None)
        point = _ball_track_out([BallPoint(minute=1.0, position=Vec2(10.0, 20.0), mode="aérien", z=z)])[0]
        assert point.z == expected
        assert (point.minute, point.x, point.y, point.mode, point.dead, point.holder) == (1.0, 10.0, 20.0, "aérien", False, None)
    assert BallSnapshot(Vec2(0.0, 0.0)).z == 0.0 and _tick_out(Tick(minute=0.0, players=players, ball=BallSnapshot(Vec2(0.0, 0.0)))).ball.z == 0.0


def test_ball_track_has_one_point_per_engine_step_matching_the_images() -> None:
    # Ticket v2-correctifs-ecran/04a : la piste du ballon suit chaque pas du moteur (0,1 s), les images des joueurs une
    # sur `record_every` ; un point de la piste et l'image du même pas portent le même ballon.
    import random

    from ligue1sim.clubs import load_clubs
    from ligue1sim.season import CLUBS_PATH
    from v2engine.match import TICK_SECONDS, simulate_match

    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    random.seed(20260923)
    trace = simulate_match(clubs[0], clubs[1], duration_minutes=2.0, record_every=5)
    track = trace.ball_track
    assert trace.tick_seconds == pytest.approx(0.5)
    assert len(track) > 2 * 60 / TICK_SECONDS - 1  # la 2e période, temps additionnel compris, va au bout
    steps_s = [(b.minute - a.minute) * 60.0 for a, b in zip(track, track[1:])]
    assert max(steps_s) == pytest.approx(TICK_SECONDS) and min(steps_s) == pytest.approx(TICK_SECONDS)
    assert len(trace.ticks) == (len(track) + 4) // 5
    for k, tick in enumerate(trace.ticks):
        point = track[5 * k]
        assert (point.minute, point.position, point.mode, point.holder, point.dead, point.z) == (
            tick.minute, tick.ball.position, tick.ball.mode, tick.ball.holder, tick.ball.dead, tick.ball.z)


def test_live_match_sends_the_ball_track_in_slices_without_gap_or_duplicate(monkeypatch) -> None:
    # Ticket v2-correctifs-ecran/04a : l'écran relit la piste du ballon avec son propre curseur (`from_ball`) ; mises bout
    # à bout, les tranches redonnent la piste entière, quel que soit le moment où le calcul en est.
    import threading

    from api.routers import v2
    from v2engine.geometry import Vec2
    from v2engine.trace import BallSnapshot, PlayerSnapshot

    step, may_go = threading.Event(), threading.Event()

    def fake_simulate(home, away, **kwargs):
        trace = MatchTrace(home=home.name, away=away.name, tick_seconds=0.5)
        kwargs["on_start"](trace)
        for i in range(23):
            minute = i * 0.1 / 60.0
            trace.record_ball(minute, Vec2(float(i), 1.0), "sol", None)
            if i % 5 == 0:
                trace.record(minute, [PlayerSnapshot("A", "home", "BU", Vec2(1.0, 2.0))], BallSnapshot(Vec2(float(i), 1.0)))
            if i in (3, 11):  # le calcul s'arrête entre deux images, au milieu d'une tranche de ballon
                step.set()
                may_go.wait(5)
                may_go.clear()
        return trace

    class _Club:
        def __init__(self, name):
            self.name = name

    monkeypatch.setattr(v2, "simulate_match", fake_simulate)
    monkeypatch.setattr(v2, "_find_club", lambda name: _Club(name))
    job_id = v2.start_match(SimulateV2Request(home="X", away="Y")).id
    ticks, track = [], []
    for _ in range(200):
        if step.is_set():
            step.clear()
            progress = v2.match_progress(job_id, len(ticks), len(track))
            assert progress.first_ball == len(track)
            ticks += progress.ticks
            track += progress.ball_track
            may_go.set()
        else:
            progress = v2.match_progress(job_id, len(ticks), len(track))
            ticks += progress.ticks
            track += progress.ball_track
            if progress.done:
                break
        threading.Event().wait(0.02)
    assert progress.done and progress.tick_seconds == 0.5
    assert [b.x for b in track] == [float(i) for i in range(23)]
    assert [t.minute for t in ticks] == [i * 0.1 / 60.0 for i in range(0, 23, 5)]


def test_live_match_sends_the_events_in_slices_without_gap_or_duplicate(monkeypatch) -> None:
    # Ticket v2-ecran-match/18 : le journal des événements (tirs, arrêts, fautes, corners…) part pendant le calcul, avec
    # son propre curseur (`from_event`), pour les statistiques de l'écran en direct ; mises bout à bout, les tranches
    # redonnent le journal entier, causes comprises.
    import threading

    from api.routers import v2
    from v2engine.geometry import Vec2
    from v2engine.trace import BallSnapshot, EventLog, PlayerSnapshot

    step, may_go = threading.Event(), threading.Event()
    kinds = ["remise", "passe", "tir", "arrêt", "remise", "faute", "remise", "passe", "tir", "but", "hors-jeu"]

    def fake_simulate(home, away, **kwargs):
        trace = MatchTrace(home=home.name, away=away.name, tick_seconds=0.5)
        kwargs["on_start"](trace)
        log = EventLog(trace.events)
        for i, kind in enumerate(kinds):
            minute = i * 0.5
            log.add(minute, kind, "home" if i % 2 else "away", f"J{i}", detail="corner" if i == 6 else None,
                    start=(i == 0))
            trace.record(minute, [PlayerSnapshot("A", "home", "BU", Vec2(1.0, 2.0))], BallSnapshot(Vec2(1.0, 2.0)))
            if i in (2, 7):  # le calcul s'arrête au milieu du journal
                step.set()
                may_go.wait(5)
                may_go.clear()
        return trace

    class _Club:
        def __init__(self, name):
            self.name = name

    monkeypatch.setattr(v2, "simulate_match", fake_simulate)
    monkeypatch.setattr(v2, "_find_club", lambda name: _Club(name))
    job_id = v2.start_match(SimulateV2Request(home="X", away="Y")).id
    events, partial_seen = [], False
    for _ in range(200):
        paused = step.is_set()
        progress = v2.match_progress(job_id, 0, 0, len(events))
        assert progress.first_event == len(events)
        if paused and not progress.done:
            partial_seen = partial_seen or bool(progress.events)
        events += progress.events
        if paused:
            step.clear()
            may_go.set()
        if progress.done:
            break
        threading.Event().wait(0.02)
    assert progress.done and partial_seen  # des événements sont bien partis avant la fin du calcul
    assert [e.id for e in events] == list(range(len(kinds)))
    assert [e.kind for e in events] == kinds
    assert [e.minute for e in events] == [i * 0.5 for i in range(len(kinds))]
    assert events[0].cause is None and all(e.cause == e.id - 1 for e in events[1:])
    assert events[6].detail == "corner"
    # dernière lecture, une fois tout reçu : plus rien de neuf
    assert v2.match_progress(job_id, 0, 0, len(events)).events == []


def test_ball_track_out_rounds_for_a_lighter_response() -> None:
    from api.routers.v2 import _ball_track_out
    from v2engine.geometry import Vec2
    from v2engine.trace import BallPoint

    out = _ball_track_out([BallPoint(minute=1 / 600, position=Vec2(52.123456, 3.987654), mode="aérien", holder="A",
                                     dead=True, z=1.23456, lead=Vec2(0.876543, -0.123456))])
    # hauteur au centimètre (ticket v2-hauteur-ballon/02b1) ; écart au porteur au centimètre (lot v2-realisme/L17)
    assert out[0].model_dump() == {"minute": 0.00167, "x": 52.12, "y": 3.99, "mode": "aérien", "holder": "A", "dead": True,
                                   "z": 1.23, "lx": 0.88, "ly": -0.12}
    free = _ball_track_out([BallPoint(minute=0.0, position=Vec2(1.0, 2.0))])[0]
    assert (free.lx, free.ly) == (0.0, 0.0)  # ballon libre : aucun écart


def test_api_records_two_images_per_second() -> None:
    from api.routers import v2

    assert v2._RECORD_EVERY == 5 and v2._TICK_SECONDS * v2._RECORD_EVERY == pytest.approx(0.5)


def test_tick_out_rounds_positions_to_the_centimetre() -> None:
    # Ticket v2-correctifs-ecran/04a : à 2 images par seconde, la réponse d'un match reste sous 40 Mo brut.
    from api.routers.v2 import _tick_out
    from v2engine.geometry import Vec2
    from v2engine.trace import BallSnapshot, PlayerSnapshot, Tick

    tick = Tick(minute=1.0, players=(PlayerSnapshot("A", "home", "GK", Vec2(1.23456, 2.34567)),),
                ball=BallSnapshot(Vec2(10.987654, 20.0)))
    out = _tick_out(tick)
    assert (out.players[0].x, out.players[0].y, out.ball.x, out.ball.y) == (1.23, 2.35, 10.99, 20.0)


def test_lineup_route_gives_each_player_the_style_the_engine_plays() -> None:
    # Chantier v2-styles-joueurs, ticket 03 : même fonction et même poste que `match._build_players`.
    from api.routers.v2 import _find_club, club_lineup
    from ligue1sim.lineup import bench, pick_best_formation
    from v2engine.style_joueur import player_style

    lineup = club_lineup("Paris Saint-Germain")
    club = _find_club("Paris Saint-Germain")
    xi = pick_best_formation(club)
    by_name = {p.name: p for p in xi.players + bench(club, xi)}
    for out in lineup.starters + lineup.bench:
        attendu = player_style(by_name[out.name], out.poste)
        assert out.style == attendu.style and out.style
        assert out.style_raisons == list(attendu.raisons)
    assert lineup.starters[0].style == "gardien" and lineup.starters[0].style_raisons == []
