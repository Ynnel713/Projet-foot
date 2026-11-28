"""Sélection des joueurs qui attaquent un ballon aérien (ticket v2-realisme/15a2) : au lancement, chaque équipe retient au
plus deux joueurs de champ éligibles au point d'attaque sous la tête (15a1), classés par marge d'arrivée ; receveur
éligible toujours retenu, non éligible sans place mais cible prioritaire ; gardien et passeur exclus ; à marge égale
à l'epsilon près, départage par le nom. Défenseurs retenus : lecteurs (rôle LECTURE) ; coéquipier retenu : rôle
« attaque aérienne » ; ballon disputé : le receveur l'attaque de la tête. Sélection tenue jusqu'au premier contact.
Voir .scratch/v2-realisme/issues/15a2-selection-des-joueurs-sur-ballon-aerien.md."""

from __future__ import annotations

from v2engine.anticipation import (ARRIVAL_EPSILON_S, _by_margin, aerial_attack_point, aerial_selection,
                                   receiving_point)
from v2engine.ball_state import BallState
from v2engine.cerveau import ATTAQUE_AERIENNE, LECTURE, RECEVEUR, decide, interpret, perceive
from v2engine.geometry import Vec2
from v2engine.match import TICK_SECONDS, _contact_ceiling, _launch_aerial, _select_aerial, _step_ball
from v2engine.portee import player_body_ceiling_m, player_ceiling_m
from tests.scenes import player

START = Vec2(30.0, 34.0)
PASS_M = 40.0
SPEED = 20.0
LANDING_X = START.x + PASS_M  # le ballon retombe sur le point visé (test du 15a1)


def _lofted(receiver: str | None = "R") -> BallState:
    ball = BallState(position=START, velocity=Vec2(SPEED, 0.0), receiver=receiver, last_pass_team="home",
                     released_by="P")
    _launch_aerial(ball, PASS_M)
    return ball


def _long_clearance_scene() -> list:
    """Dégagement long : trois joueurs de chaque équipe autour du point de chute, à des distances différentes, plus le
    passeur, un gardien sous le ballon et deux joueurs loin du ballon."""
    return [
        player("P", x=START.x, y=START.y),  # passeur
        player("R", x=LANDING_X - 2.0, y=34.0),  # receveur, tout près
        player("H1", x=LANDING_X + 1.0, y=37.0),
        player("H2", x=LANDING_X + 4.0, y=40.0),
        player("H3", x=LANDING_X - 30.0, y=5.0),  # loin
        player("A1", team="away", x=LANDING_X + 1.0, y=33.0),
        player("A2", team="away", x=LANDING_X + 3.0, y=30.0),
        player("A3", team="away", x=LANDING_X + 7.0, y=26.0),
        player("AG", team="away", x=LANDING_X, y=34.5, poste="GK"),  # gardien sous le ballon : exclu
        player("A4", team="away", x=LANDING_X + 40.0, y=60.0),  # loin
    ]


def test_degagement_long_les_deux_plus_aptes_de_chaque_equipe() -> None:
    players = _long_clearance_scene()
    ball = _lofted()
    _select_aerial(ball, players, "home", "passe lobée", 0.0)
    home = aerial_selection(players, "home", ball.position, ball.velocity, ball.z, ball.vz, "R", "P")
    away = aerial_selection(players, "away", ball.position, ball.velocity, ball.z, ball.vz)
    assert [n for n, _, _ in home][0] == "R" and len(home) == 2
    assert len(away) == 2 and "AG" not in [n for n, _, _ in away]
    # les deux retenus sont les mieux classés par marge parmi les éligibles
    margins = sorted((m for n, _, m in aerial_selection(players, "away", ball.position, ball.velocity, ball.z, ball.vz)),
                     reverse=True)
    assert [m for _, _, m in away] == margins[:2]
    assert set(ball.readers) == {n for n, _, _ in away}
    assert set(ball.aerial_support) == {n for n, _, _ in home} - {"R"}
    assert not ball.aerial_contested  # le receveur, plus près du ballon, y arrive avant les défenseurs retenus
    roles = {p.name: interpret(p, ball, perceive(p, ball, players), True, players) for p in players}
    assert roles["R"] == RECEVEUR
    for name in ball.readers:
        assert roles[name] == LECTURE
    for name in ball.aerial_support:
        assert roles[name] == ATTAQUE_AERIENNE
    others = {p.name for p in players} - set(ball.readers) - set(ball.aerial_support) - {"R"}
    assert all(roles[n] not in (LECTURE, ATTAQUE_AERIENNE) for n in others)
    assert "P" not in ball.aerial_support and "H3" not in ball.aerial_support and "A4" not in ball.readers


def test_defenseur_retenu_court_vers_son_point_d_attaque() -> None:
    players = _long_clearance_scene()
    ball = _lofted()
    _select_aerial(ball, players, "home", "passe lobée", 0.0)
    name = next(iter(ball.readers))
    defender = next(p for p in players if p.name == name)
    assert ball.readers[name] == aerial_attack_point(defender, ball.position, ball.velocity, ball.z, ball.vz)
    intention = decide(defender, LECTURE, ball, perceive(defender, ball, players), players, 1.0, None)
    assert intention.target == ball.readers[name]
    mate = next(p for p in players if p.name in ball.aerial_support)
    intention = decide(mate, ATTAQUE_AERIENNE, ball, perceive(mate, ball, players), players, 1.0, None)
    assert intention.target == ball.aerial_support[mate.name]


def test_receveur_non_eligible_deux_coequipiers_et_il_vise_quand_meme_le_ballon() -> None:
    players = [player("P", x=START.x, y=START.y),
               player("R", x=LANDING_X + 30.0, y=65.0),  # hors d'atteinte pendant le vol
               player("H1", x=LANDING_X + 1.0, y=37.0), player("H2", x=LANDING_X + 4.0, y=40.0),
               player("A1", team="away", x=LANDING_X + 1.0, y=33.0)]
    ball = _lofted()
    _select_aerial(ball, players, "home", "passe lobée", 0.0)
    assert set(ball.aerial_support) == {"H1", "H2"}
    assert ball.aerial_contested  # receveur non éligible : disputé dès qu'un défenseur est retenu
    receiver = players[1]
    assert interpret(receiver, ball, perceive(receiver, ball, players), True, players) == RECEVEUR
    point = receiving_point(receiver, ball)
    assert abs(point.x - LANDING_X) < 1.0 and abs(point.y - 34.0) < 1.0  # point de chute à défaut


def test_egalite_de_marge_depart_par_le_nom() -> None:
    # deux joueurs symétriques par rapport à la trajectoire : même marge
    players = [player("P", x=START.x, y=START.y),
               player("B", team="away", x=LANDING_X + 2.0, y=31.0), player("C", team="away", x=LANDING_X + 2.0, y=37.0),
               player("A", team="away", x=LANDING_X + 2.0, y=37.0 + 1e-9)]  # marge égale à l'epsilon près
    ball = _lofted()
    first = aerial_selection(players, "away", ball.position, ball.velocity, ball.z, ball.vz)
    second = aerial_selection(list(reversed(players)), "away", ball.position, ball.velocity, ball.z, ball.vz)
    assert [n for n, _, _ in first] == ["A", "B"] == [n for n, _, _ in second]
    assert _by_margin(("Z", START, 1.0), ("Y", START, 1.0 + ARRIVAL_EPSILON_S / 2)) > 0  # à l'epsilon : le nom
    assert _by_margin(("Z", START, 1.0), ("Y", START, 1.0 - 10 * ARRIVAL_EPSILON_S)) < 0  # au-delà : la marge


def test_ballon_dispute_le_receveur_l_attaque_de_la_tete() -> None:
    receiver = player("R", x=LANDING_X - 2.0, y=34.0)
    ball = _lofted()
    _select_aerial(ball, [player("P", x=START.x, y=START.y), receiver], "home", "passe lobée", 0.0)
    assert not ball.aerial_contested  # personne en face : poitrine (15a1)
    assert _contact_ceiling(receiver, ball, True) == player_body_ceiling_m(receiver)
    late = player("A9", team="away", x=LANDING_X + 12.0, y=40.0)  # retenu, mais arrive après le receveur
    _select_aerial(ball, [player("P", x=START.x, y=START.y), receiver, late], "home", "passe lobée", 0.0)
    assert "A9" in ball.readers and not ball.aerial_contested  # décision du propriétaire du 28/11/2026
    rival = player("A1", team="away", x=LANDING_X - 2.0, y=34.0)  # à la même place que le receveur : même marge
    _select_aerial(ball, [player("P", x=START.x, y=START.y), receiver, rival], "home", "passe lobée", 0.0)
    assert ball.aerial_contested
    assert _contact_ceiling(receiver, ball, True) == player_ceiling_m(receiver)
    assert receiving_point(receiver, ball) == aerial_attack_point(receiver, ball.position, ball.velocity, ball.z,
                                                                  ball.vz)


def test_selection_tenue_jusqu_au_premier_contact_au_sol() -> None:
    """Forcée pendant le vol, elle tombe au premier contact au sol, lecteurs compris."""
    players = [player("P", x=START.x, y=START.y), player("H1", x=LANDING_X + 30.0, y=37.0),
               player("A1", team="away", x=LANDING_X + 1.0, y=60.0)]  # trop loin pour toucher le ballon en vol
    ball = _lofted(receiver=None)
    _select_aerial(ball, players, "home", "passe lobée", 0.0)
    ball.readers, ball.aerial_support, ball.aerial_contested = {"A1": START}, {"H1": START}, True  # forcés
    elapsed = 0.0
    while not ball.landed:
        assert ball.aerial_support and ball.readers and ball.aerial_contested
        _step_ball(ball, TICK_SECONDS, players, elapsed)
        elapsed += TICK_SECONDS
    assert not ball.aerial_support and not ball.readers and not ball.aerial_contested


def test_selection_tracee() -> None:
    log: list = []
    ball = _lofted()
    ball.aerial_log = log
    players = _long_clearance_scene()
    _select_aerial(ball, players, "home", "sortie de but", 60.0)
    event = log[0]
    assert event.context == "sortie de but" and event.team == "home" and event.receiver == "R"
    assert event.receiver_eligible and event.attackers[0][0] == "R" and len(event.defenders) == 2
    assert event.minute == 1.0
    assert event.contested is ball.aerial_contested
