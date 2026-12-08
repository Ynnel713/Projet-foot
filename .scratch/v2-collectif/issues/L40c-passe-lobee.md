# L40c: Passe lobée

**Découpé du lot `L40` le 08/12/2026.** Détail d'origine : `32b-passe-lobee.md`.

**What to build :** une passe en l'air par-dessus la défense, de n'importe où sur le terrain, vers un coureur ou dans l'espace (passe d'anticipation comprise, `L40b`). Envisagée quand la passe au sol vers la même cible a une chance de réussite sous `OPEN_LANE_PROBABILITY` et que la cible est à au moins `LOB_MIN_M`. Un joueur ne l'intercepte que là où elle passe à sa portée (hauteur réelle du ballon, `v2-hauteur-ballon/03`), en pratique près du point de chute. Plus imprécise qu'une passe au sol sur la même distance : écarts de la loi du L38a multipliés par `LOB_ERROR_FACTOR`. Précision et dosage selon Passing ; timing du `L40a`.

**Constantes (proposées par Claude, validées par le propriétaire le 08/12/2026 ; chiffres réels non trouvés) :** `LOB_MIN_M` = 15 m ; `LOB_ERROR_FACTOR` = 1,3. Technique n'y entre pas (la carte ne le prévoit pas).

**Blocked by :** `L40a`, `L40b`.

**Status:** à faire

## Estimation

Analyse 30 min, développement 1 h, tests 30 min, intégration et vérifications 15 min : **2 h 15**. Confiance faible. Temps machine à part : série après de 100 matchs, suite complète.

## Acceptance criteria

- [ ] Test de scène : la lobée est plus fréquente quand la ligne au sol est fermée et qu'il y a de l'espace derrière la défense
- [ ] Test : un joueur hors de portée sur la trajectoire ne l'intercepte pas
- [ ] En match (100 matchs, PC) : au moins 1 lobée par match, moins de 10 % des passes ; part et réussite comparées avant et après
- [ ] Tracée avec sa hauteur et affichée à l'écran
- [ ] Déterminisme à graine fixée ; suite complète passée ; V1 inchangée

## Comments

