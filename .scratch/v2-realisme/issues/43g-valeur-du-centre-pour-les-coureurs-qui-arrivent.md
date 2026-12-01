# 43g: Le centreur voit les coureurs sur le point d'entrer dans la surface

**Report sur la base (01/12/2026).** Ticket créé sur la branche `claude/festive-bohr-1khrhb` sous le numéro `v2-realisme/31g` (renuméroté `43` à la fusion, `fusion-sur-main/01a`), à faire ; texte repris sur la base par `fusion-sur-main/05e`. Gelé jusqu'à la fin du chantier `fusion-sur-main` (`CLAUDE.md`, « Branches et sessions »).

**Chantier :** `v2-realisme` (réserve A1 de l'expert au passage 2 du `43d`, 01/12/2026, acceptée par le propriétaire par délégation). **Priorité :** P1. **Catégorie :** décision.

**Constat vérifié (01/12/2026, `43d`) :** le porteur ne propose un centre qu'à un coéquipier déjà dans la surface (`decision.py`, `in_penalty_area`). Depuis le `43d`, le coureur qui règle sa course (Off the Ball) attend 6 m en retrait de sa zone tant que le centre n'arrive pas : pour le point de penalty (11 m) et le retrait (13 m), ce point d'attente est hors de la surface (17 et 19 m). Il n'est donc pas une cible quand le porteur décide. Série de 50 matchs : centres par équipe 3,89 → 3,34 (− 0,55 [− 1,09 ; − 0,01]) et épisodes d'attaque de la surface − 14 par match (significatifs).

**What to build:** au moment de décider, le centreur compte comme cibles les attaquants de surface désignés qui vont entrer dans la surface (coureur lancé ou en attente de sa zone), au point où ils recevront le centre (leur zone, ramenée à la ligne du hors-jeu s'ils la respectent), et pas seulement les coéquipiers déjà dans la surface. Lecture du centreur par un attribut existant (Vision, « voir la passe » : à confirmer sur la carte des attributs, sans double comptage). À articuler avec le diagnostic de la valeur du centre (`LONG_BALL_WON`) du `43f` : ce ticket traite la présence des cibles, pas leur valeur.

**Constantes à proposer avant le code :** horizon de temps d'arrivée pris en compte, point de réception retenu, attribut de lecture et sa courbe.

**Repli si ce ticket tarde (proposé par l'expert) :** plafonner la profondeur du point d'attente à 16 m (dans la surface) : plus local, mais ne traite que le symptôme.

**Blocked by:** `43d`. **Bloque :** `43f` (à faire avant, ou dedans).

**Status:** livré (01/12/2026), validé expert + QC

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 25 min |
| Développement | 35 min |
| Tests unitaires et comportementaux | 25 min |
| Intégration et vérifications | 25 min |
| **Total (travail effectif)** | **1 h 50** |

Confiance : moyenne. Temps machine, non compté : série de 50 matchs (environ 36 min), relevé de 10 matchs (7 min), suite complète (environ 18 min).

## Acceptance criteria

- [x] Constantes validées avant le code (01/12/2026) ; rayon des attributs conforme à la carte (Vision : « quelles options le joueur voit », courbe existante de la passe clé, pas de courbe nouvelle)
- [x] Scène : centreur dans la zone, coureur en attente hors de la surface vers le point de penalty : il compte comme cible ; coéquipier immobile hors de la surface : non (`tests/test_v2engine_centre_coureurs.py`)
- [x] Série : centres par équipe revenus au moins au niveau du `43c` (3,89) — critère reformulé sur la même machine : 3,57 → 5,39 après correction A1 (+ 1,82 [+ 1,29 ; + 2,36], significatif, PC), au-dessus de 3,89 ; centres réussis et buts sur centre relevés
- [x] Déterminisme à graine fixée ; suite complète au compte attendu (3 866 passés, 5 ignorés, PC) ; durée réelle relevée (clôture)

## Comments

**Constantes (proposées par Claude, validées par le propriétaire le 01/12/2026 : « Je valide » ; chiffres réels non trouvés).**
- Horizon d'arrivée `CROSS_RUNNER_HORIZON_S` = 2,0 s : un coureur compte s'il atteint son point en 2 s à sa vitesse de pointe (Pace, `movement.max_speed_mps`) ; un centre de 25 à 35 m vole environ 1,5 à 2,5 s.
- Point de réception : sa zone (premier poteau, second poteau, point de penalty, retrait ; côté du déclenchement), ramenée à la ligne du hors-jeu s'il la respecte, même règle que la cible de son rôle (`cerveau`) ; aucune valeur nouvelle.
- Visée : le centre part vers ce point (double du coureur à ce point, vitesse nulle), précision et dosage de Crossing inchangés ; aucune valeur nouvelle.
- Lecture de la course : Vision, courbe existante de la passe clé (`key_pass_spot_probability` : 99 → 90 %, 55 → 50 %, 11 → 10 %), un tirage par coureur et par décision (flux DECISION) ; pas de courbe nouvelle, pas de double comptage (Vision : « quelles options le joueur voit »).
- Critère de série reformulé (même machine) : hausse significative des centres par équipe et par match sur 50 matchs PC, par rapport à `510ba73` (3,57 sur le PC au `43f`) ; la référence 3,89 du ticket venait du cloud.
- Estimation revue avant le code (visée du centre ajoutée au périmètre) : analyse 25 min, développement 50 min, tests 30 min, intégration et vérifications 30 min, **2 h 15** ; confiance moyenne ; découpage examiné et écarté avec le propriétaire (compter les coureurs sans corriger la visée donnerait des centres ratés).

**Implémentation (01/12/2026, PC).** Branche `claude/v2-realisme-43g`, partie de `main` (`510ba73`).
- `v2engine/attaque_surface.py` : `reception_spots` (point de réception de chaque attaquant de surface désigné de l'équipe, aucun tirage ; tirage « il respecte la ligne » pas encore fait : ramené).
- `v2engine/decision.py` : `CROSS_RUNNER_HORIZON_S` ; `Action.spot` ; `evaluate_options` et `choose_action` reçoivent `box_runners` ; dans la boucle des centres, un désigné hors de la surface est évalué à son point par son double (`_arriving_spot` : horizon puis tirage de Vision) ; l'option garde le vrai receveur et le point visé. La suite d'une passe exclut le receveur par son nom (son double compris).
- `v2engine/match.py` : le porteur reçoit les points de réception de son équipe (transmis seulement s'il y en a : sans eux, même appel qu'avant) ; un centre avec `spot` vise ce point (`pass_launch` sur le double), et « centre dans la surface » (le receveur garde sa tête) se juge à ce point.
- Tests : `tests/test_v2engine_centre_coureurs.py` (8 cas : constante, coureur en attente cible à son point, coéquipier immobile hors de la surface non, coureur trop loin non, Vision qui ne lit pas non, Vision 11 contre 99, visée au point dans la boucle du match, points de réception ramenés à la ligne). Deux scènes complètes adaptées : `test_v2engine_appels_surface.py` (graine 1 → 2 : le tirage de Vision décale le flux DECISION, à la graine 1 aucun centre ne vole ; graines 2, 4, 5 et 10 essayées : centre) et `test_v2engine_garde_surface.py` (horizon nul dans cette scène : elle mesure la garde pendant tout le déclenchement, qu'un centre plus tôt écourtait ; une seule graine sur 12 gardait 4 s).
- Déterminisme : match 3 du banc, 15 min, joué deux fois : mêmes empreintes (PC).
- Suite complète (PC, en parallèle, 2 min) : 3 863 passés, 5 ignorés (tests NLG) ; 3 855 + 8 cas ajoutés.

**Série de 50 matchs appariés, première version (passage 1, horizon à la vitesse de pointe ; sorties remplacées par celles de la correction A1, relevé gardé dans `43g-centres-apres-v1.txt`).** « Avant » : `scripts.bench_series 50` dans un worktree de `510ba73`, environ 10 min, mêmes valeurs que le banc du `43f` (3,57 centres par équipe, 5,62 buts par match) ; « après » : environ 10 min ; comparaison `.scratch/v2-realisme/mesures/43g-comparaison.txt`, bancs `43g-banc-avant.txt` et `43g-banc-apres.txt`.

| Indicateur (banc) | Écart après − avant [IC 95 %] | Significatif |
|---|---|---|
| Centres par équipe et par match | **+ 1,52** [+ 0,85 ; + 2,19] (3,57 → 5,09) | oui |
| Ballons aériens issus d'un centre, par match | + 2,90 [+ 1,55 ; + 4,24] | oui |
| Centres réussis (part) | − 0,022 [− 0,083 ; + 0,038] | non |
| Buts par match | + 0,14 [− 0,89 ; + 1,17] | non |
| Tirs par équipe | + 0,14 [− 0,93 ; + 1,21] | non |
| Hors-jeu par match | + 0,36 [− 0,40 ; + 1,12] | non |
| Tirs encaissés dans les 15 s après un centre, par match | + 0,02 [− 0,02 ; + 0,06] | non |
| Attaque de la surface : épisodes par match | − 2,9 [− 13,5 ; + 7,8] | non |

244 écarts marqués significatifs sur environ 3 000 indicateurs du banc : au seuil de 5 %, une bonne part relève du hasard ; aucun indicateur de tir, de but ou de hors-jeu n'en fait partie.

**Relevé des centres, première version (50 matchs, PC, 5,8 min ; `43g-centres-apres-v1.txt`, « avant » : `43f-centres-apres.txt`).**

| Indicateur | Avant (`43f`) | Après |
|---|---|---|
| Centres par équipe et par match | 3,57 | **5,09** |
| Entrées sans cible (aucune option de centre) | 72,0 % | **60,8 %** |
| Cible présente, autre option préférée | 15,9 % | 21,1 % |
| Issue de l'entrée : centre | 11,5 % | 15,9 % |
| Centres réussis (relevé) | 26,3 % | 23,8 % |
| Centres suivis d'un tir en 5 s | 12,3 % | 15,3 % |
| Buts sur centre (part des buts) | 6,0 % | 4,9 % (buts du banc : écart non significatif) |
| Coéquipiers dans la surface au départ du centre | 1,91 | 1,23 |
| Zones occupées au départ / à l'arrivée du centre | 0,85 / 0,69 | 0,52 / 0,56 |
| Premier contact réussi : attaquant de la tête / défense / gardien | 19,0 % / 69,5 % / 0 % | 19,3 % / 64,6 % / 0,6 % |
| Geste de la tête de l'attaquant au premier contact : tir / amorti | 27,9 % / 67,6 % | 46,9 % / 49,0 % |

**Lecture.** Le centreur voit désormais les coureurs qui arrivent : les entrées sans cible baissent de 72 à 61 % et les centres passent de 3,57 à 5,09 par équipe et par match (repère réel : environ 12, `43f`). Le centre part plus tôt, quand les coureurs ne sont pas encore dans la surface (1,23 coéquipier au départ contre 1,91) ; à l'arrivée du ballon, les zones occupées baissent un peu (0,69 → 0,56), mais l'attaquant qui gagne la tête la reprend plus souvent en tir (28 → 47 %, il arrive lancé) et les centres suivis d'un tir en 5 s montent (12 → 15 %). La réussite et les buts ne bougent pas de façon significative sur 50 matchs. Point à surveiller : zones occupées à l'arrivée en baisse (le coureur visé atteint-il son point quand le ballon retombe ?), à relire avec le `43f` (premier contact) dans un relevé plus long si besoin.

**Revue de clôture, passage 1 (01/12/2026).** Expert : APPROVED_WITH_RESERVATIONS. A1 [réserve] : l'horizon d'arrivée suppose le coureur déjà à sa vitesse de pointe (portée 17,1 m en 2 s à Pace 55) ; depuis l'arrêt, avec la montée en vitesse du moteur (τ selon Acceleration), il ne couvre qu'environ 8,8 m : un coureur arrêté entre 9 et 17 m de son point est jugé « arrivant » à tort ; cas nominal (coureur lancé, attente à 6 m) correct ; explication plausible, non mesurée, de la baisse des zones occupées à l'arrivée. Suite proposée : temps d'arrivée par le profil de vitesse du moteur et relevé de la distance coureur-point à l'arrivée du centre. A2 [facultatif] : `box_runners` transmis seulement s'il y a des coureurs (compatibilité des scènes de test). A3 [facultatif] : scène de la garde sans la lecture des coureurs, couverte ailleurs. QC (passage 1) : VALIDÉ. Décision du propriétaire sur A1 (01/12/2026) : « Corriger dans le 43g ».

**Correction de la réserve A1 (01/12/2026, PC).**
- `v2engine/movement.py` : `distance_covered_m` (montée en vitesse de `step` intégrée : vmax·T − (vmax − v0)·τ·(1 − e^(−T/τ))) et `reach_in_m` (distance qu'un joueur couvre vers un point en T secondes, depuis sa vitesse dans cette direction, Pace et Acceleration lus comme dans `step`) ; aucune constante nouvelle. Lecture des champs physiques gardée dans `movement` (tests d'architecture `test_v2engine_condition` et `test_v2engine_rayon_attributs`).
- `v2engine/decision.py` : `_arriving_spot` compare la distance au point à `reach_in_m(mate, spot, CROSS_RUNNER_HORIZON_S)` : arrêté, environ 8,8 m en 2 s (Pace et Acceleration 55) ; lancé, 17,1 m.
- `scripts/mesure_centres.py` : à l'arrivée du centre, distance du receveur visé au point visé, coureur qui arrive (visé ailleurs qu'où il était) ou déjà dans la surface, avec quartiles.
- Tests : `test_distance_covered_follows_the_engine_acceleration`, `test_a_still_runner_14_m_away_is_not_a_target_but_a_launched_one_is` (`tests/test_v2engine_centre_coureurs.py`, 10 cas) ; `test_target_distance_to_the_aim_at_the_cross_arrival` (`tests/test_mesure_centres.py`).
- Suite complète (PC, en parallèle) : 3 866 passés, 5 ignorés (3 863 + 3 cas) ; durée 5 min 35 (contre 2 min habituellement, cause non vérifiée, PC chargé probable). Déterminisme : match 3, 15 min, deux exécutions, même empreinte (`0e4090cc0cd99bff…`).

**Série de 50 matchs appariés après correction (PC).** « Avant » rejoué dans un worktree de `510ba73` (mêmes valeurs : 3,57 centres par équipe, 5,62 buts par match) ; comparaison `.scratch/v2-realisme/mesures/43g-comparaison.txt`, bancs `43g-banc-avant.txt` et `43g-banc-apres.txt`.

| Indicateur (banc) | Écart après − avant [IC 95 %] | Significatif |
|---|---|---|
| Centres par équipe et par match | **+ 1,82** [+ 1,29 ; + 2,36] (3,57 → 5,39) | oui |
| Ballons aériens issus d'un centre, par match | + 3,59 [+ 2,51 ; + 4,68] | oui |
| Centres réussis (part) | − 0,011 [− 0,074 ; + 0,053] | non |
| Buts par match | − 0,12 [− 0,83 ; + 0,59] | non |
| Tirs par équipe | + 0,31 [− 0,70 ; + 1,32] | non |
| Hors-jeu par match | + 0,14 [− 0,52 ; + 0,80] | non |
| Tirs et buts encaissés dans les 15 s après un centre, par match | 0 et 0 | non |
| Attaque de la surface : épisodes par match | − 1,0 [− 10,5 ; + 8,5] | non |

232 écarts marqués significatifs sur environ 3 000 indicateurs (hasard au seuil de 5 % pour une bonne part) ; aucun sur les tirs, les buts ou les hors-jeu. L'écart des centres (+ 1,82) ne se distingue pas de celui de la première version (+ 1,52) : intervalles qui se chevauchent.

**Relevé des centres après correction (50 matchs, PC, 8,5 min ; `43g-centres-apres.txt`).**

| Indicateur | Avant (`43f`) | Première version | Après correction |
|---|---|---|---|
| Centres par équipe et par match | 3,57 | 5,09 | **5,39** |
| Entrées sans cible | 72,0 % | 60,8 % | **61,1 %** |
| Centres réussis (relevé) | 26,3 % | 23,8 % | **26,9 %** |
| Centres suivis d'un tir en 5 s | 12,3 % | 15,3 % | 13,4 % |
| Buts sur centre (part des buts) | 6,0 % | 4,9 % | 6,5 % |
| Zones occupées au départ / à l'arrivée | 0,85 / 0,69 | 0,52 / 0,56 | 0,56 / 0,55 |
| Receveur visé à l'arrivée : distance au point visé, quartiles (m) — coureur qui arrive | — | — | 2,2 / **5,3** / 10,5 (n = 299) |
| … déjà dans la surface | — | — | 1,8 / **4,2** / 8,2 (n = 239) |
| Premier contact réussi : attaquant de la tête / défense / gardien | 19,0 / 69,5 / 0 % | 19,3 / 64,6 / 0,6 % | 20,8 / 65,7 / 0,4 % |
| Tête de l'attaquant au premier contact : tir / amorti | 27,9 / 67,6 % | 46,9 / 49,0 % | 35,7 / 56,2 % |

**Lecture après correction.** Le coureur qui arrive est presque aussi près du point visé que le receveur déjà dans la surface (médianes 5,3 et 4,2 m, erreur de visée de Crossing comprise) : la réserve A1 est traitée, les coureurs retenus arrivent. La réussite des centres revient au niveau d'avant (26,9 %). Les zones occupées à l'arrivée restent plus basses qu'avant le ticket (0,55 contre 0,69) : le centre part plus tôt, avant que tous les coureurs aient atteint leur zone ; ce n'est plus le receveur visé qui manque, mais les autres zones. Point à surveiller, sans effet significatif sur les buts à 50 matchs.

**Revue de clôture, passage 2 (01/12/2026).** Expert : APPROVED (réserve A1 du passage 1 corrigée : formule et test des 14 m vérifiés à la main). Facultatif : A1 `reach_in_m` sans fatigue ni plafond de sprint (léger excès de portée en fin de match ; même plafond que `step` applicable sans constante nouvelle si un relevé plus long le justifie) ; A2 `box_runners` transmis seulement s'il y a des coureurs (reporté du passage 1). À surveiller : zones occupées à l'arrivée du centre (0,55 contre 0,69), premier contact après un centre sur une série plus longue. QC (passage 2) : VALIDÉ. Clôture journalisée : VALIDÉ (expert APPROVED, QC VALIDÉ).

**Durée réelle (01/12/2026).** Analyse 30 min, développement 60 min (dont 25 min pour la correction A1), tests 40 min (dont 94 échecs de lambdas, deux scènes et deux tests d'architecture), intégration et vérifications 50 min (deux passages d'expert et de QC, rapport) : **3 h 00** contre 2 h 15 estimées, soit + 33 %. Cause : périmètre étendu en cours de ticket sur décision du propriétaire (correction de la réserve A1 dans le ticket, annoncée environ 30 min plus une série, réelle environ 45 min) ; sans elle, environ 2 h 15. Durée non chronométrée, estimée après coup. Temps machine, hors total : quatre bancs de 50 matchs (environ 10 min chacun), deux relevés des centres (5,8 et 8,5 min), quatre suites complètes (2 à 5,6 min).
