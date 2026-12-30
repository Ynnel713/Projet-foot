# L190: Valeur de la passe vers un receveur libre

**Status:** **clos sans code moteur le 30/12/2026** (`L190f` : règle du passeur refusée à blanc ; dette D-142) ; historique : première étape faite (`L190a`, 29/12/2026 : ambigu, l'espace se perd avant et pendant la passe) ; suite (DEC-333, propriétaire, 29/12/2026 : « A ») : `L190b` (29/12/2026 : l'écart vient de sa façon d'aller au ballon) ; règle du receveur validée (DEC-334, DEC-335), codée puis retirée au `L190c` (29/12/2026, réceptions serrées 30 → 38 %) ; choix du passeur au `L190d` (DEC-336, DEC-338, 29/12/2026) : règle refusée à blanc, pas de code, **question de l'espace du receveur close** ; premier lot des « circuits de jeu » au `L190e` (29/12/2026) : clos sans code, l'écart sur les ailes vient du placement (choix : 2,8 points sur 16,3) ; le reste, la règle du passeur (section « Suite », étape 2, avec D-59 et D-140), **après le `L27a` et le lot de largeur (D-141)** et si la part du choix est encore établie (DEC-345) (21/12/2026) ; phase 4 (attaque, collectif), ajouté à la fin de la phase, avant la porte 4 (`L144`) (règle 2) ; créé par la décision du propriétaire du 21/12/2026 au `L189` (DEC-221 : « Créer le lot comme Fred le recommande »).

**Dette portée :** D-59 (24/12/2026, DEC-268) : devant la surface, celui qui reçoit est trop serré (sans défenseur à 5 m 17,2 % contre 54,2 % au réel, 107 cas réels ; **`L190a`, 29/12/2026 : 15 contre 24 % sur une autre population, 221 passes au sol ; définition à fixer avant toute lecture**) ; choix de passe ou défenseurs qui convergent pendant le vol, à départager ; relire à l'ouverture de la phase 4.

**Origine :** diagnostic `L189` (100 matchs, PC, `.scratch/v2-realisme/mesures/L189-base-100.log`). Quand un porteur dans l'axe ou un demi-espace, au milieu ou dans le dernier tiers, a un ailier ou un latéral seul sur son côté (personne à 9 m) et une passe au sol sûre vers lui (chance ≥ 0,7), il le sert dans 17,5 % [17,0 ; 18,0] des décisions. Dans 61,9 % [59,9 ; 63,8] des décisions non servies, l'option est vue mais **moins bien notée** que le choix sur la valeur réelle (H2 positive, sous-lecture « mixte »). Décomposition de l'écart (passes au sol, 16 064 cas) : danger de la case + 51,5 %, suite du receveur + 18,6 %, bonus de plan + 16,7 %, chance et keep + 11,4 %, perte + 1,4 %, espace devant le receveur 0,0 % (composante non nulle dans 38 cas sur 16 064) ; écart relatif médian 0,295. Le bruit de Decisions et le goût du risque n'y sont pour rien au total (H3 négative, Δtotal 0,000 [− 0,005 ; + 0,005]).

**Portée réelle du lot (réserve A1 de l'expert au `L189`, acceptée par le propriétaire le 21/12/2026 : « Accepter A1 ») :** la décomposition ne couvre que 51,9 % des décisions « moins bien notées » (16 064 sur 30 949 : celles dont le choix sur la valeur réelle est une passe au sol ; ailleurs, surtout une conduite) ; la case (51,5 % de l'écart décomposé) vient de la grille xT validée et reste hors de portée ; la part dans le champ du lot (suite + plan + espace) vaut environ 35 % de l'écart décomposé, soit environ 11 % des options de côté non servies directement concernées (0,619 × 0,519 × 0,353), pas 62 %. Le critère d'arrêt se pose sur ces dénominateurs, déclarés avant la série (DEC-148) ; aucune compensation ailleurs ni retouche de la grille si l'effet est petit.

**Ce que verra le spectateur (à terme, si le diagnostic confirme) :** des latéraux et des ailiers libres servis plus souvent quand l'axe n'offre pas mieux ; jamais un volume visé (règle d'or, avant `L80`).

**What to build :** diagnostic d'abord, sans code moteur :
1. 5 cas « espace nul » vérifiés à la main : espace nul des deux côtés parce que le receveur n'est pas devant le porteur (`decision.py:834-835`, condition `ahead`) ou parce que `free_point` ne trouve rien (`receiver_space_danger`, `decision.py:871-879`, direction du but seulement), et non à cause de la sonde ;
2. bonus de plan (`PLAN_BONUS`, `decision.py:857-858`) ventilé par couloir : qui fixe le plan et vers quel couloir ;
3. suite sans centre chiffrée (`decision.py:848-853` : la suite est une passe au sol vers un coéquipier vu, jamais un centre).
4. ventilation de ce que joue le porteur (choix sur la valeur réelle) dans les « moins bien notées » non décomposées (conduite, passe en retrait…), et leur écart de valeur (réserve A1 du `L189`) ;
5. facultatif (A2 de l'expert au `L189`) : décomposition aussi dans l'ordre inverse, ou moyenne de type Shapley sur les 8 composantes, pour encadrer la part de la case contre celle de la suite.
Puis, si le diagnostic désigne ces omissions : correctif à la cause dans `_pass_option` et `receiver_space_danger` (espace d'un receveur libre même s'il n'est pas devant le porteur ; suite qui intègre le centre ; plan si la ventilation le désigne). La grille xT (`danger.py`, validée par le propriétaire) reste hors de portée. Toute constante, et toute lecture de Crossing dans l'évaluation du passeur (contrôle R1, carte des attributs), revient au propriétaire. Touche `L39` si c'est le centre ; lire avec `L161` (renversement) et `L45` (espaces candidats).

**Classification :** systémique (la valeur d'une passe se lit pour toutes les passes). **Critère d'arrêt :** à fixer au lancement, avant le code : I1 et Δ par composante mesurés contre la base `L189-base-100.log` (sonde `l189_sonde_axial.py`, 100 matchs, PC), batterie de non-dégradation (DEC-155), aucun volume visé ; si le diagnostic montre que la case moyenne était juste et l'écart réaliste, clôture en dette sans code moteur (environ 2 h).

**Blocked by :** porte 3 (`L106`) (ordre des phases). **Bloque :** porte 4 (`L144`).

## Suite : premier lot du chantier « circuits de jeu » (DEC-340, propriétaire, 29/12/2026 : « A »)

Ticket à créer à la reprise (`L190e`). Il remplace le « What to build » ci-dessus. Contrat proposé par Fred, à compléter puis à dater avant toute lecture.

**Étape 1, une seule fois : l'offre ou le choix ?** Ajouter le couloir du passeur et de chaque partenaire à `scripts/sonde_choix_passeur.py` ; réel : SkillCorner, 20 matchs ; moteur : 36 matchs sur GitHub. Partager l'écart des couloirs entre **l'offre** (qui se trouve sur les côtés) et **le choix** (qui est servi, à offre égale), avec intervalles. Le choix fait la moitié ou plus : étape 2. L'offre fait plus de la moitié : le premier code porte sur le placement (largeur en possession), retour au propriétaire. Ce relevé devient la boussole de tous les lots de passes.

**Dettes portées par ce lot** (propriétaire, 29/12/2026 : « A ») : D-59 (receveur serré devant la surface ; définition à fixer avant lecture) et D-140 (surcroît de la zone saturée à remesurer, puis appuyé ou retiré) ; rendez-vous porte 4 (`L144`). D-137 va au `L27`, avec D-139.

**Points à tenir (expert et contrôle qualité du `L190d`)** : contrat daté avant toute lecture ; ne pas refaire l'essai clos sous un autre nom ; comparer d'abord à la main la valeur nouvelle à l'actuelle, tranche par tranche et face aux conduites ; R1 aussi sur les attributs du receveur que le passeur lirait ; les fonctions qui impriment un verdict (`report`, `ours_report`, `choice_report`, `curve_report`) et le branchement « zone saturée » n'ont pas de test propre.

**Étape 2, la règle :** pour chaque partenaire, le passeur imagine la meilleure action suivante, avec les calculs que ce partenaire utiliserait lui-même : avancer dans l'espace libre (côté compris), centrer, passer, rendre le ballon ; les adversaires avancent pendant le vol. Elle **remplace** l'espace « tout droit et seulement devant » et la suite limitée à une passe au sol. Aucun bonus de côté. Tir du receveur : hors de ce changement. Si le gain vient surtout du centre (0,5 fixe, D-121) : le dire et attendre le `L39`. Contrôle R1 : la suite ne doit pas être comptée dans la case et dans l'action imaginée. Règle et constantes au propriétaire avant le code.

**Calcul à blanc** (il refuse, il ne valide pas ; `scripts/sonde_passeur_a_blanc.py`) : ailier ou latéral libre servi plus souvent, établi ; passes qui reculent de 10 m ou plus, pas de hausse ; avance de liberté du receveur, pas de baisse ; parts de passes et de conduites dans la bande.

**Série** (graines 0 à 99 ; manqué ou alerte rejoué sur 100 à 199) : joueur de côté libre servi plus souvent, établi ; répartition par couloir plus proche du réel, établi ; gardes : passes perdues, batterie, ligne 2, dettes, « 99 contre 11 ».

**Classification :** systémique. **Critère d'arrêt :** un point manqué, pas de code ou retrait, pas de seconde version ; lot suivant (passe et va), et l'offre sur les côtés devient la cause à traiter.

**Relevé de départ** (lecture simple, sans intervalle ; à refaire à l'étape 1) : `mesures/L190-portrait-passes.log`, script `mesures/l190_portrait_passes.py`.

## Estimation

Analyse et contrat (avis de Fred) 40 min ; diagnostic (trois points, sonde du `L189` réutilisée) 1 h 10 ; correctif, tests 1 h 30 ; série avant/après, batterie, documentation 1 h. **Total ≈ 4 h 20** (au-delà du seuil de 4 h : découpage à examiner au lancement, diagnostic seul d'abord), confiance faible. Temps machine à part : deux séries de 100 matchs (environ 15 min chacune avec la sonde, PC), suite complète (environ 8 min).

## Acceptance criteria

- [ ] Contrat écrit avant le code : classification, critère d'arrêt, hypothèses et issues (DEC-108)
- [ ] Diagnostic des trois points rapporté (5 cas à la main, plan par couloir, suite sans centre)
- [ ] Règle et constantes validées par le propriétaire avant le code ; grille xT inchangée
- [ ] Série avant/après (100 matchs appariés, PC) contre `L189-base-100.log` ; batterie (DEC-155) ; témoins (buts, tirs) ; déterminisme ; suite complète passée ; registre des couches mis à jour

## Comments

- 21/12/2026, Claude : créé au `L189` (DEC-221, Fred niveau 3, propriétaire : « Créer le lot comme Fred le recommande »).
- 21/12/2026, Claude : portée précisée et diagnostic complété (points 4 et 5) selon la réserve A1 de l'expert au `L189`, acceptée par le propriétaire (« Accepter A1 ») ; A3 (estimation au-delà de 4 h) : découpage à examiner au lancement, déjà prévu.
- 28/12/2026 (DEC-321, demande du propriétaire : « Bref le coeur du football, le jeu, les combinaisons, les passes, le chantier le plus important ») : la suite imaginée après la passe n'est jamais un centre (point 3 du diagnostic) ; D-59 et D-60 ; au début du lot, dire si l'espace devant l'ailier est sous-estimé parce que l'adversaire part à pleine vitesse (`decision.py:963-990`) : si oui, cette part du `L165` passe avant le correctif.
- 29/12/2026 (DEC-332, propriétaire : « A ») : le lot commence par le `L190a` (l'espace du receveur se perd-il avant ou pendant la passe ?) ; aucun code avant sa réponse sur ce résultat. Repris du `L45`, clos : D-131 (Off the Ball, à relire à la clôture) et le **décalage quand l'axe est fermé** (visionnage du 09/12/2026, lien `L99`), avec sa scène : axe fermé par trois adversaires, le soutien le plus proche offre une ligne de passe latérale libre.
- 29/12/2026 (DEC-345) : l'étape 1 de la section « Suite » est faite (`L190e`) ; ne pas la refaire, relire seulement la part du choix avec `scripts/sonde_offre_choix.py` à l'ouverture du lot. Son étape 2 garde son contrat.
- 30/12/2026 (DEC-348) : étape 2 de la « Suite » jugée au `L190f`, refusée à blanc, pas de code. Lot clos ; le retour au passeur part au `L48`, le centre au `L39`, D-140 au `L48`.
