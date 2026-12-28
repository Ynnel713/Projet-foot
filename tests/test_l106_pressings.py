"""Fenêtres de pressing de la porte 3 (lot v2-realisme/L106, D-82) : ouverture, récupération, arrêt de jeu, règle de lecture."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace

import pytest

from v2engine.geometry import Vec2

SPEC = importlib.util.spec_from_file_location("l106_pressings", Path(__file__).parents[1] / ".scratch/v2-realisme/mesures/l106_pressings.py")
pr = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(pr)

HOLDER, WINNER = ("att", "home", 0.5, True), ("dc", "away", 0.5, True)


def _window(*steps, stop=None, **kw):
    windows = pr.Windows(**kw)
    windows.step(0.0, HOLDER, [(1.0, "dc", True)])
    if stop is not None:
        windows.stop(stop)
    for t, holder in steps:
        windows.step(t, holder, [])
    windows.end(20.0)
    return [(r["gagne"], r["fin"]) for r in windows.rows]


def test_window_opens_under_three_metres_only():
    for d, cell in ((3.0, None), (2.9, "milieu|1,5 à 3 m"), (1.5, "milieu|1,5 à 3 m"), (1.4, "milieu|moins de 1,5 m")):
        windows = pr.Windows()
        windows.step(0.0, HOLDER, [(d, "dc", True)])
        assert (windows.open and windows.open["case"]) == cell


def test_ball_won_within_five_seconds_passes_allowed():
    assert _window((2.0, ("mate", "home", 0.6, True)), (5.0, WINNER)) == [(True, "récupération")]
    assert _window((5.1, WINNER)) == [(False, "récupération")] and _window((5.1, HOLDER)) == [(False, "5 s")]
    assert _window((2.0, None)) == [(False, "fin")]


def test_stoppage_before_the_ball_is_won_is_a_failure():
    assert _window((2.0, WINNER), stop=1.0) == [(False, "arrêt")]
    assert _window((2.0, WINNER), stop=1.0, stops=False) == [(True, "récupération")]  # définition d'origine, sans arrêt de jeu


def test_engine_probe_ignores_the_taker_and_the_keeper():
    def men(poste="DC"):
        return [SimpleNamespace(name="att", team="home", poste="BU", position=Vec2(50.0, 34.0)),
                SimpleNamespace(name="dc", team="away", poste=poste, position=Vec2(52.0, 34.0))]

    def opened(players, taker=None, restart=None):
        probe = pr.Probe()
        probe(0.0, players, SimpleNamespace(holder="att", restart=restart, set_piece=taker and SimpleNamespace(taker=taker)), None)
        return probe.new.open is not None, probe.old.open is not None
    assert opened(men()) == (True, True)
    assert opened(men(), taker="att") == (False, True) and opened(men(), restart="corner") == (False, True)
    assert opened(men("GK")) == (False, False)


@pytest.mark.parametrize("e, low, high, expected", [
    (-0.20, -0.33, -0.08, "INSTRUMENT REFUSÉ"), (-0.20, -0.28, -0.12, "VRAI DÉFAUT"), (0.0, -0.05, 0.05, "NON INFÉRIEUR"),
    (-0.04, -0.08, -0.01, "AMBIGU"), (-0.06, -0.13, 0.01, "AMBIGU")])
def test_reading_rule(e, low, high, expected):
    assert pr.verdict({"E": e, "bas": low, "haut": high}).startswith(expected)
