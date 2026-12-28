"""Lecture de la garde G2 de la porte 3 (lot v2-realisme/L106) : seuils appliqués à la borne basse."""
import importlib.util
from pathlib import Path

import pytest

SPEC = importlib.util.spec_from_file_location("l106_g2", Path(__file__).parents[1] / ".scratch/v2-realisme/mesures/l106_g2.py")
g2 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(g2)


def _text(k1, k3, other=None):
    return (f"  K1, B gardé par le gardien (%)      {other or k1[0]:6.2f} -> {k1[0]:6.2f} [{k1[1]:.2f} ; {k1[2]:.2f}] ; écart +0.00\n"
            f"  K3, B, parti, il garde le ballon (%) {k3[0]:6.2f} -> {k3[0]:6.2f} [{k3[1]:.2f} ; {k3[2]:.2f}] ; écart +0.00\n")


def test_lower_bound_decides():
    assert [v.rsplit(" ", 1)[1] for v in g2.verdicts(_text((58.6, 46.0, 70.0), (86.6, 78.0, 94.3)))] == ["TENU", "TENU"]
    assert [v.rsplit(" ", 1)[1] for v in g2.verdicts(_text((58.6, 17.0, 70.0), (86.6, 50.0, 94.3)))] == ["MANQUÉ", "MANQUÉ"]


def test_two_different_records_are_refused():
    with pytest.raises(AssertionError, match="deux relevés différents"):
        g2.verdicts(_text((58.6, 46.0, 70.0), (86.6, 78.0, 94.3), other=20.0))
