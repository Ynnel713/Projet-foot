# L29: Physique du ballon : effet, rotation, validation

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** enroulé ; rotation et rebond ; validation (mesure).

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L29` ») :

- **`v2-realisme/14b`** (P2, 2 h ; change le jeu, série avant/après à part) : Effet latéral du ballon (enroulé). Fichier : `.scratch/v2-realisme/issues/14b-effet-lateral.md`.
  - What to build : Un ballon frappé avec effet garde une accélération latérale proportionnelle à sa vitesse, décroissante dans le temps ; la frappe choisit l'effet (tickets de geste : `v2-attributs-restants/10a`, `11`).
- **`v2-realisme/14c`** (P2, 1 h 45 ; change le jeu, série avant/après à part) : Rotation et rebond. Fichier : `.scratch/v2-realisme/issues/14c-rotation-et-rebond.md`.
  - What to build : La rotation (avant ou arrière) modifie la vitesse horizontale au rebond (gain ou perte bornés).
- **`v2-realisme/14d`** (P2, 1 h 15 ; sans effet sur le jeu (mesure, outil ou structure)) : Validation de la physique du ballon. Fichier : `.scratch/v2-realisme/issues/14d-validation-du-ballon.md`.
  - What to build : Indicateurs : distance et durée des passes par type, vitesse d'arrivée, écarts latéraux des ballons enroulés. Rapport sur 50 matchs.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** aucun lot ouvert (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L36`, `L61`, `L62`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/14b` | 2 h |
| `v2-realisme/14c` | 1 h 45 |
| `v2-realisme/14d` | 1 h 15 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **4 h 20** |

Confiance : moyenne. Lot au-delà de 4 h (seuil de `CLAUDE.md`) : découpage à examiner au lancement, et obligatoire si le diff de code moteur dépasse 400 lignes. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

