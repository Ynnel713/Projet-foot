r"""`L164c2`, information : banc de la série « après » où le seul instrument des grosses occasions (`occasion.py`, lecture
seule) garde l'ancienne loi du temps d'arrivée. Le jeu est le même : tout indicateur hors des grosses occasions et du
danger doit être identique à la série « après » (contrôle du déterminisme sur les mêmes graines).

  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l164c2_banc_ancienne.py 100 --processus 18 --json F.json"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
sys.path.insert(1, os.path.abspath(os.path.join(HERE, "..", "..", "..", "src")))

import scripts.processus  # noqa: E402,F401  (en premier : un seul fil de calcul numérique, L159)

from scripts import bench_series  # noqa: E402
from v2engine import occasion  # noqa: E402
from v2engine.movement import accel_tau_s, reachable_speed_mps, time_to_cover_s  # noqa: E402


def former_s(state, point) -> float:
    """`movement.time_to_reach_s` avant le `L164c2`, sans délai."""
    to_point = point - state.position
    length = to_point.length()
    if length < 1e-9:
        return 0.0
    v0 = max(0.0, (state.velocity.x * to_point.x + state.velocity.y * to_point.y) / length)
    return time_to_cover_s(v0, reachable_speed_mps(state), accel_tau_s(state.acceleration), length)


# au niveau du module : chaque processus du banc réimporte ce fichier et reçoit la même substitution
occasion.time_to_reach_s = former_s
occasion.reaches_by = lambda state, point, t_s: former_s(state, point) <= t_s

if __name__ == "__main__":
    bench_series.main()
