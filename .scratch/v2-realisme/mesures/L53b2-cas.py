import os, pickle, sys
sys.path.insert(0, os.getcwd())
from tests import test_attribut_99_contre_11 as T
blobs = pickle.load(open(sys.argv[1], "rb"))
for index, name, a, b in [(110, "Takumi Minamino", "Acceleration", "Positioning"), (110, "Mathys Detourbet", "Acceleration", "Teamwork"),
                          (110, "Mathys Detourbet", "Pace", "Teamwork"), (479, "Fredrik Oppegård", "Anticipation", "Positioning")]:
    raw = T.cumulated(blobs[index], name, a, b, "target")
    probed = T.probed_cumulated(blobs[index], name, a, b, "target")
    fmt = lambda e: {k: (round(v.x, 3), round(v.y, 3)) for k, v in e.items()}
    print(index, name, a, "+", b, "brut :", T.classify(raw, False), "| sondé :", None if probed is None else T.classify(probed, True))
    print("   sondé", None if probed is None else fmt(probed))
