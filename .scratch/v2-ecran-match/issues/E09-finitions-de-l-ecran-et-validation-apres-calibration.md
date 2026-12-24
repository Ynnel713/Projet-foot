# E09: Finitions de l'écran et validation après calibration

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** accessibilité, performance, recette ; modes après calibration.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `E09` ») :

- **`v2-ecran-match/16`** (priorité non renseignée, non estimé ; sans effet sur le jeu (mesure, outil ou structure)) : 16-finitions-accessibilite-performance-recette. Fichier : `.scratch/v2-ecran-match/issues/16-finitions-accessibilite-performance-recette.md`.
  - What to build : 
- **`v2-mise-en-scene/07b`** (priorité non renseignée, 50 min ; sans effet sur le jeu (mesure, outil ou structure)) : Validation des modes de visionnage après la calibration (second passage). Fichier : `.scratch/v2-mise-en-scene/issues/07b-validation-des-modes-apres-calibration.md`.
  - What to build : relancer `scripts/measure_moments.py` (07a) sur 50 matchs, graine d'audit, sur le moteur calibré ; comparer chaque indicateur au premier passage. Si une durée sort de sa cible ou si la part du Tier 2 change de plus d'un tiers, proposer au propriétaire de nouveaux poids ou budgets (ticket de réglage ouvert, pas de réglage ici).

**Changements de comportement du moteur :** 0. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L82`, `E04` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** aucun lot.

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-ecran-match/16` | non estimé (compté 2 h) |
| `v2-mise-en-scene/07b` | 50 min |
| **Lot** (somme, moins 20 min par ticket fusionné) | **2 h 30** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

- 24/12/2026 (`ecran-avant-match/E08`, vu en passant) : à 375 px de large, les boutons de vitesse recouvrent une partie du score dans le
  bandeau du match. Vu sur ordinateur en fenêtre étroite, à vérifier sur un téléphone.
