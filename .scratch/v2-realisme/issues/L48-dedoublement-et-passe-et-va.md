# L48: Dédoublement et passe et va

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** dédoublement du latéral ; une-deux.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L48` ») :

- **`v2-realisme/25i`** (P1, 2 h 15 ; change le jeu, série avant/après à part) : Dédoublement du latéral. Fichier : `.scratch/v2-realisme/issues/25i-dedoublement-du-lateral.md`.
  - What to build : Quand l'ailier (ou le joueur du couloir extérieur) a le ballon ou le reçoit, fixé par un défenseur, le latéral du même côté peut partir à l'extérieur de lui, dans son dos, vers la ligne de fond ; le porteur voit cette option (passe dans la course) et peut la jouer, ou rentrer dans l'axe avec le défenseur fixé. Le latéral qui monte est compensé (défense préventive, `09g` ; compensation, `25f`). Mesure : dédoublements par match, part servis, centres et entrées dans la surface qui en suivent.
- **`v2-realisme/31a`** (P1, 2 h 45 ; change le jeu, série avant/après à part) : Passe et va : le passeur repart dans l'espace libéré (une-deux). Fichier : `.scratch/v2-realisme/issues/31a-passe-et-va.md`.
  - What to build : 1. **Décider de repartir.** Au moment où il choisit une passe courte (longueur au plus une borne validée), le passeur décide aussi s'il enchaîne une course vers l'avant, dans l'espace qu'il vient de libérer ou derrière son vis-à-vis. La chance croît avec Off the Ball. Elle est plus forte quand son marqueur est attiré par le ballon ou par le receveur (perception du 08a et du 08b, pas de vue omnisciente). Pas de course si elle le met hors-jeu à coup sûr (respect de la ligne, `offside.py`, Off the Ball déjà lu). 2. **La course.** Le point visé est choisi en même temps que la passe ; le passeur part au tick qui suit, vers ce point choisi parmi les espaces candidats (`25a`), devant le ballon, d'où une passe du receveur réussit au moins à `OPEN_LANE_PROBABILITY` (0,7, ticket 06). Pendant la course, il compte comme appelant prioritaire, au même rang que la suite d'un plan de passe […]

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L04` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L49`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** première moitié close sans code le 30/12/2026 (`L48a`) ; dédoublement à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/25i` | 2 h 15 |
| `v2-realisme/31a` | 2 h 45 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **4 h 40** |

Confiance : moyenne. Lot au-delà de 4 h (seuil de `CLAUDE.md`) : découpage à examiner au lancement, et obligatoire si le diff de code moteur dépasse 400 lignes. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

- 29/12/2026 (DEC-332, propriétaire : « A ») : `L45` clos sans code, ce lot ne l'attend plus et part de la grille d'espaces actuelle ; les espaces candidats du `25a` cités ici n'existeront pas.
- 28/12/2026 (DEC-321, demande du propriétaire : « Bref le coeur du football, le jeu, les combinaisons, les passes, le chantier le plus important ») : l'ailier fixe, le latéral passe, retour possible à l'ailier.
- 30/12/2026, `L190f` (DEC-348) : à porter ici. (1) Rendre le ballon au passeur : exclu de la règle du `L190f` parce que le passeur y est jugé immobile ; à traiter avec sa course. (2) D-140 : zone saturée, receveur sans adversaire à 5 m, + 1,0 point [− 0,4 ; + 2,6] de pertes contre 3,0 dans `SATURATED_EXTRA_LOSS_PASS` ; retrait à proposer à part, avec son propre contrat. (3) D-59 à relire.
- 30/12/2026, `L48a` (DEC-351, DEC-352) : première moitié (`31a`) close sans code ; le passeur avance déjà autant que le vrai, ses partenaires montent trop (D-143, porteur `L27`). Reste à ce lot : le dédoublement (`25i`), à sa place dans l'ordre de la DEC-340. D-140 : aucun retrait proposé ici, porteur inchangé.
