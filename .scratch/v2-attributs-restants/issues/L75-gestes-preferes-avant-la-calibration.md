# L75: Gestes préférés avant la calibration

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** lignes de gestes préférés branchées (2 h 45).

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L75` ») :

- **`v2-attributs-restants/05a`** (priorité non renseignée, 2 h 45 ; change le jeu, série avant/après à part) : Gestes préférés, lignes branchées avant la calibration. Fichier : `.scratch/v2-attributs-restants/issues/05a-gestes-preferes-avant-calibration.md`.
  - What to build : brancher comme **biais de probabilité** (jamais un ordre) les gestes préférés dont le mécanisme porteur est livré ou passe avant la calibration, chacun dans le ticket qui porte son choix :

**Changements de comportement du moteur :** 1. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L39`, `L61`, `L64`, `L72` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L76`, `L80`, `L85` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-attributs-restants/05a` | 2 h 45 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **2 h 45** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

