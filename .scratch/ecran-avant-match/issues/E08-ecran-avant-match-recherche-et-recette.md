# E08: Écran avant-match : recherche et recette

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** recherche ; aléatoire ; finitions.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `E08` ») :

- **`ecran-avant-match/08`** (priorité non renseignée, non estimé ; sans effet sur le jeu (mesure, outil ou structure)) : 08-recherche-intelligente. Fichier : `.scratch/ecran-avant-match/issues/08-recherche-intelligente.md`.
  - What to build : 
- **`ecran-avant-match/09`** (priorité non renseignée, non estimé ; sans effet sur le jeu (mesure, outil ou structure)) : 09-aleatoire-dans-le-filtre. Fichier : `.scratch/ecran-avant-match/issues/09-aleatoire-dans-le-filtre.md`.
  - What to build : 
- **`ecran-avant-match/10`** (priorité non renseignée, non estimé ; sans effet sur le jeu (mesure, outil ou structure)) : 10-finitions-et-recette. Fichier : `.scratch/ecran-avant-match/issues/10-finitions-et-recette.md`.
  - What to build : 

**Changements de comportement du moteur :** 0. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `E07` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** aucun lot.

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `ecran-avant-match/08` | non estimé (compté 2 h) |
| `ecran-avant-match/09` | non estimé (compté 2 h) |
| `ecran-avant-match/10` | non estimé (compté 2 h) |
| **Lot** (somme, moins 20 min par ticket fusionné) | **5 h 20** |

Confiance : moyenne. Lot au-delà de 4 h (seuil de `CLAUDE.md`) : découpage à examiner au lancement, et obligatoire si le diff de code moteur dépasse 400 lignes. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

- 23/12/2026 (`E07`) : à reprendre à la recette (`AM-10`) : sur l'écran de match, une sélection affiche des caractères illisibles à la
  place du drapeau (écusson du score et de la composition, `ClubCrest` et `ClubBadge` reçoivent le nom avec son emoji) ; logo de
  Tottenham presque invisible sur fond sombre. À l'arrivée du champ de recherche (`AM-08`) : lui donner le focus d'ouverture, et Échap
  vide d'abord le champ (Échap est pris par `onKeyDown` de `TeamPickerDialog`).
- 23/12/2026 (clôture de l'`E07`, remarques facultatives) : fondu de 0,2 s de `TeamCard` à couper sous `prefers-reduced-motion`
  (`useReducedMotion`) ; essai avec la préférence du système réellement activée ; tuiles à rendre inertes pendant la sortie de la modale.
