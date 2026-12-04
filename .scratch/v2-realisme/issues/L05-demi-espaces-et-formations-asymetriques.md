# L05: Demi-espaces et formations asymétriques

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** demi-espaces selon le rôle ; formations asymétriques.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L05` ») :

- **`v2-realisme/09c`** (P1, 1 h 40 ; change le jeu, série avant/après à part) : Occuper les demi-espaces selon le rôle. Fichier : `.scratch/v2-realisme/issues/09c-demi-espaces-par-role.md`.
  - What to build : Les rôles « relayeur », « meneur » et « ailier intérieur » (02c) cherchent leur espace d'abord dans leur demi-espace ; les autres rôles gardent leur logique.
- **`v2-realisme/09d`** (P1, 1 h 30 ; change le jeu, série avant/après à part) : Formations asymétriques. Fichier : `.scratch/v2-realisme/issues/09d-asymetrie-des-roles.md`.
  - What to build : Permettre deux rôles différents au même poste de part et d'autre (par exemple latéral gauche offensif, droit défensif), lus depuis la composition (repli : rôle par défaut). Positions moyennes asymétriques en conséquence.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L04` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L06`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/09c` | 1 h 40 |
| `v2-realisme/09d` | 1 h 30 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **2 h 50** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

