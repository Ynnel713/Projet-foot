# L128: Retour à sa place : une seule lecture de l'allure (correctif du double comptage Teamwork / Work Rate)

**Origine :** diagnostic `L126` (12/12/2026), double comptage **confirmé** sur le critère déclaré avant les séries. Dette n° 6 du tableau des dettes (`docs/agents/portes.md`).

**Constat mesuré (`L126`, PC, 100 matchs par profil) :** la loi de retour du `L119` (`cerveau.py:509, 525, 583`, rôles `replacement` sans ballon, `tenir sa place` en possession et garde derrière le ballon pendant l'attaque de la surface) calcule l'allure demandée comme `replacement_intensity` (Work Rate) × `return_share` (Teamwork, `min(1, écart / tolérance)`). Entre 99 et 11, à distance égale de sa place, Teamwork fait varier l'allure demandée de + 42 % à + 363 % sous 9 m (nul au-delà), Work Rate de + 36 % à + 56 % à toute distance (deux rôles de retour, sans ballon et en possession). Deux lectures séparées calculent donc le même effet visible, la vitesse de retour à sa place. C'est le double comptage de R1. Le repli après la perte n'est pas concerné : il passe par un contexte déclaré (Work Rate 0,7, Teamwork 0,3), donc un seul calcul.

**Options (au propriétaire, avant tout code) :**
1. **Contexte déclaré « retour à la place »** : les deux attributs dans un contexte du registre (`v2engine/contextes.py`), avec poids et une seule courbe d'allure, sur le modèle du repli. La loi proportionnelle à l'écart reste. Il faut proposer des poids (constante produit).
2. **Teamwork décide, Work Rate règle l'allure** : la tolérance de Teamwork décide seulement s'il revient, sans moduler l'allure, et Work Rate fixe l'allure. Risque connu : le cycle arrêt, départ, arrêt que le `L119` a supprimé (leçon `L98c`) revient si la décision redevient tout ou rien.
3. **Allure proportionnelle à l'écart sans Teamwork** : le gain de la loi proportionnelle est dérivé d'une grandeur déjà existante, sans attribut nouveau. Teamwork garde seulement les décisions de bloc (quitter le bloc, suivre le pressing, garde). La tolérance n'est plus lue pour l'allure.

**Blocked by :** — **Bloque :** porte D (`L124`) : réserve écrite tant que le correctif n'est pas cadré (critère d'arrêt du `L126`).

**Status:** livré (12/12/2026), validé expert + QC

## Estimation

**4 h 10** = analyse 40 min (faite : lecture, consultation de Fred, contrat) + code 20 (`bloc.py` : part et temps de retour ; aucun changement de `cerveau.py`) + tests 40 (unitaires et scène) + sondes alignées 20 + lecture et rapport 50 + clôture complète 80. Confiance : moyenne. Temps machine à part : environ 1 h 30, en séries successives (profils Teamwork et Work Rate après, environ 18 min chacun ; série de porte avant et après, 100 matchs chacune, environ 12 min chacune ; suite complète environ 3 min).

## Contrat (écrit avant code, 12/12/2026)

Décision du propriétaire du 12/12/2026 : « GO pour L128, option 3 — mais contrat écrit avant code, et L125 complémentaire APRÈS L128, pas avant ».

**Ce qui change dans le jeu.** Un joueur qui revient à sa place y revient à l'allure de son Work Rate, quelle que soit sa discipline (Teamwork), jusqu'à 1 m de sa place. Dans ce dernier mètre, il ralentit en proportion de l'écart. Aujourd'hui, un joueur peu discipliné ralentit dès 9 m, un joueur discipliné dès 2 m. Teamwork garde ses autres rôles : quitter le bloc, suivre le pressing, garde, retard de sa ligne quand elle monte (`line_lag_s`, décision du `L114`).

**Modèle (décision de niveau 2 de Fred, soumise au propriétaire avant application).**
- Part de l'allure de retour : `min(1, écart / ARRIVAL_M)`, avec `ARRIVAL_M` = 1 m. C'est la précision d'arrivée à sa place, déjà dans le code et déjà dans cette loi (`bloc.py:138`, `return_time_s`). Aucune constante nouvelle, aucune valeur modifiée.
- Temps de retour estimé (`return_time_s`, utilisé par l'urgence du `L105` et du `L108b`) : (écart − 1 m) / allure.
- L'étiquette « tenir sa place » ou « se replacer » (`holds_place`) reste inchangée. C'est un affichage et une métrique de porte (ligne 3b) ; elle lit encore la tolérance de Teamwork, sans effet sur le jeu.
- Sondes qui recopient l'ancienne loi (`scripts/sonde_figes.py`, `scripts/sonde_bloc.py`) : alignées sur `bloc.return_share` (niveau 1), avant les séries « avant » et « après ».
- Alternatives écartées par Fred :
  - sans part du tout, la loi d'arrivée seule : Agility réglerait l'approche (R3) ;
  - distance de freinage : Work Rate inversé près de la place, Agility lue deux fois ;
  - erreur de Positioning ou Anticipation : nouvel effet d'attribut (R1) ;
  - distance fixe de 4 à 5 m : constante produit, gardée en repli.

**Risque annoncé.** Les joueurs suivront leur place de plus près, au trot. Le volume de course devrait monter d'environ 4 à 7 % par joueur (estimation de Fred, non mesurée), ce qui peut dépasser la garde de ± 5 %.

**Critères déclarés avant toute série** (indicateurs testés seuls, `--criteres`) :
1. **Double comptage levé** : décomposition du `L126` rejouée, profils Teamwork et Work Rate 99 contre 11, 100 matchs chacun, PC. Allure demandée à distance égale de sa place, par tranche (moins de 1 m, 1-2, 2-4, 4-9, 9 m et plus), dans les deux rôles de retour, calculée match par match avec IC95. Teamwork : écart dans ± 5 % dans chaque tranche où chaque niveau passe au moins 5 % de son temps. Work Rate : écart positif dans chaque tranche.
2. **Porte A sans rouge** : lignes 1 à 14 et charge par poste (`scripts/porte.py`), série « après » contre série « avant » (`main` `d35176f`, mêmes sondes alignées), graines 0 à 99, PC, `bench_series --comparer`. Une alerte se rejoue sur les graines 100 à 199 (`docs/agents/portes.md`).
3. **Garde de non-dégradation** (pas une cible, règle d'or) : km par joueur de champ et course intense dans ± 5 % de la série « avant ».

**Critère d'arrêt.** Si un critère échoue : arrêt, sans seconde version. Retour au propriétaire avec deux options : une distance fixe d'environ 4 à 5 m (constante à valider, à caler par mesure) ou le contexte déclaré « retour à la place » (option 1).

**Classification** : systémique (cause : la loi du `L119`, lue dans trois rôles et deux situations). La fusion dans `main` attend la porte de son thème, sur décision du propriétaire.

**Tests.**
- Unitaires : la part ne dépend plus de Teamwork (11 et 99, même écart, même part) ; part = 1 dès 1 m ; `return_time_s` = (d − 1) / v ; l'allure suit Work Rate dans chaque tranche. Les tests existants qui fixent l'ancienne loi sont adaptés, pas supprimés.
- Scène : une place qui glisse à 1 m/s pendant 10 s. Le décrochage du joueur reste sous 1,5 m et sa vitesse ne saute pas.

## Décisions de Fred

- 12/12/2026, **niveau 2** : distance de la loi de retour = `ARRIVAL_M` (1 m) pour les trois rôles de retour ; temps de retour réécrit ; étiquette inchangée ; sondes alignées (niveau 1). Confiance moyenne sur le choix, faible sur la garde de distance. Soumise au propriétaire avant application (restriction transitoire : première de ses trois premières décisions de niveau 2). **Accord du propriétaire le 12/12/2026** : « GO pour appliquer le contrat et la décision de Fred (ralentissement à 1 m) ». Inscrite au registre : `docs/DECISION_LOG.md`, DEC-001, conditionnelle en cours.

## Acceptance criteria

- **Classification** : systémique (la cause est la loi de retour du `L119`, lue dans trois rôles et deux situations) ; attend la porte de son thème.
- **Critère d'arrêt** : voir le contrat. Un critère qui échoue entraîne l'arrêt, sans seconde version, et le retour au propriétaire.
- [x] Option choisie par le propriétaire (citation datée, 12/12/2026)
- [x] Contrat accepté par le propriétaire, avec la décision de niveau 2 de Fred (12/12/2026)
- [x] Profils Teamwork et Work Rate rejoués, allure à distance égale par tranche, IC95 par match (critère 1) : **tenu**
- [x] Porte A sans rouge contre `d35176f` (critère 2) : **échoué**, 1 rouge (3b), accepté comme dette n° 11 (décision du propriétaire du 12/12/2026)
- [x] Km et course intense dans ± 5 % (critère 3) : **échoué** (km + 5,8 %), accepté comme dette n° 10 (décision du propriétaire du 12/12/2026)
- [x] Tests unitaires et de scène ; suite complète passée (PC, en parallèle : 4 429 passés, 5 ignorés NLG) ; déterminisme : deux exécutions, même empreinte (graine 0, 20 min : `d606866a…`)
## Comments

- 12/12/2026, **code** : `v2engine/bloc.py` (`return_share` sur `ARRIVAL_M`, `return_time_s` = (d − 1 m) / v, docstring de `teamwork_tolerance_m`) ; sondes `sonde_figes`, `sonde_bloc` alignées sur `return_share` ; tests adaptés (`test_v2engine_bloc.py`, `test_v2engine_positioning_defense.py`, `test_sonde_figes.py` : 45 min au lieu de 20, car les figés deviennent rares) et ajoutés (part indépendante de Teamwork, sens de Work Rate, scène de la place qui glisse). Suite complète (PC, en parallèle) : 4 427 passés, 5 ignorés, 2 échecs ensuite corrigés, à rejouer avant toute clôture : le test des figés, et le registre des estimations (un saut de page introduit au `agent-fred/02` dans « fred.md », réparé).
- 12/12/2026, **séries** (PC, graines 0 à 99, 100 matchs). « Avant » : relevés de la porte A (`L105-apres-100`, `L121b-cand-trace-100`, `L121b-cand-suivi-100`, `L119d-bloc-100` pour les figés). Le moteur est identique à `d35176f` (`git diff eeded09 d35176f -- v2engine` vide ; la sonde du bloc a seulement reçu des ajouts depuis). « Après » : `L128-apres-*-100`, `L128-decomp-*-100`. Tableau : `mesures/L128-porte-a.log`, `L128-comparaison.log` et `L128-critere1.log`.
  - **Critère 1 tenu.** Teamwork 99 contre 11, à distance égale de sa place : l'écart reste dans ± 2 % dans toutes les tranches et les deux rôles, IC95 compris (avant : + 42 à + 363 %). Work Rate garde son effet : + 35 à + 50 %, positif partout. Écart de distance totale entre Teamwork 99 et 11 : − 194 m (avant : + 1 207 m).
  - **Critère 2 échoué** : porte A, 24 lignes vertes et 1 rouge.
    - Rouge : **3b, arrêts en possession en tenant sa place**, 5,05 → 5,50 par minute (+ 9,0 %, significatif après Holm). Cause non établie. Une part peut venir de l'étiquette « tenir sa place », qui lit encore la tolérance de Teamwork : un joueur qui colle à sa place y passe plus de temps.
    - Améliorations : figés 14,1 → 5,2 par match (− 63 %) ; coulissement sur 5 s 0,249 → 0,262 (+ 5,2 %) ; arrêts en défense − 8,0 %.
    - Sans changement : compacité, distances entre lignes, pressing, couverture, buts, course rapide par poste.
  - **Critère 3 échoué.** Km par joueur de champ : 12,89 → 13,63 (+ 0,74 km, + 5,8 %, IC95 + 5,0 à + 6,5 %), hors de la garde de ± 5 %. La part de la course au-dessus de 19,8 km/h baisse (8,3 % → 7,8 %), et la course rapide par poste ne change pas significativement : la hausse se fait au trot, comme Fred l'avait annoncé (+ 4 à + 7 %).
  - **Critère d'arrêt atteint** : arrêt sans seconde version, retour au propriétaire. Le code reste sur la branche de travail, non commité (le verrou de commit exige une clôture validée).
  - Options au propriétaire :
    - (a) **distance fixe** d'environ 4 à 5 m à la place de 1 m (constante produit à valider, calée par mesure pour rendre le volume) ;
    - (b) **option 1** du ticket, contexte déclaré « retour à la place », avec des poids à fixer ;
    - (c) **accepter** la hausse du volume comme réserve (règle d'or : pas de cible de volume avant `L80`), et diagnostiquer le rouge 3b avant la fusion.

- 12/12/2026, **décision du propriétaire, option (c)** : « (a) ramènerait la distance dans la marge en cassant la philosophie et en préemptant L80. Le prix serait payer maintenant, mal, ce que la calibration doit faire après. (c) garde la correction, les gains, et transforme les deux échecs en dettes nommées, mesurées, avec diagnostic d'abord. GO (c), avec les 5 conditions écrites dans le ticket avant commit. » ; puis « Oui, ces 5 ».
- **Cinq conditions, écrites avant le commit** :
  1. **Dette « volume »** : dette n° 10 de `docs/agents/portes.md`, avec ces valeurs : km + 5,8 % (IC95 + 5,0 à + 6,5 %), hausse au trot, course rapide par poste inchangée. Renvoyée à la calibration (`L80`) ; la porte D se mesure contre la référence du `L128`. **Fait.**
  2. **Dette « arrêts en possession »** : dette n° 11 (ligne 3b, + 9,0 %), avec le ticket de diagnostic `L129` (sans code moteur). Il sépare l'effet de l'étiquette « tenir sa place », qui lit encore Teamwork, des vrais arrêts. **La fusion du `L128` dans `main` attend le `L129`.** **Fait** (ticket créé).
  3. **Garde de fatigue**, lue sur la série « après » : baisse de la course intense en fin de match 0,393 -> 0,370 (écart + 0,023 ± 0,087, non significatif) ; sprints par joueur entre 75 et 90 min 2,20 -> 2,22. **Tenue**, pas de troisième dette.
  4. **DEC-001** (`docs/DECISION_LOG.md`) : statut « validée par le propriétaire » avec réserves (dettes n° 10 et 11), citation datée. La première des trois décisions de niveau 2 de Fred soumises au propriétaire est consommée. **Fait.**
  5. **Clôture complète** : suite complète rejouée, puis expert et contrôle qualité, avant le commit. Le diagnostic complémentaire du `L125` vient après, mesuré contre la référence du `L128`. **Fait** (voir ci-dessous).
- Critères du contrat, lus selon la décision du propriétaire : 1 **tenu** ; 2 et 3 **échoués**, acceptés comme dettes n° 11 et 10. Pas de seconde version du code (critère d'arrêt respecté).

- 12/12/2026, **clôture** : expert APPROVED_WITH_RESERVATIONS, contrôle qualité VALIDÉ.
  - A1 et A2 sont les dettes n° 10 et 11, acceptées par le propriétaire par sa décision (c).
  - A2 propose de dériver l'étiquette « tenir sa place » de la part (share < 1) : ce sera une option du `L129`, pas un correctif ici.
  - A3, figés − 63 % mêlant un changement de seuil : vérifié, la prémisse ne tient pas. Les figés de la sonde du bloc (`sonde_bloc.py:155-167`, définition du `L119d` : moins de 1 m/s pendant 3 s pendant que la place s'éloigne de plus de 5 m) ne lisent ni la tolérance ni la part. La ligne alignée (`sonde_bloc.py:211`) ne sert qu'à l'ensemble « loin de sa cible » des épisodes de perte du `L105`. La baisse des figés est donc une baisse de comportement.
  - A4 : case cochée.
  - Réserves du QC : (1) le rouge 3b n'est pas rejoué sur les graines 100 à 199, puisque le propriétaire a tranché et que le `L129` le couvre ; (2) le rôle de l'Acceleration dans le décrochage, cité en commentaire, n'est pas mesuré ; (3) déterminisme : démontré depuis (deux exécutions, même empreinte).
  - Réserves acceptées par le propriétaire : décision (c) du 12/12/2026, citée plus haut, pour A1 et A2 ; A4 facultative (pas d'acceptation requise). **Correction du 12/12/2026** : la consigne « Je valide les avis d'expert automatiquement donc ne me sollicite pas » valait pour `L126` et `L125`, et avait été étendue à A3 sans accord. A3 soumise ensuite au propriétaire : « NO GO sur A3 telle qu'elle est formulée — mais elle ne disparaît pas, elle est reformulée » (prémisse démentie par le code). Réserve acceptée à la place (12/12/2026) : « La baisse des figés (−63 %) est un progrès comportemental, pas un effet de seuil : la sonde ne lit pas Teamwork. Cependant, la ligne 4 (cibles >10 m/s) lit l'étiquette via `_legit` et dépend donc de Teamwork. Son verdict vert au L128 est valide aujourd'hui, mais la métrique sera corrigée avant d'être utilisée comme référence de porte D — sinon elle mesurera une chose différente après L128 qu'avant. » Écrite dans `docs/agents/portes.md` (dette n° 12), suivie par `L130`.
  - Durée réelle : environ 4 h de travail (analyse et consultation de Fred 55 min, code 15, tests 45, sondes 10, lecture et rapport 45, conditions et clôture 50), pour 4 h 10 estimées ; temps machine environ 2 h, dont une série relancée après la fin de session.
