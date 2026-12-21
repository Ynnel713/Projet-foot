# L52: Centre en retrait et trou au milieu

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** défendre le centre en retrait ; compenser un trou au milieu.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L52` ») :

- **`v2-realisme/10h`** (P1, 1 h 40 ; change le jeu, série avant/après à part) : Défendre le centre en retrait. Fichier : `.scratch/v2-realisme/issues/10h-defense-du-centre-en-retrait.md`.
  - What to build : Quand le porteur adverse atteint la ligne de but dans la surface ou près d'elle, un milieu revenu ou le défenseur de la zone de retrait (10f) ferme le point de penalty et l'arc ; il ne recule pas sur la ligne avec les autres.
- **`v2-realisme/10i`** (P1, 1 h 50 ; change le jeu, série avant/après à part) : Compensation d'un trou au milieu. Fichier : `.scratch/v2-realisme/issues/10i-compensation-au-milieu.md`.
  - What to build : Étendre la détection de trou à la place du milieu récupérateur (10d) : un trou au milieu est comblé par un relayeur ou, à défaut, un défenseur central si un autre central couvre ; même mécanique que le ticket 09 (temps d'arrivée, Teamwork, un tirage par trou).

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** aucun lot ouvert (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L54`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** découpé (21/12/2026, DEC-217 ; décision du propriétaire du 21/12/2026 : « Oui, découper ») en `L52a` (défense du centre en retrait, `10h` ; implémenté le 21/12/2026 en mesure seule, base négative, dette D-57, DEC-218) puis `L52b` (compensation d'un trou au milieu, `10i`, après le `L189` joué sur dérogation, DEC-219 ; implémenté le 22/12/2026 en mesure seule, base négative, dette D-59, DEC-222) ; chacun mesure sa base d'abord, puis corrige à la cause si le défaut est confirmé ; estimation reprise au lancement : 5 h pour le lot (au-dessus du seuil de 4 h), puis 3 h 50 (`L52a`) et 3 h 20 (`L52b`) une fois la validation des sondes (DEC-185) comptée ; à l'origine : à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/10h` | 1 h 40 |
| `v2-realisme/10i` | 1 h 50 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 10** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

