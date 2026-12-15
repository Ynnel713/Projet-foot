"""Relevé des centres (ticket v2-realisme/31a) : géométrie des zones relevées, et moteur inchangé par le relevé."""

from __future__ import annotations

import pytest

from scripts.mesure_centres import aggregate, at_edge, box_distance, play, zone_distance
from v2engine.geometry import Vec2


def test_zone_distance_home_attacks_right() -> None:
    assert zone_distance("home", Vec2(90.0, 5.0)) == 0.0  # dans la zone (15 m de la ligne, côté touche)
    assert zone_distance("home", Vec2(60.0, 5.0)) == pytest.approx(10.0)  # 45 m de la ligne : 10 m trop loin
    assert zone_distance("home", Vec2(90.0, 34.0)) == pytest.approx(20.16)  # dans l'axe : 20,16 m vers la touche
    assert zone_distance("away", Vec2(15.0, 63.0)) == 0.0  # l'extérieur attaque vers x = 0


def test_box_distance_and_edge() -> None:
    assert box_distance("home", Vec2(100.0, 34.0)) == 0.0
    assert box_distance("home", Vec2(83.5, 34.0)) == pytest.approx(5.0)
    assert at_edge("home", Vec2(85.0, 34.0))  # 20 m de la ligne, dans l'axe
    assert not at_edge("home", Vec2(95.0, 34.0))  # dans la surface
    assert not at_edge("home", Vec2(85.0, 5.0))  # hors de la largeur de la surface
    assert at_edge("away", Vec2(20.0, 30.0))


def test_probe_leaves_the_match_unchanged() -> None:
    """Mêmes empreintes avec et sans relevé : les branchements ne tirent rien et ne changent rien. 16 min de jeu : depuis
    la garde derrière le ballon (report fusion-sur-main/05c), les 3 premières minutes du match 0 n'ont plus d'entrée dans
    la zone ; depuis les cibles de course (fusion-sur-main/05d), 5 min non plus ; 8 min en ont 6 (la durée change aussi
    l'instant de la mi-temps, donc toute la trajectoire du match) ; depuis la largeur tenue (v2-realisme/09b, lot L04), 8 min
    n'en ont plus, 10 min en ont 2, 12 min en ont 7 ; depuis les demi-espaces (v2-realisme/09c, lot L05), 12 min n'en
    ont plus, 14 min en ont 4, 16 min en ont 10."""
    probed = play(0, duration_minutes=16.0, probe=True)
    plain = play(0, duration_minutes=16.0, probe=False)
    assert probed["empreinte"] == plain["empreinte"]
    assert probed["compteurs"].get("entrées dans la zone", 0) > 0
    summary = aggregate([probed])
    assert summary["matchs"] == 1 and "centres joués, par équipe et par match" in summary


def test_per_attacker_line_measure_is_recorded() -> None:
    """Mesure par attaquant (ticket v2-realisme/31b) : écart à la ligne relevé à l'entrée, distribution en quartiles.
    16 min de jeu (3 min sur la branche) : sur la base (report fusion-sur-main/05a), les 3 premières minutes du match 0
    ne donnent que 2 écarts, sous les 4 qu'exigent les quartiles ; 8 min en donnaient 9. Depuis la largeur tenue
    (v2-realisme/09b, lot L04), 8 min n'en donnent aucun : 12 min en donnent 7. Depuis les demi-espaces (v2-realisme/09c,
    lot L05), 12 min n'en donnent aucun : 16 min."""
    probed = play(0, duration_minutes=16.0, probe=True)
    assert "à l'entrée : ligne du hors-jeu (m)" in probed["valeurs"]
    summary = aggregate([probed])
    assert "à l'entrée : écart à la ligne, par attaquant (m) : quartiles" in summary


def test_line_split_between_ball_and_defence() -> None:
    """Réserve A1 du 31b0 : avant-dernier défenseur et porteur relevés à part de la ligne du hors-jeu. 16 min de jeu :
    depuis l'attaque de la surface (report fusion-sur-main/05b), les 3 premières minutes du match 0 n'ont qu'une entrée,
    sans relevé 1 s après ; depuis la table de coupe près du passeur (ticket v2-realisme/47), 8 min n'en ont plus
    qu'une ; 12 min en ont 6 ; depuis les demi-espaces (v2-realisme/09c, lot L05), 12 min n'en ont plus : 16 min ; depuis
    les appels en arc de côté (lot v2-realisme/L06b), 16 min n'ont plus de relevé 1 s après, 18 min en ont 1, 20 min 4 ;
    depuis le retrait du retour derrière le ballon (v2-realisme/L140c), 20 min n'en ont plus, 22 min en ont 8."""
    probed = play(0, duration_minutes=22.0, probe=True)
    for key in ("à l'entrée : avant-dernier défenseur (m)", "à l'entrée : porteur (m)",
                "1 s après l'entrée : avant-dernier défenseur (m)"):
        assert key in probed["valeurs"]
    assert sum(c for k, c in probed["compteurs"].items() if k.startswith("à l'entrée : ligne tenue par ")) > 0


def test_paired_retreat_on_the_same_episodes() -> None:
    """Réserve A1 du passage 2 (31b0) : recul de l'avant-dernier défenseur mesuré sur les mêmes passages. 16 min de jeu,
    comme ci-dessus (report fusion-sur-main/05b, ticket v2-realisme/47, lot L05) ; 20 min depuis le lot L06b ; 22 min
    depuis le L140c."""
    probed = play(0, duration_minutes=22.0, probe=True)
    assert "1 s après l'entrée : recul de l'avant-dernier défenseur depuis l'entrée (m)" in probed["valeurs"]
    assert "1 s après l'entrée : avant-dernier défenseur à l'entrée, mêmes passages (m)" in probed["valeurs"]


def test_zones_occupied_at_the_cross_are_counted() -> None:
    """Ticket v2-realisme/31c : zones de la surface occupées (3 m ou moins de leur point) au départ du centre."""
    from scripts.mesure_centres import CrossProbe
    from tests.scenes import player
    probe = CrossProbe()
    crosser = player("AD", x=92.0, y=6.0, poste="AD")  # côté y < 34 : premier poteau en (101, 31)
    mates = [player("BU", x=100.0, y=31.5, poste="BU"), player("AG", x=99.0, y=39.0, poste="AG"),
             player("MOC", x=80.0, y=34.0, poste="MOC")]
    rivals = [player("D", "away", x=98.0, y=34.0, poste="DC"), player("E", "away", x=97.0, y=30.0, poste="DC"),
              player("G", "away", x=104.0, y=34.0, poste="GK")]
    probe._snapshot("au départ du centre", crosser, [crosser] + mates + rivals)
    assert probe.count["au départ du centre : zone occupée : premier poteau"] == 1
    assert probe.count["au départ du centre : zone occupée : second poteau"] == 1
    assert probe.count["au départ du centre : zone occupée : point de penalty"] == 0
    assert probe.values["au départ du centre : zones occupées"] == [2]


def test_zones_and_speed_at_the_cross_arrival_are_recorded() -> None:
    """Ticket v2-realisme/31d (réserve A1) : zones occupées et vitesse des attaquants de surface à l'arrivée du centre."""
    from scripts.mesure_centres import CrossProbe
    from tests.scenes import player
    probe = CrossProbe()
    bu = player("BU", x=100.0, y=31.5, poste="BU")
    bu.velocity = Vec2(4.0, 0.0)
    probe.roles["BU"] = "attaque de la surface"
    probe.cross_side = -1.0
    probe._arrival("home", [bu, player("MOC", x=80.0, y=34.0, poste="MOC")])
    assert probe.values["à l'arrivée du centre : zones occupées"] == [1]  # premier poteau
    assert probe.values["à l'arrivée du centre : vitesse, attaquant de surface (m/s)"] == [4.0]


def test_target_distance_to_the_aim_at_the_cross_arrival() -> None:
    """Réserve A1 du 43g : à l'arrivée du centre, distance du receveur visé au point visé, coureur qui arrive (visé
    ailleurs qu'où il était) ou déjà dans la surface."""
    from scripts.mesure_centres import CrossProbe
    from tests.scenes import player
    probe = CrossProbe()
    bu = player("BU", x=96.0, y=34.0, poste="BU")
    probe.cross_aim = ("BU", Vec2(94.0, 34.0), True)
    probe._arrival("home", [bu])
    assert probe.values["à l'arrivée du centre : receveur visé (coureur qui arrive), distance au point visé (m)"] == [2.0]
    assert probe.cross_aim is None  # une mesure par centre
    probe.cross_aim = ("BU", Vec2(96.0, 37.0), False)
    probe._arrival("home", [bu])
    assert probe.values["à l'arrivée du centre : receveur visé (déjà dans la surface), distance au point visé (m)"] == [3.0]


def test_header_diagnosis_classifies_the_cushion() -> None:
    """Ticket v2-realisme/43h : cause d'un amorti de l'attaquant au premier contact d'un centre (tir impossible au-delà
    de 16 m, amorti meilleur en valeur réelle, geste de la tête meilleur mais amorti pris)."""
    from scripts.mesure_centres import CrossProbe
    from tests.scenes import player
    from v2engine.decision import Action
    goal = Vec2(105.0, 34.0)
    mate = player("AG", x=98.0, y=30.0, poste="AG")

    def diagnose(x: float, kept, action) -> CrossProbe:
        probe = CrossProbe()
        holder = player("BU", x=x, y=34.0, poste="BU")
        probe._header_diagnosis({"holder": holder, "options": kept, "kept": kept, "goal": goal,
                                 "players": [holder, mate], "ball_velocity": Vec2(-10.0, 0.0)}, action)
        return probe
    dribble = Action("dribble", 0.30, point=Vec2(97.0, 34.0))
    shot = Action("shot", 0.20)
    far = diagnose(80.0, [dribble], None)  # 25 m du but : pas de tir de la tête
    assert far.count["tête d'attaquant au premier contact, amorti : cause : tir impossible, plus de 16 m"] == 1
    worse = diagnose(95.0, [dribble, shot], None)  # tir possible, mais le jeu au pied vaut plus
    assert worse.count["tête d'attaquant au premier contact, amorti : cause : amorti meilleur en valeur réelle"] == 1
    assert worse.values["tête d'attaquant au premier contact, amorti avec tir possible : valeur du tir de la tête"] == [0.2]
    misread = diagnose(95.0, [Action("shot", 0.40), dribble], None)  # le tir valait plus : erreur de perception
    assert misread.count["tête d'attaquant au premier contact, amorti : cause : geste de la tête meilleur, amorti pris "
                         "(perception)"] == 1
    taken = diagnose(95.0, [Action("shot", 0.40), dribble], Action("shot", 0.40))
    assert taken.count["tête d'attaquant au premier contact : geste tir"] == 1
    assert not any("amorti : cause" in k for k in taken.count)
    assert worse.let_drop_by == "BU" and taken.let_drop_by is None  # amorti : il laisse descendre (43i), issue suivie


def test_first_contact_after_a_cross_is_classified() -> None:
    """Ticket v2-realisme/43f : premier contact après un centre, lu dans la trace (tête et son geste, contrôle, gardien,
    aucun contact en 4 s) ; à égalité, la tête passe avant le contrôle qui suit un amorti."""
    from types import SimpleNamespace as NS

    from scripts.mesure_centres import CrossProbe
    probe = CrossProbe()
    probe.crosses = [("home", 60.0), ("home", 120.0), ("home", 180.0), ("away", 240.0), ("home", 300.0)]
    trace = NS(headers=[NS(minute=61.5 / 60.0, team="home", gesture="tir", x=95.0, y=34.0),  # centre 1 : tête de l'attaquant
                        NS(minute=121.0 / 60.0, team="away", gesture="dégagement"),  # centre 2 : tête du défenseur...
                        NS(minute=241.0 / 60.0, team="away", gesture="amorti")],  # centre 4 : amorti du centreur
               receptions=[NS(minute=121.0 / 60.0, team="home", poste="BU"),  # ... avant ce contrôle, même instant
                           NS(minute=182.0 / 60.0, team="away", poste="GK"),  # centre 3 : capté par le gardien
                           NS(minute=241.0 / 60.0, team="away", poste="AG"),  # contrôle après l'amorti
                           NS(minute=306.0 / 60.0, team="home", poste="BU")])  # centre 5 : 6 s plus tard, hors fenêtre
    probe._first_contacts(trace)
    trace.shots, trace.home_goals, trace.away_goals = [NS(minute=61.5 / 60.0, player="X", outcome="but", origin="centre",
                                                          team="home")], 1, 0
    for h, name in zip(trace.headers, ("X", "Y", "Z")):
        h.player = name
    probe.crosses = []
    probe.finish(trace)  # tirs et buts de la tête (43i) : la tête « tir » de X et son but au même instant
    assert probe.count["tirs de la tête"] == 1 and probe.count["buts de la tête"] == 1
    assert probe.count["tirs de la tête à moins de 16 m"] == 1  # à 10 m du but (réserve A2 du 43i)
    assert probe.count["premier contact : tête, attaquant"] == 2  # centres 1 et 4 (l'extérieur centre au 4)
    assert probe.count["premier contact : tête, défenseur"] == 1
    assert probe.count["premier contact : gardien"] == 1
    assert probe.count["premier contact : aucun en 4 s (sortie, ballon libre)"] == 1
    assert probe.count["tête au premier contact, attaquant : geste tir"] == 1
    assert probe.count["tête au premier contact, attaquant : geste amorti"] == 1
    assert probe.count["tête au premier contact, défenseur : geste dégagement"] == 1
