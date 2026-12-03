# 45: Diagnostic des passes au sol contrées au départ

**Chantier :** `v2-realisme` (demande du propriétaire du 03/12/2026 : « lance le diagnostic des passes au sol contrées » ; suite notée au `v2-collectif/15e2b` et au `44`). **Priorité :** P1. **Catégorie :** mesure.

**Constat (03/12/2026, PC) :**
- Mesure exploratoire du `15e2b` (20 matchs, hors dépôt, avant le `15e2b`) : 6,5 % des passes au sol sont touchées par un adversaire dans les 0,3 s qui suivent la frappe, environ 83 par match, surtout par un adversaire à 1 ou 2 m devant le passeur.
- `44` (100 matchs, PC) : la passe au sol interceptée est la première perte près de son but (48 % des pertes, 0,74 but encaissé par match) ; 217 passes à 10-20 % de chance réelle jouées sous pression alors qu'une passe sûre existait (réserve A1 : perception, bruit de décision et valorisation non séparés).
- La décision compte déjà l'adversaire proche : `possession._cut_chance`, table `_CUT_NEAR_PASSER` (avancée de 3 m au plus : 0,82 à moins de 0,5 m de la trajectoire, 0,21 à moins de 1 m, 0,02 au-delà), ajustée au `18j` sur 27 220 passes. Un adversaire dans l'axe à 1 ou 2 m devrait donc faire chuter la chance annoncée. Le relevé doit dire pourquoi ces passes sont quand même jouées.

**Hypothèses à départager :**
1. **Perception** : l'adversaire n'est pas vu par le passeur (`unseen`), la chance perçue est haute, la chance réelle basse.
2. **Mouvement entre décision et frappe** : l'adversaire entre dans l'axe après la décision (délai de décision, adversaire qui presse en courant) ; à la décision il était à côté.
3. **Bruit de décision** : l'option est choisie malgré une valeur plus basse (`best`, `gap` du journal).
4. **Valorisation** : la chance est bien basse mais la valeur reste au-dessus des autres options (aucune passe sûre, perte jugée peu coûteuse).
5. **Table ou physique** : la chance annoncée sous-estime le contact réel près du passeur (adversaire à 1 à 3 m, gap 1 à 2 m : 0,02 annoncé).

**What to build :** relevé en lecture seule (`scripts/mesure_passes_contrees.py`, branchements sans tirage comme `mesure_pertes` et `mesure_relances_gardien`), 100 matchs de Ligue 1, graines d'audit, PC. Pour chaque passe au sol jouée en jeu (hors coup de pied arrêté, hors passe en l'air et centre) :
1. **Contrée au départ ou non** ; ensuite gardée ou perdue ; but encaissé dans les 15 s.
2. **À la décision** : chance réelle (vraies positions) et chance perçue (adversaires vus), adversaire le plus menaçant (distance au passeur, écart à la trajectoire, vu ou non), pression, zone, poste du passeur, nombre de passes sûres disponibles, rang et écart de valeur de l'option choisie.
3. **À la frappe** : même adversaire, distance et écart à la trajectoire, temps écoulé depuis la décision.
4. **Calibration** : chance réelle annoncée contre part réellement contrée, par tranches.
5. **Part de chaque hypothèse** dans les passes contrées et dans les buts qui suivent ; repère réel (passes contrées par match) sourcé ou « non trouvé ».
6. **Conclusion chiffrée** et ticket de correction proposé au propriétaire, sans réglage ici.

**Attributs :** aucun (mesure).

**Blocked by :** rien (`15e2b` livré, fusionné dans `main`). **Bloque :** le ticket de correction qui en sortira. **À articuler avec :** `44` (priorité n° 2, prudence du porteur près de son but), `15e2b` (réserve A1 : axe lu à la décision, pas à la frappe).

**Status:** livré (03/12/2026), validé expert + QC (réserves A1 et A2 acceptées par le propriétaire)

## Seuils de mesure (validés par le propriétaire le 03/12/2026 : « Je valide »)

| Mesure | Seuil proposé |
|---|---|
| Contrée au départ | touchée par un adversaire dans les 0,3 s après la frappe (comme la mesure exploratoire du `15e2b`) ; donné aussi à 0,5 s |
| Adversaire menaçant | celui dont la chance de coupe (`_cut_chance`) est la plus haute à la décision ; à défaut, le plus proche devant le passeur |
| Devant le passeur | à 30° ou moins de l'axe de la passe (comme `LAUNCH_BLOCK_CONE_DEG`) ; distances par tranches 0-1, 1-2, 2-3, 3-5 m |
| Vu ou non | liste `unseen` de la décision (comme le `33`) |
| Entré dans l'axe après la décision | écart à la trajectoire au-dessus de 1 m à la décision, au-dessous de 0,5 m à la frappe |
| Passe sûre | 85 % ou plus, 25 m au plus (comme le `44`) |
| Pression | adversaires à 5 m ou moins (`PRESSURE_RADIUS_M`) |
| Calibration | tranches de 10 % de chance, au moins 30 passes par tranche |
| But après la perte | 15 s (comme le `44`) |
| Échantillon | 100 matchs de Ligue 1, graines d'audit, PC |

## Estimation

| Poste | Durée |
|---|---|
| Analyse (décision de passe, délai décision-frappe, perception, contact au départ) | 30 min |
| Développement du relevé | 45 min |
| Tests (classements ; mêmes empreintes avec et sans relevé) | 20 min |
| Intégration et vérifications (repère réel, rapport, ticket de correction proposé) | 35 min |
| **Total (travail effectif)** | **2 h 10** |

Confiance : moyenne. Hypothèses : branchement sur `match.choose_action`, `match._record_decision` et l'exécution de la passe, sans tirage ; le reste lu dans la trace, comme au `44`. Temps machine, non compté : relevé de 100 matchs (environ 15 min à 19 processus, repère du `44`), deux suites complètes (environ 2 min 30 chacune), PC. Légèrement au-dessus du seuil indicatif de 2 h : découpage possible en `45a` (relevé et part contrée) et `45b` (causes), déconseillé, les deux se lisent dans le même relevé.

## Réalisé (03/12/2026, PC)

- Relevé `scripts/mesure_passes_contrees.py` (lecture seule ; branché sur `match.choose_action`, `match._record_decision` et `match._execute`, appels sans tirage : `pass_success_probability`, `vision.unseen`) ; tests `tests/test_mesure_passes_contrees.py` (4 : géométrie, classes, priorité des hypothèses, mêmes empreintes avec et sans relevé sur 8 min de jeu).
- « Coût » d'un adversaire : chance de réussite de la passe sans lui moins chance avec tous, aux vraies positions (« réel ») ou à celles que perçoit le passeur (« perçu »). Deux définitions précisées après l'essai sur 4 matchs, non chiffrées dans les seuils validés : **chiffrage** = coût réel de l'adversaire qui contre sous 0,05 à la décision (le moteur ne le comptait presque pas) ; **perception** = adversaire hors du champ de vision (`unseen`), absent de la mémoire, ou perçu à moins de la moitié de son coût réel. Un premier seuil de 0,2 rangeait à tort dans « chiffrage » des adversaires bien comptés (0,5 à 1 m de la trajectoire : 19 % annoncé, 23 % réel).
- Série : `.venv\Scripts\python.exe -m scripts.mesure_passes_contrees 100 --processus 19 --json .scratch/v2-realisme/mesures/45-passes-contrees.json` ; sortie `.scratch/v2-realisme/mesures/45-passes-contrees.txt` (le JSON, détail des passes contrées, reste local) ; 12,4 min pour 15 prévues.

## Résultats (100 matchs de Ligue 1, graines d'audit, PC)

**Volume.** 1 248 passes au sol relevées par match (jouées en jeu après une décision). **7,4 % sont contrées au départ (92 par match)**, 8,8 % à 0,5 s. Elles font **37 % des passes au sol perdues** (20 % des passes au sol sont perdues). Une passe contrée est toujours perdue au journal (0 sur 9 227 gardée). **0,57 but encaissé par match dans les 15 s** suit une passe contrée (10 % des 5,57 buts par match), dont 0,40 près de son but ; 0,98 suit une passe au sol perdue sans contre.

| Contexte | Part contrée |
|---|---|
| Près de son but (35 m) / milieu / près du but adverse | 3,6 % / 6,5 % / 13,1 % |
| Pression 0 / 1 / 2 ou plus | 0,3 % / 5,4 % / 10,1 % |
| Après une rotation / sans rotation | 10,4 % / 4,8 % |
| De première / après contrôle | 2,9 % / 8,1 % |
| Option la meilleure / pas la meilleure | 2,1 % / 11,6 % |
| Passe sûre disponible / aucune | 5,8 % / 20,1 % |
| Adversaire le plus proche devant (30°) à la frappe : 0-1 / 1-2 / 2-3 / 3-5 m / aucun à 8 m | 93 % / 73 % / 49 % / 21 % / 2,2 % |

**Qui contre.** À la frappe, à 1-2 m du passeur dans 46 % des cas, 0-1 m 23 %, 2-3 m 20 % ; devant (30°) dans 70 %. À 1 m ou moins de la trajectoire dans 75 % des cas, déjà à la décision : il n'entre pas dans l'axe après coup (0,2 %). Délai décision-frappe moyen 0,11 s (0,08 pour toutes les passes).

**Pourquoi la passe part quand même.** La chance réelle des passes contrées à la décision est 0,51 en moyenne ; la chance perçue par le passeur, **0,81**. **73 % des adversaires qui contrent sont hors du champ de vision du passeur à la décision** ; son coût perçu moyen est 0,09 pour un coût réel de 0,36.

| Hypothèse (par priorité) | Passes contrées | Buts encaissés dans les 15 s, par match |
|---|---|---|
| 1. Entré dans l'axe après la décision | 0,2 % | 0,00 |
| 2. Non compté par la chance réelle (chiffrage) | 20,8 % | 0,17 |
| 3. Non vu (perception) | 60,2 % | 0,31 |
| 4. Option qui n'était pas la meilleure (bruit de décision) | 14,8 % | 0,07 |
| 5. Risque connu, option la mieux valorisée (valorisation) | 4,0 % | 0,02 |

Sans priorité (cumulables) : non vu 73 %, pas la meilleure 87 % (souvent la conséquence de l'adversaire non vu), chiffrage 21 %.

**La perception passe par la rotation.** 6 011 des 9 227 passes contrées (65 %) partent après une rotation du porteur ; dans 5 601 d'entre elles (93 %), l'adversaire qui contre n'était pas vu à la décision. 4 659 des 5 556 cas « perception » sont des passes après rotation. Le porteur décide dos ou de côté à l'adversaire, se tourne vers sa passe (0,1 s environ), se retrouve face à lui, et frappe quand même. Cause dans le code : après la rotation, `decision.lane_closed_during_turn` ne renonce que si la chance a chuté depuis la décision, et la chance « à la décision » est calculée aux vraies positions (`match`, `ball.pending`). L'adversaire déjà là ne fait pas chuter la chance : la passe part. Ce qu'il voit en se retournant n'est jamais comparé à ce qu'il croyait.

**Chiffrage près du passeur.** Calibration du coût annoncé contre le contact réel, adversaires à 3 m au plus le long de la passe (table `_CUT_NEAR_PASSER`) :

| Écart à la trajectoire | Contre réel | Coût annoncé | n |
|---|---|---|---|
| 0-0,5 m | 79 % | 67 % | 4 361 |
| 0,5-1 m | 23 % | 19 % | 15 951 |
| **1-1,5 m** | **6 %** | **2 %** | 16 235 |
| 1,5-2 m | 2 % | 2 % | 9 827 |
| 2-3 m | 0 % | 2 % | 12 392 |

La tranche 1-1,5 m est sous-estimée d'un facteur 3 (environ 6,5 contres de plus par match que prévu) ; les cas « chiffrage » sont surtout là (1 325 sur 1 919 entre 1 et 1,5 m de la trajectoire, 1 875 à 3 m ou moins devant). Cohérent avec la scène du `15e2b` (contact de 0,8 à 1,5 m dans l'axe).

**Calibration de la chance réelle à la décision** (contrées, gardées) : 0,1-0,2 : 72 %, 24 % (n = 4 636, 46 passes par match) ; 0,5-0,6 : 13 %, 54 % ; 0,7-0,8 : 14 %, 69 % ; 0,9-1,0 : 2 %, 91 %. La chance réelle suit l'issue ; le moteur la connaît, le passeur non.

**Repère réel.** Passes contrées par match : **non trouvé**. FBref publie les passes contrées par équipe (« Blocks : Pass »), mais la page refuse la lecture automatique (403) ; Opta ne donne ni définition publique ni moyenne. Repère indirect : aucun.

## Conclusion et ticket de correction proposé au propriétaire (aucun réglage ici)

Les passes au sol contrées ne viennent ni d'un défenseur qui surgit, ni d'une physique du contre fausse : **elles viennent surtout d'un passeur qui ne voit pas l'adversaire placé devant sa passe** (60 % des passes contrées, 0,31 but par match), presque toujours parce qu'il décide avant de se retourner et ne révise pas sa décision une fois tourné.

1. **Ticket proposé : renoncer à la passe après la rotation quand l'adversaire devient visible** (`decision.lane_closed_during_turn`). Comparer la chance réelle après la rotation à la chance que le porteur croyait à la décision (perçue), et non plus à la chance réelle à la décision. Cible : les 4 659 passes contrées sur 100 matchs (47 par match) rangées « perception » après rotation. Risque à mesurer : davantage de redécisions et de pertes en conduite pendant la redécision.
2. **Ticket proposé, plus petit : recalibrer la table `_CUT_NEAR_PASSER`** sur la tranche 1-1,5 m (6 % mesuré, 2 % annoncé), constante produit à proposer avec la série. 21 % des passes contrées, 0,17 but par match.
3. Bruit de décision (15 %) et valorisation (4 %) : pas de ticket ; ils pèsent peu une fois la perception écartée.

Limites : une passe contrée compte comme perdue (le journal n'enregistre pas un contre que l'équipe du passeur récupère ensuite, 0 sur 9 227) ; « vu » se lit à la décision, avant la rotation ; le chiffrage est jugé à la décision par adversaire, la calibration le confirme par tranche ; 100 matchs de Ligue 1 seulement.

**Durée :** estimée 2 h 10 ; réelle environ 2 h de travail effectif (− 8 %). Temps machine : essai 4 matchs 1,6 min, série 12,4 min pour 15 prévues, suite complète 1 min 49.

## Acceptance criteria

- [x] Seuils de mesure validés par le propriétaire avant le code (deux définitions précisées après l'essai : voir « Réalisé »)
- [x] Moteur inchangé (mêmes empreintes avec et sans relevé, test sur 8 min de jeu)
- [x] Relevé de 100 matchs (PC) : 7,4 % des passes au sol contrées au départ (92 par match), par zone, poste, pression, place de l'adversaire ; 0,57 but encaissé par match dans les 15 s
- [x] Part de chacune des cinq hypothèses dans les passes contrées et dans les buts qui suivent
- [x] Calibration de la chance annoncée contre la part contrée
- [x] Repère réel sourcé ou « non trouvé » : non trouvé
- [x] Rapport : tickets de correction proposés au propriétaire, avec la raison
- [x] Suite complète : 3 913 passés, 5 ignorés (NLG), 0 échec, 1 min 49 en parallèle (PC, 03/12/2026) = 3 909 du `15e2b` + 4 tests du relevé ; V1 inchangée (aucun fichier V1 touché)

## Comments

- 03/12/2026, passage 1 : expert APPROVED_WITH_RESERVATIONS (rapport réémis sur le seul code, `scripts/mesure_passes_contrees.py` et `tests/test_mesure_passes_contrees.py`, après une première revue au périmètre élargi aux fichiers de suivi, même verdict) ; QC VALIDÉ ; clôture VALIDÉ. Réserves A1 et A2 acceptées par le propriétaire : « J'accepte A1 et A2 ».
  - A1 (réserve) : l'« adversaire menaçant » du seuil validé (chance de coupe la plus haute à la décision) n'est pas désigné ; le relevé analyse l'adversaire qui contre et le plus proche devant (30°) ; aucun profil de menace pour les passes non contrées. Sans effet sur les conclusions, qui portent sur les passes contrées.
  - A2 (réserve) : « perception » range tout adversaire hors du champ de vision, même en mémoire à une position juste ; la part de 60 % peut être surestimée (coût perçu moyen 0,09 pour 0,36 réel). Le ticket de correction sépare d'abord « hors du champ » et « mal perçu ».
  - A3 (facultatif) : la calibration près du passeur compare au coût marginal, pas à `_cut_chance` (d'où 67 % contre 0,82 à 0-0,5 m) ; la recalibration de `_CUT_NEAR_PASSER` comparera à `_cut_chance` directement.
  - A4 (facultatif) : renoncer en comparant à la chance perçue donne une chute moyenne de 0,30, juste au seuil `LANE_CLOSED_DROP` (0,3) ; marge à chiffrer dans le ticket de correction.
  - QC, réserves non bloquantes : 6 011 / 5 601 / 4 659 et 0,40 but près de son but lus dans le JSON local non versionné ; `docs/PLAN_V2.md` et fins de ligne non relus.
