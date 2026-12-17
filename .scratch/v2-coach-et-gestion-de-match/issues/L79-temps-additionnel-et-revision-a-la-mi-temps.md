# L79: Temps additionnel et révision à la mi-temps

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** règle commune du temps additionnel ; révision du plan à la mi-temps.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L79` ») :

- **`v2-coach-et-gestion-de-match/09`** (priorité non renseignée, 1 h 30 ; change le jeu, série avant/après à part) : Temps additionnel : chaque cause jouée remplace sa part du fond. Fichier : `.scratch/v2-coach-et-gestion-de-match/issues/09-temps-additionnel-solde-du-fond.md`.
  - What to build : 1. **Règle commune**, écrite dans `added_time` : le fond est la somme de parts nommées (blessures, VAR, cartons, remplacements, autres), chacune avec sa fourchette proposée. Une cause jouée par le moteur met sa part à zéro et compte son temps réel à la place. Le fond actuel est découpé sans changer son total, donc sans changer le jeu. 2. **Bilan** (banc, `docs/INDICATEURS_V2.md`) : temps additionnel annoncé par période et par match, décomposé par cause jouée et part de fond restante, comparé au réel. Pas de réglage ici.
- **`v2-coach-et-gestion-de-match/10`** (priorité non renseignée, 2 h ; change le jeu, série avant/après à part) : Révision du plan à la mi-temps selon la première période. Fichier : `.scratch/v2-coach-et-gestion-de-match/issues/10-revision-du-plan-a-la-mi-temps.md`.
  - What to build : à la mi-temps, le coach compare la première période à son plan et décale ses consignes d'équipe (`13a`) pour la seconde, par les leviers existants seulement : 1. **Lecture** : possession, xG pour et contre (`v2-realisme/06c`, xG neutre de la trace), pressing subi (pertes dans son tiers sous pression, banc existant), tirs concédés, sur la première période seulement. 2. **Révision** : une règle courte, proposée au propriétaire. Exemples : - pressé et dominé (pertes dans son tiers, xG contre élevé) : jeu plus direct et bloc un cran plus bas ; - dominant mais stérile (possession haute, xG faible) : plus de joueurs projetés et plus de largeur ; - plan qui marche : rien ne change. Le style du coach reste l'intention de départ ; la révision est un décalage autour. 3. **Borne** : amplitude de la révision limitée par le budget tactique de `13j`, et sa justesse réglée par la note du coach […]

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L01`, `L12`, `L78` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L80`, `L86`, `L87`, `L88`, `L89` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** retiré (17/12/2026) — décision du propriétaire du 17/12/2026, remplacé par CAL-01 / VIS-01 / SCE-01 / ATT-01 (après la calibration, faible valeur, non bloquant ; DEC-098) ; statut précédent : à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-coach-et-gestion-de-match/09` | 1 h 30 |
| `v2-coach-et-gestion-de-match/10` | 2 h |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 10** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

