"""Attribution pas à pas de la ligne 2 de la porte 3 (lot v2-realisme/L106)."""
import importlib.util
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("l106_attribution", Path(__file__).parents[1] / ".scratch/v2-realisme/mesures/l106_attribution.py")
attribution = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(attribution)


def _engine(level):
    return {i: level + 0.1 * (i % 3) + 0.01 * ((i * 7 + int(level * 100)) % 5) for i in range(30)}


def test_the_engine_that_raised_the_line_is_named():
    out = attribution.chain({"a": _engine(2.0), "b": _engine(2.3), "c": _engine(2.32)})
    assert out.endswith("=> a -> b") and "30 matchs appariés" in out


def test_a_rise_in_three_equal_steps_is_shared():
    assert attribution.chain({"a": _engine(2.0), "b": _engine(2.1), "c": _engine(2.2), "d": _engine(2.3)}).endswith("=> réparti")


def test_half_of_the_rise_needs_an_interval_above_zero():
    assert attribution.named({"x": (0.05, -0.01, 0.11), "y": (0.03, 0.02, 0.04)}, 0.08) == []
