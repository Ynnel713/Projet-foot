"""Séries longues du banc V2 (ticket v2-realisme/01e) : agrégation exacte, intervalles de confiance, comparaison
appariée, résultats indépendants du nombre de processus."""

from __future__ import annotations

import math

import pytest

from scripts import bench_series as bs
from scripts.measure_v2 import report, run


def test_summary_gives_mean_sample_deviation_and_a_95_percent_interval() -> None:
    s = bs.summary([1.0, 2.0, 3.0, 4.0])
    sd = math.sqrt(5.0 / 3.0)  # écart-type d'échantillon de 1, 2, 3, 4
    assert s["n"] == 4 and s["moyenne"] == 2.5 and math.isclose(s["écart-type"], sd)
    half = 1.96 * sd / 2.0
    assert math.isclose(s["ic95"][0], 2.5 - half) and math.isclose(s["ic95"][1], 2.5 + half)
    assert bs.summary([7.0])["ic95"] == (7.0, 7.0)


def test_paired_comparison_works_match_by_match_and_refuses_unpaired_series() -> None:
    before = {"matchs": [0, 1, 2], "par match": {"buts": [2.0, 4.0, 3.0], "tirs": [10.0, None, 12.0]}}
    after = {"matchs": [0, 1, 2], "par match": {"buts": [3.0, 5.0, 4.0], "tirs": [11.0, 9.0, 14.0]}}
    diff = bs.compare(before, after)
    assert diff["buts"]["moyenne"] == 1.0 and diff["buts"]["ic95"] == (1.0, 1.0)  # +1 à chaque match
    assert diff["tirs"]["n"] == 2 and diff["tirs"]["moyenne"] == 1.5  # le match sans valeur est écarté
    with pytest.raises(ValueError):
        bs.compare(before, {**after, "matchs": [3, 4, 5]})


def test_machine_time_is_estimated_before_launch(monkeypatch) -> None:
    monkeypatch.setattr(bs.os, "cpu_count", lambda: 8)
    assert bs.estimate_seconds(10, 1) == 10 * bs.SECONDS_PER_MATCH
    assert bs.estimate_seconds(10, 1, duration=14.4) == 5 * bs.SECONDS_PER_MATCH
    # 7 processus sur 8 fils (4 cœurs) : 2,6 fois plus vite, comme l'essai de 100 matchs du ticket (48,5 min)
    assert math.isclose(bs.estimate_seconds(100, 7) / 60.0, 100 * bs.SECONDS_PER_MATCH / 2.6 / 60.0)
    assert bs.estimate_seconds(100, 7) == bs.estimate_seconds(100, 32)  # pas plus de processus utiles que de cœurs
    assert bs.speedup(2) == 1.3


def test_results_do_not_depend_on_the_number_of_processes() -> None:
    one = bs.run_series(4, processes=1, duration=1.0)
    four = bs.run_series(4, processes=4, duration=1.0)
    assert one["matchs"] == four["matchs"] == [0, 1, 2, 3]
    assert one["agrégé"] == four["agrégé"] and one["par match"] == four["par match"]
    assert one["paramètres"] == {"durée (min)": 1.0, "profil": None, "pas (s)": bs.TICK_S, "plans": True}
    # même mesure que `measure_v2` sur les mêmes matchs (aux arrondis près : sommes regroupées par match)
    sequential = report(run(4, duration_minutes=1.0))
    for key in ("passes par minute", "tirs tracés par équipe", "temps de jeu effectif (part)", "buts par match"):
        assert one["agrégé"][key] == pytest.approx(sequential[key], rel=1e-9)
    assert all(len(v) == 4 for v in one["par match"].values())
    assert any(k.startswith("km par joueur de champ, par poste : ") for k in one["par match"])  # km par poste
    # ticket v2-realisme/19d : rendement par tranche fusionné comme dans un seul `run`
    merged, single = one["agrégé"]["rendement par tranche de 15 min"], sequential["rendement par tranche de 15 min"]
    assert merged.keys() == single.keys() and merged
    assert all(merged[k] == pytest.approx(single[k], abs=1e-3) for k in merged)
    by_player = "rendement par joueur (tranches de 15 min)"
    assert one["agrégé"][by_player]["synthèse"] == pytest.approx(sequential[by_player]["synthèse"], rel=1e-9)


def test_every_indicator_of_any_match_gets_per_match_values() -> None:
    results = [{"indicateurs": {"buts par match": 2.0, "km par joueur de champ, par poste : MOC": 11.0}},
               {"indicateurs": {"buts par match": 4.0, "tirs, origine : centre (part)": 0.5}},
               {"indicateurs": {"buts par match": 3.0, "tirs, origine : centre (part)": 0.25}}]
    per_match = bs._per_match(results)
    # part tirée d'un compteur, absente du premier match : elle y vaut 0 ; un poste absent d'une formation est écarté
    assert per_match["tirs, origine : centre (part)"] == [0.0, 0.5, 0.25]
    assert per_match["km par joueur de champ, par poste : MOC"] == [11.0, None, None]
    ci = bs.confidence({"par match": per_match})
    assert ci["tirs, origine : centre (part)"]["n"] == 3 and ci["km par joueur de champ, par poste : MOC"]["n"] == 1


def _series(values: dict[str, list]) -> dict:
    return {"matchs": list(range(len(next(iter(values.values()))))), "par match": values}


def test_screen_does_not_test_small_samples_and_counts_exact_duplicates_once() -> None:
    before = _series({"a": [1.0] * 20, "b": [1.0] * 20, "rare": [1.0] + [None] * 19})
    after = _series({"a": [2.0] * 20, "b": [2.0] * 20, "rare": [5.0] + [None] * 19})
    status = bs.screen(bs.compare(before, after), before, after)
    assert status["rare"]["statut"] == bs.NON_TESTE  # n = 1, écart-type nul : plus « significatif »
    assert status["a"]["statut"] == bs.SIGNIFICATIF  # + 1 à chaque match
    assert status["b"] == {"statut": bs.DOUBLON, "doublon de": "a", "p": None}


def test_screen_keeps_only_differences_that_survive_the_false_discovery_control() -> None:
    noise = [((i * 37) % 11 - 5) / 5.0 for i in range(100)]  # écarts centrés, déterministes
    before = {f"bruit {k:02d}": [0.0] * 100 for k in range(40)}
    after = {f"bruit {k:02d}": [noise[(i + 3 * k) % 100] + (0.14 if k == 0 else 0.0) for i in range(100)]
             for k in range(40)}
    before["effet"], after["effet"] = [0.0] * 100, [1.0 + v for v in noise]
    status = bs.screen(bs.compare(_series(before), _series(after)), _series(before), _series(after))
    assert status["effet"]["statut"] == bs.SIGNIFICATIF
    assert status["bruit 00"]["statut"] == bs.BRUT  # hors de 0 à 95 %, mais pas après Benjamini-Hochberg sur 41 tests
    assert all(status[f"bruit {k:02d}"]["statut"] == bs.NON_SIGNIFICATIF for k in range(1, 40))


def test_p_value_matches_the_95_percent_interval() -> None:
    s = bs.summary([1.96 / 10.0 * v for v in [1.0, -1.0] * 50])  # moyenne nulle
    assert bs.p_value(s) == 1.0
    edge = {"n": 100, "moyenne": 1.96, "écart-type": 10.0}  # z = 1,96 : p = 5 %
    assert math.isclose(bs.p_value(edge), 0.05, rel_tol=1e-3)
    assert bs.p_value({"n": 50, "moyenne": 0.3, "écart-type": 0.0}) == 0.0

def test_declared_criteria_are_tested_alone_outside_the_false_discovery_control() -> None:
    noise = [((i * 37) % 11 - 5) / 5.0 for i in range(100)]
    before = {f"bruit {k:02d}": [0.0] * 100 for k in range(40)}
    after = {f"bruit {k:02d}": [noise[(i + 3 * k) % 100] for i in range(100)] for k in range(40)}
    before["charge : AD"], after["charge : AD"] = [0.0] * 100, [0.14 + v for v in noise]  # comme « bruit 00 » ci-dessus
    b, a = _series(before), _series(after)
    diffs = bs.compare(b, a)
    assert bs.screen(diffs, b, a)["charge : AD"]["statut"] == bs.BRUT  # noyé parmi 41 tests
    declared = bs.screen(diffs, b, a, declared=["charge"])
    assert declared["charge : AD"] == {"statut": bs.SIGNIFICATIF, "p": declared["charge : AD"]["p"], "déclaré": True}
    assert all(declared[f"bruit {k:02d}"]["statut"] == bs.NON_SIGNIFICATIF for k in range(40))