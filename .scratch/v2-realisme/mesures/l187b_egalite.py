r"""`L187b` : la gêne du code (copie du moteur, dossier courant) redonne-t-elle celle de la sonde du `L187a` (« référence 55 ») ?
Situations tirées au sort : un joueur, quatre adversaires à 0 à 9 m ; loin des lignes, puis à 3 m au plus d'une ligne.
  cd C:\simulafoot-series\L187b (ou une copie où `L187b-code-retire.patch` est appliqué) ; ...python.exe ...\l187b_egalite.py"""
import math
import os
import random
import sys

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src"), os.path.dirname(os.path.abspath(__file__))]
from v2engine import possession  # noqa: E402  (avant la sonde, qui met son propre dossier en tête)
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2  # noqa: E402
from v2engine.movement import PlayerState  # noqa: E402

import l187a_gene as probe  # noqa: E402


def body(name: str, team: str, place: Vec2, rng: random.Random, notes: dict) -> PlayerState:
    speed, angle = rng.uniform(0.0, 8.0), rng.uniform(-math.pi, math.pi)
    return PlayerState(name, team, "MC", place, Vec2(speed * math.cos(angle), speed * math.sin(angle)),
                       notes.get("Pace", 55), notes.get("Acceleration", 55), 60, place, attributes=notes)


def main() -> None:
    assert os.path.abspath(possession.__file__).startswith(os.getcwd()) and hasattr(possession, "_PRESSURE_BODY"), "copie modifiée attendue"
    rng = random.Random(187)
    for label, near in (("loin des lignes (15 m et plus)", False), ("à 3 m au plus d'une ligne", True)):
        gaps = []
        for _ in range(4000):
            x, y = rng.uniform(15.0, PITCH_LENGTH_M - 15.0), rng.uniform(0.0, 3.0) if near else rng.uniform(15.0, PITCH_WIDTH_M - 15.0)
            player = body("j", "home", Vec2(x, y), rng, {})
            others = []
            for k in range(4):
                d, a = rng.uniform(0.0, 9.0), rng.uniform(-math.pi, math.pi)
                place = Vec2(x + d * math.cos(a), max(0.0, y + d * math.sin(a)))
                others.append(body(f"a{k}", "away", place, rng, {n: rng.randint(30, 95) for n in ("Pace", "Acceleration", "Agility")}))
            gaps.append(abs(possession.pressure(player, others) - probe.equivalents(player, others, probe.LAWS[:1])[0]))
        gaps.sort()
        print(f"{label} : 4 000 situations, écart de gêne maximal {gaps[-1]:.4f}, 99e centile {gaps[3960]:.4f}, "
              f"plus de 0,005 : {sum(g > 0.005 for g in gaps)}".replace("0.", "0,"))


if __name__ == "__main__":
    main()
