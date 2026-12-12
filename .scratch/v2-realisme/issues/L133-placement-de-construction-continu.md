# L133: Placement de construction continu (correction avant l'option (a) du `L132`) : contrat

**Status:** livré (12/12/2026), validé expert + QC

**Origine :** `L132a` (12/12/2026) : 72 % des sauts de place en possession viennent du placement de construction (ticket 25b), appliqué en tout ou rien. Décision du propriétaire du 12/12/2026 : « GO ouverture d'un ticket séparé « correction du placement de construction » avant (a). Pas de code sans contrat d'acceptation écrit. Toute constante demandée me sera soumise une par une. » **Classification : systémique** (cause : la place collective de toute l'équipe en possession est discontinue ; tous les joueurs qui tiennent leur place la lisent). Branche `claude/v2-realisme-L133`, partie de `main` (`a8f0f34`). **Bloque :** le `L132` (rejeu de la série « avant », refigeage des seuils, puis code de (a)).

## 1. Cause (lue dans le code, chiffrée au `L132a`)

- La phase de construction est recalculée à chaque pas, en tout ou rien (`Bloc._update_build_up`, `bloc.py:688-703`). Elle s'allume quand un gardien ou un défenseur a le ballon dans ses 35 m (`builds_up`, `bloc.py:266-269`). Elle s'éteint quand le ballon arrive à un milieu ou que le défenseur porteur sort de sa zone en conduite.
- L'écartement prend trois valeurs (1 ; 0,75 ; 0,5), selon un nombre entier d'adversaires dans la zone (`BUILD_UP_PRESS_COUNT`).
- Le décalage de chaque joueur (jusqu'à 6 m d'avance et 10 m d'écart pour un latéral, `ROLE_PLACE_BUILD_UP`) s'applique donc d'un pas à l'autre : sauts de 4,3 m en médiane, 8,3 m au 90e centile. Les bascules clignotent : 6 à 25 % des états durent moins de 1 s.
- Le seuil de l'axe (`_ON_AXIS_M`, `bloc.py:507`) ajoute 4 % des sauts : un joueur à moins de 1 m de l'axe ne s'écarte pas du tout, et l'écart change de côté d'un coup.
- **Ce qui reste juste** : la décision de construire, la règle de la zone et l'écartement selon le pressing. Seule l'**application instantanée** est en cause. Les décisions du porteur (relance longue 15a, troisième homme 15b1) lisent le porteur et pas la place : elles ne changent pas.

## 2. Changement proposé

1. **Transition dans le temps.**
   - La part du placement de construction appliquée à la place de chaque équipe glisse de 0 à 1 quand la phase s'allume, et de 1 à 0 quand elle s'éteint, en **C1** secondes pour une bascule complète.
   - L'écartement effectif glisse vers sa valeur cible à la même vitesse.
   - Un clignotement de moins de 1 s ne déplace plus la place que d'une fraction du décalage.
   - Pas de hasard, pas d'attribut : c'est la forme collective de l'équipe, pas la perception d'un joueur. ~~Le retard de lecture de chaque joueur reste celui de Teamwork, sans double comptage (R1).~~ Corrigé le 12/12/2026 (Fred) : le placement de construction est lu sans retard individuel (`line_lag_s` ne vaut que pour les lignes, `bloc.py:709-719`) ; toute l'équipe bascule donc ensemble. Défaut existant, non créé par C1 ; l'étendre à Teamwork serait un nouvel effet d'attribut, hors de ce ticket.
2. **Côté de l'écart lu sur la place de départ** (option C, décision du propriétaire du 12/12/2026, remplace la rampe prévue).
   - Le côté vers lequel le joueur s'écarte est lu sur sa place de départ (`player.home_target`), comme `_role_place` (`bloc.py:448-449`), et non plus sur sa place du moment, qui glisse avec le ballon (`BLOCK_SHIFT` 0,3 en largeur) : un central que le bloc fait passer de l'autre côté de l'axe s'écartait vers la mauvaise touche (sauts de l'axe : 4 %, 81 % ballon en vol, là où C1 n'agit pas).
   - Écart appliqué à la place du moment : `y + signe(départ) × écart × écartement`, borné à `BUILD_UP_TOUCHLINE_M` de la touche, jamais vers l'axe (règle actuelle conservée). `_ON_AXIS_M` reste un seuil, mais sur une grandeur fixe (place de départ) : plus de discontinuité dans le temps. Pas de nouvelle constante.
   - Rampe sur 1 m écartée (Fred) : sur la rampe, la place bouge jusqu'à 13 fois plus vite que le `y` du moment ; ballon en vol, elle traverse la rampe à environ 27 m/s : les sauts et le changement de côté restent.
- **Ce qui ne change pas** : les valeurs de `ROLE_PLACE_BUILD_UP`, la zone de 35 m, le décompte des adversaires, les décisions du porteur, l'étiquette « (construction) », qui lit la phase et non la transition.
- **Options écartées** :
  - une hystérésis de zone (nouvelle constante), parce qu'elle ne réduit pas la taille des sauts ;
  - un écartement continu selon la distance des adversaires (nouvelle loi), parce que la transition dans le temps couvre déjà les changements d'écartement.

## 3. Effet attendu chiffré (100 matchs, PC, graines 0 à 99 ; avant = relevé du `L132a`, même moteur que `main`)

| Métrique (sonde `mesures/L132-etape0.py`) | Avant (`L132a`) | Attendu |
|---|---|---|
| Sauts de place dus à la construction, seuil de l'axe compris, par match | 997 | **50 ou moins** (− 95 %) |
| Sauts de place, tous termes, par minute de rôle | 2,89 | **0,95 ou moins** (la glissade légitime, 0,81, plus une marge) |
| Demi-tours de sa place, par minute de rôle | 12,50 | baisse attendue, **11,25 ou moins** (− 10 %) |

- **Raison** : avec C1 secondes pour une bascule complète, la construction déplace la place d'au plus 11,7 m / C1 par seconde, soit le décalage du latéral (6 m et 10 m) pour un style médian (k = 1) ; au style maximal (k = 1,5), 17,5 m / C1 (correction de Fred, 12/12/2026 : 11,7 m n'est pas « à pleine intensité »). Pour C1 ≥ 1,75 s, elle ne fait plus seule un saut de 1 m en 0,1 s, même au style maximal. Cumul possible avec la glissade légitime (P90 4,4 m/s) : quelques sauts résiduels restent possibles à C1 = 3 s, dans le pire cas où les deux vont dans le même sens.
- **Rapportés sans cible**, parce que c'est le rôle de (a) et de son refigeage : demi-tours du joueur (4,84 avant) ; arrêts 3b.

## 4. Effets secondaires surveillés (gardes)

- **Ligne 3b** (porte A) : pas de hausse au-delà de + 5 % (5,50 par minute au `L128`).
- **Autres lignes de la porte A** (1 à 15) : verdicts inchangés. Avec ballon seulement : le coulissement (sans ballon, 0,2617) et les DC figés (5,21) ne doivent pas bouger au-delà de 5 %.
- **Jeu de relance**, en bande de ± 5 % : les indicateurs de relance et de pertes en construction de `bench_series`. La liste exacte est figée et commitée avant la série. La transition retarde l'ouverture des latéraux ; elle ne doit pas changer la relance au-delà de la bande.
- **Volume** (dette n° 10) : km par joueur et course au-dessus de 19,8 km/h par poste, dans ± 5 %.
- La ligne 4 n'est pas fiable avant le `L130` : rapportée sans verdict.

## 5. Plan de mesure

- Métriques, seuils, liste des indicateurs de relance et graines sont commités **avant** la série « après ».
- **Avant** :
  - le relevé du `L132a` (même moteur que `main` : aucun fichier de `v2engine/` changé depuis le `L128`, vérifié par l'empreinte du match 0) ;
  - porte A et `bench_series` : relevés du `L128` s'ils sont réutilisables à l'identique (empreintes), sinon rejoués sur `a8f0f34`.
- **Après** :
  - sonde du `L132a`, 100 matchs, graines 0 à 99 ;
  - porte A complète ;
  - `bench_series` 100 matchs, comparaison appariée.
- Toute alerte est rejouée sur les graines 100 à 199.
- **Ce relevé « après » sert aussi de rejeu de la série « avant » de (a)** (règle A1 du `L132`) : même sonde, mêmes graines, nouveau moteur. Les seuils de (a) en sont refigés (− 10 % pour l'effet, + 5 % pour la garde) et soumis au propriétaire avant le code de (a).

## 6. Constante (soumise au propriétaire, seule, avant le code)

- **C1, durée d'une bascule complète** de la construction.
  - **Choisie par le propriétaire le 12/12/2026 : 3 s** (« 3 s (Recommandé) », après l'avis de Fred). Fondement (Fred) : 11,7 m / 4,0 m/s, plafond de l'allure de possession (`_HOLD_INTENSITY`, `defense.py:166`) = 2,9 s ; le latéral médian suit sa place au trot le plus rapide déjà validé. Même vitesse pour la part et pour l'écartement ; pendant l'extinction, l'écartement reste figé. Repli si la porte rejette 3 s : 4 s.
  - Texte d'origine : À cette vitesse, le décalage du latéral (11,7 m) se fait à 3,9 m/s, une allure de course modérée qu'un joueur peut suivre ; la réorganisation d'une équipe entre relance et possession prend quelques secondes.
  - Bornes du raisonnement : en dessous de 1,75 s (corrigé, style maximal), les sauts subsistent ; au-delà de 5 s, la construction s'appliquerait encore longtemps après que le ballon a quitté la zone.
- Aucune autre constante.

## 7. Critères d'arrêt (une seule clôture, pas de seconde version)

- L'effet de la section 3 sur les sauts dus à la construction n'est pas atteint (plus de 50 par match) : arrêt.
- La ligne 3b remonte au-delà de + 5 %, une ligne de la porte A change de verdict, ou un indicateur de relance ou de volume sort de sa bande : arrêt.
- Les demi-tours de sa place montent : arrêt.
- Arrêt = retour au propriétaire, sans seconde version.

## Estimation

**4 h 45** = analyse 20 min + code 45 + tests 60 (continuité de la place à la bascule, clignotement, rampe de l'axe ; tests existants du 25b adaptés) + lecture des séries 40 + rapport 40 + clôture complète 80. Confiance : moyenne. Au-dessus du seuil de 4 h ; le découpage n'est pas proposé, car les deux parties corrigent la même discontinuité et se mesurent ensemble. Temps machine à part : environ 1 h 30 (sonde 27 min, porte A environ 45 min, `bench_series` 10 min, plus un rejeu éventuel).

## Comments

- 12/12/2026, **décision du propriétaire** : « `L133` : contrat validé, exécution gelée ; C1 et rampe à soumettre séparément avant code. » ; « Dettes 10/11 et 3b : ouvertes, pas de clôture implicite. »
- 12/12/2026, **avis de Fred** (niveau 3 sur les deux questions, soumis au propriétaire) : C1 = 3 s (fondement `_HOLD_INTENSITY`) ; option C (côté lu sur la place de départ) à la place de la rampe, qui ne corrige pas le changement de côté ; corrections du contrat : décalage maximal 17,5 m au style maximal, borne basse 1,75 s, phrase sur le retard de Teamwork inexacte. Entrées DEC-021 et DEC-022 de `docs/DECISION_LOG.md`.
- 12/12/2026, **décisions du propriétaire** : C1 : « 3 s (Recommandé) » ; axe : « C : côté de départ (Recommandé) ». Le compte des niveaux 2 de Fred (DEC-020) ne change pas : ce sont des niveaux 3.
- 12/12/2026, **décision du propriétaire** sur DEC-023 (niveau 2 de Fred, vitesse de l'écartement) : « Même vitesse (Recommandé) ».
- 12/12/2026, **décisions du propriétaire** sur la lecture du résultat (DEC-025, après l'avis de Fred, niveau 3) : lecture (a) à 56,7 : « Accepter, garder 3 s (Recommandé) » ; règle des ± 5 % : « Accepter la correction (Recommandé) » ; demi-tours : « Accepter, reporter à (a) (Recommandé) ».
- 12/12/2026, **clôture** (`/valider-ticket-simulafoot`, base `ca119f0`, empreinte `b325c774…`) : expert APPROVED (passage 1) ; QC VALIDÉ ; décision de clôture VALIDÉ. Aucune anomalie bloquante. Facultatives de l'expert, non appliquées (elles rouvriraient la revue) : A1 docstring de `_ramp_build_up` (borne par cause, le cumul part + écartement double la borne) ; A2 commentaire de `BUILD_UP_RAMP_S` coupé, description du module sans la transition ; A3 import de `_build_up_place` dans le test. Réserves non bloquantes du QC : garde « zéro changement de côté » non mesurée par sonde (prouvée par construction par l'expert : `home_target` jamais réaffecté) ; A2. Points à surveiller : lecture (a) après l'option (a) du `L132` ; basculement synchrone de toute l'équipe (défaut existant) ; seuils de (a) à refiger et soumettre ; lignes 11 (+ 5,4 %) et 14 (− 8,4 %) de la porte A hors bande, non significatives.

## Décisions de Fred

- Niveau 3 : C1 et côté de l'écart (DEC-021, DEC-022), tranchés par le propriétaire.
- Niveau 1 (revue du code, 12/12/2026) : écartement pris directement à la valeur de la phase quand la forme s'installe depuis une part nulle, figé pendant l'extinction, glissant depuis la valeur figée si la phase se rallume ; horloge lue sur `now_s` (pas de changement de signature ; mi-temps vérifiée : même sens de jeu, bloc recréé, part à 0) ; mélange linéaire en x et en y avec ballon seulement, part restante appliquée si l'équipe récupère vite (pas de demi-tour à la récupération).
- Niveau 2 : DEC-023, écartement à la vitesse de la part (1/3 par seconde) au lieu de sa plage entière en 3 s ; soumise au propriétaire avant application (deuxième sur trois, DEC-020) : « Même vitesse (Recommandé) ». Critère d'arrêt : ceux de la section 7.
- Gardes ajoutées sur sa recommandation : 0 changement de côté d'écartement par joueur et par match (sonde) ; tests : place continue à la bascule (écart d'un pas ≤ décalage × 0,1 / 3), clignotement de 0,5 s ≤ 17 % du décalage, écartement qui glisse, central gauche dont la place du moment passe à droite qui s'écarte toujours à gauche, joueur parti sur l'axe sans écart, place continue quand le ballon traverse l'axe en vol.
- Point à vérifier (Fred) : places de départ après la mi-temps (changement de côté).
- Niveau 1 : DEC-024, sonde corrigée `mesures/L133-etape0.py` et lectures (a), (b) déclarées avant le relevé.
- Niveau 3 : DEC-025, lecture du résultat (lecture (a), règle de la ligne perçue, demi-tours), tranchée par le propriétaire.

## Gardes figées avant la série « après » (12/12/2026, avis de Fred, niveau 1)

- **Critères déclarés** (`bench_series --comparer --criteres`, préfixes de `mesures/L133-criteres.txt`, testés seuls à 95 %), contre `mesures/L128-apres-100.json` (moteur identique à `main` hors ce ticket : `git diff 670e48e HEAD -- v2engine scripts` vide) :
  - relance : « longs ballons du gardien, sortie de but (par match) » ; « longs ballons du gardien gardés, sortie de but (part) » ; « sorties de but jouées long (part) » (choix court ou long, receveur choisi sur les positions, `restart.py:166-180`, vérifié) ; « ballons aériens, origine : relance longue : lancés par match » ; « troisième homme par équipe et par match » ; « pertes dans le jeu, perte dans son tiers défensif, par match » ; « grosses occasions de l'adversaire dans les 15 s d'une perte, perte dans son tiers défensif, par match » ;
  - effet rapporté, signé, **sans cible** : « largeur avec ballon (m) » (baisse attendue, faible) ; témoin « largeur sans ballon (m) » (ne doit pas bouger) ;
  - volume (dette n° 10, garde seulement) : « km par joueur de champ, par poste » (chaque poste et « tous ») ; « distance au-dessus de 19,8 km/h » (part et par poste).
- **Règle de lecture** (règle commune des portes, `docs/agents/portes.md`, et `CLAUDE.md`, « Portes ») : alerte = estimation hors de ± 5 % **et** écart significatif ; une alerte est rejouée sur les graines 100 à 199 ; si elle persiste, arrêt et retour au propriétaire (section 7). Une estimation hors bande sans écart significatif est rapportée, n'arrête pas. Raison (Fred) : pour plusieurs gardes, la demi-largeur de l'IC95 sur 100 matchs (5,7 à 10 %) dépasse la bande.
- **Effet** (section 3, sonde `mesures/L132-etape0.py`) et **porte A** (`scripts/porte.py A`, références du `L128` : `L128-apres-100`, `-trace-`, `-suivi-`, `-bloc-` ; banc `L117-apres-100` pour la ligne info) : seuils du contrat, inchangés.
- Le commit avant la série est impossible (le verrou de commit exige une clôture validée, comme au `L128`) : critères écrits ici avant toute série « après », empreinte de `mesures/L133-criteres.txt` ci-dessous.
- Empreinte sha256 de `mesures/L133-criteres.txt`, posée le 12/12/2026 à 18 h 21, avant la série « après » : `c69bdfc767e5a660f83aef01ab573ca542e294c637c31cdb6ff950a7d55c5198`.

## Sonde corrigée et lectures déclarées avant le relevé « après » corrigé (12/12/2026, avis de Fred, niveau 1)

- **Constat** : premier relevé « après » (`mesures/L133-etape0-100.json`, sonde `L132-etape0.py`) : sauts totaux 1 370,5 → 411,0 par match (2,89 → 0,87 par minute de rôle), mesure directe et fiable ; mais attribution « construction 0 » = **artefact de la sonde**, qui isolait le terme par `bloc.build_up` alors que `reference` lit `build_up_share` et `build_up_spread`.
- **Sonde corrigée** : `mesures/L133-etape0.py` (copie ; `L132-etape0.py` inchangé pour le `L132a`) : instantané et remise des trois états, état absent sauté ; seuil de l'axe pour « phase ou part » ; part et écartement enregistrés dans chaque saut. **Contrôle d'égalité** sur l'ancien moteur (`main` `ca119f0`, copie `C:\simulafoot-series\L133-avant`, graines 0 et 1, PC) : mêmes empreintes, mêmes 1 371 et 1 638 sauts, même attribution que `L132-etape0-100.json` : la série « avant » du `L132a` reste la référence, non rejouée.
- **Critère principal inchangé** (section 3) : sauts dont le terme dominant est « construction » ou « construction, seuil de l'axe », 50 par match au plus.
- **Lectures complémentaires déclarées** :
  - (a) sauts qui disparaissent (moins de 1 m) quand la construction reprend son état du pas précédent ; **si le critère principal tient mais que (a) dépasse 50 par match : question au propriétaire** (construction encore responsable de sauts sous un autre terme) ;
  - (b) somme des parts « construction », en mètres par match (rapportée).
- **Hausse de la ligne perçue** (24 491 → 28 459 sauts sur 100 matchs, + 3 968) : expliquée si les sauts masqués avant (cause ii) plus les sauts mixtes après (cause ii + i) couvrent la hausse à ± 5 % ; sinon dégradation non expliquée, question au propriétaire. Cause ii lue sur le relevé « avant » : **60** sauts.
- Correction à l'avis de Fred : le facteur de style va jusqu'à 1,5 (`bloc.py:430-439`), pas 1 ; pire cas (part et écartement au même pas, style maximal) : la construction seule peut approcher 1 m en un pas. Rare ; la lecture (a) le montrerait.

## Résultats (12/12/2026, PC, 100 matchs, graines 0 à 99 ; avant = `L132a` pour la sonde, `L128` pour la porte A et le banc)

| Métrique | Avant | Après | Cible | Verdict |
|---|---|---|---|---|
| Sauts dus à la construction, seuil de l'axe compris, par match (sonde corrigée) | 997 | **0,92** (40 + 52 sur 100 matchs) | 50 ou moins | tenu |
| Sauts de place, tous termes, par minute de rôle | 2,89 | **0,87** | 0,95 ou moins | tenu |
| Demi-tours de sa place, par minute de rôle | 12,50 | **11,82** (− 5,4 %) | 11,25 ou moins | non atteint ; pas d'arrêt (baisse) ; accepté, reporté à (a) (DEC-025) |
| Demi-tours du joueur, par minute (sans cible) | 4,84 | 4,83 | — | rapporté |
| Lecture (a), sauts qui disparaissent sans le changement de construction, par match | — | 56,7 (ligne perçue 5 566 sur 5 667) | question si > 50 | posée ; accepté (DEC-025) |
| Lecture (b), somme des parts « construction », m par match | 4 562,6 | 22,1 | rapportée | — |
| Sauts de ligne perçue purs (part de la ligne seule ≥ 1 m), 100 matchs | 20 468 | 19 203 (− 6 %) | règle corrigée (DEC-025) | hausse totale (24 491 → 28 449) expliquée par les sauts mixtes |

- **Porte A** (`mesures/L133-porte-a.log`) : 25 lignes vertes, 0 rouge, 0 alerte ; 3b 5,503 → 5,512 (+ 0,2 %) ; coulissement 0,2617 → 0,261 (− 0,3 %) ; figés 5,21 → 5,42 (+ 4,0 %, non significatif).
- **Banc** (`mesures/L133-comparaison.log`) : 29 critères déclarés, 0 significatif ; 3 608 indicateurs, 0 significatif après Benjamini-Hochberg. Hors de ± 5 % sans écart significatif (rapportés, n'arrêtent pas, règle de lecture) : « ballons aériens, relance longue, lancés par match » − 6,3 % ; « grosses occasions de l'adversaire dans les 15 s d'une perte dans son tiers défensif » − 6,2 % (sens favorable). Largeur avec ballon + 0,007 m ; km et course rapide de chaque poste dans ± 2,1 %.
- **Déterminisme** : deux relevés indépendants de la sonde (`L133-etape0-100.json`, `L133-etape0c-100.json`) : mêmes empreintes et mêmes sauts, match par match.
- **Garde « zéro changement de côté »** : non mesurée par une sonde ; tenue par construction (côté lu sur `home_target`, DEC-022) et par le test `test_a_centre_back_pushed_across_the_axis_still_opens_towards_his_own_touchline`. Restent 52 sauts « seuil de l'axe » sur 100 matchs (franchissement du seuil de 1 m, pas changement de côté), 1,04 m de médiane.
- **Suite** : ce relevé sert de série « avant » de l'option (a) du `L132` (règle A1) ; seuils de (a) à refiger et à soumettre au propriétaire ; relire la lecture (a) après (a) (DEC-025).
