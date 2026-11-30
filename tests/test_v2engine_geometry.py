"""`Vec2` et `clamp_to_pitch` (ticket acceleration-v2/01a) : la classe à `__slots__` qui remplace la dataclass gelée
garde son contrat (immuable, même `repr`, même égalité et hachage, copie et pickle), et le recadrage écrit en
comparaisons rend exactement ce que rendait `min(max(v, 0.0), borne)`."""

import copy
import math
import pickle
from dataclasses import FrozenInstanceError

import pytest

from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2, clamp_to_pitch


def test_vec2_is_immutable() -> None:
    v = Vec2(1.0, 2.0)
    with pytest.raises(FrozenInstanceError):
        v.x = 3.0
    with pytest.raises(FrozenInstanceError):
        del v.y
    with pytest.raises(AttributeError):
        v.z = 0.0  # pas d'attribut libre (`__slots__`)
    assert (v.x, v.y) == (1.0, 2.0)


def test_vec2_repr_is_the_dataclass_one() -> None:
    assert repr(Vec2(1.5, -0.0)) == "Vec2(x=1.5, y=-0.0)"  # forme lue par les empreintes des matchs
    assert repr(Vec2(x=3, y=4)) == "Vec2(x=3, y=4)"


def test_vec2_equality_and_hash() -> None:
    assert Vec2(1.0, 2.0) == Vec2(1.0, 2.0)
    assert Vec2(1.0, 2.0) != Vec2(2.0, 1.0)
    assert Vec2(1.0, 2.0) != (1.0, 2.0)  # comme la dataclass : une autre classe n'est jamais égale
    assert hash(Vec2(1.0, 2.0)) == hash((1.0, 2.0)) == hash(Vec2(1.0, 2.0))
    assert {Vec2(0.0, 0.0): "a"}[Vec2(0.0, 0.0)] == "a"


def test_vec2_copy_and_pickle() -> None:
    v = Vec2(1.25, -3.5)
    for clone in (copy.copy(v), copy.deepcopy(v), pickle.loads(pickle.dumps(v))):
        assert clone == v and type(clone) is Vec2


def test_vec2_pattern_matching() -> None:
    match Vec2(1.0, 2.0):
        case Vec2(x, y):
            assert (x, y) == (1.0, 2.0)


def test_vec2_arithmetic() -> None:
    a, b = Vec2(1.0, 2.0), Vec2(0.5, -1.0)
    assert a + b == Vec2(1.5, 1.0) and a - b == Vec2(0.5, 3.0)
    assert a * 2.0 == 2.0 * a == Vec2(2.0, 4.0)
    assert Vec2(3.0, 4.0).length() == 5.0 and a.distance_to(a) == 0.0
    assert Vec2(0.0, 0.0).normalized() == Vec2(0.0, 0.0)


_VALUES = [-1e9, -5, -1.0, -1e-300, -0.0, 0, 0.0, 1e-300, 3, 52.5, PITCH_WIDTH_M, PITCH_LENGTH_M,
           PITCH_LENGTH_M + 1e-12, 200, math.inf, -math.inf, math.nan]


def _same(a: float, b: float) -> bool:
    """Même valeur au bit près (zéro signé, NaN, type)."""
    if isinstance(a, float) and math.isnan(a):
        return isinstance(b, float) and math.isnan(b)
    return type(a) is type(b) and a == b and math.copysign(1.0, a) == math.copysign(1.0, b)


def test_clamp_to_pitch_matches_min_max() -> None:
    for x in _VALUES:
        for y in _VALUES:
            clamped = clamp_to_pitch(Vec2(x, y))
            assert _same(clamped.x, min(max(x, 0.0), PITCH_LENGTH_M)), (x, y)
            assert _same(clamped.y, min(max(y, 0.0), PITCH_WIDTH_M)), (x, y)


def test_clamp_to_pitch_keeps_a_point_inside() -> None:
    inside = Vec2(10.0, 20.0)
    assert clamp_to_pitch(inside) is inside
    assert clamp_to_pitch(Vec2(-1.0, 20.0)) == Vec2(0.0, 20.0)
