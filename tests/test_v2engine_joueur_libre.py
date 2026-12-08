"""Joueur libre : options offensives évidentes ignorées par le porteur (lot v2-realisme/L42a, ticket 30a), mesure seule."""

from __future__ import annotations

from dataclasses import replace

import pytest

import v2engine.flux as flux
from scripts.measure_v2 import free_player_report
from scripts.v2_indicators import Collector, vision_band
from tests.scenes import player
from v2engine.bloc import FREE_M
from v2engine.decision import Action, choose_action, evaluate_options, vision_range_m
from v2engine.geometry import PITCH_LENGTH_M, Vec2
from v2engine.joueur_libre import (HORS_PORTEE, MOINS_BIEN_NOTEE, RELANCE_LONGUE, FreePlayerAudit, audit_decision,
                                   obvious_options, played_kind, zone_of)
from v2engine.trace import PERTE, DecisionRecord, TraceEvent

GOAL = Vec2(PITCH_LENGTH_M, 34.0)


def _scene(vision: int, holder_x: float = 40.0, poste: str = "MC", wing: tuple[float, float] = (65.0, 10.0)):
    """Porteur dans l'axe, un soutien proche derrière lui, un ailier seul dans le couloir gauche ; un adversaire près du
    porteur, deux défenseurs et le gardien loin de l'ailier (il est en jeu)."""
    holder = replace(player("H", x=holder_x, y=34.0, poste=poste, Vision=vision, Decisions=55), facing=Vec2(1.0, 0.0))
    support = player("N", x=holder_x - 6.0, y=40.0, poste="MDC")
    winger = player("AG", x=wing[0], y=wing[1], poste="AG")
    rivals = [player("R1", "away", x=holder_x + 6.0, y=36.0), player("R2", "away", x=90.0, y=50.0, poste="DC"),
              player("R3", "away", x=92.0, y=60.0, poste="DC"), player("G", "away", x=103.0, y=34.0, poste="GK")]
    return holder, [holder, support, winger, *rivals]


def test_lone_winger_at_35_m_is_obvious_and_out_of_vision_range_at_vision_55() -> None:
    holder, players = _scene(55)
    winger = players[2]
    assert holder.position.distance_to(winger.position) == pytest.approx(34.7, abs=0.1)
    assert holder.position.distance_to(winger.position) > vision_range_m(55)  # 24,4 m
    assert [m.name for m in obvious_options(holder, players, GOAL)] == ["AG"]
    flux.seed_streams(1)
    action = choose_action(holder, players, GOAL, None)
    audit = audit_decision(holder, players, GOAL, action, None)
    assert audit.obvious == 1 and not audit.obvious_played
    assert [cause for cause, _ in audit.ignored] == [HORS_PORTEE]


def test_winger_out_of_vision_range_offered_as_a_long_ball_in_build_up_is_not_called_out_of_range() -> None:
    holder, players = _scene(40, holder_x=20.0, poste="DC", wing=(55.0, 8.0))
    assert holder.position.distance_to(players[2].position) > vision_range_m(40)
    flux.seed_streams(1)
    action = choose_action(holder, players, GOAL, None, build_up=True)
    audit = audit_decision(holder, players, GOAL, action, None)
    if audit.obvious_played:  # relance longue jouée vers lui : rien d'ignoré
        assert action.lofted and action.target.name == "AG"
    else:
        assert [cause for cause, _ in audit.ignored] == [RELANCE_LONGUE]


def test_a_marked_or_backward_teammate_is_not_an_obvious_option() -> None:
    holder, players = _scene(55)
    marked = [p if p.name != "R2" else replace(p, position=Vec2(65.0, 10.0 + FREE_M - 0.5)) for p in players]
    assert obvious_options(holder, marked, GOAL) == []  # adversaire à moins de 9 m : pas libre
    behind = [p if p.name != "AG" else replace(p, position=Vec2(30.0, 34.0)) for p in players]
    assert obvious_options(holder, behind, GOAL) == []  # derrière le porteur, dans l'axe


def test_a_seen_teammate_who_is_worth_less_is_reported_with_the_value_gap() -> None:
    holder, players = _scene(99)  # Vision 99 : l'ailier est à portée
    flux.seed_streams(1)
    action = choose_action(holder, players, GOAL, None)
    audit = audit_decision(holder, players, GOAL, action, None)
    if not audit.obvious_played:
        (cause, gap), = audit.ignored
        assert cause != HORS_PORTEE
        if cause == MOINS_BIEN_NOTEE:
            assert 0.0 <= gap <= 2.0


def test_the_audit_draws_nothing_the_options_and_the_streams_are_unchanged() -> None:
    holder, players = _scene(70)
    flux.seed_streams(7)
    plain = evaluate_options(holder, players, GOAL, None)
    after_plain = (flux.PERCEPTION.getstate(), flux.DECISION.getstate())
    flux.seed_streams(7)
    found: dict = {}
    audited = evaluate_options(holder, players, GOAL, None, audit=found)
    assert (flux.PERCEPTION.getstate(), flux.DECISION.getstate()) == after_plain
    assert [(o.kind, o.value, getattr(o.target, "name", None)) for o in plain] == \
        [(o.kind, o.value, getattr(o.target, "name", None)) for o in audited]
    assert set(found) == {"seen", "onside", "candidates"}


def test_played_kind_zone_and_band() -> None:
    holder = player("H", x=50.0, y=34.0)
    back = Action("pass", 0.0, player("B", x=40.0, y=34.0))
    ahead = Action("pass", 0.0, player("F", x=60.0, y=34.0))
    side = Action("pass", 0.0, player("S", x=51.0, y=20.0))
    assert [played_kind(holder, a, GOAL) for a in (back, ahead, side)] == \
        ["passe en retrait", "passe vers l'avant", "passe latérale"]
    assert played_kind(holder, Action("dribble", 0.0), GOAL) == "conduite"
    assert zone_of("home", 10.0) == "tiers défensif" and zone_of("away", 10.0) == "tiers offensif"
    assert [vision_band(n) for n in (40, 45, 46, 64, 65, 75)] == ["45 et moins"] * 2 + ["46 à 64"] * 2 + ["65 et plus"] * 2


def _record(minute: float, audit: FreePlayerAudit, player_name: str = "H") -> DecisionRecord:
    return DecisionRecord(minute, player_name, "home", "pass", None, 3, True, free_player=audit)


def test_report_counts_ignored_options_causes_and_losses_within_5_s() -> None:
    ignored = FreePlayerAudit(40.0, 50.0, "milieu", "tiers médian", "passe en retrait", 1, False,
                              ((HORS_PORTEE, 0.0),), (1, 2, 3, 4), 12.0, -8.0)
    played = FreePlayerAudit(75.0, 50.0, "milieu", "tiers médian", "passe vers l'avant", 1, True, (), (0, 0, 1, 2),
                             35.0, 20.0, True, True)
    c = Collector()
    c.on_free_player([_record(1.0, ignored), _record(2.0, played)],
                     [TraceEvent(1, 1.0 + 3.0 / 60.0, PERTE, "home", "H", None, "passe interceptée")])
    c.matches = 1
    out: dict = {}
    free_player_report(c.count, 1, out)
    assert out["joueur libre : options évidentes ignorées, par match"] == 1
    assert out[f"joueur libre, cause : {HORS_PORTEE} (part des ignorées)"] == 1.0
    assert out["joueur libre, option évidente ignorée : perdues dans les 5 s (part)"] == 1.0
    assert out["joueur libre, option évidente jouée : perdues dans les 5 s (part)"] == 0.0
    assert out["joueur libre, joué à la place : passe en retrait (part)"] == 1.0
    assert out["joueur libre, Vision 65 et plus : passes de plus de 30 m (part des passes)"] == 1.0
    assert out["joueur libre, Vision 45 et moins : passes progressives (part des passes)"] == 0.0
    assert out["joueur libre, saturation à 12 m, perdues dans les 5 s : 3 adversaires ou plus (part)"] == 1.0


# --- L42b : voir et valoriser le joueur libre ---------------------------------------------------------------------------


def test_lone_winger_pass_is_worth_more_than_the_same_winger_marked() -> None:
    from v2engine.decision import receiver_space_danger
    from v2engine.danger import danger
    holder, players = _scene(99)
    winger = players[2]
    rivals = [p for p in players if p.team == "away"]
    marker = player("M", "away", x=winger.position.x + 1.5, y=winger.position.y)
    free_value = receiver_space_danger(winger, rivals)
    marked_value = receiver_space_danger(winger, rivals + [marker])
    assert free_value > danger(winger.position, "home")  # l'espace devant lui compte
    assert marked_value == pytest.approx(danger(winger.position, "home"))  # marqué : sa case seulement
    flux.seed_streams(1)
    free_pass = max(o.value for o in evaluate_options(holder, players, GOAL, None)
                    if o.kind == "pass" and o.target.name == "AG")
    flux.seed_streams(1)
    marked_pass = max(o.value for o in evaluate_options(holder, players + [marker], GOAL, None)
                      if o.kind == "pass" and o.target.name == "AG")
    assert free_pass > marked_pass


def _spotted_share(vision: int, marked: bool = False, draws: int = 400) -> float:
    """Part des décisions où l'ailier, seul à 47,7 m (au-delà de la portée à Vision 40 et 75), est envisagé."""
    from v2engine.decision import visible_teammates
    holder, players = _scene(vision, wing=(80.0, 8.0))
    rivals = [p for p in players if p.team == "away"]
    if marked:
        rivals.append(player("M", "away", x=80.0, y=11.0))
    mates = [p for p in players if p.team == "home" and p.name != "H"]
    flux.seed_streams(3)
    return sum(any(m.name == "AG" for m in visible_teammates(holder, mates, GOAL, rivals)) for _ in range(draws)) / draws


def test_a_free_player_beyond_vision_range_is_spotted_more_often_with_better_vision() -> None:
    from v2engine.decision import free_spot_probability, visible_teammates
    holder, players = _scene(75, wing=(80.0, 8.0))
    assert holder.position.distance_to(players[2].position) > vision_range_m(75)
    mates = [p for p in players if p.team == "home" and p.name != "H"]
    assert all(m.name != "AG" for m in visible_teammates(holder, mates, GOAL))  # sans adversaires : comme avant
    low, high = _spotted_share(40), _spotted_share(75)
    assert low == pytest.approx(free_spot_probability(40), abs=0.04)  # environ 7 %
    assert high == pytest.approx(free_spot_probability(75), abs=0.06)  # environ 41 %
    assert high > low + 0.25
    assert _spotted_share(75, marked=True) == 0.0  # marqué à moins de 9 m : jamais repéré hors de portée


def test_the_receiver_space_shrinks_with_the_ball_flight_and_is_ignored_for_a_through_ball(monkeypatch) -> None:
    from v2engine.decision import _pass_option, receiver_space_danger
    from v2engine.danger import danger
    winger = player("AG", x=65.0, y=10.0, poste="AG")
    cover = player("D", "away", x=78.0, y=10.0, poste="DC")  # à 13 m devant lui : il n'est pas marqué
    instant = receiver_space_danger(winger, [cover])
    late = receiver_space_danger(winger, [cover], flight_s=1.5)  # ballon en route 1,5 s : le défenseur a pris de l'avance
    assert danger(winger.position, "home") <= late < instant
    # passe en profondeur : le point visé est déjà dans l'espace, pas de second compte (remarque A4 de l'expert)
    holder = replace(player("H", x=45.0, y=30.0, Vision=99), facing=Vec2(1.0, 0.0))
    far = player("D2", "away", x=95.0, y=40.0, poste="DC")  # loin : de l'espace devant l'ailier, même après le trajet
    args = (holder, winger, [far], [winger], "home", None, 0.0, None, 0.0, 105.0, 0.0, 0.0, False)
    with_space = (_pass_option(*args).value, _pass_option(*args, through=True).value)
    monkeypatch.setattr("v2engine.decision.SPACE_SHARE", 0.0)
    without_space = (_pass_option(*args).value, _pass_option(*args, through=True).value)
    assert with_space[0] > without_space[0]  # passe au sol : l'espace devant lui compte
    assert with_space[1] == without_space[1]  # en profondeur : rien de plus
