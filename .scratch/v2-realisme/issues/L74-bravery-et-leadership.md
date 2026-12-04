# L74: Bravery et Leadership

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** se jeter pour contrer ; amortir la baisse après un but encaissé.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L74` ») :

- **`v2-realisme/17b`** (P2, 1 h 35 ; change le jeu, série avant/après à part) : Bravery : se jeter pour contrer, plonger dans les pieds. Fichier : `.scratch/v2-realisme/issues/17b-bravery-contre-et-plongeon.md`.
  - What to build : Bravery règle la tendance à se jeter devant un tir (portée de contre allongée dans 05c) et, pour le gardien, à plonger dans les pieds en face-à-face (03e) ; contrepartie : risque de blessure (`v2-attributs-restants/09b`).
- **`v2-realisme/17c`** (P2, 1 h 40 ; change le jeu, série avant/après à part) : Leadership : amortir la baisse collective après un but encaissé. Fichier : `.scratch/v2-realisme/issues/17c-leadership-moral-collectif.md`.
  - What to build : Après un but encaissé, une baisse temporaire de concentration collective (ticket 21, Concentration) est amortie selon le meilleur Leadership présent sur le terrain ; aucun effet sur l'exécution.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L73` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/17b` | 1 h 35 |
| `v2-realisme/17c` | 1 h 40 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **2 h 55** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

