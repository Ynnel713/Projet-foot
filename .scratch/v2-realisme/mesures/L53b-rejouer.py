"""Rejoue, avec le code du dépôt courant (cwd), les paires signalées sur les instants figés par L53b-figer.py."""
import os, pickle, sys
sys.path.insert(0, os.getcwd())
import v2engine
from tests.test_attribut_99_contre_11 import cumulated
print("moteur :", os.path.dirname(v2engine.__file__))
blobs = pickle.load(open(sys.argv[1], "rb"))
CASES = [(110, "Takumi Minamino", "Acceleration", "Positioning"), (110, "Mathys Detourbet", "Acceleration", "Teamwork"),
         (110, "Mathys Detourbet", "Pace", "Teamwork"), (479, "Fredrik Oppegård", "Anticipation", "Positioning")]
for index, name, a, b in CASES:
    e = cumulated(blobs[index], name, a, b, "target")
    both = e[(True, False)] != e[(False, False)] and e[(False, True)] != e[(False, False)]
    print(index, name, a, "+", b, "paire confirmée" if both else "non confirmée", {k: (round(v.x, 3), round(v.y, 3)) for k, v in e.items()})
