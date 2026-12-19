# L183b: Place de référence du bloc pendant le pressing d'équipe, en hauteur et en coulissement (correctif de D-36, étape 2 du `L183`)

**Status:** à faire ; phase 2 (défense), à la suite du `L183` (étape 2 de ce lot, même dérogation : en tête de la phase 2, décision écrite du propriétaire du 19/12/2026, DEC-163, valable pour ce lot, règle 3) ; lot porteur de D-36 ; **code moteur** ; créé le 19/12/2026 à la clôture de l'étape 1 du `L183`, à partir de son résultat (règle à quatre issues écrite avant la série, issue « mixte » ; avis de Fred niveau 1, DEC-165 ; DEC-108 point 1).

**Origine :** `L183`, étape 1 (100 matchs, PC, sonde neutre, `.scratch/v2-realisme/mesures/L183-sonde-100.log`) : pendant le pressing d'équipe en moitié adverse, sur les échantillons non couverts, le temps de course du disponible du bloc le plus rapide vers le point de couverture se partage entre profondeur 55,4 % [55,0 ; 55,8] et largeur (issue « mixte », même classe sur les axes du terrain : 55,2 %) ; le retard est entièrement résorbable par la position (ρ = 100 %) ; profondeur dans le sens « trop bas » (σ = 87,4 %) ; **la place de référence du bloc est 10,4 m sous le point de couverture** sur l'axe porteur → but (médiane) et le joueur est déjà 2,5 m au-dessus d'elle : le défaut vient de la référence, pas d'un retard du joueur sur elle.

**Ce que fera le joueur :** quand l'équipe presse haut, les joueurs du bloc visent une place plus proche du presseur, à la fois plus haut et décalée vers le ballon, de sorte qu'un partenaire puisse venir couvrir le presseur avant que le porteur ne le dépasse, sans lâcher un adversaire proche. À l'écran : le presseur n'est plus seul ; un dribble ou une passe dans son dos trouve un deuxième défenseur.

**Levier (contour de Fred, DEC-165 ; modèle exact fixé au lancement, avec Fred, avant le code) :** pendant le pressing d'équipe, la référence du bloc (`bloc.reference`, couche « Revenir à sa place, sans ballon ») se rapproche du point de couverture. Recommandation de Fred : tant qu'aucun joueur libre du bloc n'est à temps (`arrival_time_s` + `reaction_delay_s` ≤ temps du porteur vers le point), le bloc se déplace d'un seul mouvement, en hauteur et en coulissement, du minimum qui en rend un à temps ; ce mouvement est borné côté profondeur par une contrainte de temps du même type (la dernière ligne ne laisse pas dans son dos un espace qu'un attaquant atteindrait avant elle). Une option qui demande une constante passe au propriétaire avant d'être codée.

**Attributs :** Pace, Acceleration et énergie, lus seulement par `arrival_time_s` ; Anticipation, lue seulement par `reaction_delay_s` ; aucune lecture nouvelle (R1, `docs/CARTE_ATTRIBUTS_V2.md`).

**Diagnostic préalable, sur le code, avant tout développement :** identifier la couche qui place déjà le joueur 2,5 m au-dessus de sa référence pendant le pressing (erreur de Positioning, suivi, autre), pour ne pas empiler deux couches sur la même montée (`docs/REGISTRE_COUCHES_V2.md`).

**Garde-fous (repris du `L183`, binding) :**
- jamais de distance fixe (décision du propriétaire du 19/12/2026) : aucune marge « bloc + N m » ; la place se déduit des temps d'arrivée et du délai de réaction ;
- une couche par comportement : le correctif agit dans `bloc.reference`, pas dans un modificateur à part (registre des couches mis à jour) ;
- aucun rôle prélevé sur un marqueur (leçon du `L173`, DEC-157) ;
- test de légitimité au contrat (`docs/AUTHORED_RULES.md`, section 2) ; toute constante produit proposée au propriétaire avant d'être codée ;
- gardes : couverture du presseur (moitié adverse, pendant le pressing) en garde dure « ne baisse pas » et critère principal à la hausse ; receveurs proches marqués (K6 du `L173`) « ne baisse pas » ; profondeur laissée dans le dos de la dernière ligne et courses dans le dos surveillées ; batterie de non-dégradation (12 indicateurs, DEC-155) ; témoins obligatoires (règle 4 du `L136`) : buts, tirs, face-à-face, jamais une cible ;
- lignes rapportées ajoutées par Fred : longueur du bloc ; écart du joueur à sa référence (pour vérifier qu'on corrige la référence et pas le suivi).

**Points de vigilance de l'expert au `L183` (19/12/2026, à porter au contrat de `L183b`) :** (1) le levier est construit sur la mesure qui sert de critère d'arrêt (part « à temps ») : un témoin indépendant est exigé en plus (couverture du presseur ou récupération haute) ; (2) le bloc entier qui se déplace d'un seul mouvement : vérifier l'absence de synchronisation artificielle et d'oscillation de la référence d'un pas à l'autre (stabilité temporelle de la décision) ; (3) la lecture nouvelle de `arrival_time_s` dans `bloc.reference` est vérifiée contre R1 et le registre des couches ; (4) longueur du bloc et espace dans le dos de la dernière ligne (déjà aux gardes).

**Classification :** systémique (cause : position collective du bloc pendant le pressing d'équipe) ; attend la porte 2 (`L54`).

**Critère d'arrêt :** part des échantillons non couverts avec un disponible du bloc à temps (ligne principale du `L182`, base 1,1 % [1,0 ; 1,3]), sonde du `L183` rejouée (graines 0 à 99, PC) : en hausse, intervalle disjoint de la base ; aucune garde dure ne tombe ; sinon arrêt et retour au propriétaire, sans seconde version. Aucune valeur cible : D-36 reste une mesure, pas une règle (DEC-161).

**Blocked by :** `L183` (étape 1, livrée). **Bloque :** `L184` (cycle de vie du pressing d'équipe, mesuré après ce correctif) ; porte 2 (`L54`).

## Estimation

Environ 3 h 30 de travail effectif (avis de Fred, 19/12/2026) : analyse et diagnostic de couche 45 min, code 1 h 15, tests 45 min, clôture 45 min. Confiance : faible (modèle du levier fixé au lancement). Machine à part : séries de 100 matchs avant et après, plus la sonde, environ 35 min. Sous le seuil de 4 h : pas de découpage.

## Comments

- 19/12/2026, Claude : créé à la clôture de l'étape 1 du `L183` (issue « mixte » de sa règle, avis de Fred niveau 1, DEC-165).
