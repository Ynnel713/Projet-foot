# L08b-d: Style pressing et suiveurs du pressing (lot fusionné)

**Status:** livré (18/12/2026), validé expert + QC ; lot clos sans correction (partie `L08d` : DEC-129 ; partie `L08b` : DEC-130 ; code retiré, aucun fichier de `v2engine/` dans le diff final), compté comme prérequis rempli de la porte 1 (décision du propriétaire du 18/12/2026, « Oui, prérequis rempli ») ; phase 1, avant la porte 1 (`L142`) ; ticket unique du lot, fusion des `L08b` et `L08d` le 17/12/2026 (DEC-083 : « Fusion des tickets par lot le 17/12/2026 : L08b-d, L54, L59, L60, L62, L64. Un lot livré = un ticket. »).

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L08b-d` ») :

- **`v2-realisme/L08b`** : style Pressing sur les comparaisons existantes, test anti-buff. Fichier : `.scratch/v2-realisme/issues/L08b-style-pressing-sur-les-comparaisons-existantes.md` (principe, pressing de base, constantes produit).
- **`v2-realisme/L08d`** : suiveurs du pressing par décision individuelle, sans rayon fixe. Fichier : `.scratch/v2-realisme/issues/L08d-suiveurs-du-pressing-par-decision-individuelle.md`.

**Ordre interne :** `L08d` (change le pressing de base pour toutes les équipes) puis `L08b` (le style Pressing pèse sur ces conditions), comme le fixait DEC-073.

**Mesure :** deux séries appariées, une par changement de comportement du moteur, comme aux tickets d'origine : `L08d` (100 matchs appariés, PC), figé, puis `L08b` (200 matchs appariés, PC) ; un dérapage reste attribuable à l'un ou à l'autre (règle de la révision de la feuille de route, leçon du `52b` ; décision du propriétaire du 17/12/2026, DEC-083 : « L08b-d reste à deux séries appariées (L08b puis L08d), comme prévu au ticket initial »). Ordre : `L08d` d'abord, puisque `L08b` pèse sur ses conditions (DEC-073) ; réserve A1 de l'expert, réponse du propriétaire du 17/12/2026 : « L08d puis L08b (Recommandé) ».

**Classification (`L08d`) :** systémique (règle d'engagement collective, structure du bloc sans ballon, couplage démontré par D-35) ; fusion après la porte 1. **Critère d'arrêt (`L08d`) :** un critère C1, C2 ou C3 ci-dessous manqué -> arrêt, code retiré, retour au propriétaire, sans seconde version ; alerte rejouée sur les graines 100 à 199 (`docs/agents/portes.md`).

**Blocked by :** `L169` (diagnostic des contre-pressings longs, après la clôture sans correction du `L08c`) : rempli (`L169` livré le 18/12/2026). Ni D-35, ni D-34, ni une sortie du pressing par condition ne sont des prérequis (DEC-127, 18/12/2026). **Bloque :** porte 1 (`L142`), `L12`, `L13`, `L80`, `L81`.

## Estimation

**Total 3 h 50** : 2 h (`L08b`) + 2 h 30 (`L08d`) = 4 h 30, moins la clôture évitée (40 min) ; réserve A2 de l'expert, réponse du propriétaire du 17/12/2026 : « 3 h 50 (Recommandé) » (le tableau affichait 1 h 10). Confiance : faible. Temps machine à part : deux séries appariées, 100 matchs pour le `L08d` puis 200 pour le `L08b` (environ 20 min puis 40 min, PC).

## Acceptance criteria

Depuis le `L08d` :
- [x] Conditions proposées et validées avant le code, règle anti double comptage respectée (DEC-128, 18/12/2026, « A comme Fred »)
- [ ] Joueurs engagés dans le pressing qui dépendent des attributs (banc de profils) ; buts, tirs et récupérations dans le bruit ou dans le sens attendu — non atteint : arrêt au critère C3 (porte 1 manquée), banc de profils non mesuré, code retiré (DEC-129)
- [x] Déterminisme, suite complète, durée réelle relevée (moteur final identique à `b41d054` ; suite PC 4 523 passés, 5 ignorés, 5 min 51, 18 processus)

Depuis le `L08b` (sa propre série de 200 matchs appariés, après celle du `L08d`) :
- [x] Poids proposés et validés par le propriétaire avant le code (DEC-073, 17/12/2026)
- [ ] Récupérations dans le tiers adverse, passes laissées par action défensive, distance à haute intensité et occasions concédées dans le dos dans le sens attendu (200 matchs appariés, IC95) — manqué (C2), voir « Résultats du `L08b` »
- [x] Test anti-buff tenu (tests de scène, code retiré avec eux, patch gardé)
- [x] Équipes sans le style Pressing : pressing de base inchangé (pressings d'équipe et contre-pressings par match non nuls et dans le bruit), écart entre équipes Pressing et non Pressing mesuré
- [x] Combiné à Défensif : style actif seulement dans la zone déclencheur (tests seulement : aucun club de Ligue 1 n'a les deux styles)
- [x] Déterminisme, suite complète, durée réelle relevée (moteur final identique à `b41d054` ; suite PC 4 523 passés, 5 ignorés, 5 min 51, 18 processus)

## Comments
- 18/12/2026, clôture (passage 1) : expert APPROVED (empreinte 82dfbc34) ; QC VALIDÉ ; clôture VALIDÉ. Améliorations facultatives : A1 (critères du `L08d` annotés, fait), A2 (`l08b_sonde_equipes.py` se rejoue avec `L08b-code-retire.patch` appliqué), A3 (diagnostic « base pressing » et règle permanente dans `.claude/agents/expert.md` : demandés par le propriétaire le 18/12/2026, traités juste après ce ticket). Points à surveiller de l'expert : part des éligibles engagés lue à `L142` ; critère d'effet dimensionné par un calcul de puissance ; environ 410 pressings d'équipe par équipe et par match à expliquer (épisodes ou relances).

- 17/12/2026, Claude : lot fusionné en un ticket sur décision du propriétaire (revue de la feuille de route, partie 1, DEC-083).
- 18/12/2026, Claude : diagnostic de la chaîne de blocage `L08b` / DEC-073 ; avis de Fred (niveau 3) ; décision du propriétaire (DEC-127, « Option 1 comme Fred ») : le style Pressing multiplie la cote du tirage d'engagement Teamwork existant (`v2engine/defense.py:523`), jamais `TRIGGER_S`, `FOLLOW_M` ni `REST_DEFENDERS` ; prérequis restant : `L08d`, dans ce lot ; le rapport du `L08b` dit que son effet est mesuré sous la fenêtre fixe de 5 s (série à rejouer si une sortie par condition est adoptée plus tard).

## Partie `L08d` : conditions validées (DEC-128, 18/12/2026, « A comme Fred »)

À l'écran : un coéquipier ne se jette sur un adversaire, au pressing d'équipe ou au contre-pressing, que s'il peut être sur lui avant que la passe y arrive ; les autres tiennent le bloc. À la perte, il reste derrière autant de joueurs qu'en possession (un de plus que les attaquants adverses restés haut, entre 2 et 4) au lieu de 2 fixes. Le rayon de 15 m qui dit quels adversaires on suit et quand on les lâche reste (dette).

Règle : tirage Teamwork inchangé ; nouvelle affectation seulement si `time_to_reach_s(suiveur, point côté ballon, délai) <= pass_travel_s(porteur -> receveur)` ; délai = reste du délai de réaction d'Anticipation depuis la perte au contre-pressing (`cerveau.think` garde l'action offensive pendant ce délai, ticket 10), 0 aux déclencheurs ; suiveur déjà affecté non retesté ; exclusion à `FOLLOW_M` du ballon à la perte retirée ; `REST_DEFENDERS` remplacé par `rest_defense_count` au contre-pressing ; Positioning non lu ; aucune constante nouvelle.

**Critères (posés avant le code ; 100 matchs appariés, graines 0 à 99, PC, 18 processus ; sonde sur les mêmes graines) :**
- C0 (sonde d'entrée, sans code moteur, lecture sans seuil) : part des affectations actuelles de suiveurs qui passeraient la condition, par distance au point et par profil ; temps de passe à 10 et 15 m ; joueurs restés derrière à la perte (2 contre `rest_defense_count`).
- C1 : courses gagnées par les suiveurs nouvellement affectés en hausse, IC95 hors de 0 (contrôle du code plus que du football, la règle n'engageant que les courses gagnables).
- C2 : part des nouvelles affectations à plus de 6 m de leur point en baisse.
- C3 (porte 1, préfixes déclarés à `bench_series --comparer --criteres`) : compacité autour du ballon et couverture du presseur chacune dans ± 5 % ; lues aussi : hauteur du bloc sans ballon, largeur sans ballon, écart ligne-ballon sans ballon, suivi du ballon par le bloc, pressings suivis d'une récupération en 5 s, pressings par match.
- Témoins (bande ± 5 %, pas critère d'arrêt) : buts par match, tirs par équipe, face-à-face, récupérations en moins de 5 s ; pressings d'équipe et contre-pressings par match dans le bruit.
- Banc de profils : engagés par épisode croissants avec Pace et Acceleration (temps d'arrivée) et Teamwork (tirage).
- Déterminisme (deux exécutions, mêmes empreintes), suite complète, registre des couches (`MARQUAGE`) mis à jour.

**Estimation révisée (`L08d`) :** 3 h de travail effectif (sonde d'entrée 30 min, code 1 h, tests 35 min, séries et lecture 30 min, rapport 25 min), confiance moyenne ; machine à part : sonde 15 min, séries 2 x 12 min, sonde après 15 min, suite 7 min.

**C0, sonde d'entrée (18/12/2026, PC, 100 matchs, graines 0 à 99, 18 processus, 12 min, moteur inchangé ; `.scratch/v2-realisme/mesures/l08d_sonde_entree.py`, `L08d-sonde-entree-100.log` et `.json`) :** 401 847 nouvelles affectations de suiveurs (environ 4 000 par match : les suiveurs changent souvent de receveur) ; passeraient la condition 22,1 % [22,0 ; 22,2] ; contre-pressing 11,0 %, déclencheurs 24,7 % ; par distance au point : moins de 1 m 90,9 %, 1-3 m 84,1 %, 3-6 m 66,4 %, 6-10 m 24,1 %, 10 m ou plus 0,4 % (53,3 % des affectations) ; familles : défenseurs 27,4 %, milieux 21,1 %, attaquants 19,3 % ; **pas de gradient par Pace ni par Acceleration** (20,5 à 22,9 % par tranche : la distance domine) ; Teamwork 21,5 / 20,9 / 23,7 % ; marge des refusées médiane - 1,08 s (quartiles - 1,76 / - 0,53) ; temps de passe 10 m 1,32 s, 15 m 1,80 s ; contre-pressings 21 072, `rest_defense_count` 2 : 61,2 %, 3 : 14,9 %, 4 : 23,9 % ; 0,19 suiveur engagé par contre-pressing que 09g aurait gardé derrière. Lecture sans seuil (DEC-128) : code autorisé ; risque à suivre au banc de profils (gradient des attributs physiques non visible à l'entrée).

**Code et série « après » (18/12/2026, PC, 100 matchs appariés, graines 0 à 99, 18 processus) :** règle de DEC-128 codée dans `v2engine/defense.py` (`DefensiveRoles._in_time`, `lost_at`, `_counter_press` par `rest_defense_count`), cinq tests de scène, test de transition adapté, registre des couches mis à jour. Série « avant » : `L08c-avant-100.json` (`f654b23`, moteur, `src/`, banc et indicateurs identiques à `b41d054`, vérifié par `git diff`). Mesures : `L08d-apres-100.log` et `.json`, `L08d-comparaison.log` (préfixes déclarés de la porte 1, comme au `L08c` et au `L170`).
- **C3 manqué** : compacité autour du ballon 11,81 -> 12,44 m (+ 5,3 %, écart + 0,63 [+ 0,55 ; + 0,72]) ; couverture du presseur 0,604 -> 0,565 (- 6,4 %, [- 0,043 ; - 0,035]) ; lus : pressings suivis d'une récupération en 5 s 0,208 -> 0,170 (- 18 %), largeur sans ballon + 0,51 m, écart ligne-ballon sans ballon + 0,62 m (significatifs), hauteur du bloc et pressings par match non significatifs.
- Témoins (hors bande ± 5 %) : buts 5,78 -> 5,20 (- 10 %, IC de l'écart contenant 0), tirs par équipe 17,6 -> 15,79 (- 10 %, significatif), face-à-face 3,55 -> 3,21 (- 9,6 %, non significatif), contre-pressing : récupération en moins de 5 s 0,104 -> 0,093 (- 10 %) ; pressings d'équipe déclenchés 1 017 -> 1 067 par match (+ 5 %).
- Même signature que les deux règles de sortie retirées : `L08c` + 5,9 % / - 6,0 %, `L170` + 6,0 % / - 5,8 %, ici + 5,3 % / - 6,4 %.
- Critère d'arrêt atteint (DEC-128) : arrêt ; code retiré (`v2engine/`, `tests/`, `docs/REGISTRE_COUCHES_V2.md` identiques à `b41d054`), patch gardé dans `.scratch/v2-realisme/mesures/L08d-code-retire.patch` ; C1 et C2 non mesurés (sonde après non lancée : le critère d'arrêt précède). Retour au propriétaire, sans seconde version.

**Diagnostic de lecture et clôture du `L08d` (18/12/2026)** : avis de Fred (niveau 3, option 1 : clore sans correction, dette, puis `L08b`) ; décision du propriétaire : « avant de clore L08d, un diagnostic de lecture qui vérifie la ligne de Fred, identifie ce qui produit réellement la couverture, et écrit la question pour la porte 1 sous forme actionnable. Puis clore L08d, puis L08b. » Diagnostic : `.scratch/v2-realisme/mesures/L08d-diagnostic-couverture.md` (ligne de Fred vérifiée, `defense.py:681-682` ; origine : `v2-collectif/07`, 30/10/2026 ; couverture de base environ 0,78 en moitié propre contre 0,32 à 0,45 en moitié adverse ; questions Q1 et Q2 pour `L142`). DEC-129, dette D-36, leçon en section 9. D-17 et D-19 inchangées (`FOLLOW_M` et `REST_DEFENDERS` restent). Durée du `L08d` : estimée 3 h, réelle environ 3 h 30 (Fred, sonde d'entrée, code et tests, série, retrait 2 h 40 ; diagnostic de lecture et documentation 50 min), + 17 %. Machine à part : sonde 12 min, série 12 min. Suite : `L08b` seul, sur le tirage d'engagement existant (DEC-127) ; son rapport dira que les suiveurs ne sont pas filtrés.

## Partie `L08b` : code et critères de la série (18/12/2026)

**Classification (`L08b`) :** systémique (règle d'engagement collective du pressing d'équipe, comme le `L08d`) ; fusion après la porte 1. **Critère d'arrêt :** C1, C2 ou C3 manqué -> arrêt, retour au propriétaire, sans seconde version (DEC-073).

**Code (DEC-073, DEC-127) :** `consignes.STYLE_LEVERS` = Pressing + 0,15 sur `pressing` (plafond du budget, décision du propriétaire du 17/12/2026 : « dose 15 % budget styles sur la seule décision d'engagement ») ; `defense.engagement_probability` : cote de la probabilité de Teamwork multipliée par le levier, p' = pL / (pL + 1 - p), levier neutre : probabilité inchangée ; seule lecture, au tirage d'engagement de `DefensiveRoles.start_team_press` (déclencheurs et contre-pressing), même nombre de tirages ; levier de la situation de l'équipe qui presse (défense placée, transition défensive ; contre-pressing : transition défensive), lu par `DefensiveRoles.press_lever` ; avec Défensif, zone déclencheur seulement (`consignes.pressing_lever` : ballon dans sa moitié, dans un couloir à moins de 12 m d'une touche, ou passe en retrait adverse). Aucun attribut nouveau, aucune constante nouvelle hors de DEC-073 ; suiveurs non filtrés (DEC-129 : `FOLLOW_M`, `REST_DEFENDERS`, `TRIGGER_S` inchangés ; effet mesuré sous la fenêtre fixe de 5 s, série à rejouer si une règle sur les suiveurs ou une sortie par condition est adoptée plus tard). Leviers effectifs en Ligue 1 : Pressing seul en défense placée 1,15 ; Possession + Pressing en transition défensive 1,075 (moyenne du budget 13j, la Possession sans écart dans la table) ; aucun club de Ligue 1 n'a Défensif + Pressing (critère couvert par les tests seulement).

**Critères déclarés avant la série** (200 matchs appariés, graines 0 à 199, PC, 18 processus ; style actif contre style coupé, même code : table vide, `bench_series --neutraliser L08b` et sonde `.scratch/v2-realisme/mesures/l08b_sonde_equipes.py`, définitions dans son en-tête ; équipes Pressing : AJ Auxerre, AS Monaco, ESTAC Troyes, FC Toulouse, Le Havre AC, Olympique Lyon, Paris Saint-Germain, Stade Rennais FC) :
- C1 : joueurs engagés par pressing d'équipe, équipes Pressing, en hausse (IC95 de l'écart apparié hors de 0).
- C2 : récupérations dans le tiers adverse, équipes Pressing, en hausse (IC95 hors de 0).
- C3 : équipes sans le style Pressing, pressing de base inchangé : engagés par pressing, pressings d'équipe et contre-pressings lancés non nuls et dans ± 5 %.
- Sens attendu, lus sans seuil (équipes Pressing) : passes laissées par action défensive en baisse, distance à haute intensité en hausse, occasions et tirs concédés dans le dos en hausse ou stables ; écart entre équipes Pressing et non Pressing avant et après.
- Garde de la porte 1 (préfixes déclarés à `bench_series --comparer --criteres`) : compacité autour du ballon et couverture du presseur dans ± 5 % ; hors bande : retour au propriétaire.
- Témoins (bande ± 5 %, jamais critère d'arrêt, règle 4) : buts par match, tirs par équipe, face-à-face ; pressings d'équipe et contre-pressings par match.
- Neutre identique : style coupé, empreintes identiques au moteur de `b41d054` ; matchs sans équipe Pressing identiques avec et sans style.
- Test anti-buff (tests de scène) ; déterminisme (deux exécutions, mêmes empreintes) ; suite complète ; registre des couches (`MARQUAGE`) mis à jour.

**Estimation révisée (`L08b`) :** 3 h de travail effectif (code 45 min, tests 35 min, sonde par équipe 45 min, lecture 30 min, rapport 25 min), au lieu de 2 h : la sonde par équipe n'existait pas ; confiance moyenne. Machine à part : sonde 200 matchs x 2 passages (environ 45 min), banc 2 x 200 matchs (environ 45 min), suite (environ 7 min).

**Résultats du `L08b` (18/12/2026, PC, 200 matchs appariés, graines 0 à 199, 18 processus, 47,8 min ; sonde `.scratch/v2-realisme/mesures/l08b_sonde_equipes.py`, `L08b-sonde-equipes-200.log` et `.json`) :** style coupé, empreintes identiques à `b41d054` (matchs 0 et 1, 90 min) ; matchs sans équipe Pressing identiques avec et sans style (44 sur 44).
- Équipes Pressing (179 équipes-matchs) : **C1 tenu**, engagés par pressing d'équipe 7,449 -> 7,570 (+ 1,6 %, IC95 de l'écart [+ 0,100 ; + 0,141]), part des éligibles engagés 0,868 -> 0,881 ; **C2 manqué**, récupérations dans le tiers adverse 5,788 -> 5,715 (- 1,3 %, [- 0,61 ; + 0,47]) ; lus, non significatifs : récupérations - 1,1 %, passes laissées par action défensive + 0,6 %, haute intensité - 0,6 %, occasions concédées dans le dos - 2,2 %, tirs concédés dans le dos + 1,4 %, buts - 1,2 %, tirs + 2,1 %.
- Équipes sans le style (221) : **C3 tenu**, engagés + 0,1 %, pressings d'équipe lancés 395,8 -> 395,8, contre-pressings 103,1 -> 102,2 (- 0,8 %) ; lus : récupérations dans le tiers adverse 4,697 -> 5,118 (+ 9,0 %, [+ 0,084 ; + 0,757]), récupérations - 1,2 %, haute intensité - 1,2 % (significatifs sans correction, 24 indicateurs lus).
- Écart Pressing - non Pressing, engagés par pressing : - 0,106 -> + 0,004 (le style comble l'écart d'effectif sans créer de contraste).
- Critère d'arrêt atteint (DEC-073) : arrêt ; séries du banc (porte 1, témoins) non lancées. Avis de Fred (niveau 3, option A : retrait, dette) ; décision du propriétaire du 18/12/2026 : « A, retirer (Recommandé) » ; DEC-130, dette D-37, leçon en section 9. Code retiré (`v2engine/`, `tests/`, `scripts/bench_series.py`, `docs/REGISTRE_COUCHES_V2.md` identiques à `b41d054`), patch `.scratch/v2-realisme/mesures/L08b-code-retire.patch` (code, tests de scène dont l'anti-buff, neutralisation `L08b` du banc, ligne du registre).
- Durée du `L08b` : estimée 3 h, réelle environ 2 h 55 (code 40 min, tests 40 min, sonde 45 min, lecture et avis de Fred 20 min, retrait et clôture 30 min), - 3 %. Machine à part : sonde 48 min (estimée 30 min : 18 processus plus lents par match que l'essai à 9), vérification d'empreintes 3 min.
- Témoins de la règle 4 (buts, tirs, face-à-face) : sans objet après retrait (moteur identique à `b41d054`).
