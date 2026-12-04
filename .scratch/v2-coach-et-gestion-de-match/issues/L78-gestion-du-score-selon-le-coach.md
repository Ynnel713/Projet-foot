# L78: Gestion du score selon le coach

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** gestion du score selon le style ; tout pour égaliser, gardien qui monte.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L78` ») :

- **`v2-coach-et-gestion-de-match/02`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Gestion du score selon le style du coach. Fichier : `.scratch/v2-coach-et-gestion-de-match/issues/02-gestion-du-score-selon-le-coach.md`.
  - What to build : Moduler par le style du coach les paramètres de l'adaptation au score de v2-collectif/21 (minute de début, amplitude), **sans seconde mécanique**. L'attitude est un **dosage continu** qui dépend du style, de l'écart et de la minute, jamais un choix binaire :
- **`v2-coach-et-gestion-de-match/04`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Tout pour égaliser : risques maximaux et gardien qui monte. Fichier : `.scratch/v2-coach-et-gestion-de-match/issues/04-tout-pour-egaliser-gardien-monte.md`.
  - What to build : Le « tout pour égaliser » n'est pas un mode qu'on active : c'est l'**extrémité de la courbe** du ticket 02 (fin de match, un but change le résultat), avec le même mécanisme : défenseurs centraux projetés, ligne très haute, ballons longs vers la surface, tirs tentés de plus loin.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L58`, `L73` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L79`, `L80`, `L88`, `L90`, `L91` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-coach-et-gestion-de-match/02` | non estimé (compté 2 h) |
| `v2-coach-et-gestion-de-match/04` | non estimé (compté 2 h) |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 40** |

Confiance : faible. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

