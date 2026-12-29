# L49: Validation du jeu sans ballon et des combinaisons

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** jeu sans ballon ; une-deux, triangles, remises (mesures).

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L49` ») :

- **`v2-realisme/25h`** (P1, 1 h 30 ; sans effet sur le jeu (mesure, outil ou structure)) : Validation du jeu sans ballon. Fichier : `.scratch/v2-realisme/issues/25h-validation-du-jeu-sans-ballon.md`.
  - What to build : indicateurs au banc (`scripts/measure_v2.py`, `scripts/v2_indicators.py`) et rapport `docs/INDICATEURS_V2.md` : solutions de passe par phase (construction, possession installée, dernier tiers), triangles, décrochages, leurres, dézonages et contre-appels par match et par poste, regroupement, distance à la place de référence ; effet de chaque attribut concerné (Off the Ball, Teamwork, Flair) à 99 contre 11 et à 80 contre 70 (banc du 24). Repères réels sourcés ou « non trouvé ».
- **`v2-realisme/31b`** (P1, 1 h 45 ; sans effet sur le jeu (mesure, outil ou structure)) : Validation des combinaisons : une-deux, triangles, remises, déviations et progression. Fichier : `.scratch/v2-realisme/issues/31b-validation-des-combinaisons.md`.
  - What to build : banc seulement, moteur inchangé. Les nouvelles mesures sont définies dans `docs/INDICATEURS_V2.md` et ajoutées à `scripts/v2_indicators.py` : 1. **remises** par équipe et par match : passe de première dont le receveur visé est derrière ou à côté du remiseur (angle et distance à proposer), réussies et perdues ; 2. **déviations** par équipe et par match : passe de première, au pied ou de la tête, dont la direction s'écarte de moins d'un angle à proposer de celle du ballon reçu, réussies et perdues ; 3. **progression** : mètres gagnés vers le but adverse et lignes cassées dans les 5 s qui suivent une combinaison (une-deux, troisième homme, remise, déviation), comparés aux séquences de même départ sans combinaison ; part des possessions avec au moins une combinaison qui atteignent le dernier tiers.

**Changements de comportement du moteur :** 0. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L23`, `L31`, `L46`, `L47`, `L48` (`L45` clos sans code le 29/12/2026, DEC-332) (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L50`, `L80`, `L81`, `E01` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire ; **reporté après la calibration** — décision du propriétaire du 17/12/2026 (DEC-082) ; **28/12/2026 (DEC-321)** : remis en phase 4, avant la porte 4 (`L144`) (propriétaire : « oui, comme Fred sur les trois rangements »)

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/25h` | 1 h 30 |
| `v2-realisme/31b` | 1 h 45 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **2 h 55** |

Confiance : élevée. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments
- 28/12/2026 (DEC-321, demande du propriétaire : « Bref le coeur du football, le jeu, les combinaisons, les passes, le chantier le plus important ») : preuve des circuits : terrain gagné dans les 5 s après une combinaison, contre sans, au même départ.
