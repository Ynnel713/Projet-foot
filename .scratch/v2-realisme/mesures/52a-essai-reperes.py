"""Essai hors dépôt (ticket 52a) : repères candidats pour S2, à pente stricte, sur calage et contrôle."""
import sys
from scripts import banc_tirage_choix as b

path = sys.argv[1]
train = b.Bench(b.load(path, 0, 19), structures=("S2",))
test = b.Bench(b.load(path, 20, 39), structures=("S2",))
CANDIDATES = {
    "calés": ((11.0, 3.0), (40.0, 0.658), (55.0, 0.329), (75.0, 0.107), (99.0, 0.107)),

    "D": ((11.0, 3.0), (40.0, 0.66), (55.0, 0.33), (75.0, 0.11), (99.0, 0.06)),
    "E": ((11.0, 3.0), (40.0, 0.66), (55.0, 0.32), (75.0, 0.11), (99.0, 0.06)),
}
for name, pts in CANDIDATES.items():
    for label, bench in (("calage", train), ("contrôle", test)):
        rows = bench.by_band("S2", pts)
        print(name, label, "loss", round(bench.loss("S2", pts), 5), "|", b._row(rows))
