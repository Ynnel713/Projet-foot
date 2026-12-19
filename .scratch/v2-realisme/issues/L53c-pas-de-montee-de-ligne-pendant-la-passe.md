# L53c: Pas de montée de la dernière ligne pendant le vol d'une passe adverse

**Status:** livré (17/12/2026), validé expert + QC ; **clos sans correction** : correction de DEC-069 essayée puis retirée, contrat manqué (C3 manqué, C6 dont l'IC chevauche son seuil ; « un seul échec : retour, sans seconde version ») ; moteur inchangé (`fec89be`), mesure seule à la clôture ; phase 1, lot `L53` (ancien `09k`, réduit), créé par le diagnostic `L53a` (DEC-064, décision du propriétaire du 16/12/2026 : « Oui, je suis Fred »).

**Délégation (17/12/2026)** : « Ok finalise seul le ticket actuel et enchaine automatiquement avec le ticket outillage. Ne me sollicite pas je valide automatiquement toutes tes recommandations et celles des experts ». Valable pour le `L53c` et le `L159` seulement (`CLAUDE.md`, « Délégations et réserves de l'expert ») ; les conditions écrites de DEC-069 restent (un seul échec ou un IC qui chevauche un seuil : pas de seconde version).

**Origine :** `L53a`, M1 : pendant le vol des passes adverses, la ligne monte encore 34,6 % [33,4 ; 35,8] de son mouvement (0,87 m/s de montée contre 1,65 m/s de descente), par le terme du ballon (0,40 m/s) et par le plafond (0,43 m/s) ; la pression est déjà tenue pendant le vol (`L51b`). Les signaux de montée de l'ancien `09k` (passe en retrait, dos au but) ne sont pas repris : la ligne qui ne monte pas y est, dans environ 80 % des cas, déjà à une limite validée (piège de `TRAP_DEPTH_M`, ligne plus lente que l'attaquant, pression maximale).

**Ce que verra le spectateur :** si la mesure d'entrée confirme le défaut, une fois une passe adverse vers l'avant partie, la dernière ligne ne monte plus (le hors-jeu se juge au départ) ; elle peut reculer ; sur une passe en retrait, elle continue de pousser.

**Questions d'entrée (mesure avant le périmètre, sans code moteur) :**
1. Passes vers l'avant et passes en retrait séparées : une ligne qui pousse pendant une passe en retrait (le ballon recule) est le comportement juste et n'est pas visée. La mesure d'entrée porte sur les montées en vol des **passes vers l'avant seules** (terme du ballon et plafond compris), avec un seuil déclaré avant la série ; **si ces montées sont marginales sous ce seuil, le `L53c` est clos sans correction** (réserve A1 de l'expert du `L53a`, acceptée par le propriétaire le 16/12/2026 : « j'accepte »).
2. Défenseurs qui traînent sous la ligne au départ des passes en profondeur au-delà de ce que leur retard Teamwork explique (71,7 % des cas « retard », `L53a`, M2) : cause à attribuer (piste : sauts francs du plafond, DEC-063).

**Périmètre :** les termes de la hauteur de ligne (`bloc.py`, `Bloc.update`) pendant le vol : enrichir les termes existants, sans terme à côté (une seule couche). Toute amplitude, durée ou distance nouvelle : tirée d'un attribut, sinon constante produit au propriétaire.

**Classification :** systémique. **Critère d'arrêt :** à poser au lancement, avant le code ; gardes : hors-jeu sifflés (4,17 par match au `L53a`), retournements de la dernière ligne (8,415), ligne 2 de la porte A ; buts, tirs, face-à-face en témoins.

**Blocked by :** `L53b` (mesuré contre sa série « après »). **Bloque :** porte 1 (`L142`).

## Contrat de la mesure d'entrée (DEC-068, Fred niveau 2, validé par le propriétaire le 16/12/2026 : « Go »)

Passes classées par l'avancée réelle du ballon pendant le vol (± 3 m, `BACKWARD_PASS_M` ; latérales à part ; sensibilité à 0 m). Métrique principale : part des passes vers l'avant où la ligne de référence monte d'au moins 1 m au-dessus de sa valeur au départ (IC 95 %), mètres de montée répartis par cause : ballon (contrôle, < 2 % attendu), pression, plafond qui s'applique ou cesse, plafond (i) autre attaquant, (ii) autre ancre, (iii) nouvelle perception, (iv) mouvement continu. Lecture déclarée : borne haute sous 5 % : clos sans correction ; sinon (iv) majoritaire : correction dans le périmètre, soumise à Fred avant le code ; (i)+(ii)+(iii) majoritaires : retour au propriétaire (DEC-063). Q2 : transition, retard Teamwork exact (ligne vue), poursuite, propre au joueur ; ≥ 50 % en (2)+(3) : même cause que Q1 ; ≥ 50 % en (4) : niveau 3 ; non attribués > 10 % : inconcluant.

## Mesure d'entrée (16/12/2026, PC, moteur `fec89be`, graines 0 à 39)

Sonde `mesures/L53c-entree.py`, relevé `L53c-entree-40.json`, lecture `L53c-entree-40.log` (6,8 min) ; empreintes des matchs 0 à 2 identiques à celles du même moteur sans sonde (`L53b-diag-40.json`).

| Mesure | Résultat | Lecture déclarée |
|---|---|---|
| Contrôle du classement : montée par le terme du ballon sur les passes vers l'avant | 0,1 % des mètres de montée | < 2 % : classement juste |
| Passes vers l'avant (± 3 m) où la ligne monte d'au moins 1 m en vol | **14,6 % [14,0 ; 15,3]** (31 par équipe et par match) ; à ± 0 m : 12,7 % ; dernière ligne réelle : 13,4 % | ≥ 5 % : défaut non marginal |
| Cause des mètres de montée (passes vers l'avant) | **(iv) mouvement continu 72,6 %** ; (i) + (ii) + (iii) 21,0 % ; plafond qui s'applique ou cesse 6,3 % ; ballon 0,1 % | (iv) majoritaire : correction dans le périmètre, soumise à Fred avant le code |
| Passes en retrait : montée d'au moins 1 m | 51,2 % (ballon 63 % des mètres) | comportement juste, non visé |
| Q2 (539 cas, 1 911 passes en profondeur) | transition 24,9 % ; retard Teamwork exact 3,5 % ; poursuite 34,3 % ; propre au joueur 32,7 % (replacement 31,5 %) ; non attribués 4,6 % | aucune classe à 50 % : ni « même cause » ni niveau 3 ; la poursuite vient à 72 % du mouvement continu du plafond (même cause que Q1) |

## Contrat de la correction (DEC-069, Fred niveau 2 ; GO conditionnel du propriétaire le 16/12/2026 : « GO conditionnel — correction validée, code pas encore lancé tant que deux points ne sont pas écrits noir sur blanc »)

Pré-enregistré avant le code et avant les séries (16/12/2026). Moteur de base : `fec89be` (PC). Moteur figé pendant les mesures ; tableau de bord (porte) mis à jour à la porte seulement. Le ticket gardien « communication » (`v2-attributs-restants/03a`) reste le porteur de la cause des sauts de perception (DEC-063 non rouverte).

**Règle (rappel)** : plafond mémorisé à chaque pas avec porteur adverse ; pendant le vol d'une passe adverse dont la vitesse du ballon, lue au premier pas du vol, a une composante strictement positive vers notre but : plafond = min(plafond mémorisé, plafond courant) ; relecture au contrôle ; sans valeur mémorisée : plafond courant ; terme du ballon et pression inchangés. **Replacement au contrôle sans délai nouveau** : au premier pas où un porteur existe (ou hors vol adverse), l'état est effacé et le plafond est celui du calcul courant, au même pas ; aucun délai, aucune constante ; vérifié par un test unitaire (relecture au premier pas avec porteur) et à la relecture du code (aucune minuterie, aucune durée).

**Définitions (identiques à la mesure d'entrée, sonde `mesures/L53c-entree.py`)** :
- *passe vers l'avant* : vol d'une passe adverse (état « passe adverse » de la décomposition, `scripts/sonde_hauteur_ligne.components`) dont le ballon s'est approché du but défendu d'**au moins 3 m** (`BACKWARD_PASS_M`) entre le premier pas du vol et le premier pas après le vol (contrôle, interception, sortie) ; *en retrait* : éloigné d'au moins 3 m ; latérale : entre les deux (rapportée, hors critères). Le moteur, lui, lit le sens sur la vitesse du ballon au départ : la mesure reste celle de l'entrée, pour ne pas mesurer la règle par elle-même ;
- *monte d'au moins 1 m* : la hauteur de la ligne de référence (`Bloc.lines[équipe]`) atteint, à un pas du vol, sa valeur au premier pas du vol plus **1,0 m** ou davantage ; part = vols qui montent / vols de la classe, IC 95 % par rééchantillonnage des matchs (2 000 tirages, graine 0) ;
- *défenseurs qui traînent (« poursuite »)* : au départ d'une passe adverse en profondeur (étiquette « passe en profondeur » ou receveur visé plus de 20 m en avant du passeur), défenseur de champ dont la place (cible) est à moins de 1 m sous la ligne mais qui est à plus de 1 m sous elle, un attaquant entre lui et la ligne, hors couverture de la profondeur et hors marquage, qui n'est ni en transition (possession perdue depuis moins que son délai de réaction + son temps d'arrivée à sa place), ni sur la ligne qu'il voit (`Bloc._line_for`), et dont le dernier instant t0 sur la ligne vue (historique de 12 s) date de moins que (montée de la ligne vue depuis t0) / vitesse atteignable + temps de montée en vitesse ; compté en nombre de cas sur les matchs de la sonde ;
- *cause principale* : parmi les mètres de montée de la ligne de référence pendant les vols des passes vers l'avant, répartis pas à pas entre ballon, pression, plafond qui s'applique ou cesse, plafond (i) autre attaquant le plus avancé, (ii) autre ancre, (iii) nouvelle perception (position perçue qui bouge de plus de 1,5 fois la course possible sur le pas), (iv) mouvement continu : la cause qui en porte la plus grande part (rapportée, hors critères) ;
- *sauts de perception* (garde de non-fuite) : pas où le plafond varie de plus de **0,5 m** (`JUMP_M` de la sonde du `L112`) par la cause (i), (ii) ou (iii), comptés **hors du vol des passes vers l'avant** (hors vol adverse, et pendant les vols en retrait ou latéraux), par match, montées et descentes ensemble.

**Échantillons** : sonde `L53c-entree.py`, **200 matchs appariés, graines 0 à 199**, avant (moteur `fec89be`, sans le code) et après (même machine, `--processus 14`) : à 40 matchs, la demi-largeur de l'IC d'une différence relative serait de ± 6,6 % (critère C2 inatteignable), à 200 de ± 2,9 % (calcul sur la mesure d'entrée). Série `bench_series` de **100 matchs** (graines 0 à 99) avec traces, après, contre `L53b-apres-100.json` et `L53b-apres-trace-100.json` (même moteur `fec89be`, même machine).

**Critères (un seul manqué, ou un IC qui chevauche son seuil : arrêt et retour au propriétaire, sans seconde version)** :
- C1 : passes vers l'avant qui montent d'au moins 1 m : **borne haute de l'IC 95 % de la part après < 5,0 %** (base : 14,6 % [14,0 ; 15,3] à 40 matchs ; base à 200 matchs relevée avant le code) ;
- C2 : passes en retrait qui montent d'au moins 1 m : **IC 95 % de la différence relative appariée (après − avant) / avant entièrement dans [− 5 % ; + 5 %]** (base : 51,2 % à 40 matchs ; base à 200 relevée avant le code) ;
- C3 : cas « poursuite » : **après ≤ la moitié de l'avant**, IC 95 % du rapport (après / avant, rééchantillonnage apparié des matchs) entièrement sous 0,5 (base : 185 cas sur 40 matchs, 4,6 par match ; base à 200 relevée avant le code) ;
- C4 : retournements de la dernière ligne, par joueur et par minute (sonde, même définition que le `L53b`) : **borne haute de l'IC 95 % de la différence relative appariée ≤ + 5 %** (base : 8,455 au `L53b` ; base à 200 relevée avant le code) ;
- C5 : ligne 2 de la porte A, par minute (`scripts/porte.py`, traces de 100 matchs) : **borne haute de l'IC 95 % de la différence relative appariée ≤ + 5 %** et pas de hausse significative après Holm (base : 2,546, `L53b-apres-trace-100.json`) ;
- C6 : hors-jeu sifflés par match : **baisse relative d'au plus 10 %, IC 95 % de la différence relative appariée (sonde, 200 matchs) entièrement au-dessus de − 10 %** (base : 4,88 par match sur 100 matchs, `L53b-apres-100.json` ; base à 200 relevée avant le code) ;
- C7 : face-à-face du gardien par match (`bench_series --comparer`, indicateur « face-à-face ») : **IC 95 % de la différence relative entièrement dans [− 15 % ; + 15 %]** (base : 21,05 par match, `L53b-apres-100.json`) ;
- C8, garde de non-fuite : sauts de perception hors vol des passes vers l'avant, par match : **IC 95 % de la différence relative appariée entièrement au-dessus de − 5 %** ; une baisse au-delà serait une correction cachée de DEC-063 (base à 200 relevée avant le code).
Témoins (règle 4, jamais cibles, lus en bande) : buts, tirs par équipe, tirs en face-à-face. `bench_series --comparer --criteres` : « hors-jeu;face-à-face;buts par match;tirs par équipe » (C7 et témoins ; les autres indicateurs passent le contrôle des fausses découvertes).

**Bases à 200 matchs, relevées avant le code** (17/12/2026, PC, moteur `fec89be`, graines 0 à 199, `mesures/L53c-avant-200.json` et `.log` ; empreintes des matchs 0 à 2 identiques à la mesure d'entrée ; durée 363 min au lieu d'environ 35, machine probablement en veille la nuit, relevé complet) :
- C1 : passes vers l'avant qui montent d'au moins 1 m : **14,4 % [14,1 ; 14,7]** (31,2 par équipe et par match) ; cause principale : (iv) mouvement continu, 72,1 % des mètres ; contrôle du ballon 0,3 % ;
- C2 : passes en retrait : **51,7 % [50,6 ; 52,8]** ;
- C3 : cas « poursuite » : **1 176** (5,9 par match) ;
- C4 : retournements de la dernière ligne : **8,495** par joueur et par minute ;
- C6 : hors-jeu : **4,86** par match ;
- C8 : sauts de perception hors vol des passes vers l'avant : **505,9** par match ;
- C5 et C7 : bases des relevés du `L53b` (ligne 2 : 2,546 ; face-à-face : 21,05), comme écrit plus haut.

**Autres contrôles** : tests unitaires de `Bloc.update` (passe vers l'avant avec attaquant qui revient : plafond qui ne monte pas ; course dans le dos : plafond qui descend ; passe en retrait : plafond qui suit ; relecture au premier pas avec porteur ; vol sans porteur adverse avant : pas de valeur mémorisée) ; contrôle « attribut 99 contre 11 » vert ; déterminisme (deux exécutions, mêmes empreintes) ; suite complète comparée à 4 502 passés, 5 ignorés (PC) ; registre des couches (`L53c` ajouté à l'entrée du `L51b`).

## Résultat de la correction (17/12/2026, PC, sonde `L53c-entree.py`, 200 matchs appariés, graines 0 à 199)

Code essayé : `Bloc.update` (`v2engine/bloc.py`), plafond tenu pendant le vol d'une passe adverse vers notre but, relu au contrôle sans délai ; six tests unitaires (passe vers l'avant avec attaquant qui revient, course dans le dos, passe en retrait, sens lu une fois, relecture au premier pas avec porteur, vol sans porteur avant), tous verts ; registre des couches mis à jour. Moteur figé pendant la sonde. Relevés : `mesures/L53c-apres-200.json` et `.log` (six tranches de 36 matchs, `L53c-apres-200-t*.json` ; la première exécution d'un seul tenant, à 18 processus, a saturé la mémoire vive et a été arrêtée, voir `L159`) ; lecture `mesures/L53c-lecture.py --sans-traces` → `mesures/L53c-lecture.log`.

| Critère | Avant (`fec89be`) | Après | IC 95 % | Seuil | Verdict |
|---|---|---|---|---|---|
| C1 passes vers l'avant qui montent ≥ 1 m | 14,37 % | 0,29 % | [0,25 ; 0,33] | borne haute < 5 % | tenu |
| C2 passes en retrait qui montent ≥ 1 m | 51,68 % | 51,53 % | écart − 0,3 % [− 1,2 ; + 0,6] | dans ± 5 % | tenu |
| C3 cas « poursuite » | 1 176 | 1 185 | rapport 1,01 [0,92 ; 1,12] | entièrement sous 0,5 | **manqué** |
| C4 retournements de la dernière ligne | 8,495 | 8,487 | − 0,1 % [− 0,6 ; + 0,4] | borne haute ≤ + 5 % | tenu |
| C6 hors-jeu par match | 4,86 | 4,45 | − 8,5 % [− 16,3 ; + 0,2] | entièrement au-dessus de − 10 % | **manqué** (IC qui chevauche le seuil) |
| C8 sauts de perception hors vol des passes vers l'avant | 505,9 | 509,9 | + 0,8 % [− 0,8 ; + 2,3] | au-dessus de − 5 % | tenu |

Témoins de la sonde (règle 4) : buts 5,93 → 5,96 par match, tirs 36,9 → 36,3. C5 (ligne 2 de la porte A) et C7 (face-à-face) non mesurés : le contrat est déjà manqué, la série de 100 matchs et les traces ne servaient qu'à juger la correction.

**Lecture.** La règle fait ce qu'elle dit : la ligne ne monte plus pendant les passes vers l'avant (14,4 % → 0,3 %), les passes en retrait, les retournements et les sauts de perception hors vol sont inchangés (pas de correction cachée de DEC-063). Mais les défenseurs qui traînent sous la ligne au départ des passes en profondeur (C3, le symptôme visé par la question 2) ne bougent pas : rapport 1,01. L'hypothèse de la mesure d'entrée (la poursuite vient à 72 % du mouvement continu du plafond pendant les vols) est réfutée : ces défenseurs sont en retard sur une ligne qui a monté **avant** le départ de la passe, pendant la possession adverse, pas pendant le vol. Le hors-jeu baisse (− 8,5 %, IC jusqu'à − 16,3 %) : une ligne qui ne monte plus en vol part plus bas aux passes suivantes.

**Décision (17/12/2026, sous la délégation du propriétaire du 17/12/2026 citée en tête)** : contrat de DEC-069 manqué (C3, et C6 dont l'IC chevauche le seuil), donc arrêt sans seconde version ; correction retirée (code, tests et entrée du registre), moteur rendu à `fec89be` ; ticket clos sans correction. La montée pendant le vol des passes vers l'avant (14,4 % des passes) reste à l'écran : elle n'a pas d'effet mesurable sur les défenseurs qui traînent, et la retirer coûte des hors-jeu. La cause des cas « poursuite » (5,9 par match, ligne qui monte pendant la possession adverse plus vite que les défenseurs ne la suivent) est rapportée à la porte 2 (`L54`), qui lit déjà le marquage relevé au `L53a`. Fred non consulté : la règle écrite du contrat tranche (« un seul échec : retour, sans seconde version »), et le retour au propriétaire passe par sa délégation.

## Estimation

Au lancement (16/12/2026) : mesure d'entrée environ 2 h (contrat avec Fred 20 min, sonde 1 h, essai et 40 matchs, lecture 30 min) ; clos sans correction : environ 2 h 40 avec la clôture allégée ; avec correction : environ 5 h 30, à redécouper à la décision. Confiance moyenne. Repère : `09k` 2 h 05 pour un périmètre plus large. Temps machine : série `bench_series` avant/après de 100 matchs.

**Durée réelle (17/12/2026)** : environ 5 h 20 de travail effectif (mesure d'entrée et suivi de machine 2 h 30, contrat 1 h 10, code et tests 30 min, lecture et retrait 40 min, clôture allégée 30 min) contre 5 h 30 estimées avec correction : − 3 %. Temps machine à part : environ 7 h 30, dont 6 h pour la sonde « avant » saturée par la mémoire vive (`L159`).

## Acceptance criteria

- [x] Mesure d'entrée (questions 1 et 2) avant le code ; critères chiffrés posés avant le code
- [x] Une série avant/après, même machine : sonde de 200 matchs appariés (la série de 100 matchs n'a pas été jouée : contrat manqué avant elle)
- [x] Registre des couches mis à jour si un comportement change (entrée ajoutée puis retirée avec la correction : aucun comportement changé)
- [x] Suite complète passée, compte comparé à l'attendu (PC, 17/12/2026, -n 12 : 4 502 passés, 5 ignorés, l'attendu)

## Comments

- 17/12/2026 : correction de DEC-069 codée et mesurée (200 matchs appariés) : C1, C2, C4, C8 tenus ; C3 manqué (poursuite 1 176 → 1 185) ; C6 manqué (hors-jeu − 8,5 %, IC jusqu'à − 16,3 %) ; correction retirée, clos sans correction (délégation du propriétaire du 17/12/2026) ; leçon en section 9 de `docs/agents/revision-feuille-de-route.md`.
- 17/12/2026, clôture allégée : expert APPROVED (facultatifs A1 critères d'arrêt de DEC-069 renvoyés au contrat C1 à C8, appliqué ; A2 case de la suite cochée, appliqué ; A3 leçon précisée, appliqué) ; QC VALIDÉ (remarque : case de la suite, cochée) ; clôture VALIDÉ.
