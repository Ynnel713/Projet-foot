# L76: Gestes techniques et choix du geste

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** passement, petit pont ; choix du geste et validation du dribble.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L76` ») :

- **`v2-realisme/04m`** (P2, 2 h 40 ; change le jeu, série avant/après à part) : Duel un contre un : les gestes techniques (passement, petit pont, roulette, double contact). Fichier : `.scratch/v2-realisme/issues/04m-gestes-techniques.md`.
  - What to build : une famille de gestes techniques du porteur face à un défenseur proche, chacun avec sa situation et son effet : - **passement de jambes** : déséquilibre le défenseur d'un côté (décalage latéral temporaire) avant un contournement ; - **petit pont** : le ballon passe entre les jambes d'un défenseur de face et immobile ou presque ; le porteur le reprend derrière lui (ballon libre entre deux touches, 04f) ; - **roulette** : pivot qui met le corps entre le défenseur et le ballon en changeant de direction, au contact (lien avec la protection, 04i) ; - **double contact** : déplacement latéral court du ballon qui sort de la portée du tacle. Gain plus grand qu'un dribble simple s'il réussit, perte plus probable s'il rate (geste difficile). Gestes tracés et affichés.
- **`v2-realisme/04n`** (P2, 2 h 30 ; change le jeu, série avant/après à part) : Choix du geste de dribble selon la situation, et validation de la variété. Fichier : `.scratch/v2-realisme/issues/04n-choix-du-geste-et-variete-du-dribble.md`.
  - What to build : un seul endroit où le porteur face à un défenseur choisit son geste, dans la monnaie commune de la décision (`decision.py`, ticket 33) : chaque geste ouvert par la situation (distance et orientation du défenseur, espace latéral, vitesse relative, pression, position sur le terrain) reçoit sa valeur (chance de réussite, gain, coût de la perte) ; le porteur prend celui qu'il croit le meilleur, avec l'erreur de perception de Decisions, le goût du risque de Flair (`v2-attributs-contextes/05`) et les gestes préférés en penchants de fréquence (« Knocks Ball Past Opponent », « Tries Tricks », « Cuts Inside », « Likes To Beat Opponent Repeatedly », « Moves Ball To Left/Right Foot Before Dribble Attempt », ticket 05). Puis la **validation de la variété** : répartition des gestes par match, réussite et issue par geste, profils 99 / 11 de Dribbling, Flair et Technique, comparés aux repères réels […]

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L14`, `L17`, `L18`, `L19`, `L21`, `L24`, `L25`, `L75` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L77`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/04m` | 2 h 40 |
| `v2-realisme/04n` | 2 h 30 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **4 h 50** |

Confiance : faible. Lot au-delà de 4 h (seuil de `CLAUDE.md`) : découpage à examiner au lancement, et obligatoire si le diff de code moteur dépasse 400 lignes. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments


**Note du 07/12/2026 (analyse du L18, suggestion du propriétaire) :** grand pont (« Knocks Ball Past Opponent ») pénalisé près de la ligne de touche (espace pour récupérer le ballon) ; profils distincts : ailier agile, attaquant puissant, défenseur rapide.

**Note du 07/12/2026 (réserve A1 de l'expert au `L18b`, acceptée par le propriétaire) :** réussite des contournements 73 % (repère 37 à 56 %) avec 8,3 tentatives par équipe et par match ; le gain du geste ne compte que le point visé, pas l'espace derrière le défenseur. Critère chiffré à tenir : réussite entre 37 et 56 % et au moins 10 tentatives par équipe et par match (100 matchs).

**Note du 07/12/2026 (lot `L19`) :** le crochet (`04h`) a le même biais que le contournement : 69 % de réussite, gain sous-évalué (seul le point visé, 3 m de côté, compte, pas la ligne de passe ou de tir qu'il ouvre). La valeur des gestes du duel est à reprendre ensemble ici.
