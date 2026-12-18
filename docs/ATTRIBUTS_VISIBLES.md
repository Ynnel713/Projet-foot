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

## Suite

Pas de correctif dans ATT-01 (juste-à-temps, DEC-108 : des dettes, aucun ticket créé).

- `rouge` : Vision → dette D-26.
- `jaune` : Dribbling, Flair, Finishing, Work Rate, Off the Ball, Reflexes, One on Ones, Handling → dette D-27.
- `non mesuré` : les 18 attributs du tableau 1 sans métrique → dette D-25 (métriques par attribut à écrire sur la trace).
- `visible` (les 7 du tableau 2) : plage réelle 60 → 85 non testée → dette D-28 ; lot porteur `ATT-01b` (réserve du propriétaire du 18/12/2026, DEC-116), avant le premier VIS-xx : même protocole (DEC-115), équipe entière à 85 contre équipe entière à 60, sur les 7 visibles seulement (70 matchs) ; un attribut sous 15 % à 60 – 85 signale un écart entre deux joueurs réels trop faible pour se voir à l'œil. Les jaunes et les non mesurés ne sont pas refaits (D-25, D-27). Ticket créé au lancement du lot (DEC-108).
