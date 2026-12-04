# L85: Gestes préférés après calibration et sorties de but

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** lignes après calibration ; choix court ou long des sorties de but.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L85` ») :

- **`v2-attributs-restants/05b`** (priorité non renseignée, 1 h 40 ; change le jeu, série avant/après à part) : Gestes préférés, lignes branchées après la calibration. Fichier : `.scratch/v2-attributs-restants/issues/05b-gestes-preferes-apres-calibration.md`.
  - What to build : brancher comme **biais de probabilité** les gestes préférés dont le ticket porteur passe après la calibration (décision du 03/11/2026 : contrôle de non-régression), avec leur porteur :
- **`v2-collectif/15e2c`** (P2, non estimé ; change le jeu, série avant/après à part) : Choix court ou long des sorties de but. Fichier : `.scratch/v2-collectif/issues/15e2c-choix-court-ou-long-des-sorties-de-but.md`.
  - What to build : juger la sortie de but longue comme la relance en jeu sans faire tomber la part longue sous le réel : estimation de la retombée gagnée (`LONG_BALL_WON`) confrontée aux retombées réellement gagnées du moteur (indicateur du `15e1`, relevé du `15e2a`), placement et pressing de l'adversaire sur les sorties de but. Constantes proposées au propriétaire avant le code.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L75`, `L82`, `L83` (dépendances des tickets fusionnés, ramenées aux lots ; `L82` : la phase « Après la calibration » attend la fin de la calibration).

**Bloque :** aucun lot.

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-attributs-restants/05b` | 1 h 40 |
| `v2-collectif/15e2c` | non estimé (compté 2 h) |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 20** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

