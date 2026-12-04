# L06: Défense préventive, appels en arc, validation de l'occupation

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** un défenseur de plus que les attaquants ; appels en arc et temporisés ; validation (mesure).

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L06` ») :

- **`v2-realisme/09g`** (P1, 2 h ; change le jeu, série avant/après à part) : Défense préventive : un défenseur de plus que les attaquants restés haut. Fichier : `.scratch/v2-realisme/issues/09g-defense-preventive-plus-un.md`.
  - What to build : En possession, le nombre de joueurs gardés derrière le ballon est le nombre d'attaquants adverses restés haut plus un (borne validée), choisis parmi les rôles défensifs ; ils tiennent une position qui couvre ces attaquants (côté but). Teamwork garde son rôle (l'indiscipliné monte quand même).
- **`v2-realisme/09i`** (P1, 1 h 45 ; change le jeu, série avant/après à part) : Appels en arc et appels temporisés. Fichier : `.scratch/v2-realisme/issues/09i-appels-en-arc-et-temporises.md`.
  - What to build : Course en deux temps : arc parallèle à la ligne tant que le porteur n'est pas prêt à passer (lu sur son orientation, 07e, et son temps avant la passe), puis plongée au moment où il peut jouer. Off the Ball règle le timing (rayon existant) ; le changement de rythme vient de l'accélération déjà modélisée.
- **`v2-realisme/09h`** (P1, 1 h 15 ; sans effet sur le jeu (mesure, outil ou structure)) : Validation de l'occupation tactique. Fichier : `.scratch/v2-realisme/issues/09h-validation-de-l-occupation.md`.
  - What to build : Rapport sur 50 matchs : occupation des couloirs, demi-espaces, écarts entre lignes, défense préventive, attaquant resté haut ; comparaison à la référence du 09a.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L01`, `L04`, `L05`, `L23` (dépendances des tickets fusionnés, ramenées aux lots) ; `L23` : la validation de l'occupation (`09h`) attend le plafond d'engagement (`28b`), seul lien vers un lot de numéro plus grand.

**Bloque :** `L09`, `L47`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/09g` | 2 h |
| `v2-realisme/09i` | 1 h 45 |
| `v2-realisme/09h` | 1 h 15 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **4 h 20** |

Confiance : moyenne. Lot au-delà de 4 h (seuil de `CLAUDE.md`) : découpage à examiner au lancement, et obligatoire si le diff de code moteur dépasse 400 lignes. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

