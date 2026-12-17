# L92: Validation indépendante

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** 1 000 à 2 000 matchs (mesure).

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L92` ») :

- **`v2-realisme/18c`** (P1, 1 h 20 ; sans effet sur le jeu (mesure, outil ou structure)) : Validation indépendante sur 1 000 à 2 000 matchs. Fichier : `.scratch/v2-realisme/issues/18c-validation-independante.md`.
  - What to build : Exécuter la série réservée après les calibrations `v2-collectif/22a`, `22b` et `22c`, appliquer la règle de décision figée, publier le rapport. Un écart déclenche un ticket, jamais un réglage dans ce ticket.

**Changements de comportement du moteur :** 0. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L82` (dépendances des tickets fusionnés, ramenées aux lots ; `L82` : la phase « Après la calibration » attend la fin de la calibration).

**Bloque :** aucun lot.

**Status:** retiré (17/12/2026) — décision du propriétaire du 17/12/2026, remplacé par CAL-01 / VIS-01 / SCE-01 / ATT-01 (CAL-01 (volumes) et VIS-01 (œil) ; DEC-098) ; statut précédent : à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/18c` | 1 h 20 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **1 h 20** |

Confiance : élevée. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

