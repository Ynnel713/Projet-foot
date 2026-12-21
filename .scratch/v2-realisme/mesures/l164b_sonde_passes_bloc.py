r"""Sonde du `L99` pour le `L164b` (correction d'instrument écrite au contrat avant la série) : même sonde
(`l99_sonde_passes_bloc.py`), seule l'éligibilité à la lecture (`_eligible`, DEC-204) suit la condition du moteur après
le `L164b` (DEC-210) : `anticipation.reading_point` (temps d'arrivée commun contre ballon freiné). Champ changé :
`elig` ; `marge` garde l'ancienne formule (calculée dans la sonde de base, non lue ici) ;
D-21 (comptage g2, issue), lecteurs réels (`readers`, enveloppe de `match.pass_readers`) et le reste inchangés.

Rapporte en plus (DEC-210), par match : appels d'éligibilité dans le couloir, et ceux où le ballon s'arrête avant le point
(`freinage.travel_time_s` = `None` : le point de course est alors au-delà du point d'arrêt, les deux comptes n'en font qu'un).

Usage (PC, à la racine) :
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l164b_sonde_passes_bloc.py 100 --processus 18 \
      --json .scratch\v2-realisme\mesures\L164b-l99-sonde-100.json"""

from __future__ import annotations

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import l99_sonde_passes_bloc as base  # noqa: E402  (importe scripts.processus en premier)

from v2engine import freinage  # noqa: E402
from v2engine.anticipation import READING_LANE_M, reading_point  # noqa: E402
from v2engine.condition import effective_rating  # noqa: E402
from v2engine.geometry import Vec2  # noqa: E402
from v2engine.movement import max_speed_mps  # noqa: E402

COUNTS = {"couloir": 0, "arret_avant": 0}


def _eligible(start: Vec2, speed: float, aim: Vec2, opponent) -> tuple[bool, float, float, float]:
    """Condition de `anticipation.reading_point` (L164b, DEC-210) : (éligible, distance au point de la ligne, avancée
    bornée, vitesse de pointe effective)."""
    vmax = max_speed_mps(effective_rating(opponent, "Pace"))
    path = aim - start
    length = path.length()
    if length < 1e-9 or speed < 1e-9:
        return False, math.inf, 0.0, vmax
    direction = path * (1.0 / length)
    rel = opponent.position - start
    along = min(length, max(0.0, rel.x * direction.x + rel.y * direction.y))
    point = start + direction * along
    dist = opponent.position.distance_to(point)
    if dist > READING_LANE_M:
        return False, dist, along, vmax
    COUNTS["couloir"] += 1
    if freinage.travel_time_s(along, speed) is None:
        COUNTS["arret_avant"] += 1
    ok = reading_point(start, direction * speed, aim, opponent) is not None
    return ok, dist, along, vmax


base._eligible = _eligible
_play = base.play


def play(i: int) -> dict:
    COUNTS.update(couloir=0, arret_avant=0)
    out = _play(i)
    out["l164b"] = dict(COUNTS)
    return out


base.play = play

if __name__ == "__main__":
    base.main()
