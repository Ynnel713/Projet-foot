r"""`L164c2`, contrôle M1 (DEC-286) : l'estimation crédite-t-elle Agility plus que la course ne la rend ? Joueurs en jeu dont
l'élan est contraire au point (plus de 1 m/s), graines 0 à 49 de la série du `L164c1` ; seule Agility passe à 11, puis à 99.
Gain estimé (`movement.time_to_reach_s`) contre gain réel (`l164c_instrument.reference_s`, qui rejoue `step`).
Tenu si la médiane de (gain estimé − gain réel) est d'au plus + 0,02 s.

  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l164c2_m1.py"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import l164c_instrument as ins  # noqa: E402  (importe `scripts.processus` en premier)

import copy  # noqa: E402
import gzip  # noqa: E402
import pickle  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

from l164c1_analyse import decide, kinematics, quantile  # noqa: E402
from v2engine.condition import effective_rating  # noqa: E402
from v2engine.movement import time_to_reach_s  # noqa: E402

LIMIT_S = 0.02
SAMPLE = 1  # toutes les décisions (premier passage, une sur trois : médiane − 0,031 s, 733 joueurs)


def with_agility(player, note: int):
    changed = copy.copy(player)
    changed.attributes = {**(player.attributes or {}), "Agility": note}
    return changed


def gains(d: dict):
    _, player, point = decide(d, time_to_reach_s)
    if player is None or kinematics(player, point)[0] <= 1.0:
        return None
    slow, fast = with_agility(player, 11), with_agility(player, 99)
    real = [ins.reference_s(p, point) for p in (slow, fast, player)]
    if None in real:
        return "non résolu"
    return (time_to_reach_s(slow, point) - time_to_reach_s(fast, point), real[0] - real[1],
            real[2] - time_to_reach_s(player, point), effective_rating(player, "Agility"))


def main() -> None:
    with gzip.open(os.path.join(HERE, "L164c1-serie-100.pkl.gz"), "rb") as f:
        jobs = [d for m in pickle.load(f) if m["match"] < 50 for d in m["décisions"]][::SAMPLE]
    with ProcessPoolExecutor(18) as pool:
        found = [r for r in pool.map(gains, jobs, chunksize=20) if r is not None]
    rows = [r for r in found if r != "non résolu"]
    print(f"{len(rows)} joueurs à élan contraire (graines 0 à 49), {len(found) - len(rows)} non résolus")
    for label, values in (("gain estimé, Agility 99 contre 11", [r[0] for r in rows]), ("gain réel", [r[1] for r in rows]),
                          ("estimé moins réel", [r[0] - r[1] for r in rows])):
        print(f"  {label:36s} médiane {quantile(values, 0.5):+.3f} s, p10 {quantile(values, 0.1):+.3f}, p90 {quantile(values, 0.9):+.3f}")
    low, high = (quantile([r[3] for r in rows], q) for q in (1 / 3, 2 / 3))
    for label, group in ((f"Agility <= {low:.0f}", [r for r in rows if r[3] <= low]), ("milieu", [r for r in rows if low < r[3] <= high]),
                         (f"Agility > {high:.0f}", [r for r in rows if r[3] > high])):
        print(f"  erreur signée (réel moins estimé), {label:14s} n {len(group):4d}  médiane {quantile([r[2] for r in group], 0.5):+.3f} s")
    middle = quantile([r[0] - r[1] for r in rows], 0.5)
    print("M1", "TENU" if middle <= LIMIT_S else "MANQUÉ", f"({middle:+.3f} s, limite + {LIMIT_S} s)")


if __name__ == "__main__":
    main()
