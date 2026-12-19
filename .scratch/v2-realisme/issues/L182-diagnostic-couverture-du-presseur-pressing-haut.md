# L182: Diagnostic de la couverture du presseur dans le pressing haut, sans prélever un marqueur

**Status:** à faire ; phase 2 (défense), **avant `L175`** sur décision écrite du propriétaire du 19/12/2026 (« C : diagnostic dédié », statut de D-36 après le retrait du couvreur du `L173`, DEC-158) : dérogation à la règle 2 du `L136` (ticket ajouté devant un lot de sa phase) et à DEC-108 point 1 (ticket créé à la clôture d'un ticket sans correction), valables pour ce seul ticket (règle 3) ; **lie `L175`**, enchaîné avec lui avant tout autre lot de la phase 2 (décision du propriétaire du 19/12/2026, DEC-159) ; mesure seule (aucun fichier de `v2engine/`). Créé à la clôture du `L173`.

**Origine :** D-36 (`docs/DETTES.md`) ; `L172` (DEC-151) ; `L173` (DEC-156, DEC-157) : un rôle de couvreur attribué avant les suiveurs, pendant le pressing d'équipe en moitié adverse, porte la couverture de 41,0 à 62,7 % mais retire un marqueur à chaque fois (receveurs proches marqués − 8,7 % et − 9,2 %, réussite des passes vers eux dans la bande) ; retiré par le propriétaire. Quatre essais sur D-36 retirés (`L08c`, `L170`, `L08d`, `L173`) : un rôle ajouté au pressing haut se prend sur un autre, à effectif fixe.

**Question actionnable :** pendant un pressing d'équipe en moitié adverse, quand le presseur n'est pas couvert, existe-t-il un coéquipier qui pourrait couvrir **sans** quitter un receveur proche qu'il marque, et lequel (sans rôle, dans le bloc, indiscipliné, suiveur d'un receveur hors d'atteinte) ? Autrement dit : la couverture manque-t-elle par **manque de joueurs disponibles** (effectif engagé sur les receveurs) ou par **joueurs disponibles mal placés** (bloc trop bas ou trop loin du point de couverture) ?

**Mesure (sonde existante, `l173_sonde_couvreur.py`, à étendre ; moteur `236986c`, graines 0 à 99, PC, 18 processus, environ 12 min) :** à chaque échantillon pressé non couvert, en moitié adverse pendant le pressing : pour chaque défenseur de champ autre que le presseur, son rôle (catégories du `L172`), son temps d'arrivée au point de couverture (`defense.arrival_time_s`, 6 m derrière le porteur), et s'il marque un receveur à `FOLLOW_M` ou moins ; part des échantillons où un joueur **sans marquage d'un receveur proche** arrive au point en moins de 1,5 s (durée indicative d'une passe courte, à confirmer au lancement), et sa catégorie.

**Hypothèse écrite avant le lancement (DEC-108 point 3) :** la couverture manque surtout parce que les joueurs disponibles (bloc, suiveurs de receveurs hors d'atteinte) sont trop loin du point de couverture, pas parce que tout l'effectif est pris sur des receveurs proches.

**Règle de décision (déclarée avant la série) :**
- **positif, joueurs disponibles mais mal placés** (un joueur sans marquage d'un receveur proche arrive à temps dans au moins la moitié des échantillons non couverts) : la couverture peut naître d'une répartition de l'engagement : `L175` porte D-36, avec la couverture en « garde dure : ne baisse pas » (intervalle à 95 % de l'écart apparié pas entièrement sous 0, même lecture que le PPDA ; jamais un objectif) (option A du 19/12/2026, DEC-159) ; si les disponibles sont surtout des suiveurs de receveurs hors d'atteinte, `L175` le lit dans son contrat ;
- **négatif, effectif saturé** (moins d'un quart des échantillons non couverts ont un disponible à temps) : la couverture ne peut naître qu'en prenant sur un autre rôle, ce que le propriétaire a refusé au `L173` : D-36 devient une dette acceptée, avec D-34 et D-38 ; `L175` continue avec la couverture en garde « ne baisse pas » (son ticket relu avant le code pour l'inscrire) ; D-35 reste portée par `L175` (durée des épisodes en témoin, décision à la porte 2) (décision du propriétaire du 19/12/2026, DEC-159, qui remplace l'option B du même jour) ;
- **ambigu** (entre un quart et la moitié) : regroupé avec le palier d'entrée de `L175` (même sonde, base de `L175`), sans ticket de plus.
Les seuils d'un quart et de la moitié sont des critères de lecture déclarés, pas des constantes du moteur.

**Classification :** mesure seule (diagnostic). **Critère d'arrêt :** règle de décision appliquée et D-36 statuée ou rattachée.

**Blocked by :** `L173` (clos). **Bloque :** `L175` (D-36 portée ou non) ; porte 2 (`L54`).

## Estimation

1 h 30 de travail effectif (avis de Fred, 19/12/2026) : contrat 20 min, extension de la sonde 30 min, lecture et règle 20 min, clôture allégée 20 min. Confiance : moyenne. Machine à part : sonde de 100 matchs, environ 12 min.

## Comments

- 19/12/2026, Claude : créé à la clôture du `L173` sur décision du propriétaire (« C : diagnostic dédié », DEC-158) ; hypothèse et règle écrites à la création, à confirmer au lancement (durée de passe courte de 1,5 s).
- 19/12/2026, Claude (DEC-159, décision du propriétaire) : `L182` puis `L175` immédiatement ; issue « effectif saturé » réécrite (D-36 acceptée, `L175` continue avec la garde « ne baisse pas »).
