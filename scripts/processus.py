"""Processus de calcul des séries et des sondes (ticket v2-realisme/L159) : module à importer **en premier** par un script
de mesure qui joue des matchs sur plusieurs processus (`import scripts.processus  # noqa: F401`, avant tout import de
`v2engine` ou de `ligue1sim`).

À l'import, il limite à un seul fil les bibliothèques de calcul numérique (OpenBLAS de numpy, chargé par pandas pour lire
le fichier des entraîneurs, `ligue1sim.coaches`). Sans cela, chaque processus réserve des tampons pour chacun des
processeurs logiques du poste : environ 610 Mo engagés par processus dès l'import du moteur sur le PC (20 processeurs
logiques), 59 Mo avec un seul fil (mesure du `L159`). Ni le moteur ni les scripts de mesure ne calculent avec numpy : les
résultats ne changent pas. Une variable déjà posée dans l'environnement est respectée.

Les processus de calcul héritent de l'environnement du processus principal, qui pose la variable avant de les créer.
Règle de vitesse des séries et des sondes (nombre de processus, contrôle des cœurs effectifs) :
`docs/agents/poste-pc.md`, section « Vitesse des séries et des sondes ».
"""

from __future__ import annotations

import os

for _variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_variable, "1")
