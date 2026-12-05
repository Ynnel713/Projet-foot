# L06: Défense préventive, appels en arc, validation de l'occupation

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** un défenseur de plus que les attaquants ; appels en arc et temporisés ; validation (mesure).

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L06` ») :

- **`v2-realisme/09g`** (P1, 2 h ; change le jeu, série avant/après à part) : Défense préventive : un défenseur de plus que les attaquants restés haut. Fichier : `.scratch/v2-realisme/issues/09g-defense-preventive-plus-un.md`.
  - What to build : En possession, le nombre de joueurs gardés derrière le ballon est le nombre d'attaquants adverses restés haut plus un (borne validée), choisis parmi les rôles défensifs ; ils tiennent une position qui couvre ces attaquants (côté but). Teamwork garde son rôle (l'indiscipliné monte quand même).
- **`v2-realisme/09i`** (P1, 1 h 45 ; change le jeu, série avant/après à part) : Appels en arc et appels temporisés. Fichier : `.scratch/v2-realisme/issues/09i-appels-en-arc-et-temporises.md`.
  - What to build : Course en deux temps : arc parallèle à la ligne tant que le porteur n'est pas prêt à passer (lu sur son orientation, 07e, et son temps avant la passe), puis plongée au moment où il peut jouer. Off the Ball règle le timing (rayon existant) ; le changement de rythme vient de l'accélération déjà modélisée.
- **`v2-realisme/09h`** (P1, 1 h 15 ; sans effet sur le jeu (mesure, outil ou structure)) : Validation de l'occupation tactique. Fichier : `.scratch/v2-realisme/issues/09h-validation-de-l-occupation.md`.
  - What to build : Rapport sur 50 matchs : occupation des couloirs, demi-espaces, écarts entre lignes, défense préventive, attaquant resté haut ; comparaison à la référence du 09a.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L01`, `L04`, `L05`, `L23` (dépendances des tickets fusionnés, ramenées aux lots) ; `L23` : la validation de l'occupation (`09h`) attend le plafond d'engagement (`28b`), seul lien vers un lot de numéro plus grand.

**Bloque :** `L09`, `L47`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** livré (05/12/2026), validé expert + QC (réserves A1 à A5 acceptées par le propriétaire, critère 1 du `09g` amendé) pour `09g` et `09i` ; `09h` reporté après `L23`, reste à faire dans ce lot

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/09g` | 2 h |
| `v2-realisme/09i` | 1 h 45 |
| `v2-realisme/09h` | 1 h 15 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **4 h 20** |

Confiance : moyenne. Lot au-delà de 4 h (seuil de `CLAUDE.md`) : découpage à examiner au lancement, et obligatoire si le diff de code moteur dépasse 400 lignes. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [x] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code) (`09g` et `09i` ; critère 1 du `09g` amendé par le propriétaire le 05/12/2026 ; `09h` reporté après `L23`)
- [x] Une série avant/après par changement de comportement du moteur, sur la même machine
- [x] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [x] Suite complète passée, compte comparé à l'attendu
- [x] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Lancement (05/12/2026)

Lancé sur demande du propriétaire (« Lance le l06 », 05/12/2026). Branche `claude/v2-realisme-L06`, partie de `main` à jour (`ea895ab`, `L05` livré). Seuils, définitions et recommandations retenus par la consigne permanente du propriétaire du 03/12/2026 (« Considéré que je valide toujours tes recommandations et les avis d'expert »).

**Découpage.** `L23` n'est pas livré : le `09h` (validation de l'occupation, mesure seule, bloqué par le `28b`) est reporté et reste dans ce lot, à faire après `L23`. Ce passage livre le `09g` et le `09i` (deux changements de comportement, une série chacun). Estimation revue : 3 h 25 (`09g` 2 h, `09i` 1 h 45, moins 20 min), sous le seuil de 4 h.

**Constantes du `09g`** (proposées par Claude, retenues par délégation ; repère du ticket : 3,7 joueurs derrière le ballon contre 2,0 attaquants restés haut, source non retrouvée) :
- attaquant adverse resté haut (`defense.high_attackers`) : joueur de champ adverse dans notre moitié et plus près de notre but que le ballon ; la définition du banc « adversaires derrière le ballon » comptait au dernier tiers tout le bloc adverse (6,8 en moyenne) ;
- joueurs gardés derrière le ballon (`defense.rest_defense_count`) : attaquants restés haut + 1, au moins 2 (`REST_DEFENDERS`, valeur d'avant), au plus 4 (`REST_DEFENDERS_MAX`, repère 3,7) ;
- situations : possession installée et dernier tiers (avant : possession installée seule) ; ce sont les plus reculés (porteur exclu) ; leur appel qui les mènerait devant le ballon est ramené à la hauteur du ballon ; Teamwork garde son rôle (`stays_behind`, ticket 07).

**Constantes du `09i`** (proposées par Claude, retenues par délégation ; chiffres réels non trouvés) :
- qui : le coureur d'un appel dans le dos (16) qui règle sa course, tiré une fois par appel sur la courbe Off the Ball du 31d (`attaque_surface.timing_probability`, même notion : arriver lancé au bon moment ; pas de nouvelle courbe, pas de double comptage) ;
- porteur prêt (`off_ball.holder_ready`) : il a le ballon, hors réception et hors demi-tour (07e), son cap à 90 degrés au plus de la direction du point d'appel (`READY_ANGLE_DEG`) ;
- arc : tant que le porteur n'est pas prêt, il vise un point `ARC_BACK_M` = 3 m en retrait de son point d'appel, vers son but (il longe la ligne en jeu), à l'allure d'un appel ; puis il plonge vers le point d'appel au sprint (`DEEP_RUN_INTENSITY`).

**Référence** (100 matchs, graines 0 à 99, PC, moteur de `main` à `ea895ab`, banc du 09g : `.scratch/v2-realisme/mesures/L06-09g-avant-100.json`) : possession installée, 4,54 joueurs derrière le ballon contre 1,47 attaquant resté haut, « un de plus » tenu 88,8 % du temps ; dernier tiers, 7,81 contre 0,64, 100 % ; hors-jeu 4,08 par match ; appels dans le dos 139 par match ; buts 5,36 ; buts en transition (15 s) 1,28 par match.

**Critères d'acceptation chiffrés** (posés avant la mesure ; séries appariées de 100 matchs, mêmes graines, même machine) :
1. `09g` : possession installée, « un de plus que les attaquants restés haut » : en hausse, écart significatif, au moins 92 % ; dernier tiers : au moins 99 %. **Amendé par le propriétaire le 05/12/2026** (« J'amende le critère 1 du 09g et j'accepte les réserves. Je choisis l'Option 1. »), après le refus du contrôle qualité et la vérification V1 de l'expert : possession installée, ballon dans la moitié adverse, « un de plus » au moins 98 % ; dernier tiers, au moins 99 %. Sans exigence de hausse : la règle était déjà tenue avant le `09g`, et les manques de la possession installée viennent de la relance, où il n'y a pas de joueur à retenir.
2. `09g` : garde-fous : buts, tirs par équipe, passes réussies : écart signalé s'il dépasse 10 % ou sort du bruit ; buts en transition encaissés : pas de hausse significative.
3. `09g` : scènes : deux attaquants restés haut gardent un troisième joueur derrière le ballon, un seul n'en garde que deux ; hors des deux situations, rien ne change ; l'indiscipliné monte quand même.
4. `09i` : appels en arc mesurés (par match) et part des plongées rapportée ; hors-jeu par match : pas de hausse significative ; hors-jeu par appel dans le dos rapporté.
5. `09i` : garde-fous comme au critère 2 (série du `09i` contre celle du `09g`).
6. `09i` : scènes : le coureur qui règle sa course longe la ligne en retrait tant que le porteur n'est pas prêt, puis plonge au sprint ; celui qui ne la règle pas court droit comme avant ; porteur prêt (cap, réception, demi-tour).
7. Déterminisme : mêmes empreintes sur deux exécutions ; suite complète verte, compte comparé (4 037 au `L05`).

## Rapport (05/12/2026, PC)

**Ce qui change dans le jeu.**
- `09g` : quand son équipe a le ballon en possession installée ou au dernier tiers, un joueur parmi les plus reculés (porteur exclu) ne monte plus devant le ballon s'il fait partie de la défense préventive. Leur nombre suit les attaquants adverses restés haut : un de plus, entre 2 et 4 (avant : toujours 2, et en possession installée seulement). Le joueur indiscipliné (Teamwork bas) monte quand même, comme avant.
- `09i` : le coureur d'un appel dans le dos qui règle sa course (tirage Off the Ball, un par appel) longe la ligne 3 m en retrait, à l'allure d'un appel, tant que le porteur n'est pas prêt (il reçoit, il se retourne ou il tourne le dos à l'appel). Dès que le porteur peut jouer, il plonge au sprint vers son point d'appel. Celui qui ne règle pas sa course court droit, comme avant.

**Code.** `v2engine/defense.py` (`REST_DEFENDERS_MAX`, `high_attackers`, `rest_defense_count`), `v2engine/cerveau.py` (règle d'équilibre et branche APPEL, 4e terme de la mémoire des appels), `v2engine/off_ball.py` (`ARC_BACK_M`, `READY_ANGLE_DEG`, `holder_ready`, `arc_point`). Banc : `scripts/v2_indicators.py` (défense préventive, appels en arc et plongées), `scripts/measure_v2.py`. Code moteur du lot : 78 lignes ajoutées, 17 retirées (`git diff --stat`), bien sous le plafond de 400.

**Tests.** `tests/test_v2_defense_preventive.py` (10 cas : comptage des restés haut, bornes, scènes à un et deux restés haut, transition, Teamwork bas), `tests/test_v2_appels_en_arc.py` (8 cas : porteur prêt selon son cap, en réception, en demi-tour, sans ballon ; point d'arc ; arc puis plongée ; coureur qui ne règle pas sa course ; compteur du banc). Adaptés : `test_v2engine_cerveau.py` (nombre de défenseurs d'équilibre passé en paramètre), `test_v2engine_combinaisons.py` (4e terme de la mémoire des appels).

**Séries** (100 matchs, graines 0 à 99, PC ; ± : demi-largeur de l'intervalle à 95 % de l'écart apparié). `09g` : `L06-09g-avant-100.json` contre `L06-09g-apres-100.json` (`L06-09g-comparaison.log`). `09i` : `L06-09g-apres-100.json` contre `L06-09i-apres-100.json` (`L06-09i-comparaison.log`). Profils Off the Ball (une équipe à 99, l'autre à 11, 50 matchs) : `L06-09g-profil-otb-50.json` contre `L06-09i-profil-otb-50.json`.

| Mesure | Référence | Après `09g` | Après `09i` | Écart `09g` | Écart `09i` |
|---|---|---|---|---|---|
| Possession installée : « un de plus » tenu | 88,8 % | 88,7 % | 88,5 % | − 0,1 pt ± 0,4 | − 0,2 pt ± 0,5 |
| Possession installée, ballon dans la moitié adverse : « un de plus » tenu | — | — | 98,6 % | — | — |
| Dernier tiers : « un de plus » tenu | 100 % | 100 % | 100 % | 0 | 0 |
| Possession installée : joueurs derrière le ballon / restés haut | 4,54 / 1,47 | 4,54 / 1,46 | 4,53 / 1,47 | — | — |
| Buts par match | 5,36 | 5,39 | 5,16 | + 0,03 ± 0,59 | − 0,23 ± 0,65 |
| Tirs par équipe | 15,0 | 14,9 | 15,3 | − 0,15 ± 0,68 | + 0,41 ± 0,77 |
| Passes réussies | 84,1 % | 84,1 % | 84,0 % | 0,0 pt ± 0,2 | − 0,1 pt ± 0,2 |
| Buts en transition (15 s), par match | 1,28 | 1,23 | 1,24 | − 0,05 ± 0,24 | + 0,01 ± 0,31 |
| Hors-jeu par match | 4,08 | 3,55 | 3,67 | − 0,53 ± 0,46 (significatif) | + 0,12 ± 0,49 |
| Appels dans le dos par match | 139,3 | 140,5 | 129,2 | + 1,3 ± 2,9 | − 11,3 ± 3,2 (significatif) |
| Hors-jeu par appel dans le dos | 2,9 % | 2,5 % | 2,8 % | — | — |
| Grosses occasions par match | 155,6 | 156,1 | 153,2 | + 0,5 ± 4,4 | − 2,9 ± 4,1 |
| Appels en arc par match | — | — | 459 | — | — |
| Appels en arc : plongées | — | — | 14,6 % | — | — |

Profils Off the Ball (`09i`, 50 matchs) : hors-jeu par match 4,04 → 3,56 (− 0,48 ± 0,67, bruit), appels dans le dos par match − 6,4 ± 4,6 (significatif) ; par joueur, le profil haut fait − 1,0 appel dans le dos (significatif), le profil bas + 0,37. Le banc n'enregistre pas les hors-jeu par équipe : le hors-jeu par appel selon le profil n'est pas mesuré.

**Diagnostic du `09g`** (2 matchs de 45 min, possession installée et dernier tiers ; part des instants sans « un de plus », selon la distance du ballon à son propre but) : 0 à 35 m, 40,5 % ; 35 à 52,5 m, 11,5 % ; 52,5 à 70 m, 1,4 % ; au-delà de 70 m, 0 %. Les manques viennent de la relance : le ballon est dans notre moitié, les « attaquants restés haut » sont les adversaires qui pressent, et nos joueurs sont déjà presque tous derrière le ballon (il n'y a pas de joueur à retenir). Là où la défense préventive a un sens, ballon dans la moitié adverse, la règle est tenue 98,6 % du temps. La règle ne change donc presque rien au comptage moyen : son effet visible est la baisse des hors-jeu (moins de défenseurs qui montent dans la ligne).

**Diagnostic du `09i`** (1 match de 30 min) : un arc dure peu (médiane 9 pas, environ 0,9 s) ; il se termine le plus souvent par une passe déjà partie (le porteur n'a plus le ballon) ou par l'abandon de l'appel. L'hypothèse d'un va-et-vient entre arc et plongée a été réfutée. Un repli sur le porteur réel quand le coureur ne le voit plus a été essayé, puis retiré (code identique à celui de la série).

**Critères.**

| Critère | Résultat |
|---|---|
| 1. `09g` : « un de plus » en hausse significative, au moins 92 % ; dernier tiers au moins 99 % | **Critère d'origine non atteint ; critère amendé par le propriétaire (05/12/2026) atteint** : ballon dans la moitié adverse 98,63 % (au moins 98 %), dernier tiers 100 % (au moins 99 %). Critère d'origine, sous aucune forme : possession installée 88,7 % (écart dans le bruit) ; dernier tiers 100 % avant comme après. Vérification V1 de l'expert (moteur `ea895ab` mesuré avec le banc actuel, 100 matchs) : ballon dans la moitié adverse, 98,58 % avant le `09g`, 98,63 % après (+ 0,05 pt ± 0,10, bruit) ; la règle était déjà tenue avant le `09g`. Seul effet mesuré : hors-jeu − 0,53 ± 0,46 par match. Cause : le seuil portait sur toute la possession installée, relance comprise (diagnostic ci-dessus) |
| 2. `09g` : garde-fous | Atteint : buts, tirs, passes dans le bruit ; buts en transition − 0,05 (pas de hausse) ; hors-jeu en baisse significative (signalé) |
| 3. `09g` : scènes | Atteint (deux restés haut : personne ne monte, part 0 ; un seul : 0,99 ; transition : 0,98 ; Teamwork 11 : 0,32) |
| 4. `09i` : arcs et plongées mesurés ; hors-jeu pas en hausse significative ; hors-jeu par appel rapporté | Atteint : 459 arcs par match, 14,6 % de plongées ; hors-jeu + 0,12 ± 0,49 (bruit) ; par appel dans le dos 2,5 % → 2,8 %. La baisse du hors-jeu par appel à Off the Ball élevé (énoncé du ticket `09i`) n'est **pas démontrée** : le banc ne la mesure pas par profil |
| 5. `09i` : garde-fous | Atteint : buts − 0,23, tirs + 0,41, passes − 0,1 pt, buts en transition + 0,01, tous dans le bruit ; appels dans le dos − 11,3 (significatif, signalé : le coureur qui attend en arc ne relance pas d'appel) |
| 6. `09i` : scènes | Atteint (test `test_v2_appels_en_arc.py`) |
| 7. Déterminisme et suite | Atteint : deux exécutions de 2 matchs, seule « secondes par match » diffère ; suite complète **4 055 passés, 5 ignorés** (tests NLG), 5 min 10, PC : 4 037 au `L05` plus 18 nouveaux tests |

**Non exécuté.** Contrôle à l'écran (arc visible le long de la ligne, défenseurs d'équilibre qui restent derrière le ballon) ; hors-jeu par équipe selon le profil Off the Ball (banc à compléter) ; `09h` (validation de l'occupation) reporté après `L23`.

**Durée.** Estimation revue au lancement : 3 h 25 (205 min). Réel estimé après coup (non chronométré) : environ 4 h 50 (290 min ; analyse 40, développement 80, tests 50, intégration et diagnostics 80, vérifications 40), soit + 41 %. Causes : définition du banc « attaquants restés haut » réécrite après la référence (elle comptait tout le bloc adverse au dernier tiers) ; scènes du `09g` faussées par la ligne du hors-jeu (défense adverse à ajouter) ; diagnostic du critère 1 manqué ; diagnostic des arcs et essai de repli retiré ; série supplémentaire par profil Off the Ball. Temps machine hors total : six séries (quatre de 100 matchs, environ 19 min chacune, dont une première référence sur le banc d’avant la réécriture, inutilisée ; deux de 50 matchs par profil, environ 10 min), trois diagnostics courts, une suite complète (5 min 10).

## Comments

- **05/12/2026, passage 1.** Expert : `APPROVED_WITH_RESERVATIONS`, après deux vérifications demandées. V1 : la défense préventive était déjà tenue avant le `09g` (98,58 %, ballon dans la moitié adverse). V2 : pas d'aller-retour systématique des coureurs (médiane 1 arc par appel réglé, 9,0 % d'appels avec un aller-retour, demi-tours 1,35 fois ceux d'avant le lot). Réserves : A1, critère 1 du `09g` non atteint et règle sans effet mesurable sur son indicateur ; A2, hors-jeu par appel à Off the Ball élevé non démontré (banc sans hors-jeu par équipe) ; A3, l'arc est un recul de 3 m sur l'axe sans décalage latéral ; A4, allers-retours résiduels sur 9 % des appels réglés (sprint pendant le vol d'une passe destinée à un autre) ; A5, portée du `09g` réduite (les plus reculés, pas les rôles défensifs ni une couverture côté but). Facultatif : A6, mention de la courbe Off the Ball dans `CARTE_ATTRIBUTS_V2.md`. QC : `REFUSÉ` (1 refus), critère 1 non atteint, levée par amendement explicite du critère par le propriétaire ou par un retravail du `09g`. Clôture : en attente de la décision du propriétaire.
- **05/12/2026, passage 2 et clôture.** Le propriétaire amende le critère 1 du `09g` et accepte les réserves A1 à A5 : « J'amende le critère 1 du 09g et j'accepte les réserves. Je choisis l'Option 1. » QC passage 2 : `VALIDÉ` (critère amendé atteint : 98,63 % ballon dans la moitié adverse, 100 % au dernier tiers). Décision de clôture : `VALIDÉ` (expert `APPROVED_WITH_RESERVATIONS`, réserves acceptées ; QC `VALIDÉ`). Suites : A2, A3 et A4 reportées dans `L06b` (`.scratch/v2-realisme/issues/L06b-appels-en-arc-suites-de-l-expert.md`) ; A5 à reprendre avec le `31e` si le `09g` reste inerte après le `09h` ; A6 (facultatif) non traité.
