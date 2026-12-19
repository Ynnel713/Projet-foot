# L50: Allure continue, validation de la physique, trajectoires réelles

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** moins de joueurs plantés ; validation physique et comparaison aux trajectoires réelles (mesures).

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L50` ») :

- **`v2-realisme/29a`** (P1, 2 h 10 ; change le jeu, série avant/après à part) : Allure continue : moins de joueurs plantés, plus de trot d'ajustement. Fichier : `.scratch/v2-realisme/issues/29a-allure-continue.md`.
  - What to build : 1. Allure choisie selon l'urgence : un joueur dont la cible n'est pas urgente (place de référence, couverture lointaine) y va au trot lent plutôt qu'à l'intensité de course pleine ; l'urgence lit la situation existante (`v2-socle/02` intensité de course, `12d` intensité selon le rôle) sans nouvel attribut. 2. Pas d'arrêt sec sur une cible qui suit le jeu : la cible de place suit le ballon de façon continue (petits ajustements), le joueur garde une vitesse d'ajustement au lieu de s'arrêter puis repartir. 3. Mesure au banc : parts de temps par tranche de vitesse (fonction `speed_shares` du 27b), comparées à la référence réelle.
- **`v2-realisme/12g`** (P1, 1 h 15 ; sans effet sur le jeu (mesure, outil ou structure)) : Validation de la physique des déplacements. Fichier : `.scratch/v2-realisme/issues/12g-validation-de-la-physique.md`.
  - What to build : Rapport sur 50 matchs : km par poste, temps et distance au-dessus de 19,8 et 25 km/h, sprints, baisse en fin de match, comparés aux repères du 01c (indicatifs ou bloquants selon 01c). Aucun réglage générique : les écarts restants vont au 22a.
- **`v2-realisme/27c`** (P1, 1 h 40 ; sans effet sur le jeu (mesure, outil ou structure)) : Comparer le moteur aux trajectoires réelles. Fichier : `.scratch/v2-realisme/issues/27c-comparaison-moteur-et-suivi-reel.md`.
  - What to build : une option du banc (`scripts/measure_v2.py`) qui calcule les mêmes distributions que 27b sur 50 matchs simulés et les compare au réel (écart de médiane, recouvrement des quartiles, distance entre distributions). Rapport : liste des indicateurs hors de la plage réelle, avec le mécanisme du moteur le plus probablement en cause. Aucun réglage dans ce ticket : les écarts deviennent des entrées de la calibration tactique (22b) ou des tickets.

**Changements de comportement du moteur :** 1. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** aucun lot ouvert avant la calibration (`L49` reporté après la calibration le 17/12/2026, DEC-082).

**Bloque :** `L80`, `L81` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/29a` | 2 h 10 |
| `v2-realisme/12g` | 1 h 15 |
| `v2-realisme/27c` | 1 h 40 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **4 h 25** |

Confiance : moyenne. Lot au-delà de 4 h (seuil de `CLAUDE.md`) : découpage à examiner au lancement, et obligatoire si le diff de code moteur dépasse 400 lignes. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] **Tronc commun relu contre la porte A** (décision du propriétaire du 10/12/2026, contrepartie du retrait de la porte C, `L123`) : à la clôture, les métriques du tronc commun du `L121` sont lues contre l'instantané de la porte A, en plus de la série « avant » du lot ; une métrique rouge : retour au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

