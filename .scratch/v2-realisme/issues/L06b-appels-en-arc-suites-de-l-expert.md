# L06b: Appels en arc, suites de la revue du L06

**Origine :** réserves A2, A3 et A4 de l'expert sur le lot `v2-realisme/L06` (05/12/2026), acceptées par le propriétaire et reportées ici (rapport de clôture et Comments du ticket `L06`).

**Status:** livré (05/12/2026), validé expert + QC (réserve A1 du passage 2, contrôle à l'écran non fait, acceptée par le propriétaire)

## What to build

- **A4, allers-retours résiduels** (change le jeu, série avant/après) : pendant le vol d'une passe qui n'est pas pour lui (`ball.receiver` différent du coureur), le coureur d'un appel en arc garde son point d'arc au lieu de sprinter vers son point d'appel (`v2engine/cerveau.py`, branche APPEL). Mesure : part des appels réglés avec au moins un aller-retour (9,0 % au `L06`, script de la vérification V2 de l'expert) proche de 0, sans hausse du hors-jeu.
- **A3, arc latéral** (change le jeu, même série que A4 ou à part) : le point d'attente est décalé le long de la ligne, vers le côté opposé au porteur, au lieu d'un simple recul de 3 m (`off_ball.arc_point`). Constante de décalage à proposer avant le code ; validation à l'écran.
- **A2, hors-jeu par profil** (mesure seule) : le banc enregistre les hors-jeu par équipe ; avec `--profil "Off the Ball"`, rapporter le hors-jeu par appel dans le dos selon le profil (attendu par le ticket d'origine `09i` : en baisse à Off the Ball élevé).

## Estimation

2 h 30 (analyse 20 min, développement 50, tests 30, intégration 25, vérifications 25). Confiance : moyenne. Temps machine hors total : une à deux séries de 100 matchs (environ 19 min), une série par profil de 50 matchs (environ 10 min).

## Acceptance criteria

- [x] Critères chiffrés posés au lancement, avant le code
- [x] Une série avant/après par changement de comportement du moteur, sur la même machine
- [x] Suite complète passée, compte comparé à l'attendu (4 055 passés au `L06`, PC)
- [x] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

**Blocked by :** aucun (`L06` livré pour `09g` et `09i`).

## Lancement (05/12/2026)

Lancé sur demande du propriétaire (« Lance le l06b », 05/12/2026). Branche `claude/v2-realisme-L06b`, partie de `main` à jour (`ae8b724`, `L06` livré). Constantes et seuils retenus par la consigne permanente du propriétaire du 03/12/2026.

**Constantes** (proposées par Claude, retenues par délégation ; chiffres réels non trouvés) : `off_ball.ARC_SIDE_M` = 4 m (décalage du point d'attente le long de la ligne, à l'opposé du ballon), `ARC_TOUCH_MARGIN_M` = 1 m (marge à la ligne de touche).

**Critères d'acceptation chiffrés** (posés avant le code ; séries appariées, PC) :
1. A4 : script de la vérification V2 de l'expert (20 matchs, graines 0 à 19) : appels réglés avec au moins un aller-retour à 2 % au plus (9,0 % au `L06`) ; demi-tours par appel réglé à 1,1 fois au plus ceux des appels non réglés (1,20 au `L06`).
2. A4 et A3 : garde-fous, une série de 100 matchs chacun : hors-jeu par match sans hausse significative ; buts, tirs, passes réussies : écart signalé s'il dépasse 10 % ou sort du bruit.
3. A3 : scènes : point d'attente 3 m en retrait et 4 m de côté, à l'opposé du ballon, borné au terrain ; plongée vers le point d'appel ; part des plongées rapportée.
4. A2 : séries par profil Off the Ball (50 matchs, une équipe à 99, l'autre à 11) : hors-jeu pour 100 appels dans le dos rapporté par profil ; attendu : profil haut sous le profil bas.
5. Déterminisme sur deux exécutions ; suite complète verte (4 055 passés au `L06`, plus les nouveaux tests).

**Changement de périmètre en cours de route** (annoncé au propriétaire, estimation inchangée) : le premier essai d'A4 (garder le point d'arc pendant une passe vers un autre) ne ramenait les allers-retours qu'à 5,7 % et montait les demi-tours à 1,41 fois ceux des appels non réglés (un coureur qui a plongé revenait en arc quand la passe partait ailleurs). A4 a été complété par le second correctif proposé par l'expert : une fois plongé, il ne revient plus en arc pour cet appel. A3 a été complété par « il ne recule pas » : le coureur déjà plus avancé que son point d'attente garde sa hauteur et longe la ligne.

## Rapport (05/12/2026, PC)

**Ce qui change dans le jeu.**
- A4 : pendant qu'une passe file vers un autre coéquipier, le coureur d'un appel en arc reste à son point d'attente au lieu de sprinter vers son point d'appel ; une fois qu'il a plongé (porteur prêt), il ne revient plus en arc pour cet appel : il court droit, comme un coureur qui ne règle pas sa course.
- A3 : le point d'attente est décalé de 4 m le long de la ligne, à l'opposé du ballon, du côté fixé au lancement de l'appel (passage 2, réserve A1 de l'expert : le côté ne bascule plus quand le ballon passe dans l'axe du coureur) ; le coureur déjà plus avancé que ce point ne recule pas : il longe la ligne en gardant sa hauteur, puis plonge en diagonale vers son point d'appel.
- A2 (banc seul) : hors-jeu par équipe selon le profil, et hors-jeu pour 100 appels dans le dos.

**Code.** `v2engine/cerveau.py` (branche APPEL : passe vers un autre, plongée sans retour, 5e terme de la mémoire des appels : côté de l'attente fixé au lancement), `v2engine/off_ball.py` (`ARC_SIDE_M`, `ARC_TOUCH_MARGIN_M`, `arc_side`, `arc_point`). Banc : `scripts/v2_indicators.py` (`offsides_by_level`, deux indicateurs par profil). Tests : `tests/test_v2_appels_en_arc.py` (point d'attente paramétré sur 5 cas, côté opposé au ballon, côté fixé quand le ballon oscille autour de l'axe du coureur, passe vers un autre et passe pour lui, plongée sans retour) ; adaptés : `tests/test_v2engine_combinaisons.py` (5 termes), `tests/test_mesure_centres.py` (deux relevés portés de 16 à 20 min de jeu : match 0 sans relevé 1 s après l'entrée à 16 min depuis l'arc de côté, 1 à 18 min, 4 à 20 min ; assertions inchangées).

**Séries** (100 matchs, graines 0 à 99, PC ; ± : demi-largeur de l'intervalle à 95 % de l'écart apparié ; fichiers `.scratch/v2-realisme/mesures/L06b-*`). A4 : `L06-09i-apres-100.json` (moteur du `L06`) contre `L06b-a4-apres-100.json` (`L06b-a4-comparaison.log` ; premier essai sans hystérésis : `L06b-a4-essai1-comparaison.log`). A3 : contre `L06b-a3-apres-100.json` (`L06b-a3-comparaison.log`). Côté fixé : contre `L06b-a1-apres-100.json` (`L06b-a1-comparaison.log`). Lot : `L06b-lot-comparaison.log` (`L06` contre l'état final).

| Mesure | `L06` | Après A4 | Après A3 | Côté fixé (final) | Écart du lot |
|---|---|---|---|---|---|
| Buts par match | 5,16 | 5,54 | 5,02 | 5,07 | − 0,09 ± 0,59 |
| Tirs par équipe | 15,3 | 15,3 | 14,5 | 15,0 | − 0,24 ± 0,71 |
| Passes réussies | 84,0 % | 84,1 % | 84,0 % | 84,1 % | + 0,1 pt ± 0,2 |
| Buts en transition (15 s), par match | 1,24 | 1,47 | 1,36 | 1,24 | 0 ± 0,30 |
| Hors-jeu par match | 3,67 | 3,70 | 3,72 | 3,75 | + 0,08 ± 0,50 |
| Appels en arc par match | 459 | 331 | 332 | 329 | − 130 ± 12 (significatif) |
| Appels en arc : plongées | 14,6 % | 18,9 % | 19,7 % | 19,9 % | + 5,3 pts ± 0,5 (significatif) |

Écarts par étape : A4, buts + 0,38 ± 0,61, tirs − 0,03 ± 0,75, hors-jeu + 0,03 ± 0,56 ; A3, buts − 0,52 ± 0,57, tirs − 0,72 ± 0,68 (significatif), hors-jeu + 0,02 ± 0,51 ; côté fixé, buts + 0,05 ± 0,58, tirs + 0,51 ± 0,69, hors-jeu + 0,03 ± 0,53. La baisse des tirs relevée après A3 (réserve A3 de l'expert, passage 1) ne tient plus sur l'état final (− 0,24 ± 0,71, bruit) : le côté qui basculait faisait courir l'attaquant en travers.

Allers-retours et demi-tours (20 matchs, graines 0 à 19, PC). Passage 1 : script de la vérification V2 de l'expert du `L06` (`l06_v2_allers_retours.py`), un relevé par tuple d'appel. Passage 2 (réserve A2 de l'expert) : script corrigé `l06b_allers_retours.py`, un appel suivi de son lancement à sa fin (joueur, passeur, premier instant ; renouvellements compris), type au tirage initial, et total des demi-tours sur tous les appels dans le dos ; le `L06` remesuré avec ce script (worktree à `ae8b724`).

| Mesure (script corrigé) | `L06` | État final |
|---|---|---|
| Appels réglés avec au moins un aller-retour | 28,9 % | 0,55 % |
| Demi-tours par appel : réglé / non réglé | 0,690 / 0,689 (1,00) | 0,562 / 0,677 (0,83) |
| Tous les appels dans le dos : demi-tours par appel (total) | 0,690 (7 716) | 0,605 (6 829), − 12 % |
| Arcs par appel réglé : médiane / 90e centile | 1 / 2 | 1 / 1 |

Le premier script sous-estimait les allers-retours du `L06` (9,0 %) : il coupait un appel à chaque renouvellement de sa cible. Relevés du passage 1, pour mémoire : 9,0 % → 5,7 % (A4 sans hystérésis) → 0,01 % (A4) → 0,02 % (A3) ; demi-tours réglé / non réglé 1,20 → 1,41 → 1,38 → 1,13.

Profils Off the Ball (50 matchs, une équipe à 99, l'autre à 11 ; `L06b-profil-otb-avant-50.json` sur le moteur du `L06`, `L06b-profil-otb-apres-50.json` après A4 et A3) : hors-jeu pour 100 appels dans le dos, profil haut 2,42 contre profil bas 4,53 (écart − 2,11 ± 1,03, significatif) ; après, 2,41 contre 4,52 (− 2,11 ± 1,21) ; hors-jeu par équipe, profil haut 1,50 puis 1,50, profil bas 2,06 puis 1,94. Le côté fixé (passage 2) ne touche pas au réglage sur la ligne : série par profil non refaite.

**Critères.**

| Critère | Résultat |
|---|---|
| 1. Allers-retours au plus 2 % ; demi-tours au plus 1,1 fois ceux des appels non réglés | Atteint sur la mesure corrigée : 0,55 % ; 0,83 (1,00 au `L06`) ; total des demi-tours − 12 %. Sur le script du passage 1 (biaisé, réserve A2 de l'expert) : 0,02 % et 1,13 |
| 2. Garde-fous | Atteint sur l'état final : buts − 0,09, tirs − 0,24, passes + 0,1 pt, hors-jeu + 0,08, tous dans le bruit ; l'étape A3 seule avait baissé les tirs (− 0,72, significatif, signalé), effacé par le côté fixé |
| 3. Scènes A3 | Atteint (5 cas paramétrés, côté opposé au ballon, côté fixé quand le ballon oscille) ; plongées 19,9 % |
| 4. Hors-jeu par profil | Atteint : profil haut sous le profil bas (− 2,11 ± 1,21 pour 100 appels dans le dos), avant comme après ; la réserve A2 du `L06` est levée |
| 5. Déterminisme et suite | atteint : deux exécutions de 2 matchs, seule « secondes par match » diffère ; suite atteint : **4 063 passés, 5 ignorés** (tests NLG), 3 min 30, PC (4 055 au `L06` plus 8 cas nouveaux) |

**Non exécuté.** Contrôle à l'écran (attente de côté le long de la ligne, plongée en diagonale) : à faire par le propriétaire.

**Durée.** Estimation : 2 h 30 (150 min). Réel estimé après coup (non chronométré) : environ 3 h 25 (205 min ; analyse 20, développement 65, tests 40, intégration et diagnostics 50, vérifications 30), soit + 37 %. Causes : premier essai d'A4 insuffisant (hystérésis et « pas de recul » ajoutés) ; passage 1 de l'expert : côté fixé au lancement et script de mesure corrigé (30 min). Temps machine hors total : quatre séries de 100 matchs (environ 19 min ; la première, premier essai d'A4, remplacée), deux séries de 50 matchs par profil (environ 10 min), six relevés de 20 matchs (environ 7 min), trois suites complètes (environ 3 min 20), deux contrôles de déterminisme.

## Comments
- **05/12/2026, passage 1.** Expert : `APPROVED_WITH_RESERVATIONS`. A1 : côté d'attente qui bascule quand le ballon passe dans l'axe du coureur ; A2 : critère des demi-tours manqué de peu (1,13) sur une mesure biaisée (appels reclassés après la plongée) ; A3 : tirs − 4,9 % ; A4 : contrôle à l'écran non fait ; A5 (facultatif) : tests de relevé allongés. A1 et A2 corrigés sans solliciter le propriétaire (côté fixé au lancement, nouvelle série ; script de mesure corrigé, `L06` remesuré) ; A3 effacée par la correction de A1 (tirs − 0,24 ± 0,71 sur l'état final) ; A4 reste à accepter.
- **05/12/2026, passage 2 et clôture.** Expert : `APPROVED_WITH_RESERVATIONS`, une réserve : A1, contrôle à l'écran non fait ; facultatif : A2, tests de relevé des centres encore allongés (une scène fixe serait plus stable) ; A3, classer l'appel avant `think` dans le script de mesure. QC : `VALIDÉ` (réserve de forme : critère 1 tenu sur le script corrigé, déclaré). Le propriétaire accepte la réserve A1 : « J'accepte ». Décision de clôture : `VALIDÉ`.
