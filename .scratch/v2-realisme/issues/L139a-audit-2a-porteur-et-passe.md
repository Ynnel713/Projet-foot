# L139a: Audit 2a : décision du porteur et passe, relecture de R6 (diagnostic, moteur inchangé)

**Status:** livré (14/12/2026), validé expert + QC ; phase 0, ordre 7 (`L136`), première moitié du `L139` découpé.

**Origine :** `L139`, découpé au lancement sur décision du propriétaire du 14/12/2026 (« Découper en L139a/L139b ») : le périmètre (environ 5 300 lignes de moteur) porte l'estimation au-delà du seuil de 4 h. Ce ticket couvre le porteur et la passe ; `L139b` couvre les duels, le tir et le gardien.

**Classification :** systémique (méthode) ; mesure seule, aucun fichier de `v2engine/` (clôture allégée). **Critère d'arrêt :** tout correctif moteur est hors de ce ticket : un ticket par correctif, en phase 0 (règle 2 du `L136`).

**What to build :** sur le modèle du `L112` :
1. **Inventaire par comportement** (fichier, fonction, ticket d'origine, attribut lu, constante, ce qu'elle corrigeait à l'époque) : choix de l'action du porteur (passer, tirer, conduire, garder), évaluation des options de passe (risque de coupe, valeur, receveur), exécution de la passe (précision, dosage, vitesse) et conduite ; **R6 relue dans le code** (`possession.py` : tables `_CUT_NEAR_PASSER`, `_CUT_ON_PATH`, `UNFORESEEN_CUT` ; `decision.py` : renoncement après rotation, adversaire senti ; tickets `46` à `48`).
2. **Doublons, contradictions, doubles comptages** (règles R1 à R5 de `docs/CARTE_ATTRIBUTS_V2.md`) ; rustines au sens du `L115`.
3. **Mesure en match** (sonde hors moteur, empreinte inchangée, PC, graines 0 à 99) : poids de chaque couche de R6 dans les décisions du porteur ; critères déclarés avant la série.
4. **Rapport** classé par poids ; propositions au propriétaire (garder, retirer après essai mesuré, réécrire), sans code ; correctifs retenus : tickets de la phase 0.

**Blocked by :** `L137` (livré). **Bloque :** `L141`.

## Estimation

| Poste | Durée |
|---|---|
| Inventaire (porteur, passe, conduite) | 1 h 15 |
| Sonde, critères et lecture de la mesure | 30 min |
| Rapport et propositions | 40 min |
| Clôture allégée | 40 min |
| **Total** | **3 h 05** |

Confiance : moyenne. Hypothèses : R6 lisible sans trace pas à pas ; une seule série. Temps machine à part : une série de 100 matchs (environ 10 à 20 min, PC), suite complète (environ 4 min).

## Acceptance criteria

- [x] Inventaire du porteur et de la passe, avec ticket d'origine, attribut, constante et rôle
- [x] R6 relue dans le code : chaque table, ce qu'elle corrige, ce qu'elle lit, ce qu'elle double éventuellement
- [x] Doubles comptages analysés au regard de `docs/CARTE_ATTRIBUTS_V2.md` (R1 à R5)
- [x] Mesure en match, PC, graines 0 à 99, critères déclarés avant la série (K4 ajouté pendant la série, avant lecture ; non mesuré) ; moteur inchangé (empreinte identique avec et sans sonde, contrôle par script ; sonde hors dépôt, pas de test pytest ; `scripts.mesure_passes_contrees` a le sien)
- [x] Rapport classé et propositions au propriétaire, sans modification de `v2engine/` ; suite complète passée

## Comments
- 14/12/2026, création par découpage du `L139` (décision du propriétaire du 14/12/2026).
- 14/12/2026, passage 1 : expert APPROVED (`L139a-expert-1.md`, empreinte `09b9a6d2`) ; QC VALIDÉ (réserves non bloquantes : volumes tirés de `L133-apres-100.json` non recoupés par le QC, recoupés par l'expert ; empreintes sur 3 matchs) ; clôture journalisée VALIDÉ (base `d24861c`). Facultatifs de l'expert : A1 (tranche 0-0,5 m près du passeur, 61 % contre 50 %, 740 passes, à suivre avec P1), A2 (P2 : garder la projection selon Anticipation et réexaminer `DRIBBLE_MARGIN_S` ; « R1 » à lire comme modèle dupliqué), A3 (P3 : mesurer la stabilité des redécisions), A4 (P8 contredit « règle gardée » du `05l`, à dire au propriétaire), A5 (`L139a-releve.txt` en Windows-1252).
- Durée réelle : environ 2 h 50 pour 3 h 05 estimées (− 8 %). Temps machine à part : sonde 100 matchs (environ 15 min), relevé des passes contrées (environ 15 min), suite complète (6 min 26).

### Mesure : critères déclarés avant la série (14/12/2026)

Base : `main` à `d24861c` (dernier changement de `v2engine/` : `df42ca3`, `L133`). PC, graines 0 à 99. Outils existants, hors moteur, sans tirage : `.scratch/v2-realisme/mesures/L38b-sonde.py` et `L38b-analyse.py controler` (calibration de la chance évaluée, IC à 95 % de Wilson, mêmes drapeaux que la décision) ; `scripts.mesure_passes_contrees` (passes contrées au départ, hypothèses du `45`, table près du passeur). Aucun réglage de volume n'en découle (règle d'or) : il s'agit de savoir si la table de R6 décrit encore le moteur.

| Critère | Référence | Seuil (« la table tient ») |
|---|---|---|
| K1 : calibration de la chance du code, passes au sol, 7 tranches | `L38b-controle.txt` (07/12/2026) : 1 tranche hors IC, écart global − 0,18 point | au plus 1 tranche hors IC et écart global ≤ 1 point en valeur absolue |
| K2 : table près du passeur, contre réel contre coût annoncé, par tranche d'écart | `48-apres-releve.txt` | écart ≤ 2 points par tranche de plus de 1 000 passes |
| K3 : part « chiffrage » des passes contrées (adversaire que la chance réelle ne comptait pas) | 11,3 % (`48`) | ≤ 15 % |
| K4 (ajouté pendant la série, avant toute lecture de ses résultats) : passes en l'air, part non perdue réelle contre chance que lit la décision (chance du code × `LONG_BALL_WON` 0,5), par famille (longs ballons du gardien, relances longues de champ, centres) | `L38b-controle.txt` (sans le facteur 0,5) | écart ≤ 10 points par famille de plus de 300 passes |
| Témoin (lu, pas de seuil) : passes au sol contrées au départ | 4,3 % (`48`) | — |

Lecture : K1 à K3 tenus, R6 (tables) est un modèle du moteur à jour, à garder ; un critère manqué : table périmée, proposition d'une remesure dans un ticket de la phase 0. Une alerte se rejoue sur les graines 100 à 199 avant toute proposition (`docs/agents/portes.md`).

### Inventaire (lecture du code, base `d24861c`)

Ordre d'une décision du porteur (`match._step_ball` → `decision.choose_action`) : options et valeur réelle (`evaluate_options`), valeur perçue sur les adversaires perçus (`perception_memory.perceived_opponents`), erreur de perception, choix ; puis rotation éventuelle et renoncement (`match`, `lane_closed_during_turn`), exécution (`possession.pass_launch`, `dribble_lost`, `duel`).

**1. Qui il voit, ce qu'il croit**

| Couche | Où | Ticket | Attribut | Constante | Rôle, ce qu'elle corrigeait |
|---|---|---|---|---|---|
| Coéquipiers envisagés | `decision.visible_teammates` | v2-cerveau-joueurs/02, L42b | Vision | `_VISION_RANGE_M` 10 à 50 m, `_KEY_PASS_GAIN_M` 15 m, `_KEY_PASS_SPOT`, `_FREE_SPOT` | portée, passe clé repérée ou non (tirage), joueur libre repéré au-delà (L42b : 35 % des options évidentes ignorées hors portée) |
| Hors-jeu vu | `offside.pass_margin_m`, `perceived_defence_line` | v2-collectif/23 | Vision | angle mort 0,85 à 0,3 m ; erreur de ligne 0,05 à 0,25 m | ne sert pas un coéquipier nettement hors-jeu |
| Adversaires perçus | `perception_memory.perceived_opponents` | 08b, 08d, **48** | Anticipation (prolongement), vision (08a) | **`SENSED_RADIUS_M` 2 m** (48) | décide sur les positions perçues ; l'adversaire à 2 m ou moins est senti à sa vraie place (passes contrées par un adversaire collé dans le dos, 48) |
| Erreur de perception | `perception_error`, `choose_action` | 33 | Decisions ; Composure (sous pression) | `_ERROR_POINTS`, `_COMPOSURE_K` | une erreur gaussienne par option, en part de la meilleure valeur ; calée pour suivre la courbe de meilleur choix 95 / 70 / 45 % |
| Espace des conduites perçu | `anticipation_share` | 33 | Anticipation | `_ANTICIPATION_SHARE` | part de l'élan adverse prolongée |
| Goût du risque | `risk_appetite` | v2-attributs-contextes/05 | contexte (Flair 0,8, Technique 0,2) | `RISK_APPETITE_SPAN` 0,15 | options risquées majorées à ses yeux |
| Frappe de loin | `choose_action` | 18m, 05l | — | `LONG_SHOT_MARGIN` = 0 | **règle inerte** : marge ramenée à 0 au 05l, code gardé |

**2. Valeur des options (monnaie commune, `danger.py`, grille xT validée)**

| Couche | Où | Ticket | Attribut | Constante | Rôle, ce qu'elle corrigeait |
|---|---|---|---|---|---|
| Monnaie commune | `option_value`, `shot_value`, `_TRANSITION_WEIGHTS` | 33, 11, 18k | — | poids 1,3 / 0,7 en contre-attaque | garder × danger atteint − perdre × danger adverse |
| Chance de la passe | `possession.pass_success_probability` | 18g, 18h, 18j, **47**, L38a, **L38b** | Passing (exécution), Composure | **`_CUT_NEAR_PASSER`, `_CUT_ON_PATH`, `_CUT_NEAR_RECEIVER`, `CUT_SHADOW` 0,8, `UNFORESEEN_CUT` 0,0085, `_MISS_NOT_LOST`** (R6) | **table mesurée sur le moteur** : chance qu'un adversaire touche le ballon le premier selon son écart à la ligne ; la coupe elle-même se joue physiquement. Remplace le terme de couloir (+ 12 par adversaire), qui sous-comptait la coupe (évaluée 0,96, reçue 0,56). À remesurer si le mouvement change (commentaire du 18g) : dernière mesure L38b, 07/12/2026 |
| Gêne du receveur | `_pass_option` | 13 (A9), 04a | — | `PRESSURE_KEEP_SHARE` 0,5 | jusqu'à la moitié de la chance de garder perdue au contact du receveur ; **jamais mesurée contre le moteur** |
| Zone saturée | `zone_penalty` | L43a | — | `SATURATED_EXTRA_LOSS_PASS` 0,03 (receveur sans adversaire à 5 m), `_CARRY` 0,05 | correction mesurée sur le moteur (+ 3,1 et + 4,7 points de pertes) : la grille ne voit pas la foule |
| Espace devant le receveur | `receiver_space_danger` | L42b | — | `SPACE_SHARE` 0,5 | option évidente ignorée (42 %) parce que la valeur ne voyait que la case du receveur |
| Suite du receveur | `_pass_option` | 13, 15b1 | Teamwork (plan), Vision, Anticipation, Decisions (contexte « lecture du pressing ») | `_FOLLOW_UP_SHARE` 0,4, `PLAN_BONUS` 0,3, `THIRD_MAN_BONUS` 0,5 | meilleure passe suivante ; plan de passe ; troisième homme |
| Relance longue, centre | `_pass_option` | 15a, attributs-restants/01, 15e2b | Passing, Crossing, Kicking | **`LONG_BALL_WON` 0,5**, `LAUNCH_BLOCK_PROBABILITY` 0,9 | retombée estimée gagnée une fois sur deux « jusqu'au duel aérien (15b) » ; le duel aérien existe (`duel_aerien.py`), l'estimation n'a pas été reprise |
| Passe en profondeur, d'anticipation | `through_spot`, `race_arrival_s` | L40a, L40b | Vision, contexte « timing » (Vision, Passing, Decisions), entente | `THROUGH_SPACE_M` 8, `THROUGH_RACE_MARGIN_S` 0,3, `ANTICIPATION_LINE_M` 5 | point dans la course ; limite « près de la ligne » posée sur un volume (75 % puis 58 % d'anticipations) |
| Talonnade, première | `backheel_idea_probability`, `one_touch_idea_probability` | 07e, 31a | Flair (lecture directe) ; contexte (First Touch, Technique) | `_BACKHEEL_IDEA` (calée sur 1 à 4 par match), `_ONE_TOUCH_IDEA_POINTS` (× 1,75, calée sur 9 %) | **calibrations précoces sur des volumes** (au sens du `L115`) |

**3. Conduite et gestes du duel du porteur**

| Couche | Où | Ticket | Attribut | Constante | Rôle |
|---|---|---|---|---|---|
| Garder en conduisant | `keep_ball_probability`, `dribble_lost` | 33, 04a | Dribbling | `_KEEP_BALL`, `FREE_TOUCH_SHARE` 0,1, `DRIBBLE_REFERENCE_S` 1,5 s | même loi à l'évaluation et au tirage ; `FREE_TOUCH_SHARE` : une conduite dans le vide perdait 17 fois sur 100 |
| Vitesse balle au pied, espace | `dribble_speed_factor`, `free_point`, `arrival_s` | 04d, 33 | Dribbling, Pace | `CONTACT_SLOWDOWN` 0,15, `DRIBBLE_MARGIN_S` 0,3, `REACTION_S` 0,3 | `arrival_s` sans montée en vitesse (ponytail), alors que `race_arrival_s` (L40a) l'a |
| Transition du dernier défenseur | `carry_mode` | **L94** | — | — | **exception par poste** : le DC dernier joueur de champ juge ses conduites en conservation |
| Perte du gardien hors surface | `carry_loss_point` | **L94** | — | — | **R5** du `L115` (traitée au `L140`) |
| Contournement, crochet | `take_on_options`, `hook_options` | 04g, 04h, 04r | (duel : `L139b`) | — | valeur du geste ; gardien seulement dans sa surface (L94) |

**4. Rotation, renoncement, exécution**

| Couche | Où | Ticket | Attribut | Constante | Rôle, ce qu'elle corrigeait |
|---|---|---|---|---|---|
| Rotation avant le geste | `rotation_delay_s`, `with_rotation`, `match` | 07e, 07f | Agility | `PASS_FREE_CONE_DEG` 90°, `SHOT_FREE_CONE_DEG` 60° | délai, perte pendant la rotation (loi de la conduite) |
| **Renoncement après la rotation** | `lane_closed_during_turn` ; chance « crue » gardée dans `ball.pending` | 07e (A1), **46** | — | `OPEN_LANE_PROBABILITY` 0,7, **`LANE_CLOSED_DROP` 0,3** | renonce si la chance réelle après rotation est sous 0,7 **et** a perdu 0,3 depuis la chance crue ; la marge a été posée pour ramener 65 abandons par match à 16 (07e) ; le `46` compare depuis la chance perçue (R6) |
| Précision de la passe | `pass_error_sigmas`, `pass_aim` | L38a, L40a, 07e, 31a | Passing / Technique / Kicking / Throwing / Crossing ; Composure | `PASS_DIRECTION_SIGMA_DEG`, `PASS_LENGTH_SIGMA`, facteurs talonnade 1,8, profondeur 1,5 | loi d'écart continue |
| Dosage | `dosage_quality` | v2-socle/04 | Passing, Crossing | — | passe dans la course |
| Contre au départ d'une relance en l'air | `launch_blocked` | 15e2b | — | 2 m, 30°, 0,9 | table mesurée dans le moteur (83 à 92 %) |

### Mesure (14/12/2026, PC, graines 0 à 99, base `d24861c`, moteur inchangé)

Fichiers : `mesures/L139a-sonde.py` (copie du `L38b-sonde.py`, complétée des paramètres de la passe en profondeur du `L40a`, qui faisaient échouer l'original ; elle imprime l'empreinte de chaque match), `L139a-sonde-100.log`, `L139a-controle.txt` (`L38b-analyse.py controler`), `L139a-releve.txt` (`scripts.mesure_passes_contrees 100 --processus 19`). Sonde sans effet : empreintes des matchs 0 à 2 identiques avec et sans elle (`L139a-empreintes.py` contre la sonde : `3ea531f6b11d08b2`, `a2519f64fb4b7662`, `19d6311ddc138b56`). Volumes cités du moteur actuel : série « après » du `L133` (`mesures/L133-apres-100.json`, dernier changement de `v2engine/`), sans série de plus.

| Critère | Mesure | Verdict |
|---|---|---|
| K1 : calibration, passes au sol (121 816) | écart global − 0,13 point ; 1 tranche sur 7 hors IC ([0,70 ; 0,80[ : − 0,8) | **tenu** (état du `L38b` : − 0,18, 1 hors IC) |
| K2 : près du passeur, contre réel / coût annoncé | 0,5-1 m : 21 / 20 % ; 1-1,5 m : 6 / 6 % ; 1,5-2 m : 2 / 2 % ; 2-3 m : 0 / 0 % (0-0,5 m : 61 / 50 %, 740 passes, sous le seuil d'effectif) | **tenu** |
| K3 : part « chiffrage » des passes contrées | 13,5 % (685 sur 5 064) | **tenu** (11,3 % au `48`) |
| K4 : retombée des passes en l'air contre `LONG_BALL_WON` | **non mesuré** : la sonde ne voit pas le premier contact d'un ballon joué de la tête (`match`, branche `_head` sans `attempt_control`) ; un dégagement de la tête adverse y compte « non perdu » | voir P2 |
| Témoin : passes au sol contrées au départ | 4,3 % (50,6 par match), comme au `48` | — |

Lecture des passes contrées (`L139a-releve.txt`) : bruit de décision (option qui n'était pas la meilleure) 58,8 % ; valorisation (risque connu) 13,9 % ; chiffrage 13,5 % ; adversaire mal perçu 13,5 % (définition du `49`, non comparable aux 45,3 % du `48`). Buts encaissés dans les 15 s après une passe contrée : 0,37 par match.

### Rapport : couches classées par poids (lecture de Claude, à trancher par le propriétaire)

Poids : nombre de décisions par match que la couche touche (série du `L133`).

1. **Tables de coupe de R6** (toutes les passes au sol, environ 1 190 par match). Relues dans le code : ce n'est pas une rustine au sens du `L115` (couche du symptôme différente de la cause) : c'est un **modèle statistique de la coupe physique**, qui se joue sur le terrain ; la décision lit ce que le moteur fait. Il tient (K1 à K3). Ce qu'il a corrigé : le terme de couloir, qui sous-comptait la coupe. Faiblesse : il décrit le mouvement du moment et vieillit à chaque changement de déplacement (commentaire du `18g`) ; aucun test ne le revérifie. **Proposition P1 : garder** ; ajouter K1 (calibration de la chance du code, passes au sol) aux métriques de la porte 0 (`L141`) et des portes suivantes, au lieu d'attendre une dérive.
2. **Deux lois pour « quand un adversaire arrive-t-il à ce point »** (toutes les décisions de conduite, environ 1 200 intervalles par match, l'espace devant le receveur, les contournements). `arrival_s` (33) : élan gardé 0,3 s puis vitesse max d'emblée, sans montée en vitesse (« ponytail » dans le code) ; `race_arrival_s` (`L40a`) : même élan, avec la montée en vitesse du moteur (Pace, Acceleration). Même effet calculé deux fois, deux résultats : **contradiction** (R1 : un effet, un calcul). Effet : l'espace libre du porteur est jugé avec des défenseurs plus rapides au départ qu'ils ne le sont. **Proposition P2 : réécrire** `arrival_s` sur `race_arrival_s` (une seule loi), après mesure avant/après (conduites choisies, pertes de conduite, espace atteint) ; classé local (cause dans une seule fonction).
3. **Renoncement après la rotation** (45,2 passes abandonnées par match, 8,1 % des passes jugées après la rotation ; 17,3 avant le `46`, environ 80 entre le `46` et le `48`). `LANE_CLOSED_DROP` (0,3) est une **marge sans attribut ni repère, posée pour ramener un volume** (65 abandons par match à 16, `07e`) : rustine au sens du `L115`. Le joueur qui se retourne et découvre sa ligne fermée ne compare pas deux chances : il voit et redécide. **Proposition P3 : diagnostic, puis réécrire** : après la rotation, il redécide sur ce qu'il voit alors (même `choose_action`, sans seuil), à mesurer (passes contrées, abandons, pertes au contact) ; avis de Fred d'abord.
4. **Gêne du receveur** `PRESSURE_KEEP_SHARE` (0,5 ; ticket 13, A9) (toutes les passes vers un receveur à 5 m ou moins d'un adversaire ; part non relevée ici) : la chance de garder le ballon après la réception perd jusqu'à la moitié ; **jamais comparée au moteur**, alors que la coupe juste avant la réception (`_CUT_NEAR_RECEIVER`) l'est. Pas de double comptage établi (coupe avant la réception, perte après), mais la frontière est mince : un adversaire à 1 m dans le dos du receveur compte dans les deux. **Proposition P4 : mesurer** (mesure seule) la perte dans les 2 s qui suivent la réception selon la gêne, contre 0,5 × gêne.
5. **`LONG_BALL_WON` = 0,5** (relances longues et centres, environ 16 par match, zones décisives) : estimation posée « jusqu'au duel aérien (15b) » ; le duel aérien existe (`duel_aerien.py`, 16,6 duels par match), l'estimation n'a pas été reprise : **prémisse périmée**, constante sans attribut. Indices non concluants : centres « réussis » (ballon tenu ensuite par l'équipe du centreur) 16,4 %, quand la décision lit environ 49 % (chance du code 0,976 × 0,5) ; mais une tête cadrée captée par le gardien compte comme un échec, et la sonde ne voit pas la tête. **Proposition P5 : diagnostic** (mesure seule) : sonde qui suit la retombée, tête comprise (premier contact, équipe, duel aérien), par famille ; puis décision (garder, ou remplacer 0,5 par la chance du duel aérien que le moteur sait déjà calculer).
6. **Exception du dernier défenseur** `carry_mode` (`L94`) : le défenseur central, dernier joueur de champ dans sa moitié, juge ses conduites en conservation. Exception par poste, même lot que R5 (`carry_loss_point`). **Proposition P6 : rattacher au `L140`** (R5), même diagnostic (sur quel effet porte-t-elle, l'a-t-on mesurée seule).
7. **Calibrations précoces sur des volumes** (au sens du `L115`, comme R3, R4, R7, R8) : `_BACKHEEL_IDEA` (calée sur 1 à 4 talonnades par match ; 6,05 aujourd'hui), `_ONE_TOUCH_IDEA_POINTS` (× 1,75, calé sur 9 % de passes de première), `ANTICIPATION_LINE_M` (part des anticipations). **Proposition P7 : renvoyer à `L80` à `L82`**, sans action avant (règle d'or).
8. **Règle inerte** `LONG_SHOT_MARGIN` = 0 (`18m`, `05l`) : code gardé, sans effet. **Proposition P8 : retirer** (aucun changement de jeu, empreintes identiques attendues) ; poids nul.

Doubles comptages (R1 à R5 de la carte) : aucun établi. Composure lit trois effets distincts, tous sous pression seulement (précision de la passe, erreur de perception, difficulté du contrôle : R3) ; Flair deux (idée de la talonnade, goût du risque, qui n'inclut pas la talonnade) ; Technique, First Touch, Vision, Passing : effets distincts (geste, idée, portée, dosage, timing par contexte). Point mince : P4.

Observations hors phase 0 (pour les lots d'attaque, phase 4) : les passes en profondeur gardées ne montent pas avec Passing (0,56 sous 50, 0,47 de 50 à 70, 0,52 au-delà) ; les passes d'anticipation gardées sont moins nombreuses à entente haute (0,43) qu'à entente basse (0,51). Effet de sélection probable (les bons passeurs tentent plus dur), non démontré : à lire au `L144` ou par le test du `L138`, pas ici.

**Synthèse :** R6 est relue et **à garder** (P1) ; aucune rustine lourde dans la passe elle-même ; une contradiction (P2) et une rustine (P3) dans la décision du porteur ; deux constantes jamais confrontées au moteur (P4, P5) ; propositions P2 à P6 et P8 en tickets de la phase 0 sur décision du propriétaire, P7 renvoyée à la calibration.

## Décisions du propriétaire du 14/12/2026 sur les propositions du `L139a`

Réponses du propriétaire, citées telles quelles ; rappel du propriétaire : « ces 8 points ne sont pas des tickets. Pas de nouvelle ouverture tant que la phase 0 / porte 0 n'est pas tranchée. »

| P | Décision (mots du propriétaire) | Où c'est inscrit |
|---|---|---|
| P1 | « GO — à inscrire comme garde de porte (revérif du risque de passe à chaque porte). Pas un ticket maintenant, une ligne de contrôle. » | `docs/agents/portes.md`, règle commune (garde du risque de passe) ; contrat de la porte 0 (`L141`) |
| P2 | « NO GO direct — incohérence réelle (vitesse instantanée vs accélération progressive), mais diagnostic d'abord (systémique, L115). Ticket mesure seul. » | `L141`, Comments : inscrit, non ouvert (A2 de l'expert à reprendre : projection selon Anticipation, `DRIBBLE_MARGIN_S`) |
| P3 | « GO — abandon de 45 passes/match sur seuil calibré pour un volume : c'est une rustine de volume. Correctif après diagnostic comportemental (redécider sur ce qu'il voit), pas de seuil nouveau sans attribut. » | `L141`, Comments : inscrit, non ouvert (A3 de l'expert : stabilité des redécisions) ; à confronter au critère (1) de la porte 0, « zéro rustine active » |
| P4 | « GO — mesure seule à inscrire (jamais comparée au moteur). Pas de correctif avant chiffre. » | `L141`, Comments : inscrit, non ouvert |
| P5 | « GO — à traiter : l'écart 16 % vs 49 % est un signal fort, probable divergence de définition. Diagnostic définition d'abord, mesure tête comprise. » | `L141`, Comments : inscrit, non ouvert |
| P6 | « GO — rattacher au L140, pas de ticket séparé. » | `L140`, Comments |
| P7 | « GO — renvoi à la calibration L80–L82, conformément à la règle L115. » | `L80`, note du 14/12/2026 |
| P8 | « NO GO sur retrait — ne pas retirer « frappe de loin » sans savoir pourquoi elle est morte. Inscrire en dette « règle sans effet » ; décision à la calibration, pas maintenant. » | `docs/agents/portes.md`, tableau des dettes, ligne 14 ; `L80`, note du 14/12/2026 |
