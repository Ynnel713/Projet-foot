# E05: Célébrations et panneau du joueur

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** célébrations ; analyse du joueur sélectionné.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `E05` ») :

- **`v2-mise-en-scene/04`** (priorité non renseignée, non estimé ; sans effet sur le jeu (mesure, outil ou structure)) : Célébrations. Fichier : `.scratch/v2-mise-en-scene/issues/04-celebrations.md`.
  - What to build : Après un but, les joueurs célèbrent de façon **variée et cohérente**, pendant le ballon mort du ticket `v2-collectif/29` (avant l'engagement).
- **`v2-ecran-match/15`** (priorité non renseignée, non estimé ; sans effet sur le jeu (mesure, outil ou structure)) : 15-panneau-analyse-du-joueur-selectionne. Fichier : `.scratch/v2-ecran-match/issues/15-panneau-analyse-du-joueur-selectionne.md`.
  - What to build : 

**Changements de comportement du moteur :** 0. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `E02` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `E06`.

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-mise-en-scene/04` | non estimé (compté 2 h) |
| `v2-ecran-match/15` | non estimé (compté 2 h) |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 40** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

