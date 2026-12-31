"""Rôles défensifs (ticket v2-collectif/07) : un presseur, une couverture dans sa moitié, un marqueur par attaquant
dangereux ; les autres tiennent le bloc, sauf l'indiscipliné (Teamwork)."""

from __future__ import annotations

import math
import random

import pytest

from v2engine import cerveau
from v2engine.ball_state import BallState
from v2engine.bloc import Bloc
from v2engine.defense import (COUVERTURE, COVER_DEPTH_M, DANGER_M, MARQUAGE, PRESSEUR, DefensiveRoles,
                              contain_margin_m, leave_probability, marking_distance_m, own_goal)
from v2engine.geometry import Vec2
from v2engine.movement import PlayerState


def _p(name: str, team: str = "home", x: float = 50.0, y: float = 34.0, poste: str = "DC", pace: float = 60,
       **attributes: int) -> PlayerState:
    return PlayerState(name=name, team=team, poste=poste, position=Vec2(x, y), velocity=Vec2(0.0, 0.0), pace=pace,
                       acceleration=60, stamina=60, home_target=Vec2(x, y),
                       attributes={k.replace("_", " "): v for k, v in attributes.items()} or None)


def _roles(players: list[PlayerState], holder: str, bloc: Bloc | None = None) -> DefensiveRoles:
    holding = next(p for p in players if p.name == holder)
    defense = DefensiveRoles()
    defense.update(players, BallState(position=holding.position, velocity=Vec2(0.0, 0.0), holder=holder), bloc, 0.0)
    return defense


def test_validated_curves() -> None:
    # note médiane (62) -> valeur de base de l'action, 55 avant le ticket v2-realisme/24 ; extrêmes inchangés
    assert [round(marking_distance_m(_p("M", Marking=n)), 2) for n in (99, 62, 11)] == [1.0, 2.5, 4.0]
    assert [round(leave_probability(_p("T", Teamwork=n)), 2) for n in (99, 62, 11)] == [0.0, 0.15, 0.35]


def test_one_presser_the_first_to_arrive_not_the_nearest() -> None:
    holder = _p("H", team="away", x=40)
    slow_near = _p("Lent", x=28, pace=11)  # 12 m à 7,0 m/s
    fast_far = _p("Rapide", x=25, pace=99)  # 15 m à 10,1 m/s : arrive avant
    other = _p("Autre", x=38, y=60)
    defense = _roles([holder, slow_near, fast_far, other], "H")
    pressers = [n for n, a in defense.assignments.items() if a.role == PRESSEUR]
    assert pressers == ["Rapide"]


def test_cover_stands_between_holder_and_goal_in_own_half_only() -> None:
    holder = _p("H", team="away", x=40, y=30)
    presser, coverer = _p("P", x=38, y=30), _p("C", x=30, y=34)
    defense = _roles([holder, presser, coverer], "H")
    cover = defense.assignments["C"]
    assert cover.role == COUVERTURE and cover.mate == "H"
    # derrière celui qui contient (format-court/03a)
    assert math.isclose(cover.target.distance_to(holder.position), COVER_DEPTH_M + contain_margin_m(presser, holder, own_goal("home")))
    goal = own_goal("home")
    # sur la ligne porteur-but : il ferme l'axe
    assert math.isclose(holder.position.distance_to(cover.target) + cover.target.distance_to(goal),
                        holder.position.distance_to(goal))
    far = _roles([_p("H", team="away", x=70, y=30), _p("P", x=68, y=30), _p("C", x=60, y=34)], "H")
    assert all(a.role != COUVERTURE for a in far.assignments.values())


def test_cover_spot_carries_the_positioning_error() -> None:
    random.seed(1)
    players = [_p("H", team="away", x=40), _p("P", x=38), _p("C", x=30, Positioning=11)]
    bloc = Bloc.from_players(players)
    defense = _roles(players, "H", bloc)
    error = bloc.errors["C"][0]
    spot = Vec2(40.0 - COVER_DEPTH_M - contain_margin_m(players[1], players[0], own_goal("home")), 34.0)
    assert error.length() > 0.0 and defense.assignments["C"].target.distance_to(spot + error) < 1e-9
    assert bloc.placement_error(players[2], 0.0) == error  # une seule erreur par joueur, partagée avec le bloc
    assert bloc.placement_error(players[2], 1.0) != error  # elle glisse vers le tirage suivant (ticket v2-realisme/L116)


def test_no_cover_for_a_holder_on_the_goal_and_no_marker_for_an_offside_attacker() -> None:
    holder = _p("H", team="away", x=0.0, y=34.0)
    defense = _roles([holder, _p("P", x=3), _p("C", x=8)], "H")
    assert [a.role for a in defense.assignments.values()] == [PRESSEUR]
    players = [_p("H", team="away", x=40, y=10), _p("A", team="away", x=12), _p("P", x=38, y=10), _p("M", x=16)]
    roles = DefensiveRoles()
    roles.update(players, BallState(position=Vec2(40, 10), velocity=Vec2(0.0, 0.0), holder="H",
                                    offside_out_until={"A": 5.0}), None, 0.0)
    assert all(a.role != MARQUAGE for a in roles.assignments.values())


def test_goalkeeper_near_an_opposing_holder_neither_presses_nor_leaves_the_bloc() -> None:
    # ticket v2-realisme/03a : avant, le gardien à moins de 15 m du porteur adverse le pressait (règle générale)
    holder = _p("H", team="away", x=12)
    keeper = _p("GK", x=3, poste="GK")
    players = [holder, _p("P", x=10), keeper]
    defense = _roles(players, "H")
    ball = BallState(position=holder.position, velocity=Vec2(0.0, 0.0), holder="H")
    intention = cerveau.think(keeper, ball, players, 1.0, None, defense=defense)
    assert intention.role == cerveau.GARDIEN and intention.reason.startswith("placement")
    assert intention.action != "aller au ballon"


def test_dangerous_attacker_is_marked_goal_side_tighter_by_a_good_marker() -> None:
    def marked(note: int) -> float:
        holder = _p("H", team="away", x=40, y=10)
        striker = _p("A", team="away", x=12, y=34)
        far_attacker = _p("Loin", team="away", x=12 + DANGER_M + 5, y=34)
        defense = _roles([holder, striker, far_attacker, _p("P", x=38, y=10), _p("C", x=33, y=14),
                          _p("M", x=16, y=34, Marking=note)], "H")
        mark = defense.assignments["M"]
        assert mark.role == MARQUAGE and mark.mate == "A"
        assert mark.target.x < striker.position.x  # côté but
        assert "Loin" not in {a.mate for a in defense.assignments.values()}
        return mark.target.distance_to(striker.position)
    assert marked(11) - marked(99) >= 1.0


def test_unassigned_player_holds_the_bloc_unless_he_leaves_it() -> None:
    holder = _p("H", team="away", x=40)
    disciplined = _p("D", x=45, y=40, Teamwork=99)
    players = [holder, _p("P", x=39), _p("C", x=33), disciplined]
    defense = _roles(players, "H")
    ball = BallState(position=holder.position, velocity=Vec2(0.0, 0.0), holder="H")
    assert "D" not in defense.assignments
    assert cerveau.think(disciplined, ball, players, 1.0, None, defense=defense).role == cerveau.REPLACEMENT
    defense.leaving["D"] = (True, 1e9)  # tirage d'indiscipline forcé
    leaving = cerveau.think(disciplined, ball, players, 1.0, None, defense=defense)
    # un presseur est déjà affecté au porteur : il sort du bloc (Teamwork) mais couvre derrière lui, à 3 m du porteur
    # côté de son but, au lieu de viser le porteur (ticket v2-realisme/11g)
    assert any(a.role == PRESSEUR and a.mate == "H" for a in defense.assignments.values())
    assert leaving.role == PRESSEUR and leaving.reason == "quitte le bloc, couvre derrière le presseur"
    assert leaving.target.distance_to(holder.position) == pytest.approx(cerveau.COVER_BEHIND_PRESSER_M)
    assert leaving.target.x < holder.position.x  # côté de son but (domicile défend x = 0)


def test_player_leaving_the_bloc_goes_to_the_holder_when_nobody_presses_him() -> None:
    """Sans presseur affecté au porteur, le joueur sorti du bloc va au porteur comme avant le ticket 11g."""
    holder = _p("H", team="away", x=40)
    leaver = _p("D", x=45, y=40, Teamwork=11)
    players = [holder, leaver]
    defense = DefensiveRoles()
    defense.leaving["D"] = (True, 1e9)  # tirage d'indiscipline forcé
    ball = BallState(position=holder.position, velocity=Vec2(0.0, 0.0), holder="H")
    assert not any(a.role == PRESSEUR and a.mate == "H" for a in defense.assignments.values())
    intention = cerveau.think(leaver, ball, players, 1.0, None, defense=defense)
    assert intention.role == PRESSEUR and intention.reason == "quitte le bloc pour aller au ballon"
    assert intention.target == ball.position


def test_low_teamwork_leaves_the_bloc_more_often() -> None:
    random.seed(7)
    defense = DefensiveRoles()
    counts = {}
    for note in (99, 11):
        player = _p(f"T{note}", Teamwork=note)
        counts[note] = sum(defense.leaves_the_bloc(player, 5.0 * k) for k in range(400))
    assert counts[99] == 0 and 100 < counts[11] < 180  # 35 % de 400, à quelques écarts-types près


def test_think_follows_the_assigned_roles() -> None:
    holder = _p("H", team="away", x=40)
    players = [holder, _p("P", x=38), _p("C", x=30), _p("GK", x=5, poste="GK")]
    defense = _roles(players, "H")
    ball = BallState(position=holder.position, velocity=Vec2(0.0, 0.0), holder="H")
    roles = {p.name: cerveau.think(p, ball, players, 1.0, None, defense=defense) for p in players[1:]}
    assert roles["P"].role == PRESSEUR and roles["P"].reason == "presse le porteur adverse"
    assert (roles["C"].role, roles["C"].action) == (COUVERTURE, "couvrir")
    assert "GK" not in defense.assignments  # le gardien n'a pas de rôle défensif de champ


def test_roles_stay_with_their_holder_unless_another_arrives_clearly_sooner() -> None:
    """Réserve A1 de l'expert : sans mémoire, deux défenseurs à temps d'arrivée quasi égaux se passaient le rôle."""
    holder = _p("H", team="away", x=40)
    a, b = _p("A", x=35), _p("B", x=45.2)  # B arrive à peine plus tard que A
    defense = DefensiveRoles()
    ball = BallState(position=holder.position, velocity=Vec2(0.0, 0.0), holder="H")
    defense.update([holder, a, b], ball, None, 0.0)
    assert defense.assignments["A"].role == PRESSEUR
    b_closer = _p("B", x=44.6)  # B passe devant, mais de moins que son délai de réaction (L117) : A garde le rôle
    defense.update([holder, a, b_closer], ball, None, 0.1)
    assert defense.assignments["A"].role == PRESSEUR
    a_beaten = _p("A", x=25)  # A éliminé, B plus près de plus que son délai de réaction : la relève passe
    defense.update([holder, a_beaten, b_closer], ball, None, 0.2)
    assert defense.assignments["B"].role == PRESSEUR


@pytest.mark.parametrize(("anticipation", "takes"), [(99, True), (11, False)])
def test_who_takes_over_the_press_pays_his_own_reaction_delay(anticipation: int, takes: bool) -> None:
    """Ticket v2-realisme/L117 : le titulaire garde le presseur tant que celui qui le déloge n'arrive pas avant lui, son
    propre délai de réaction compris (Anticipation 99 : 0,4 s ; 11 : 1,0 s). B arrive 0,7 s avant A : celui qui lit
    bien le jeu prend le relais, l'autre le laisse au titulaire."""
    from v2engine.anticipation import reaction_delay_s
    from v2engine.defense import arrival_time_s

    holder = _p("H", team="away", x=40)
    a = _p("A", x=30)
    defense = DefensiveRoles()
    ball = BallState(position=holder.position, velocity=Vec2(0.0, 0.0), holder="H")
    defense.update([holder, a, _p("B", x=60, Anticipation=anticipation)], ball, None, 0.0)
    assert defense.assignments["A"].role == PRESSEUR
    b = _p("B", x=43.9, Anticipation=anticipation)
    gap = arrival_time_s(a, holder.position) - arrival_time_s(b, holder.position)
    assert 0.4 < gap < 1.0 and (reaction_delay_s(b) < gap) is takes
    defense.update([holder, a, b], ball, None, 0.1)
    assert (defense.assignments["B"].role == PRESSEUR) is takes


def _follow_tick(defense: DefensiveRoles, monkeypatch, receiver_y: float, center: Vec2, now_s: float,
                 in_flight: bool = True) -> str | None:
    """Pressing d'équipe en cours, loin du but (pas de marquage des 25 m) : la passe va à H (point de réception
    `center`, imposé), ou H tient le ballon en `center` ; un presseur P, un suiveur F, un attaquant R en (70,
    `receiver_y`). Rend l'attaquant que F suit à ce tick, ou None."""
    from v2engine import defense as defense_module
    monkeypatch.setattr(defense_module, "receiving_point", lambda player, ball: center)
    players = [_p("H", team="away", x=center.x, y=center.y, poste="MC"), _p("P", x=center.x - 1, y=center.y, poste="MC"),
               _p("F", x=70, y=36, poste="MC"), _p("R", team="away", x=70, y=receiver_y, poste="MC")]
    if in_flight:
        ball = BallState(position=Vec2(40.0, 20.0), velocity=Vec2(10.0, 0.0), receiver="H", last_pass_team="away")
    else:
        ball = BallState(position=center, velocity=Vec2(0.0, 0.0), holder="H")
    defense.update(players, ball, None, now_s)
    assigned = defense.assignments.get("F")
    return assigned.mate if assigned is not None and assigned.role == MARQUAGE else None


def _pressing() -> DefensiveRoles:
    defense = DefensiveRoles()
    defense.trigger_until["home"] = 1e9
    defense.follows.update({"F": True, "P": False})
    return defense


def test_the_follower_reads_the_current_reception_point_during_a_pass(monkeypatch) -> None:
    """Ticket v2-realisme/L140b (R9 retirée) : pendant une passe, le rayon de suivi est centré sur le point de
    réception courant, comme ballon contrôlé ; aucune marge sur son glissement. Le suiveur lâche l'attaquant que ce
    glissement met au-delà de `FOLLOW_M` (défaut d'origine du `L113`, rendu jusqu'à sa correction propre, `L149`)."""
    from v2engine.defense import FOLLOW_M

    start, glided = Vec2(70.0, 20.0), Vec2(70.0, 17.0)  # le point de réception glisse de 3 m
    defense = _pressing()
    assert _follow_tick(defense, monkeypatch, 20.0 + FOLLOW_M - 1.0, start, 0.0) == "R"
    # 17 m du point courant, 14 m du point de départ : lâché pendant la passe
    assert _follow_tick(defense, monkeypatch, 20.0 + FOLLOW_M - 1.0, glided, 0.1) is None
    # ballon contrôlé au point glissé : même règle
    assert _follow_tick(defense, monkeypatch, 20.0 + FOLLOW_M - 1.0, glided, 0.2, in_flight=False) is None


def test_no_margin_for_a_receiver_who_runs_away_or_a_new_one(monkeypatch) -> None:
    """Aucune marge (ticket v2-realisme/L140b) : l'attaquant qui s'éloigne au-delà de `FOLLOW_M` est lâché ; un
    attaquant que personne ne suivait n'est pris qu'à `FOLLOW_M` du point courant."""
    from v2engine.defense import FOLLOW_M

    start, glided = Vec2(70.0, 20.0), Vec2(70.0, 17.0)
    defense = _pressing()
    assert _follow_tick(defense, monkeypatch, 20.0 + FOLLOW_M - 1.0, start, 0.0) == "R"
    assert _follow_tick(defense, monkeypatch, 20.0 + FOLLOW_M + 0.5, glided, 0.1) is None  # parti de lui-même
    fresh = _pressing()
    assert _follow_tick(fresh, monkeypatch, 20.0 + FOLLOW_M - 1.0, start, 0.0) == "R"
    other = _pressing()
    assert _follow_tick(other, monkeypatch, 20.0 + FOLLOW_M - 1.0, glided, 0.0) is None  # nouveau : point courant



def test_a_receiver_beyond_the_radius_does_not_stop_the_others_being_followed(monkeypatch) -> None:
    """Ticket v2-realisme/L113 (réserve A1 de l'expert), relu au `L140b` : un receveur sorti du rayon par le
    glissement du point de réception, dont le suiveur ne suit plus, n'empêche pas les autres receveurs dans le rayon
    d'être suivis."""
    from v2engine import defense as defense_module
    from v2engine.defense import FOLLOW_M

    start, glided = Vec2(70.0, 20.0), Vec2(70.0, 17.0)
    defense = _pressing()
    assert _follow_tick(defense, monkeypatch, 20.0 + FOLLOW_M - 1.0, start, 0.0) == "R"
    # tick suivant : le point de réception a glissé, R est au-delà de FOLLOW_M et F ne suit plus
    defense.follows.update({"F": False, "G": True})
    monkeypatch.setattr(defense_module, "receiving_point", lambda player, ball: glided)
    players = [_p("H", team="away", x=glided.x, y=glided.y, poste="MC"), _p("P", x=glided.x - 1, y=glided.y, poste="MC"),
               _p("F", x=70, y=36, poste="MC"), _p("R", team="away", x=70, y=20.0 + FOLLOW_M - 1.0, poste="MC"),
               _p("G", x=60, y=10, poste="MC"), _p("R2", team="away", x=60, y=12, poste="MC")]
    ball = BallState(position=Vec2(40.0, 20.0), velocity=Vec2(10.0, 0.0), receiver="H", last_pass_team="away")
    defense.update(players, ball, None, 0.1)
    assigned = defense.assignments.get("G")
    assert assigned is not None and assigned.role == MARQUAGE and assigned.mate == "R2"


def _opponent_pass(monkeypatch, leaves: bool | None) -> tuple[DefensiveRoles, list[PlayerState], BallState]:
    """Ticket v2-realisme/L188 : passe adverse en vol de (40, 20) vers H, reçue en (60, 34) (point imposé) ; P (domicile)
    presse le receveur, D (domicile) est le plus proche du ballon, sans rôle, à 8,9 m du point de réception et sans
    lecture. `leaves` : tirage d'indiscipline de D forcé (None : non forcé)."""
    from v2engine import defense as defense_module

    center = Vec2(60.0, 34.0)
    monkeypatch.setattr(defense_module, "receiving_point", lambda player, ball: center)
    players = [_p("H", team="away", x=60, y=34, poste="MC"), _p("P", x=59, y=34, poste="MC"),
               _p("D", x=52, y=30, poste="MDC")]
    ball = BallState(position=Vec2(40.0, 20.0), velocity=Vec2(10.0, 0.0), receiver="H", last_pass_team="away")
    defense = DefensiveRoles()
    if leaves is not None:
        defense.leaving["D"] = (leaves, 1e9)
    defense.update(players, ball, None, 0.0)
    return defense, players, ball


def test_virtual_holder_during_a_pass_is_the_receiver_at_his_reception_point(monkeypatch) -> None:
    """Ticket v2-realisme/L188 : `defense.update` expose le porteur sur lequel il attribue les rôles (source unique) :
    pendant une passe en vol, le receveur à son point de réception, à l'arrêt ; sur un ballon libre, aucun."""
    defense, players, ball = _opponent_pass(monkeypatch, None)
    assert defense.pressed_holder.name == "H" and defense.pressed_holder.position == Vec2(60.0, 34.0)
    assert defense.pressed_holder.velocity == Vec2(0.0, 0.0)
    assert defense.assignments["P"].role == PRESSEUR and "D" not in defense.assignments
    defense.update(players, BallState(position=Vec2(40.0, 20.0), velocity=Vec2(10.0, 0.0)), None, 0.1)
    assert defense.pressed_holder is None


def test_unassigned_player_does_not_chase_an_opponent_pass_he_has_not_read(monkeypatch) -> None:
    """Ticket v2-realisme/L188 (D-55) : le plus proche du ballon, sans rôle ni lecture, ne poursuit plus une passe
    adverse qui a un receveur comme un ballon libre ; sorti du bloc (Teamwork), il couvre derrière le presseur du
    receveur, à son point de réception, comme si le receveur avait le ballon."""
    defense, players, ball = _opponent_pass(monkeypatch, True)
    d = next(p for p in players if p.name == "D")
    intention = cerveau.think(d, ball, players, 1.0, None, defense=defense)
    assert intention.role == PRESSEUR and intention.reason == "quitte le bloc, couvre derrière le presseur"
    assert intention.target.distance_to(Vec2(60.0, 34.0)) == pytest.approx(cerveau.COVER_BEHIND_PRESSER_M)
    assert intention.target.x < 60.0  # côté de son but (domicile défend x = 0)


def test_unassigned_player_who_stays_in_the_bloc_holds_it_during_an_opponent_pass(monkeypatch) -> None:
    """Ticket v2-realisme/L188 : sans sortie du bloc, il se replace, comme si le receveur avait le ballon."""
    defense, players, ball = _opponent_pass(monkeypatch, False)
    d = next(p for p in players if p.name == "D")
    assert cerveau.think(d, ball, players, 1.0, None, defense=defense).role == cerveau.REPLACEMENT


def test_leaver_goes_to_the_reception_point_not_the_ball_when_nobody_presses(monkeypatch) -> None:
    """Ticket v2-realisme/L188 : sans presseur affecté au receveur, le joueur sorti du bloc va au receveur, à son point
    de réception, jamais au ballon en vol."""
    defense, players, ball = _opponent_pass(monkeypatch, True)
    del defense.assignments["P"]  # aucun presseur affecté au receveur
    d = next(p for p in players if p.name == "D")
    intention = cerveau.think(d, ball, players, 1.0, None, defense=defense)
    assert intention.role == PRESSEUR and intention.mate == "H"
    assert intention.target == Vec2(60.0, 34.0) and intention.target != ball.position


def test_a_real_loose_ball_or_no_defence_keeps_the_chaser(monkeypatch) -> None:
    """Ticket v2-realisme/L188 : un vrai ballon libre (sans receveur) reste disputé par le plus proche ; sans rôles
    défensifs (scènes), la passe adverse garde l'ancien comportement."""
    defense, players, ball = _opponent_pass(monkeypatch, True)
    d = next(p for p in players if p.name == "D")
    assert cerveau.think(d, ball, players, 1.0, None).role == cerveau.BALLON_LIBRE
    loose = BallState(position=Vec2(40.0, 20.0), velocity=Vec2(10.0, 0.0), last_pass_team="away")
    defense.update(players, loose, None, 0.1)
    assert cerveau.think(d, loose, players, 1.0, None, defense=defense).role == cerveau.BALLON_LIBRE
