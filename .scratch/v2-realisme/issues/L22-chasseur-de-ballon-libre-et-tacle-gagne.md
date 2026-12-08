# L22: Chasseur de ballon libre et tacle gagné

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** chasseur désigné stable ; possession propre ou ballon dévié après un tacle.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L22` ») :

- **`v2-realisme/11l`** (P1, 1 h 40 ; change le jeu, série avant/après à part) : Chasseur désigné stable sur ballon libre. Fichier : `.scratch/v2-realisme/issues/11l-chasseur-designe-stable.md`.
  - What to build : Désigner le chasseur de champ par le **temps d'arrivée au point du ballon** (pas la distance), avec une **marge de maintien** : le chasseur en place le reste tant qu'un coéquipier n'arrive pas nettement avant lui. Plan accepté par le propriétaire le 15/11/2026 (réserve A1 du 11g, « Accepter, mesurer au 11k »).
- **`v2-realisme/11u`** (P1, 1 h 40 ; change le jeu, série avant/après à part) : Tacle gagné : possession propre ou ballon dévié. Fichier : `.scratch/v2-realisme/issues/11u-tacle-gagne-ballon-devie.md`.
  - What to build : l'issue d'un tacle gagné se partage entre **possession propre** (comme aujourd'hui) et **ballon touché, pas maîtrisé** : il part selon la déviation au contact (05d), à une vitesse et dans une direction qui dépendent de l'angle d'approche (11d) et du type de tacle (debout, glissé du 04j). Le ballon libre se dispute normalement (chasseur du 11l, duel au sol du 11t). Tackling relève la part de possession propre (« récupère proprement » selon la carte), sans changer la chance de gagner le ballon.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L19` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L23`, `L24`, `L26`, `L57`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/11l` | 1 h 40 |
| `v2-realisme/11u` | 1 h 40 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

**08/12/2026, constat du `v2-collectif/L40a`.** Le ballon sort trop peu (100 matchs, PC : 7,5 touches, 4,5 corners par match, contre environ 40 à 45 et 10 en réalité). Le tacle gagné toujours en possession propre, ballon arrêté, en est une cause (`11u`). Mesurer touches et corners avant et après ce lot ; l'interception déviée et le dégagement du pied suivent au `L93`.
