# L99: Passes qui traversent le bloc : risque réel des passes entre deux ou trois adversaires

**Lot créé le 09/12/2026** (visionnage d'un match par le propriétaire : incohérences jugées rédhibitoires ; propositions de tickets analysées et tranchées par Claude, confrontées au code réel). Constat à l'écran : des passes axiales partent à travers deux ou trois adversaires, là où un joueur réel décalerait sur le côté.

**Ce qui existe déjà, lu dans le code (09/12/2026), à confirmer par le diagnostic :**

- La chance de coupe d'une passe compte chaque adversaire près de la trajectoire, mais à partir du deuxième son poids est atténué (`possession.CUT_SHADOW = 0.8`, ombre du `L38b`, réglée sur les issues mesurées).
- Le `L43a` (livré) compte le risque d'une option qui FINIT en zone saturée, pas celui de la trajectoire qui TRAVERSE un groupe d'adversaires.
- À l'exécution, la coupe est physique (un adversaire atteint le ballon) : si ces passes réussissent trop souvent, la cause est la portée ou la réaction des défenseurs sur la ligne ; si elles échouent souvent, c'est le choix.
- La proposition « bonus de contournement » n'est pas retenue telle quelle : un bonus ajouté au choix fabriquerait un style. Le contournement doit gagner parce que la passe à travers le bloc est jugée à son vrai risque.

**What to build :**

1. **Diagnostic d'abord (mesure, jeu inchangé)** : passes selon le nombre d'adversaires à moins de 2 m et à moins de 4 m de la trajectoire (0, 1, 2, 3 et plus) ; pour chaque groupe, part des passes jouées, chance évaluée par le passeur, réussite réelle, et existence d'une option de décalage libre au même moment. Repère réel à rechercher (réussite des passes qui franchissent une ligne, passes entre les lignes).
2. **Correction selon la cause, proposée au propriétaire** : chance évaluée trop haute → revoir l'ombre pour les trajectoires qui traversent un groupe serré (évaluation alignée sur la réussite réelle) ; réussite réelle trop haute → revoir l'atteinte du ballon par les défenseurs sur la ligne ; les deux si besoin.
3. **La passe verticale ouverte reste jouée** : quand la ligne est réellement libre, un joueur à Vision élevée la voit et la joue ; Vision et Decisions restent les seuls attributs du choix.

**Attributs :** Vision (voir l'option de décalage), Decisions (choisir), Passing (exécution) ; Anticipation des défenseurs (couper la ligne). Rayons existants. Rayons et règle anti double comptage : `docs/CARTE_ATTRIBUTS_V2.md`.

**Blocked by :** aucun lot ouvert.

**Lien :** `L43a` (zone saturée, livré), `L95` (passes en retrait : même monnaie de valeur), `L41` (lignes de passe anticipées : nourrit la lecture des lignes), `L45` (soutien qui offre le décalage), `L44` (pressing et solutions).

**Bloque :** `L80`.

**Status:** livré (21/12/2026), validé expert + QC. Clos en mesure seule (aucun fichier de `v2engine/` ni de `tests/`), décision du propriétaire du 21/12/2026 (DEC-205).

## Contrat de l'étape 1 (DEC-203, Fred niveau 1, 21/12/2026, écrit avant la série)

Prémisse : la table de coupe est ajustée sur les issues du moteur (L38b ; garde K1 : 0,874 évaluée contre 0,875 non perdue). Un écart évaluée / réussie nul ne prouverait donc rien : le diagnostic décompose l'écart en quatre maillons (perception P, modèle M, exécution E, choix C) et le confronte au réel.

- **C1. Classification et critère d'arrêt.** Étape 1 : mesure seule. Correctif éventuel : **systémique** sur la cause (loi de coupe lue par `decision`, `off_ball`, `occasion`, `joueur_libre`, `v2_indicators` ; exécution commune à toutes les passes ; portée couplée à D-43 et `L187`), il attend la porte 2. Critère d'arrêt : une seule série de sonde, 100 matchs, graines 0 à 99, PC, 18 processus, à la révision de base ; graines 100 à 199 seulement si l'issue est ambiguë ; aucune seconde version de la sonde après lecture (une correction d'instrument s'écrit ici avant toute nouvelle série, DEC-185) ; aucun correctif codé sans décision du propriétaire.
- **C2. Population.** Passes de jeu au sol (ni remise en jeu, ni passe en l'air, ni centre), comme K1 ; passes en profondeur et d'anticipation gardées, strate rapportée à part.
- **C3. Comptage.** Positions au lancement pour M et E, à la décision pour P et C. Segment principal : passeur → receveur visé tel que la passe le vise au lancement (`aimed` : position du receveur, ou point de réception d'une passe en profondeur ; libellé corrigé le 21/12/2026, réserve A5 de l'expert) ; sensibilité : passeur → point visé tiré (`aim`, après l'écart d'exécution : regroupement conditionné à l'issue, non interprétable comme verdict). Adversaire compté si 3 m (`_NEAR_PASSER_M`) < avancée < longueur et écart perpendiculaire < 2 m (principal) ou < 4 m (sensibilité). Exclus mais rapportés : près du passeur, au-delà du receveur. Groupes 0, 1, 2, 3 et plus ; strates de longueur < 10, 10-25, > 25 m ; groupes de 2 et plus en « porte » (des deux côtés de la ligne) ou « file » (d'un seul côté).
- **C4. Chance évaluée (sans tirage).** p_vu (adversaires perçus passés au choix, capturés en argument), p_vrai_déc (vrais adversaires à la décision), p_lancement (au lancement, comme K1), keep_coupe (part coupe seule, sans la précision).
- **C5. Issue.** Non perdue / perdue sur coupe en vol / perdue après imprécision (définitions 18g et 18h, sonde L139a) ; premier toucheur adverse : compté dans la bande / lecteur hors bande / autre.
- **C6. Indicateurs** (bande de 2 m, IC à 95 % par bootstrap sur les matchs, 2 000 tirages) :
  - **M** : E_mod(g) = moyenne de p_lancement − part non perdue ; pivot : E_mod(2+) − E_mod(0) ; secondaires : coupe prévue contre observée, porte contre file.
  - **P** : E_perc(g) = p_vu − p_vrai_déc ; pivot : écart 2+ contre 0.
  - **E** : par adversaire compté, atteignable à temps (`defense.arrival_time_s` + délai de réaction, loi DEC-188, contre l'instant du passage du ballon), lecteur ou non, premier toucheur ou non ; Δ_exec(g) = non perdue observée − non perdue prévue si les atteignables non lecteurs coupaient au taux mesuré des atteignables lecteurs ; pivot : écart 2+ contre 0-1 ; rapportée : part des passes 2+ qui passent avec au moins un atteignable non lecteur. Cause candidate tirée du modèle, jamais preuve de réalisme.
  - **C** : décalage disponible = option évaluée de passe au sol vers un autre coéquipier, de groupe 0 ou 1, de valeur réelle (`value`) au moins égale à la passe jouée (relation d'ordre, aucun seuil) ; variante « vue » (`seen_value`) ; rapportés : coéquipier libre de groupe 0 hors des options évaluées (Vision), part des passes 2+ qui étaient le meilleur choix réel ; référence de bruit : même mesure sur les passes 0-1.
  - Part jouée et réussite par groupe, strate de longueur et strate de densité (défenseurs à moins de 10 m du passeur, terciles) ; témoins de la règle 4 (buts, tirs, face-à-face) lus sur le banc de la même série, sans verdict.
- **C7. Repère réel.** R1 (données présentes) : part des passes **réussies** de groupe 2+ (2 m, avancée > 3 m) dans le suivi SkillCorner (20 matchs ; passe réussie = changement de porteur dans l'équipe ; segment pris à la dernière image du passeur), même calcul sur le moteur ; sensibilité sans les passes avec un joueur non détecté à moins de 8 m ; Metrica rapporté sans verdict. R2 (réussite par groupe, ratées comprises) : sous réserve du fichier d'événements SkillCorner (question A au propriétaire), sinon « non trouvé ».
- **C8. Validation de la sonde (DEC-185), avant la série.** Extension de `.scratch/v2-realisme/mesures/L139a-sonde.py` ; empreintes identiques au banc ; calibration à 7 tranches identique à `L38b-analyse.py controler` ; 10 passes moteur et 5 passes réelles vérifiées à la main ; témoin : la part non perdue décroît du groupe 0 au groupe 2+ (IC qui exclut 0) ; contrôle positif : les lecteurs atteignables coupent plus que les non atteignables (IC qui exclut 0) ; sinon instrument invalide, pas de verdict. Essai de 2 matchs : contrôle technique seul, sans lecture.
- **C9. Issues écrites avant la série (DEC-108, règle 3).**
  - **Négatif** (pivots M, P, E, C sans écart défavorable, R1 non positif) : clôture en mesure seule, fréquence du constat rapportée, dette nommée dans `docs/DETTES.md` si R2 manque, porteur proposé au propriétaire.
  - **Positif M seul** : étape 2 = réajustement de la table par la méthode L38b avec la géométrie porte / file, aucune valeur à la main ; constante proposée au propriétaire, garde K1, attend la porte 2.
  - **Positif P** : cause dans la perception, hors levier du L99 ; dette, porteur au propriétaire.
  - **Positif E** (ou R1 positif avec M et P négatifs) : cause dans l'exécution (lecture tout-ou-rien par Anticipation, portée), couplée à D-43 et `L187` ; aucun correctif dans le L99 ; rattachement au propriétaire.
  - **Positif C seul** : choix (Decisions, Vision) ou valorisation (`option_value`) ; au propriétaire.
  - **Plusieurs maillons** : contribution de chacun en points de non perdue ; le propriétaire tranche.
  - **Ambigu** (IC d'un pivot qui chevauche 0, signe opposé dans la strate 10-25 m, verdict différent à 4 m, ou excès 2+ qui disparaît par strate de densité, alors grappes D-49) : extension graines 100 à 199, puis le propriétaire.
- Niveau 3 annoncé : téléchargement des événements SkillCorner (question A) ; suite de toute branche positive ; critère « forte baisse » (question B, posée à la fin de l'étape 1 ; recommandation de Fred : « écart évaluée / réussie aligné par groupe, et part des passes réussies 2+ dans l'intervalle réel quand il existe »).

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 30 min |
| Diagnostic (mesure) | 45 min |
| Développement | 1 h |
| Tests | 30 min |
| Intégration et vérifications | 40 min |
| **Total** | **3 h 25** |

**Réestimation du 21/12/2026 (annoncée au propriétaire au lancement, contrat DEC-203) :** étape 1 seule, 3 h 30 à 4 h (contrat 30 min, sonde et validation DEC-185 1 h 45, repère R1 1 h, analyse et rapport 1 h, hors clôture) ; correctif éventuel environ 2 h, réestimé avec la cause. Confiance moyenne.

Confiance : moyenne. Temps machine à part : série diagnostic de 100 matchs, série avant/après de 100 matchs (environ 10 min chacune, PC), suite complète.

## Acceptance criteria

- [x] Diagnostic rapporté (100 matchs, PC) par nombre d'adversaires sur la trajectoire : part jouée, chance évaluée, réussite réelle, décalage disponible ; repère réel sourcé (SkillCorner, 20 matchs, R1 et R2)
- [x] Cause et correction validées par le propriétaire avant le code : plusieurs maillons (M, P, C), aucun code dans le `L99` (DEC-205)
- [ ] ~~Scène : axe fermé par trois adversaires, coéquipier libre décalé : le passeur moyen choisit le décalage ; ligne axiale ouverte : le passeur à Vision élevée joue la verticale~~ — sans objet (aucun correctif ; transférée au lot porteur de D-51 et D-52)
- [ ] ~~En match (100 matchs, PC) : part des passes jouées à travers deux adversaires ou plus en forte baisse (seuil posé après le diagnostic), écart chance évaluée / réussite réelle réduit pour ce groupe ; passes réussies et buts dans le bruit ou écart expliqué~~ — sans objet ; critère reformulé et transféré au lot porteur de D-51 et D-52 (décision du propriétaire du 21/12/2026, « Reformuler », DEC-205)
- [x] Déterminisme : sonde neutre (empreintes 100/100 identiques à la référence, deux séries) ; suite complète passée (compte au rapport de clôture)

## Comments

**21/12/2026 — Repère R2, téléchargement autorisé par le propriétaire** (« Oui, télécharge les 20 fichiers {id}_dynamic_events.csv dans data/externe/, même source et même licence que le suivi. 2. Avant la série : vérifier sur le premier fichier que le receveur visé est bien donné ; signaler taille réelle, durée et empreintes ; si ce n'est pas le cas, le noter « non trouvé » et ne pas l'utiliser. 3. Référence à lire avec ses limites : 20 matchs, unité = match, pas de confirmations indépendantes ; le repère « passes ratées » reste un ordre de grandeur. »)

- Téléchargés le 21/12/2026 dans `data/externe/skillcorner/<id>/<id>_dynamic_events.csv` (hors git, comme le suivi), depuis `raw.githubusercontent.com/SkillCorner/opendata` (licence MIT, citer SkillCorner) : 20 fichiers, 90 874 136 octets au total (3,8 à 5,5 Mo chacun), 11,3 s. Fichiers servis en clair (pas de pointeur Git LFS) : aucune empreinte publiée à comparer ; empreintes sha256 relevées au téléchargement dans `.scratch/v2-realisme/mesures/L99-evenements-skillcorner.json`.
- Vérification sur le premier fichier (match 2017461, 4 142 événements, 322 colonnes) : 654 possessions terminées par une passe, receveur visé (`player_targeted_id`) renseigné pour les 654, ratées comprises (517 réussies, 134 ratées, 3 hors-jeu). **Receveur visé donné : R2 utilisable.**
- Limites relevées : `high_pass` et `pass_distance` sont vides pour les passes ratées (166 `high_pass` vides) : le tri passe au sol / en l'air des ratées se fera par la hauteur du ballon dans le suivi ou restera non séparé (à écrire avant la série) ; « ratée » mêle coupe, sortie et mauvais contrôle. Lecture du propriétaire : 20 matchs, unité = match, sans confirmation indépendante ; le repère des passes ratées reste un ordre de grandeur.
- **Tri sol / air des passes réelles, écrit avant la série (instrument, pas une constante produit)** : passe en l'air si `high_pass` est vrai ; si `high_pass` est vide, si la hauteur du ballon dans le suivi (`ball_data.z`) dépasse 1 m sur la première seconde après `frame_end` (sensibilité 2 m) ; hauteur inconnue sur toute la seconde : passe gardée, comptée à part. R2 rapporté aussi sans tri (toutes passes). Segment réel : passeur à `frame_end` → receveur visé (`player_targeted_id`) à la même image ; comptage C3 identique au moteur.
- **Série 1 et validation (21/12/2026, `L99-sonde-100.json`, 100 matchs, PC, 18 processus, 736 s)** : empreintes 100/100 identiques à `L23c-sonde-100.json` ; 124 724 passes au sol résolues, toutes reliées à leur décision ; groupes à 2 m : 0 = 110 363, 1 = 13 277, 2 = 999, 3+ = 85 ; témoin de décroissance tenu, + 0,538 [+ 0,511 ; + 0,564] ; **contrôle positif C8 en échec**, lecteurs atteignables − hors d'atteinte = − 0,123 [− 0,146 ; − 0,101] (`L99-validation.log`, strates `L99-validation-strates.log`) ; aucun pivot calculé. K1 reproduit par `L38b-analyse.py controler` (`L99-controle-K1.log`).

### Amendement d'instrument (DEC-204, Fred niveau 1, 21/12/2026), avant toute lecture des pivots (DEC-185, point 4)

Échec constaté : contrôle positif C8, lecteurs atteignables contre lecteurs hors d'atteinte, − 0,123 [− 0,146 ; − 0,101]. Cause d'instrument, lisible dans le code : la loi d'atteinte reprenait `reaction_delay_s`, délai de changement de situation de l'équipe (`anticipation.py:30-39`) et non réaction au départ d'une passe. Elle donnait ce délai à un adversaire déjà sur la ligne. Aucun pivot (M, P, E, C) n'a été calculé.

1. **Atteignable = éligible à la lecture** : condition de `anticipation.pass_readers` (`anticipation.py:62-69`) reproduite sans le tirage, sur les mêmes entrées que le moteur (départ, vitesse du ballon au lancement, point visé `aimed`) : couloir de `READING_LANE_M`, point le plus proche avec avancée bornée à [0, longueur], distance / vitesse de pointe effective ≤ avancée / vitesse du ballon. Aucun délai de réaction, aucune portée ajoutée. La loi DEC-188 n'est plus utilisée dans le L99.
2. **Contrôles de reproduction (durs)** : 100 % des lecteurs journalisés sont éligibles ; part de lecteurs parmi les éligibles dans l'intervalle à 95 % de la moyenne de `read_pass_probability(Anticipation)` sur ces éligibles. Sinon, instrument invalide.
3. **Strates d'avancée** : terciles d'avancée des adversaires comptés (règle d'ex aequo et repli de DEC-198). Les écarts se combinent par différence de risque de Mantel-Haenszel, intervalle à 95 % par bootstrap sur les matchs. Rang « premier compté sur le trajet » rapporté en secondaire, sans verdict.
4. **Contrôle positif (remplace C8 pour E)** : parmi les lecteurs éligibles, terciles de la marge d'avance (avancée / vitesse du ballon − distance / vitesse de pointe), dans les strates d'avancée. Valide si l'écart combiné entre le tercile de forte marge et celui de faible marge, sur la part « premier au contact », a un intervalle qui exclut 0 dans le bon sens.
5. **Indicateur E** : écart lecteurs moins non-lecteurs éligibles sur la part « premier au contact », combiné par strate. Contrefactuel Δ_exec : les éligibles non-lecteurs coupent au taux des lecteurs éligibles de leur strate. Pivot : différence des différences entre groupes 2+ et 0-1, inchangé.
6. **Portée du contrôle** : le contrôle positif ne conditionne que E. M, P et C restent conditionnés au témoin de décroissance (tenu) et à la reproduction de K1. Si le contrôle du point 4 échoue : E « non concluant, instrument limité », sans seconde correction.
7. **Stockage** : vitesse et point visé du ballon ; pour chaque adversaire : position, vitesse de pointe effective, distance au point le plus proche, avancée, lecteur ou non, marge. Les variantes calculées après coup sont rapportées en sensibilité, jamais en verdict.
8. **Série** : `L99-sonde-100.json` ne contient pas la vitesse de pointe effective des adversaires : une série unique de 100 matchs (graines 0 à 99, PC, 18 processus, même révision), validation DEC-185 refaite (empreintes, K1 reproduit, 10 passes vérifiées à la main, points 2 et 4) avant toute lecture. Aucune autre version.
9. **Constat K1 hors ticket** : 2 tranches hors de l'intervalle (0,80-0,85 : + 1,0 ; 0,90-0,95 : − 0,4), écart global − 0,04 (`L99-controle-K1.log`). Inscrit aux décisions de niveau 3 en attente de la porte 2 ; aucune action dans le L99 ; cité au rapport du maillon M.

Réserve de Fred pour l'expert : la règle change après un essai vu ; la justification (délai hors de son domaine, règle d'atteinte propre au moteur, lisible dans le code) doit tenir sans cet essai, sinon niveau 3.

- **Essai technique de la sonde** (`l99_sonde_passes_bloc.py`, 2 matchs, PC, sans lecture des pivots) : empreintes identiques à la référence (`L23c-sonde-100.json`, moteur inchangé depuis `f3c0d672`) 2 sur 2 ; toutes les passes au sol reliées à leur décision, lecteurs renseignés ; effectifs indicatifs : groupe 2+ environ 1,5 % des passes au sol.


**21/12/2026 — Série 2 (`L99-sonde2-100.json`, 100 matchs, PC, 18 processus, 732 s) et verdict de l'étape 1.**

- Validation DEC-185 / DEC-204 (`L99-validation2.log`) : empreintes 100/100 identiques à `L23c-sonde-100.json` ; reproduction de l'éligibilité 74 264 lecteurs sur 74 264 ; part lue 0,5519 contre 0,5529 attendue [0,5504 ; 0,5554] ; témoin de décroissance + 0,538 [+ 0,511 ; + 0,564] ; K1 identique à la série 1 (`L99-controle-K1-serie2.log`) ; 10 passes vérifiées à la main, cohérentes (`L99-verif-main.log`). Contrôle positif par la marge en échec (− 0,118 [− 0,169 ; − 0,069] ; marge et avancée presque confondues) : **E non concluant, instrument limité** (DEC-204, point 6), sans autre correction.
- Pivots (`L99-pivots.log`, 2 m, bootstrap par match) : **M** + 0,041 [+ 0,015 ; + 0,067] (4 m : + 0,016 [+ 0,005 ; + 0,028] ; 10-25 m : + 0,052 ; > 25 m : − 0,008 ; densité haute + 0,055 [+ 0,015 ; + 0,093], basse non significative) ; **P** + 0,166 [+ 0,154 ; + 0,180] ; **C** décalage réel + 0,443 [+ 0,426 ; + 0,459], décalage vu (le passeur voyait lui-même mieux) 77,4 % contre 44,7 %, + 0,327 [+ 0,300 ; + 0,352] ; meilleur choix réel 3,2 % des passes 2+ ; E (sans verdict) : lecteurs − non-lecteurs éligibles + 0,224, Δ_exec 2+ − 0-1 + 0,070.
- Repère réel (`L99-reel.log`, SkillCorner, 20 matchs, 16 055 passes ; lecture du propriétaire : ordre de grandeur) : R1 réel 0,0056 [0,0042 ; 0,0073], moteur 0,0033 [0,0029 ; 0,0036] (**R1 non positif**) ; part jouée 2+ au sol : réel 0,98 % (tri à 1 m) à 1,25 % (tri à 2 m), moteur 0,87 % ; réussite des passes 2+ (groupe 2) : réel 0,536 [0,462 ; 0,610] (1 m) ou 0,432 [0,356 ; 0,512] (2 m), moteur reçue 0,308, non perdue 0,368.
- Sensibilité « point visé tiré » (C3) : pivot M + 0,169 [+ 0,147 ; + 0,192] avec `g2_aim` (`L99-pivots.log`) ; **non interprétable** : `aim` est le point retourné après le tirage de l'écart d'exécution, le groupe est donc conditionné à l'issue ; rapporté sans verdict (réserve A5 de l'expert).
- Témoins de la règle 4 (C6) : la sonde est neutre (empreintes 100/100 identiques à `L23c-sonde-100.json`, elles-mêmes identiques au banc `L23c-base-100.json`, même révision du moteur) : buts 6,26 par match [5,68 ; 6,84], tirs 17,67 par équipe [16,70 ; 18,64], face-à-face du gardien 20,69 par match [19,44 ; 21,94] (`L23c-base-100.log`) ; sans verdict (réserve A4 de l'expert).
- Compléments descriptifs (Fred niveau 1, sans verdict, `L99-complements.log`, produit par `l99_analyse.py complements`), même population (groupe à la décision, passes 2+, n 1 023) : surestimation totale 20,4 points = perception 17,4 + délai décision → départ 0,6 + modèle 2,4 ; test sélection / défaut (approché sur les valeurs, la chance des options non jouées n'est pas stockée) : options 2+ non jouées aussi surévaluées (écart vue − réelle + 0,0012 contre 0,0000 pour les options de groupe 0 ; part surévaluée 32,9 % contre 23,2 %), options 2+ jouées bien plus (+ 0,0066 ; 56,8 %) : défaut systématique de perception, amplifié par la sélection ; part due au goût du risque non stockée.
- **Verdict C9 (Fred, niveau 1) : plusieurs maillons positifs (M, P, C), E non concluant, R1 non positif, aucune clause d'ambiguïté déclenchée** ; le propriétaire tranche (Fred, niveau 3 : Q1 suite et porteurs, Q2 critère « forte baisse »).

**21/12/2026 — Décision du propriétaire et clôture (DEC-205).** Q1 : « Clore, 3 dettes (Recommandé) » ; Q2 : « Reformuler (Recommandé) ».

- **Classification** : mesure seule (aucun fichier de `v2engine/` ni de `tests/` contre `033a811f`) ; tout correctif futur est systémique (DEC-203, C1). **Critère d'arrêt** tenu : deux séries au total (la seconde imposée par l'amendement DEC-204, écrit avant toute lecture), aucune seconde version après lecture, aucun code.
- **Dettes** (`docs/DETTES.md`) : D-50 (modèle de risque, + 4 points) portée par la porte 2 (`L54`) avec le constat K1 ; D-51 (perception, + 17 points) et D-52 (choix contre sa propre lecture, 77 % contre 45 %) : porteur à nommer — cas restant, rendez-vous phase 4, en fin de phase avant `L144`, créé à la reprise (DEC-108), diagnostic d'abord. Aucune dette côté exécution défensive (E non concluant ; le moteur est déjà sous le réel en réussite ; D-21 sur `L164`).
- **Critère « forte baisse » reformulé** pour le lot porteur (texte en D-51).
- **Constat K1 hors ticket** : décision de niveau 3 en attente à la porte 2 (fiche `L54`).
- **Décisions de Fred** : DEC-203 (niveau 1, contrat), DEC-204 (niveau 1, amendement d'instrument ; réserve : la règle change après un essai vu, justification lisible dans le code), DEC-205 (niveau 3, soumise et validée par le propriétaire). Aucune décision de niveau 2.
- **Leçon** (section 9 de `docs/agents/revision-feuille-de-route.md`) : une loi d'atteinte reprise d'un autre contexte (DEC-188, délai de réaction d'équipe) ne vaut pas pour une passe en vol ; l'instrument reprend la règle d'atteinte que le moteur applique lui-même.
- **Durée** : estimée 3 h 30 à 4 h (étape 1, hors clôture) ; réelle environ 2 h 30 de travail effectif (hors séries : 2 × 12 min, et hors attentes de Fred) ; écart − 30 % à − 37 % : sonde reprise du `L139a` et analyse écrite pendant la série, contrats de Fred rendus d'un seul passage.

**21/12/2026 — Clôture, passage 1 de l'expert : APPROVED_WITH_RESERVATIONS ; QC VALIDÉ.**

- A1 FOND (aucun calcul de puissance déclaré avant la série, DEC-148, leçon du `L23b`) : **acceptée par le propriétaire le 21/12/2026** (« Accepter (Recommandé) ») ; défaut de méthode reconnu : la puissance n'a pas été déclarée avant la série ; constatée a posteriori, elle est sans effet sur le verdict (détections positives, intervalles excluant largement 0 ; un manque de puissance n'aurait pu produire qu'un faux négatif) ; calcul de puissance exigé au contrat du lot porteur de D-51 et D-52 (inscrit en D-51).
- A2 FOND (5 passes réelles non vérifiées à la main, C8) : **acceptée par le propriétaire le 21/12/2026** (« Accepter (Recommandé) ») ; vérification faite le 21/12/2026 (`L99-verif-main-reel.log`, mode `--verifier` de `l99_reel_passes_bloc.py`) : 2 passes au sol de groupe 2+ (une réussie, groupe 3 ; une ratée, groupe 2), 1 passe 2+ triée en l'air (ballon à 3 m), 2 passes de groupe 0 ; comptes à 2 et 4 m, exclusion des adversaires à moins de 3 m d'avancée et tri sol / air corrects ; avancée et écart recalculés à la main pour un adversaire (16,44 m et 0,70 m) ; référence réelle validée.
- A3 FOND (écart non rangé : passes frôlées par un seul adversaire, non perdue 0,592 contre réussie 0,750 à 0,801 dans le réel) : **acceptée par le propriétaire le 21/12/2026** (« Rattacher à D-21 (Recommandé) ») ; constat rattaché à D-21, porteur `L164` (phase 2), avec ses limites ; aucun correctif dans le `L99`.
- A4, A5, A6 RÉDACTION corrigées (témoins de la règle 4 cités ; libellé du segment C3 corrigé et sensibilité « point visé tiré » rapportée avec sa mise en garde ; mode `complements` ajouté à `l99_analyse.py`, D-51 et D-50 reformulées) ; à vérifier par l'expert au passage suivant.
- A7 FACULTATIF (contrôle positif de E à rang égal sur le trajet) : noté pour la reprise.

**21/12/2026 — Clôture, passage 2 : expert APPROVED ; QC VALIDÉ ; clôture VALIDÉ.** Réserves FOND A1 à A3 acceptées par le propriétaire (voir passage 1), suite vérifiée par l'expert (recalcul à la main de deux passes réelles) ; A4 à A6 RÉDACTION vérifiées corrigées. Facultatifs : intitulé « par équipe / par match » ambigu dans `L23c-base-100.log` (sans effet) ; A7 du passage 1 pour la reprise.
