"""Cas à la main de `l100c_sonde.py` : loi essayée, côté nettement moins bon ou tir ignoré, enchaînement des décisions ; chaque lecture atteignable."""
import io
import math
import os
import sys
from contextlib import redirect_stdout

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src"), os.path.dirname(os.path.abspath(__file__))]
import l100c_sonde as s  # noqa: E402
from v2engine.geometry import Vec2  # noqa: E402
from v2engine.movement import PlayerState  # noqa: E402

GOAL = Vec2(105.0, 34.0)


def player(name, team, poste, at, **notes):
    names = ("Finishing", "Long Shots", "Composure", "Decisions", "Reflexes", "One on Ones", "Agility", "Anticipation", "Eccentricity")
    return PlayerState(name, team, poste, at, Vec2(0.0, 0.0), 70, 70, 70, at, attributes={**dict.fromkeys(names, 70), **notes})


def scene(off, decisions=70, distance=14.0, down=0.0):
    shooter = player("A", "home", "BU", Vec2(105.0 - distance, 34.0), Decisions=decisions)
    keeper = s.replace(player("G", "away", "GK", Vec2(105.0 - distance / 4.0, 34.0 + off)), down_s=down)
    pair = s.sides(shooter, GOAL, keeper, [keeper], [])
    assert math.isclose(s.mixed(pair, 0.5)[0], s.shooting.occasion_quality(shooter, GOAL, keeper, [keeper]), abs_tol=1e-12)
    return pair[0][0], pair[1][0], s.side_share(shooter, pair[0][0], pair[1][0])


print("gardien décalé (m), Decisions : chance côté 0, côté 1, part visée du côté 0")
for off, note in ((0.0, 70), (0.5, 70), (1.0, 11), (1.0, 60), (1.0, 70), (1.0, 85), (2.0, 70), (-1.0, 70)):
    print(f"  {off:+.1f} m, {note} : " + ", ".join(f"{x:.3f}" for x in scene(off, note)))
assert abs(scene(0.0)[2] - 0.5) < 1e-9 and scene(1.0, 11)[2] < scene(1.0, 60)[2] < scene(1.0, 85)[2]
assert abs(scene(1.0)[2] + scene(-1.0)[2] - 1.0) < 1e-9 and scene(1.0, down=0.8)[0] >= scene(1.0)[0]


def shot(rank, side, v0, v1, face=True):
    return {"possession": rank, "face": face, "tête": False, "côté": side, "parti": side, "au sol": False, "v": [v0, v1], "p": 0.9 if v0 > v1 else 0.1, "decisions": [0.3, 0.31], "tir": [0.2, 0.25, 0.3, 0.31]}


def choice(rank, gain, kind="dribble", face=True, shadow=(0.5, 0.6)):
    return {"possession": rank, "face": face, "tir": kind == "shot", "geste": kind, "ombre": list(shadow), "chance": [0.2, 0.3], "gain": gain, "écart lu": 0.0, "finition": [0.4, 0.45, 0.5, 0.51] * 2}


row = {"tirs lus": [shot(1, 1, 0.5, 0.2), shot(2, 0, 0.5, 0.2), shot(3, 1, 0.3, 0.2)],
       "décisions": [choice(1, 0.3), choice(4, 0.2), choice(4, 0.4), choice(5, 0.1), choice(6, 0.4, face=False), choice(2, 0.4), choice(7, 0.4), choice(7, 0.4, "shot")]}
assert s.ignored(row) == ({1}, {4}), "1 : mauvais côté ; 4 : une seule fois ; 2 : il finit par tirer ; 3, 5 : écart trop faible ; 6 : pas seul ; 7 : conduite, puis tir choisi et perdu en se tournant"
two = {"décisions": [choice(1, 0.0), choice(1, 0.0)]}
assert math.isclose(s.chained(two, 0, lambda c: 1.0), 1.0) and math.isclose(s.chained(two, 1, lambda c: 0.3), 0.3 * (0.6 + 0.4 / 0.5 * 0.6))


def alone(kind: str) -> dict:
    """(b) sur le vrai `choose_action` : seul à 11 m, gardien décalé de 2 m, Decisions 11 ; première décision du genre voulu."""
    shooter = player("A", "home", "BU", Vec2(94.0, 34.0), Decisions=11, Dribbling=70, Vision=70, Pace=70)
    keeper = player("G", "away", "GK", Vec2(102.0, 36.0))
    for seed in range(200):
        s.random.seed(seed)
        probe = s.Probe(seed)
        action = probe.choose(s.match.choose_action)(shooter, [shooter, keeper], GOAL, keeper, None, None, {}, False, None, False)
        if (action.kind == "shot") == (kind == "tir"):
            return {"tirs lus": [], "décisions": probe.choices}
    raise AssertionError(kind)


other, fired = alone("autre"), alone("tir")
print("(b) par le vrai choix du moteur :", {k: other["décisions"][0][k] for k in ("geste", "gain", "ombre")})
assert len(s.ignored(other)[1]) == 1 and not s.ignored(fired)[1]
for wanted, count in (("POSITIF", 1), ("NÉGATIF", 0), ("AMBIGU", None)):
    rows = [{"tirs": 1, "buts": 1, "écart de calcul": 0.0, "tirs lus": [shot(1, int(i % 3 == 0) if count is None else count, 0.5, 0.2)],
             "décisions": [choice(1, 0.0, "shot" if i % 2 else "dribble")]} for i in range(30)]
    with redirect_stdout(io.StringIO()) as out:
        s.read(rows)
    assert wanted in out.getvalue(), wanted
print("lectures POSITIF, NÉGATIF et AMBIGU atteintes ; possessions et enchaînement : bons")
