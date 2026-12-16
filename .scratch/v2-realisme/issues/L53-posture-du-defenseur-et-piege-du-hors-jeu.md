# L53: Posture du défenseur et piège du hors-jeu

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** voir ballon et adversaire ; monter la ligne au bon moment.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L53` ») :

- **`v2-realisme/08g`** (P2, 1 h 45 ; change le jeu, série avant/après à part) : Posture du défenseur : voir à la fois le ballon et son adversaire. Fichier : `.scratch/v2-realisme/issues/08g-posture-du-defenseur.md`.
  - What to build : un défenseur qui marque ou tient sa zone près de sa dernière ligne oriente son corps de trois-quarts, entre le ballon et l'adversaire ou la zone qu'il surveille, tant que les deux tiennent dans son cône (`08a`) ; sinon il garde le ballon devant lui (comme aujourd'hui) et compte sur ses scans. Effets par la mécanique existante : l'attaquant dans le cône est perçu sans attendre un scan (`08b`), et la rotation pour suivre un appel dans le dos est plus courte (`07a`, `07f`), sans bonus de réaction. Mal orienté (pris de court, lancé dans une autre direction), il réagit en retard, ce qui existe déjà.
- **`v2-realisme/09k`** (P2, 2 h 05 ; change le jeu, série avant/après à part) : Montée de la ligne au bon moment : le piège du hors-jeu joué avec discernement. Fichier : `.scratch/v2-realisme/issues/09k-montee-de-ligne-au-signal.md`.
  - What to build : - **Signaux de montée** : ballon joué en retrait, porteur dos au but ou pressé au point de ne pas pouvoir jouer long : la ligne monte d'un pas (montée franche, pas un glissement), avant le départ de la passe suivante. - **Signaux d'arrêt** : passeur libre, face au jeu, avec un attaquant lancé ou un appel en cours : la ligne ne monte plus, voire recule (le `CUSHION_RUN_M` existant pour la vitesse) ; monter alors est l'erreur « suicidaire » du réel. - **Après le départ du ballon** : plus de montée (le hors-jeu se juge au départ) ; un défenseur qui monte encore ou traîne derrière est mesuré (« couvre l'attaquant »). - Discipline : le retard de chacun reste celui de Teamwork (existant) ; les signaux sont lus sur ce que perçoivent les défenseurs (`08e`), la posture du `08g` aide à voir l'appel.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** aucun lot ouvert (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L54`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/08g` | 1 h 45 |
| `v2-realisme/09k` | 2 h 05 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 30** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments
- 16/12/2026, Claude : lot ouvert (branche `claude/v2-realisme-L53`, depuis `134ad37`) ; diagnostic `L53a` créé en tête (`L53a-diagnostic-posture-et-montee-de-ligne.md`, contrat DEC-064, validé par le propriétaire : « Oui, je valide le contrat ») ; correctifs `L53b` (posture) puis `L53c` (montée au signal) créés selon ses mesures.
- 16/12/2026, Claude : diagnostic `L53a` fait (implémenté, en attente de clôture) : `L53b` (posture de trois-quarts) et `L53c` (pas de montée de la ligne pendant le vol d'une passe adverse, `09k` réduit) créés ; signaux de montée de l'ancien `09k` non repris (limites validées ; décision du propriétaire du 16/12/2026 : « Oui, je suis Fred ») ; marquage qui laisse l'attaquant en jeu (27 % des cas) relevé pour la phase 2.

