"""Seconds ballons après un duel aérien (ticket v2-realisme/15e) : au lancement d'un ballon aérien que les deux équipes
attaquent, chacune envoie son joueur non retenu le plus proche vers la zone de retombée probable (10 m en deçà du point du
duel, côté passeur) ; dans un duel serré, la tête du gagnant peut n'être que déviée, selon la déviation physique du 05d.
Voir .scratch/v2-realisme/issues/15e-seconds-ballons.md."""

from __future__ import annotations

import math
from dataclasses import replace
from types import SimpleNamespace

from scripts.v2_indicators import Collector
from v2engine.anticipation import SECOND_BALL_BACK_M, second_ball_point
from v2engine.ball_state import BallState
from v2engine.cerveau import SECOND_BALLON, decide, interpret, perceive
from v2engine.duel import aerial_deflection_probability
from v2engine.flux import seed_streams
from v2engine.geometry import Vec2
from v2engine.portee import SHOULDER_SHARE
from v2engine.match import TICK_SECONDS, _launch_aerial, _select_aerial, _step_ball
from v2engine.tete import DEVIEE
from tests.scenes import Scene, player, run

START = Vec2(30.0, 34.0)
PASS_M = 40.0
LANDING_X = START.x + PASS_M
ZONE_M = 6.0  # rayon de la zone de retombée du test


def _lofted() -> BallState:
    ball = BallState(position=START, velocity=Vec2(20.0, 0.0), receiver="R", last_pass_team="home", released_by="P")
    _launch_aerial(ball, PASS_M)
    return ball


def _midfield_duel() -> list:
    """Relance longue au milieu : receveur et défenseur sous le ballon, un coéquipier et un défenseur retenus, deux milieux
    de chaque équipe à 8-20 m en deçà, le passeur et les gardiens."""
    return [
        player("P", x=START.x, y=START.y),
        player("R", x=LANDING_X - 1.0, y=34.5, poste="BU"),
        player("H1", x=LANDING_X + 2.0, y=38.0),
        player("M1", x=LANDING_X - 14.0, y=30.0),
        player("M2", x=LANDING_X - 22.0, y=42.0),
        player("HG", x=5.0, y=34.0, poste="GK"),
        player("A1", team="away", x=LANDING_X + 1.0, y=33.5, poste="DC"),
        player("A2", team="away", x=LANDING_X + 3.0, y=30.0, poste="DC"),
        player("B1", team="away", x=LANDING_X - 6.0, y=38.0),
        player("B2", team="away", x=LANDING_X - 18.0, y=25.0),
        player("AG", team="away", x=100.0, y=34.0, poste="GK"),
    ]


def test_zone_de_retombee_en_deca_du_duel_cote_passeur() -> None:
    point = second_ball_point(Vec2(70.0, 34.0), Vec2(20.0, 0.0))
    assert math.isclose(point.x, 70.0 - SECOND_BALL_BACK_M) and math.isclose(point.y, 34.0)
    assert second_ball_point(Vec2(3.0, 34.0), Vec2(20.0, 0.0)).x >= 0.0  # ramenée dans le terrain


def test_un_joueur_non_retenu_de_chaque_equipe_envoye_au_second_ballon() -> None:
    players = _midfield_duel()
    ball = _lofted()
    _select_aerial(ball, players, "home", "passe lobée", 0.0)
    teams = {next(p for p in players if p.name == n).team for n in ball.second_ball}
    assert len(ball.second_ball) == 2 and teams == {"home", "away"}
    assert not set(ball.second_ball) & (set(ball.readers) | set(ball.aerial_support) | {"R", "P"})
    point = next(iter(ball.second_ball.values()))
    taken = set(ball.readers) | set(ball.aerial_support) | {"R", "P"}
    for team in ("home", "away"):  # le plus proche de la zone, hors retenus, receveur, passeur et gardiens
        free = [p for p in players if p.team == team and p.poste != "GK" and p.name not in taken]
        nearest = min(free, key=lambda p: (p.position.distance_to(point), p.name)).name
        assert nearest in ball.second_ball
    assert point.x < LANDING_X  # côté passeur
    for name in ball.second_ball:
        p = next(q for q in players if q.name == name)
        assert interpret(p, ball, perceive(p, ball, players), True, players) == SECOND_BALLON
        assert decide(p, SECOND_BALLON, ball, perceive(p, ball, players), players, 1.0, None).target == point


def test_pas_de_second_ballon_sans_adversaire_retenu() -> None:
    players = [p for p in _midfield_duel() if p.team == "home" or p.poste == "GK"]
    ball = _lofted()
    _select_aerial(ball, players, "home", "passe lobée", 0.0)
    assert ball.second_ball == {}


def test_duel_au_milieu_un_joueur_de_chaque_equipe_dans_la_zone_de_retombee() -> None:
    seed_streams(3)
    scene = Scene.full(_midfield_duel(), ball_at=START)
    scene.ball = _lofted()
    _select_aerial(scene.ball, scene.players, "home", "passe lobée", 0.0)
    sent, point = dict(scene.ball.second_ball), next(iter(scene.ball.second_ball.values()))
    run(scene, 4.0, until=lambda s: s.ball.last_toucher is not None)  # jusqu'au premier contact (duel)
    for name in sent:
        assert scene.get(name).position.distance_to(point) <= ZONE_M, name


def test_chance_de_deviation_selon_le_serrage_du_duel() -> None:
    assert math.isclose(aerial_deflection_probability(0.5), 0.5)
    assert math.isclose(aerial_deflection_probability(0.75), 0.25)
    assert math.isclose(aerial_deflection_probability(0.1), aerial_deflection_probability(0.9))
    assert math.isclose(aerial_deflection_probability(0.9), 0.1)


def _falling_duel(seed: int, heading: int = 60):
    seed_streams(seed)
    home = replace(player("H", "home", x=50.3, y=34.2, poste="BU", Heading=heading), height_m=1.85)
    away = replace(player("A", "away", x=50.3, y=33.8, poste="DC", Heading=heading), height_m=1.85)
    ball = BallState(position=Vec2(50.0, 34.0), velocity=Vec2(2.0, 0.0))
    ball.z, ball.vz = 3.0, -5.0
    ball.header_log = []
    for tick in range(10):
        _step_ball(ball, TICK_SECONDS, [home, away], tick * TICK_SECONDS)
        if ball.last_toucher is not None:
            break
    return ball


def test_duel_a_50_50_devie_environ_une_fois_sur_deux_sans_lire_heading() -> None:
    shares = []
    for heading in (99, 11):
        balls = [_falling_duel(seed, heading) for seed in range(300)]
        deflected = [b for b in balls if b.header_log and b.header_log[0].kind == DEVIEE]
        shares.append(len(deflected) / len(balls))
        for b in deflected:
            assert b.holder is None and b.vz > 0.0  # ballon libre, renvoyé vers le haut
            # depuis la hauteur de la tête (réserve A1 de l'expert) : au-dessus de l'épaule du dévieur, pas du sol
            assert b.z >= SHOULDER_SHARE * 1.85 - 0.3, b.z
            assert b.velocity.length() <= 2.0 + 1e-9  # restitution : jamais plus vite qu'à l'arrivée
            assert b.control_ban_until_s.get(b.last_toucher, 0.0) > 0.0  # le dévieur ne le rejoue pas aussitôt
    assert all(0.38 <= s <= 0.62 for s in shares), shares
    assert abs(shares[0] - shares[1]) < 0.12  # Heading n'y joue pas


def test_indicateur_des_seconds_ballons() -> None:
    duel = SimpleNamespace(minute=10.0, first="H", first_team="home", winner="A")
    later = SimpleNamespace(minute=10.05, team="away", player="B1")
    too_late = SimpleNamespace(minute=12.0, team="home", player="M1")
    selection = SimpleNamespace(minute=9.97, second_ball=("M1", "B1"))
    collector = Collector()
    collector.on_second_balls([duel], [too_late, later], [selection])
    assert collector.count["seconds ballons : duels"] == 1
    assert collector.count["seconds ballons : équipe du gagnant"] == 1  # A gagne, B1 (away) récupère
    assert collector.count["seconds ballons : par un joueur envoyé"] == 1
    assert collector.count["seconds ballons : joueurs envoyés"] == 2
    collector.on_second_balls([replace_duel(duel, minute=11.99)], [too_late], [])
    assert collector.count["seconds ballons : équipe du perdant"] == 1


def replace_duel(duel, **changes):
    return SimpleNamespace(**{**vars(duel), **changes})


def test_determinisme_a_graine_fixee() -> None:
    def once():
        ball = _falling_duel(5)
        return tuple(ball.header_log), ball.velocity.x, ball.velocity.y, ball.vz
    assert once() == once()
