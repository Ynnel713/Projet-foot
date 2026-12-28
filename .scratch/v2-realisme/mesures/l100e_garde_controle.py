"""Contrôle de `l100e_garde_m1.py` et `l100e_garde_m2.py` : chaque issue rendue par un cas fabriqué, repère de StatsBomb, comptes. Assertions seules."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import l100e_garde_m1 as m1  # noqa: E402
import l100e_garde_m2 as m2  # noqa: E402

good = (0.0, -0.05, 0.05)
assert m1.judge(good, good) == "TENU" and m1.judge((.12, .101, .14), good) == "MANQUÉ" and m1.judge((.09, .06, .12), good) == "AMBIGU"
assert m1.judge(good, (-.05, -.08, -.01)) == "MANQUÉ" and m1.judge(good, (-.08, -.12, .01)) == "AMBIGU"
assert (m1.whole("TENU", "AMBIGU"), m1.whole("MANQUÉ", "AMBIGU"), m1.whole("TENU", "TENU")) == ("AMBIGU", "MANQUÉ", "TENU")
print("M1 : les trois issues de chaque écart")
rows = {arm: m1.one((3, 1.0, arm)) for arm in m1.ARMS}
assert rows["a"]["tir"] and rows["a"]["instant"] == rows["b"]["instant"] == 0.0 and rows["b"]["plongeon"] is not None
held = [m1.one((k, 1.0, "b"))["plongeon"] is not None for k in range(20)]
assert sum(held) >= 19
print("M1 : conduite tenue jusqu'au plongeon,", sum(held), "sur 20")

assert m2.goal_m([0, 40], True) == 0.0 == m2.goal_m([120, 40], False) and abs(m2.goal_m([10, 40], True) - 8.75) < 1e-9
assert abs(m2.goal_m([10, 20], True) - m2.goal_m([110, 60], False)) < 1e-9
print("M2 : repère")
c = {"possession": 1, "s": 10.0, "joueur": "A", "but_m": 8.0, "face": False, "contact joué": 0.4}
row = {"décisions": [c, {**c, "but_m": 11.0, "possession": 2}, {**c, "possession": 3, "face": True, "s": 50.0}], "plongeons": [[11.0, "raté", "G", "A"]]}
assert m2.converted(row) == (1, 2) and len(m2.only(row)["décisions"]) == 2 and len(m2.only(row, True)["décisions"]) == 1
frame = lambda x, y: {"location": [x, y], "teammate": False, "position": {"name": "Goalkeeper"}}  # noqa: E731
assert m2.could_meet({"location": [110.0, 40.0], "shot": {"freeze_frame": [frame(119.0, 40.0)]}})
assert not m2.could_meet({"location": [110.0, 40.0], "shot": {"freeze_frame": [frame(60.0, 5.0)]}})
print("M2 : filtres de distance, de contact possible et de conversion")
