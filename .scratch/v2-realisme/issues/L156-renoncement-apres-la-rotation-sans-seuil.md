# L156: Renoncement après la rotation : retirer la rustine P3 (`LANE_CLOSED_DROP`), le porteur redécide sur ce qu'il voit

**Status:** livré (15/12/2026), validé expert + QC ; phase 0, ajouté à la fin, avant le `L141` (règle 2) ; systémique, fusion après la porte 0.

**Origine :** audit `L139a`, proposition P3 (décision du propriétaire du 14/12/2026 : « GO — abandon de 45 passes/match sur seuil calibré pour un volume : c'est une rustine de volume. Correctif après diagnostic comportemental (redécider sur ce qu'il voit), pas de seuil nouveau sans attribut. ») ; contrat de la porte 0 (`L141`), Q-L141a, avis de Fred (niveau 3) ; décision du propriétaire du 15/12/2026 : « Ok avec Fred » (DEC-054).

**Ce que verra le spectateur :** aujourd'hui, un porteur qui se retourne avec le ballon abandonne sa passe si la chance a baissé d'au moins 0,3 depuis sa décision et passé sous 0,7 (environ 45 passes abandonnées par match). Après : une fois retourné, il regarde à nouveau et choisit, une seule fois, ce qu'il ferait dans la situation qu'il voit (passe à un autre, conduite, garder le ballon, ou la même passe).

**Le défaut :** `LANE_CLOSED_DROP` = 0,3 (`v2engine/decision.py:117-122`, fonction `lane_closed_during_turn`, `:404-410`, appelée par `match.py:1140`) est une marge sans attribut ni repère, posée au `07e` pour ramener 65 abandons par match à 16 : rustine de volume au sens du `L115`. Le joueur qui se retourne et découvre sa ligne fermée ne compare pas deux chances : il voit et redécide.

**What to build :**
1. **Diagnostic, sans code moteur** : ce que le porteur voit à la fin de sa rotation ; répartition des baisses de chance entre la décision et la fin de la rotation ; ce qu'il fait aujourd'hui après un abandon. Origine de `OPEN_LANE_PROBABILITY` (0,7) : si elle n'a pas de repère, elle part avec la fonction.
2. **Correctif à la cause** : à la fin de la rotation, le porteur relance une seule fois sa décision ordinaire (`choose_action`, mêmes attributs, aucun seuil nouveau) sur ce qu'il voit ; `lane_closed_during_turn` et `LANE_CLOSED_DROP` disparaissent. Une seule redécision par passe tournée, déclenchée par la fin de la rotation, jamais à chaque pas.
3. **Repli** (avis de Fred) : si la redécision ne tient pas sans grandeur nouvelle (stabilité, réserve A3 de l'expert du `L139a`), retrait seul ; le défaut revenu est mesuré, documenté, et sa correction à la cause rangée en phase 4 (attaque, décision du porteur). Retour au propriétaire avant ce repli.

**Interdit :** seuil ou marge nouvelle sans attribut ni repère ; cible de volume (abandons, redécisions, passes) : comptes rapportés sans cible (règle d'or).

**Classification :** systémique. **Critère d'arrêt :** redécisions au plus 1 par passe tournée (test) ; porte A, lignes 1 à 15, dans sa bande (références du contrat de la porte 0) ; garde du risque de passe (K1 du `L139a`) tenue ; buts, tirs et face-à-face lus en témoins ; sinon arrêt et retour au propriétaire.

**Blocked by :** aucun (après l'assemblage `fusion/porte-0`, sur la branche `claude/v2-realisme-porte0`). **Bloque :** `L141`.

## Estimation

Diagnostic 1 h ; correctif et tests 1 h 30 ; lecture et rapport 45 min ; clôture 1 h 20. **Total 4 h 35**, confiance moyenne ; à découper (diagnostic puis correctif) si le diagnostic change le périmètre. Temps machine : paire de séries de 100 matchs et sondes (environ 30 min à 12 processus), porte A, suite complète.

## Acceptance criteria

- [ ] Diagnostic écrit avant le code, critères chiffrés déclarés avant la série
- [ ] `LANE_CLOSED_DROP` et `lane_closed_during_turn` retirés ; registre des couches et carte des attributs à jour
- [ ] Test : au plus une redécision par passe tournée
- [ ] Série avant/après (100 matchs, graines 0 à 99, PC), porte A, garde K1, témoins de la règle 4
- [ ] Suite complète ; déterminisme (deux exécutions, mêmes empreintes)
- [ ] Clôture par `/valider-ticket-simulafoot`

## Comments
- 15/12/2026, Claude : créé sur la décision du propriétaire du 15/12/2026 (« Ok avec Fred », Q-L141a du contrat de la porte 0).
## Diagnostic (15/12/2026, PC, 100 matchs, graines 0 à 99, aucun code moteur)

Sonde `mesures/L156-sonde-rotation.py` (relevé `L156-diag-100.json`, sortie `L156-diag-100.log`, 12 processus, 36 min au lieu des 15 annoncées : la décision rejouée double le coût des fins de rotation). Neutre : empreintes identiques avec et sans sonde (3 matchs de 10 min). Contrôle : quand la règle actuelle renonce, la redécision réelle est identique au rejeu de la sonde dans 4 391 cas sur 4 391.

**Lecture du code.** Pendant sa rotation, le porteur pivote vers sa cible (`match.py:2038`) ; à la fin, il voit sa ligne. Quand la règle renonce, `_step_ball` repasse déjà par la décision ordinaire (`choose_action`, sur ce qu'il perçoit). Le seuil ne décide donc que **quand** il redécide. Chaque décision brouille la valeur de chaque passe et du tir par un tirage neuf (`decision.py`, « une erreur fraîche par option ») ; seules les directions de conduite gardent leur erreur pendant la possession (`felt`, ticket 33).

**Chiffres (par match).** 550 passes jugées à la fin d'une rotation ; 43,9 renoncements, tous avec une baisse d'au moins 0,3 (règle actuelle) ; baisse de 0,1 à 0,3 et chance sous 0,7 : 35,6 passes parties quand même. Décision ordinaire rejouée à la fin de chaque rotation :

| Baisse de la chance depuis la décision | Passes | Le rejeu change d'avis |
|---|---|---|
| hausse | 183,3 | 74,8 % |
| 0 à 0,1 | 242,3 | 75,3 % |
| 0,1 à 0,2 | 46,7 | 90,4 % |
| 0,2 à 0,3 | 34,0 | 93,7 % |
| 0,3 et plus (renoncées aujourd'hui) | 43,9 | 98,7 % |

Toutes passes : même passe 20,6 %, autre passe 45,0 %, conduite 32,1 %, tir 0,8 % ; le geste rejoué demande une nouvelle rotation dans 23,1 % des cas.

**Conclusion.** Une redécision ordinaire à chaque fin de rotation ne lirait pas surtout ce que le joueur voit : sans aucune baisse de sa ligne, elle change d'avis trois fois sur quatre, par le seul tirage neuf de l'erreur de jugement. Elle remplacerait environ 410 passes par match (contre 44 aujourd'hui) : comportement artificiel (réserve A3 de l'expert du `L139a`). Le correctif « redécider sur ce qu'il voit » demande que la redécision garde l'erreur de jugement tirée à la décision, pour que seul ce qui a changé sous ses yeux déplace son choix. Question de conception soumise à Fred.
## Conception (15/12/2026) : avis de Fred (niveau 2), validé par le propriétaire

Option (A) de Fred, DEC-055 : à la décision qui crée une rotation, l'erreur de jugement est gardée par option, en écarts-types comme `felt` (passe : receveur et nature du geste ; tir ; conduite) ; à la fin de la rotation d'une passe au sol, une seule `choose_action` relit ces tirages (option nouvelle : tirage neuf ; erreur multipliée par le `sigma` du moment). Erreur gardée le temps de la rotation seulement. Le geste redécidé part, après sa propre rotation éventuelle, sans seconde redécision. `lane_closed_during_turn` et `LANE_CLOSED_DROP` retirés ; `OPEN_LANE_PROBABILITY` reste (constante validée au v2-collectif/06, lue ailleurs : correction de l'avis de Fred, qui proposait de la retirer). Restriction transitoire (DEC-020) : soumis avant application ; réponse du propriétaire du 15/12/2026 : « GO — option (A) de Fred et critères validés. »

Point signalé par Fred pour la phase 4 (décision du porteur, sans ticket) : le choix de passe est en général dominé par l'erreur de jugement (même passe dans 20,6 % des décisions rejouées).

## Critères déclarés avant la série (15/12/2026)

Témoins et garde-fous lus sur le PC, 100 matchs, graines 0 à 99, 12 processus ; avant : `f0f731f` (copie `C:\simulafoot-series\L156-avant`) ; après : branche `claude/v2-realisme-porte0` + `L156`.

1. Test : au plus une redécision par passe tournée (`test_a_redecided_gesture_leaves_without_a_second_redecision`) ; même choix à scène figée, graines de perception 0 à 49 (`test_a_pass_already_risky_at_the_decision_still_leaves`).
2. Sonde `L156-sonde-rotation.py --apres` : changements d'avis quand la chance n'a pas baissé (hausse et baisse de 0 à 0,1) : 20 % au plus (75 % avec un tirage neuf, diagnostic).
3. Même sonde : taux de changement croissant avec la baisse (hausse ≤ 0,1-0,2 ≤ 0,2-0,3 ≤ 0,3 et plus), et au moins 50 % pour une baisse de 0,3 et plus.
4. Porte A, lignes 1 à 15, dans sa bande, contre les références du contrat de la porte 0 (`docs/agents/portes.md`) ; garde du risque de passe (K1 du `L139a`) tenue.
5. Témoins (lus, jamais visés ; bande ± 5 %, `bench_series --comparer` avant/après, critères déclarés : buts par match, tirs par équipe, tirs en face-à-face) ; passes changées après la rotation rapportées sans cible (règle d'or).

Un point manqué : arrêt, retour au propriétaire, repli (B) proposé (retrait seul, défaut mesuré, cause en phase 4), sans seconde version.
## Résultats de l'option (A) (15/12/2026, PC, 100 matchs, graines 0 à 99, 12 processus)

Suite complète : 4 475 passés, 5 ignorés (tests NLG) ; deux graines de scène changées (`test_v2engine_mi_temps` 20260932 → 20260933, `test_v2engine_garde_surface` 4 → 0), comme aux tickets précédents. Relevés : banc `mesures/L156-avant-100.json` (`f0f731f`, copie `C:\simulafoot-series\L156-avant`) et `L156-apres-100.json`, comparaison `L156-comparaison.log` ; sonde `L156-apres-sonde-100.log` ; outillage : table « 0 » de `scripts/porte.py` (contrat de la porte 0), test `test_gate_0_contract_matches_portes_md`.

| Critère | Seuil | Résultat |
|---|---|---|
| 1. Une redécision par passe tournée ; même choix à scène figée | tests | tenu |
| 2. Changements d'avis sans baisse de la chance | 20 % au plus | **18,3 %** (42 066 passes ; tirage neuf : 75 %) : tenu |
| 3. Croissant avec la baisse, 50 % au moins à 0,3 et plus | croissant | 14,7 / 21,0 / 61,2 / 78,6 / 93,1 % : tenu |
| 4. Porte A, garde K1 | bande | non mesurés (arrêt) |
| 5. Témoins, bande ± 5 % | ± 5 % | **tirs par équipe 19,86 → 22,02 (+ 10,9 %, significatif) : manqué** ; buts 6,57 → 6,80 (non significatif) ; face-à-face 3,80 → 3,69 (non significatif) |

Passes tournées : même passe 68,5 %, autre passe 20,3 %, conduite 9,9 %, tir 0,4 %. Banc : 170,7 passes changées après la rotation par match (31,5 % des 542 jugées), contre 43,9 renoncements avant ; passes par match 1 267 → 1 219 ; 318 indicateurs significatifs après contrôle des fausses découvertes. Hausse des tirs diffuse (origine conduite, contres, fin de match, tous les rôles de tireur).

**Arrêt** (critère d'arrêt validé : un point manqué). Avis de Fred (niveau 3, 15/12/2026) : repli (B) déclaré, sans diagnostic préalable ; la hausse est documentée par les relevés ; hypothèse non établie : une partie des changements viendrait de tirages neufs (options nouvelles, conduites repérées par leur rang dans `_judgment_key`) ; (A) reste la bonne direction, à reconcevoir en phase 4 en assurant d'abord la continuité des clés de jugement. Question au propriétaire.

## Repli (B) (15/12/2026, décision du propriétaire : « B », DEC-056)

Mécanisme (A) retiré du code ; renoncement à la ligne fermée retiré : la passe décidée part à la fin de la rotation, sans redécision (`match._step_ball`, geste en attente réduit à porteur, action, échéance ; `ball_state.pending`). Défaut rendu, attendu : passes jouées dans une ligne fermée pendant la rotation (environ 44 par match qui étaient abandonnées). Tests adaptés : `test_pass_leaves_even_when_its_lane_closes_during_the_turn`, `test_a_pass_already_risky_at_the_decision_still_leaves` (scène de match), fichier `test_v2engine_rotation_perception.py` (trois tests). Banc : compteurs de renoncement retirés (`measure_v2.py`). Graines de scène d'origine retrouvées.

Critères de (B), déclarés avant sa série (mêmes que le contrat, sans les critères 2 et 3, propres à (A)) : tests ; porte A dans sa bande (références du contrat de la porte 0) ; garde K1 ; témoins buts, tirs, face-à-face (bande ± 5 %, contre `L156-avant-100.json`) ; défaut rendu mesuré (passes perdues et calibration de la passe, tranches de chance), sans cible. Un critère manqué : arrêt et retour au propriétaire (le défaut revenu n'est pas un échec ; une garde manquée l'est).

## Résultats du repli (B) (15/12/2026, PC, 100 matchs, graines 0 à 99, 12 processus)

Suite complète : 4 476 passés, 5 ignorés (tests NLG), 6 min 35 (`mesures/L156-suite.txt`) ; graines de scène d'origine. Relevés : banc `L156-B-apres-100.json` (comparaison `L156-B-comparaison.log`, contre `L156-avant-100.json`, `f0f731f`) ; sondes de la porte A `L156-B-trace-100.json`, `L156-B-suivi-100.json`, `L156-B-bloc-100.json` (tableau `L156-B-porte-0.log`, table « 0 » de `scripts/porte.py`) ; trace du moteur d'avant `L156-avant-trace-100.json` (`L156-B-trace-avant-apres.log`, `L156-f0f731f-trace-contre-main.log`) ; garde K1 `L156-B-k1-100.json`, `L156-B-k1-controle.log` ; sonde de rotation, mode `--repli`, `L156-B-sonde-100.json` / `.log` (neutralité contrôlée, empreintes identiques avec et sans sonde, 3 matchs de 10 min) ; déterminisme `L156-B-determinisme.log`.

| Critère de (B) | Seuil | Résultat |
|---|---|---|
| Tests | suite verte | 4 476 passés, 5 ignorés : tenu |
| Porte A (références du contrat de la porte 0) | bande | 24 lignes vertes sur 25 ; **ligne 2 (allers-retours en 2 s, défense replacement) rouge + 5,6 %** : cumul de la phase 0 (`main` → `f0f731f` + 3,4 %, significatif ; `f0f731f` → + `L156` + 2,1 %, p = 0,03, non significatif après Holm, dans la bande) ; renvoyée au critère 3 de la porte 0 (DEC-057) |
| Garde K1 (passes au sol, 7 tranches) | 1 tranche hors IC au plus, écart ≤ 1 point | 0 tranche hors IC, écart 0,00 point : tenu |
| Témoins (± 5 %, contre `f0f731f`) | bande | **tirs par équipe 19,86 → 18,53 (− 6,7 %, significatif)** ; buts 6,57 → 5,90 (− 10 %, IC de l'écart [− 1,27 ; − 0,07], non signalé après contrôle des fausses découvertes) ; face-à-face 3,80 → 3,60 (non significatif) : hors bande vers le bas, lus comme le défaut revenu (DEC-057) |
| Défaut rendu, mesuré sans cible | — | pertes de balle 221,8 → 240,9 par match (+ 8,6 %) ; passes réussies 84,5 → 83,3 % ; 229 indicateurs significatifs après contrôle (318 avec (A)) |
| Condition de DEC-057 : pertes attendues sur les passes que l'ancienne règle abandonnait ≥ la moitié des + 19 | ≥ 9,5 par match | **42,3 passes par match, 24,8 pertes attendues (IC [23,9 ; 25,8])** : tenu |

Décision du propriétaire sur la lecture (DEC-057, 15/12/2026, avis de Fred niveau 3) : « Oui j'accepte » : témoins lus comme le défaut revenu (dette n° 20 de `docs/agents/portes.md`, cause en phase 4 : `L157` créé, ordre 25c) ; base des témoins des tickets des phases 1 et 2 : `L156-B-apres-100.json` ; ligne 2 renvoyée au rejeu de la porte 0 ; relecture du critère 4 (contre le cumul de la phase 0) acceptée explicitement.

Relevés réutilisables par la porte 0 (`L141`) si le moteur ne change plus : banc, trace, suivi, bloc, K1 ci-dessus (code figé pendant les séries).

## Décisions de Fred

- Conception (A), niveau 2, soumise au propriétaire (DEC-055) : « GO — option (A) de Fred et critères validés. » ; retirée après son critère manqué.
- Repli (B) sans diagnostic préalable, niveau 3 (DEC-056) : « B ».
- Lecture des témoins de (B) et renvoi de la ligne 2 à la porte 0, niveau 3 (DEC-057) : « Oui j'accepte ».

## Temps passé

Estimé 4 h 35 ; réel environ 7 h 10 (+ 56 %). Cause : option (A) développée, mesurée puis retirée sur son critère d'arrêt ; second jeu de séries et de sondes pour (B) ; trois consultations de Fred et deux décisions du propriétaire non prévues. Temps machine à part : environ 5 h (sondes de diagnostic, séries, sondes de la porte A, garde K1).
- 15/12/2026, clôture, passage 1 : expert APPROVED (A1 facultatif : table « 0 » de `porte.py` relève de l'outillage de la porte 0 ; A2 facultatif : deux tests de réorientation proches, gardés comme garde de non-retour) ; QC VALIDÉ (réserve : fins de ligne non contrôlées) ; clôture VALIDÉ.
