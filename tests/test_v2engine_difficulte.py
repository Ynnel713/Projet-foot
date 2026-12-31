"""Tests du moteur V2, ticket v2-socle/04 (difficulté et dosage des passes, contrôle). Voir
.scratch/v2-socle/issues/04-fonction-de-difficulte.md et docs/REVUE_ATTRIBUTS_V2.md. Passe : loi d'écart continue depuis
le lot v2-realisme/L38a (la difficulté au mètre, le receveur marqué et la passe ratée de 25 à 50 % ont disparu)."""

from __future__ import annotations

import math
import random

from v2engine.geometry import Vec2
from v2engine.movement import PlayerState
from v2engine import freinage
from v2engine.possession import (
    IDEAL_ARRIVAL_MPS,
    MAX_PASS_MPS,
    composure_factor,
    control_difficulty,
    dosage_quality,
    pass_accuracy_probability,
    pass_error_sigmas,
    pass_aim,
    pass_success_probability,
    pass_velocity,
)


def _player(name: str = "P", team: str = "home", position: Vec2 = Vec2(30.0, 34.0),
            attributes: dict[str, int] | None = None, velocity: Vec2 = Vec2(0.0, 0.0)) -> PlayerState:
    return PlayerState(
        name=name, team=team, poste="MC", position=position, velocity=velocity,
        pace=60, acceleration=60, stamina=60, home_target=position, attributes=attributes,
    )


def test_pass_error_follows_the_note_and_not_the_distance() -> None:
    """Lot v2-realisme/L38a : écarts-types 6 / 3 / 1,5° et 0,13 / 0,075 / 0,0225 à Passing 11 / 55 / 99, sans pression ;
    les mêmes à 8 m et à 45 m (un angle fixe fait déjà croître l'écart latéral avec la distance)."""
    for note, direction, length in ((11, 6.0, 0.13), (55, 3.0, 0.075), (99, 1.5, 0.0225)):
        passer = _player(attributes={"Passing": note})
        for distance in (8.0, 45.0):
            receiver = _player("R", position=Vec2(30.0 + distance, 34.0))
            sigma_dir, sigma_len = pass_error_sigmas(passer, receiver, [])
            assert math.isclose(math.degrees(sigma_dir), direction) and math.isclose(sigma_len, length)


def test_lane_opponent_and_marker_cut_without_widening_the_error() -> None:
    """Ticket v2-realisme/18g : l'adversaire du couloir n'élargit pas l'écart ; il compte dans la chance évaluée par sa
    chance de couper la passe (table mesurée : sur le trajet, de 1 à 2 m de la trajectoire, 0,16 depuis le `format-court/03b`).
    Lot L38a (réserve A2 du 23a) : le marqueur du receveur non plus, il agit par la physique."""
    passer = _player()
    receiver = _player("R", position=Vec2(45.0, 34.0))
    in_lane = _player("A", team="away", position=Vec2(37.0, 35.5))  # sur le trajet, à 1,5 m de la ligne, sans pression
    assert pass_error_sigmas(passer, receiver, [in_lane]) == pass_error_sigmas(passer, receiver, [])
    assert math.isclose(pass_success_probability(passer, receiver, [in_lane]),
                        pass_success_probability(passer, receiver, []) * (1.0 - 0.16))
    receiver = _player("R", position=Vec2(38.0, 34.0))
    marker = _player("M", team="away", position=Vec2(39.0, 34.5))  # marque le receveur, hors couloir
    assert pass_error_sigmas(passer, receiver, [marker]) == pass_error_sigmas(passer, receiver, [])


def test_presser_cuts_the_pass_only_when_he_stands_on_its_line() -> None:
    """Ticket v2-realisme/18g (table mesurée, près du passeur) : le presseur gêne l'exécution par la pression, où qu'il
    soit ; il ne coupe la passe que s'il est sur sa ligne (0,44 à moins de 0,5 m, 0,19 de 0,5 à 1 m, 0,045 de 1 à 1,5 m ;
    valeurs du `format-court/03b`)."""
    passer = _player()
    receiver = _player("R", position=Vec2(45.0, 34.0))  # 15 m
    beside = _player("B", team="away", position=Vec2(30.75, 35.3))  # à 1,5 m du passeur, à 1,3 m de la ligne
    in_front = _player("F", team="away", position=Vec2(31.3, 34.75))  # à 1,5 m du passeur, à 0,75 m de la ligne
    on_line = _player("L", team="away", position=Vec2(31.5, 34.2))  # à 1,5 m du passeur, à 0,2 m de la ligne
    for presser in (beside, in_front, on_line):  # même pression : même écart d'exécution
        assert math.isclose(pass_error_sigmas(passer, receiver, [presser])[0],
                            pass_error_sigmas(passer, receiver, [on_line])[0], rel_tol=0.05)
    chances = {name: pass_success_probability(passer, receiver, [p]) for name, p in
               (("beside", beside), ("in_front", in_front), ("on_line", on_line))}
    assert chances["beside"] > chances["in_front"] > chances["on_line"]
    # même pression, même exécution : le rapport des chances est celui des coupes (0,2 m : 0,44 ; 1,3 m : 0,045)
    assert math.isclose(chances["on_line"] / chances["beside"], (1 - 0.44) / (1 - 0.045), rel_tol=0.05)


def test_composure_halves_pressure_at_99_and_keeps_it_at_11() -> None:
    assert math.isclose(composure_factor(_player(attributes={"Composure": 99})), 0.5)
    # note médiane (62) -> valeur de base, 55 avant le ticket v2-realisme/24
    assert math.isclose(composure_factor(_player(attributes={"Composure": 62})), 0.75)
    assert math.isclose(composure_factor(_player(attributes={"Composure": 11})), 1.0)


def test_easy_pass_succeeds_for_everyone_and_hard_pass_separates_notes() -> None:
    receiver_near = _player("R", position=Vec2(38.0, 34.0))
    receiver_far = _player("R", position=Vec2(65.0, 34.0))  # 35 m
    # passe facile (8 m, sans pression) : au moins 94 % de précision dès Passing 30, 85 % à 11 ; passe longue : la note sépare
    # (Passing 55 : 0,69 ; 30 : 0,43 ; 90 : 0,99). Un peu moins qu'avant le `format-court/03b` (0,78 ; 0,51 ; 1,00) : la passe va plus vite,
    # le receveur a moins de temps pour venir au ballon
    for note, least in ((11, 0.85), (30, 0.94), (50, 0.98), (55, 0.98), (90, 0.98), (99, 0.98)):
        assert pass_accuracy_probability(_player(attributes={"Passing": note}), receiver_near, []) >= least
    assert 0.65 < pass_accuracy_probability(_player(attributes={"Passing": 55}), receiver_far, []) < 0.85
    gap = (pass_accuracy_probability(_player(attributes={"Passing": 90}), receiver_far, [])
           - pass_accuracy_probability(_player(attributes={"Passing": 30}), receiver_far, []))
    assert gap >= 0.25
    # la chance évaluée garde le même ordre entre les notes
    assert (pass_success_probability(_player(attributes={"Passing": 90}), receiver_far, [])
            > pass_success_probability(_player(attributes={"Passing": 30}), receiver_far, []))


def test_dosage_lead_follows_passing() -> None:
    assert math.isclose(dosage_quality(_player(attributes={"Passing": 99})), 1.0)
    assert math.isclose(dosage_quality(_player(attributes={"Passing": 11})), 0.0)


def _arrival_speed(launch: float, distance: float) -> float:
    """Vitesse du ballon après `distance` m (loi de `freinage`)."""
    return freinage.arrival_speed(launch, distance)


def test_well_dosed_pass_arrives_at_ideal_speed_and_in_the_run(monkeypatch) -> None:
    monkeypatch.setattr("v2engine.flux.PASSE.gauss", lambda mu, sigma: 0.0)  # sans écart d'exécution (L38a)
    passer = _player(attributes={"Passing": 99})
    runner = _player("R", position=Vec2(55.0, 34.0), velocity=Vec2(0.0, 5.0))
    aim = pass_aim(passer, runner)
    assert aim.y > 34.0  # visée devant le receveur, dans sa course
    v = pass_velocity(passer, runner)
    assert math.isclose(_arrival_speed(v.length(), passer.position.distance_to(aim)), IDEAL_ARRIVAL_MPS, abs_tol=1e-9)


def test_pass_speed_is_capped_at_30_mps(monkeypatch) -> None:
    monkeypatch.setattr("v2engine.flux.PASSE.gauss", lambda mu, sigma: 3.0 * sigma)  # passe la plus longue (L38a)
    passer = _player(attributes={"Passing": 99})
    far = _player("R", position=Vec2(95.0, 34.0))  # 65 m
    assert pass_velocity(passer, far).length() <= MAX_PASS_MPS + 1e-9


def test_poor_execution_spreads_the_length(monkeypatch) -> None:
    """Lot L38a : écart de longueur gaussien, borné à 3 écarts-types ; la vitesse découle du point tiré."""
    receiver = _player("R", position=Vec2(50.0, 34.0))
    for note, sigma in ((11, 0.13), (99, 0.0225)):
        monkeypatch.setattr("v2engine.flux.PASSE.gauss", lambda mu, s: 10.0 * s)  # au-delà de la borne (angle et longueur)
        passer = _player(attributes={"Passing": note})
        aim = pass_aim(passer, receiver)
        assert math.isclose(passer.position.distance_to(aim), 20.0 * (1.0 + 3.0 * sigma))
        launch = pass_velocity(passer, receiver).length()
        assert math.isclose(launch, freinage.launch_speed(20.0 * (1.0 + 3.0 * sigma), IDEAL_ARRIVAL_MPS))


def test_error_grows_when_the_note_drops_and_under_pressure() -> None:
    """Lot L38a (ticket 23a) : écart moyen au point idéal, 5 000 tirages, passes de 10 et 35 m, Passing 11 / 55 / 99, avec
    et sans pression : croissant quand la note baisse, quand la pression monte et avec la distance."""
    def mean_gap(note: int, distance: float, pressed: bool) -> float:
        passer = _player(attributes={"Passing": note, "Composure": 62})
        receiver = _player("R", position=Vec2(30.0 + distance, 34.0))
        opponents = [_player("O", team="away", position=Vec2(29.0, 34.0))] if pressed else []
        from v2engine import flux
        flux.seed_streams(7)
        return sum(pass_aim(passer, receiver, opponents).distance_to(receiver.position) for _ in range(5000)) / 5000
    for distance in (10.0, 35.0):
        gaps = [mean_gap(note, distance, False) for note in (11, 55, 99)]
        assert gaps[0] > gaps[1] > gaps[2] > 0.0
        assert mean_gap(55, distance, True) > gaps[1]
    assert mean_gap(55, 35.0, False) > mean_gap(55, 10.0, False)


def test_easy_ball_is_easy_to_control_and_fast_ball_is_harder() -> None:
    player = _player()
    assert math.isclose(control_difficulty(player, Vec2(IDEAL_ARRIVAL_MPS, 0.0), []), 10.0)
    assert math.isclose(control_difficulty(player, Vec2(IDEAL_ARRIVAL_MPS + 20.0, 0.0), []), 30.0)


def test_evaluated_chance_combines_the_measured_cut_table_and_the_missed_pass() -> None:
    """Tickets v2-realisme/18g et 47, lot L38b : chance que la passe ne soit pas perdue = produit des (1 - coupe) de chaque
    adversaire, le deuxième (par coupe décroissante) à la puissance 0,8 (ombre) x [précise x (1 - 0,014) + imprécise x
    part non perdue selon la longueur (0,97 au-delà de 10 m)]. Ne coupent pas : un adversaire derrière le passeur, au-delà
    du receveur à 2 m ou plus de lui, ou à 6 m ou plus de la ligne ; au-delà du receveur à moins de 1 m : 0,047 (table du `format-court/03b`)."""
    passer = _player()
    receiver = _player("R", position=Vec2(45.0, 34.0))  # 15 m
    accurate = pass_accuracy_probability(passer, receiver, [])
    alone = pass_success_probability(passer, receiver, [])
    assert math.isclose(alone, accurate * (1.0 - 0.014) + (1.0 - accurate) * 0.97)
    near = _player("N", team="away", position=Vec2(31.5, 34.2))  # près du passeur, à 0,2 m de la ligne : 0,44
    path = _player("W", team="away", position=Vec2(38.0, 35.5))  # sur le trajet, à 1,5 m : 0,16
    for silent in (Vec2(24.0, 34.0), Vec2(48.0, 34.0), Vec2(38.0, 40.5)):  # derrière, au-delà à 3 m, à 6,5 m
        assert math.isclose(pass_success_probability(passer, receiver, [_player("S", team="away", position=silent)]),
                            alone)
    behind = [_player("B", team="away", position=Vec2(45.5, 34.0))]  # dans le dos du receveur, à 0,5 m (L38b)
    assert math.isclose(pass_success_probability(passer, receiver, behind), (1 - 0.047) * alone)
    both = pass_success_probability(passer, receiver, [path, near])
    accurate_both = pass_accuracy_probability(passer, receiver, [near, path])  # la pression de N gêne l'exécution
    assert math.isclose(both, (1 - 0.44) * (1 - 0.16) ** 0.8 * (accurate_both * (1 - 0.014)
                                                                 + (1.0 - accurate_both) * 0.97))


def test_the_drawn_error_matches_the_evaluated_accuracy_lane_or_not() -> None:
    """Lots v2-realisme/18g et L38a : la résolution tire l'écart avec la loi de l'évaluation ; part des passes tirées dans
    la zone du receveur égale à la chance de précision à 2 points près ; l'adversaire du couloir ne change pas l'écart
    (mêmes tirages, mêmes points visés), il coupe physiquement."""
    from v2engine import flux
    from v2engine.possession import receiver_zone_m
    passer = _player(attributes={"Passing": 40})
    receiver = _player("R", position=Vec2(60.0, 34.0))  # 30 m
    in_lane = [_player("A", team="away", position=Vec2(45.0, 35.0))]
    zone = receiver_zone_m(30.0)
    aims = {}
    for name, opponents in (("seul", []), ("couloir", in_lane)):
        flux.seed_streams(11)
        aims[name] = [pass_aim(passer, receiver, opponents) for _ in range(5000)]
    assert aims["seul"] == aims["couloir"]
    inside = sum(abs(a.y - 34.0) < zone and abs(a.x - 60.0) < zone for a in aims["seul"]) / 5000
    assert abs(inside - pass_accuracy_probability(passer, receiver, [])) < 0.02


