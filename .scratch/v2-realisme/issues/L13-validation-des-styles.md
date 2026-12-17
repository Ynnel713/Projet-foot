# L13: Validation des styles

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** le plan bute sur l'effectif ; des équipes différentes, pas meilleures (mesures).

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L13` ») :

- **`v2-realisme/13l`** (P1, 1 h 30 ; sans effet sur le jeu (mesure, outil ou structure)) : Validation : le plan du coach bute sur les limites de l'effectif. Fichier : `.scratch/v2-realisme/issues/13l-le-plan-bute-sur-l-effectif.md`.
  - What to build : Série appariée, même coach et mêmes styles (Pressing + Possession, puis Défensif + Contre-attaque), sur un effectif fort et un effectif faible (vitesse, endurance, technique, passes, décisions) contre le même adversaire neutre. Aucun nouveau mécanisme : si le plan ne grippe pas, le défaut est rapporté et renvoyé au levier concerné (13b à 13f, 20e).
- **`v2-realisme/13i`** (P1, 1 h 55 ; sans effet sur le jeu (mesure, outil ou structure)) : Validation des styles : des équipes différentes, pas meilleures. Fichier : `.scratch/v2-realisme/issues/13i-validation-des-styles.md`.
  - What to build : Série appariée : chaque style contre le même adversaire neutre, 200 matchs par style (01e) ; indicateurs de style et différence de buts avec intervalle de confiance. Adaptation au score : tickets `v2-collectif/21` et `v2-coach-et-gestion-de-match/02`, non dupliqués ici.

**Changements de comportement du moteur :** 0. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L07`, `L08`, `L09`, `L10`, `L12` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** retiré (17/12/2026) — décision du propriétaire du 17/12/2026, remplacé par CAL-01 / VIS-01 / SCE-01 / ATT-01 (CAL-01 (dérive des volumes) et VIS-01 (visibilité) ; DEC-098) ; statut précédent : à faire ; **reporté après la calibration** — décision du propriétaire du 17/12/2026 (DEC-082)

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/13l` | 1 h 30 |
| `v2-realisme/13i` | 1 h 55 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 05** |

Confiance : élevée. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

