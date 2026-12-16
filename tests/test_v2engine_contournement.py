"""Contournement d'un défenseur (ticket v2-realisme/04g, lot L18) et défenseur face au dribble (ticket 04r, L18b) :
scènes contrôlées, profils comparés, résolution, défenseur battu."""

from __future__ import annotations

from dataclasses import replace

from scenes import player
from v2engine.ball_state import BallState
from v2engine.decision import take_on_options
from v2engine.duel import (TAKE_ON_BEATEN_S, TAKE_ON_RANGE_M, beaten_direction, take_on_defender, take_on_point,
                           take_on_probability, take_on_side, take_on_vulnerability)
from v2engine.flux import seed_streams
from v2engine.geometry import Vec2
from v2engine.match import _step_player, _take_on, _take_on_passage_s
from v2engine.trace import CONTOURNEMENT, EventLog


def _duel(dribbling: int = 60, tackling: int = 60, holder_v: float = 0.0, defender_v: float = 0.0):
    """Porteur (domicile, attaque vers x croissant) à (50, 34), défenseur à 1,5 m devant lui ; vitesses selon l'axe x."""
    holder = replace(player("Porteur", "home", 50.0, 34.0, Dribbling=dribbling), velocity=Vec2(holder_v, 0.0))
    defender = replace(player("Défenseur", "away", 51.5, 34.0, poste="DC", Tackling=tackling),
                       velocity=Vec2(defender_v, 0.0))
    return holder, defender


def test_dribbling_and_tackling_move_the_chance_never_binary() -> None:
    good = take_on_probability(*_duel(dribbling=99, tackling=60), 1)
    poor = take_on_probability(*_duel(dribbling=11, tackling=60), 1)
    stopper = take_on_probability(*_duel(dribbling=60, tackling=99), 1)
    leaky = take_on_probability(*_duel(dribbling=60, tackling=11), 1)
    assert good > poor and leaky > stopper
    for p in (good, poor, stopper, leaky):
        assert 0.0 < p < 1.0


def test_launched_holder_beats_a_standing_defender_more_than_one_who_backs_off() -> None:
    # défenseur arrêté contre défenseur qui recule à l'allure du porteur (jockey) ; et défenseur qui se jette
    standing = take_on_probability(*_duel(holder_v=5.0, defender_v=0.0), 1)
    backing = take_on_probability(*_duel(holder_v=5.0, defender_v=5.0), 1)
    rushing = take_on_probability(*_duel(holder_v=5.0, defender_v=-3.0), 1)
    assert rushing >= standing > backing


def test_defender_in_range_in_front_only_and_never_the_keeper() -> None:
    holder, defender = _duel()
    assert take_on_defender(holder, [defender]) is defender
    far = replace(defender, position=Vec2(50.0 + TAKE_ON_RANGE_M + 0.1, 34.0))
    behind = replace(defender, position=Vec2(48.5, 34.0))
    keeper = replace(defender, poste="GK")
    for other in (far, behind, keeper):
        assert take_on_defender(holder, [other]) is None


def test_both_sides_offered_in_open_play_and_a_covered_side_is_not() -> None:
    holder, defender = _duel()
    assert len(take_on_options(holder, [defender], 0.5, None)) == 2
    left = take_on_point(holder, defender, 1)
    cover = player("Couverture", "away", left.x, left.y + 3.0, poste="DC")  # couvre le côté gauche seul
    options = take_on_options(holder, [defender, cover], 0.5, None)
    assert len(options) == 1 and options[0].point.distance_to(left) > 1.0
    assert options[0].kind == "take_on" and options[0].target is defender


def test_side_off_the_pitch_is_not_offered() -> None:
    holder = player("Porteur", "home", 50.0, 1.0)
    defender = player("Défenseur", "away", 51.5, 1.0, poste="DC")
    options = take_on_options(holder, [defender], 0.5, None)
    assert len(options) == 1 and options[0].point.y > 1.0


def test_beaten_defender_is_unsettled_and_the_take_on_is_traced() -> None:
    holder, defender = _duel(dribbling=99, tackling=11, holder_v=5.0)
    outcomes = []
    for seed in range(40):
        seed_streams(seed)
        ball = BallState(position=Vec2(50.3, 34.0), velocity=Vec2(0.0, 0.0), holder="Porteur")
        ball.log = EventLog([])
        point = take_on_point(holder, defender, 1)
        won, _ = _take_on(ball, holder, "Défenseur", point, [holder, defender], 10.0)
        event = ball.log.events[-1]
        assert event.kind == CONTOURNEMENT and event.other == "Défenseur"
        assert event.detail == ("réussi" if won else "raté")
        passed = 10.0 + max(TAKE_ON_BEATEN_S, _take_on_passage_s(holder, point))
        assert (ball.unsettled_until_s.get("Défenseur", 0.0) == passed) == won
        assert ("Défenseur" in ball.beaten) == won
        if won:
            assert ball.beaten["Défenseur"][0] == 10.0 + TAKE_ON_BEATEN_S and ball.beaten["Défenseur"][2] == passed
        outcomes.append(won)
    assert any(outcomes) and not all(outcomes)


# --- Défenseur face au dribble (ticket v2-realisme/04r, lot L18b) ---


def test_defender_too_close_is_more_exposed_than_at_a_good_distance() -> None:
    holder, defender = _duel()
    close = replace(defender, position=Vec2(50.7, 34.0))
    good = replace(defender, position=Vec2(51.9, 34.0))
    assert take_on_vulnerability(holder, close, 1) > take_on_vulnerability(holder, good, 1)


def test_defender_leaning_the_wrong_way_is_beaten_on_the_other_side() -> None:
    holder, defender = _duel()
    leaning_left = replace(defender, velocity=Vec2(0.0, 2.0))  # il glisse vers le côté 1 (y croissant)
    assert take_on_side(holder, defender, take_on_point(holder, defender, 1)) == 1
    assert take_on_probability(holder, leaning_left, -1) > take_on_probability(holder, leaning_left, 1)


def test_defender_turned_away_is_more_exposed() -> None:
    holder, defender = _duel()
    facing = replace(defender, facing=Vec2(-1.0, 0.0))  # face au porteur
    turned = replace(defender, facing=Vec2(1.0, 0.0))  # dos au porteur
    assert take_on_vulnerability(holder, turned, 1) > take_on_vulnerability(holder, facing, 1)


def test_reading_the_gesture_protects_the_defender() -> None:
    holder, _ = _duel()
    reader = replace(player("Défenseur", "away", 51.5, 34.0, poste="DC", Anticipation=99, Decisions=99),
                     facing=Vec2(-1.0, 0.0))
    naive = replace(player("Défenseur", "away", 51.5, 34.0, poste="DC", Anticipation=11, Decisions=11),
                    facing=Vec2(-1.0, 0.0))
    assert take_on_probability(holder, naive, 1) > take_on_probability(holder, reader, 1)


def test_beaten_direction_is_his_run_or_the_side_he_bit() -> None:
    holder, defender = _duel()
    running = replace(defender, velocity=Vec2(-3.0, 0.0))
    assert beaten_direction(holder, running, 1).x < -0.99
    bit = beaten_direction(holder, defender, 1)  # arrêté, geste à gauche : il part à droite
    assert bit.y < -0.99


def test_a_beaten_defender_is_not_taken_on_again() -> None:
    holder, defender = _duel()
    assert take_on_defender(holder, [defender], frozenset({"Défenseur"})) is None
    assert take_on_options(holder, [defender], 0.5, None, beaten=frozenset({"Défenseur"})) == []


def _recovery_s(defender_v: float, agility: int) -> tuple[float | None, float]:
    """Scène du battu (04r) : porteur qui file à 5 m/s, défenseur battu à 1,5 m devant lui (geste côté 1). Temps pour
    revenir à moins de 1,5 m du porteur, et écart latéral du défenseur à la fin du déséquilibre initial."""
    holder = replace(player("Porteur", "home", 50.0, 34.0), velocity=Vec2(5.0, 0.0))
    defender = replace(player("Défenseur", "away", 51.5, 34.0, poste="DC", Agility=agility),
                       velocity=Vec2(defender_v, 0.0), facing=Vec2(-1.0, 0.0))
    ball = BallState(position=Vec2(50.3, 34.0), velocity=Vec2(5.0, 0.0), holder="Porteur")
    ball.beaten["Défenseur"] = (TAKE_ON_BEATEN_S, beaten_direction(holder, defender, 1), 0.8)
    t, dt, lean = 0.0, 0.1, 0.0
    while t < 8.0:
        defender = _step_player(defender, ball, dt, t / 60.0, [holder, defender])
        holder = replace(holder, position=holder.position + Vec2(5.0, 0.0) * dt)
        ball.position = holder.position
        t += dt
        if abs(t - TAKE_ON_BEATEN_S) < dt / 2:
            lean = defender.position.y - 34.0
        if t > TAKE_ON_BEATEN_S and defender.position.distance_to(holder.position) < 1.5:
            return t, lean
    return None, lean


def test_beaten_defender_recovers_by_physics_launched_later_agile_sooner_never_frozen() -> None:
    standing, lean = _recovery_s(0.0, 60)
    launched, _ = _recovery_s(-4.0, 60)
    agile, _ = _recovery_s(-4.0, 99)
    clumsy, _ = _recovery_s(-4.0, 11)
    assert standing is not None and launched is not None and agile is not None and clumsy is not None
    assert launched > standing  # lancé, il met plus longtemps à revenir
    assert agile < clumsy  # Agility par la physique seule (freinage, virage, rotation)
    assert lean < -0.1  # arrêté, il s'est décalé du côté où il a mordu (jamais gelé)


def test_one_draw_decides_the_winner_and_whether_the_defender_masters_the_ball() -> None:
    # ticket v2-realisme/L151 (DEC-049) : même gagnant qu'avec le seul tirage du duel ; raté : maîtrisé avec la part q
    from v2engine.duel import clean_tackle_share, gesture_outcome
    from v2engine.flux import DUEL
    for p in (0.2, 0.5, 0.8):
        DUEL.seed(7)
        draws = [DUEL.random() for _ in range(20000)]
        DUEL.seed(7)
        outcomes = [gesture_outcome(p) for _ in range(20000)]
        assert [won for won, _ in outcomes] == [u < p for u in draws]
        assert not any(clean for won, clean in outcomes if won)
        failed = [clean for won, clean in outcomes if not won]
        q = 1.0 - p
        assert abs(sum(failed) / len(failed) - clean_tackle_share(q)) < 0.02  # q au carré parmi les pertes, soit q
