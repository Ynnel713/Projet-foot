# L184: Cycle de vie du pressing d'équipe (déclenchement, relance, fin) — diagnostic, puis correctif tiré du résultat (lot porteur de D-37 et D-35)

**Status:** à faire ; phase 2 (défense), **après `L183b` (clos en mesure seule le 19/12/2026, partie correctif retirée sans code moteur, DEC-167), avant la porte 2 (`L54`)** (décision écrite du propriétaire du 19/12/2026, DEC-163) ; lot porteur du volet temps de D-37 et de D-35 (DEC-162) ; **étape 1 : diagnostic, mesure seule** (aucun fichier de `v2engine/`), sur le moteur de la branche de staging (aucun correctif de `L183b` : DEC-167) ; aucun code avant son résultat ; étape 2 (correctif) créée à partir du résultat (DEC-108 point 1). Créé à la reprise, sur décision du propriétaire du 19/12/2026.

**Décision du propriétaire (19/12/2026, DEC-163) :** « Créer ensuite le lot porteur de D-37/D-35 (cycle de vie du pressing), après le correctif D-36, avant la porte 2, commençant par diagnostic. »

**Origine :** D-37 (reformulée au `L175`, DEC-162 : « en nombre de joueurs, l'engagement est dans la cible ; l'excès soupçonné est dans le temps passé en pressing d'équipe, à diagnostiquer ») ; D-35 (sortie du pressing d'équipe par condition ; durée des épisodes) ; `L175` (palier d'entrée, 100 matchs, PC, `.scratch/v2-realisme/mesures/L175-palier-100.log`) : part réellement engagée 32,1 % [31,8 ; 32,4], pressing d'équipe actif avec porteur adverse 37,1 min par match (deux équipes) ; `L171` (DEC-133) : 237 épisodes par équipe et par match, 53,4 % des lancements pendant un épisode actif, durée moyenne 8,3 s pour une fenêtre fixe de 5 s (`TRIGGER_S`), chaque lancement remettant 5 s, vidant `followed` et refaisant le tirage (`v2engine/defense.py:517-523`) ; PPDA du moteur 6,1 (bande réelle 11–12, information seulement).

**Ce que fera le joueur (après le correctif, s'il est créé) :** l'équipe presse moins souvent et moins longtemps, sur les déclencheurs qui en valent la peine, et sort du pressing quand il n'a plus de raison d'être ; à l'écran, des pressings plus rares et plus courts, entre lesquels le bloc tient sa place.

## Étape 1 — Diagnostic (mesure seule)

**Question actionnable :** d'où vient le temps passé en pressing d'équipe : de la **fréquence des lancements initiaux** (déclencheurs trop nombreux), des **relances** pendant un épisode actif (chaque déclencheur remet la fenêtre de 5 s), ou de la **durée fixe** de la fenêtre (fin qui ne dépend pas du jeu) ?

**Mesure (sonde du `L171` ou du `L175` étendue ; moteur de la pointe de la branche de staging `claude/v2-realisme-staging` (`L183b` clos sans code moteur, DEC-167 : moteur identique à celui de `main` à b61c37f) ; graines 0 à 99, PC, 18 processus) :** épisodes par équipe et par match ; lancements par déclencheur (passe en retrait, réception en reculant, contrôle raté, contre-pressing) ; part des lancements pendant un épisode actif et temps ajouté par ces relances ; durée des épisodes (médiane, 9e décile) ; **temps en pressing d'équipe par minute de défense face à un porteur** (dénominateur demandé par l'expert au `L175`) ; PPDA en information. Définitions, dénominateurs et éventuel repère réel (part du temps de défense passée en pressing dans le football réel, à sourcer) fixés au lancement avec Fred, **avant la série**, dans une section « Lancement ».

**Hypothèse écrite avant la série (DEC-108 point 3) :** l'excès vient surtout des **relances** : un épisode se prolonge parce que chaque déclencheur pendant l'épisode remet la fenêtre de 5 s, plus que par la fréquence des lancements initiaux.

**Règle de décision (déclarée avant la série ; seuils de lecture, pas des constantes du moteur) :**
- **relances dominantes** (au moins la moitié du temps en pressing d'équipe vient des relances) : étape 2 = correctif de la relance dans le cycle de vie existant (une seule couche), tiré du jeu et des attributs, sans durée fixe nouvelle ;
- **lancements initiaux dominants** : étape 2 = correctif des déclencheurs, dans la loi existante (frontière avec `L174`, qui ne module que cette loi en phase 5) ;
- **durée fixe dominante** (épisodes sans relance qui durent la fenêtre entière) : étape 2 = fin d'épisode par condition (D-35), avec les leçons des `L08c` et `L170` (signature : bloc desserré, presseur découvert) relues contre le correctif de `L183` ;
- **pas d'excès établi** (temps en pressing par minute de défense dans un repère réel sourcé, ou PPDA expliqué par la relance adverse, phase 4) : pas de correctif ; D-37 et D-35 closes en dette nommée, retour au propriétaire.

**Classification :** mesure seule. **Critère d'arrêt de l'étape 1 :** règle appliquée, étape 2 décrite (levier, couche, attributs) ou D-37 et D-35 reformulées.

## Étape 2 — Correctif (créé à partir du résultat de l'étape 1)

**Garde-fous écrits dès maintenant (binding) :** aucune durée fixe nouvelle ni seuil de durée (D-19) ; une couche par comportement (`docs/REGISTRE_COUCHES_V2.md`) ; aucun buff ni dose de style (DEC-131, DEC-073 ; le style reste à `L174`) ; aucun réglage visant un volume ; gardes : couverture du presseur « ne baisse pas », PPDA « ne baisse pas » (intervalle à 95 % de l'écart apparié pas entièrement sous 0), compacité dans sa bande et batterie de non-dégradation (DEC-155) ; durée des épisodes relevée (D-35) ; témoins obligatoires : buts, tirs, face-à-face, jamais une cible.

**Classification attendue de l'étape 2 :** systémique (cause : cycle de vie du pressing d'équipe) ; attend la porte 2 (`L54`).

**Blocked by :** `L183b` (livré en mesure seule, partie correctif retirée, DEC-167 : plus bloquant). **Bloque :** porte 2 (`L54`) ; `L174` (style Pressing, phase 5, qui module la loi de base fixée ici sur le déclenchement).

## Estimation

Étape 1 : 2 h 30 de travail effectif (contrat et définitions avec Fred, repère réel à sourcer 40 min, sonde 50 min, lecture et règle 30 min, clôture allégée 30 min). Confiance : moyenne. Machine à part : sonde de 100 matchs, environ 12 min. Étape 2 : estimée à sa création (comptée 2 h dans le tableau tant qu'elle n'est pas estimée).

## Comments

- 19/12/2026, Claude : créé sur décision du propriétaire du 19/12/2026 (DEC-163), après `L183` et avant la porte 2 ; porteur du volet temps de D-37 et de D-35.
- 19/12/2026, Claude (DEC-165) : le correctif de D-36 est `L183b` (étape 2 du `L183`, issue « mixte » de son diagnostic) ; `L184` l'attend.
- 19/12/2026, Claude (DEC-167) : `L183b` clos en mesure seule, partie correctif retirée sans code moteur (décision du propriétaire : « L184 démarre ensuite ») ; `L184` se mesure sur le moteur de la branche de staging, inchangé ; D-36 requalifiée, portée par un lot de hauteur de ligne « ballon couvert » à nommer, rendez-vous porte 2.
