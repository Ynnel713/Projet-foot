"""Appels dans la surface nourris par les attributs (ticket v2-realisme/31d) : Anticipation (lire que le centre devient
probable), Off the Ball (moment et zone de l'appel), Work Rate (reprise après une course déjà faite)."""

from __future__ import annotations

from dataclasses import replace

from v2engine import attaque_surface, cerveau
from v2engine.attaque_surface import (STAGING_M, repeat_probability, select_box_attackers, staging_spot,
                                      timing_probability, zone_read_probability, zone_spot)
from v2engine.ball_state import BallState
from v2engine.flux import seed_streams
from v2engine.geometry import Vec2
from v2engine.off_ball import DEEP_RUN_INTENSITY, SUPPORT_RUN_INTENSITY, run_intensity
from v2engine.situation import DERNIER_TIERS

from tests.scenes import Scene, player, run, seed_scene


def _team(**attrs: int) -> list:
    """Le domicile attaque vers x = 105 ; l'ailier droit AD porte le ballon dans la zone de centre (y = 6)."""
    home = [player("AD", x=92.0, y=6.0, poste="AD"), player("BU", x=80.0, y=34.0, poste="BU", **attrs),
            player("AG", x=80.0, y=58.0, poste="AG", **attrs), player("MOC", x=75.0, y=40.0, poste="MOC", **attrs),
            player("DC", x=45.0, y=34.0, poste="DC"), player("GK", x=5.0, y=34.0, poste="GK")]
    away = [player("D0", "away", x=97.0, y=30.0, poste="DC"), player("D1", "away", x=95.0, y=40.0, poste="DC"),
            player("G", "away", x=103.0, y=34.0, poste="GK")]
    return home + away


def _ball(**changes) -> BallState:
    return replace(BallState(position=Vec2(92.0, 6.0), velocity=Vec2(0.0, 0.0), holder="AD"), **changes)


def test_attribute_curves_rise_from_11_to_99() -> None:
    for curve in (timing_probability, zone_read_probability, repeat_probability):
        low, mid, high = curve(11), curve(55), curve(99)
        assert low < mid < high
    assert round(timing_probability(11), 2) == 0.2 and round(timing_probability(99), 2) == 0.9
    assert round(zone_read_probability(11), 2) == 0.15 and round(zone_read_probability(99), 2) == 0.85
    assert round(repeat_probability(11), 2) == 0.5 and round(repeat_probability(99), 2) == 0.95


def _first_run_s(anticipation: int) -> float:
    """Instant où l'avant-centre désigné prend « attaque de la surface » (Off the Ball fixé à 55)."""
    players = _team(Anticipation=anticipation, Off_the_Ball=55)
    ball = _ball()
    for i in range(30):
        now = 60.0 + i * 0.05
        ball.box_attack = select_box_attackers(ball, players, now)
        bu = next(p for p in players if p.name == "BU")
        if cerveau.think(bu, ball, players, now / 60.0, {}, DERNIER_TIERS).role == cerveau.ATTAQUE_SURFACE:
            return now - 60.0
    return float("inf")


def test_anticipation_reads_the_cross_coming_and_starts_earlier() -> None:
    # le délai de réaction (Anticipation) remplace le délai d'appel d'Off the Ball pour ce rôle
    seed_streams(3)
    fast = _first_run_s(99)
    seed_streams(3)
    slow = _first_run_s(11)
    assert fast < slow and slow - fast >= 0.4  # 99 -> 0,4 s ; 11 -> 1,0 s


def test_a_timed_run_waits_back_then_attacks_the_zone_launched(monkeypatch) -> None:
    monkeypatch.setattr(attaque_surface, "timing_probability", lambda note: 1.0)
    monkeypatch.setattr(attaque_surface, "zone_read_probability", lambda note: 0.0)
    monkeypatch.setattr(cerveau, "respects_the_line", lambda p: False)  # la ligne ne déplace pas la cible ici
    players = _team()
    for p in players:  # le centreur conduit vers la zone de centre, à 12 m d'elle : le centre n'arrive pas encore
        if p.name == "AD":
            p.position = Vec2(63.0, 6.0)
    ball = _ball(position=Vec2(63.0, 6.0), dribble=("AD", Vec2(80.0, 6.0)))
    ball.box_attack = select_box_attackers(ball, players, 0.0)
    bu = next(p for p in players if p.name == "BU")
    spot = zone_spot("home", ball.box_attack["BU"].zone, -1.0)

    def decide():
        return cerveau.decide(bu, cerveau.ATTAQUE_SURFACE, ball, cerveau.perceive(bu, ball, players), players, 1.0, {},
                              DERNIER_TIERS)

    waiting = decide()
    assert waiting.target == staging_spot("home", spot) and waiting.target.x == spot.x - STAGING_M
    assert waiting.intensity == SUPPORT_RUN_INTENSITY and "il règle sa course" in waiting.reason
    ad = next(p for p in players if p.name == "AD")
    ad.position = ball.position = Vec2(88.0, 6.0)  # le centreur entre dans la zone : le centre arrive
    ball.receiving = True  # même pendant sa réception
    launched = decide()
    assert launched.target == spot and launched.intensity == DEEP_RUN_INTENSITY
    # sans réglage de course, il va droit à sa zone, à l'intensité de l'appel
    monkeypatch.setattr(attaque_surface, "timing_probability", lambda note: 0.0)
    ball.box_attack, ball.box_triggers, ball.box_runs = {}, {}, {}
    ad.position = ball.position = Vec2(63.0, 6.0)
    ball.box_attack = select_box_attackers(ball, players, 5.0)
    direct = decide()
    assert direct.target == spot and direct.intensity == SUPPORT_RUN_INTENSITY


def test_off_the_ball_picks_the_free_zone_rather_than_the_default_one(monkeypatch) -> None:
    # un défenseur posté au premier poteau : l'avant-centre qui lit le jeu prend une zone libre
    players = _team() + [player("D2", "away", x=101.0, y=31.0, poste="DC")]
    monkeypatch.setattr(attaque_surface, "zone_read_probability", lambda note: 1.0)
    reading = select_box_attackers(_ball(), players, 0.0)
    assert reading["BU"].zone != "premier poteau"
    monkeypatch.setattr(attaque_surface, "zone_read_probability", lambda note: 0.0)
    assert select_box_attackers(_ball(), players, 0.0)["BU"].zone == "premier poteau"  # zone par défaut


def _free_zone_share(off_the_ball: int, draws: int = 200) -> float:
    players = [p for p in _team(Off_the_Ball=off_the_ball)] + [player("D2", "away", x=101.0, y=31.0, poste="DC")]
    seed_streams(11)
    return sum(select_box_attackers(_ball(), players, 0.0)["BU"].zone != "premier poteau"
               for _ in range(draws)) / draws


def test_off_the_ball_99_reads_the_free_zone_far_more_often_than_11() -> None:
    high, low = _free_zone_share(99), _free_zone_share(11)
    assert high > 0.7 and low < 0.3


def _repeat_share(work_rate: int, draws: int = 200) -> float:
    """Part des déclenchements où l'avant-centre, désigné 5 s plus tôt, repart (Work Rate)."""
    players = _team(Work_Rate=work_rate)
    seed_streams(5)
    again = 0
    for _ in range(draws):
        ball = _ball()
        ball.box_runs["BU"] = 0.0  # course déjà faite il y a 5 s
        again += "BU" in select_box_attackers(ball, players, 5.0)
    return again / draws


def test_work_rate_99_runs_again_more_often_and_the_number_is_kept() -> None:
    high, low = _repeat_share(99), _repeat_share(11)
    assert high > 0.85 and low < 0.65 and high - low > 0.3
    # sans course récente : pas de tirage, il repart toujours ; le nombre de désignés reste le même
    players = _team(Work_Rate=11)
    assert "BU" in select_box_attackers(_ball(), players, 50.0)
    seed_streams(1)
    chosen = []
    for _ in range(40):  # l'avant-centre, seul à avoir couru, repart ou laisse sa place au suivant
        ball = _ball()
        ball.box_runs["BU"] = 45.0
        chosen.append(tuple(sorted(select_box_attackers(ball, players, 50.0))))
    assert set(chosen) == {("AG", "BU"), ("AG", "MOC")}


def test_no_attribute_touches_the_run_intensity() -> None:
    """Ticket v2-realisme/L108a : l'allure de l'appel suit l'urgence ; ni Work Rate ni Off the Ball (qui décide de
    l'appel) ne la règlent."""
    assert run_intensity(False) == SUPPORT_RUN_INTENSITY and run_intensity(True) == DEEP_RUN_INTENSITY


def _speed_when_the_cross_can_go(timed: bool, monkeypatch) -> tuple[float, float, list[str]]:
    """Le centreur conduit vers la zone de centre (déclenchement par l'approche) ; vitesse de l'avant-centre 1 s après
    l'entrée du centreur dans la zone, quand le centre arrive."""
    monkeypatch.setattr(attaque_surface, "timing_probability", lambda note: 1.0 if timed else 0.0)
    monkeypatch.setattr(attaque_surface, "zone_read_probability", lambda note: 0.0)
    monkeypatch.setattr(cerveau, "respects_the_line", lambda p: False)  # la ligne ne retient pas la course ici
    players = _team()
    for p in players:
        if p.name == "AD":
            p.position = Vec2(63.0, 6.0)  # 42 m de la ligne de but : 12 m de la zone de centre
        elif p.name == "BU":  # déjà près de sa zone (premier poteau) : sans réglage, il l'atteint et y attend
            p.position = p.home_target = Vec2(94.0, 33.0)
    scene = Scene.full(players, holder="AD", start_s=60.0)
    scene.ball.dribble = ("AD", Vec2(97.0, 6.0))
    scene.ball.next_decision_s = 70.0  # il conduit sans décider
    seed_scene(7)
    entered: list[float] = []

    def watch(s: Scene) -> bool:
        if not entered and attaque_surface.cross_coming("home", s.ball, s.players):
            entered.append(s.now_s)
        return bool(entered) and s.now_s >= entered[0] + 1.0
    run(scene, 6.0, watch)
    return scene.get("BU").velocity.length(), entered[0] - 60.0, scene.log


def test_in_a_full_scene_the_timed_runner_arrives_launched(monkeypatch) -> None:
    timed, entry, log = _speed_when_the_cross_can_go(True, monkeypatch)
    _, _, again = _speed_when_the_cross_can_go(True, monkeypatch)
    direct, _, _ = _speed_when_the_cross_can_go(False, monkeypatch)
    assert log == again  # mêmes empreintes à graine fixée
    assert entry > 1.0  # le centreur arrive dans la zone après plus d'une seconde de conduite
    assert timed > direct + 1.0  # lancé quand le centre peut partir, au lieu d'attendre arrêté dans sa zone


# --- Réserves de l'expert, passage 1 (A1 : pas de demi-tour pendant le vol du centre ; A2 : la remise n'est pas une course)
def _cross_scene():
    players = [p for p in _team() if p.name != "D1"]
    for p in players:
        if p.name == "AD":
            p.position = Vec2(82.0, 6.0)  # dans la zone de centre
        elif p.name == "BU":
            p.position = p.home_target = Vec2(90.0, 34.0)
        elif p.name == "MOC":
            p.position = p.home_target = Vec2(86.0, 30.0)
    scene = Scene.full(players, holder="AD", start_s=60.0)
    scene.ball.dribble = ("AD", Vec2(97.0, 6.0))
    # graine 2 (1 avant le ticket v2-realisme/43g) : le tirage de Vision du centreur sur les coureurs qui arrivent décale
    # le flux DECISION ; à la graine 1, il joue désormais au sol vers le MOC et aucun centre ne vole (2, 4, 5, 10 : centre)
    seed_scene(2)
    return scene


def test_in_a_full_scene_the_timed_runners_keep_attacking_their_zone_while_the_cross_flies(monkeypatch) -> None:
    from v2engine.attaque_surface import _reception_point
    from v2engine.geometry import in_penalty_area
    monkeypatch.setattr(attaque_surface, "timing_probability", lambda note: 1.0)
    monkeypatch.setattr(attaque_surface, "zone_read_probability", lambda note: 0.0)

    def play():
        scene = _cross_scene()
        flight: dict[str, list[tuple[str, float]]] = {}

        def watch(s: Scene) -> bool:
            b = s.ball
            if b.holder is None and b.receiver is not None and b.last_pass_team == "home" \
                    and in_penalty_area("home", _reception_point(b, s.get(b.receiver))):  # centre en vol vers la surface
                side = b.box_triggers["home"].side
                for name, a in b.box_attack.items():
                    if a.timed and name != b.receiver and name not in b.aerial_attackers:
                        gap = s.get(name).position.distance_to(zone_spot("home", a.zone, side))
                        flight.setdefault(name, []).append((s.intentions[name].reason, gap))
            return b.holder is not None and s.get(b.holder).team == "away"
        run(scene, 1.5, watch)
        return flight, scene.log

    (flight, log), (_, again) = play(), play()
    assert log == again  # mêmes empreintes à graine fixée
    assert flight  # le centre est frappé et au moins un coureur réglé n'est ni receveur ni désigné sur le ballon aérien
    for steps in flight.values():
        assert all("lancé" in why for why, _ in steps)  # jamais renvoyé en attente pendant le vol
        assert steps[-1][1] < steps[0][1] - 1.0  # il se rapproche de sa zone


def test_the_runner_stays_launched_when_the_crosser_cuts_inside_the_box(monkeypatch) -> None:
    monkeypatch.setattr(attaque_surface, "timing_probability", lambda note: 1.0)
    monkeypatch.setattr(attaque_surface, "zone_read_probability", lambda note: 0.0)
    monkeypatch.setattr(cerveau, "respects_the_line", lambda p: False)
    players = _team()
    ball = _ball()  # centreur dans la zone de centre : le centre arrive, les coureurs réglés sont lancés
    ball.box_attack = select_box_attackers(ball, players, 0.0)
    assert ball.box_attack["BU"].launched
    ad = next(p for p in players if p.name == "AD")
    ad.position = ball.position = Vec2(96.0, 22.0)  # il repique : sorti de la zone de centre, dans la surface
    ball.box_attack = select_box_attackers(ball, players, 0.5)  # déclenchement tenu 2 s
    bu = next(p for p in players if p.name == "BU")
    intention = cerveau.decide(bu, cerveau.ATTAQUE_SURFACE, ball, cerveau.perceive(bu, ball, players), players,
                               0.5 / 60.0, {}, DERNIER_TIERS)
    assert intention.target == zone_spot("home", ball.box_attack["BU"].zone, -1.0) and "lancé" in intention.reason


def test_a_lay_off_is_not_a_run_already_made() -> None:
    # l'avant-centre désigné reçoit le ballon (remise) puis le rend : il n'est pas soumis au tirage de reprise
    players = _team(Work_Rate=11)
    ball = _ball()
    ball.box_attack = select_box_attackers(ball, players, 0.0)
    assert "BU" in ball.box_runs
    ball.holder = "BU"
    ball.box_attack = select_box_attackers(ball, players, 0.5)
    assert "BU" not in ball.box_runs
