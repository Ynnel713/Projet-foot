"""Tests du moteur V2, ticket v2-realisme/04d : la vitesse balle au pied dépend de Dribbling et baisse au contact d'un adversaire ;
la même fonction (`decision.dribble_speed_factor`) sert à l'évaluation de l'espace atteint et au déplacement du porteur.
Voir .scratch/v2-realisme/issues/04d-vitesse-de-conduite.md."""

from __future__ import annotations

from v2engine import cerveau
from v2engine.ball_state import BallState
from v2engine.decision import CONTACT_SLOWDOWN, dribble_speed_factor, free_point
from v2engine.geometry import Vec2
from v2engine.movement import PlayerState, max_speed_mps, step
from v2engine.possession import pressure


def _p(name: str, team: str = "home", x: float = 50.0, y: float = 34.0, dribbling: int | None = None) -> PlayerState:
    attributes = None if dribbling is None else {"Dribbling": dribbling}
    return PlayerState(name=name, team=team, poste="MC", position=Vec2(x, y), velocity=Vec2(0.0, 0.0), pace=60,
                       acceleration=60, stamina=60, home_target=Vec2(x, y), attributes=attributes)


def test_free_speed_grows_with_dribbling_and_keeps_the_old_value_at_the_median() -> None:
    # note médiane (62) -> valeur de base, 55 avant le ticket v2-realisme/24 ; extrêmes inchangés
    low, mid, high = (dribble_speed_factor(_p("H", dribbling=d), 0.0) for d in (11, 62, 99))
    assert low < mid < high
    assert abs(mid - 0.85) < 1e-12  # valeur d'avant le ticket pour un joueur moyen sans adversaire
    assert abs(high - 0.90) < 1e-9 and abs(low - 0.80) < 1e-9


def test_contact_slows_the_carry_in_proportion_to_the_marking() -> None:
    holder = _p("H", dribbling=55)
    free, half, contact = (dribble_speed_factor(holder, g) for g in (0.0, 0.5, 1.0))
    assert free > half > contact
    assert abs(contact - free * (1.0 - CONTACT_SLOWDOWN)) < 1e-12


def test_evaluation_and_movement_use_the_same_speed() -> None:
    holder = _p("H", dribbling=90)
    rival = _p("R", team="away", x=51.0)
    gene = pressure(holder, [rival])
    assert gene > 0.0
    intention = cerveau.think(holder, BallState(position=holder.position, velocity=Vec2(0.0, 0.0), holder="H"),
                              [holder, rival], 1.0, {})
    assert intention.action == "conduire" and intention.intensity == dribble_speed_factor(holder, gene)
    assert intention.intensity < dribble_speed_factor(holder, 0.0)


def test_a_slower_carry_reaches_less_free_space() -> None:
    holder, rival = _p("H"), _p("R", team="away", x=70.0)
    heading = Vec2(1.0, 0.0)
    fast = free_point(holder, [rival], heading, 1.0, 0.95)
    slow = free_point(holder, [rival], heading, 1.0, 0.6)
    assert fast is not None and (slow is None or slow.x <= fast.x)


def _distance_after(holder: PlayerState, seconds: float, factor: float) -> float:
    state, target = holder, Vec2(100.0, 34.0)
    for _ in range(int(seconds / 0.1)):
        state = step(state, 0.1, target, 1.0, speed_factor=factor)
    return state.position.x - holder.position.x


def test_high_dribbling_covers_more_ground_than_low_at_the_same_pace() -> None:
    high, low = _p("A", dribbling=99), _p("B", dribbling=11)
    assert high.pace == low.pace
    assert _distance_after(high, 5.0, dribble_speed_factor(high, 0.0)) > _distance_after(low, 5.0, dribble_speed_factor(low, 0.0))
    assert dribble_speed_factor(high, 0.0) * max_speed_mps(high.pace) <= max_speed_mps(high.pace)  # Pace reste le plafond


# Ticket v2-realisme/04d2 : pendant une touche, le porteur court au rendez-vous de son ballon à la vitesse qu'il veut
# balle au pied, plus à celle de la touche (qui l'empêchait d'accélérer : un bon dribbleur, aux touches plus courtes,
# démarrait plus lentement qu'un mauvais).
def _carry_from_rest(dribbling: int, seconds: float = 6.0) -> list[float]:
    """Porteur seul, départ arrêté, qui conduit droit devant (point à 10 m, redécidé toutes les 0,5 s comme le moteur) :
    part de sa vitesse max à chaque pas de 0,1 s."""
    from v2engine import conduite, match
    from v2engine.decision import DECISION_INTERVAL_S
    holder = _p("H", x=30.0, dribbling=dribbling)
    ball = BallState(position=holder.position, velocity=Vec2(0.0, 0.0), holder="H")
    top, parts = max_speed_mps(holder.pace), []
    every = round(DECISION_INTERVAL_S / 0.1)
    for k in range(round(seconds / 0.1)):
        now = k * 0.1
        if k % every == 0:
            ball.dribble = ("H", holder.position + Vec2(10.0, 0.0))
            ball.touch = conduite.new_touch(holder, now, ball.position, ball.dribble[1], match.CONTROL_RADIUS_M)
        holder = match._step_player(holder, ball, 0.1, now / 60.0, players=[holder])
        match._place_at_foot(ball, holder, now + 0.1)
        parts.append(holder.velocity.length() / top)
    return parts


def test_carry_speed_from_rest_grows_with_dribbling() -> None:
    low, mid, high = (_carry_from_rest(d) for d in (11, 55, 99))
    for start in (0, 20, 40):  # 0-2 s, 2-4 s, 4-6 s
        means = [sum(s[start:start + 20]) / 20 for s in (low, mid, high)]
        assert means[0] < means[1] < means[2]


def test_the_carrier_accelerates_during_a_touch_and_reaches_his_dribbling_speed() -> None:
    holder = _p("H", dribbling=99)
    wanted = dribble_speed_factor(holder, 0.0)
    parts = _carry_from_rest(99)
    # montée en vitesse : plus de la moitié de la vitesse voulue après 1,5 s (avant le 04d2 : 0,37 sur 0,90)
    assert parts[14] > 0.5 * wanted
    assert abs(parts[-1] - wanted) < 0.02  # puis il la tient, sans la dépasser (Pace reste le plafond)
    assert max(parts) <= wanted + 1e-9
