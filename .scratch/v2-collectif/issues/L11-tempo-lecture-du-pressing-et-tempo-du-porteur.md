# L11: Tempo : lecture du pressing et tempo du porteur

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** jouer avant la pression après contrôle ; temporiser ou accélérer.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L11` ») :

- **`v2-collectif/15b3`** (P2, 2 h 25 ; change le jeu, série avant/après à part) : Lecture du pressing et délai après contrôle (jouer avant le presseur, ou l'attendre). Fichier : `.scratch/v2-collectif/issues/15b3-lecture-du-pressing-et-delai-apres-controle.md`.
  - What to build : en construction sous pressing, un porteur qui lit le pressing (contexte « lecture du pressing », 15b1, même tirage) règle son délai après contrôle : il décide plus tôt s'il voit une passe à jouer avant que le presseur ferme la ligne, ou garde le délai pour fixer le presseur quand l'espace qu'il couvre s'ouvrira à son arrivée. Le délai du 31b reste la règle hors de ce cas.
- **`v2-realisme/34`** (P2, 2 h 20 ; change le jeu, série avant/après à part) : Tempo du porteur : temporiser ou accélérer selon l'état du jeu. Fichier : `.scratch/v2-realisme/issues/34-tempo-du-porteur.md`.
  - What to build : - **Calmer le jeu** : quand son équipe est mal placée derrière le ballon (lignes étirées, peu de joueurs derrière le ballon, transition adverse dangereuse en cas de perte), garder le ballon, le protéger (`v2-realisme/04i`) et orienter le corps vaut plus qu'une passe forcée : la valeur d'une perte y est déjà plus chère (`danger.loss_cost`), ce ticket ajoute ce qu'une seconde de plus rapporte (équipe qui se replace), dans la monnaie commune. - **Casser le rythme** : quand un espace s'ouvre entre les lignes ou qu'un partenaire attaque le dos adverse, il joue plus tôt (délai raccourci, prise de balle orientée), sur ce qu'il perçoit. - **Contexte du match** (temps forts et faibles, score, fin de match) : relève du style d'équipe (`v2-realisme/13f`, tempo de la consigne) et de l'adaptation au score (`v2-collectif/21`) ; ce ticket fournit le mécanisme individuel qu'ils modulent. Le cas de la […]

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** aucun lot ouvert (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L12`, `L41`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-collectif/15b3` | 2 h 25 |
| `v2-realisme/34` | 2 h 20 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **4 h 25** |

Confiance : moyenne. Lot au-delà de 4 h (seuil de `CLAUDE.md`) : découpage à examiner au lancement, et obligatoire si le diff de code moteur dépasse 400 lignes. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

