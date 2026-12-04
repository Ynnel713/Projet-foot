# L19: Crochet et tacle glissé

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** crochet ; tacle glissé en dernier recours.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L19` ») :

- **`v2-realisme/04h`** (P1, 2 h ; change le jeu, série avant/après à part) : Duel un contre un : le crochet. Fichier : `.scratch/v2-realisme/issues/04h-duel-crochet.md`.
  - What to build : Changement de direction brusque face à un défenseur proche : réussite par Dribbling contre le temps de rotation du défenseur (orientation 07a, Agility 07f) ; un crochet réussi crée un écart temporaire.
- **`v2-realisme/04j`** (P1, 2 h ; change le jeu, série avant/après à part) : Le tacle glissé. Fichier : `.scratch/v2-realisme/issues/04j-tacle-glisse.md`.
  - What to build : Le défenseur peut tenter un tacle glissé quand le porteur s'échappe (au-delà de la portée du tacle debout, dans une portée allongée) : chance de gagner le ballon plus faible à distance, risque de faute plus élevé, défenseur au sol plus longtemps s'il rate. Tackling règle la réussite ; la fréquence relève d'Aggression et, plus tard, de « Dives Into Tackles » (09a).

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L18` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L22`, `L25`, `L65`, `L76`, `L80`, `E06` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/04h` | 2 h |
| `v2-realisme/04j` | 2 h |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 40** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

