r"""Sonde du L140c (hors dépôt du moteur) : joue un script de mesure existant avec la rustine R10 (`RETURN_BEHIND_M`,
ticket 10m3) neutralisée en mémoire : `Bloc.returns_behind` rend toujours False. Après une perte dans son camp, le
joueur devant le ballon reprend le repli habituel vers sa place dans le bloc (`v2-collectif/10`), sans la ramener à
3 m derrière le ballon. Aucun fichier de `v2engine/` n'est modifié.

Le patch est posé au chargement de ce module : sous Windows, les processus de calcul réimportent le module principal
(`__mp_main__`) et le reçoivent aussi.

Usage (PC, depuis C:\simulafoot) :
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L140c-sans-r10.py transitions 100 --processus 19 --json f.json
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L140c-sans-r10.py banc 100 --processus 19 --json f.json"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from v2engine import bloc  # noqa: E402

bloc.Bloc.returns_behind = lambda self, player: False

if __name__ == "__main__":
    kind, rest = sys.argv[1], sys.argv[2:]
    if kind == "transitions":
        from scripts import sonde_transitions as module
    elif kind == "banc":
        from scripts import bench_series as module
    else:
        raise SystemExit("transitions ou banc")
    module.main(rest)
