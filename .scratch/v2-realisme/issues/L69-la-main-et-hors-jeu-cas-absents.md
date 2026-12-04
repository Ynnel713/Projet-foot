# L69: La main et hors-jeu, cas absents

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** loi 12 (main) ; rebond après un tir, déviation (loi 11).

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L69` ») :

- **`v2-realisme/21d`** (P2, 2 h ; change le jeu, série avant/après à part) : La main (loi 12). Fichier : `.scratch/v2-realisme/issues/21d-la-main.md`.
  - What to build : Le ballon peut toucher un bras selon sa hauteur et la position du corps (orientation 07a). Sanction selon la loi 12 : bras qui agrandit le corps ou au-dessus de l'épaule, sauf ballon joué par soi-même ou dévié de tout près ; main d'un attaquant juste avant un but : but refusé. Main dans la surface : penalty. Fait et décision séparés (21a).
- **`v2-realisme/21i`** (P1, 2 h ; change le jeu, série avant/après à part) : Hors-jeu : rebond après un tir, déviation contre jeu volontaire, gêne d'un adversaire. Fichier : `.scratch/v2-realisme/issues/21i-hors-jeu-cas-de-la-loi-11-absents.md`.
  - What to build : Loi 11 complète pour ce qui existe dans le moteur : (1) le jugement est aussi pris au départ d'un tir ; le signalement survit à un arrêt, à un poteau et à une déviation, et tombe sur un jeu volontaire d'un adversaire (passe, dégagement, contrôle ; jamais un arrêt volontaire, par le gardien ou un autre joueur) ; (2) « jeu volontaire » et « déviation » sont lus dans le journal des événements (19b) ; (3) gêne d'un adversaire : un attaquant signalé, sur la ligne de vue du gardien au tir (à moins d'une distance à proposer) ou qui dispute le ballon à un défenseur, est sanctionné ; (4) l'assistant juge ces cas comme les autres (21a). La sanction est un coup franc indirect (16h).

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L63`, `L65` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L80`, `L89` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/21d` | 2 h |
| `v2-realisme/21i` | 2 h |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 40** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

