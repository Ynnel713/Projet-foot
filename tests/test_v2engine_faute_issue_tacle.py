"""Faute au tacle liée à l'issue du duel (ticket v2-realisme/L152, DEC-206) : un tacle dont le tirage de réussite gagne
est sifflé trois fois moins qu'un tacle raté, à facteurs fixes ; le plafond s'applique une fois, après le facteur ; aucun
tirage ajouté ; à Aggression égale, un bon tacleur fait moins de fautes qu'un mauvais (par sa seule réussite)."""

from __future__ import annotations

import math
from dataclasses import replace

import pytest

from tests.scenes import player
from v2engine import duel, flux
from v2engine.duel import (TACKLE_FOUL_LOST_FACTOR, TACKLE_FOUL_MAX, TACKLE_FOUL_OUTCOME_RATIO,
                           TACKLE_FOUL_WEIGHTED_SUCCESS, TACKLE_FOUL_WON_FACTOR, resolve_tackle,
                           tackle_foul_given_outcome, tackle_probabilities)
from v2engine.flux import seed_streams
from v2engine.geometry import Vec2


def _face(tackling: int, aggression: int = 55):
    """Porteur arrêté en (50, 34), corps vers +x ; tacleur de face à 1 m, immobile."""
    holder = replace(player("Porteur", "home", 50.0, 34.0, "MC", Strength=55), facing=Vec2(1.0, 0.0))
    tackler = replace(player("Tacleur", "away", 51.0, 34.0, "DC", Tackling=tackling, Aggression=aggression),
                      facing=Vec2(-1.0, 0.0))
    return tackler, holder


def test_factors_keep_the_ratio_and_the_weighted_mean() -> None:
    """Rapport gagné / raté = 1/3 ; à la réussite moyenne pondérée mesurée, la faute moyenne est inchangée."""
    assert TACKLE_FOUL_WON_FACTOR / TACKLE_FOUL_LOST_FACTOR == pytest.approx(TACKLE_FOUL_OUTCOME_RATIO)
    s_w = TACKLE_FOUL_WEIGHTED_SUCCESS
    assert s_w * TACKLE_FOUL_WON_FACTOR + (1 - s_w) * TACKLE_FOUL_LOST_FACTOR == pytest.approx(1.0)
    assert TACKLE_FOUL_WON_FACTOR < 1.0 < TACKLE_FOUL_LOST_FACTOR
    assert TACKLE_FOUL_WON_FACTOR == pytest.approx(0.472, abs=1e-3)
    assert TACKLE_FOUL_LOST_FACTOR == pytest.approx(1.417, abs=1e-3)


def test_foul_depends_on_the_outcome_and_is_capped_once() -> None:
    assert tackle_foul_given_outcome(0.3, True) == pytest.approx(0.3 * TACKLE_FOUL_WON_FACTOR)
    assert tackle_foul_given_outcome(0.3, False) == pytest.approx(0.3 * TACKLE_FOUL_LOST_FACTOR)
    assert tackle_foul_given_outcome(0.8, False) == TACKLE_FOUL_MAX  # 0,8 x 1,417 > 0,90 : plafond, une fois
    assert tackle_foul_given_outcome(0.8, True) == pytest.approx(0.8 * TACKLE_FOUL_WON_FACTOR)
    assert tackle_foul_given_outcome(1.2, True) == pytest.approx(1.2 * TACKLE_FOUL_WON_FACTOR)  # brut non plafonné avant


class _Draws:
    def __init__(self, values):
        self.values = list(values)

    def random(self) -> float:
        return self.values.pop(0)


def test_resolve_tackle_reads_the_foul_on_the_same_success_draw(monkeypatch: pytest.MonkeyPatch) -> None:
    """Tirages pilotés : même second tirage, sifflé s'il rate, pas s'il gagne."""
    tackler, holder = _face(55)
    success, foul = tackle_probabilities(tackler, holder)
    between = (foul * TACKLE_FOUL_WON_FACTOR + foul) / 2  # au-dessus du seuil gagné, sous le seuil raté
    monkeypatch.setattr(duel, "DUEL", _Draws([success * 0.5, between, min(0.999, success + (1 - success) / 2), between]))
    won = resolve_tackle(tackler, holder)
    lost = resolve_tackle(tackler, holder)
    assert won.won and not won.foul
    assert not lost.won and lost.foul


def test_no_extra_draw() -> None:
    """Deux tirages du flux DUEL par tacle, comme avant le L152."""
    tackler, holder = _face(55)
    seed_streams(3)
    for _ in range(50):
        resolve_tackle(tackler, holder)
    after = flux.DUEL.getstate()
    seed_streams(3)
    for _ in range(100):
        flux.DUEL.random()
    assert flux.DUEL.getstate() == after


def _expected_foul(tackling: int) -> float:
    success, foul = tackle_probabilities(*_face(tackling))
    return success * tackle_foul_given_outcome(foul, True) + (1 - success) * tackle_foul_given_outcome(foul, False)


def test_good_tackler_fouls_less_at_equal_aggression() -> None:
    """Tackling 99 contre 11, Aggression 55, de face : chance de faute attendue plus basse, par la seule réussite ;
    tirage semé conforme à l'attendu."""
    high, low = _expected_foul(99), _expected_foul(11)
    s99, s11 = tackle_probabilities(*_face(99))[0], tackle_probabilities(*_face(11))[0]
    mean_factor = lambda s: s * TACKLE_FOUL_WON_FACTOR + (1 - s) * TACKLE_FOUL_LOST_FACTOR  # noqa: E731
    assert high / low == pytest.approx(mean_factor(s99) / mean_factor(s11))
    assert high < low * 0.6
    for tackling, expected in ((99, high), (11, low)):
        seed_streams(5)
        results = [resolve_tackle(*_face(tackling)) for _ in range(4000)]
        assert sum(r.foul for r in results) / 4000 == pytest.approx(expected, abs=0.025)


def test_won_draws_foul_three_times_less_than_lost_draws() -> None:
    """Même tacle tiré 6 000 fois : part de faute des tirages gagnants environ le tiers de celle des ratés."""
    tackler, holder = _face(55)
    success, _ = tackle_probabilities(tackler, holder)
    seed_streams(9)
    won_fouls = won_n = lost_fouls = lost_n = 0
    for _ in range(6000):
        draw = flux.DUEL.getstate()
        result = resolve_tackle(tackler, holder)
        flux.DUEL.setstate(draw)
        first = flux.DUEL.random()
        flux.DUEL.random()
        if first < success:
            won_n += 1
            won_fouls += result.foul
        else:
            lost_n += 1
            lost_fouls += result.foul
    ratio = (won_fouls / won_n) / (lost_fouls / lost_n)
    assert math.isclose(ratio, TACKLE_FOUL_OUTCOME_RATIO, abs_tol=0.07)
