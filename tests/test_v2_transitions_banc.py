"""Mesures des transitions (ticket v2-realisme/10n, lot L03) : durée du contre-pressing, joueurs projetés après une
récupération, tirs, grosses occasions et buts de l'adversaire dans les 15 s d'une perte. Scènes contrôlées nourries au
collecteur, moteur inchangé."""

from __future__ import annotations

from types import SimpleNamespace

from scripts import v2_indicators as ind
from v2engine.geometry import Vec2
from v2engine.movement import PlayerState


def _p(name: str, team: str, x: float, y: float, poste: str = "MC") -> PlayerState:
    return PlayerState(name=name, team=team, poste=poste, position=Vec2(x, y), velocity=Vec2(0.0, 0.0),
                       pace=60, acceleration=60, stamina=60, home_target=Vec2(x, y))


def _ball(x: float, y: float, holder: str | None = None, restart=None):
    return SimpleNamespace(position=Vec2(x, y), holder=holder, receiver=None, restart=restart)


def _play(c: ind.Collector, frames) -> None:
    """`frames` : (instant, joueurs, ballon), joués tick par tick de 0,1 s, le dernier état répété jusqu'au suivant."""
    for (t0, players, ball), (t1, _, _) in zip(frames, frames[1:] + [(frames[-1][0] + 0.1, None, None)]):
        t = t0
        while t < t1 - 1e-9:
            c.on_tick(round(t, 3), players, ball, None)
            t += 0.1


def test_a_loss_recovered_after_3_s_of_pressure_gives_a_3_s_counter_press() -> None:
    c = ind.Collector()
    holder, presser = _p("H0", "home", 60, 30), _p("A0", "away", 61, 30)
    lost = [_p("H0", "home", 60, 30), _p("A0", "away", 61, 30)]
    _play(c, [(0.0, [holder, presser], _ball(60, 30, "H0")),
              (1.0, lost, _ball(61, 30, "A0")),  # home perd au milieu ; H0 reste à 1 m du porteur
              (4.0, lost, _ball(60, 30, "H0"))])  # home récupère 3 s après la perte
    assert c.count["contre-pressings"] == 1
    assert c.count["contre-pressings, fin : récupération"] == 1
    assert abs(c.stats["contre-pressing : durée (s)"].values[0] - 3.0) < 0.15
    assert c.stats["contre-pressing : récupération en moins de 5 s (part)"].values == [1.0]
    assert c.stats["contre-pressing : récupération en moins de 5 s (part), perte dans son tiers médian"].values == [1.0]


def test_only_the_dispossessed_player_near_the_ball_is_not_a_collective_counter_press() -> None:
    # réserve A1 de l'expert : variante collective, un autre que le joueur dépossédé presse dans la première seconde
    alone = ind.Collector()
    lost = [_p("H0", "home", 60, 30), _p("H1", "home", 50, 30), _p("A0", "away", 61, 30)]
    _play(alone, [(0.0, lost, _ball(60, 30, "H0")), (1.0, lost, _ball(61, 30, "A0")), (4.0, lost, _ball(60, 30, "H0"))])
    assert alone.count["contre-pressings"] == 1 and alone.count["contre-pressings collectifs"] == 0
    assert alone.stats["contre-pressing : collectif (part)"].values == [0.0]
    team = ind.Collector()
    helped = [_p("H0", "home", 60, 30), _p("H1", "home", 62, 31), _p("A0", "away", 61, 30)]
    _play(team, [(0.0, helped, _ball(60, 30, "H0")), (1.0, helped, _ball(61, 30, "A0")), (4.0, helped, _ball(60, 30, "H0"))])
    assert team.count["contre-pressings collectifs"] == 1
    assert team.stats["contre-pressing collectif : récupération en moins de 5 s (part)"].values == [1.0]


def test_the_counter_press_window_ends_at_8_s_and_at_the_final_whistle() -> None:
    # réserve A4 de l'expert : fin datée au bout de la fenêtre ; contre-pressing ouvert au coup de sifflet clos
    c = ind.Collector()
    near = [_p("H0", "home", 60, 30), _p("A0", "away", 61, 30)]
    _play(c, [(0.0, near, _ball(60, 30, "H0")), (1.0, near, _ball(61, 30, "A0")), (10.0, near, _ball(61, 30, "A0"))])
    assert c.stats["contre-pressing : durée (s), fin : fin de la transition"].values == [8.0]
    c.on_tick(11.0, near, _ball(60, 30, "H0"), None)
    c.on_tick(12.0, near, _ball(61, 30, "A0"), None)  # nouvelle perte, ouverte au coup de sifflet
    c.end_match()
    assert c.count["contre-pressings, fin : fin du match"] == 1


def test_the_counter_press_ends_one_second_after_the_last_pressure() -> None:
    c = ind.Collector()
    near = [_p("H0", "home", 60, 30), _p("A0", "away", 61, 30)]
    far = [_p("H0", "home", 40, 30), _p("A0", "away", 61, 30)]
    _play(c, [(0.0, near, _ball(60, 30, "H0")),
              (1.0, near, _ball(61, 30, "A0")),  # perte, pression pendant 2 s
              (3.0, far, _ball(61, 30, "A0"))])  # plus personne à 3 m : fin de la pression 1 s plus tard
    _play(c, [(5.0, far, _ball(61, 30, "A0"))])
    assert c.count["contre-pressings, fin : fin de la pression"] == 1
    duration = c.stats["contre-pressing : durée (s), fin : fin de la pression"].values[0]
    assert 1.8 < duration < 2.1  # de la perte à la dernière pression, pas jusqu'au constat
    assert c.stats["contre-pressing : récupération en moins de 5 s (part)"].values == [0.0]


def test_a_loss_without_pressure_in_the_first_second_is_not_a_counter_press() -> None:
    c = ind.Collector()
    far = [_p("H0", "home", 40, 30), _p("A0", "away", 61, 30)]
    _play(c, [(0.0, [_p("H0", "home", 60, 30), _p("A0", "away", 70, 30)], _ball(60, 30, "H0")),
              (1.0, far, _ball(61, 30, "A0")),
              (3.0, far, _ball(61, 30, "A0"))])
    assert c.count["contre-pressings"] == 0
    assert c.count["pertes dans le jeu sans contre-pressing"] == 1


def test_a_restart_or_a_keeper_catch_is_not_a_loss_in_play() -> None:
    c = ind.Collector()
    players = [_p("H0", "home", 60, 30), _p("A0", "away", 61, 30), _p("AG", "away", 104, 34, poste="GK")]
    throw = SimpleNamespace(team="away", kind="touche")
    _play(c, [(0.0, players, _ball(60, 30, "H0")),
              (1.0, players, _ball(60, 0, None, restart=throw)),  # ballon sorti : touche adverse
              (2.0, players, _ball(61, 30, "A0")),  # le preneur de la touche : pas une perte dans le jeu
              (3.0, players, _ball(60, 30, "H0")),  # perte dans le jeu d'away
              (4.0, players, _ball(104, 34, "AG"))])  # le gardien prend le ballon : pas une perte de home
    assert c.loss_log == [(3.0, "away", "tiers médian")]


def test_two_runners_ahead_of_the_ball_after_a_recovery_are_two_projected_players() -> None:
    c = ind.Collector()
    start = [_p("H0", "home", 50, 30), _p("H1", "home", 45, 20), _p("H2", "home", 45, 40), _p("A0", "away", 51, 30)]
    runs = [_p("H0", "home", 50, 30), _p("H1", "home", 60, 20), _p("H2", "home", 62, 40), _p("A0", "away", 51, 30)]
    _play(c, [(0.0, start, _ball(51, 30, "A0")),
              (1.0, start, _ball(50, 30, "H0")),  # home récupère : personne au-delà du ballon
              (2.0, runs, _ball(50, 30, "H0")),  # deux appels au-delà du ballon
              (8.0, runs, _ball(50, 30, "H0"))])
    assert c.stats["joueurs projetés au-delà du ballon 0 s après une récupération"].values == [0]
    assert c.stats["joueurs projetés au-delà du ballon 3 s après une récupération"].values == [2]
    assert c.stats["joueurs projetés au-delà du ballon 6 s après une récupération"].values == [2]
    # réserve A2 de l'expert : effectif de chaque marque publié (échantillon conditionnel)
    assert c.count["joueurs projetés : récupérations suivies à 3 s"] == 1


def test_shots_and_goals_within_15_s_of_a_loss_are_counted_by_zone_of_the_loss() -> None:
    assert ind.counter_attack(10.0, 25.0) and not ind.counter_attack(10.0, 25.5) and not ind.counter_attack(10.0, 9.0)
    c = ind.Collector()
    players = [_p("H0", "home", 20, 30), _p("A0", "away", 21, 30)]
    _play(c, [(0.0, players, _ball(20, 30, "H0")),
              (1.0, players, _ball(21, 30, "A0"))])  # home perd dans son tiers défensif
    shooter = _p("A0", "away", 10, 34)
    c.on_shot(shooter, 11.0)  # 10 s après la perte : compté
    c.on_shot(shooter, 17.0)  # 16 s après : hors de la fenêtre
    c.on_chance(SimpleNamespace(team="away", peak_minute=5.0 / 60.0, shot=True, danger=0.5, outcome="but",
                                origin="passe au sol"))
    assert c.count["tirs de l'adversaire dans les 15 s d'une perte"] == 1
    assert c.count["tirs de l'adversaire dans les 15 s d'une perte, perte dans son tiers défensif"] == 1
    assert c.count["grosses occasions de l'adversaire dans les 15 s d'une perte"] == 1
    c.on_tick(12.0, players, _ball(0, 34, None), "away")  # but d'away 11 s après la perte de home
    assert c.count["buts de l'adversaire dans les 15 s d'une perte, perte dans son tiers défensif"] == 1
    c.on_shot(_p("H0", "home", 90, 34), 12.5)  # l'équipe qui a perdu ne « concède » pas son propre tir
    assert c.count["tirs de l'adversaire dans les 15 s d'une perte"] == 1


def test_a_shot_after_a_restart_is_not_a_counter_attack() -> None:
    c = ind.Collector()
    players = [_p("H0", "home", 20, 30), _p("A0", "away", 21, 30)]
    corner = SimpleNamespace(team="away", kind="corner")
    _play(c, [(0.0, players, _ball(20, 30, "H0")),
              (1.0, players, _ball(21, 30, "A0")),
              (3.0, players, _ball(0, 0, None, restart=corner)),  # corner : arrêt de jeu
              (4.0, players, _ball(1, 1, "A0"))])
    c.on_shot(_p("A0", "away", 10, 34), 6.0)
    assert c.count["tirs de l'adversaire dans les 15 s d'une perte"] == 0
