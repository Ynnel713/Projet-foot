# L57: Dégagement de la tête et seconds ballons

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** dégagement défensif ; seconds ballons après un duel aérien.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L57` ») :

- **`v2-realisme/15d`** (P2, 1 h 35 ; change le jeu, série avant/après à part) : Dégagement défensif de la tête. Fichier : `.scratch/v2-realisme/issues/15d-degagement-de-la-tete.md`.
  - What to build : Un défenseur qui gagne un duel aérien dans sa surface dégage vers l'extérieur et loin, selon Heading (précision) et sa décision (Decisions : dégager ou remettre à un partenaire).
- **`v2-realisme/15e`** (P2, 1 h 40 ; change le jeu, série avant/après à part) : Seconds ballons après un duel aérien. Fichier : `.scratch/v2-realisme/issues/15e-seconds-ballons.md`.
  - What to build : Les joueurs non sélectionnés (15a) se placent autour de la zone probable de retombée ; un ballon dévié par le duel part selon la déviation physique (05d).

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L22`, `L23`, `L55` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L58`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** découpé (23/12/2026) en `L57a` (ballon laissé descendre), `L57b` (dégagement) et `L57c` (seconds ballons), DEC-249, propriétaire : « Découper en trois (Recommandé) »

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/15d` | 1 h 35 |
| `v2-realisme/15e` | 1 h 40 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **2 h 55** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

- 22/12/2026 : porteur de la dette D-61 (`docs/DETTES.md`), décision du propriétaire (« Oui, L57 porte D-61 ») après le `L93a` : un défenseur pressé dans ses 35 m dégage dans 1,4 % des situations ; le dégagement au pied est repris par son équipe dans 17 % des cas contre 40 % supposé (`CLEARANCE_KEEP_SHARE`) ; il vise toujours 30 m droit devant (`decision.clearance_point`, partagé tête et pied), jamais la touche. À relire au lancement du `L57`, avec une mesure de base d'abord.
- 23/12/2026 : porteur de la dette D-78 (`docs/DETTES.md`, ballon laissé descendre et perdu environ une fois sur deux), décision du propriétaire à la fin du `L55c` (« Dette au L57 (Recommandé) »).
- 23/12/2026 : condition de la réserve A1 du `L55c` (acceptée par le propriétaire : « Accepter A1 (Recommandé) ») : lire à part, à situation comparable, les ballons laissés descendre nés d'une attente du front (67 sur 92 jamais retouchés, contre 329 sur 611 pour les autres), puissance déclarée avant la série.
- 23/12/2026 : `L57a`, `L57b` et `L57c` terminés ; D-61, D-78, D-80 et D-81 relues à la porte 2 (`L54`).
