# L51b: Défense centrale : la ligne garde sa référence pendant la passe adverse

**Status:** livré (16/12/2026), validé expert + QC ; phase 1, lot `L51`, avant la porte `L142` ; systémique, fusion après la porte 1.

**Origine :** `L51a` (Q3, Q4) : 63 % des sauts francs de la hauteur de ligne (> 2 m en 0,1 s) naissent quand le porteur adverse lâche le ballon ou le reçoit : le terme de pression (± `PRESSURE_STEP_M`, 5 m) n'existe que s'il y a un porteur ; le retard de ligne rejoue ce saut (57 % des sauts de plus de 2 m de la place d'un DC). Le couvreur de la profondeur, lui aussi lié au porteur, disparaît pendant 100 % des passes adverses en profondeur (épisodes de 0,5 s en médiane).

**Ce que verra le spectateur :** quand l'adversaire passe le ballon, la dernière ligne ne fait plus un bond de plusieurs mètres pendant le vol ; le défenseur qui couvre la profondeur reste en couverture quand la passe en profondeur part, au lieu de remonter.

**Piste (Fred, DEC-060, à reprendre au contrat)** : pression et couverture lisent la dernière possession adverse et le receveur visé (`BallState.receiver`, déjà exposé), une seule couche (registre des couches) ; leur durée vient de la passe (temps de vol), sans hystérésis, sans maintien minimal, sans marge. Le retard de ligne (`line_lag_s`, Teamwork, `L114`) n'est pas une cible : il transmet les sauts de la hauteur de ligne sans les dupliquer (réserve A1 de l'expert du `L51a`) ; les sauts qui lui sont attribués doivent baisser dans la même proportion que ceux de la hauteur. Après correction, rejouer `L51a-retournements-place.py` : si les retournements de la dernière ligne ne reviennent pas vers 6,3 par joueur et par minute, réexaminer l'interaction avec le `L128` (retour à pleine allure vers une cible qui bouge). Interdit : lisser la place, retarder un changement par une durée sans attribut, rechiffrer `DEPTH_DROP_M` sans proposition au propriétaire.

**Classification :** systémique (toute la dernière ligne, plusieurs couches) ; fusion après la porte 1. **Critère d'arrêt :** à poser au contrat ; garde : retournements de la dernière ligne ≤ 8,88 par joueur et par minute + 5 % (contre `df572f6`), ligne 2 de la porte A ≤ + 5 % (Holm), buts, tirs et face-à-face témoins (± 5 %). Le `L51b` ne fait pas baisser la ligne 2 : retour au propriétaire sans seconde version.

**Mesures attendues :** sauts francs de la ligne par cause (`scripts.sonde_hauteur_ligne`), sauts de la place des DC (`mesures/L51a-termes.py`), épisodes du couvreur (`mesures/L51a-couverture.py`), série `bench_series` avant/après de 100 matchs (`--criteres` déclarés avant).

**Blocked by :** `L51a`.

## Estimation (annoncée le 16/12/2026)

Analyse et contrat 45 min ; développement 1 h ; tests 45 min ; mesures et intégration 45 min ; clôture (expert + QC) 45 min. **Total ≈ 4 h**, confiance moyenne (l'interaction avec le `L128` peut demander un passage de diagnostic). Temps machine à part : série « avant » 100 matchs (≈ 20 min), après le code : série « après » 100 matchs, sonde de la ligne, sonde des traces (ligne 2), sondes du `L51a`, suite complète (≈ 1 h 10 à 14 processus).

## Contrat (16/12/2026, déclaré avant la série « après » ; DEC-061, Fred niveau 3, validée par le propriétaire : « option 1 »)

**Modèle retenu (option E de Fred, différente du `L120`)** : pendant une passe adverse en vol (`ball.holder` vide, `ball.receiver` adverse, `ball.last_pass_team` adverse), la dernière ligne garde le terme de pression lu sur le passeur au dernier pas où il avait le ballon (0 sans valeur) ; elle relit au contrôle du receveur, comme aujourd'hui. Le couvreur de la profondeur désigné au dernier pas avec porteur reste désigné pendant le vol, sans nouveau tirage ni purge des tirages ; les conditions géométriques (ligne d'au moins `DEPTH_SPACE_M`, personne au-delà de la ligne) restent lues à chaque pas : si l'une tombe, il cesse et n'est pas remplacé avant la réception. Ballon libre hors passe, porteur de l'équipe, remise en jeu : inchangés. Aucune constante, durée, marge ni couche nouvelle ; `DEPTH_DROP_M` et `line_lag_s` inchangés ; le receveur ne sert qu'à reconnaître une passe adverse en vol, jamais à lire la pression.

**Mesure préalable M1** (Fred, niveau 1, boucle ouverte, moteur `df572f6` inchangé, 20 matchs, `mesures/L51b-m1.py`, `L51b-m1-20.log`, empreinte du match 0 identique au banc, 0 écart de décomposition) : sauts francs « passe » 9,09 → 3,68 par minute d'équipe sans ballon (**− 59,5 %** ; départ 4,56 → 0,09, réception 3,12 → 2,18) ; changements de sens de la hauteur (> 0,5 m puis opposé en 1 s) 9,96 → 6,38 (**− 35,9 %**). Lecture déclarée (− 50 % au moins et changements de sens en baisse) : tenue, modèle soumis au propriétaire.

**Critères d'acceptation** (série « après » de 100 matchs, graines 0 à 99, PC, contre `L51b-avant-100.json` sur `6b61a2b`, moteur identique à `df572f6`) :
1. **Principal 1** : sauts francs « passe » (sonde `scripts.sonde_hauteur_ligne` adaptée, reconstruction à 0 écart) d'au plus **5,57** par minute d'équipe sans ballon (− 40 % sur 9,28, `L141-cand-ligne-100.json`).
2. **Principal 2** : retournements de la dernière ligne pas en hausse (point d'au plus 8,88 par joueur et par minute) ; garde dure 9,32 (+ 5 %).
3. **Ligne 2 de la porte A** (allers-retours en 2 s, défense replacement) **en baisse** contre `df572f6` (`L156-B-trace-100.json`), IC à 95 % entièrement sous 0 après Holm.
4. **Couvreur** : 0 disparition pendant le vol d'une passe adverse en profondeur hors chute d'une condition géométrique (comptée à part, `mesures/L51a-couverture.py` adaptée).
5. **Témoins** (`--criteres` : `buts par match;tirs par équipe;face-à-face;grosses occasions par match`) dans ± 5 % ; hors-jeu, appels dans le dos, hauteur du bloc sans ballon et compacité dans le bruit (lus au contrôle des fausses découvertes).
6. Suite complète verte ; déterminisme : deux exécutions, mêmes empreintes.

**Classification** : systémique (référence de toute la dernière ligne, plusieurs couches en aval) ; fusion après la porte 1 (`L142`).
**Critère d'arrêt** : un critère 1 à 5 manqué -> retour au propriétaire, sans seconde version. Une alerte se rejoue sur les graines 100 à 199 avant de conclure.

## Implémentation (16/12/2026)

- `v2engine/bloc.py` (`Bloc.update`, champ `release_pressure`, docstring du module) : pendant une passe adverse en vol, la hauteur de ligne ajoute le terme lu sur le passeur au dernier pas où il avait le ballon ; ballon libre hors passe, ballon à l'équipe ou mort : terme oublié (la lecture appartient à la possession en cours ; écart à M1, qui gardait la dernière valeur de tout le match : seule une passe sans porteur lu, une remise en jeu directe par exemple, en diffère, et y reprend le 0 d'avant). Couvreur : pendant le vol, le couvreur désigné au pas précédent reste, sans tirage, tant que l'espace existe ; sinon il cesse, sans remplaçant avant le contrôle suivant. Environ 25 lignes de moteur, aucune constante.
- `scripts/sonde_hauteur_ligne.py` : décomposition à l'état « passe adverse » = `Bloc.release_pressure` (0 avant le `L51b`) ; 0 écart de décomposition sur 100 matchs.
- `tests/test_v2engine_ligne_passe.py` (9 tests : lecture tenue pendant le vol, pressé et libre ; une seule variation à la réception ; ballon libre ; passe de notre équipe ; lecture propre à la possession ; couvreur sans tirage pendant le vol ; espace qui disparaît sans remplaçant ; interception).
- `docs/REGISTRE_COUCHES_V2.md` : `L51b` ajouté à « Revenir à sa place, sans ballon » (même référence, aucune couche ni lecture d'attribut nouvelle).

## Résultats (16/12/2026, PC, graines 0 à 99 appariées sauf mention)

Relevés dans `mesures/` : banc `L51b-avant-100.json` (`6b61a2b`, copie `C:\simulafoot-series\L51b-avant`, 12 processus) et `L51b-apres-100.json` (14 processus), comparaison `L51b-comparaison.log` ; sonde de la ligne `L51b-apres-ligne-100.log` contre `L141-cand-ligne-100.json` (`df572f6`, même moteur) ; traces `L51b-apres-trace-100.json` contre `L156-B-trace-100.json` ; lecture `L51b-lecture.log` (`L51b-lecture.py`) ; couvreur `L51b-couverture-20.log` (`L51b-couverture.py`) ; appels `L51b-appels-comparaison.log` (`L51b-appels.py`).

| Critère | Mesure | Résultat |
| --- | --- | --- |
| 1. sauts francs « passe » ≤ 5,57 par minute | sonde de la ligne, appariée | 9,27 -> **3,56** (− 61,6 %, IC [− 64,0 ; − 59,1]) : **tenu** ; toutes causes 14,69 -> 8,32 (− 43,3 %) ; sauts de plus de 0,5 m 80,2 -> 70,0 par minute |
| 2. retournements de la dernière ligne pas en hausse (≤ 8,88 ; garde 9,32) | idem | 8,91 -> **8,48** (− 4,9 %, IC [− 5,5 ; − 4,2]) : **tenu** |
| 3. ligne 2 de la porte A en baisse (IC sous 0, Holm) | traces, table « 0 » | 2,614 -> **2,517** (− 3,7 %, [− 0,141 ; − 0,052], Holm) : **tenu** (dette n° 21 : `b0d3924` 2,476) ; ligne 4 (cibles à 10 m/s ou plus, camp défense) 23,15 -> 19,41 (− 16,2 %) ; lignes 1, 3a, 3b sans écart après Holm |
| 4. couvreur jamais perdu pendant une passe en profondeur avec l'espace encore là | 20 matchs | 26 passes en profondeur couvertes au départ : **0** perte avec l'espace, 11 par disparition de l'espace : **tenu** |
| 5. témoins ± 5 % (critères déclarés, testés seuls) | banc apparié | 0 significatif : buts 5,90 -> 6,27 (+ 6,3 %, IC de l'écart [− 0,28 ; + 1,02]), tirs par équipe 18,53 -> 18,43, face-à-face (tirs) 3,60 -> 3,82 (+ 6,1 %, [− 0,34 ; + 0,78]), grosses occasions 162,6 -> 165,8 (+ 2,0 %) : **tenu** (points de buts et face-à-face au-dessus de + 5 %, non significatifs : à relire à la porte 1) |
| 5. dans le bruit : hors-jeu, appels dans le dos, hauteur du bloc sans ballon, compacité | banc, contrôle des fausses découvertes | hors-jeu 3,91 -> 4,26 (n.s.), compacité + 0,01 m (n.s.), hauteur du bloc sans ballon + 0,18 m (n.s.) ; **appels dans le dos 74,62 -> 85,88 (+ 15 %, significatif) : manqué** ; aussi appels en arc − 11,8 par match, hauteur du bloc sans ballon porteur pressé + 0,38 m (significatifs) |
| 6. suite et déterminisme | | suite complète **4 485 passés, 5 ignorés** (tests NLG), 6 min 08, `-n 14` (`L51b-suite.txt`) ; deux exécutions indépendantes (sonde de la ligne et sonde du couvreur), **20 empreintes identiques sur 20** |

**Critère 5 manqué, retour au propriétaire (critère d'arrêt)** : avis de Fred (niveau 3) : l'attaquant décide sur la vraie ligne du hors-jeu, et le compteur range « dans le dos » toute course qui finit à 2 m ou moins de la ligne lue à la fin ; mesure d'abord. Propriétaire, 16/12/2026 : « Oui » (option 3, règle de clôture énoncée dans la question). **Mesure** (20 matchs appariés, avant / après) : comptés 76,35 -> 88,40 par match ; hausse + 12,05, dont **courses vers un espace libre + 11,95 (99 %)** ; **appels dans le dos décidés − 3,9 %** (394,4 -> 379,0) ; ligne du hors-jeu à la fin des courses vers un espace libre environ 1 m plus haute ; 85 % de la hausse des courses vers un espace libre (+ 10,2 sur + 11,95) ont une passe de l'équipe en vol pendant la course : **effet de la mesure et du modèle**, clôture avec le correctif (DEC-062). Reste non diagnostiqué : appels en arc « porteur pas prêt » − 5,6 % (20 matchs).

**Lecture** : la ligne ne revient plus à une hauteur « neutre » pendant le vol ; elle ne bouge plus qu'une fois par passe, au contrôle. Les défenseurs de la dernière ligne font moins de demi-tours, et la dette n° 21 revient presque au niveau de `b0d3924`. Le reste des sauts francs : réception (2,2 par minute en M1), plafond de l'attaquant le plus avancé (4,8), cible du `L51c`.

**Points à vérifier à l'écran** : pendant une passe adverse, la dernière ligne ne fait plus de bond ; sur une passe en profondeur, le couvreur reste 3 m sous la ligne jusqu'au contrôle ; sur un ballon long joué par un passeur pressé, la ligne reste haute pendant le vol (risque d'appel dans le dos : face-à-face à surveiller).

## Durée réelle

Analyse, Fred (deux consultations), M1 et contrat 1 h 15 ; développement 25 min ; tests et registre 25 min ; mesures, sondes et lecture 1 h ; option 3 (question, sonde, lecture) 40 min ; clôture (estimée) 45 min. **Total ≈ 4 h 30 pour 4 h estimées (+ 12 %).** Temps machine à part : banc avant 20 min, M1 4 min, banc après et sonde de la ligne 46 min, traces et couvreur 31 min, suite 6 min, appels 8 min.

## Décisions de Fred
- DEC-061 (niveau 3) : modèle « lecture de la frappe tenue pendant le vol » et contrat ; M1 (niveau 1) lancée avant la question ; validée par le propriétaire le 16/12/2026 : « option 1 ».
- DEC-062 (niveau 3) : critère 5 manqué (appels dans le dos), mesure avant décision puis clôture si la hausse vient du comptage ; validée par le propriétaire le 16/12/2026 : « Oui » ; mesure : 99 % de la hausse vient du comptage, appels décidés − 3,9 %.

## Comments
- 16/12/2026, Claude : créé par le diagnostic `L51a`.
- 16/12/2026, Claude : ouvert ; série « avant » `mesures/L51b-avant-100.json` (100 matchs, 12 processus, copie `C:\simulafoot-series\L51b-avant`, `6b61a2b`) ; Fred consulté avec l'historique du `L120` ; M1 ; DEC-061.
- 16/12/2026, clôture, passage 1 : expert APPROVED_WITH_RESERVATIONS ; QC VALIDÉ ; clôture VALIDÉ (base `6b61a2b`, empreinte `b40915c2…`). Réserve A1 (buts + 6,3 % et face-à-face + 6,1 % en point, non significatifs, dans le sens d'une ligne plus exploitable dans son dos : relus à la porte 1, `L142`, sur les graines 0 à 199 si le point reste au-dessus de + 5 % ; hausse confirmée -> diagnostic des ballons longs de passeurs pressés pendant le vol avant d'ouvrir la phase 2, jamais un réglage de volume) acceptée par le propriétaire le 16/12/2026 : « oui ». A2 facultatif : appels en arc « porteur pas prêt » − 5,6 % (20 matchs), relus avec A1 à la porte 1. QC : mêmes points à garder en vue, sans effet sur son verdict.
