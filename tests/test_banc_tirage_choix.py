"""Banc hors match du tirage du choix (ticket v2-realisme/52a) : structures S0 à S3 sur des situations construites,
lecture des repères, calage, export des situations par le relevé du 51."""

from __future__ import annotations

import numpy as np
import pytest

from scripts import banc_tirage_choix as banc
from scripts.mesure_ecart_meilleur_choix import play
from v2engine import decision


def test_current_points_are_the_engine_ones() -> None:
    assert banc.CURRENT_POINTS == decision._ERROR_POINTS


def test_expected_max() -> None:
    assert banc.expected_max(1) == 0.0
    assert banc.expected_max(2) == pytest.approx(0.5642, abs=1e-3)
    assert banc.expected_max(5) == pytest.approx(1.1630, abs=1e-3)


def test_distinct_dribbles() -> None:
    values = np.asarray([1.0, 0.995, 0.8, 0.5])
    assert banc.distinct_dribbles(values, np.asarray([0, 1, 2])).tolist() == [0, 2]


def _draws(n: int, trials: int = 4000, seed: int = 0):
    rng = np.random.default_rng(seed)
    return rng.standard_normal((trials, n)), rng.standard_normal((trials, n))


def test_tiny_error_takes_the_best() -> None:
    case = banc.Case("ddpps", (0.7, 1.0, 0.6, 0.9, 0.2), 70.0)
    noise, fresh = _draws(5, 50)
    for s in banc.STRUCTURES:
        assert (banc.choices(case, s, np.asarray([1e-6]), noise, fresh) == 1).all()


@pytest.mark.parametrize("structure, share", [("S0", 1 / 7), ("S1", 5 / 11), ("S2", 1 / 7), ("S3", 0.5)])
def test_equal_options_dribble_share(structure: str, share: float) -> None:
    # cinq directions de même valeur et six passes de même valeur : S0 et S2, une conduite contre six passes ; S1,
    # cinq tickets sur onze ; S3, une famille contre l'autre, sans prime au nombre
    case = banc.Case("ddddd" + "pppppp", (1.0,) * 11, 70.0)
    noise, fresh = _draws(11)
    chosen = banc.choices(case, structure, np.asarray([0.2]), noise, fresh)
    assert (chosen < 5).mean() == pytest.approx(share, abs=0.04)


def test_base_error_and_reading() -> None:
    assert banc.base_error(np.asarray([11.0, 47.5, 99.0, 5.0]), banc.CURRENT_POINTS).tolist() == pytest.approx(
        [1.1, 0.39, 0.08, 1.1])
    cases = [banc.Case("dp", (1.0, 0.95), 70.0, match=0, rank=0), banc.Case("dp", (1.0, 0.5), 30.0, match=0, rank=1)]
    bench = banc.Bench(cases)
    rows = bench.by_band("S1", banc.CURRENT_POINTS)
    assert rows["65-75"]["taux"] == 1.0  # 0,95 est à moins de 10 % : toujours un meilleur choix
    assert rows["0-40"]["conduites réelles"] == 1.0 and 0.0 < rows["0-40"]["taux"] < 1.0


def test_calibration_reduces_the_gap() -> None:
    rng = np.random.default_rng(3)
    cases = []
    for rank in range(150):
        values = tuple(float(x) for x in np.sort(rng.uniform(0.3, 1.0, 6))[::-1] / 1.0)
        values = tuple(v / values[0] for v in values)
        cases.append(banc.Case("ddpppp", values, float(rng.uniform(20.0, 95.0)), match=1, rank=rank))
    bench = banc.Bench(cases, structures=("S2",))
    before = bench.loss("S2", banc.CURRENT_POINTS)
    points = bench.calibrate("S2")
    assert bench.loss("S2", points) < before
    errors = [e for _, e in points]
    assert errors == sorted(errors, reverse=True)  # repères décroissants


def test_export_of_situations() -> None:
    result = play(0, 4.0, probe=True, export=True)
    situation = result["décisions"][0]["situation"]
    assert set(situation) == {"types", "valeurs", "échelle", "multiplicateur"}
    assert len(situation["types"]) == len(situation["valeurs"]) >= 2
    assert max(situation["valeurs"]) == pytest.approx(1.0, abs=1e-4) and situation["multiplicateur"] >= 1.0
