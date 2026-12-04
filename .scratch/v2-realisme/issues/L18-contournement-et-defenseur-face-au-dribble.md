# L18: Contournement et défenseur face au dribble

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** contournement ; état du défenseur (élan, appuis, distance).

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L18` ») :

- **`v2-realisme/04g`** (P1, 2 h 05 ; change le jeu, série avant/après à part) : Duel un contre un : le contournement. Fichier : `.scratch/v2-realisme/issues/04g-duel-contournement.md`.
  - What to build : Face à un défenseur à portée, le porteur peut tenter de le contourner (passer à côté en accélérant) : réussite par Dribbling contre Tackling du défenseur, avec la vitesse relative et l'espace latéral disponible ; réussi, le défenseur est éliminé pour un temps ; raté, le ballon est perdu selon 04b.
- **`v2-realisme/04r`** (P1, 2 h ; change le jeu, série avant/après à part) : Le défenseur face au dribble : élan, appuis, distance et temps de réajustement. Fichier : `.scratch/v2-realisme/issues/04r-etat-du-defenseur-face-au-dribble.md`.
  - What to build : une seule lecture, et un seul état, partagés par tous les gestes du duel : - **vulnérabilité du défenseur au moment du geste** : distance au porteur (trop près : il se fait passer ; bonne distance : il voit venir), vitesse et direction de son élan par rapport à la direction du geste (lancé à pleine vitesse, ou ses appuis portés du mauvais côté, il est plus exposé au crochet et au changement de rythme ; campé à bonne distance, il l'est moins), orientation du corps (`07a`). Cette vulnérabilité entre dans la chance de réussite de chaque geste (`04g` à `04m`) et dans sa valeur au choix (`04n`), lue sur ce que le porteur perçoit (`08b`) ; - **défenseur battu** : un état unique « déséquilibré » (durée, direction) qui coupe un instant sa capacité de tacler et de repartir ; la suite **vient de la physique existante** (freinage, virage, rotation selon Agility), pas d'un délai fixe : un […]

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** aucun lot ouvert (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L19`, `L20`, `L24`, `L25`, `L66`, `L68`, `L76`, `L77`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/04g` | 2 h 05 |
| `v2-realisme/04r` | 2 h |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 45** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

