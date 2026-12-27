# L100c: Face-à-face : les options de l'attaquant

**Lot créé le 09/12/2026**, par découpage du `L100` (cahier des charges du propriétaire et sa revue, 09/12/2026).

**What to build :** l'attaquant score ses options normalement ; le choix émerge du scoring, pas d'une règle :

- **tirer** (pénalisé par l'angle fermé, `L100b`) ;
- **feinter** (gestes contre le gardien du `L100a1`) ;
- **passer, au sens large** : en retrait, latéralement vers un coéquipier démarqué, en avant (dernière passe), centre en retrait ; la cible est choisie par le scoring des passes (`L43a`, `L99`) ;
- **continuer**, si l'angle est encore ouvert ;
- le **lob** est au `L100d`.

La « feinte obligatoire » doit émerger du tir pénalisé par l'angle fermé.

**Attributs, par rôle :**

| Rôle | Attributs |
|---|---|
| tir | Finishing |
| feinte | Dribbling, Agility, Flair |
| passe et choix | Vision, Decisions, Composure |
| lob (`L100d`) | Technique, Composure |

`docs/CARTE_ATTRIBUTS_V2.md` (Flair et Composure ont déjà des rôles : vérifier avant le code).

**Constantes :** à figer dans ce ticket **avant le code et avant le `L106`** (qui les mesure).

**Blocked by :** `L100b`, `L43a` (livré), `L99` (passes qui traversent le bloc).

**Lien :** `L106`, `L100d`.

**Bloque :** `L100d`.

**Status:** livré (27/12/2026), validé expert + QC

## Analyse avant tout code (27/12/2026, moteur `fe2e6d66f1d7dc84`)

- **La fiche est en partie périmée** : tir, passes, conduite et gestes du duel sont déjà comparés dans la même monnaie (`decision.evaluate_options`). Il manque trois choses à l'attaquant :
  - (A) le côté visé est tiré à pile ou face, et la place du gardien est lue sans son erreur (D-114) ;
  - (B) aucun geste contre le gardien (`duel.take_on_defender` l'exclut) ;
  - (C) il ignore le plongeon (D-110).
- **Calcul hors match** (notes à 70, tireur à 14 m, gardien décalé de 1 m) : 0,358 du côté ouvert, 0,213 de l'autre (`mesures/L100c-controle.log`).
- **Précédent** (`05l`, 22/11/2026) : lecture parfaite du meilleur côté essayée puis écartée, 5,02 buts, « gardien exploité ».

### Avis de Fred (27/12/2026, niveau 3 ; soumis au propriétaire avant tout code)

- **Périmètre proposé** : A seul ici. B et C forment un seul mécanisme (le plongeon est l'issue du geste, pas de second tirage), dans un lot suivant, avec sa série, avant la porte 3 : écart à B6 (DEC-303).
- **Loi A** : P(côté 0) = Φ((v0 − v1) / (√2 σ)), σ = `perception_error` (Decisions, gêne 0) × la meilleure des deux chances. Même loi pour décider, tirer et l'xG ; tous les tirs, tête comprise ; vraie place du gardien, temps au sol compris. Aucune constante neuve.
- **Revient sur le point 4 de la DEC-308** (le tireur ne voit pas l'erreur) : son motif, « tirer plus sans viser le côté ouvert », tombe si le côté est choisi.
- **Rejetés** : deux options de tir (deux erreurs gonflent le volume) ; chance de lire selon une note (courbe neuve) ; lecture parfaite ; face-à-face seulement (saut dès qu'un défenseur approche).
- **Cumuls à mesurer** : Decisions agit sur le choix de tirer puis sur le côté ; Positioning du gardien sur le nombre de tirs et sur leur issue. Composure écartée du côté : elle règle déjà la précision du même tir.
- **Autres dettes** : D-105, D-106 (porteur proposé `L27`), D-109 (témoin), D-116 (à la porte 3) : hors de ce lot, à soumettre au propriétaire.

### Diagnostic : protocole et seuils, écrits avant la série (27/12/2026)

- **Classification** (si correctif) : systémique ; fusion après la porte 3, sur GO du propriétaire. **Critère d'arrêt** : un des critères d'après code manqué : correctif retiré, sans seconde version.
- **Série** : jeu inchangé, 300 matchs, graines 5 900 à 6 199 (neuves), GitHub Actions. Sonde `mesures/l100c_sonde.py`, contrôles `mesures/l100c_controle.py`. Intervalles à 95 % par tirage des matchs (4 000).
- **Valide seulement si** : 8 empreintes sur 8 égales avec et sans sonde ; moyenne des deux côtés égale à `occasion_quality` et à la valeur du tir calculée par le moteur (écart sous 1e-9) ; part de tirs rejouée en ombre égale à la part jouée à 0,01 près (tolérance resserrée de 0,02 à 0,01 après l'essai, conduites désormais rejouées avec l'Anticipation du porteur), sinon les tirs en plus de Q2 ne se lisent pas ; tirs en face-à-face retrouvés : 2,1 ± 0,35 par match.
- **Effet attendu à l'écran** : l'attaquant tire plus souvent là où le but est ouvert. Indicateurs directs, affichés à côté de Q1 : ballons réellement partis du côté nettement moins bon ; tirs à côté vraiment ouvert (0,50 ou plus, l'autre 0,25 ou moins).
- **Q1, côté nettement moins bon ou tir ignoré** (dénominateur : le match ; au plus un par possession) : (a) tir **visé** du côté nettement moins bon, écart d'au moins 0,15 (proxy : à 14 m, environ un tir sur trois part de l'autre côté de l'axe que sa visée ; l'écart peut venir d'un défenseur, pas seulement du gardien) ; (b) seul face au gardien, autre choix alors que le tir du meilleur côté vaut 0,15 de plus, et aucun tir, ni choix de tirer, dans la possession (sous-estimé : ni passes de première, ni têtes).
  - intervalle entier au-dessus de 0,5 : positif, correctif proposé au propriétaire ;
  - entier sous 0,2 : négatif, aucun code, D-114 gardée avec sa fréquence, retour au propriétaire (il l'a dite « à corriger ») ;
  - sinon : ambigu, propriétaire, sans seconde série d'office.
- **Q2, buts attendus en plus** : à tirs égaux, puis avec les tirs en plus. Haut de l'intervalle du total au-dessus de 0,34 (bande des buts au `L100b`) : le propriétaire en est averti avant le code. Aucun réglage pour compenser.
- **Q3, poids de Decisions** : effet de 60 → 85 par le côté contre celui de la note de tir, mêmes tirs. S'il n'est pas établi plus petit : propriétaire.
- **Finishing et choix de tirer** (question du propriétaire, 27/12/2026 : « ne serait il pas pertinent qu'il influe dans le choix du dernier geste? ») : déjà le cas dans le code (la chance de but que l'attaquant compare aux autres options lit sa note). Mesuré sans verdict : part de tirs en ombre dans la surface, Finishing 60, 75, 85 et 90. Aucune prime ajoutée (double comptage).
- **Tirs en plus** : sans déduire ce qu'aurait donné l'action remplacée.
- **Notes relevées** à chaque tir (Decisions, Finishing, Long Shots, Composure) : la variante « Decisions et Finishing » se calcule sur les mêmes tirs, sans nouvelle série.
- **Non mesurés ici** : Decisions sur le choix de tirer, Positioning sur le nombre et l'issue des tirs ; à lire après code.
- **Contrôle de sonde (DEC-260), premier passage : À CORRIGER**, cinq points, tous repris avant la série : visée prise pour la trajectoire ; nom trop fort de (a) ; tir choisi compté dans (b) ; enchaînement des décisions pesé deux fois ; aucun cas réel relisible. Les seuils de Q1 et Q2 n'ont pas bougé.
- **Premier essai** (4 matchs, graines 9 300 à 9 303, exclus, déjà vu avant ces corrections) : Q1 1,25 ; à tirs égaux + 0,44 but ; total + 0,96.
- **Validation de la sonde corrigée** (mêmes 4 matchs, `mesures/L100c-validation.log`) : empreintes 4 sur 4 ; ombre moins jouée + 0,002 ; tirs choisis par match 33,0 joués contre 33,6 en ombre (loi actuelle : poids 1 ; le poids de la loi essayée est contrôlé à la main seulement) ; Q1 1,25 ; ballon réellement parti du côté nettement moins bon 1,25 ; aucun côté vraiment ouvert (0,50 contre 0,25) ; (b) 0 ; à tirs égaux + 0,44 but ; total + 0,99, sans déduction. Finishing 60 à 85, part de tirs dans la surface, loi actuelle : + 0,042 ; 75 à 90 : + 0,014.
- **Contrôle de sonde (DEC-260), second passage : SÉRIE POSSIBLE** (27/12/2026) ; quatre points non bloquants repris : tir choisi puis perdu exclu de (b) dans toute la possession, portée du contrôle de `chained`, puissance, lecture de la tolérance.
- **Puissance à 300 matchs** : Q1 environ ± 0,11 pour un intervalle de 0,3 entre les seuils ; ombre environ ± 0,002 pour une tolérance de 0,01, lue sur la valeur centrale, toutes décisions. Les tirs en plus en face-à-face ne se lisent que si l'écart de l'ombre y est faible aussi. Q1 dépend surtout de la fréquence des tirs à côtés inégaux : POSITIF très probable après l'essai.
- **Limites** : les tirs en plus sont lus sur des possessions qui ont suivi l'ancienne loi ; ni le gardien ni l'attaquant ne réagissent. (b) compare des valeurs calculées, pas ce que l'attaquant croit voir. Pour (b), la valeur des conduites ignore encore le plongeon : elle peut être trop haute, donc (b) trop bas.
- Les seuils sont de Fred (seuils de lecture, pas des repères réels).

### Demande du propriétaire (27/12/2026), à instruire avant le contrat

« Une bonne finition devrait améliorer la pertinence du choix final (dribbler le gardien, frapper, frapper fort, frapper enroulé, lobber, frapper croisé, frapper décroisé etc) ».

- **Dans ce lot** : le côté visé (croisé, décroisé). La loi A ne met l'erreur de choix que sur Decisions ; variante à instruire par Fred : erreur de choix du geste final réglée par Decisions et Finishing ensemble (contexte pondéré, règle R2). Poids : constante produit, au propriétaire. Cumul à vérifier : Finishing règle déjà la précision et la valeur de chaque côté.
- **Gestes absents du moteur** : dribble du gardien (lot B + C proposé, avant la porte 3) ; frappe forte, placée, enroulée (`L84`, après la calibration ; puissance au `L32`) ; lob (`L100d`, après la calibration).
- **Fixer le gardien** (propriétaire, 27/12/2026 : « Les bons attaquants fixent les gardiens souvent avant de les ajuster ») : absent du moteur. À instruire par Fred avec le lot B + C (dribble du gardien) : même duel, l'attaquant attend ou feinte pour figer ou faire partir le gardien, puis choisit frappe, crochet ou lob ; articulation avec les feintes du `L25`. Rien n'est ajouté à ce lot.
  - Précision du propriétaire (27/12/2026) : « Évidemment il fait ça quand il a du temps et que les défenseurs sont battus. Si les défenseurs sont sur lui il procédera différemment. Bref un bon attaquant s'adapte au mieux. » À traduire par une comparaison d'options selon le temps disponible (retour des défenseurs, sortie du gardien), pas par une règle « seul : il fixe ». Critère à prévoir : fréquence de l'attente selon le temps disponible, et selon les notes.
- **Inventaire des cas** (propriétaire, 27/12/2026 : « cherchons si des cas sont encore a prendre en compte ») ; proposition, rien n'est décidé :
  - présents dans le code : passe au partenaire comparée au tir, gardien encore au sol pris en compte, tir masqué, départ anticipé du gardien, crochet et contournement d'un défenseur ;
  - absents, sans ticket trouvé : fixer le gardien ; hauteur choisie (`SHOT_AIM_HEIGHT_M` unique : ni ras de terre, ni lucarne, ni entre les jambes) ; frappe déclenchée avant que le gardien soit posé ;
  - absents, avec ticket ou dette : dribble du gardien et risque du plongeon (B + C, D-110), lob (`L100d`), types de frappe (`L84`), puissance et élan (`L32`), pied fort (`L83`), tir de première (`L30`), volée (`L31`), feinte (`L25`), faute du gardien (`L100a2`), hésitation (D-109), contrôle qui fonce au but sans choix (D-105), ballon repoussé vers l'attaque (D-111).
- **Cohérence de la frappe** (propriétaire, 27/12/2026 : « Concernant les frappes il faut prendre en compte la course d'élan, l'angle etc en prenant en compte le pied fort des joueurs, les mouvements, trajectoires de frappes etc tout ceci doit être coherent ») : à instruire comme un seul modèle de frappe (pied, élan, orientation du corps, geste → vitesse, précision, hauteur, courbe), lu à la fois par le choix, l'exécution et l'affichage. Aujourd'hui : 30 m/s pour tous (D-18), précision selon la note, la pression et le déséquilibre après contact, temps de rotation au-delà de 60° ; ni pied, ni élan, ni courbe. Tickets concernés : `L83` (pied), `L32`, `L30`, `L84`, `L31`.
  - Étendue aux passes (propriétaire, 27/12/2026 : « Ça vaut pour les passes aussi »). Donnée du pied (`joueurs.xlsx`) : renseignée pour 2 922 joueurs sur 7 473 (39 %), note du pied faible pour 7 138 (96 %).
- **Question ouverte** : avancer ou non le `L84` et le `L100d` avant la calibration (dérogation écrite nécessaire).

### Résultats du diagnostic (27/12/2026, cloud, GitHub, 300 matchs, graines 5 900 à 6 199)

`mesures/L100c-diag.log`, `mesures/L100c-variantes.log`. Validité bonne : 8 témoins sur 8, 4 matchs identiques entre GitHub et le poste, ombre moins jouée + 0,002.
- **Q1 : POSITIF**, 1,45 possession par match [1,30 ; 1,60] : visée du côté nettement moins bon 1,29 (0,20 seulement seul face au gardien), tir refusé seul face au gardien 0,16. Ballon réellement parti du côté nettement moins bon : 1,22. Côté vraiment ouvert : 0,50 tir par match, visé de l'autre côté une fois sur deux (0,26).
- **Q2 : seuil d'avertissement dépassé** (0,34) : + 0,59 but [0,56 ; 0,63] à tirs égaux ; + 0,94 [0,88 ; 1,00] avec les tirs en plus, sans déduire l'action remplacée. Base jouée : 5,91.
- **Q3** : note de tir 60 à 85, + 0,028 par tir ; Decisions par le côté, + 0,005.
- **Finishing et choix de tirer**, dans la surface, 60 à 85 : + 0,035 de part de tirs avec la loi actuelle, + 0,051 avec la loi essayée ; 75 à 90 : + 0,012 et + 0,019.
- **Finishing mêlée à Decisions dans l'erreur de côté** : même total de buts (+ 0,57 à tout poids, tirs au pied) ; à 0,3, bon côté 92,2 % à 60 et 94,8 % à 85 (chances des deux côtés figées : effet incomplet).

### Second avis de Fred (27/12/2026, niveau 3 : rien n'est accordé)

- Garder la loi A pour tous les tirs. La limiter au face-à-face serait une exception par cas (rustine) ; changer le côté sans la décision de tirer rompt « même loi à l'évaluation et au départ » ; la reporter ferait juger le gardien à la porte 3 contre des tireurs aveugles.
- Erreur de côté : au pied dans la surface, Decisions 0,7 et Finishing 0,3 (constante au propriétaire, sans repère réel) ; ailleurs, Decisions seule. Contexte neuf, `perception_error` inchangée.
- Lot « duel avec le gardien » : prix du plongeon et dribble avant la porte 3 ; fixer et frapper tôt en phase 4, après diagnostic.
- **Critères d'arrêt définitifs** (300 avant, 300 après, mêmes graines neuves ; un des critères 1 à 5 manqué : retrait, sans seconde version) :
  1. tirs à côtés inégaux (0,15 ou plus) : part du bon côté, bas de l'intervalle au-dessus de 0,80, et écart de 0,03 au plus à la part prévue par la loi sur ces tirs ; à 60, part établie plus basse qu'à 85 ;
  2. ballons partis du côté nettement moins bon : baisse établie ;
  3. même loi à la décision, au départ et à l'xG (écart sous 1e-9, test) ;
  4. mêmes tirs, 60 à 85 : effet de Finishing par le côté plus petit que par la précision ; One on Ones et Positioning du gardien gardent leur sens ;
  5. passages d'un seul pas (D-109) : pas de hausse établie ;
  6. tirs, buts, batterie, gardes : hors bande, alerte, rejeu, propriétaire ; hausse des buts entièrement au-dessus de + 1,0 : prévision fausse, arrêt et diagnostic.
- Trois questions au propriétaire, une par une : la loi et sa hausse de buts ; le poids de Finishing ; le périmètre du lot suivant.

### Accord du propriétaire (27/12/2026)

- **Question 1** (« Voulez-vous que je code la règle du côté visé pour tous les tirs, en acceptant environ 0,6 à 0,9 but de plus par match jusqu'à la calibration ? ») : « Oui, code la règle du côté visé pour tous les tirs. » La loi A est accordée pour tous les tirs ; elle revient sur le point 4 de la DEC-308.
- **Question 2** (« Voulez-vous que la finition compte pour 30 % dans le choix du côté, au pied dans la surface ? ») : « Oui, la finition compte pour 30 % ». Contexte `CHOIX_DU_COTE` : Decisions 0,7, Finishing 0,3 ; de loin et de la tête, Decisions seule (DEC-310).

### Code

- `shooting.aim_shares` : seule loi du côté visé ; `_aim_sides` : chances par côté ; `_aimed` et `draw_shot_error` les lisent (mêmes tirages).
- `gardien.as_read_by_shooter` et `BallState.keeper_misplaced` retirés : le tireur lit la vraie place du gardien.
- Le gardien encore au sol est lu de la même façon à la décision (au pied et de la tête), au départ du tir et par l'xG ; avant, l'xG, le côté et le choix de la tête l'ignoraient.

- **Poids 0,7 et 0,3 de `CHOIX_DU_COTE`** (`docs/AUTHORED_RULES.md`, section 2) : paramètre de loi, sans seuil ; ablation : poids de Finishing à 0, même total de buts, Finishing ne change plus le côté (`L100c-variantes.log`) ; contradiction : aucune ; repère réel : non trouvé.

### Protocole de la série avant/après (écrit avant la série)

- **Classification** : systémique (choix de tirer et côté de tous les tirs). **Critère d'arrêt** : critères 1 à 5 ci-dessus.
- **Effet attendu à l'écran** : l'attaquant tire du côté que le gardien laisse ouvert. Indicateur direct : ballons partis du côté nettement moins bon, par match (critère 2).
- **Sonde** : `mesures/l100c_apres.py`, contrôles `mesures/l100c_apres_controle.py`. Avant : `b2f5be7f` (moteur `fe2e6d66…`) ; après : code du ticket. 300 matchs par moteur, graines neuves 6 200 à 6 499, GitHub ; intervalles à 95 %, 4 000 rééchantillonnages, graines appariées.
- **Lecture des critères** :
  - 1 : bas de l'intervalle de la part visée du bon côté au-dessus de 0,80 ; écart moyen à la part prévue de 0,03 au plus ; Decisions 85 moins 60, mêmes tirs, bas de l'intervalle au-dessus de 0 ;
  - 2 : haut de l'intervalle de l'écart sous 0 ;
  - 3 : tests, et qualité inscrite par le moteur égale à la chance selon la part prévue, sous 1e-9 à chaque tir ;
  - 4 : effet de Finishing par le côté moins par la précision, haut de l'intervalle sous 0 ; One on Ones et Positioning du gardien, 60 moins 85 : bas de l'intervalle au-dessus de 0 après ;
  - 5 : bas de l'intervalle de l'écart à 0 ou moins.
- **Puissance** (sur les 300 matchs du diagnostic) : critère 1, environ 750 tirs inégaux, ± 0,02 sur l'écart à la part prévue ; critère 2, 1,22 → 0,55 attendu à tirs égaux (− 0,67 ± 0,17) ; critère 5, ± 0,13 pour une base de 0,69 : une hausse plus petite passerait inaperçue.
- **Limites** : « Decisions 85 moins 60 » (1) et tout le critère 4 sont des calculs de la loi sur les mêmes tirs, pas des comportements observés ; Positioning suppose le gardien arrivé à sa place décalée.
- **Contrôle de validité manqué** (témoin inégal, écart du critère 3 dû à la sonde) : sonde corrigée et série rejouée, pas de retrait du correctif.
- **Contrôle de sonde (27/12/2026), `À CORRIGER`** : coéquipiers lus un pas en retard (un écran déplacé change la chance d'un côté ; critère 3 manqué à tort) ; puissance absente ; choix en une touche comptés dans un témoin. Repris : joueurs lus à l'instant du geste (`match._execute`), scène avec un écran qui bouge, lignes ci-dessus. La validation en cours est arrêtée et rejouée.
- **Second contrôle : `SÉRIE POSSIBLE`**, si les 4 matchs entiers par moteur passent (`L100c-apres-validation.log` : ancien moteur égal au relevé du diagnostic tir par tir ; nouveau moteur, témoins égaux et écart sous 1e-9). Une première relance avait échoué (relais trop strict sur les arguments), corrigée.
- **Validation obtenue (cloud)** : ancien moteur, 4 matchs, 110 tirs identiques au relevé du diagnostic (arrondi à 5 décimales : tolérance du contrôle portée de 1e-9 à 5e-6, avant la série) ; nouveau moteur : témoins 4 sur 4, écart 0 sur 142 tirs, dont 4 têtes et 1 gardien au sol.
- **Batterie, `ECRAN-01`, gardes des dettes** : `l100a1_trois_releves.py`, graines 0 à 99, moteur d'après ; « avant » : relevés `L100b-*-100` (même moteur `fe2e6d66…`, cloud).

### Résultats (27/12/2026, cloud, GitHub, 300 matchs par moteur, graines 6 200 à 6 499 ; `mesures/L100c-comparaison.log`)

| Critère | Avant → après | Lecture |
|---|---|---|
| 1. Bon côté visé, tirs à côtés inégaux (800 et 842 tirs) | 0,489 → 0,954 [0,938 ; 0,968] | tenu |
| 1. Part visée moins part prévue, mêmes tirs | + 0,013 [− 0,002 ; + 0,027] | tenu |
| 1. Decisions 85 moins 60 (calcul de la loi) | + 0,056 [+ 0,054 ; + 0,058] | tenu |
| 2. Ballons partis du côté nettement moins bon, par match | 1,35 → 0,62, écart − 0,73 [− 0,89 ; − 0,58] | tenu |
| 3. Même loi à la décision, au départ et à l'xG | écart 0 sur 10 581 tirs | tenu |
| 4. Finishing : par le côté + 0,002, par la précision + 0,029 | écart − 0,027 [− 0,027 ; − 0,026] | tenu |
| 4. One on Ones, Positioning du gardien (60 moins 85) | + 0,052 [+ 0,047 ; + 0,057], + 0,009 [+ 0,009 ; + 0,010] | tenu |
| 5. Passages d'un seul pas, par match | 0,74 → 0,60, écart − 0,13 [− 0,27 ; + 0,01] | tenu, baisse non établie |
| 6. Tirs par équipe | 16,18 → 17,64, écart + 1,46 [+ 1,02 ; + 1,91], bande 0,81 | **alerte** |
| 6. Buts par match | 6,05 → 5,98, écart − 0,07 [− 0,45 ; + 0,32], bande 0,38 | dans la bande |

- **D'où vient la hausse des tirs** (lecture après coup, `mesures/l100c_hausse.py`) : hors de la surface seulement (10,22 → 13,35 par match, + 3,13 [+ 2,62 ; + 3,64]) ; dans la surface 22,13 → 21,92 (− 0,21 [− 0,96 ; + 0,51] ; `L100c-hausse.log`). Qualité d'un tir de loin inchangée (0,059 → 0,058). Un tireur qui voit le côté ouvert juge son tir meilleur, donc tire plus souvent.
- **Pourquoi les buts ne suivent pas** : buts attendus des tirs + 0,60 [+ 0,42 ; + 0,79], buts sur tir observés + 0,28 [− 0,07 ; + 0,64], buts balle au pied sans tir − 0,35 [− 0,51 ; − 0,19]. Voir l'ensemble des 500 matchs ci-dessous avant de conclure sur les buts.
- Seul face au gardien : tir nettement meilleur ignoré 0,33 → 0,14 par match ; part des décisions qui sont un tir 34 → 38 %.
- **Batterie** (graines 0 à 99, `L100c-batterie.log`) : deux alertes, tirs par équipe 15,96 → 17,43 et tirs dans les 15 s d'une perte 7,03 → 8,00 par match ; face-à-face du gardien 15,82 → 14,62, baisse hors bande (− 7,6 %, bande 6,5 %), rapportée sans alerte ; les neuf autres vertes.
- **Rejeu des alertes** (graines 100 à 199, `L100c-batterie-rejeu.log`) : les deux alertes confirmées, tirs par équipe 16,27 → 18,03 et tirs dans les 15 s d'une perte 6,77 → 8,02 ; une troisième, buts 5,53 → 6,54, + 1,01 [+ 0,26 ; + 1,76].
- **Ensemble des 500 matchs par moteur** (`L100c-ensemble.log`) : buts 5,85 → 6,08, + 0,22 [− 0,08 ; + 0,53] (− 0,07, + 0,31 et + 1,01 selon les lots de graines) ; tirs par équipe 16,15 → 17,67, + 1,52 [+ 1,20 ; + 1,85]. Hausse des buts probable mais non établie, au plus 0,5 par match, sous les 0,6 à 0,9 annoncés ; critère d'arrêt (hausse entièrement au-dessus de + 1,0) non atteint.
- **Tirs après une perte** (`L100c-apres-perte.log`, graines 0 à 199) : 6,90 → 8,01 par match ; leur part dans tous les tirs 21,4 → 22,6 %, écart [− 0,3 ; + 2,6 points] : une hausse propre aux pertes de balle n'est pas établie, elle suit surtout celle de tous les tirs.
- **`ECRAN-01`** (`L100c-ecran.log`) : course inutile 1 535 → 1 499 m par match, attaquant seul 20,0 → 20,1 %, dans la bande ; ligne d'information hors bande : réception libre puis tir en 5 s 4,28 → 5,35 par match (+ 1,07, bande 0,62), même sens. Gardes des dettes : dans la bande (`L100c-gardes.log`).
- **Tests** : suite complète (cloud, 26 min 09) 5 348 passés, 3 échecs, tous des gardes de déclaration : paire Decisions et Long Shots (tir de loin) non déclarée, lecture de Decisions par `shooting.aim_note` non citée, série courante des dettes périmée. Déclarées dans la carte et série mise à jour (moteur et tests inchangés) : les 39 tests des attributs et les 8 des gardes passent. Suite complète rejouée sur l'état final (24 min) : 5 350 passés, 1 échec, le test V1 intermittent du ticket 50 de `docs/known_issues.md` (`test_final_duration_is_identical_for_every_outcome`, match tiré sans graine), sans lien avec ce ticket, passé au rejeu seul. À la revue, un test remplacé par deux qui passent par le moteur (`tests/test_v2engine_visee_tir.py`, 12 passés) : 5 352 au total, moteur inchangé.
- **Alerte sur les tirs, tranchée par le propriétaire (27/12/2026)** : « Oui, j'accepte la hausse des tirs, clôture le L100c » (question : environ 9 % de tirs en plus jusqu'à la calibration, 5,85 → 6,08 buts donnés avec leur incertitude).
- **Déterminisme** : 8 matchs sur 8 par moteur donnent la même empreinte joués deux fois (avec et sans sonde).
- **À vérifier à l'écran** : l'attaquant place du côté laissé libre ; davantage de tirs de loin.

**Estimation révisée (27/12/2026)** : analyse 40 min, sonde et contrat 40 min, développement 40 min, tests 40 min, intégration et vérifications 40 min, total 3 h 20, confiance moyenne ; machine à part : diagnostic 35 min, série avant/après 1 h 10, suite 30 min. Périmètre changé : diagnostic ajouté, B et C sortis si le propriétaire l'accepte.

**Durée réelle** : environ 2 h 30 de travail effectif pour 3 h 20 estimées (− 25 %, déduite de l'horloge, confiance faible) ; machine : suite 24 à 26 min, séries environ 2 h 15 sur GitHub.

## Estimation (09/12/2026, périmée)

| Poste | Durée |
|---|---|
| Analyse | 30 min |
| Développement | 1 h 15 |
| Tests | 30 min |
| Intégration et vérifications | 40 min |
| **Total** | **2 h 55** |

Confiance : moyenne. Temps machine à part : série avant/après de 100 matchs, suite complète.

## Critères d'acceptation (contrat du 27/12/2026)

- [x] Lois, poids et critères d'arrêt écrits avant la série, accord du propriétaire
- [x] Critères d'arrêt 1 à 5 tenus (300 matchs par moteur)
- [x] Critère 6 : rapporté, alerte rejouée sur graines neuves
- [x] Suite complète passée, déterminisme

## Acceptance criteria (09/12/2026, périmés : remplacés par ceux du dessus ; feinte et duel : `L100e`, DEC-311)

- [ ] Constantes figées dans le ticket avant le code
- [ ] Scène : angle fermé, coéquipier démarqué : passe ou feinte préférées au tir ; angle ouvert : tir ; coéquipier devant, latéral ou derrière : les trois passes possibles
- [ ] En match (100 matchs, PC, avant/après) : les 8 métriques du `L106` ; passes en retrait, latérales et en avant toutes non nulles
- [ ] Déterminisme ; suite complète passée

## Comments

- **27/12/2026, passage 1 de l'expert : `APPROVED_WITH_RESERVATIONS`.** Aucune anomalie bloquante.
  - A1 (fond), alerte des tirs après une perte non soumise nommément : question posée avec ses chiffres, propriétaire : « Oui, j'accepte ce tir de plus, relu à la porte 3 » ; inscrite à la DEC-310 et au `L106`.
  - A2 (fond), gestes contre le gardien (dribble, feinte) sans lot ni décision avant la porte 3 : question posée, propriétaire : « Oui, fais le duel avec le gardien avant la porte 3 » ; lot `L100e` créé en phase 3, il bloque le `L106` (DEC-311) ; les anciens critères sur la feinte y passent.
  - A3 à A5 (rédaction) : type et ablation des poids, lignes hors bande de la batterie et de l'écran, `NEXT_ACTIONS.md`, `PLAN_V2.md` et classeur (`L31`, `L83`, `L84`) corrigés.
  - A6 (facultatif) : `scripts/shot_calibration.py` à mettre à jour avant la calibration ; non fait ici.
- **27/12/2026, passage 2 de l'expert : `APPROVED_WITH_RESERVATIONS`.** A1 et A2 du premier passage levées par les décisions du propriétaire ; deux réserves de rédaction (ligne `L100c` de `PLAN_V2.md`, critères de la feinte à recopier au `L100e`), corrigées, avec le motif de l'ordre au `L136`.
- **27/12/2026, contrôle qualité, passage 1 : `REFUSÉ`.** Aucun défaut de comportement ; le branchement de la loi dans `match.py` (gardien au sol et coéquipiers au départ du tir et dans la qualité inscrite, lecture du gardien par le porteur et par la tête) n'était tenu par aucun test. Repris : deux tests par `match._execute` et `match._step_ball` ; six erreurs introduites une par une dans `match.py` les font toutes échouer.
- **27/12/2026, passage 3 de l'expert : `APPROVED`** (avant l'ajout de ces tests).
- **27/12/2026, contrôle qualité, passage 2 : `VALIDÉ`** ; expert, passages 4 et 5 : `APPROVED`, sans réserve (le 5 refait le rapport sur la liste du verrou, sans changement de contenu). Clôture `VALIDÉ`. Non bloquant : la première touche n'a pas de scène propre pour la lecture du gardien.
