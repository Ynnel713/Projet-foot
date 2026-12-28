"""Rapport défensif comparé au réel (ticket v2-realisme/L54b1)."""

import math
from collections import Counter
from types import SimpleNamespace

import pytest

from scripts import rapport_defensif as rd
from scripts.mesure_valeur_conduites import fingerprint
from v2engine import bloc, match
from v2engine.geometry import Vec2


def _line(*sides: float, depth: float = 20.0) -> list[rd.Man]:
    return [rd.Man(f"d{i}", depth, side, back=True) for i, side in enumerate(sides)]


def _team(backs: list[rd.Man]) -> list[rd.Man]:
    return [*backs, *(rd.Man(f"m{i}", 45.0, side) for i, side in enumerate((-15.0, -5.0, 0.0, 5.0, 12.0, 20.0)))]


def test_the_widest_gap_needs_four_backs_and_ignores_the_order() -> None:
    assert rd.widest_gap(_line(10.0, -15.0, 9.0, -10.0)) == pytest.approx(19.0)
    assert rd.widest_gap(_line(-10.0, 0.0, 10.0)) is None


def test_offside_by_position_reads_the_last_outfielder_and_the_ball() -> None:
    line = _line(-10.0, 0.0, 10.0)
    assert rd.ahead_of_line(rd.Man("a", 15.0, 0.0), line, 40.0)
    assert not rd.ahead_of_line(rd.Man("a", 19.8, 0.0), line, 40.0)  # tolérance de 0,3 m
    assert not rd.ahead_of_line(rd.Man("a", 15.0, 0.0), line, 14.0)  # derrière le ballon


def test_an_instant_is_read_once_every_half_second_and_never_on_a_set_piece() -> None:
    reader = rd.Reader()
    defenders, attackers = _team(_line(-20.0, -10.0, 9.0, 18.0)), [rd.Man("a", 30.0, 0.0), rd.Man("b", 35.0, 20.0)]
    for i in range(10):
        reader.step(i / 10, "a", "away", False, (30.0, 0.0), defenders, attackers, False)
        reader.step(i / 10, "a", "away", False, (30.0, 0.0), defenders, attackers, True)
    sums = reader.result(34.0)["sommes"]
    key = "trou de plus de 18 m entre deux voisins, ballon à 25-40 m"
    assert sums[f"{key} | toutes"] == sums[f"{key} | détectés"] == [2, 2]
    assert sums["axe devant la surface vide, ballon à 25-40 m | toutes"] == [0, 2]


def test_an_estimated_position_is_kept_out_of_the_seen_variant() -> None:
    reader = rd.Reader()
    backs = _line(-20.0, -10.0, 9.0, 18.0)
    hidden = rd.Man("d0", 20.0, -20.0, back=True, seen=False)
    reader.step(0.0, "a", "away", False, (30.0, 0.0), _team([hidden, *backs[1:]]), [rd.Man("a", 30.0, 0.0)], False)
    sums = reader.result(34.0)["sommes"]
    assert "trou de plus de 18 m entre deux voisins, ballon à 25-40 m | toutes" in sums
    assert "trou de plus de 18 m entre deux voisins, ballon à 25-40 m | détectés" not in sums


def test_a_cutback_is_read_at_the_last_image_on_the_byline() -> None:
    reader = rd.Reader()
    defenders = _team(_line(-12.0, -5.0, 5.0, 12.0, depth=6.0))
    for i, depth in enumerate((14.0, 7.0)):  # l'attaquant libre finit marqué
        reader.step(i / 10, "a", "away", False, (3.0, 12.0), defenders, [rd.Man("a", 3.0, 12.0), rd.Man("b", depth + 2.0, 5.0)],
                    False)
    for i in range(2, 10):
        reader.step(i / 10, None, None, False, None, [], [], False)
    sums = reader.result(34.0)["sommes"]
    assert sums["centre en retrait : épisodes par match | toutes"] == [1, 1]
    assert sums["centre en retrait au lâcher : attaquant de la zone libre à 3 m | toutes"] == [0, 1]


def test_losses_need_a_change_of_team_without_a_shot_nor_a_dead_ball() -> None:
    touches = [(0.0, "home", "h1", False, 20.0), (2.0, "away", "a1", False, 25.0), (10.0, "home", "h2", False, 70.0),
               (12.0, None, None, False, 0.0), (20.0, "away", "a1", False, 30.0), (22.0, "home", "h3", True, 5.0)]
    lost = rd.losses(touches, [(8.0, "away")])
    assert [(t, team, shot) for t, _, team, shot in lost] == [(2.0, "home", True)]
    assert lost[0][1] == pytest.approx(25.0)
    assert rd.losses(touches[:2], [(1.0, "home")]) == []


class _Player:
    def __init__(self, name: str, poste: str, x: float, y: float, team: str = "home") -> None:
        self.name, self.poste, self.team, self.position = name, poste, team, Vec2(x, y)


def _run_exits(path, places=lambda t: {"c1": Vec2(20.0, 30.0), "c2": Vec2(20.0, 40.0)}) -> Counter:
    exits = rd.Exits()
    roles = {n: ("", rd.DEFENSE_PLACEE) for n in ("c1", "c2")}
    for i in range(13):
        t = i * rd.STEP_S
        (x1, x2) = path(t)
        field = [_Player("c1", "DC", x1, 30.0), _Player("c2", "DC", x2, 40.0)]
        exits.step(t, field, places(t), [_Player("a", "ST", 80.0, 34.0, "away")], roles)
    return exits.count


def test_a_second_centre_back_who_follows_the_first_out_makes_a_chain() -> None:
    count = _run_exits(lambda t: (20.0 if t < 1.0 else 35.0, 20.0 if t < 3.0 else 35.0))
    assert count["sorties, centraux"] == 2 and count["sorties en chaîne, deux centraux"] == 1
    assert count["attiré hors de sa zone, sans presser : épisodes"] == 2


def test_neither_a_joint_exit_nor_a_place_that_jumps_is_a_chain() -> None:
    joint = _run_exits(lambda t: (20.0 if t < 1.0 else 35.0,) * 2)
    assert joint["sorties, centraux"] == 2 and joint["sorties en chaîne, deux centraux"] == 0
    jump = _run_exits(lambda t: (20.0, 20.0), lambda t: {n: Vec2(20.0 if t < 5.5 else 5.0, y)
                                                        for n, y in (("c1", 30.0), ("c2", 40.0))})
    assert jump["sorties, centraux"] == 0


def _event(kind: str, team: int, second: float, x: float = 60.0, **extra) -> dict:
    return {"type": {"name": kind}, "team": {"id": team}, "period": 1, "location": [x, 40.0],
            "timestamp": f"00:00:{second:06.3f}", **extra}


GOAL = {"shot": {"type": {"name": "Open Play"}, "outcome": {"name": "Goal"}}}
CORNER_PASS = {"pass": {"type": {"name": "Corner"}}}


def _real_family(foot: list[dict]) -> str:
    line = rd.real_line(foot)
    return rd.goal_family(line, 1, line[-1][0])


def _log(kind: str, team: str, second: float, detail: str | None = None) -> SimpleNamespace:
    return SimpleNamespace(kind=kind, team=team, minute=second / 60.0, detail=detail, player=f"{team}1", cause=None)


def test_a_goal_after_a_recovery_is_a_counter_only_within_fifteen_seconds() -> None:
    lost = _event("Pass", 2, 1.0, **{"pass": {}})
    for delay, family in ((10.0, "contre"), (20.0, "jeu posé")):
        assert _real_family([lost, _event("Carry", 1, 5.0), _event("Shot", 1, 5.0 + delay, **GOAL)]) == family
        touches = [(1.0, "away", "a", False, 0.0), (5.0, "home", "h", False, 0.0)]
        assert rd.goal_family(rd.engine_line([], touches), "home", 5.0 + delay) == family


def test_a_header_clearance_does_not_cut_a_corner_on_either_side() -> None:
    clearance = _event("Clearance", 2, 6.0)
    corner = [_event("Pass", 2, 1.0, **{"pass": {}}), _event("Pass", 1, 5.0, **CORNER_PASS), clearance,
              _event("Shot", 1, 8.0, **GOAL)]
    real = _real_family([e for e in corner if e["type"]["name"] in rd.FOOT])
    events = [_log("remise", "home", 5.0, "corner"), _log("dégagement", "away", 6.0, "tête"), _log("perte", "away", 7.0, "dégagement")]
    touches = [(1.0, "away", "a", False, 0.0), (4.0, None, None, False, 0.0), (8.0, "home", "h", False, 0.0)]
    assert real == rd.goal_family(rd.engine_line(events, touches), "home", 8.0) == "coup de pied arrêté"
    late = rd.goal_family(rd.engine_line(events, touches), "home", 30.0)
    assert late == _real_family([corner[0], corner[1], _event("Shot", 1, 35.0, **GOAL)]) == "jeu posé"


def test_real_losses_and_fouls_are_measured_from_the_own_goal() -> None:
    events = [_event("Pass", 1, 1.0, x=20.0, **{"pass": {"outcome": {"name": "Incomplete"}}, "position": {"name": "Left Back"}}),
              _event("Carry", 2, 3.0, x=100.0),
              _event("Shot", 2, 6.0, x=110.0, shot={"type": {"name": "Open Play"}, "outcome": {"name": "Saved"}}),
              _event("Foul Committed", 1, 9.0, x=10.0)]
    out = rd.statsbomb_match(events)
    assert out["ballons perdus, repris à 35 m ou moins de son but, par match"] == [1, 1]
    assert out["tir adverse en 10 s après ces pertes (part)"] == [1, 1]
    assert out["fautes, zone : surface (part)"] == [1, 1]
    assert out["passes du jeu courant des défenseurs réussies (part)"] == [0, 1]
    flagged = [_event("Offside", 1, 20.0), _event("Pass", 1, 21.0, **{"pass": {"outcome": {"name": "Pass Offside"}}})]
    assert out["hors-jeu sifflés par match"] == [0, 1]
    assert rd.statsbomb_match([*events, *flagged])["hors-jeu sifflés par match"] == [2, 1]
    events[0]["pass"]["type"] = {"name": "Throw-in"}  # remise perdue : pas un ballon perdu dans le jeu, comme au moteur
    assert rd.statsbomb_match(events)["ballons perdus, repris à 35 m ou moins de son but, par match"] == [0, 1]


def test_the_three_outcomes_and_the_minimum_of_cases() -> None:
    real = [(10.0 + i % 3, 100.0) for i in range(20)]
    assert rd.reading([(2 * a, b) for a, b in real], real)[0] == "ÉCART SIGNALÉ"
    assert rd.reading(real, real)[0] == "ordre de grandeur"
    assert rd.reading([(a * (0.2 + i % 2 * 2.2), b) for i, (a, b) in enumerate(real)], real)[0] == "non tranché"
    assert rd.reading([(0.0, 100.0)] * 20, real)[0] == "ÉCART SIGNALÉ"  # tombé à zéro : un écart, pas une absence de cas
    issue, gap = rd.reading([(1.0, 1.0)] * 20, real)
    assert issue.startswith("pas de lecture") and math.isnan(gap[0])


def test_an_outcome_is_fragile_only_when_the_other_variant_can_be_read() -> None:
    name = "trou de plus de 18 m entre deux voisins, ballon à 25-40 m"

    def line(estimated: list[float]) -> str:
        real = {"skillcorner": [{"sommes": {f"{name} | détectés": [10 + i % 3, 100], f"{name} | toutes": estimated}}
                                for i in range(20)], "metrica": [], "statsbomb": []}
        engine = [{"sommes": {f"{name} | toutes": [30 + i % 3, 100]}} for i in range(20)]
        return next(row for row in rd.report(engine, real).splitlines() if row.startswith("1 "))

    assert line([11, 100]).endswith("ÉCART SIGNALÉ")
    assert "FRAGILE" in line([31, 100])
    assert line([1, 5]).endswith("autre variante : trop peu de cas")


def test_a_free_cutback_target_is_counted_and_a_marked_one_is_not() -> None:
    for depth, free in ((9.5, 1), (9.0, 0)):  # 3,5 m puis 3 m du défenseur le plus proche
        reader = rd.Reader()
        defenders = _team(_line(-12.0, -5.0, 5.0, 12.0, depth=6.0))
        reader.step(0.0, "a", "away", False, (3.0, 12.0), defenders, [rd.Man("a", 3.0, 12.0), rd.Man("b", depth, 5.0)], False)
        reader.reset()  # le ballon sort dans la foulée : l'épisode compte
        key = "centre en retrait au lâcher : attaquant de la zone libre à 3 m | toutes"
        assert reader.result(34.0)["sommes"][key] == [free, 1]


def _instant(ball: tuple[float, float], backs: list[rd.Man], *others: rd.Man) -> dict:
    reader = rd.Reader()
    reader.step(0.0, "a", "away", False, ball, _team(backs), [rd.Man("a", *ball), *others], False)
    return {k.removesuffix(" | toutes"): v for k, v in reader.result(34.0)["sommes"].items() if k.endswith("| toutes")}


def test_a_back_more_than_three_metres_behind_the_median_is_late() -> None:
    key = "défenseur à plus de 3 m derrière la médiane, ballon à 25-40 m"
    for depth, late in ((16.5, 1), (17.5, 0)):
        backs = _line(-10.0, 0.0, 8.0, 16.0)  # à 20 m de leur but
        assert _instant((30.0, 0.0), [rd.Man("d0", depth, -10.0, back=True), *backs[1:]])[key] == [late, 1]


def test_attackers_in_the_box_are_split_by_distance_and_offside() -> None:
    backs = _line(-10.0, -4.0, 4.0, 10.0, depth=12.0)
    out = _instant((20.0, 0.0), backs, rd.Man("libre", 15.5, 0.0), rd.Man("marqué", 13.0, 4.0), rd.Man("hors-jeu", 5.0, 0.0),
                   rd.Man("hors surface", 14.0, 25.0))
    assert out["attaquant en jeu dans la surface, libre à 3 m, ballon à 25 m ou moins"] == [1, 2]
    assert out["attaquant en jeu dans la surface, libre à 5 m, ballon à 25 m ou moins"] == [1, 2]
    assert out["attaquant dans la surface, hors-jeu compris, libre à 3 m, ballon à 25 m ou moins"] == [2, 3]


def test_attackers_between_25_and_40_metres_are_measured_from_the_goal_centre() -> None:
    out = _instant((30.0, 0.0), _line(-10.0, -4.0, 4.0, 10.0), rd.Man("libre", 30.0, 9.0), rd.Man("marqué", 22.0, 14.0),
                   rd.Man("trop près", 24.0, 0.0), rd.Man("trop loin", 38.0, 20.0))
    assert out["attaquant sans ballon à 25-40 m, libre à 5 m, ballon à 25-40 m"] == [1, 2]


def test_a_pass_counts_only_when_the_deepest_back_alone_keeps_an_attacker_onside() -> None:
    key = "passes avec un attaquant gardé en jeu par le plus reculé seul | toutes"
    reader = rd.Reader()
    line = _team([rd.Man("d0", 15.0, 0.0, back=True), *(rd.Man(f"e{i}", 22.0, y, back=True) for i, y in enumerate((-10.0, 5.0, 10.0)))])
    reader.on_pass(40.0, line, [rd.Man("b", 18.0, 0.0)])  # entre le plus reculé et l'avant-dernier
    reader.on_pass(40.0, line, [rd.Man("b", 25.0, 0.0)])
    assert reader.result(34.0)["sommes"][key] == [1, 2]


def test_a_reception_in_front_of_the_box_needs_three_images_and_the_central_third() -> None:
    key = "réception dans l'axe devant la surface sans défenseur à 5 m | toutes"
    backs = _team(_line(-12.0, -5.0, 5.0, 12.0, depth=12.0))

    def read(side: float, images: int, depth: float = 24.0) -> list | None:
        reader = rd.Reader()
        crowd = [rd.Man("a", 45.0, 0.0), rd.Man("b", depth, side)]
        for i in range(5):
            reader.step(i / 10, "a", "away", False, (45.0, 0.0), backs, crowd, False)
        for i in range(5, 5 + images):
            reader.step(i / 10, "b", "away", False, (depth, side), backs, crowd, False)
        return reader.result(34.0)["sommes"].get(key)

    assert read(0.0, 4) == [1, 1]
    assert read(5.0, 4, depth=16.6) == [0, 1]
    assert read(0.0, 2) is None
    assert read(15.0, 4) is None


def test_losses_are_mirrored_for_the_away_team() -> None:
    touches = [(0.0, "away", "a1", False, 90.0), (2.0, "home", "h1", False, 85.0)]
    lost = rd.losses(touches, [(5.0, "home")])
    assert lost == [(2.0, pytest.approx(20.0), "away", True)]


def test_a_back_pass_succeeds_when_a_team_mate_touches_the_ball_next() -> None:
    def outcome(*later, header=None) -> list[bool]:
        trace = SimpleNamespace(events=[_log("passe", "home", 10.0)], headers=[] if header is None else [header])
        touches = [(8.0, "home", "home1", False, 20.0), *later]
        return [ok for _, _, ok in rd.pass_outcomes(trace, touches, {"home1": "DC"})]

    assert outcome((10.2, "home", "home1", False, 20.0), (11.0, "home", "h2", False, 30.0)) == [True]
    assert outcome((10.2, "home", "home1", False, 20.0), (11.0, "away", "a", False, 30.0)) == [False]  # il retouche, puis perd
    assert outcome((10.2, "home", "home1", False, 20.0), (11.0, None, None, False, 0.0)) == [False]
    assert outcome((11.0, "away", "a", False, 30.0)) == [False]
    assert outcome((11.0, None, None, False, 0.0)) == [False]
    head = SimpleNamespace(minute=10.5 / 60.0, team="away", player="a", x=30.0)
    assert outcome((11.0, "home", "h2", False, 30.0), header=head) == [False]
    trace = SimpleNamespace(events=[_log("passe", "home", 10.0)], headers=[])
    assert rd.pass_outcomes(trace, [(11.0, "home", "h2", False, 30.0)], {"home1": "MC"}) == []


def test_the_real_view_is_mirrored_for_the_away_team() -> None:
    men = [SimpleNamespace(id=n, team=t, x=x, y=y, role=r, detected=True)
           for n, t, x, y, r in (("h", "home", 20.0, 44.0, "CB"), ("a", "away", 80.0, 24.0, "LB"), ("k", "away", 104.0, 34.0, "GK"))]
    frame = SimpleNamespace(players=men)
    defenders, attackers = rd.real_view(frame, "home", 105.0, 68.0, {"k"})
    assert (defenders, attackers) == ([rd.Man("h", 20.0, 10.0, True)], [rd.Man("a", 80.0, -10.0, True)])
    defenders, attackers = rd.real_view(frame, "away", 105.0, 68.0, {"k"})
    assert (defenders, attackers) == ([rd.Man("a", 25.0, -10.0, True)], [rd.Man("h", 85.0, 10.0, True)])


def test_the_remaining_goal_families() -> None:
    assert rd.goal_family([(1.0, "away", None), (50.0, "home", "penalty")], "home", 50.0) == "coup de pied arrêté"
    assert rd.goal_family([(1.0, "away", None), (40.0, "home", "touche"), (45.0, "home", None)], "home", 50.0) == "touche"
    assert rd.goal_family([(1.0, "away", None), (30.0, "home", "touche"), (45.0, "home", None)], "home", 50.0) == "jeu posé"
    assert rd.goal_family([(1.0, "away", None), (48.0, "home", "jeu posé")], "home", 50.0) == "jeu posé"  # sortie de but
    assert rd.goal_family([(45.0, "home", None)], "home", 50.0) == "inclassable"


def _engine_match(fouls=(), goals=(), shots=()) -> tuple:
    trace = SimpleNamespace(fouls=fouls, goals=goals, shots=shots, events=[], headers=[], offsides=[1, 2])
    probe = SimpleNamespace(touches=[(1.0, "away", "a", False, 50.0), (5.0, "home", "h", False, 50.0)], players=(),
                            faced=[False] * (len(shots) - 1) + [True], limits=Counter(), exits=SimpleNamespace(count=Counter()))
    return trace, probe


def test_engine_goals_take_the_last_shot_of_the_scorer_and_set_own_goals_apart() -> None:
    shots = [SimpleNamespace(team=t, minute=s / 60.0, origin=o)
             for t, s, o in (("home", 6.0, "tir"), ("home", 9.0, "passe en profondeur"), ("away", 9.2, "tir"))]
    goals = [SimpleNamespace(team="home", minute=9.5 / 60.0, own_goal=False), SimpleNamespace(team="away", minute=1.0, own_goal=True)]
    trace, probe = _engine_match(goals=goals, shots=shots)
    probe.faced = [False, True, False]  # le tir du but, pas le dernier du match
    assert [(k, family) for _, k, family in rd.engine_goals(trace, probe.touches)] == [(1, "contre"), (None, None)]
    out = rd.match_events(trace, probe)
    assert out["buts, origine : contre (part)"] == [1, 1] and out["buts contre son camp par match"] == [1, 1]
    assert out["buts, moteur seul : passe dans le dos (part)"] == out["buts, moteur seul : face-à-face (part)"] == [1, 1]


def test_ball_carried_into_the_goal_before_any_shot_of_the_team_is_counted_without_a_shot() -> None:
    """Vu à la porte 3 (L106) : premier but d'une équipe marqué balle au pied, sans tir avant lui."""
    goals = [SimpleNamespace(team="home", minute=9.5 / 60.0, own_goal=False)]
    trace, probe = _engine_match(goals=goals, shots=[SimpleNamespace(team="away", minute=0.1, origin="tir")])
    assert [(k, family) for _, k, family in rd.engine_goals(trace, probe.touches)] == [(None, "contre")]
    out = rd.match_events(trace, probe)
    assert out["buts hors contre son camp par match"] == [1, 1] and out["buts, moteur seul : face-à-face (part)"] == [0, 1]


def test_engine_fouls_are_placed_from_the_goal_of_the_fouling_team() -> None:
    fouls = [SimpleNamespace(team=t, x=x, y=y, severity="imprudente")
             for t, x, y in (("home", 10.0, 34.0), ("away", 95.0, 34.0), ("away", 75.0, 34.0), ("home", 95.0, 34.0))]
    out = rd.match_events(*_engine_match(fouls=fouls))
    assert out["fautes, zone : surface (part)"] == [2, 4]
    assert out["fautes à 35 m ou moins de son but, surface comprise (part)"] == [3, 4]
    assert out["fautes, zone : au-delà de 70 m (part)"] == [1, 4]
    assert out["hors-jeu sifflés par match"] == [2, 1]


def test_a_full_back_makes_a_mixed_chain_and_a_presser_is_kept_apart() -> None:
    exits = rd.Exits()
    for i in range(13):
        t = i * rd.STEP_S
        field = [_Player("c1", "DC", 20.0 if t < 1.0 else 35.0, 30.0), _Player("c2", "LB", 20.0 if t < 3.0 else 35.0, 40.0)]
        exits.step(t, field, {"c1": Vec2(20.0, 30.0), "c2": Vec2(20.0, 40.0)}, [_Player("a", "ST", 80.0, 34.0, "away")],
                   {"c1": (rd.PRESSEUR, rd.DEFENSE_PLACEE), "c2": ("", rd.DEFENSE_PLACEE)})
    assert exits.count["sorties en chaîne, avec un latéral"] == 1 and exits.count["sorties en chaîne, deux centraux"] == 0
    assert exits.count["attiré hors de sa zone, presseur : épisodes"] == 1
    assert exits.count["attiré hors de sa zone, sans presser : épisodes"] == 1


def test_a_reading_survives_real_facts_held_by_a_single_match() -> None:
    issue, gap = rd.reading([(1.0, 1.0)] * 40, [(30.0, 100.0)] + [(0.0, 100.0)] * 19)
    assert issue in ("ÉCART SIGNALÉ", "non tranché") and gap[2] == math.inf


def test_a_draw_without_any_occasion_is_left_out_of_the_interval() -> None:
    sparse = [(1.0, 10.0), (9.0, 10.0)] + [(0.0, 0.0)] * 8  # un tirage sur dix ne contient aucune occasion
    value, low, high = rd.bootstrap(rd.ratio, sparse)
    assert (value, low, high) == (0.5, 0.1, 0.9)
    assert all(math.isnan(v) for v in rd.bootstrap(rd.ratio, [(0.0, 0.0)] * 5))


def test_a_pass_is_read_only_in_open_play() -> None:
    probe = rd.EngineProbe()
    passer = _Player("h", "MC", 60.0, 34.0)
    crowd = [passer, _Player("h2", "ST", 70.0, 34.0), _Player("k", "GK", 104.0, 34.0, "away"),
             *(_Player(f"a{i}", "DC", 85.0, 10.0 + 12 * i, "away") for i in range(4))]
    launch = probe.launch(lambda *args, **kwargs: "lancée")

    def read(restart=None, since: float = 60.0, restarts=()) -> int:
        probe.trace, probe.players, probe.restart = SimpleNamespace(restarts=list(restarts)), crowd, restart
        probe.now_s, probe.set_piece_s, probe.n_restarts, probe.limits = 100.0, 100.0 - since, 0, Counter()
        assert launch(passer) == "lancée"
        return probe.limits["passes"]

    assert read() == 1
    assert read(restart="touche") == read(since=5.0) == read(restarts=[SimpleNamespace(kind=rd.CORNER)]) == 0


def test_every_main_reading_is_written_by_the_code_that_measures_it() -> None:
    produced = set(rd.statsbomb_match([])) | {k.rsplit(" | ", 1)[0] for k in _all_position_keys()}
    assert {name for _, name, _, _ in rd.PRIMARY} <= produced


def _all_position_keys() -> set[str]:
    reader = rd.Reader()
    backs = _team(_line(-12.0, -5.0, 5.0, 12.0, depth=12.0))
    crowd = [rd.Man("a", 45.0, 0.0), rd.Man("b", 24.0, 0.0), rd.Man("c", 14.0, 0.0), rd.Man("d", 30.0, 3.0),
             rd.Man("e", 32.0, 10.0)]
    t = 0.0
    for holder, ball in (("a", (45.0, 0.0)), ("b", (24.0, 0.0)), ("d", (30.0, 3.0)), ("a", (3.0, 12.0))):
        for _ in range(7):
            reader.step(t, holder, "away", False, ball, backs, crowd, False)
            t += 0.1
    reader.on_pass(45.0, backs, crowd)
    return set(reader.result(34.0)["sommes"])


def test_the_free_kick_after_an_offside_is_a_restart_not_a_loss() -> None:
    probe = rd.EngineProbe()
    probe.trace = SimpleNamespace(events=[], offsides=[], restarts=[], shots=[], headers=[])
    players = [_Player("h", "DC", 20.0, 34.0), _Player("a", "BU", 25.0, 34.0, "away"), _Player("a2", "MC", 40.0, 34.0, "away"),
               _Player("h2", "MC", 40.0, 30.0)]

    def frame(t: float, holder: str | None) -> None:
        where = next((p.position for p in players if p.name == holder), Vec2(30.0, 34.0))
        probe(t, players, SimpleNamespace(holder=holder, position=where, restart=None, set_piece=None), None)

    def log(kind: str, team: str, player: str, second: float) -> None:
        events = probe.trace.events
        events.append(SimpleNamespace(kind=kind, team=team, player=player, minute=second / 60.0, detail=None,
                                      cause=len(events) - 1 if events else None))

    frame(0.0, "a2")
    log("hors-jeu", "away", "a", 1.0)
    probe.trace.offsides.append(object())
    frame(1.0, "h")  # le tireur tient le ballon, puis sa passe est interceptée
    log("passe", "home", "h", 2.0)
    frame(2.0, None)
    frame(3.0, "a2")
    assert [t[2] for t in probe.touches] == ["a2", None, "a2"]
    assert rd.losses(probe.touches, []) == []
    assert rd.taken_from_restart(probe.trace.events[1], probe.trace.events)
    assert rd.goal_family(rd.engine_line(probe.trace.events, probe.touches)[:-1], "home", 4.0) == "coup de pied arrêté"
    frame(4.0, "h")  # le même joueur reprend ensuite le ballon dans le jeu
    assert [team for _, _, team, _ in rd.losses(probe.touches, [])] == ["away"]


def test_the_probe_restores_the_engine_and_leaves_the_match_unchanged() -> None:
    import random

    from ligue1sim.clubs import load_clubs
    from ligue1sim.season import CLUBS_PATH

    before = match.think, bloc.Bloc.update, match.pass_launch, match._play_restart
    out = rd.play(0, duration_minutes=3.0)
    assert (match.think, bloc.Bloc.update, match.pass_launch, match._play_restart) == before
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    random.seed(rd.AUDIT_SEED)
    assert out["empreinte"] == fingerprint(match.simulate_match(clubs[0], clubs[1], duration_minutes=3.0))
    assert out["sommes"]["passes du jeu courant des défenseurs réussies (part)"][1] > 0
