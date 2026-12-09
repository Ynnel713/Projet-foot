# L109: Fatigue recalibrée sur des charges de course réalistes

**Origine :** prérequis B du `L08a` (décision du propriétaire du 09/12/2026 : « Deux tickets, A puis B »), après `L108a` et `L108b`.

**Constat (09/12/2026, sonde de 12 matchs) :** la réserve d'énergie (ticket `12e`) a été calée sur un banc où les joueurs couraient trop (attaquants ≈ 2,9 fois le repère réel au-dessus de 14,4 km/h). Les défenseurs centraux, dont la charge est proche du réel (1,2 fois), finissent à 1,00 d'énergie : leur course à haute intensité ne baisse que de 7 % dans le dernier quart d'heure, contre environ 20 % au réel pour tous les postes (Bradley 2009, résumé lu : défenseurs centraux 344 → 276 m). Après `L108a` et `L108b`, plus personne ne se fatiguerait.

**What to build :** recaler la réserve d'énergie (taille, recharge, seuil de vidange, genou, plancher) sur les charges corrigées, pour que la fatigue touche tous les postes comme au réel. Constantes à proposer au propriétaire au lancement, une fois les charges du `L108b` mesurées.

**Blocked by :** `L108a`, `L108b`.

**Bloque :** `L08a`.

**Status:** livré (09/12/2026), validé expert + QC (réserves acceptées par le propriétaire : T1 non tenu, « Clôturer, ticket transitions », diagnostic `L110` ; énergie des défenseurs et C1 des milieux défensifs et latéraux, écarts connus ; A1 et A2 de l'expert, « J'accepte A1 et A2 »)

## Modèle validé (09/12/2026)

**Analyse (PC, 12 matchs, état `3f25fce` sans le `L08a`, vitesses relevées à chaque pas, `mesures/L109-releve-vitesses.py`) :** dans le modèle du `12e`, seule la course au-dessus de 14,4 km/h fatigue, linéairement ; les défenseurs y courent peu (DC 1,8 km contre 6 km aux attaquants) et finissent à 1,00. Aucun coût identique pour tous ne met tous les postes entre 0,60 et 0,65 : les attaquants courent 40 % de plus (15 km contre 11 km). Les accélérations, elles, sont presque aussi nombreuses chez les défenseurs (gain de vitesse cumulé DC 3 516 m/s, AD 4 065) ; elles coûtent cher au réel (puissance métabolique, di Prampero 2005, Osgnach 2010) et sont gratuites dans le moteur.

**Modèle validé par le propriétaire (« Je valide le modèle physiologique : coût quadratique du sprint, prise en compte des accélérations, et récupération uniquement en marchant (sous 7,2 km/h). Je refuse la récupération au trot […] Le trot doit être neutre ») ; constantes produit :**
- course au-dessus de 14,4 km/h : coût par seconde `FAST_RUN_COST` × (excès en m/s)², avec `FAST_RUN_COST` = 0,06 m de réserve par (m/s)² (calée hors match pour que les attaquants finissent vers 0,62, dans la cible 0,60-0,65 validée) : un sprint à 30 km/h coûte 11 fois plus par seconde qu'une course à 19 km/h (3,3 fois avant) ;
- accélération : `ACCELERATION_COST_M` = 0,1 m de réserve par m/s gagné ;
- récupération seulement en marchant, sous `WALK_SPEED_MPS` = 2 m/s (7,2 km/h), sans accélérer, à la moitié du débit du `12e` (5 → 0,03, 55 → 0,075, 99 → 0,15 m/s) ;
- trot de 7,2 à 14,4 km/h : neutre (ni coût ni recharge) ;
- genou `FATIGUE_KNEE` 0,8 → **0,9** (le joueur perd de la vitesse de pointe dès 10 % de réserve vidée) : constante soumise après la sonde (l'estimation hors match de − 24 à − 27 % aux attaquants supposait un genou à 1,0, annoncé à tort « inchangé ») ; **choisie par le propriétaire le 09/12/2026 : « Genou 0,9 »** ;
- inchangés : taille de la réserve selon Stamina, plancher 0,6, réserve rapide du `12f`.

**Sonde de 12 matchs (PC, `mesures/L109-sonde-avant.txt`, `L109-sonde-base.txt` modèle au genou 0,8, variantes `L109-sonde-variante-genou-09.txt` et `-genou-1.txt`) :** course au-dessus de 14,4 km/h, dernier quart d'heure contre premier : genou 0,8, attaquants − 17 à − 23 %, défenseurs et milieux − 9 à + 2 % ; genou 0,9, attaquants − 27 à − 33 %, défenseurs et milieux − 14 à − 21 % ; genou 1,0, tous − 23 à − 35 %. Joueurs sous 0,3 d'énergie : 0 dans tous les cas ; défenseurs qui marchent à plus de 5 m de leur cible quand l'adversaire a le ballon : 6,7 % du temps avant et après (T5).

**Prévu hors match (estimation sans rétroaction du jeu) :** énergie finale AD 0,65, AG 0,64, BU 0,58, MOC 0,66, MC 0,77, latéraux 0,81-0,83, MDC 0,82, DC 0,84.

**Écarts connus, repoussés à `L45`-`L47` et à la calibration (acceptés par le propriétaire : « J'accepte que l'énergie finale ne soit pas à 0,60-0,65 pour tout le monde […] J'accepte aussi que le critère C1 […] ne soit pas tenu pour les milieux défensifs et les latéraux ») :** énergie finale des défenseurs et milieux au-dessus de 0,65 (volume de course des attaquants trop haut, pas un problème de coût d'effort) ; C1 non tenu pour les milieux défensifs et les latéraux.

**Critères du propriétaire (09/12/2026), ceux qui comptent :**
- [ ] T1. Part des buts en transition sous 30 % des buts (35 % avant : 2,35 sur 6,80, série `L108b-3-apres-100`), et buts en transition par match en baisse contre cette série.
- [ ] T2. Énergie finale des attaquants entre 0,60 et 0,65, aucun poste d'attaque à 0,52 ou moins.
- [ ] T3. Buts par match en baisse contre la série `L108a` + `L108b` (6,80).
- [ ] T4. Course rapide des attaquants, dernier quart d'heure contre premier : − 24 à − 27 %.
- [ ] T5. Sonde de 12 matchs : aucun attaquant « planté » (incapable d'effort), aucun défenseur qui marche alors qu'il doit défendre ; la récupération en marchant ne crée pas de trous défensifs absurdes.

## Estimation

2 h de travail effectif (analyse et sondes 40 min, développement 20 min, tests 30 min, mesures et documentation 30 min). Confiance : faible. **Revue au lancement (09/12/2026) : 4 h** (analyse hors match 1 h 15, développement 45 min, tests 45 min, mesures et documentation 45 min, clôture 30 min), à cause des critères ajoutés par le propriétaire (transitions, énergie de fin de match, coût du sprint). Temps machine à part : sondes de 12 matchs, deux séries de 100 matchs, suite complète.

## Acceptance criteria

- [ ] C1. Course au-dessus de 14,4 km/h, dernier quart d'heure contre premier : entre − 12 % et − 28 % à chaque poste, défenseurs centraux compris (repère − 20 %)
- [ ] C2. Une Stamina basse baisse plus qu'une Stamina haute (sens mesuré)
- [ ] C3. Buts et tirs sans écart significatif au-delà de ± 10 %
- [ ] Déterminisme, suite complète, durée réelle relevée

## Comments

**09/12/2026, suivi repris du `L108b` (réserve A2 acceptée par le propriétaire) :** buts par match et buts en transition à mesurer contre `main` et contre l'état `L108a` + `L108b` : cumul `L108a` + `L108b` contre `main`, buts 5,80 → 6,80 (+ 17 %), buts en transition + 0,60, attribués en partie aux attaquants plus frais en fin de match (énergie des ailiers 0,52 → 0,72) ; la fatigue recalibrée devrait en reprendre une partie.

**09/12/2026, mesures du modèle au genou 0,9 (PC ; sonde `mesures/L109-sonde-apres.txt` ; série `mesures/L109-apres-100.json` ; comparaisons `mesures/L109-comparaison.log` contre `L108b-3-apres-100`, `mesures/L109-contre-main.log` contre `main` ; vérifications `mesures/L109-verifications.txt`) :**
- T1 ❌ : buts en transition 2,35 → 2,26 par match (− 0,09 ± 0,40, dans le bruit) ; part des buts 34,6 % → 35,8 % (cible : sous 30 %).
- T2 ✅ : énergie finale des attaquants 0,63 (AD 0,65, AG 0,65, BU 0,58 ; 6 avant-centres sur 25 sous 0,52 à titre individuel), aucun sous 0,3 à un instant.
- T3 ✅ en tendance : buts 6,80 → 6,31 (− 0,49 ± 0,64, dans le bruit) ; tirs par équipe 19,6 → 19,0. Contre `main` : 5,80 → 6,31 (+ 9 %, dans le bruit), buts en transition + 0,51 (significatif).
- T4 ≈ : course au-dessus de 14,4 km/h des attaquants, dernier quart d'heure contre premier, − 27 à − 33 % (cible − 24 à − 27 %).
- T5 ✅ : défenseurs qui marchent à plus de 5 m de leur cible quand l'adversaire a le ballon, 6,7 % du temps avant et après ; aucun joueur planté.
- C1 : − 14 à − 21 % pour les défenseurs et les milieux (tenu à tous les postes défensifs), − 27 à − 33 % pour les attaquants (au-delà de − 28 %).
- Autres : sprints par joueur − 2,1 par match, course au-dessus de 19,8 km/h en baisse à tous les postes (significatif) ; appels comptés par le banc 650 → 609 (− 6 %, significatif ; même seuil de vitesse que l'artefact relevé au `L108a`, à vérifier).
- Déterminisme : empreintes identiques sur deux exécutions (`e0ea3d7d3003e305`, `31a7f2987c46f8f3`, `ae8e17fbddf4fb7e`) ; suite complète (copie `C:\simulafoot-series\L109-base`, `3f25fce` + diff du `L109`) : 4 375 passés, 5 ignorés (tests NLG).

**09/12/2026, décision du propriétaire sur T1 :** écart accepté, ticket clôturé avec ouverture d'un diagnostic des buts en transition : « Clôturer, ticket transitions » ; diagnostic créé (`L110`). Écarts connus, repoussés à `L45`-`L47` et à la calibration (propriétaire, voir plus haut) : énergie finale des défenseurs et milieux au-dessus de 0,65. Avec le genou 0,9, l'écart C1 des milieux défensifs et des latéraux ne se pose plus (− 14 à − 21 %) ; celui des attaquants (− 27 à − 33 %, au-delà de − 28 %) et T4 (cible − 24 à − 27 %) restent légèrement dépassés.

**09/12/2026, revue de clôture, passage 1 :** expert `APPROVED_WITH_RESERVATIONS` (empreinte `1188ab08…`) ; contrôle qualité `VALIDÉ`. A1 [réserve] : C1 et T4 dépassés pour les attaquants et le MOC (− 31 à − 33 % contre − 28 % au plus ; plausible au réel, Mohr 2003 : − 35 à − 45 %), repris à la calibration `L45`-`L47`. A2 [réserve] : C2 vérifié par construction (recharge et coût rapportés à la réserve monotones en Stamina) et par le test `test_high_stamina_tires_later_and_recovers_faster`, pas mesuré en match (la série brute mélange les charges : les Stamina basses courent deux fois moins) ; mesure à poste fixe (Stamina forcée à 30 puis 80) à faire plus tard. **Réserves acceptées par le propriétaire : « J'accepte A1 et A2 ».** A3 (facultatif, recharge coupée par de minuscules gains de vitesse) : laissé, déjà inclus dans la calibration mesurée. À surveiller : appels comptés par le banc − 6 % (seuil de vitesse, comme au `L108a`) ; interaction avec le `L08a`, à mesurer sur la base du `L109`.

**09/12/2026, clôture :** décision de clôture `VALIDÉ`. Durée réelle 4 h 10 contre 4 h annoncées au lancement (+ 4 % ; 2 h au départ : + 108 %, périmètre élargi par les critères du propriétaire).
