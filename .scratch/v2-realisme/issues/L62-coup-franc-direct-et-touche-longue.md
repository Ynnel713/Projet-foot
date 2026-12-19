# L62: Coup franc direct et touche longue

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** mur et frappe ; Long Throws.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L62` ») :

- **`v2-realisme/16e`** (P2, 2 h 05 ; change le jeu, série avant/après à part) : Coup franc direct et mur. Fichier : `.scratch/v2-realisme/issues/16e-coup-franc-direct-et-mur.md`.
  - What to build : Sur un coup franc à portée, un mur de N joueurs (selon la distance) à 9,15 m, le gardien sur le côté opposé ; le tireur (meilleur Free Kick Taking) frappe par-dessus ou à côté du mur, avec effet ; résolution physique du tir (05a, 05b).
- **`v2-realisme/16f`** (P2, 1 h 35 ; change le jeu, série avant/après à part) : Touche longue (Long Throws). Fichier : `.scratch/v2-realisme/issues/16f-touche-longue.md`.
  - What to build : Près de la surface adverse, un joueur à Long Throws élevé peut lancer long dans la surface ; distance et précision selon Long Throws ; ballon aérien disputé (15a).

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L29`, `L32`, `L59`, `L61` (dépendances des tickets fusionnés, ramenées aux lots ; `L61` ajouté le 17/12/2026, DEC-099).

**Bloque :** `L64`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire ; avancé de « Après la calibration » à la phase 5, avant `L124` et `L80`, décision du propriétaire du 17/12/2026 (DEC-099) : les coups de pied arrêtés produisent des buts, ils se calibrent avec les volumes.

**Test de légitimité :** à écrire au contrat, avant le code (`docs/AUTHORED_RULES.md`, section 2 : type, signature d'état, borne, attributs qui branchent l'issue, ablation, contradiction) ; message de commit avec la DEC et la section 2 (DEC-100).

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/16e` | 2 h 05 |
| `v2-realisme/16f` | 1 h 35 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 20** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

