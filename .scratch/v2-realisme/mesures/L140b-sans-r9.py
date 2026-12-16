r"""Sonde du L140b (hors dépôt du moteur) : joue un script de mesure existant avec la rustine R9 (`pass_anchor`, L113)
neutralisée en mémoire : `DefensiveRoles.pass_anchor` devient une propriété qui vaut toujours None (son affectation est
ignorée). Pendant une passe en vol, le suiveur en place n'a plus de marge : `FOLLOW_M` strict autour du point de
réception courant, comme ballon contrôlé. Aucun fichier de `v2engine/` n'est modifié.

Le patch est posé au chargement de ce module : sous Windows, les processus de calcul réimportent le module principal
(`__mp_main__`) et le reçoivent aussi.

Usage (PC, depuis C:\simulafoot) :
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L140b-sans-r9.py trace 100 --processus 19 --json f.json
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L140b-sans-r9.py banc 100 --processus 19 --json f.json"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from v2engine import defense  # noqa: E402

defense.DefensiveRoles.pass_anchor = property(lambda self: None, lambda self, value: None)

if __name__ == "__main__":
    kind, rest = sys.argv[1], sys.argv[2:]
    if kind == "trace":
        from scripts import sonde_trace_sans_ballon as module
    elif kind == "banc":
        from scripts import bench_series as module
    else:
        raise SystemExit("trace ou banc")
    module.main(rest)
