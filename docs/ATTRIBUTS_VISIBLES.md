# Attributs visibles à l'œil (ATT-01)

Créé le 17/12/2026 (DEC-094), lot `methode/ATT-01` (3 h), section « Outillage et méthode ». **Statut : audit exécuté le 17/12/2026 (PC, 160 matchs), 16 attributs mesurés sur 34, protocole adapté par DEC-115.**

**Pourquoi :** « branché » veut dire qu'un attribut change un nombre (onglet « Fait » du tableau, section 3 ; `docs/CARTE_ATTRIBUTS_V2.md`) ; « visible » veut dire qu'il change ce qu'on voit sur un match. La cible du propriétaire est le réalisme perçu.

**Effectif à auditer :** les attributs branchés de la section 3 de l'onglet « Fait ». Écart signalé au propriétaire : la décision parle de 44 attributs branchés sur 52 ; l'onglet « Fait » en compte 34 sur 52 au 17/12/2026 (physique 7, mental 10, technique 9, gardien 7, autres 1). Le lot part de la liste de l'onglet et de la carte des attributs.

## Protocole

- Pour chaque attribut branché : même joueur, même poste, même équipe, tout le reste inchangé ; l'attribut à **20**, puis à **80** (la décision dit « test ± 20 pts » et « à 20 et à 80 » : le lot applique 20 et 80).
- **5 matchs, graines 301 à 305**, pour chaque valeur (appariés par graine), PC, machine seule.
- Mesure : la métrique du comportement branché (exemples : Pace → vitesse de pointe atteinte ; Passing → écart à la cible de passe ; Positioning → écart à la place de bloc). La métrique de chaque attribut est tirée de la carte des attributs avant la série.
- Candidat `visible` si l'écart relatif dépasse **15 %** ; sinon candidat `jaune` ou `rouge` selon que la métrique bouge dans le bon sens ou non.
- Le contrôle « attribut 99 contre 11 » (`L138`) reste le test de cohérence ; ATT-01 mesure l'ampleur, pas le sens.

Volume de machine estimé : 34 attributs × 10 matchs = 340 matchs (environ 40 min à 18 processus).

## Protocole appliqué (DEC-115, 17/12/2026)

Le protocole ci-dessus prévoyait un seul joueur forcé et la métrique propre à chaque comportement. L'outil existant (`scripts/measure_v2.py`, `_force_attribute`, `profile_tally`) force toute une équipe et compte des actions par équipe. Décision du propriétaire (« Équipe entière, comme Fred », avis de Fred niveau 3) : **toute l'équipe à 80 contre toute l'équipe à 20**, chaque affiche (graines 301 à 305) jouée deux fois rôles inversés, soit 10 matchs appariés par attribut ; métriques par action déclarées avant la série (ticket `methode/ATT-01`) ; écart relatif = moyenne des écarts haut − bas / moyenne de (haut + bas) / 2 ; `visible` si |écart| ≥ 15 % et IC 95 % (Student, 9 degrés de liberté) qui exclut 0 dans le sens attendu ; `rouge` si l'IC exclut 0 dans le sens contraire ; `jaune` sinon ; `non mesuré` si métrique absente ou forçage inopérant. Les volumes (passes, tirs, buts) sont des témoins, jamais un critère.

Série : PC, 18 processus, 23 min ; pilote `.scratch/methode/mesures/att01_serie.py`, résultats `att01-serie.jsonl`, calcul `att01_analyse.py`, tableau `att01-analyse.txt` (même dossier). Critère d'arrêt : non atteint (témoins Passing et Tackling significatifs dans le bon sens, Flair non : 2 sur 3 ; aucun forçage inopérant ; série complète au premier lancement).

**Limite de lecture :** « visible » au sens d'ATT-01 veut dire **« visible à l'extrême »** (20 contre 80), pas « visible entre deux joueurs ordinaires » : sur un effectif réel, les notes vivent entre 60 et 90, et rien ici ne dit que Passing à 70 contre 80 se voit (plage réelle non testée : dette D-28, lot `ATT-01b`). Ensuite, l'unité forcée est l'équipe entière, pas un joueur ; un écart mesuré ici est celui d'une équipe à 80 contre une équipe à 20, plus large que l'écart d'un joueur parmi vingt-deux. Un `jaune` dit que l'effet n'est pas établi à 10 matchs, pas qu'il est absent.

## Tableau 1 — audit

| Attribut | Branché sur quoi (comportement, mécanisme) | Test 20 / 80 (métrique, écart) | Visible à l'œil ? | Preuve |
|---|---|---|---|---|
| Passing | précision et dosage de la passe | part de passes perdues 0,174 → 0,143 ; −19,6 %, IC [−0,056 ; −0,006] | visible | `att01-analyse.txt` |
| First Touch | réussite du contrôle | contrôles ratés par passe réussie de l'équipe 0,947 → 0,038 ; −185 %, IC [−0,96 ; −0,86] | visible | idem |
| Dribbling | conservation en conduite et au duel | pertes en conduite 5,0 → 5,4 ; +7,7 %, IC [−1,7 ; +2,5] | jaune | idem |
| Flair | tentative de gestes au duel (contournement, crochet) | gestes du duel 11,5 → 13,8 ; +18,2 %, IC [−3,8 ; +8,4] | jaune | idem |
| Tackling | réussite du tacle | tacles gagnés 0,5 → 5,0 ; +164 %, IC [+2,3 ; +6,7] | visible | idem |
| Aggression | engagement au duel, fautes | fautes 0,8 → 22,8 ; +186 %, IC [+17,5 ; +26,5] | visible | idem |
| Decisions | qualité du choix (bruit de lecture des options) | écart au meilleur choix 0,444 → 0,148 ; −100 %, IC [−0,32 ; −0,28] | visible | idem |
| Vision | options perçues, scans, lecture | écart au meilleur choix 0,126 → 0,197 ; +43,8 %, IC [+0,035 ; +0,107] | **rouge** (voir note) | idem |
| Anticipation | délai de réaction, lecture de passe | interceptions 69,6 → 81,9 ; +16,2 %, IC [+6,3 ; +18,3] | visible | idem |
| Finishing | précision du tir | buts / xG 0,79 → 0,74 ; −7,1 %, IC [−0,57 ; +0,46] | jaune | idem |
| Long Shots | décision et qualité de la frappe de loin | part des tirs hors surface 0,075 → 0,384 ; +135 %, IC [+0,08 ; +0,54] | visible | idem |
| Work Rate | allure des courses, pressing | temps de pressing 876 → 1 009 s ; +14,1 %, IC [+30 ; +236] | jaune (sens établi, sous 15 %) | idem |
| Off the Ball | appels, démarquage | appels par joueur 29,3 → 30,9 ; +5,3 %, IC [−8,7 ; +11,9] | jaune | idem |
| Reflexes | arrêts réflexes | buts encaissés / xG concédé 1,03 → 0,95 ; −8,5 %, IC [−0,63 ; +0,47] | jaune (événements rares) | idem |
| One on Ones | duels face au tireur | buts encaissés / xG concédé 1,30 → 1,34 ; +3,4 %, IC [−0,84 ; +0,93] | jaune (événements rares) | idem |
| Handling | prise de balle, relâchés | buts encaissés / xG concédé 1,05 → 1,24 ; +17,1 %, IC [−0,76 ; +1,15] | jaune (événements rares) | idem |
| Pace | vitesse de pointe | — | non mesuré (métrique absente) | D-25 |
| Acceleration | montée en vitesse | — | non mesuré (métrique absente) | D-25 |
| Agility | rotation du corps | — | non mesuré (métrique absente) | D-25 |
| Balance | tenue après contact | — | non mesuré (métrique absente) | D-25 |
| Strength | résistance du porteur au tacle | — | non mesuré (métrique absente) | D-25 |
| Jumping Reach | hauteur atteinte | — | non mesuré (métrique absente) | D-25 |
| Stamina | réserve et fatigue | — | non mesuré (métrique absente) | D-25 |
| Teamwork | retard de ligne, discipline collective | — | non mesuré (métrique absente) | D-25 |
| Positioning | erreur de placement | — | non mesuré (métrique absente) | D-25 |
| Marking | distance de marquage | — | non mesuré (métrique absente) | D-25 |
| Composure | modulation sous pression | — | non mesuré (métrique absente) | D-25 |
| Technique | exécution des gestes | — | non mesuré (métrique absente) | D-25 |
| Crossing | précision du centre | — | non mesuré (métrique absente) | D-25 |
| Kicking | relance au pied du gardien | — | non mesuré (métrique absente) | D-25 |
| Throwing | relance à la main | — | non mesuré (métrique absente) | D-25 |
| Rushing Out (Tendency) | sorties du gardien | — | non mesuré (métrique absente) | D-25 |
| Eccentricity | prises de risque du gardien | — | non mesuré (métrique absente) | D-25 |
| Taille | portée, duels aériens (`height_m`) | — | non mesuré (forçage inopérant : lue hors de `player_attribute`) | D-25 |

**Note sur Vision (rouge) :** l'écart au meilleur choix est mesuré contre la meilleure option **disponible** (`v2engine/decision.py:1194`). Une hypothèse, non vérifiée : à Vision haute, le porteur voit plus d'options (passes plus longues), la meilleure option factuelle monte, et l'écart grandit sans que le choix soit pire. Le classement reste `rouge` (aucun reclassement après lecture) ; la cause est à établir (D-26).

**Témoins (jamais critères), par équipe et par match, haut / bas :** First Touch, passes 719 / 360, tirs 32,9 / 6,4 ; Decisions, tirs 31,9 / 3,1 ; Vision, tirs 16,7 / 30,4 ; Anticipation, tirs 31,1 / 12,5 ; Passing, Tackling, Work Rate et Reflexes montrent aussi plus de tirs côté haut (de +19 à +73 %), les autres attributs restent dans ± 30 % (détail : `att01-analyse.txt`). Ces écarts de volume ne sont pas lus (règle d'or).

## Tableau 2 — attributs les plus visibles (note du propriétaire au premier VIS-xx)

Un écart de plus de 15 % est nécessaire, pas suffisant. Sept attributs seulement sont `visible` (DEC-115 : le tableau se prend parmi eux) ; classés par écart relatif. Unité : équipe entière.

| Attribut | Écart mesuré | Observable à l'œil sur un match ? (propriétaire) | Créneau |
|---|---|---|---|
| Aggression | fautes 0,8 → 22,8 par équipe (+186 %) | | premier VIS-xx |
| First Touch | contrôles ratés par passe réussie 0,95 → 0,04 (−185 %) | | premier VIS-xx |
| Tackling | tacles gagnés 0,5 → 5,0 (+164 %) | | premier VIS-xx |
| Long Shots | part des tirs hors surface 7 % → 38 % (+135 %) | | premier VIS-xx |
| Decisions | écart au meilleur choix 0,44 → 0,15 (−100 %) | | premier VIS-xx |
| Passing | passes perdues 17,4 % → 14,3 % (−19,6 %) | | premier VIS-xx |
| Anticipation | interceptions 69,6 → 81,9 (+16,2 %) | | premier VIS-xx |

## Tableau 3 — plage réelle 60 → 85 (ATT-01b, 18/12/2026)

Lot `ATT-01b` (DEC-116 ; exécuté avant POOL-01 et CAL-01 par dérogation, DEC-119) : même protocole et mêmes métriques qu'ATT-01, toute l'équipe à 85 contre toute l'équipe à 60, mêmes affiches (indices 602 à 611), 70 matchs, PC, 18 processus, 10,1 min ; pilote `.scratch/methode/mesures/att01b_serie.py`, résultats `att01b-serie.jsonl`, calcul `att01b_analyse.py`, tableau `att01b-analyse.txt`. Critère d'arrêt non atteint (aucun forçage inopérant, série complète). Classement déclaré avant la série, inchangé après lecture.

| Attribut | Métrique | 85 | 60 | Écart [IC 95 %, 9 ddl] | Écart relatif | IC A2 (5 affiches, 4 ddl) | 20 → 80 (ATT-01) | 60 → 85 |
|---|---|---|---|---|---|---|---|---|
| Aggression | fautes par équipe | 22,6 | 8,5 | +14,1 [+8,9 ; +19,3] | +91 % | [+9,0 ; +19,2] | +186 % | **visible** |
| Tackling | tacles gagnés | 5,3 | 2,4 | +2,9 [+0,7 ; +5,1] | +75 % | [+0,6 ; +5,2] | +164 % | **visible** |
| Decisions | écart au meilleur choix | 0,125 | 0,209 | −0,084 [−0,095 ; −0,072] | −50 % | [−0,092 ; −0,076] | −100 % | **visible** |
| First Touch | contrôles ratés par passe réussie | 0,032 | 0,039 | −0,007 [−0,017 ; +0,004] | −19 % | [−0,016 ; +0,002] | −185 % | jaune |
| Anticipation | interceptions | 95,5 | 83,8 | +11,7 [+7,4 ; +16,0] | +13 % | [+6,3 ; +17,1] | +16 % | jaune (sens établi) |
| Passing | part de passes perdues (en fait interceptées, remarque A1) | 13,2 % | 14,6 % | −1,3 pt [−3,8 ; +1,2] | −9,5 % | [−2,5 ; −0,1] | −20 % | jaune |
| Long Shots | part des tirs hors surface | 25 % | 29 % | −3,2 pt [−23,5 ; +17,1] | −12 % | [−14,8 ; +8,4] | +135 % | jaune |

Lecture A3 (Anticipation en interceptions par passe adverse) : +14,6 %, IC A2 [+0,005 ; +0,037], sous 15 % aussi.

**Lecture :** trois attributs restent visibles entre deux équipes ordinaires (Aggression, Tackling, Decisions). Les quatre autres ne sont pas établis visibles à 60 → 85, pour deux raisons différentes (réserve A1 de l'expert, acceptée par le propriétaire le 18/12/2026) :

- **Effet faible mais établi** : Anticipation (+13 %, IC excluant 0) et Passing (−9,5 %, IC à 9 ddl contenant 0, mais IC par affiche A2 [−2,5 ; −0,1] point) : l'effet existe dans le bon sens, sous 15 %.
- **Non concluant faute de puissance** : First Touch (−19 %, IC relatif d'environ [−48 % ; +10 %]) et Long Shots (−12 %, IC relatif d'environ [−87 % ; +63 %]) : 10 matchs ne permettent ni d'établir ni d'exclure un effet de 15 % ; « jaune » veut dire ici « non mesuré avec assez de matchs », pas « effet absent ». Pour First Touch, l'effet sature au-dessus de 60 (0,95 contrôle raté par passe réussie à 20, 0,04 à 60, 0,03 à 85). Pour Long Shots, la courbe n'est pas monotone (7 % de tirs de loin à 20, 29 % à 60, 38 % à 80 dans ATT-01, 25 % à 85) : du bruit, pas un effet logé sous 60.

Au premier VIS-xx, First Touch et Long Shots restent à regarder : ni démontrés invisibles, ni visibles. Ce sont des mesures d'équipe entière ; l'écart entre deux joueurs isolés sera plus faible encore. Sens du résultat, déclaré avant la série : négatif pour quatre attributs → « visible à l'extrême seulement », D-28 gardée ouverte pour eux seuls, lot porteur premier VIS-xx, aucun ticket, aucun correctif.

## Tableau 4 — écart de 10 points, 70 → 80 (ATT-01c, 18/12/2026)

Lot `ATT-01c` (DEC-124) : même protocole et mêmes métriques qu'ATT-01, toute l'équipe à 80 contre toute l'équipe à 70, affiches 306 à 310 (indices 612 à 621, chacune jouée deux fois rôles inversés), 40 matchs, PC, 18 processus, 6,6 min ; série `.scratch/methode/mesures/att01c_serie.py`, résultats `att01c-serie.jsonl`, calcul `att01c_analyse.py`, tableau `att01c-analyse.txt`. Protocole, attributs et classement déclarés dans le ticket avant la série (quatre attributs établis à ATT-01b ; First Touch écarté car au plafond à 70 comme à 80 sans pression, DIST-01 ; Passing et Long Shots écartés faute de puissance possible). Classe `invisible` (réserve A1, acceptée par le propriétaire le 18/12/2026) : IC 95 % de l'écart relatif entièrement dans ] −15 % ; +15 % [.

| Attribut | Métrique | 80 | 70 | Écart [IC 95 %, 9 ddl] | Écart relatif [IC 95 %] | IC A2 (5 affiches, 4 ddl) | Attendu si proportionnel (10/25 de 60 → 85) | 70 → 80 |
|---|---|---|---|---|---|---|---|---|
| Aggression | fautes par équipe | 21,5 | 15,9 | +5,6 [+2,3 ; +8,9] | +30 % [+12 % ; +47 %] | [+1,9 ; +9,3] | +5,6 | **visible** |
| Decisions | écart au meilleur choix | 0,153 | 0,192 | −0,039 [−0,058 ; −0,021] | −23 % [−34 % ; −12 %] | [−0,055 ; −0,024] | −0,034 | **visible** |
| Tackling | tacles gagnés | 6,0 | 4,7 | +1,3 [−1,0 ; +3,6] | +24 % [−19 % ; +68 %] | [−1,2 ; +3,8] | +1,2 | jaune |
| Anticipation | interceptions | 99,1 | 93,1 | +6,0 [−0,5 ; +12,5] | +6,2 % [−0,6 % ; +13,0 %] | [−0,5 ; +12,5] | +4,7 | invisible |

Lecture A3 (Anticipation en interceptions par passe adverse) : +12,6 %, IC A2 [+0,011 ; +0,027], soit un IC relatif d'environ [+7 % ; +18 %] : effet établi, équivalence sous 15 % non établie avec cette lecture (réserve A2 de l'expert, acceptée par le propriétaire le 18/12/2026).

**Lecture :** le critère du ticket est rempli : deux attributs (Aggression, Decisions) restent visibles à 10 points d'écart entre deux équipes entières. Tackling est non concluant faute de puissance (prévu avant la série : demi-IC relatif attendu 58 %), pas absent. Anticipation est `invisible` au seuil de 15 % sur la métrique déclarée (interceptions brutes) ; son effet est établi dans le bon sens, mais la lecture par passe adverse (A3, plus juste puisque l'équipe à 70 fait moins de passes) n'établit pas qu'il reste sous 15 %. Les écarts mesurés sont compatibles avec une croissance proportionnelle à la note entre 60 et 85 (10/25 de l'écart 60 → 85), mais la série (10 matchs, affiches différentes d'ATT-01b) ne distingue pas une loi linéaire d'une courbe en S (réserve A1 de l'expert, acceptée par le propriétaire le 18/12/2026) : seule une série sur des affiches communes à plusieurs niveaux pourrait trancher la forme de la loi. Ce sont des mesures d'équipe entière ; l'écart entre deux joueurs isolés sera plus faible. Sens du résultat, déclaré avant la série : positif → clôture, résultat versé à la lecture de SCURVE-01 par le propriétaire ; aucun ticket, aucun correctif, aucune dette nouvelle.

## Tableau 5 — défense, plage réelle 60 → 85 (ATT-02a, 25/12/2026)

Contrat : DEC-278, fiche `.scratch/methode/issues/ATT-02a-fidelite-defense.md`. Dix joueurs de champ à 85 contre dix à 60 dans le même match, un attribut à la fois, rôles inversés ; 864 matchs, PC ; `scripts/sonde_fidelite.py`, `ATT-02a-lecture.log`. Écart / moyenne des deux équipes, intervalle à 95 % par affiche. Remplace, pour ces sept attributs, les lectures des tableaux 1 et 3 ; la porte 3 rejoue celui-ci. **Lire les écarts** : (85 − 60) / moyenne des deux ; 53,6 contre 36,7 fait + 37,4 % ici, et + 46 % par rapport à 60. Toute l'équipe change de note : entre deux joueurs isolés, l'écart sera plus discret.

| Attribut | Mesure | 85 | 60 | Écart [IC 95 %] | 60 → 85 | Plafonne dès |
|---|---|---|---|---|---|---|
| Tackling | part des duels disputés gagnés | 0,536 | 0,367 | +37,4 % [+32,2 ; +42,6] | **visible** | 98 |
| Marking | distance à l'attaquant marqué, à 25 m ou moins du but (m) | 3,77 | 4,40 | −15,4 % [−17,7 ; −13,2] | **visible** (au ras du seuil) | 98 |
| Positioning | distance à la place demandée (m) ; retard du plus reculé −25,1 % | 4,22 | 4,99 | −16,6 % [−17,6 ; −15,5] | **visible** | 79 |
| Teamwork | départs du bloc vers le ballon, par 30 min de ballon adverse | 0 | 329 | −200 % | **visible** | 79 |
| Aggression (tendance) | fautes, par 30 min de ballon adverse | 34,3 | 13,4 | +87,8 % [+83,0 ; +92,4] | **visible** | 95 |
| Anticipation | passes adverses coupées, pour 100 ; coupes lues +65,5 % | 11,2 | 10,4 | +7,3 % [+4,6 ; +10,1] | établi, peu visible (D-90) | 95 |
| Work Rate | vitesse du presseur à plus de 3 m du porteur (m/s) | 4,71 | 4,27 | +9,8 % [+9,4 ; +10,3] | établi, peu visible (D-92) | 80 |

## Tableau 6 — gardien, plage réelle 60 → 85 (ATT-02b, 25/12/2026)

Contrat : DEC-278 et DEC-279, fiche `.scratch/methode/issues/ATT-02b-fidelite-gardien.md`. Gestes réels de 108 matchs rejoués avec la note à 60 puis à 85, même situation et mêmes tirages, PC ; `scripts/sonde_gardien.py`, `ATT-02b-lecture.log`. Écart / moyenne des deux notes, intervalle à 95 % par match. Remplace, pour ces attributs, la lecture du tableau 1. Le rejeu ne voit pas ce que l'adversaire ferait d'un autre gardien.

| Attribut | Mesure | 85 | 60 | Écart [IC 95 %] | 60 → 85 | Plafonne dès |
|---|---|---|---|---|---|---|
| Reflexes | part des tirs cadrés arrêtés | 0,629 | 0,547 | +13,9 % [+11,5 ; +16,5] | établi sur le même tir, juste sous le seuil ; non retrouvé en match, +3,1 % [−6,4 ; +12,8] (D-95) | 99 |
| One on Ones | part des face-à-face cadrés arrêtés | 0,529 | 0,424 | +22,0 % [+13,0 ; +32,2] | **visible** | 98 |
| Handling | part des arrêts captés | 0,660 | 0,528 | +22,3 % [+22,0 ; +22,7] | **visible** | 99 |
| Kicking | détour du receveur du long ballon (m) ; longs ballons gardés non tranchés | 2,90 | 4,01 | −32,1 % [−34,0 ; −30,2] | établi, non tranché en match (D-96) | 99 |
| Throwing | détour du partenaire (m) | 3,08 | 3,29 | −6,8 % [−8,4 ; −5,1] | établi, peu visible, sur la même relance ; non retrouvé en match, Throwing seul : relances gardées −1,6 % [−4,3 ; +1,1], suspension levée à 0,1 point du seuil (`ATT-02e`, DEC-282, D-97) | 99 |
| Rushing Out (tendance) | part des ballons libres où il gagne la course | 0,102 | 0,072 | +33,6 % [+29,0 ; +38,5] | **visible** | 90 |
| Eccentricity (tendance) | part des tirs non masqués où il part avant le ballon | 0,202 | 0,129 | +44,1 % [+39,2 ; +49,5] | **visible** | 99 |

## Tableau 7 — attaque et contact, plage réelle 60 → 85 (ATT-02c1, 29/12/2026)

Contrat : DEC-278 et DEC-328, fiche `.scratch/methode/issues/ATT-02c1-fidelite-attaque-rejeu.md`. Gestes réels de 108 matchs rejoués avec la note à 60 puis à 85, même situation et mêmes tirages, cloud (GitHub) ; `scripts/sonde_attaque.py`, `ATT-02c1-lecture.log`. Écart / moyenne des deux notes, intervalle à 95 % par match. Remplace, pour ces attributs, les lectures des tableaux 1 et 3. Verdict « à geste égal » : ni les choix, ni la suite de l'action. Attributs de choix, de course et d'endurance : `ATT-02c2`.

| Attribut | Mesure | 85 | 60 | Écart [IC 95 %] | 60 → 85 | Plafonne dès |
|---|---|---|---|---|---|---|
| Finishing | tirs du pied dans la surface qui finissent au but (sans les contres) ; cadrés + 14,3 % | 0,285 | 0,257 | +10,6 % [+5,0 ; +16,3] | établi, peu visible ; non confirmé en match (D-130) | 97 |
| Long Shots | tirs du pied hors de la surface cadrés | 0,367 | 0,303 | +19,3 % [+15,6 ; +23,7] | **visible** | 97 |
| Crossing | écart entre la chute du centre et le point voulu (m) ; à 1 m du receveur + 88 % | 2,16 | 3,37 | −43,6 % [−44,3 ; −42,9] | **visible** | 99 |
| First Touch | contrôles ratés ; sans vote, contrôles orientés + 23,8 % | 0,032 | 0,034 | −8,4 % [−9,2 ; −7,5] | établi, peu visible (`L27`) | 59 |
| Technique | contrôles orientés sur un ballon à 12 m/s ou plus | 0,533 | 0,499 | +6,5 % [+5,5 ; +7,6] | établi, peu visible (D-130) | 96 |
| Heading | portée du dégagement de la tête (m) | 11,7 | 10,9 | +7,2 % [+6,8 ; +7,7] | établi, peu visible (D-130) | 97 |
| Jumping Reach | duels aériens gagnés | 0,617 | 0,511 | +18,7 % [+16,6 ; +20,7] | **visible** | 98 |
| Strength | tacles subis où il perd le ballon ; confirmé en match, − 66 % | 0,155 | 0,315 | −68,3 % [−73,0 ; −64,0] | **visible** | 99 |
| Balance | contacts perdus qui lui coûtent 0,6 m ou plus une seconde après (23,5 de moins par match, plancher 20) | 0,000 | 0,022 | −200 % | **visible**, de peu | 99 |
| Taille (sans vote) | duels aériens gagnés, taille réelle + 5 cm puis − 5 cm | 0,553 | 0,447 | +21,3 % [+18,6 ; +24,0] | lue sans vote ; critère de la porte 4 : question au propriétaire (`L144`) | — |

**Balance se lit avec le nombre de contacts.** Son verdict tient au plancher de 20 cas par match, donc à deux chiffres : 1 091 contacts perdus par match et 2,2 % qui coûtent 0,6 m ou plus à 60. À loi inchangée, environ 15 % de contacts en moins (vers 930) suffiraient à le faire passer sous le plancher : ce ne serait pas une régression de l'attribut. Son contrôle en match va dans le bon sens mais reste peu visible (− 6,1 % [− 7,8 ; − 4,3], sans vote).

## Tableau 8 — choix, courses et endurance, plage réelle 60 → 85, en match (ATT-02c2, 29/12/2026)

Contrat : DEC-278 et DEC-328, fiche `.scratch/methode/issues/ATT-02c2-fidelite-attaque-match.md`. Dix joueurs de champ à 85 contre dix à 60, un attribut par match, rôles inversés ; 1 764 matchs dont 360 d'extension, cloud (GitHub) ; `scripts/sonde_choix.py`, `ATT-02c2-lecture.log`. Remplace, pour ces attributs, les lectures des tableaux 1 à 3.

| Attribut | Mesure | 85 | 60 | Écart [IC 95 %] | 60 → 85 | Porteur |
|---|---|---|---|---|---|---|
| Decisions | écart au meilleur choix, part de sa valeur ; ballon perdu dans les 5 s − 8,4 % | 0,124 | 0,220 | −55,6 % [−58,7 ; −52,4] | **visible** | — |
| Vision | passes reçues qui gagnent 15 m ou plus vers le but | 0,082 | 0,044 | +59,0 % [+55,8 ; +62,3] | **visible**, mais choix moins bons (D-26) | `L157` |
| Stamina | mètres à plus de 25 km/h, dernier quart d'heure rapporté au premier | 0,677 | 0,538 | +22,9 % [+17,1 ; +28,7] | **visible** | — |
| Acceleration | courses au ballon disputées de 3 à 10 m gagnées | 0,536 | 0,464 | +14,2 % [+8,8 ; +19,4] | établi, peu visible (D-131) | « aller au bout de sa course » |
| Flair (tendance) | décisions du porteur jouées risquées ; talonnades + 51 % | 0,074 | 0,066 | +12,3 % [+9,1 ; +15,6] | établi, peu visible (D-131) | `L72` |
| Dribbling | contournements et crochets réussis face à un joueur de champ | 0,773 | 0,701 | +9,8 % [+5,4 ; +14,9] | établi, peu visible (D-131) | `L25` |
| Passing | passes qui n'arrivent pas à un coéquipier | 0,110 | 0,118 | −7,1 % [−10,2 ; −4,0] | établi, peu visible (D-28) | recalage unique du risque de passe |
| Composure | ballon perdu dans les 5 s, conduites pressées ; sans pression, aucun effet établi | 0,191 | 0,200 | −4,5 % [−7,3 ; −1,7] | établi, peu visible (D-131) | `L157` |
| Off the Ball | réceptions en camp adverse sans adversaire à 3 m | 0,647 | 0,652 | −0,8 % [−2,1 ; +0,5] ; extension −0,6 % [−1,8 ; +0,5] | **absence démontrée** (D-131) | `L45` |
| Agility | distance au porteur 1 s après son virage (m) | 1,886 | 1,903 | −0,9 % [−7,1 ; +5,1] ; extension +1,1 % [−5,3 ; +8,0] | **absence démontrée** (D-131) | `L25` |
| Pace | courses au ballon disputées de 10 m ou plus gagnées | 0,524 | 0,476 | +9,5 % [−0,5 ; +19,5] ; extension +7,5 % [−1,5 ; +16,9] | non tranché (D-131) | « aller au bout de sa course » |

**Bilan des vingt attributs d'attaque et de physique (tableaux 7 et 8 ; la Taille, lue sans vote, est à part), point de départ de la porte 4** : huit visibles (Long Shots, Crossing, Jumping Reach, Strength, Balance de peu, Decisions, Vision, Stamina) ; neuf établis, peu visibles (Finishing, First Touch, Technique, Heading, Passing, Dribbling, Flair, Composure, Acceleration) ; deux absences démontrées (Off the Ball, Agility) ; un non tranché (Pace). **Tant que rien ne change, Off the Ball et Agility rendent la porte 4 rouge.**

**Un attribut visible peut nuire** : à 85 en Vision, l'équipe marque 0,81 but de moins par match que celle à 60 [−1,17 ; −0,46] (relecture sans vote, `ATT-02c2-relectures.log`) ; elle prend plus de décisions risquées et s'éloigne un peu plus du meilleur choix (mécanisme à vérifier au `L157a`). **Une absence peut n'être que celle de la mesure** : Agility ne change pas l'écart au défenseur, mais l'équipe à 85 marque + 0,29 but [−0,18 ; +0,75], puis + 1,00 [+0,42 ; +1,60] à l'extension (sans vote, à lire au `L25`).

## Suite

Pas de correctif dans ATT-01 (juste-à-temps, DEC-108 : des dettes, aucun ticket créé).

- `rouge` : Vision → dette D-26.
- `jaune` : Dribbling, Flair, Finishing, Work Rate, Off the Ball, Reflexes, One on Ones, Handling → dette D-27.
- `non mesuré` : les 18 attributs du tableau 1 sans métrique → dette D-25 (métriques par attribut à écrire sur la trace).
- `visible` (les 7 du tableau 2) : plage réelle 60 → 85 non testée → dette D-28 ; lot porteur `ATT-01b` (réserve du propriétaire du 18/12/2026, DEC-116), avant le premier VIS-xx : même protocole (DEC-115), équipe entière à 85 contre équipe entière à 60, sur les 7 visibles seulement (70 matchs) ; un attribut sous 15 % à 60 – 85 signale un écart entre deux joueurs réels trop faible pour se voir à l'œil. Les jaunes et les non mesurés ne sont pas refaits (D-25, D-27). Ticket créé au lancement du lot (DEC-108). **Fait le 18/12/2026 (tableau 3) :** Aggression, Tackling, Decisions visibles à 60 → 85 ; Anticipation et Passing effet faible mais établi (sous 15 %) ; First Touch et Long Shots non concluants faute de puissance (ni démontrés invisibles ni visibles) ; D-28 gardée ouverte pour ces quatre (voir la Lecture du tableau 3).
