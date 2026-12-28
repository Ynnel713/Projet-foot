# L204: Le receveur va là où il touchera vraiment le ballon

**Status:** à faire (28/12/2026), avant l'ouverture de la phase 4

**Origine :** issue positive du `L203` (DEC-325, validée par le propriétaire le 28/12/2026 : « Oui, fais le contrôle court puis ouvre la phase 4 »). Dette D-126. Seul correctif permis par la DEC-325.

**Le défaut :** dans la dernière demi-seconde d'une passe, l'endroit où le moteur attend le receveur se trompe de 0,91 m (0,43 m avant le `L164c2`). Sur toute la passe, il saute de plus de 1 m 0,46 fois en moyenne (0,09 avant). Les défenseurs qui pressent se règlent sur cet endroit : ils prennent un receveur, le lâchent, le reprennent.

**Ce que fera le joueur :** le receveur court vers l'endroit où il touchera le ballon au passage, sans se croire en retard au dernier moment ; les défenseurs qui pressent autour de lui changent moins souvent d'avis.

**Cause (lue dans le code) :** `anticipation.meeting_point` demande au receveur de passer par un point précis, à 1 m du ballon sur la ligne qui les joint (`_in_reach_by`). Un joueur lancé touche le ballon dès qu'il passe à sa portée, où que ce soit autour de lui. L'ancienne loi, qui ne comptait pas l'élan de côté, cachait cette demande trop stricte ; la loi du `L164c2`, juste, la révèle.

**Piste :** le calcul du premier contact écrit pour le gardien au `L101` (`anticipation.first_touch`), aucune constante nouvelle. Essai hors du dépôt, moteur actuel, 2 fois 12 minutes de jeu (graines 300 et 301 ; jamais une mesure) : erreur moyenne 0,67 → 0,41 m, dernière demi-seconde 0,86 → 0,15 m, chemin du point 3,0 → 1,1 m. À trancher au lancement, avec Fred si aucune règle ne répond : ballon en l'air, repli quand aucun contact n'est possible.

**Interdits (DEC-325) :** l'ancienne loi pour un seul lecteur, une marge sur les 15 m, une durée minimale de rôle.

**Classification :** systémique (receveur, pressing pendant une passe, bloc de surface, gardien). Fusion avec la phase 3, jamais avant une porte verte.

**Critère d'arrêt :** un seul correctif. Ligne 2 de la porte 3 au-dessus de + 5 % contre `d26dc1aa` (2,65 par minute, graines 0 à 99, confirmé sur 100 à 199), ou batterie hors de sa bande, confirmée : retrait, D-126 au lot « aller au bout de sa course ».

**Mesures :** M2 du `L203` sur le moteur corrigé ; parties A, B, D, G1 et G2 de la porte 3 rejouées ; écran (`ECRAN-01`) ; buts, tirs et face-à-face en témoins.

**Blocked by :** `L203`. **Bloque :** l'ouverture de la phase 4.

## Estimation

Analyse 25 min, développement 45 min, tests 40 min, vérifications et clôture 70 min : **3 h**. Confiance : moyenne. Machine à part : environ 3 h de séries sur GitHub, suite complète 25 min.

## Comments

- 28/12/2026, repris des revues du `L203`, à faire ici : écrire la puissance avant la série et dire si le + 5 % se lit sur la moyenne ou sur l'intervalle ; la justesse au départ de la passe (0,59 m) ne doit pas se dégrader ; il restait + 3,0 % sans groupe désigné, ne pas attendre un retour complet. Outil : tester le contenu des variantes de `l203_lecteurs.py` ; sa garde vérifie qu'un nom existe, pas que la fonction le lit : si `meeting_point` ne lit plus `_in_reach_by`, la loi « ancienne » deviendrait en silence la loi corrigée.
