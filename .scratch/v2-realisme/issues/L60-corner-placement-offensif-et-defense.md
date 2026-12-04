# L60: Corner : placement offensif et défense

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** placement offensif ; zone, individuelle ou mixte.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L60` ») :

- **`v2-realisme/16a`** (P2, 1 h 50 ; change le jeu, série avant/après à part) : Corner : placement offensif. Fichier : `.scratch/v2-realisme/issues/16a-placement-offensif-sur-corner.md`.
  - What to build : Sur un corner, l'équipe qui attaque place ses joueurs les plus aptes au jeu aérien (15b) dans la surface selon des zones de départ, garde deux joueurs en couverture et un joueur au point de retrait.
- **`v2-realisme/16b`** (P2, 1 h 55 ; change le jeu, série avant/après à part) : Corner : défense en zone, individuelle ou mixte. Fichier : `.scratch/v2-realisme/issues/16b-defense-de-corner.md`.
  - What to build : Sur un corner contre lui, l'équipe défend en zone (zones du 10f étendues au petit rectangle), en individuelle (marquage du plus apte) ou en mixte, selon une consigne d'équipe (13a, neutre : mixte).

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L01` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L61`, `L64`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/16a` | 1 h 50 |
| `v2-realisme/16b` | 1 h 55 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 25** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

