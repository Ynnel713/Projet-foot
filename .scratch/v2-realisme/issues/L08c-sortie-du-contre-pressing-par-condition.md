# L08c: Sortie du contre-pressing par condition, sans délai fixe

**Lot :** découpage du `L08` (décision du propriétaire du 09/12/2026). Reprend une part du ticket `v2-realisme/13b`.

**Constat (09/12/2026) :** le contre-pressing dure un délai fixe (`defense.TRIGGER_S`, 5 s) ; il ne s'arrête pas parce que les joueurs n'arrivent plus à temps.

**What to build :** le délai est remplacé par une condition de sortie : temps d'arrivée au porteur (qui contient déjà l'énergie depuis le `L08a` : l'énergie n'est pas lue une seconde fois), distance au ballon, densité adverse autour du porteur. Le style Pressing pèse sur cette condition (`L08b`).

**Constantes produit :** à proposer au propriétaire avant le code.

**Blocked by :** `L08a` (livré), `L163` (DEC-075, 17/12/2026).

**Bloque :** `L08b` (DEC-073, 17/12/2026), `L12`, `L13`, `L80`, `L81` ; depuis DEC-079, la reprise de la sortie par condition passe par le `L169`.

**Status:** livré (17/12/2026), validé expert + QC ; clos sans correction : C3 manqué, règle DEC-074 retirée (DEC-079) ; `v2engine/` et `tests/` identiques à `f654b23` ; `L169` (diagnostic des contre-pressings longs) et `L168` (engagement et fatigue) créés ; phase 1, lot L08b-d ; systémique (DEC-074)

## Estimation

2 h 30 de travail effectif (analyse 30 min, développement 60 min, tests 35 min, intégration 25 min). Confiance : faible. Temps machine à part : une série de 100 matchs avant/après.

**Durée réelle :** ≈ 3 h 15 de travail effectif (sonde d'entrée 45 min, avis de Fred et décisions 35 min, code et tests 40 min, sonde adaptée et lecture des séries 25 min, retrait et clôture 50 min), contre 2 h 30 estimées (+ 30 %) : deux consultations de Fred de niveau 3 et deux décisions du propriétaire (C1 intenable, puis C3 manqué), sonde complétée pour une durée sans plafond, clôture sans correction. Temps machine à part : environ 50 min (série avant, série après, sonde de 100 matchs, suite complète).

## Acceptance criteria

- [ ] Condition de sortie proposée et validée avant le code, sans seuil de minute
- [ ] Durée du contre-pressing qui baisse avec la fatigue (tranches de 15 min), récupérations en 5 s et buts dans le bruit
- [ ] Déterminisme, suite complète, durée réelle relevée

## Comments

**17/12/2026, avis de Fred (niveau 3) et décision du propriétaire (DEC-074) :** la durée fixe disparaît ; à chaque changement de porteur, chaque suiveur engagé (tirage Teamwork existant, un par épisode) garde son receveur s'il arrive à son point de marquage côté ballon avant le ballon (temps d'arrivée, énergie incluse, contre temps de vol de la passe), sinon il lâche et se replie jusqu'au porteur suivant ; fin de l'épisode quand personne ne gagne sa course ou à la récupération ; tous les pressings d'équipe ; aucune constante, aucun tirage, aucun attribut nouveau ; le style viendra au `L08b`. Décision du propriétaire : « GO conditionnel — règle de Fred adoptée, DEC-074. Conditions : · Sonde 10 matchs avant code ; si presque personne ne gagne sa course → retour, pas de code. · Critère principal stratifié par rôle/fatigue (attaquants vs défenseurs) : le critère brut fin vs début est confondu par L08a (défenseurs frais à 0,98). Les défenseurs restent témoins. · Buts, tirs, face-à-face, récupérations rapides : témoins/dashboard, pas critère d’arrêt sur volume avant L80. · Arrêt sur comportement : durée des épisodes, lâcher, courses gagnées ; pas de plafond 5 s, aucune constante ni attribut nouveau. · Style Pressing branché plus tard au L08b (DEC-073), pas ici. Fusion après porte 1. »

**Critères révisés (17/12/2026, conditions du propriétaire, posés avant le code ; les critères de la section ci-dessus sont remplacés) :**
- C0 (sonde d'entrée, 10 matchs, moteur actuel) : part des courses gagnées par les suiveurs engagés aux changements de porteur ; presque nulle -> retour au propriétaire, pas de code.
- C1 (principal, stratifié) : chez les attaquants et milieux qui suivent un pressing, la part des courses gagnées et la durée de leur engagement baissent avec la fatigue (vitesse atteignable rapportée à la pointe, tranches) ; défenseurs en témoins.
- C2 (lâcher) : aucun suiveur engagé ne garde un receveur qu'il ne peut plus atteindre avant le ballon, au changement de porteur (test et sonde).
- C3 (durée des épisodes) : distribution mesurée avant/après, sans plafond ; épisodes longs (porteur qui garde le ballon) relevés et rapportés.
- Témoins (tableau, pas critère d'arrêt) : buts, tirs, face-à-face, récupérations en moins de 5 s (variante collective).
- Classification : systémique ; critère d'arrêt : C1 ou C2 manqué -> arrêt et retour au propriétaire, sans seconde version.

**17/12/2026, sonde d'entrée (C0), moteur actuel, 10 matchs, PC** (`scripts/sonde_courses_pressing.py`, lecture seule ; `.scratch/v2-realisme/mesures/L08c-sonde-entree-10.log` et `.json`) : courses gagnées 8,8 % [8,5 ; 9,0] (n = 49 084) ; receveur déjà suivi 15,1 %, nouveau 5,7 % ; contre-pressing 14,3 %, déclencheurs 8,2 % ; par distance du suiveur à son point : 0-1 m 73,0 %, 1-3 m 53,4 %, 3-6 m 20,9 %, plus de 6 m 0,1 % (76 % des courses) ; vol médian de la passe 1,47 s ; aucun gradient de fatigue (attaquants : moins de 0,90 de la pointe 12,3 %, 0,98 ou plus 11,2 % ; minutes 0-15 12,2 %, 75-90 10,6 %) ; épisodes : la règle aurait fini 47,4 % des contre-pressings au premier changement de porteur (durée médiane 3,10 s contre 3,70 s). Condition de retour atteinte ; cause : `defense.arrival_time_s` compte un départ arrêté (τ ajouté même à distance nulle et pour un joueur lancé). Avis de Fred (niveau 3) et décision du propriétaire (DEC-075) : « GO, pause du L08c et correction du temps d'arrivée d'abord » ; `L08c` suspendu, `TRIGGER_S` gardé, `L163` créé devant lui.

**17/12/2026, reprise après le `L163` : sonde rejouée (100 matchs, graines 0 à 99, PC, moteur final du `L163` ; `.scratch/v2-realisme/mesures/L163-sonde-apres2-100.log` et `.json`) :** courses gagnées 26,6 % [26,5 ; 26,8] (n = 502 914) : C0 tenu ; contrôle de l'instrument : 98,0 % à 0-1 m. Fatigue : attaquants 31,1 % à moins de 0,90 de la pointe, 31,9 % à 0,98 ou plus ; milieux 41,6 % contre 37,1 % (inverse) ; à distance égale du point (attaquants et milieux), plat : 6-10 m 35,6 / 33,0 / 33,8 / 36,1 %, 3-6 m 80,4 / 79,2 / 78,8 / 80,3 %. Contre-pressing simulé par la règle : médiane 3,50 s contre 3,70 s ; fins : course perdue par tous 16,2 %, fin des 5 s 29,3 %, relancé 43,1 %, récupération 11,4 %. Avis de Fred (niveau 3) : C1 intenable par construction (2 à 12 % de vitesse = 0,1 à 0,25 s contre des marges étalées sur plus de 2 s ; aucun artefact de sonde) ; règle gardée, fatigue en témoin, diagnostic de l'engagement à part. Décision du propriétaire (DEC-078) : « GO B, fatigue en témoin, seuil 5 % validé ». `L168` créé (fin de phase 1).

**Critères (17/12/2026, DEC-078, posés avant le code ; remplacent C1 et le critère d'arrêt ci-dessus) :**
- C2 (lâcher, arrêt) : 0 suiveur engagé qui garde un receveur qu'il ne peut plus atteindre avant le ballon, au changement de porteur (test et sonde, 100 matchs, graines 0 à 99, PC).
- C3 (durée des épisodes, arrêt) : distribution avant/après (médiane, quartiles, 95e centile) ; épisodes de plus de 10 s relevés avec leur cause ; plus de 5 % des contre-pressings au-delà de 10 s -> arrêt et retour au propriétaire.
- Contrôle de l'instrument : au moins 95 % de courses gagnées à 0-1 m.
- Porte 1 (`L142`) : métriques lues, sans dégradation significative (`bench_series --comparer --criteres`).
- Témoins (tableau, pas critère d'arrêt) : fatigue × distance au point (attaquants et milieux, avec IC) et découpage par minute (ancien C1) ; buts, tirs, face-à-face, récupérations en moins de 5 s, en bande ± 5 %.
- Classification : systémique ; critère d'arrêt : C2 ou C3 manqué -> arrêt et retour au propriétaire, sans seconde version.
- Préfixes déclarés à `bench_series --comparer --criteres` (porte 1, comme au `L163`, déclarés avant la série « après ») : « compacité autour du ballon ; hauteur du bloc sans ballon ; largeur sans ballon ; écart ligne-ballon sans ballon ; suivi du ballon par le bloc ; couverture du presseur ; pressings suivis d'une récupération en 5 s ; pressings par match ». « Sans dégradation » : aucun écart significatif dans le sens d'une moins bonne structure au-delà de ± 5 %. Témoins lus en bande ± 5 % : buts par match, tirs par équipe, face-à-face : tirs par match, contre-pressing : récupération en moins de 5 s (part), contre-pressing collectif : récupération en moins de 5 s (part).
- Séries : avant = copie `C:\simulafoot-series\L08c-avant` (`f654b23`) ; après = `f654b23` + diff du `L08c` ; 100 matchs appariés, graines 0 à 99, PC, 18 processus ; sonde après sur les mêmes graines ; avant de la sonde : `L163-sonde-apres2-100.json` (même moteur que `f654b23`).

**17/12/2026, correction codée puis mesurée** (`v2engine/defense.py` : `wins_follow_race`, `DefensiveRoles._play_races`, `_end_team_press`, `pressing_since`, `press_carrier`, `reach`, `TRIGGER_S` retiré ; sept tests de scène ; registre des couches, ligne `MARQUAGE`). Mesures (100 matchs appariés, graines 0 à 99, PC ; `.scratch/v2-realisme/mesures/L08c-avant-100.*`, `L08c-apres-100.*`, `L08c-comparaison.log`, `L08c-sonde-apres-100.*`) :
- C2 tenu : 0 violation sur 88 720 marquages de suiveurs vérifiés au changement de porteur.
- Contrôle de l'instrument tenu : 96,8 % de courses gagnées à 0-1 m.
- **C3 manqué** : contre-pressings au-delà de 10 s 6,5 % [6,2 ; 6,9] (seuil 5 %), déclencheurs 5,8 % ; médiane 2,80 s (avant 3,70 s), quartiles 0,80 / 4,70, 95e centile 11,6 s ; épisodes de plus de 10 s : 1 153, médiane 26,2 s ; fins : relancé 573, récupération 464, course perdue 114 ; changements de porteur pendant l'épisode : 0 : 311, 1 : 268, 2 : 227, 3 : 243, 4 et plus : 104.
- Porte 1 (préfixes déclarés) : compacité autour du ballon 11,81 -> 12,50 m (+ 5,9 %, significatif), couverture du presseur 0,604 -> 0,568 (- 6,0 %, significatif), pressings suivis d'une récupération en 5 s 0,208 -> 0,170 ; hauteur du bloc sans ballon, largeur (+ 1,5 %), écart ligne-ballon (+ 4,0 %), pentes : dans ± 5 %.
- Témoins : buts 5,78 -> 5,16 par match (- 10,7 %), tirs par équipe 17,6 -> 15,85 (- 10 %), face-à-face 3,55 -> 3,05, contre-pressing : récupération en moins de 5 s 0,104 -> 0,090 ; changements de presseur par minute de pressing 5,55 -> 4,93 ; contre-pressings par match - 31. Fatigue (témoin) : attaquants 27,5 % à moins de 0,90 de la pointe contre 25,7 % à 0,98 ou plus ; minutes 0-15 27,6 %, 75-90 22,2 %.
- Série « avant » identique au `L163` (buts 5,78, tirs 17,6, passes 14,36 par minute) : base reproduite.

**17/12/2026, avis de Fred (niveau 3) et décision du propriétaire (DEC-079)** : critère d'arrêt atteint ; cause probable, non établie : la règle ne juge qu'au changement de porteur, et l'épisode continuait quand aucun receveur n'était à moins de `FOLLOW_M` (cas non tranché par DEC-074, 3 504 changements de porteur) ; 311 épisodes longs sans aucun changement de porteur (porteur qui garde le ballon, arrêt de jeu). Plafond de durée écarté (rustine, exclu par DEC-074), seconde version écartée. Décision du propriétaire : « GO, retire la règle et clos le L08c ». Correction retirée : `v2engine/` et `tests/` identiques à `f654b23` ; sonde `scripts/sonde_courses_pressing.py` gardée en lecture seule, complétée (durées sans plafond, 95e centile, part au-delà de 10 s, C2) ; `L169` créé (diagnostic des contre-pressings longs) ; leçon en section 9. Suite complète après le retrait (PC, 18 processus, 6 min 59) : 4 514 passés, 5 ignorés (`.scratch/v2-realisme/mesures/L08c-suite.log`), le compte du `L163`. Clôture allégée (aucun fichier de `v2engine/` dans le diff).

**17/12/2026, clôture (/valider-ticket-simulafoot, passage 1, base `f654b23`, fichier revu `scripts/sonde_courses_pressing.py`) :** expert APPROVED ; QC VALIDÉ ; clôture VALIDÉ. Aucune anomalie bloquante, aucune réserve. Amélioration facultative A1 : le relevé C2 de la sonde dépend du nom `pressing_since` ; dans la sonde reprise au `L169`, afficher « C2 non relevé » quand aucun marquage n'est vérifié. Points à surveiller (expert) : le `L169` tranche par écrit le cas « aucune course jouée » avant toute reprise ; `L08b` reste bloqué par cette reprise (DEC-073) ; `TRIGGER_S` reste en attendant.
