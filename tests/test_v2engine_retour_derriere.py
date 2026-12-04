"""Retour derrière le ballon (ticket v2-realisme/10m3) : après une perte dans son camp, un joueur de champ devant le
ballon, hors l'attaquant de pointe qui reste haut (09f), vise sa place dans le bloc ramenée au moins à 3 m derrière le
ballon ; rien ne change après une perte dans le camp adverse ; le retour se ferme à la récupération, à toute remise en
jeu et à la fin de la fenêtre de transition."""

from __future__ import annotations

import dataclasses

from v2engine.ball_state import BallState
from v2engine.bloc import RETURN_BEHIND_M, Bloc, loses_in_own_half
from v2engine.cerveau import REPLI, think
from v2engine.defense import DefensiveRoles, retreat_intensity
from v2engine.geometry import Vec2
from v2engine.movement import PlayerState
from v2engine.restart import GOAL_KICK, Restart
from v2engine.situation import TRANSITION_DEFENSIVE, TRANSITION_WINDOW_S


def _p(name: str, x: float, y: float = 34.0, poste: str = "MC", team: str = "home", role: str | None = None) -> PlayerState:
    p = PlayerState(name=name, team=team, poste=poste, position=Vec2(x, y), velocity=Vec2(0.0, 0.0), pace=60,
                    acceleration=60, stamina=60, home_target=Vec2(x, y))
    return dataclasses.replace(p, role=role) if role else p


# domicile défend x = 0 : un central, deux milieux, un attaquant de pointe ; l'extérieur récupère le ballon
HOME = [_p("D", 20.0, 34.0, "DC"), _p("Milieu", 55.0, 28.0), _p("Relayeur", 50.0, 44.0),
        _p("Pointe", 70.0, 34.0, "BU", role="avant-centre")]


def _loss(x: float, rival: PlayerState | None = None) -> tuple[Bloc, list[PlayerState], BallState]:
    """Domicile a le ballon en `x`, puis le perd au même endroit au profit de « R » (ou de `rival`)."""
    rival = rival or _p("R", x, 34.0, team="away")
    away = [rival, _p("A2", 85.0, 34.0, team="away")]
    bloc = Bloc.from_players([*HOME, *away])
    players = [*HOME, _p("H", x, 34.0), *away]
    bloc.update(players, BallState(position=Vec2(x, 34.0), velocity=Vec2(0.0, 0.0), holder="H"), 0.0)
    players = [*HOME, *away]
    ball = BallState(position=Vec2(x, 34.0), velocity=Vec2(0.0, 0.0), holder=rival.name)
    bloc.update(players, ball, 0.1)
    return bloc, players, ball


def _think(player: PlayerState, bloc: Bloc, players: list[PlayerState], ball: BallState):
    return think(player, ball, players, 0.2 / 60.0, {}, TRANSITION_DEFENSIVE, bloc, DefensiveRoles())


def test_the_own_half_is_cut_at_the_halfway_line() -> None:
    assert loses_in_own_half("home", 52.0) and not loses_in_own_half("home", 53.0)
    assert loses_in_own_half("away", 53.0) and not loses_in_own_half("away", 52.0)


def test_after_a_loss_in_its_own_half_a_midfielder_ahead_goes_back_behind_the_ball() -> None:
    bloc, players, ball = _loss(40.0)
    milieu = next(p for p in players if p.name == "Milieu")
    assert bloc.returns_behind(milieu)
    intention = _think(milieu, bloc, players, ball)
    assert intention.role == REPLI and intention.action == "repasser derrière le ballon"
    assert intention.target.x <= 40.0 - RETURN_BEHIND_M + 1e-9
    assert intention.intensity == retreat_intensity(milieu)  # l'allure du repli, sans nouvelle constante
    # sa place dans la largeur est gardée
    place = bloc.target(milieu, ball.position, TRANSITION_DEFENSIVE, 0.2)
    assert intention.target.y == place.y
    # entre le ballon et 3 m derrière lui : il continue jusqu'à 3 m derrière
    close = dataclasses.replace(milieu, position=Vec2(38.5, 28.0))
    assert _think(close, bloc, players, ball).target.x <= 40.0 - RETURN_BEHIND_M + 1e-9
    # déjà plus de 3 m derrière le ballon : plus de retour
    behind = dataclasses.replace(milieu, position=Vec2(36.0, 28.0))
    assert _think(behind, bloc, players, ball).action != "repasser derrière le ballon"


def test_the_striker_who_stays_high_does_not_come_back_behind_the_ball() -> None:
    bloc, players, ball = _loss(40.0)
    pointe = next(p for p in players if p.name == "Pointe")
    assert bloc.outlets["home"] == "Pointe" and not bloc.returns_behind(pointe)
    assert _think(pointe, bloc, players, ball).action != "repasser derrière le ballon"


def test_nothing_changes_after_a_loss_in_the_opponents_half() -> None:
    bloc, players, ball = _loss(60.0)
    assert bloc.own_half_losses == {}
    milieu = dataclasses.replace(next(p for p in players if p.name == "Milieu"), position=Vec2(75.0, 28.0))
    assert _think(milieu, bloc, players, ball).action == "se replier"


def test_the_return_ends_with_the_recovery_a_restart_or_the_transition_window() -> None:
    bloc, players, ball = _loss(40.0)
    assert "home" in bloc.own_half_losses
    bloc.update(players, ball, 0.1 + TRANSITION_WINDOW_S)
    assert bloc.own_half_losses == {}
    bloc, players, _ = _loss(40.0)  # récupération : le ballon revient à domicile
    bloc.update(players, BallState(position=Vec2(40.0, 34.0), velocity=Vec2(0.0, 0.0), holder="Milieu"), 0.5)
    assert bloc.own_half_losses == {}
    bloc, players, _ = _loss(40.0)
    restart = BallState(position=Vec2(40.0, 34.0), velocity=Vec2(0.0, 0.0), holder=None)
    restart.restart = Restart(kind=GOAL_KICK, team="away", spot=Vec2(100.0, 34.0), taker=None, until_s=1.0, minute=0.0)
    bloc.update(players, restart, 0.5)
    assert bloc.own_half_losses == {}


def test_a_goalkeeper_catch_is_not_a_loss_in_play() -> None:
    bloc, _, _ = _loss(40.0, rival=_p("K", 40.0, 34.0, "GK", team="away"))
    assert bloc.own_half_losses == {}

def test_a_player_back_behind_the_ball_does_not_shuttle_at_the_limit() -> None:
    """Réserve A1 de l'expert : une fois 3 m derrière le ballon, il ne remonte pas vers sa place, plus haute, tant que le
    retour dure ; sans quoi sa cible alterne d'un pas à l'autre et il piétine à la limite."""
    from v2engine.movement import step
    bloc, players, ball = _loss(40.0)
    players = [*players, _p("P", 41.5, 34.0)]  # un coéquipier presse déjà le porteur
    milieu = dataclasses.replace(next(p for p in players if p.name == "Milieu"), position=Vec2(39.0, 10.0))
    assert bloc.target(milieu, ball.position, TRANSITION_DEFENSIVE, 0.1).x > 40.0 - RETURN_BEHIND_M + 5.0
    signs, t, defense = [], 0.1, DefensiveRoles()
    for _ in range(70):  # 7 s, ballon fixe, dans la fenêtre de 8 s
        t += 0.1
        players = [milieu if p.name == "Milieu" else p for p in players]
        bloc.update(players, ball, t)
        defense.update(players, ball, bloc, t, {"home": TRANSITION_DEFENSIVE, "away": "transition offensive"})
        intention = think(milieu, ball, players, t / 60.0, {}, TRANSITION_DEFENSIVE, bloc, defense)
        assert intention.target.x <= 40.0 - RETURN_BEHIND_M + 1e-9
        gap = intention.target.x - milieu.position.x
        if abs(gap) > 0.05:
            signs.append(gap > 0.0)
        milieu = step(milieu, 0.1, intention.target, t / 60.0, speed_factor=intention.intensity or 1.0)
    assert sum(a != b for a, b in zip(signs, signs[1:])) <= 1
