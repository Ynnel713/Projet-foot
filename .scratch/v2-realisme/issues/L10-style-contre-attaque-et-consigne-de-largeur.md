# L10: Style contre-attaque et consigne de largeur

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** style Contre-attaque ; consigne de largeur.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L10` ») :

- **`v2-realisme/13e`** (P1, 2 h ; change le jeu, série avant/après à part) : Style Contre-attaque. Fichier : `.scratch/v2-realisme/issues/13e-style-contre-attaque.md`.
  - What to build : La consigne de contre-attaque biaise le choix de transition vers la contre-attaque, garde un attaquant haut (09f) et un bloc médian.
- **`v2-realisme/13g`** (P1, 1 h 25 ; change le jeu, série avant/après à part) : Consigne de largeur. Fichier : `.scratch/v2-realisme/issues/13g-consigne-de-largeur.md`.
  - What to build : La consigne de largeur modifie la largeur de la forme avec ballon et la règle d'occupation des couloirs (09b), dans des bornes validées.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L01`, `L04`, `L07` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L12`, `L13`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/13e` | 2 h |
| `v2-realisme/13g` | 1 h 25 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 05** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

