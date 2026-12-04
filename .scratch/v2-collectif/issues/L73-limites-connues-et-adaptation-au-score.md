# L73: Limites connues et adaptation au score

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** les joueurs connaissent leurs limites ; score, temps et fatigue.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L73` ») :

- **`v2-collectif/20`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Les joueurs connaissent leurs limites. Fichier : `.scratch/v2-collectif/issues/20-conscience-de-ses-limites.md`.
  - What to build : Un défenseur techniquement limité reconnaît qu'une passe risquée est inadaptée à la pression qu'il subit ; un joueur lent anticipe et évite de défendre dans de grands espaces ; un attaquant à faible Teamwork respecte moins les compensations ; une grande Vision avec de faibles Décisions voit la passe brillante et peut choisir l'option dangereuse ; un excellent dribbleur attire deux adversaires mais doit savoir lâcher le ballon. Tendances crédibles, jamais de seuils du type « en dessous de 40, jamais ».
- **`v2-collectif/21`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Adaptation au score, au temps et à la fatigue. Fichier : `.scratch/v2-collectif/issues/21-score-temps-fatigue.md`.
  - What to build : Une équipe qui mène à la 85e ne prend plus les mêmes risques qu'à 0-0 ; une équipe menée avance son bloc et envoie plus de joueurs dans la surface. La fatigue modifie aussi les choix et la capacité à répéter les efforts. Reprend Determination (garder l'intensité quand le score est défavorable), reportée du ticket socle 02.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L70`, `L72` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L74`, `L78`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-collectif/20` | non estimé (compté 2 h) |
| `v2-collectif/21` | non estimé (compté 2 h) |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 40** |

Confiance : faible. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

