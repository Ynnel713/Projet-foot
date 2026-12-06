r"""Lot L37 (ticket 03d, hors moteur) : chance de but estimée (`physical_shot_chance`, même loi que la résolution) d'un
tireur moyen seul face à un gardien de Reflexes 75 selon son Agility, sur une grille de positions (6 à 30 m, axe et
côtés). Utilisation : `$env:PYTHONHASHSEED=0; .venv\Scripts\python.exe .scratch\v2-attributs-restants\mesures\L37-grille-agility.py`."""
import sys
sys.path.insert(0, ".")
from tests.scenes import player
from v2engine.geometry import PITCH_LENGTH_M, Vec2
from v2engine.match import GOAL_CENTER_Y
from v2engine.shooting import physical_shot_chance

GOAL = Vec2(PITCH_LENGTH_M, GOAL_CENTER_Y)
for label, distances in (("surface (6-16 m)", (6, 8, 10, 12, 14, 16)), ("hors surface (18-30 m)", (18, 21, 24, 27, 30))):
    row = []
    for agility in (25, 45, 65, 85):
        keeper = player("G", "away", PITCH_LENGTH_M - 1.0, GOAL_CENTER_Y, "GK", Reflexes=75, One_on_Ones=75, Agility=agility)
        chances = []
        for d in distances:
            for lateral in (-8.0, -4.0, 0.0, 4.0, 8.0):
                shooter = player("B", "home", PITCH_LENGTH_M - d, GOAL_CENTER_Y + lateral, "BU")
                chances.append(physical_shot_chance(shooter, GOAL, keeper, [keeper]))
        row.append(f"Agility {agility} : {sum(chances) / len(chances):.4f}")
    print(label, " | ".join(row))
