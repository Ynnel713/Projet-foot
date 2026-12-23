# VIS-07: Porte dure de la fin de la calibration (`L82`)

**Status:** à faire ; **porte dure**, formulation remplacée le 24/12/2026 (DEC-259, remplace DEC-110) ; section « Outillage et méthode ».

**Quand :** sur le candidat de `L82` (statut « implémenté », avant `/valider-ticket-simulafoot`), avant sa clôture.

**Formulation (DEC-259) :** « La calibration (`L82`) n'est déclarée verte que si : (a) chaque indicateur validé du tableau de bord d'effet écran est dans l'intervalle des matchs réels quand un repère comparable existe, et sinon non dégradé contre l'instantané de la porte D, sur les graines 0 à 99 puis 100 à 199 ; (b) chacune des neuf catégories de la grille de visionnage a au moins une mesure, ou porte la mention « non couverte » acceptée par le propriétaire ; (c) une séance en aveugle de 16 paires d'extraits de 12 s, moteur calibré contre porte D, tirées au sort, plus 4 paires répétées, ne désigne pas le moteur calibré comme moins crédible 12 fois ou plus sur 16. Lecteur : le propriétaire ou une personne qu'il désigne. Séance nulle si 2 répétitions sur 4 se contredisent : elle est refaite. Un seul point manqué bloque la clôture. Remplace DEC-110. Après deux séances nulles, il n'y en a pas de troisième. Le contrôle visuel est déclaré non concluant et le propriétaire tranche par écrit : accepter la calibration sur (a) et (b), avec cette réserve inscrite en dette, ou la refuser en nommant le défaut. »

**Déroulé de la séance (c) :** environ 12 min, une seule fois. Extraits enregistrés par `scripts/record_v2_trace.py`, ordre tiré d'une graine notée ici avant la séance ; la correspondance extrait / moteur reste cachée au lecteur jusqu'à la fin.

**À savoir avant la séance (calcul de puissance, réserve A3 de l'expert, 24/12/2026) :** si les deux moteurs se valent à l'œil, chaque paire répétée se contredit une fois sur deux : la séance est nulle dans 69 % des cas (11 sur 16), et deux fois de suite dans 47 % des cas. Si le moteur calibré est jugé moins crédible 7 fois sur 10, le seuil de 12 sur 16 ne le voit que dans 45 % des cas (80 % à 8 fois sur 10). Un « non concluant » est donc l'issue probable d'une calibration réussie. Le propriétaire confirme ou change la règle avant la séance ; lui seul modifie la formulation.

**Classification :** mesure seule. **Critère d'arrêt :** deux séances nulles : décision écrite du propriétaire.

**Blocked by :** candidat de `L82` ; `ECRAN-01` (indicateurs validés) ; instantané de la porte D (`L124`). **Bloque :** la clôture de `L82` et les lots « Après la calibration ».

## Estimation

2 h 30 : tableau (a) et (b) 45 min, préparation des 20 paires 45 min, séance 15 min, rapport et clôture 45 min. Confiance : moyenne. Temps machine : deux séries de 100 matchs.

## Acceptance criteria

- [ ] (a) indicateurs du tableau de bord sur les graines 0 à 99 puis 100 à 199
- [ ] (b) neuf catégories de la grille, chacune mesurée ou « non couverte » acceptée par le propriétaire
- [ ] (c) séance en aveugle, répétitions comprises, ou décision écrite après deux séances nulles

## Comments

- 17/12/2026, Claude : créneau créé (DEC-093), puis porte dure (DEC-110 : deux matchs complets, grille signée).
- 24/12/2026, Claude : formulation remplacée (DEC-259).
