# L183: Bloc trop loin derrière le pressing d'équipe — diagnostic profondeur / largeur, puis correctif tiré du résultat (lot porteur de D-36)

**Status:** à faire ; phase 2 (défense), **en tête de la phase 2, avant les autres lots** (décision écrite du propriétaire du 19/12/2026, citée ci-dessous : dérogation à la règle 2 du `L136`, valable pour ce seul lot, règle 3) ; lot porteur de D-36 (DEC-161, DEC-163) ; **étape 1 : diagnostic, mesure seule** (aucun fichier de `v2engine/`) ; **aucun code avant son résultat** ; étape 2 (correctif) créée à partir du résultat (DEC-108 point 1 : le ticket du correctif ne se crée qu'avec le résultat du diagnostic). Créé à la reprise, sur décision du propriétaire du 19/12/2026.

**Décision du propriétaire (19/12/2026, DEC-163) :** « Prochaine étape pressing : créer à la reprise le lot de phase 2 porteur de D-36, avant les autres lots de phase 2, commençant par un diagnostic mesure seule — décomposer le retard de 1,5 s en profondeur et largeur, hypothèse écrite avant la série ; aucun code avant ce résultat, correctif tiré du résultat, jamais de distance fixe. Créer ensuite le lot porteur de D-37/D-35 (cycle de vie du pressing), après le correctif D-36, avant la porte 2, commençant par diagnostic. Vérifier que D-36 et D-37/D-35 ont un porteur nommé dans DETTES.md. L174 reste en phase 5 ; L175 et L176 retirés. »

**Origine :** D-36 (`docs/DETTES.md`), requalifiée au `L182` (DEC-161) : « le bloc est trop loin derrière le pressing (profondeur ou largeur à établir) » ; réserve A1 de l'expert au `L182`, acceptée par le propriétaire (« Reformuler et conditionner (Recommandé) ») : le lot commence, avant tout code, par décomposer le retard du disponible du bloc le plus rapide en profondeur et en largeur, et choisit son levier sur ce résultat. Mesure de départ (`L182`, 100 matchs, PC, `.scratch/v2-realisme/mesures/L182-sonde-100.log` et `L182-sonde-100-analyse.log`) : pendant le pressing d'équipe en moitié adverse, 39 319 échantillons non couverts ; 6,45 joueurs du bloc libres par échantillon, aucun ne marque un receveur proche ; un disponible à temps dans 1,1 % [1,0 ; 1,3] ; disponible du bloc le plus rapide 2,81 s en médiane (temps vers le point de couverture + délai de réaction) contre 1,26 s pour le porteur : retard 1,12 / 1,53 / 1,97 s (quartiles), 0,57 / 0,97 / 1,40 s sans délai de réaction.

**Ce que fera le joueur (après le correctif, s'il est créé) :** quand l'équipe presse haut, la deuxième ligne accompagne le pressing (en hauteur, en coulissant vers le ballon, ou les deux, selon le diagnostic) et un partenaire peut venir couvrir le presseur avant que le porteur ne le dépasse, sans lâcher un adversaire proche. À l'écran : le presseur n'est plus seul ; un dribble ou une passe dans son dos trouve un deuxième défenseur.

## Étape 1 — Diagnostic (mesure seule)

**Question actionnable :** le retard du disponible du bloc le plus rapide sur le point de couverture (environ 1,5 s en médiane) vient-il surtout de la **profondeur** (bloc trop bas, sur l'axe porteur → but défendu) ou de la **largeur** (bloc mal décalé vers le ballon, perpendiculairement à cet axe) ?

**Mesure (sonde du `L182` étendue aux positions, `l182_sonde_disponibles.py` ; moteur de `main` au lancement, graines 0 à 99, PC, 18 processus, environ 12 min) :** à chaque échantillon pressé non couvert, porteur dans la moitié adverse, pressing d'équipe actif (unité, point de couverture P et échéance T du `L182`, DEC-160) : pour le disponible du bloc le plus rapide (et, en ligne de sensibilité, pour chaque joueur du bloc), décomposition de son écart à P en composante de profondeur (le long de l'axe porteur → but défendu) et composante de largeur (perpendiculaire), et part du retard due à chacune. La définition exacte de cette part (par exemple : retard qui resterait si l'une des deux composantes était nulle, temps d'arrivée commun du `L163`) est fixée au lancement avec Fred, **avant la série**, et écrite dans une section « Lancement ».

**Hypothèse écrite avant la série (DEC-108 point 3) :** le retard vient surtout de la **profondeur** : pendant le pressing d'équipe, la ligne du bloc reste à sa hauteur de référence au lieu de monter avec le presseur ; la largeur (coulissement côté ballon, déjà modélisé par `bloc`) pèse moins.

**Règle de décision (déclarée avant la série ; seuils de lecture, pas des constantes du moteur) :**
- **profondeur dominante** (part du retard due à la profondeur ≥ 2/3, intervalle à 95 % par grappes au-dessus de 1/2) : étape 2 = correctif de la **hauteur du bloc pendant le pressing d'équipe**, dans la couche existante « Revenir à sa place, sans ballon » (`bloc.reference`, registre des couches) ;
- **largeur dominante** (part due à la profondeur ≤ 1/3, intervalle sous 1/2) : étape 2 = correctif du **coulissement côté ballon pendant le pressing d'équipe**, dans la même couche ;
- **mixte** (entre les deux) : étape 2 = correctif de la référence du bloc pendant le pressing d'équipe sur ses deux composantes, dans la même couche, ou retour au propriétaire si l'avis de Fred le juge nécessaire ;
- **retard non expliqué par la position** (la décomposition laisse la majeure partie du retard au délai de réaction ou à la vitesse, hors de toute composante de position) : pas de correctif de position ; clôture en dette nommée (D-36 reformulée), retour au propriétaire.

**Classification :** mesure seule. **Critère d'arrêt de l'étape 1 :** règle appliquée, étape 2 décrite (levier, couche, attributs) ou D-36 reformulée.

## Étape 2 — Correctif (créé à partir du résultat de l'étape 1)

**Garde-fous écrits dès maintenant (binding) :**
- **jamais de distance fixe** (décision du propriétaire du 19/12/2026) : la hauteur ou le décalage du bloc pendant le pressing se déduit des temps d'arrivée (élan, montée en vitesse, énergie, `L163`) et du délai de réaction, tirés des attributs (Pace, Acceleration, Anticipation par `arrival_time_s` et `reaction_delay_s` seulement, sans seconde lecture : R1, `docs/CARTE_ATTRIBUTS_V2.md`) ; aucune marge « bloc + N m » ;
- **une couche par comportement** : le correctif agit dans la couche « Revenir à sa place, sans ballon » (`bloc.reference`), pas dans un modificateur à part (`docs/REGISTRE_COUCHES_V2.md`, mis à jour) ;
- **aucun rôle prélevé sur un marqueur** (leçon du `L173`, DEC-157) : la couverture naît de la position du bloc, pas d'un rôle ajouté au pressing ;
- test de légitimité au contrat (`docs/AUTHORED_RULES.md`, section 2) ; toute constante produit proposée au propriétaire avant d'être codée ;
- gardes : couverture du presseur (moitié adverse, pendant le pressing) en garde dure « ne baisse pas » et critère principal à la hausse ; receveurs proches marqués (K6 du `L173`) « ne baisse pas » ; profondeur laissée dans le dos de la dernière ligne et courses dans le dos surveillées ; batterie de non-dégradation (12 indicateurs, DEC-155) ; témoins obligatoires (règle 4 du `L136`) : buts, tirs, face-à-face, jamais une cible.
- **Critère d'arrêt de D-36 (mesure, pas règle, DEC-161)** : part des échantillons non couverts avec un disponible du bloc à temps (ligne principale du `L182`), relevée avant et après.

**Classification attendue de l'étape 2 :** systémique (cause : position collective du bloc pendant le pressing d'équipe) ; attend la porte 2 (`L54`).

**Blocked by :** `L182` (livré). **Bloque :** `L184` (cycle de vie du pressing d'équipe, mesuré après ce correctif) ; porte 2 (`L54`).

## Estimation

Étape 1 : 2 h de travail effectif (contrat et définitions avec Fred 25 min, extension de la sonde aux positions 40 min, lecture et règle 25 min, clôture allégée 30 min). Confiance : moyenne. Machine à part : sonde de 100 matchs, environ 12 min. Étape 2 : estimée à sa création, à partir du résultat (comptée 2 h dans le tableau tant qu'elle n'est pas estimée).

## Comments

- 19/12/2026, Claude : créé sur décision du propriétaire du 19/12/2026 (DEC-163), en tête de la phase 2 ; porteur de D-36.
