"""Essai A/B du ticket v2-realisme/L35c : Positioning des seuls gardiens forcé (domicile 25, extérieur 80 sur les matchs
pairs, l'inverse sur les impairs), puis série du banc (`scripts.bench_series`). Les joueurs de champ gardent leurs notes.

Lancement (racine du dépôt) :
  .venv\\Scripts\\python.exe .scratch\\v2-realisme\\mesures\\L35c-ab.py 100 --processus 19 --json .scratch\\v2-realisme\\mesures\\L35c-ab-100.json

Le forçage passe par une neutralisation du banc (enregistrée au chargement de ce fichier, donc aussi dans chaque
processus de la série) ; l'indice du match en fixe le sens.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from scripts import bench_series  # noqa: E402

LOW, HIGH = 25, 80
_state = {"match": 0}


def _forced_keepers():
    """Positioning des gardiens forcé dans tous les modules du moteur (comme `measure_v2._force_attribute`)."""
    patched = []
    low_team = "home" if _state["match"] % 2 == 0 else "away"
    for name, module in list(sys.modules.items()):
        if name.startswith("v2engine") and hasattr(module, "player_attribute"):
            real = module.player_attribute

            def forced(player, attr, _real=real):
                if attr == "Positioning" and getattr(player, "poste", None) == "GK" \
                        and getattr(player, "team", None) in ("home", "away"):
                    return LOW if player.team == low_team else HIGH
                return _real(player, attr)
            module.player_attribute = forced
            patched.append((module, real))
    return lambda: [setattr(m, "player_attribute", r) for m, r in patched]


bench_series.NEUTRALISATIONS["L35c-ab"] = _forced_keepers
_real_one_match = bench_series._one_match


def _one_match(args):
    _state["match"] = args[0]
    return _real_one_match(args)


bench_series._one_match = _one_match

if __name__ == "__main__":
    sys.argv += ["--neutraliser", "L35c-ab"]
    bench_series.main()
