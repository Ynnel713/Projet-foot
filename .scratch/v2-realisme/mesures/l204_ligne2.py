"""Ligne 2 de la porte 3 sur les relevés archivés : `d26dc1aa`, moteur d'avant le `L204`, moteur corrigé ; graines 0 à 99, puis 100 à 199.
Base de la garde de la phase 4 (DEC-327). Sans argument."""
import statistics
from pathlib import Path

from l203_lire import line_two, load, show, step

HERE = Path(__file__).parent
for span in ("0-99", "100-199"):
    names = [f"L106-avant-{span}-trace.json", f"L106-cand-{span}-trace.json", f"L204-{span}-trace.json"]
    reference, before, after = (line_two(HERE / name) for name in names)
    level = statistics.fmean(reference.values())
    print(f"graines {span}, {len(after)} matchs ; moteurs {', '.join(load(HERE / n)['moteur'] for n in names)}")
    print(f"  d26dc1aa {level:.3f} ; avant {statistics.fmean(before.values()):.3f} ({show(step(reference, before, level))}) ; "
          f"corrigé {statistics.fmean(after.values()):.3f} ({show(step(reference, after, level))})")
