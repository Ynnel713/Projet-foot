"""Scène rare de la paire Anticipation + Pace (DEC-255) : sur quelles graines de scène, de 0 à 39, chacun des deux attributs,
seul à 99, change-t-il la cible de « se replacer » ? Aucune série. Depuis la racine : PYTHONHASHSEED=0, `python <ce fichier>`."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]
import tests.test_attribut_99_contre_11 as T  # noqa: E402

pair = frozenset({"Anticipation", "Pace"})
seen = []
for seed in range(40):
    frozen = (T._depth_cover_in_a_slow_line(seed),)
    found, _ = T.confirmed(T.double_counts(T.effects(sorted(pair), frozen)), frozen)
    if any(case[2:] == ("se replacer", "target") for case in found.get(pair, [])):
        seen.append(seed)
print(f"cumul confirmé sur {len(seen)} graines de scène sur 40 : {seen}")
