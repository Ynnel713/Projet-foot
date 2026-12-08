# L22: Chasseur de ballon libre et tacle gagné

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** chasseur désigné stable ; possession propre ou ballon dévié après un tacle.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L22` ») :

- **`v2-realisme/11l`** (P1, 1 h 40 ; change le jeu, série avant/après à part) : Chasseur désigné stable sur ballon libre. Fichier : `.scratch/v2-realisme/issues/11l-chasseur-designe-stable.md`.
  - What to build : Désigner le chasseur de champ par le **temps d'arrivée au point du ballon** (pas la distance), avec une **marge de maintien** : le chasseur en place le reste tant qu'un coéquipier n'arrive pas nettement avant lui. Plan accepté par le propriétaire le 15/11/2026 (réserve A1 du 11g, « Accepter, mesurer au 11k »).
- **`v2-realisme/11u`** (P1, 1 h 40 ; change le jeu, série avant/après à part) : Tacle gagné : possession propre ou ballon dévié. Fichier : `.scratch/v2-realisme/issues/11u-tacle-gagne-ballon-devie.md`.
  - What to build : l'issue d'un tacle gagné se partage entre **possession propre** (comme aujourd'hui) et **ballon touché, pas maîtrisé** : il part selon la déviation au contact (05d), à une vitesse et dans une direction qui dépendent de l'angle d'approche (11d) et du type de tacle (debout, glissé du 04j). Le ballon libre se dispute normalement (chasseur du 11l, duel au sol du 11t). Tackling relève la part de possession propre (« récupère proprement » selon la carte), sans changer la chance de gagner le ballon.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L19` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L23`, `L24`, `L26`, `L57`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** livré (08/12/2026), validé expert + QC ; statut précédent : à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/11l` | 1 h 40 |
| `v2-realisme/11u` | 1 h 40 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Lancement (08/12/2026)

**Estimation reprise** : 3 h de travail effectif (analyse 30 min, développement 1 h, tests 45 min, intégration et vérifications 45 min), confiance moyenne ; hypothèses : un seul point de désignation du chasseur (`cerveau.nearest_field_player`) ; seule la branche « tacle gagné » de `match._step_ball` change. Temps machine, hors total : trois séries de 100 matchs (PC, environ 19 min chacune annoncées par le banc), deux suites complètes.

**Périmètre du `11u`** : le tacle (debout et glissé). L'issue commune au duel d'épaule et au ballon disputé (ajout du 29/11/2026, `11w`) suit au `L23`, avec le `11t` : découpage prévu par l'estimation révisée du `11u` (« tacle d'abord »). L'issue « perte » (porteur qui garde le ballon mais perd l'équilibre) existe déjà (tacle subi sans faute, 12c) ; la faute aussi.

**Constantes** (proposées le 08/12/2026, validées par délégation du propriétaire : « Considéré que je valide automatiquement tes recommandations et les avis des experts », 07/12/2026) :
- `cerveau.CHASER_HOLD_MARGIN_S` = 0,3 s (valeur indicative du `11l`, même marge que le maintien du presseur) ;
- part de possession propre d'un tacle gagné = sa chance de réussite (`duel.clean_tackle_share` : Tackling 11, 55, 90 contre Strength 55, de face : 0,10, 0,50, 0,87 ; jamais 1), lue sur le même tirage que la réussite (gagné de loin : propre), sans tirage ajouté ; pas de nouvel effet d'attribut (R1) ;
- glissé : part propre x `SLIDE_CLEAN_FACTOR` = 0,5 ;
- ballon contré : déviation du 05d contre la jambe du tacleur, à la vitesse du tacleur plus `TACKLE_LEG_SPEED_MPS` = 3 m/s vers le ballon (portée minimale `TACKLE_LEG_RADIUS_M` = 0,5 m).
Chiffres réels : non trouvés (part des tacles réussis où l'équipe du tacleur garde le ballon ; part des touches nées d'un duel ; vitesse du pied au tacle).

**Critères chiffrés, posés avant les séries** (référence : série « après » du `L40a`, PC, 100 matchs) :
- `11l` : changements de chasseur en moins de 1 s de 20 % des désignations à 5 % au plus ; délai avant la prise et part reprise par l'équipe qui l'avait rapportés ; buts et tirs dans le bruit (intervalle de l'écart contenant 0, ou écart expliqué).
- `11u` : part des tacles gagnés contrés entre 25 % et 60 % ; part des tacles gagnés suivis d'une possession de l'équipe du tacleur à 3 s rapportée (propres et contrés) ; touches par match en hausse (7,55 au `L40a` ; gain attendu indicatif + 1 à + 4, chiffre réel de la part née d'un duel non trouvé), corners rapportés ; buts et tirs dans le bruit ou écart expliqué.
- Les deux : déterminisme (deux exécutions, mêmes empreintes, PC) ; suite complète comparée à l'attendu ; diff moteur sous 400 lignes.

## Résultats (08/12/2026, PC)

Branche `claude/v2-realisme-L22`. Séries de 100 matchs (PC, graines du banc) : « avant » (`main`, `92255d4`, dans `C:\simulafoot-series\L22-avant`), « 11l seul » (même code que le lot, tacle toujours propre, dans `C:\simulafoot-series\L22-11l`), « 11u » (lot complet). Fichiers : `.scratch/v2-realisme/mesures/L22-*.json`, `.log`, comparaisons `L22-11l-comparaison.log` (avant → 11l) et `L22-11u-comparaison.log` (11l → 11u). Série « avant » identique à la série « après » du `L40a` (même code, mêmes graines).

**`11l`, chasseur désigné stable** (`cerveau.designate_chasers`, une fois par pas ; `nearest_field_player` le lit dans `ball.chasers`) :
- changements de chasseur en moins de 1 s : **0,202 → 0,091** des désignations (écart − 0,109 ± 0,006) ; changements par match − 76 ; jamais deux chasseurs par équipe ;
- ballon libre repris par l'équipe qui l'avait 0,760 → 0,751 (− 0,009 ± 0,005), délai avant la prise 1,38 → 1,40 s (+ 0,017 ± 0,015) : faibles ;
- buts + 0,02 ± 0,67, tirs par équipe + 0,39 ± 0,71 : bruit ; touches + 0,79 ± 0,75 (juste significatif).
- **Cible de 5 % non atteinte** (indicative) : diagnostic sur 3 matchs (désignations relevées à chaque pas) : 98 % des changements rapides de désignation ont lieu pendant une passe en cours (receveur posé), ballon à plus de 8 m/s pour les trois quarts ; le temps d'arrivée vise le point actuel du ballon (texte du ticket), qui bouge vite. Suite proposée : viser le point d'arrêt ou d'interception du ballon, au `L23` (ballon disputé).

**`11u`, tacle gagné propre ou contré** (19 matchs pour les nouveaux relevés ; 100 matchs pour les écarts) :
- part des tacles gagnés contrés **0,44** (critère 25 à 60 % : tenu), dont glissés 7 % ; 8,8 tacles gagnés par match ;
- équipe du tacleur en possession à 3 s : **0,58** des tacles gagnés (propres 0,90, contrés 0,18) ;
- suite du contré : repris en jeu 96 %, sortie en touche 1 %, en sortie de but 1 % ;
- 11l → 11u (100 matchs) : buts + 0,03 ± 0,60, tirs par équipe − 0,35 ± 0,74, corners + 0,13 ± 0,50, tacles + 0,48 ± 1,1 : bruit ; **touches − 0,02 ± 0,67 : critère « touches en hausse » non tenu**. Cause : peu de volume (environ 4 tacles contrés par match) et ballon contré renvoyé surtout vers le porteur (tacle debout de face), qui reste en jeu. Le manque de touches (8,3 contre environ 40 à 45) n'est donc pas dû au tacle seul : interception déviée et dégagement du pied (`L93`), et ballons longs, à suivre.
- Scènes : Tackling 90 contre 40, même tacle : part propre plus élevée à 90, jamais 100 % ; même graine, même gagnant ; déviation selon la course du tacleur.

**Corrections après le premier passage de l'expert (08/12/2026)** :
- **A2** (moteur) : le ballon contré part avec la course du porteur (`conduite.ball_velocity` de sa touche en cours, sinon sa vitesse), et non plus avec `ball.velocity`, nulle pour un ballon tenu ; scène `test_a_side_tackle_on_a_running_holder_keeps_the_ball_going_forward`.
- **A3** (mesure) : possession à 3 s lue sur le porteur relevé à chaque pas (`Collector.holders`), et non plus sur les seuls événements ; scène `test_possession_three_seconds_after_a_deflected_tackle_reads_the_holder`.
- **A5** : vérification de 20 matchs de l'expert archivée (`L22-verif-20.json`, `.log`).

**Série 11u refaite après A2** (100 matchs, PC, `L22-11u-apres-100b`, comparée à la série 11l : `L22-11u-comparaison-b.log` ; lot entier contre « avant » : `L22-lot-comparaison.log`) :
- tacles gagnés contrés **0,460** (critère 25 à 60 % : tenu), dont glissés 6 % ; 9,0 tacles gagnés par match ;
- équipe du tacleur en possession à 3 s : 0,62 des tacles gagnés (propres 0,92, contrés 0,28) ;
- suite du contré : repris 95 %, touche 1,7 %, corner 0,2 %, sortie de but 0,2 % ;
- 11l → 11u : buts − 0,16 ± 0,54 (bruit), touches + 0,24 ± 0,71 (bruit), corners + 0,46 ± 0,48 (bruit), **tirs par équipe − 0,73 ± 0,60 (significatif)** : moins de tirs de contre après une récupération (− 1,39 ± 0,74 par match, buts en transition − 0,45 ± 0,28) ; un tacle contré ne donne plus le ballon au tacleur, donc plus de contre-attaque immédiate : effet attendu du changement ;
- lot entier (avant → 11u) : buts − 0,14 ± 0,67, tirs par équipe − 0,35 ± 0,72 (bruit) ; **touches + 1,03 ± 0,79 (significatif, 7,55 → 8,58)** : le critère « touches en hausse » est tenu pour le lot, mais pas par le 11u seul ;
- déterminisme refait (deux exécutions de 19 matchs, PC : identiques) ; suite complète (PC, en parallèle, 3 min 45) : **4 299 passés, 5 ignorés** (NLG), 0 échec.

**Vérifications** : déterminisme (deux exécutions de 19 matchs, PC : résultats identiques) ; suite complète (PC, en parallèle, 3 min 45) : 4 297 passés, 5 ignorés (tests NLG, venv absent), 0 échec, avant les corrections A2 et A3 (après : 4 299, voir plus haut) ; diff moteur (`v2engine/`) : environ 120 lignes ajoutées, sous 400.

**Tests** : `tests/test_v2engine_une_decision.py` (trois scènes du 11l), `tests/test_v2engine_tacle_contre.py` (nouveau, six scènes du 11u), `tests/test_v2engine_tacle_glisse.py` (adapté : un glissé gagné peut finir contré).

**Durée réelle** : environ 2 h 30 de travail effectif (analyse 25 min, développement 55 min, tests 35 min, intégration et vérifications 35 min), contre 3 h estimées (− 17 %) : un seul point de désignation, déviation du 05d réutilisée telle quelle ; les corrections A2 et A3 de l'expert ont ajouté environ 45 min ; plus environ 1 h 45 de temps machine (quatre séries, deux suites, déterminisme).

## Comments

**08/12/2026, constat du `v2-collectif/L40a`.** Le ballon sort trop peu (100 matchs, PC : 7,5 touches, 4,5 corners par match, contre environ 40 à 45 et 10 en réalité). Le tacle gagné toujours en possession propre, ballon arrêté, en est une cause (`11u`). Mesurer touches et corners avant et après ce lot ; l'interception déviée et le dégagement du pied suivent au `L93`.

**08/12/2026, clôture `/valider-ticket-simulafoot`.**
- Passage 1 de l'expert : `APPROVED_WITH_RESERVATIONS` ; réserves A1 (deux cibles chiffrées non atteintes), A2 (déviation du contré sans la course du porteur : `ball.velocity` nulle pour un ballon tenu), A3 (possession à 3 s biaisée pour les contrés) ; facultatifs A4 (glisseur au sol désignable chasseur), A5 (archivage de la vérification de 20 matchs). A2, A3 et A5 corrigés dans le lot, série 11u refaite.
- Passage 2 de l'expert : `APPROVED_WITH_RESERVATIONS` ; réserve A1 seule ; facultatifs : glisseur au sol désignable chasseur (à reprendre au `L23`), compte de tests périmé dans le ticket (corrigé).
- Contrôle qualité : `VALIDÉ`.
- Réserve A1 acceptée par le propriétaire : « J'accepte A1 » (08/12/2026). Suite : chasseur qui vise le point d'arrêt ou d'interception du ballon et cible de 5 % au `L23` ; touches au `L93`.
- Décision de clôture : `VALIDÉ`.
