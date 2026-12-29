# L190: Valeur de la passe vers un receveur libre

**Status:** première étape faite (`L190a`, 29/12/2026 : ambigu, l'espace se perd avant et pendant la passe) ; suite (DEC-333, propriétaire, 29/12/2026 : « A ») : `L190b` (29/12/2026 : l'écart vient de sa façon d'aller au ballon) ; règle du receveur validée (DEC-334, DEC-335), codée puis retirée au `L190c` (29/12/2026, réceptions serrées 30 → 38 %) ; suite au choix du propriétaire (DEC-336, proposée : choix du passeur, dans un lot qui code) ; le reste à faire (21/12/2026) ; phase 4 (attaque, collectif), ajouté à la fin de la phase, avant la porte 4 (`L144`) (règle 2) ; créé par la décision du propriétaire du 21/12/2026 au `L189` (DEC-221 : « Créer le lot comme Fred le recommande »).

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
