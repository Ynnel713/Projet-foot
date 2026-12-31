"""Convention : chaque fichier source `X.py` a son fichier de tests
`test_X.py`. Les tests d'une fonction définie dans `A.py` vivent dans
`test_A.py`, même si la fonction est utilisée ailleurs (brief "Trois manques
a combler avant cloture", 24/09/2026, Tâche 1 -- convention déjà appliquée
de fait dans ce dépôt, jamais écrite avant ce fichier).

Run par défaut : `pytest` -- exclut les tests `integration` (~5 s). Run
complet : `pytest -m integration` (~30 min, 100 matchs simulés), à lancer
avant tout commit touchant `narrative_player.py`, `sequence_generator.py`,
`ball.py`, `templates.py`, ou le moteur de résultats (brief "mark
narrative_player integration tests", 24/09/2026, voir le marqueur
`integration` déclaré dans pyproject.toml)."""

import os
from pathlib import Path

import pytest

from scripts.suite_github import ARCHIVES
from v2engine.flux import seed_streams

# Un seul fil de calcul numérique par processus de test (ticket v2-realisme/L159) : OpenBLAS, chargé avec pandas, réserve
# sinon des tampons pour chaque processeur logique (environ 610 Mo par processus sur le PC). Les tests ne calculent pas
# avec numpy. Posé à l'import du conftest, avant les modules de test qui chargent pandas.
for _variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_variable, "1")


@pytest.fixture(autouse=True)
def _flux_v2_ressemes() -> None:
    """Flux aléatoires du moteur V2 (ticket v2-realisme/01a) ressemés avant chaque test : un test ne dépend pas de
    l'ordre d'exécution ni des tirages des tests précédents (un test qui sème `random` sème aussi les flux s'il en
    a besoin, voir `tests/scenes.seed_scene`)."""
    seed_streams(0)


def pytest_ignore_collect(collection_path: Path, config: pytest.Config) -> bool | None:
    """Tests des outils de mesure des tickets clos (`scripts.suite_github.ARCHIVES`) : joués seulement si leur fichier est nommé
    sur la ligne de commande, ou avec OUTILS=1."""
    if not collection_path.name.startswith(ARCHIVES) or os.environ.get("OUTILS") == "1":
        return None
    named = {Path(str(a).split("::")[0]).name for a in config.invocation_params.args}
    return None if collection_path.name in named else True
