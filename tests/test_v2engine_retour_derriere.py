"""Retour derrière le ballon après une perte dans son camp (ticket v2-realisme/10m3, rustine R10 retirée au
`v2-realisme/L140c`, décision du propriétaire du 14/12/2026) : la règle qui ramenait la place de tout joueur devant le
ballon à 3 m derrière lui est retirée. Après une perte, dans son camp comme dans le camp adverse, le joueur devant le
ballon se replie vers sa place dans le bloc (`v2-collectif/10`), à l'allure du repli décidée par lui (`L108b`) ; la
place peut rester devant le ballon (défaut d'origine rendu, correction à la cause au diagnostic `L150`)."""

from __future__ import annotations

import dataclasses

from v2engine.ball_state import BallState
from v2engine.bloc import Bloc
from v2engine.cerveau import REPLI, think
from v2engine.defense import DefensiveRoles
from v2engine.geometry import Vec2
from v2engine.movement import PlayerState
from v2engine.situation import TRANSITION_DEFENSIVE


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


def test_after_a_loss_in_its_own_half_a_midfielder_ahead_goes_to_his_place_in_the_block() -> None:
    """Plus de « repasser derrière le ballon » : il vise sa place dans le bloc, même si elle reste devant le ballon."""
    bloc, players, ball = _loss(40.0)
    milieu = next(p for p in players if p.name == "Milieu")
    assert not hasattr(bloc, "returns_behind")
    intention = _think(milieu, bloc, players, ball)
    assert intention.role == REPLI and intention.action == "se replier"
    assert intention.target == bloc.target(milieu, ball.position, TRANSITION_DEFENSIVE, 0.2)
    # entre le ballon et 3 m derrière lui : plus de marge de 3 m imposée, il garde sa place dans le bloc
    close = dataclasses.replace(milieu, position=Vec2(41.0, 28.0))
    assert _think(close, bloc, players, ball).action == "se replier"
    # déjà derrière le ballon : plus de repli de transition (il n'est plus devant le ballon)
    behind = dataclasses.replace(milieu, position=Vec2(36.0, 28.0))
    assert _think(behind, bloc, players, ball).action != "se replier"


def test_the_striker_who_stays_high_does_not_come_back_behind_the_ball() -> None:
    bloc, players, ball = _loss(40.0)
    pointe = next(p for p in players if p.name == "Pointe")
    assert bloc.outlets["home"] == "Pointe"
    assert _think(pointe, bloc, players, ball).action != "repasser derrière le ballon"


def test_a_loss_in_the_opponents_half_and_in_its_own_half_are_treated_alike() -> None:
    """Sans R10, le lieu de la perte ne change plus la règle : le milieu devant le ballon se replie vers sa place."""
    for x in (40.0, 60.0):
        bloc, players, ball = _loss(x)
        milieu = dataclasses.replace(next(p for p in players if p.name == "Milieu"), position=Vec2(75.0, 28.0))
        intention = _think(milieu, bloc, players, ball)
        assert intention.action == "se replier"
        assert intention.target == bloc.target(milieu, ball.position, TRANSITION_DEFENSIVE, 0.2)


def test_no_player_is_ordered_back_behind_the_ball_after_any_loss() -> None:
    """Ni perte dans son camp, ni perte au profit du gardien : aucun joueur ne reçoit l'action « repasser derrière le
    ballon » (rustine R10 retirée)."""
    for rival in (None, _p("K", 40.0, 34.0, "GK", team="away")):
        bloc, players, ball = _loss(40.0, rival=rival)
        for player in players:
            if player.team == "home":
                assert _think(player, bloc, players, ball).action != "repasser derrière le ballon"


def test_a_player_ahead_of_the_ball_does_not_shuttle_on_his_way_back() -> None:
    """Réserve A1 de l'expert du 10m3, relue au L140c : en repli vers sa place, sa cible ne change pas de sens d'un pas
    à l'autre (pas de piétinement)."""
    from v2engine.movement import step
    bloc, players, ball = _loss(40.0)
    players = [*players, _p("P", 41.5, 34.0)]  # un coéquipier presse déjà le porteur
    milieu = dataclasses.replace(next(p for p in players if p.name == "Milieu"), position=Vec2(60.0, 10.0))
    signs, t, defense = [], 0.1, DefensiveRoles()
    for _ in range(70):  # 7 s, ballon fixe, dans la fenêtre de 8 s
        t += 0.1
        players = [milieu if p.name == "Milieu" else p for p in players]
        bloc.update(players, ball, t)
        defense.update(players, ball, bloc, t, {"home": TRANSITION_DEFENSIVE, "away": "transition offensive"})
        intention = think(milieu, ball, players, t / 60.0, {}, TRANSITION_DEFENSIVE, bloc, defense)
        gap = intention.target.x - milieu.position.x
        if abs(gap) > 0.15:  # arrivé, il suit l'erreur de placement qui glisse : 0,11 m au plus (`format-court/1.13`), pas un demi-tour
            signs.append(gap > 0.0)
        milieu = step(milieu, 0.1, intention.target, t / 60.0, speed_factor=intention.intensity or 1.0)
    assert sum(a != b for a, b in zip(signs, signs[1:])) <= 1
