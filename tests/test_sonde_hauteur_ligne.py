"""Sonde des sauts de hauteur de ligne (ticket v2-realisme/L120) : attribution d'un saut à sa cause."""

from __future__ import annotations

from scripts.sonde_hauteur_ligne import cause


def _parts(base=35.0, press=0.0, cap=60.0, name="S", state="porteur adverse"):
    return base, press, cap, cap < base + press, name, state


def test_a_jump_is_given_to_the_ball_the_pressure_or_the_cap() -> None:
    assert cause(_parts(), _parts(base=35.8)) == "ballon"
    assert cause(_parts(press=5.0), _parts(press=4.0)) == "pression : porteur pressé ou libéré"
    assert cause(_parts(press=5.0), _parts(press=0.0, state="sans porteur adverse")) \
        == "pression : passe (porteur adverse perdu ou retrouvé)"
    assert cause(_parts(cap=34.0), _parts(cap=34.0, name="T")) == "plafond : autre attaquant"
    assert cause(_parts(cap=34.0), _parts(cap=32.0)) == "plafond : même attaquant déplacé"
    assert cause(_parts(cap=36.0), _parts(cap=34.0)) == "plafond : s'applique ou cesse"
