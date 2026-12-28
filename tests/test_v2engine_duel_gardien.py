"""Duel de l'attaquant avec le gardien (ticket v2-realisme/L100e, DEC-313) : le porteur prévoit le plongeon, en compte le prix et
peut choisir de passer le gardien, par la même loi que son issue."""

from __future__ import annotations

import inspect
from dataclasses import replace

import pytest

from tests.scenes import player
from v2engine import cerveau, conduite, decision, gardien, match
from v2engine.ball_state import BallState
from v2engine.decision import arrival_s, choose_action, dribble_options, evaluate_options
from v2engine.flux import seed_streams
from v2engine.geometry import PITCH_LENGTH_M, Vec2
from v2engine.movement import step

GOAL, FORWARD = Vec2(PITCH_LENGTH_M, 34.0), Vec2(1.0, 0.0)


def _holder(x: float = 96.0, y: float = 34.0, speed: float = 5.0, **notes):
    return replace(player("Porteur", "home", x, y, "BU", **{"Dribbling": 70, "Finishing": 70, "Composure": 70, **notes}),
                   velocity=Vec2(speed, 0.0), facing=FORWARD)


def _keeper(x: float = 100.0, y: float = 34.0, down_s: float = 0.0, **notes):
    return replace(player("Gardien", "away", x, y, "GK", **{"One_on_Ones": 70, **notes}), facing=Vec2(-1.0, 0.0), down_s=down_s)


def _straight(holder, keeper, others=(), told: bool = True) -> float:
    return dribble_options(holder, [*others, replace(keeper, down_s=0.0)], 0.0, None, 1.0, keeper if told else None)[0].value


def _share_at_the_keeper(holder, keeper, others=(), draws: int = 200) -> float:
    """Part des choix qui partent en conduite dans une direction où le plongeon l'attend."""
    seed_streams(3)
    met = 0
    for _ in range(draws):
        action = choose_action(holder, [holder, replace(keeper, down_s=0.0), *others], GOAL, keeper)
        met += action.kind == "dribble" and decision._dive_ahead(holder, [keeper, *others], keeper, 0.0, action.point) is not None
    return met / draws


def test_he_sees_a_gain_in_beating_the_keeper_and_a_price_in_losing() -> None:
    """Seul, droit sur le gardien : passer vaut plus que s'arrêter devant lui, et moins qu'une voie sans gardien."""
    holder, keeper = _holder(), _keeper()
    blind = _straight(holder, keeper, told=False)
    assert blind < _straight(holder, keeper) < dribble_options(holder, [], 0.0, None, 1.0)[0].value
    # battu d'avance : le prix domine, la conduite vaut moins que ce que croyait le porteur aveugle
    assert _straight(_holder(Dribbling=20), _keeper(One_on_Ones=95)) < blind


def test_dribbling_and_one_on_ones_move_the_value_of_going_through() -> None:
    values = {(d, o): _straight(_holder(Dribbling=d), _keeper(One_on_Ones=o)) for d in (60, 85) for o in (60, 85)}
    assert values[85, 60] > values[60, 60] > values[60, 85]
    assert values[85, 60] > values[85, 85] > values[60, 85]


def test_strong_dribbler_goes_at_a_weak_keeper_and_the_reverse_gives_up() -> None:
    bold = _share_at_the_keeper(_holder(Dribbling=95, Finishing=40), _keeper(One_on_Ones=30))
    shy = _share_at_the_keeper(_holder(Dribbling=30, Finishing=40), _keeper(One_on_Ones=95))
    assert bold > 0.5 and shy < 0.1


def test_a_keeper_on_the_ground_leaves_the_way_to_the_goal() -> None:
    """Gardien battu, au sol près du chemin : le porteur sait qu'il peut finir ; debout au même endroit, non."""
    holder = _holder(100.0)
    down, up = _keeper(101.0, 36.0, down_s=1.2), _keeper(101.0, 36.0)
    assert _straight(holder, down) > 0.9 > _straight(holder, up)
    # et le temps au sol compte pour la course de n'importe quel adversaire, élan perdu
    running = replace(up, velocity=Vec2(-5.0, 0.0))
    there = Vec2(95.0, 34.0)
    assert arrival_s(replace(running, down_s=0.7), there) == pytest.approx(0.7 + arrival_s(up, there))
    assert arrival_s(running, there) < arrival_s(up, there)


def test_a_defender_coming_back_makes_him_go_less() -> None:
    holder, keeper = _holder(), _keeper()
    back = replace(player("Défenseur", "away", 101.5, 32.5, "DC"), velocity=Vec2(0.0, 0.0))
    assert _straight(holder, keeper, [back]) < _straight(holder, keeper)


def test_far_from_the_keeper_or_without_him_nothing_changes(monkeypatch) -> None:
    far, keeper = _holder(60.0), _keeper()
    rivals = [keeper, player("Défenseur", "away", 66.0, 36.0, "DC")]
    before = dribble_options(far, rivals, 0.2, None, 0.6)
    monkeypatch.setattr(gardien, "dive_ahead", lambda *a: pytest.fail("rien à prévoir si loin"))
    assert dribble_options(far, rivals, 0.2, None, 0.6, keeper) == before
    goalie = replace(_holder(), poste="GK")
    assert dribble_options(goalie, rivals, 0.2, None, 0.6, keeper) == dribble_options(goalie, rivals, 0.2, None, 0.6)


def test_a_gesture_that_ends_at_the_keepers_feet_has_its_price() -> None:
    """Contournement droit devant, crochet qui rentre vers l'axe : le même prix, au bout du geste ; gardien loin, aucun."""
    for options, x, y, place in ((decision.take_on_options, 94.0, 34.0, (97.5, 34.0)), (decision.hook_options, 103.0, 40.0, (104.0, 37.0))):
        holder, defender = _holder(x, y), player("Défenseur", "away", x + 1.2, y, "DC")
        close = options(holder, [defender], 0.5, None, None, frozenset(), _keeper(*place))
        alone = options(holder, [defender], 0.5, None)
        assert alone and len(close) == len(alone)
        assert any(c.value < a.value for c, a in zip(close, alone))
        assert options(holder, [defender], 0.5, None, None, frozenset(), _keeper(20.0)) == alone


def test_one_law_for_the_choice_and_the_outcome(monkeypatch) -> None:
    """La décision et l'issue lisent les mêmes fonctions : les changer change les deux."""
    holder, keeper, asked = _holder(), _keeper(), []
    real = gardien.dive_win_probability
    monkeypatch.setattr(gardien, "dive_win_probability", lambda *a: asked.append(inspect.stack()[1].function) or real(*a))
    dribble_options(holder, [keeper], 0.0, None, 1.0, keeper)
    ball = BallState(position=Vec2(99.5, 34.0), velocity=Vec2(0.0, 0.0), holder="Porteur", next_decision_s=99.0)
    seed_streams(1)
    match._keeper_dive(ball, replace(holder, position=Vec2(99.0, 34.0)), [holder, keeper], ball.position, 0.1, 10.0, None)
    assert {"_dive_priced", "_keeper_dive"} == set(asked)
    for user in (match._dive_contact, gardien.dive_ahead):
        assert "dive_reaches(" in inspect.getsource(user)
    assert "gardien.pace_to_place(" in inspect.getsource(cerveau) and "gardien.face_place(" in inspect.getsource(cerveau)


@pytest.mark.parametrize(("x", "y", "keeper_x", "speed"), [(92.0, 34.0, 99.0, 5.0), (93.0, 36.0, 101.0, 5.0), (95.0, 38.0, 100.0, 4.0)])
def test_the_dive_he_foresees_is_the_one_that_is_played(x: float, y: float, keeper_x: float, speed: float) -> None:
    """Scène jouée pas à pas avec les pièces du match (course, touches, cerveau du gardien, contact), sans défenseur ni erreur de
    placement : le plongeon part où et quand il l'avait prévu."""
    holder, keeper = _holder(x, y, speed), _keeper(keeper_x)
    top = decision.max_speed_mps(decision.effective_rating(holder, "Pace")) * decision.dribble_speed_factor(holder, 0.0)
    seen = gardien.dive_ahead(holder, keeper, FORWARD, 10.0, top, [], decision.DECISION_INTERVAL_S)
    assert seen is not None
    ball = BallState(position=holder.position + FORWARD * match.CONTROL_RADIUS_M, velocity=Vec2(0.0, 0.0), holder="Porteur")
    ball.touch = conduite.new_touch(holder, 0.0, ball.position, holder.position + FORWARD * 20.0, match.CONTROL_RADIUS_M)
    for k in range(1, 40):
        now, before = k * match.TICK_SECONDS, ball.position
        ball.position = conduite.ball_at(ball.touch, now)
        place = cerveau.think(keeper, ball, [holder, keeper], now / 60.0, None)
        holder = step(holder, match.TICK_SECONDS, holder.position + FORWARD * 20.0, 0.0,
                      top / decision.max_speed_mps(decision.effective_rating(holder, "Pace")), look_at=ball.position)
        if conduite.touch_due(ball.touch, now):
            ball.touch = conduite.new_touch(holder, now, ball.position, holder.position + FORWARD * 20.0, match.CONTROL_RADIUS_M)
        keeper = step(keeper, match.TICK_SECONDS, place.target, 0.0, place.intensity, look_at=ball.position)
        at = match._dive_contact(ball, holder, keeper, before, match.TICK_SECONDS, now)
        if at is not None:
            assert now == pytest.approx(seen[0], abs=match.TICK_SECONDS + 1e-9) and at.distance_to(seen[1]) < 0.7
            return
    pytest.fail("aucun plongeon joué")


def test_calculation_constants_never_decide(monkeypatch) -> None:
    """Pas de calcul égal à celui du match ; la borne de temps n'est jamais atteinte, même porteur arrêté ou contre un bord."""
    assert gardien.DIVE_STEP_S == match.TICK_SECONDS
    cases = [(holder, keeper, heading) for holder in (_holder(speed=0.0), _holder(speed=7.0), _holder(103.0, 1.0, 0.0, Pace=20), _holder(104.9, 40.0))
             for keeper in (_keeper(), _keeper(104.0, 45.0), _keeper(down_s=1.3))
             for heading in (FORWARD, Vec2(0.0, 1.0), Vec2(0.0, -1.0), Vec2(0.7071, 0.7071), Vec2(0.7071, -0.7071))]
    top = 0.6 * decision.max_speed_mps(20)

    def foreseen() -> list:
        return [gardien.dive_ahead(h, k, heading, 10.0, top, [], 0.5) for h, k, heading in cases]
    short = foreseen()
    monkeypatch.setattr(gardien, "DIVE_HORIZON_S", 40.0)
    assert foreseen() == short


def _kinds(holder, players, keeper) -> dict[str, float]:
    best: dict[str, float] = {}
    for option in evaluate_options(holder, players, GOAL, keeper):
        best[option.kind] = max(best.get(option.kind, -9.0), option.value)
    return best


def test_closed_angle_with_a_free_mate_is_not_a_shot() -> None:
    holder, keeper = _holder(100.0, 46.0, 2.0), _keeper(103.6, 37.5)
    mate = player("Partenaire", "home", 98.0, 34.0, "BU")
    best = _kinds(holder, [holder, mate, keeper], keeper)
    assert max(best["pass"], best["dribble"]) > best["shot"]


def test_open_angle_is_a_shot() -> None:
    holder, keeper = _holder(95.0, 34.0, 2.0, Dribbling=50), _keeper(103.5, 36.5, One_on_Ones=80)
    best = _kinds(holder, [holder, keeper], keeper)
    assert best["shot"] == max(best.values())


@pytest.mark.parametrize(("dx", "dy"), [(4.0, 6.0), (0.0, 8.0), (-6.0, 5.0)])
def test_a_mate_ahead_beside_or_behind_can_be_served(dx: float, dy: float) -> None:
    """Hors-jeu écarté par un défenseur sur la ligne de but : seule la place du partenaire change."""
    holder, keeper = _holder(92.0, 30.0, 2.0), _keeper(100.0, 32.0)
    mate, last = player("Partenaire", "home", 92.0 + dx, 30.0 + dy, "BU"), player("Défenseur", "away", 104.0, 60.0, "DC")
    options = evaluate_options(holder, [holder, mate, keeper, last], GOAL, keeper)
    assert any(o.kind == "pass" and o.target.name == "Partenaire" and o.value > 0.0 for o in options)
