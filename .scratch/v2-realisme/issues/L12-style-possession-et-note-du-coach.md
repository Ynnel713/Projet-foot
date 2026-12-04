# L12: Style possession et note du coach

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** style Possession et tempo ; qualité d'exécution collective du plan.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L12` ») :

- **`v2-realisme/13f`** (P1, 2 h 05 ; change le jeu, série avant/après à part) : Style Possession et tempo. Fichier : `.scratch/v2-realisme/issues/13f-style-possession-et-tempo.md`.
  - What to build : La consigne de possession pondère la perte plus fortement dans la valeur des options (même mécanisme que la transition, `decision._TRANSITION_WEIGHTS`), rallonge le temps avant de jouer quand le porteur n'est pas pressé (tempo) et réduit les ballons longs.
- **`v2-realisme/13k`** (P1, 2 h 05 ; change le jeu, série avant/après à part) : Note du coach : qualité d'exécution collective du plan. Fichier : `.scratch/v2-realisme/issues/13k-note-du-coach-qualite-d-execution-collective.md`.
  - What to build : Le style fixe l'intention ; la note règle la synchronisation collective de son exécution, à intention égale : - pressing (13b) : déclencheurs mieux coordonnés (délai plus court entre le premier presseur et ceux qui suivent, moins d'espace entre les lignes pendant le pressing) ; - possession (13f) : circuits de soutien mieux placés autour du porteur ; - transitions (13e, 13c) : bascule plus rapide de toute l'équipe après la récupération ou la perte ; - gestion de l'effort (20e) : le coach mieux noté dose l'intensité en fin de match (presse moins souvent mais mieux) plutôt que de laisser l'équipe s'épuiser. Effet borné selon le principe d'amplitude ci-dessous, centré sur la moyenne des notes connues (`coaches.average_note`, même référence que la V1), neutre sans coach.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L01`, `L07`, `L08`, `L09`, `L10`, `L11` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L13`, `L79`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/13f` | 2 h 05 |
| `v2-realisme/13k` | 2 h 05 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 50** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

