"""Tests du moteur V2, ticket v2-realisme/05l (chance d'un tir propre ramenée sur la table cible) : plongeon du gardien
recalé, visée du tireur (centre ou intérieur d'un poteau), même loi à l'évaluation et au départ du tir. Voir
.scratch/v2-realisme/issues/05l-chance-du-tir-propre-sur-la-table-cible.md, critères d'acceptation."""

from __future__ import annotations

import math
import statistics
from dataclasses import replace

from tests.scenes import player
from v2engine import shooting
from v2engine.decision import header_twin
from v2engine.flux import seed_streams
from v2engine.geometry import PITCH_LENGTH_M, Vec2
from v2engine.match import GOAL_CENTER_Y

GOAL = Vec2(PITCH_LENGTH_M, GOAL_CENTER_Y)


def _keeper(dy: float = 0.0):
    return player("Gardien", "away", x=PITCH_LENGTH_M - 1.0, y=GOAL_CENTER_Y + dy, poste="GK")


def _shooter(depth: float, offset: float = 0.0, note: int | None = None):
    notes = {} if note is None else {"Finishing": note, "Long_Shots": note}
    return player("Buteur", x=PITCH_LENGTH_M - depth, y=GOAL_CENTER_Y + offset, poste="BU", **notes)


def test_validated_values() -> None:
    assert shooting.KEEPER_DIVE_MPS == 6.0
    assert shooting.AIM_INSIDE_POST_M == 2.5
    # portée, réaction et plafond du 05b inchangés
    assert (shooting.KEEPER_REACTION_S, shooting.KEEPER_STANDING_REACH_M, shooting.KEEPER_DIVE_REACH_M) == (0.30, 1.0, 2.8)


def test_a_better_shooter_always_has_a_better_chance() -> None:
    # sans visée, avec le plongeon du 05l, Finishing 95 valait moins que 60 face au but (tir sur le gardien)
    for depth, offset in ((6.0, 0.0), (11.0, 0.0), (11.0, 8.0), (16.0, 0.0), (20.0, 0.0), (25.0, 0.0)):
        keeper = _keeper()
        good, average, poor = (shooting.occasion_quality(_shooter(depth, offset, n), GOAL, keeper, [keeper])
                               for n in (95, 60, 20))
        assert good > average > poor, (depth, offset, good, average, poor)


def test_he_aims_inside_one_post_or_the_other() -> None:
    low, high = shooting.aim_angles(_shooter(16.0), GOAL)
    inner = shooting.GOAL_WIDTH_M / 2.0 - shooting.AIM_INSIDE_POST_M
    assert abs(low + high) < 1e-12 and abs(high - math.atan2(inner, 16.0)) < 1e-12


def _aim_note(shooter, **notes):
    return replace(shooter, attributes={**(shooter.attributes or {}), **notes})


def _first_side(shooter, keeper, rivals=None, mates=()) -> float:
    sides = shooting._aim_sides(shooter, GOAL, keeper, rivals if rivals is not None else [keeper], mates)
    return shooting.aim_shares(shooter, (sides[0][2], sides[1][2]))[0]


def test_a_centred_keeper_leaves_an_even_choice_and_the_open_side_is_aimed_more_often_as_he_strays() -> None:
    # ticket L100c : gardien décalé vers y négatif, le côté 1 (y positif) est le plus ouvert
    # au-delà d'environ 1 m, le gardien dépasse le point visé près de lui (1,16 m) : ce côté se rouvre à son tour
    shooter = _shooter(16.0, note=75)
    assert abs(_first_side(shooter, _keeper()) - 0.5) < 1e-9
    away = [1.0 - _first_side(shooter, _keeper(-dy)) for dy in (0.0, 0.3, 0.6, 1.0)]
    assert all(b > a for a, b in zip(away, away[1:])), away
    assert abs(_first_side(shooter, _keeper(1.0)) + _first_side(shooter, _keeper(-1.0)) - 1.0) < 1e-9  # symétrique


def test_ab_a_better_decision_maker_picks_the_open_side_more_often_and_nobody_is_perfect() -> None:
    shooter, keeper = _shooter(16.0, note=75), _keeper(-0.4)
    picks = [1.0 - _first_side(_aim_note(shooter, Decisions=n), keeper) for n in (11, 60, 85, 99)]
    assert all(b > a for a, b in zip(picks, picks[1:])), picks
    assert 0.5 < picks[0] < 0.7 and picks[2] < 1.0


def test_ab_finishing_counts_for_thirty_percent_of_the_choice_with_the_foot_in_the_box_only() -> None:
    chances = (0.1, 0.2)
    picks = lambda who, attribute: [shooting.aim_shares(_aim_note(who, **{attribute: n}), chances)[1] for n in (60, 85)]  # noqa: E731
    box, far = _shooter(11.0, note=75), _shooter(25.0, note=75)
    by_finishing, by_decisions = picks(box, "Finishing"), picks(box, "Decisions")
    assert 0.0 < by_finishing[1] - by_finishing[0] < by_decisions[1] - by_decisions[0]
    assert abs(shooting.aim_note(_aim_note(box, Decisions=60, Finishing=90)) - 69.0) < 1e-9
    assert picks(far, "Finishing")[0] == picks(far, "Finishing")[1]  # de loin : Decisions seule
    assert shooting.aim_note(header_twin(_aim_note(box, Decisions=60, Finishing=90))) == 60  # de la tête aussi


def test_composure_does_not_choose_the_side() -> None:
    # il pèse déjà sur la précision sous pression : à chances égales par côté, il ne change pas le choix
    calm, nervous = (_aim_note(_shooter(16.0, note=75), Composure=n) for n in (99, 11))
    assert shooting.aim_shares(calm, (0.1, 0.3)) == shooting.aim_shares(nervous, (0.1, 0.3))


def test_no_keeper_a_keeper_on_the_ground_and_a_goal_without_a_chance_are_accepted() -> None:
    shooter = _shooter(16.0, note=75)
    assert abs(_first_side(shooter, None, []) - 0.5) < 1e-9
    down = replace(_keeper(-1.0), down_s=1.0)
    assert 1.0 - _first_side(shooter, down) > 0.5
    assert shooting.aim_shares(shooter, (0.0, 0.0)) == (0.5, 0.5)


def test_the_chance_he_reads_is_the_one_he_plays() -> None:
    # même loi à la décision, à l'xG et au départ du tir : espérance des deux côtés, chacun à sa part
    shooter, keeper = _shooter(16.0, note=95), _keeper(-1.5)
    aims = shooting.aim_angles(shooter, GOAL)
    sides = shooting._aim_sides(shooter, GOAL, keeper, [keeper])
    first, second = shooting.aim_shares(shooter, (sides[0][2], sides[1][2]))
    chance = shooting.occasion_quality(shooter, GOAL, keeper, [keeper])
    assert abs(chance - (first * sides[0][2] + second * sides[1][2])) < 1e-12
    assert shooting.shot_outcome_shares(shooter, GOAL, keeper, [keeper]) == (
        chance, shooting.physical_block_probability(shooter, GOAL, [keeper], keeper))
    seed_streams(3)
    draws = [shooting.draw_shot_error(shooter, GOAL, [keeper], keeper) for _ in range(4000)]
    widths = [d[0] for d in draws if d is not None]
    # part jouée du côté 1, parmi les tirs non dévissés
    kept = [1.0 - shooting._shank_share(shooter, GOAL, [keeper], a) for a in aims]
    share = second * kept[1] / (first * kept[0] + second * kept[1])
    assert second > 0.8
    assert abs(statistics.fmean(widths) - (share * aims[1] + (1.0 - share) * aims[0])) < 0.01


def test_the_shot_event_reads_the_keeper_on_the_ground_like_the_shot() -> None:
    standing, down = _keeper(-0.5), replace(_keeper(-0.5), down_s=1.0)
    shooter = _shooter(11.0, note=75)
    assert shooting.occasion_quality(shooter, GOAL, down, [down]) > shooting.occasion_quality(shooter, GOAL, standing, [standing])


def test_a_clean_shot_from_16_to_20_m_follows_the_target_table() -> None:
    # tireur et gardien neutres, gardien bien placé, sans défenseur (scène du banc `scripts/shot_calibration.py`) :
    # avant le 05l, 0,204 à 16 m et 0,118 à 20 m contre 0,088 et 0,059 dans la table cible (`_XG_LOGIT`)
    for depth in (16.0, 20.0):
        at = Vec2(PITCH_LENGTH_M - depth, GOAL_CENTER_Y)
        shooter = _shooter(depth)
        keeper = player("Gardien", "away", x=GOAL.x + (at - GOAL).normalized().x * shooting.KEEPER_REFERENCE_M,
                        y=GOAL_CENTER_Y, poste="GK")
        ratio = shooting.physical_shot_chance(shooter, GOAL, keeper, [keeper]) / shooting.base_chance(at, GOAL)
        assert 0.8 <= ratio <= 1.3, (depth, ratio)
