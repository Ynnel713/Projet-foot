"""Qui attaque un ballon aérien (ticket v2-realisme/15a2, report fusion-sur-main/04a2, règle de main choisie par le
propriétaire le 29/11/2026) : au lancement, au plus deux joueurs de champ éligibles par équipe au point d'attaque du
15a1 (marge 0 s, epsilon, départage par le nom), receveur éligible toujours retenu, receveur non éligible sans place,
gardien exclu ; sélection tenue jusqu'au premier contact. Le receveur garde sa tête si le ballon est disputé ou sur un
centre dans la surface (réserve A1 du fusion-sur-main/03). Voir .scratch/fusion-sur-main/issues/04a2-*.md."""

from __future__ import annotations

from dataclasses import replace

from v2engine import match
from v2engine.anticipation import aerial_attack
from v2engine.ball_state import BallState
from v2engine.cerveau import LECTURE, RECEVEUR, interpret, perceive
from v2engine.geometry import Vec2
from v2engine.jeu_aerien import AERIAL_ATTACKERS, BALLON_AERIEN, contested, select_attackers
from v2engine.match import TICK_SECONDS, _contact_ceiling, _launch_aerial, _select_aerial, _step_ball
from v2engine.portee import player_body_ceiling_m, player_ceiling_m
from tests.scenes import player

START = Vec2(20.0, 34.0)
PASS_M = 45.0
SPEED = 22.0


def _launched(receiver: str = "R") -> BallState:
    ball = BallState(position=START, velocity=Vec2(SPEED, 0.0), receiver=receiver, last_pass_team="home",
                     last_toucher="Passeur")
    _launch_aerial(ball, PASS_M)
    return ball


def _landing() -> Vec2:
    return START + Vec2(PASS_M, 0.0)


def test_degagement_long_les_deux_plus_aptes_de_chaque_equipe_attaquent_les_autres_non() -> None:
    """Long ballon vers une zone disputée : les deux mieux placés de chaque équipe sont retenus, au plus deux par équipe ;
    les joueurs trop loin ne le sont pas ; le gardien jamais."""
    land = _landing()
    passeur = player("Passeur", "home", START.x, START.y, "MC")
    home = [player("R", "home", land.x - 6.0, land.y, "BU"), player("H2", "home", land.x - 8.0, land.y + 4.0, "MOC"),
            player("H3", "home", land.x - 12.0, land.y - 6.0, "MC"), player("Loin", "home", land.x - 40.0, land.y, "DC")]
    away = [player("A1", "away", land.x + 4.0, land.y, "DC"), player("A2", "away", land.x + 6.0, land.y + 3.0, "DC"),
            player("A3", "away", land.x + 10.0, land.y - 5.0, "MDC"), player("GK", "away", land.x + 8.0, land.y, "GK")]
    ball = _launched()
    chosen = select_attackers(ball, [passeur] + home + away, "home", "R", "Passeur")
    by_team = {t: [n for n, a in sorted(chosen.items(), key=lambda e: e[1].rank) if a.team == t] for t in ("home", "away")}
    assert len(by_team["home"]) == len(by_team["away"]) == AERIAL_ATTACKERS
    assert by_team["home"][0] == "R"  # receveur éligible : toujours retenu, en premier
    assert "Loin" not in chosen and "GK" not in chosen
    margins = {n: aerial_attack(p, ball.position, ball.velocity, ball.z, ball.vz).margin_s
               for p in away if p.poste != "GK" for n in [p.name]}
    assert by_team["away"] == sorted(margins, key=lambda n: -margins[n])[:2]  # meilleures marges
    assert contested(chosen, "home")


def test_receveur_non_eligible_deux_coequipiers_retenus_et_le_receveur_vise_quand_meme_son_point() -> None:
    land = _landing()
    passeur = player("Passeur", "home", START.x, START.y, "MC")
    receveur = player("R", "home", land.x, land.y + 30.0, "BU")  # trop loin : pas à temps
    mates = [player("H1", "home", land.x - 3.0, land.y, "MOC"), player("H2", "home", land.x - 6.0, land.y + 2.0, "MC")]
    ball = _launched()
    assert not aerial_attack(receveur, ball.position, ball.velocity, ball.z, ball.vz).on_time
    chosen = select_attackers(ball, [passeur, receveur] + mates, "home", "R", "Passeur")
    assert "R" not in chosen and set(chosen) == {"H1", "H2"}
    _select_aerial(ball, [passeur, receveur] + mates, passeur, "R", "relance longue")
    seen = perceive(receveur, ball, [passeur, receveur] + mates)
    assert interpret(receveur, ball, seen, False, [passeur, receveur] + mates) == RECEVEUR  # toujours la cible de la passe
    mate_seen = perceive(mates[0], ball, [passeur, receveur] + mates)
    assert interpret(mates[0], ball, mate_seen, False, [passeur, receveur] + mates) == BALLON_AERIEN


def test_egalite_de_marge_departage_par_le_nom_meme_resultat_deux_fois() -> None:
    """Deux défenseurs symétriques par rapport à l'axe du ballon, mêmes notes : même marge ; le nom départage, toujours
    de la même façon."""
    land = _landing()
    passeur = player("Passeur", "home", START.x, START.y, "MC")
    a = player("Zed", "away", land.x + 3.0, land.y + 4.0, "DC")
    b = player("Abel", "away", land.x + 3.0, land.y - 4.0, "DC")
    c = player("Moyen", "away", land.x + 9.0, land.y, "DC")
    ball = _launched()
    first = select_attackers(ball, [passeur, a, b, c], "home", "R", "Passeur")
    second = select_attackers(ball, [passeur, a, b, c], "home", "R", "Passeur")
    assert first == second
    assert first["Abel"].rank == 0 and first["Zed"].rank == 1 and "Moyen" not in first


def test_le_defenseur_retenu_lit_le_ballon_a_son_point_sans_devenir_lecteur_de_passe() -> None:
    land = _landing()
    passeur = player("Passeur", "home", START.x, START.y, "MC")
    receveur = player("R", "home", land.x - 6.0, land.y, "BU")
    defenseur = player("D", "away", land.x + 3.0, land.y, "DC")
    players = [passeur, receveur, defenseur]
    ball = _launched()
    _select_aerial(ball, players, passeur, "R", "relance longue")
    seen = perceive(defenseur, ball, players)
    assert interpret(defenseur, ball, seen, False, players) == LECTURE
    assert seen.read_point == ball.aerial_attackers["D"].point
    assert "D" not in ball.readers  # son rayon de contact reste le sien


def test_ballon_dispute_le_receveur_garde_sa_tete_seul_il_le_laisse_descendre_a_sa_poitrine() -> None:
    land = _landing()
    passeur = player("Passeur", "home", START.x, START.y, "MC")
    receveur = player("R", "home", land.x - 6.0, land.y, "BU")
    alone = _launched()
    _select_aerial(alone, [passeur, receveur], passeur, "R", "relance longue")
    # le passeur n'attaque jamais son propre ballon (réserve A1 de l'expert au 04a2) : seul le receveur est retenu
    assert set(alone.aerial_attackers) == {"R"}
    assert not alone.aerial_contested
    assert _contact_ceiling(receveur, alone, True) == player_body_ceiling_m(receveur)
    disputed = _launched()
    _select_aerial(disputed, [passeur, receveur, player("D", "away", land.x + 3.0, land.y, "DC")], passeur, "R", "relance longue")
    assert disputed.aerial_contested
    assert _contact_ceiling(receveur, disputed, True) == player_ceiling_m(receveur)


def test_centre_du_jeu_dans_la_surface_le_receveur_garde_sa_tete(monkeypatch) -> None:
    """Réserve A1 du fusion-sur-main/03 (« Corriger au ticket 04 ») : centre du jeu vers un coéquipier dans la surface,
    sans défenseur retenu : le receveur visé touche de la tête, comme sur un centre de coup de pied arrêté."""
    from v2engine.decision import Action
    ailier = player("Ailier", "home", 92.0, 6.0, "AD")
    buteur = player("Buteur", "home", 96.0, 34.0, "BU")
    ball = BallState(position=ailier.position, velocity=Vec2(0.0, 0.0), holder="Ailier")
    action = Action("pass", 1.0, target=buteur, lofted=True, cross=True)
    match._execute(ball, ailier, action, [ailier, buteur], [], Vec2(105.0, 34.0), None, 0.0, False, None, None, lost=False)
    assert ball.set_piece_cross and ball.head_for_receiver
    assert "Ailier" not in ball.aerial_attackers and ball.aerial_kind == "centre"  # le centreur n'est pas retenu
    assert _contact_ceiling(buteur, ball, True) == player_ceiling_m(buteur)


def test_selection_tenue_jusqu_au_premier_contact_puis_effacee() -> None:
    land = _landing()
    passeur = player("Passeur", "home", START.x, START.y, "MC")
    receveur = player("R", "home", land.x - 6.0, land.y, "BU")
    ball = _launched()
    _select_aerial(ball, [passeur, receveur], passeur, "R", "relance longue")
    kept = dict(ball.aerial_attackers)
    _step_ball(ball, TICK_SECONDS, [], 0.0)  # personne au contact : en vol, sélection tenue
    assert ball.aerial_attackers == kept
    for i in range(200):
        _step_ball(ball, TICK_SECONDS, [], (i + 1) * TICK_SECONDS)
        if ball.landed:
            break
    assert ball.landed and ball.aerial_attackers == {} and ball.aerial_from is None


def test_le_passeur_n_est_jamais_retenu_meme_seul_eligible() -> None:
    """Au lancement, le ballon est aux pieds du passeur (« à temps » à marge nulle) : il n'est pas retenu, et personne
    d'autre ne l'étant, son équipe n'a aucun joueur retenu (réserve A1 de l'expert au 04a2)."""
    land = _landing()
    passeur = player("Passeur", "home", START.x, START.y, "MC")
    loin = player("R", "home", land.x, land.y + 35.0, "BU")
    ball = _launched()
    assert select_attackers(ball, [passeur, loin], "home", "R", "Passeur") == {}
    _select_aerial(ball, [passeur, loin], passeur, "R", "relance longue")
    assert "Passeur" not in ball.aerial_attackers
    seen = perceive(passeur, ball, [passeur, loin])
    assert interpret(passeur, ball, seen, False, [passeur, loin]) != BALLON_AERIEN


def test_selection_tracee_une_fois_par_ballon_lance() -> None:
    import random
    from ligue1sim.clubs import load_clubs
    from ligue1sim.season import CLUBS_PATH
    from v2engine.match import simulate_match
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    random.seed(20261129)
    trace = simulate_match(clubs[0], clubs[1], duration_minutes=15.0, tick_seconds=0.1)
    assert trace.aerial, "aucun ballon aérien en 15 minutes"
    for record in trace.aerial:
        assert len(record.players) <= AERIAL_ATTACKERS and len(record.players) == len(record.points)
        assert record.kind is not None
    # une ligne par équipe et par ballon lancé
    assert len(trace.aerial) % 2 == 0
