"""Suite de tests répartie sur les machines de GitHub (`format-court/01`) : une dizaine de minutes ici.

  python -m scripts.serie_github preparer suite-X serie.json --avec docs api ui CLAUDE.md …   (tout ce que les tests lisent)
  serie.json : {"par_machine": 1, "series": [{"nom": "suite", "ref": "", "debut": 0, "n": 24, "reunir": "",
                "commande": "{outils}/scripts/suite_github.py {debut} 24 {sortie}"}]}
  python scripts/suite_github.py bilan DOSSIER      (lots rapatriés : compte total, échecs)

Un lot joue les fichiers de rang k, k + 24, k + 48… Un échec ne fait pas échouer la machine : il est écrit dans le bilan. Un lot
dont pytest s'est arrêté avant la fin (code autre que 0 ou 1) échoue : jamais un compte incomplet passé sous silence."""

from __future__ import annotations

import glob
import json
import os
import subprocess
import sys
import xml.etree.ElementTree as ET


# Tests des outils de mesure des tickets clos : 70 % du temps de la suite (relevé du 31/12/2026). Hors de la suite courante depuis
# le `format-court/01` (demande du propriétaire : alléger les temps de travail) ; ils se lancent en nommant le fichier, ou tous
# avec la variable OUTILS=1 (à faire si l'on reprend un de ces outils).
ARCHIVES = ("test_sonde_", "test_sondes_", "test_mesure_", "test_diagnostic_", "test_rapport_defensif", "test_suivi_")


def files() -> list[str]:
    everything = sorted(glob.glob("tests/**/test_*.py", recursive=True))
    return everything if os.environ.get("OUTILS") == "1" else [f for f in everything if not os.path.basename(f).startswith(ARCHIVES)]


def lot(k: int, n: int, folder: str) -> None:
    subprocess.run(["uv", "sync", "--quiet", "--frozen", "--python", "/usr/bin/python3"], check=True)  # pytest est un outil de développement
    mine, report = files()[k::n], os.path.join(folder, f"suite-{k:02d}.xml")
    done = subprocess.run([".venv/bin/python", "-m", "pytest", *mine, "-q", "-p", "no:cacheprovider", f"--junitxml={report}"],
                          env={**os.environ, "PYTHONHASHSEED": "0"})
    assert done.returncode in (0, 1), f"pytest s'est arrêté avant la fin (code {done.returncode})"
    with open(os.path.join(folder, f"suite-{k:02d}.json"), "w", encoding="utf-8") as f:
        json.dump({"fichiers": mine, "total": len(files())}, f)


def summary(folder: str) -> tuple[dict[str, int], list[str], list[str]]:
    """(comptes, tests en échec, fichiers de tests manquants) des lots rangés dans `folder`."""
    count, failed, seen, total = {"passés": 0, "échoués": 0, "ignorés": 0}, [], [], 0
    for path in sorted(glob.glob(os.path.join(folder, "**", "suite-*.json"), recursive=True)):
        with open(path, encoding="utf-8") as f:
            part = json.load(f)
        seen, total = seen + part["fichiers"], part["total"]
        for case in ET.parse(path[:-5] + ".xml").getroot().iter("testcase"):
            bad = [c for c in case if c.tag in ("failure", "error")]
            key = "échoués" if bad else "ignorés" if case.find("skipped") is not None else "passés"
            count[key] += 1
            if bad:
                failed.append(f"{case.get('classname')}::{case.get('name')} : {(bad[0].get('message') or '')[:200]}")
    missing = [] if len(set(seen)) == total else [f"{total - len(set(seen))} fichiers de tests non joués"]
    return count, failed, missing


if __name__ == "__main__":
    if sys.argv[1] == "bilan":
        count, failed, missing = summary(sys.argv[2])
        print(count, *missing, *failed, sep="\n")
        sys.exit(bool(failed or missing or not count["passés"]))
    lot(int(sys.argv[1]), int(sys.argv[2]), sys.argv[3])
