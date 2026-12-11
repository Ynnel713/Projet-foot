"""Sonde de trace du déplacement sans ballon (tickets v2-realisme/L112 et L112b) : moteur inchangé avec la sonde,
causes relevées, raisons du marquage et du suivi (A1), invariants par rôle des deux équipes (A3), analyse lisible sur
un match court."""

from __future__ import annotations

from scripts import mesure_recuperations, sonde_trace_sans_ballon


def test_trace_probe_leaves_the_engine_unchanged() -> None:
    result = sonde_trace_sans_ballon.play(0, 8.0)
    assert result["empreinte"] == mesure_recuperations.play(0, 8.0, probe=False)["empreinte"]
    assert result["rôles par cause"] and result["arrêts par cause"] and result["écarts"]
    assert result["A1 pas-attaquant dangereux"] > 0 and result["A1 suivi pas-receveur"] > 0
    assert result["A1 suivi bascules"]
    assert any(k.startswith("défense|") for k in result["inv temps"])
    assert any(k.startswith("possession|") for k in result["inv temps"])
    assert result["inv discontinuités"]
    out = sonde_trace_sans_ballon.analyse([result])
    assert "arrêts, par ce qui les précède" in out
    assert "A1 : suivi du pressing d'équipe, receveur lâché ou repris, par raison" in out
    assert "invariants par rôle (équipe | rôle), discontinuité hors mouvement légitime" in out
    assert result["L118a événements"] and result["L118a changements"]
    assert any(k.startswith("L118a : changements de rôle de cause « ballon », par sous-cause") for k in out)


def test_legitimate_motion_follows_what_the_target_tracks() -> None:
    """Réserve A1 de l'expert au L112b : un joueur immobile qui tient sa place ne compte pas la vitesse du ballon comme
    une discontinuité de sa cible ; l'appel (espace choisi) est hors invariants."""
    from v2engine.cerveau import Intention
    from v2engine.geometry import Vec2

    probe = sonde_trace_sans_ballon.Probe()
    still = Vec2(30.0, 20.0)
    probe.positions, probe.positions2 = {"a": still}, {"a": still}
    probe.prev_ball2, probe.prev_ball = (Vec2(50.0, 34.0), 0.9), (Vec2(52.0, 34.0), 1.0)  # ballon : 2 m en un pas

    class Player:
        name = "a"
        position = still

    holding = Intention("tenir sa place", "tenir sa place", still, situation="possession installée")
    legit = probe._legit(Player(), holding, 1.0)
    assert legit is not None and (holding.target - still - legit).length() / 0.1 < 1e-9
    assert probe._legit(Player(), Intention("appel", "se démarquer", Vec2(60.0, 30.0)), 1.0) is None


def test_ball_events_split_pass_start_reception_and_change_of_holder() -> None:
    """L118a : début de passe, fin de passe (réception par l'équipe du passeur) et changement de porteur."""
    event, group = sonde_trace_sans_ballon._ball_event, sonde_trace_sans_ballon._event_group
    assert event(("tenu", "A", "home"), ("tenu", "A", "home")) is None
    assert event(("tenu", "A", "home"), ("passe", None, "home")) == "début de passe"
    assert event(("passe", None, "home"), ("tenu", "B", "home")) == "fin de passe (réception)"
    assert event(("passe", None, "home"), ("tenu", "X", "away")) == "interception"
    assert event(("tenu", "A", "home"), ("tenu", "X", "away")) == "tacle ou duel"
    assert event(("libre", None, "home"), ("tenu", "B", "home")) == "ballon libre repris par l'équipe"
    assert event(("tenu", "A", "home"), ("arrêté", None, "home")) == "arrêt de jeu"
    assert group("fin de passe (réception)") == "fin de passe" and group("début de passe") == "début de passe"
    assert group("interception") == group("ballon libre repris par l'équipe") == "changement de porteur"
