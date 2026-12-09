"""Transition attaque-défense (ticket v2-collectif/10) : réaction à la perte (délai d'Anticipation), contre-pressing des
joueurs proches du ballon (hors les deux plus reculés), repli des autres à l'intensité de leur Work Rate."""

from __future__ import annotations

import random

from scenes import seed_scene
from v2engine import cerveau
from v2engine.ball_state import BallState
from v2engine.bloc import Bloc
from v2engine.cerveau import APPEL, REPLI, Intention, think
from v2engine.defense import (DANGER_ZONE_M, FOLLOW_M, THREAT_MIN_SPEED_MPS, DefensiveRoles, ThreatRead,
                              retreat_intensity, retreat_urgent, threat_time_s, urgency_margin_s)
from v2engine.geometry import Vec2
from v2engine.movement import PlayerState
from v2engine.situation import POSSESSION_INSTALLEE, TRANSITION_DEFENSIVE, TRANSITION_OFFENSIVE


def _p(name: str, team: str = "home", x: float = 50.0, y: float = 34.0, poste: str = "MC", **attributes: int) -> PlayerState:
    return PlayerState(name=name, team=team, poste=poste, position=Vec2(x, y), velocity=Vec2(0.0, 0.0), pace=60,
                       acceleration=60, stamina=60, home_target=Vec2(x, y),
                       attributes={k.replace("_", " "): v for k, v in attributes.items()} or None)


def _loss(players: list[PlayerState], winner: str, situations: dict[str, str] | None) -> DefensiveRoles:
    """« Perdant » (domicile) a le ballon, puis `winner` (extérieur) le prend : une perte de domicile."""
    defense = DefensiveRoles()
    loser = next(p for p in players if p.name == "Perdant")
    defense.update(players, BallState(position=loser.position, velocity=Vec2(0.0, 0.0), holder="Perdant"), None, 0.0)
    holder = next(p for p in players if p.name == winner)
    defense.update(players, BallState(position=holder.position, velocity=Vec2(0.0, 0.0), holder=winner), None, 0.1,
                   situations)
    return defense


def _scene(holder_poste: str = "MC") -> list[PlayerState]:
    # domicile attaque vers x croissant : il perd le ballon à 70 m ; « Gagnant » le prend juste devant lui
    return [_p("Perdant", x=70, Teamwork=99), _p("Proche", x=62, y=40, Teamwork=99), _p("Loin", x=68, y=8, Teamwork=99),
            _p("Arrière1", x=58, y=30, poste="DC", Teamwork=99), _p("Arrière2", x=58, y=38, poste="DC", Teamwork=99),
            _p("Gagnant", team="away", x=71, poste=holder_poste), _p("R1", team="away", x=64, y=44),
            _p("R2", team="away", x=50, y=12)]


def test_loss_starts_a_counter_press_followed_near_the_ball_but_not_by_the_deepest() -> None:
    seed_scene(1)  # le module `random` ne tire plus pour la défense : les flux suivent la graine (ticket v2-realisme/01b)
    players = _scene()
    defense = _loss(players, "Gagnant", {"home": TRANSITION_DEFENSIVE, "away": TRANSITION_OFFENSIVE})
    assert defense.trigger_until["home"] > 0.1
    assert defense.follows["Proche"] and defense.follows["Perdant"]  # à 15 m ou moins, Teamwork 99 : 95 %
    assert players[2].position.distance_to(players[5].position) > FOLLOW_M and not defense.follows["Loin"]
    # les deux plus reculés protègent l'axe, même à moins de 15 m du ballon
    assert not defense.follows["Arrière1"] and not defense.follows["Arrière2"]


def test_no_counter_press_on_a_goalkeeper_catch_nor_without_a_transition() -> None:
    assert "home" not in _loss(_scene("GK"), "Gagnant", {"home": TRANSITION_DEFENSIVE}).trigger_until
    # engagement après un but : la situation n'est pas une transition
    assert "home" not in _loss(_scene(), "Gagnant", {"home": "défense placée"}).trigger_until
    assert "home" not in _loss(_scene(), "Gagnant", None).trigger_until


def _bloc_scene(work_rate: int) -> tuple[PlayerState, BallState, list[PlayerState], Bloc]:
    ahead = _p("Devant", x=80, y=34, Work_Rate=work_rate, Teamwork=99)
    holder = _p("Porteur", team="away", x=60, y=34)
    players = [ahead, _p("D", x=30, y=34), holder, _p("A2", team="away", x=90, y=34)]
    bloc = Bloc.from_players(players)
    return ahead, BallState(position=holder.position, velocity=Vec2(0.0, 0.0), holder="Porteur"), players, bloc


def test_player_ahead_of_the_ball_retreats_at_his_work_rate_intensity() -> None:
    intensities = {}
    for note in (99, 11):
        ahead, ball, players, bloc = _bloc_scene(note)
        ball.threat_reads["Devant"] = ThreatRead(0.0)  # sans erreur de jugement (Decisions) : test déterministe
        intention = think(ahead, ball, players, 1.0, {}, TRANSITION_DEFENSIVE, bloc, DefensiveRoles())
        assert intention.role == REPLI and intention.action == "se replier"
        assert intention.target.x < ahead.position.x  # il revient vers son but
        intensities[note] = intention.intensity
        # contexte « repli après la perte » depuis le ticket v2-attributs-contextes/03 (Work Rate 0,7, Teamwork 0,3) ;
        # porteur arrêté à 60 m de son but : il a le temps, course de retour sans sprint (ticket v2-realisme/L108b)
        assert intention.intensity == retreat_intensity(ahead, urgent=False)
    assert intensities[99] > intensities[11]


def _race(holder_x: float, holder_vx: float, player_x: float = 75.0, **attributes: int):
    """Course contre la menace (ticket v2-realisme/L108b) : domicile défend x = 0, sa place dans le bloc à x = 40 ;
    l'adversaire porte le ballon en `holder_x` à `holder_vx` m/s (négatif : vers le but de domicile)."""
    player = _p("Devant", x=player_x, y=34, **attributes)
    holder = _p("Porteur", team="away", x=holder_x, y=34)
    holder.velocity = Vec2(holder_vx, 0.0)
    ball = BallState(position=holder.position, velocity=holder.velocity, holder="Porteur")
    return player, ball, [player, holder]


def test_the_threat_time_runs_to_the_danger_zone_at_the_rival_speed() -> None:
    assert (DANGER_ZONE_M, THREAT_MIN_SPEED_MPS) == (35.0, 4.0)
    assert threat_time_s("home", Vec2(58.0, 34.0), Vec2(-7.0, 0.0)) == (58.0 - 35.0) / 7.0  # contre lancé
    assert threat_time_s("home", Vec2(60.0, 34.0), Vec2(2.0, 0.0)) == 25.0 / 4.0  # il temporise : au moins 4 m/s
    assert threat_time_s("home", Vec2(30.0, 34.0), Vec2(0.0, 0.0)) == 0.0  # déjà dans la zone de danger
    assert threat_time_s("away", Vec2(47.0, 34.0), Vec2(7.0, 0.0)) == (105.0 - 47.0 - 35.0) / 7.0


def test_each_player_races_the_threat_instead_of_a_halfway_switch() -> None:
    """Ticket v2-realisme/L108b, réserve A2 refusée : plus d'interrupteur à la ligne médiane. Contre lancé à 58 m de son
    but (7 m/s) : il sprinte, ballon encore dans la moitié adverse ; porteur arrêté à 45 m, dans sa moitié, joueur
    proche de sa place : il revient sans sprinter."""
    player, ball, players = _race(58.0, -7.0)
    ball.threat_reads["Devant"] = ThreatRead(0.0)
    calm = retreat_intensity(player, urgent=False)
    assert retreat_urgent(player, ball, players, Vec2(40.0, 34.0), calm, 0.0)
    player, ball, players = _race(45.0, 0.0, player_x=44.0)
    ball.threat_reads["Devant"] = ThreatRead(0.0)
    assert not retreat_urgent(player, ball, players, Vec2(40.0, 34.0), calm, 0.0)


def test_anticipation_and_work_rate_make_players_leave_at_different_moments() -> None:
    """Même scène, à la limite : le bon lecteur (Anticipation, délai de réaction) part, l'autre pas encore ; le gros
    travailleur (Work Rate, marge 99 -> 1 s, 11 -> 0 s) part avant d'être battu, le paresseux seulement battu."""
    def leaves(holder_x: float, **attributes: int) -> bool:
        player, ball, players = _race(holder_x, -6.0, **attributes)
        ball.threat_reads["Devant"] = ThreatRead(0.0)
        return retreat_urgent(player, ball, players, Vec2(40.0, 34.0), 0.625, 0.0)
    probe = _p("P", Work_Rate=99)
    assert urgency_margin_s(probe) == 1.0 and urgency_margin_s(_p("P", Work_Rate=11)) == 0.0
    edges = {}
    for key, attributes in (("lecteur", {"Anticipation": 99}), ("lent", {"Anticipation": 11}),
                            ("travailleur", {"Work_Rate": 99}), ("paresseux", {"Work_Rate": 11})):
        edges[key] = max(x / 2.0 for x in range(100, 200) if leaves(x / 2.0, **attributes))  # porteur le plus loin
    assert edges["lecteur"] > edges["lent"] + 1.0  # le bon lecteur part quand la menace est encore loin
    assert edges["travailleur"] > edges["paresseux"] + 1.0


def test_decisions_misjudges_the_threat_once_per_episode_and_a_sprint_lasts_until_behind_the_ball() -> None:
    random_errors = []
    for seed in range(40):
        seed_scene(seed)
        player, ball, players = _race(70.0, -5.0, Decisions=11)
        retreat_urgent(player, ball, players, Vec2(40.0, 34.0), 0.625, 0.0)
        read = ball.threat_reads["Devant"]
        retreat_urgent(player, ball, players, Vec2(40.0, 34.0), 0.625, 0.1)
        assert ball.threat_reads["Devant"] is read  # un seul tirage par épisode sans ballon
        random_errors.append(read.error)
    assert min(random_errors) < -0.5 and max(random_errors) > 0.5  # Decisions 11 : erreur large (écart-type 1,1)
    player, ball, players = _race(58.0, -7.0)
    ball.threat_reads["Devant"] = ThreatRead(0.0)
    assert retreat_urgent(player, ball, players, Vec2(40.0, 34.0), 0.625, 0.0)
    players[1].velocity = Vec2(0.0, 0.0)  # le porteur s'arrête : parti au sprint, il le reste tant qu'il est devant
    assert retreat_urgent(player, ball, players, Vec2(40.0, 34.0), 0.625, 0.1)
    player.position = Vec2(55.0, 34.0)  # revenu derrière le ballon : il juge de nouveau
    assert not retreat_urgent(player, ball, players, Vec2(54.0, 34.0), 0.625, 0.2)
    ball.holder = "Devant"  # son équipe a le ballon : l'épisode est fini
    assert not retreat_urgent(player, ball, players, Vec2(54.0, 34.0), 0.625, 0.3) and "Devant" not in ball.threat_reads


def test_the_threat_read_is_forgotten_when_his_team_wins_the_ball_through_the_real_brain() -> None:
    """Réserve A1 de l'expert (passage 2) : l'épisode finit quand son équipe a le ballon, quel que soit son rôle (le
    match appelle `think` à chaque pas pour chaque joueur ; avec le ballon, il n'est ni en repli ni en replacement).
    À la perte suivante : nouveau tirage de Decisions, verrou de sprint levé."""
    seed_scene(3)
    ahead, ball, players, bloc = _bloc_scene(55)
    stale = ball.threat_reads["Devant"] = ThreatRead(-5.0, sprinting=True)  # lecture d'un épisode précédent
    mate = _p("Coéquipier", x=50, y=20)
    players = players + [mate]
    won = BallState(position=mate.position, velocity=Vec2(0.0, 0.0), holder="Coéquipier")
    won.threat_reads = ball.threat_reads
    think(ahead, won, players, 1.0, {}, POSSESSION_INSTALLEE, bloc, DefensiveRoles())
    assert "Devant" not in won.threat_reads
    lost = BallState(position=Vec2(60.0, 34.0), velocity=Vec2(0.0, 0.0), holder="Porteur")
    lost.threat_reads = won.threat_reads
    intention = think(ahead, lost, players, 1.1, {}, TRANSITION_DEFENSIVE, bloc, DefensiveRoles())
    fresh = lost.threat_reads["Devant"]
    assert fresh is not stale and fresh.error != -5.0
    assert intention.role == REPLI and (intention.intensity == retreat_intensity(ahead, urgent=False)) != fresh.sprinting


def test_a_sprint_ends_once_he_reaches_his_place_even_ahead_of_the_ball() -> None:
    """Réserve A2 de l'expert (passage 2) : l'attaquant qui reste haut rejoint sa place devant le ballon ; arrivé
    (`bloc.ARRIVAL_M`), il juge de nouveau au lieu de garder le sprint."""
    player, ball, players = _race(58.0, -7.0)
    ball.threat_reads["Devant"] = ThreatRead(0.0, sprinting=True)
    players[1].velocity = Vec2(0.0, 0.0)  # porteur arrêté : plus de menace pressante
    far = Vec2(60.0, 34.0)  # sa place, devant le ballon, à 15 m : le verrou tient
    assert retreat_urgent(player, ball, players, far, 0.625, 0.0)
    place = Vec2(75.5, 34.0)  # arrivé à 0,5 m de sa place, toujours devant le ballon : le verrou se lève
    assert not retreat_urgent(player, ball, players, place, 0.625, 0.1)
    assert not ball.threat_reads["Devant"].sprinting


def test_a_pass_to_a_runner_sets_the_threat_once_read() -> None:
    """Passe adverse en profondeur vers un coureur lancé : la menace vient du coureur, une fois la passe lue (délai de
    réaction d'Anticipation) ; avant, du ballon."""
    player = _p("Devant", x=75, y=34)
    runner = _p("Coureur", team="away", x=45, y=20)
    runner.velocity = Vec2(-8.0, 0.0)
    ball = BallState(position=Vec2(70.0, 34.0), velocity=Vec2(5.0, -2.0), receiver="Coureur", last_pass_team="away")
    ball.threat_reads["Devant"] = ThreatRead(0.0)
    players = [player, runner]
    assert not retreat_urgent(player, ball, players, Vec2(40.0, 34.0), 0.625, 0.0)  # pas encore lue : le ballon, loin
    assert retreat_urgent(player, ball, players, Vec2(40.0, 34.0), 0.625, 1.0)  # lue : le coureur, à 10 m de la zone


def test_retreat_ignores_the_teamwork_tolerance_but_only_in_defensive_transition() -> None:
    ahead, ball, players, bloc = _bloc_scene(55)
    place = bloc.target(ahead, ball.position, TRANSITION_DEFENSIVE, 60.0)
    near = PlayerState(**{**ahead.__dict__, "position": place + Vec2(1.5, 0.0)})  # sous sa tolérance (Teamwork 99 : 2 m)
    assert think(near, ball, players, 1.0, {}, TRANSITION_DEFENSIVE, bloc, DefensiveRoles()).role == REPLI
    assert think(near, ball, players, 1.0, {}, "défense placée", bloc, DefensiveRoles()).role == cerveau.REPLACEMENT


def test_until_he_perceives_the_loss_he_keeps_his_attacking_intention() -> None:
    ahead, ball, players, bloc = _bloc_scene(55)
    run = Intention(APPEL, "se démarquer", Vec2(95.0, 20.0), situation=POSSESSION_INSTALLEE)
    # situation perçue encore offensive (délai de réaction d'Anticipation, `SituationTracker.perceived`)
    assert think(ahead, ball, players, 1.0, {}, POSSESSION_INSTALLEE, bloc, DefensiveRoles(), previous=run) is run
    assert think(ahead, ball, players, 1.0, {}, TRANSITION_DEFENSIVE, bloc, DefensiveRoles(), previous=run).role == REPLI
    # un rôle défensif n'est pas prolongé
    hold = Intention(cerveau.REPLACEMENT, "tenir sa place", ahead.position)
    assert think(ahead, ball, players, 1.0, {}, POSSESSION_INSTALLEE, bloc, DefensiveRoles(), previous=hold) is not hold
