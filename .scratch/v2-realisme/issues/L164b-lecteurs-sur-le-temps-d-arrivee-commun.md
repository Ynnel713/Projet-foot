# L164b: Lecteurs de la défense et du receveur sur le temps d'arrivée commun

**Status:** à faire (21/12/2026) ; phase 2 (défense), rang du `L164` ; créé à la clôture du `L164a` (H1 positive), DEC-207 et DEC-209 (décision du propriétaire du 21/12/2026 : « Dette au L164c, L164b maintenant (Recommandé) »).

**Origine :** `L164a` (diagnostic, 100 matchs, PC) : sous la loi réelle (`movement.time_to_reach_s`), 63,1 % des adversaires aujourd'hui éligibles à la lecture d'une passe ne le seraient plus ; 64,7 % des points de rencontre bougent de plus de 1 m ; 10,3 % des attaquants aériens « à temps » ne le seraient plus ; l'estimation actuelle (distance / vitesse de pointe) se croit en avance de 0,68 s en médiane (lecture), 0,39 s (rencontre), 0,31 s (aérien) sur la référence physique ; `time_to_reach_s` : 0,00 à 0,03 s.

**Blocked by :** `L164a` (livré). **Bloque :** `L164c`, puis la porte 2 (`L54`).

**Ce que fera le joueur :** un défenseur arrêté ou mal orienté ne se croit plus capable de couper une passe qu'il n'atteindrait pas : il faut lancer sa course (Acceleration), et sa réserve d'énergie compte ; le receveur et l'attaquant d'un ballon aérien visent le point qu'ils peuvent vraiment atteindre.

**What to build :** `anticipation.pass_readers`, `anticipation.meeting_point`, `anticipation.aerial_attack` et `occasion._arrival_s` (instrument) sur `movement.time_to_reach_s`, `delay_s = 0` (pas de délai selon Anticipation dans `pass_readers`, qui la lit déjà par le tirage de lecture : DEC-207) ; côté ballon de `pass_readers` (ballon supposé à vitesse constante) : **règle de décision écrite au contrat, avant le code** (réserve A1 de l'expert au `L164a`, acceptée par le propriétaire le 21/12/2026 : « Accepter A1 (Recommandé) ») : les deux corrections ensemble (joueur réel et ballon freiné), ou la seule correction du joueur après une question préalable au propriétaire ; repère du `L164a` : une fois le joueur corrigé, le ballon freiné réadmet 18,4 points des éligibles actuels (lecteurs perdus 63,1 % avec le joueur seul, 44,7 % avec les deux, `L164a-analyse.log`) ; avec le joueur actuel, il n'en réadmet que 5,9 % (chiffre à ne pas utiliser pour cette décision) ; `TOUCH_M` gardé ; aucune constante nouvelle ; registre des couches à jour.

**Classification :** systémique (la cause est la loi du temps d'arrivée, lue par plusieurs couches) ; ne fusionne pas avant la porte 2. **Critère d'arrêt :** posé avant la série (contrat au lancement).

## Contrat à écrire au lancement, avant le code

- Côté ballon de `pass_readers` : règle tranchée avant le code (voir « What to build », réserve A1 du `L164a`), avec Fred si aucune règle écrite ne la tranche.
- Critères déclarés avant la série (`bench_series --comparer --criteres`) : D-21, réussite des passes au sol frôlées par un seul adversaire (instrument du `L99`) qui se rapproche du réel (0,750 à 0,801 ; base du `L164a` : non perdue 0,585) ; ballons libres disputés et course au-dessus de 19,8 km/h des DC et MDC dans la bande DEC-155 contre le candidat de la porte 1 (`L142-cand-banc-100.json` ; base du `L164a` : + 0,4 %, − 1,9 %, − 2,3 %) ; batterie des 12 indicateurs ; témoins buts, tirs, face-à-face, réceptions, duels aériens (règle 4) ; durée d'un match au plus + 5 %.
- Tests : joueur arrêté à 3 m non lecteur là où l'ancien critère l'admettait ; scène d'interception ; « attribut 99 contre 11 » pour Acceleration.
- **Remesure conditionnelle** (DEC-209) : si le `L164c` change la loi commune (dette D-54, virage et freinage), les lecteurs du `L164b` sont remesurés.

## Acceptance criteria

- [ ] Critères chiffrés posés avant la série (comportements, pas volumes ; témoins de la règle 4)
- [ ] Une seule grandeur de temps d'arrivée pour ces lecteurs ; registre des couches à jour
- [ ] Une série avant/après (100 matchs, PC) ; déterminisme, suite complète, durée réelle relevée

## Estimation

≈ 3 h (analyse 30 min, développement 45 min, tests 45 min, série et intégration 60 min), confiance moyenne (Fred, DEC-207). Machine à part : une série de 100 matchs (sonde du `L99` en plus), suite complète.

## Comments

- 21/12/2026, Claude : créé à la clôture du `L164a` (DEC-209).
