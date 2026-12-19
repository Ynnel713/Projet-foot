# L185: Ballon couvert — hauteur de ligne et déclenchement du pressing d'équipe (diagnostic, puis correctif tiré du résultat ; lot porteur de D-36 et du volet temps de D-37)

**Status:** livré (19/12/2026), validé expert + QC ; étape 1 mesurée : H1 négative, H2 positive par la règle, mais issue tenue par la seule liaison « et » de la définition ; décision du propriétaire (DEC-172, « C. Clore L185 en mesure seule (avis de Claude) ») : clos en mesure seule, étape 2 non créée, D-36 et D-37 (volet temps) restent des dettes jugées à la porte 2. Historique : à faire ; phase 2 (défense), après `L184b` (livré le 19/12/2026, DEC-170), **avant la porte 2 (`L54`), qui l'attend** (réserve A1 de l'expert à la clôture du `L183b`, option a du propriétaire : « a. La porte 2 (L54) attend le diagnostic « ballon couvert ». ») ; créé le 19/12/2026 à la reprise (DEC-108 point 1), sur demande du propriétaire ; **étape 1 : diagnostic, mesure seule** (aucun fichier de `v2engine/`), aucun code moteur avant son résultat ; étape 2 : correctif conditionnel, créé seulement selon la règle de l'étape 1.

**Demande du propriétaire (19/12/2026) :** « créer le lot « ballon couvert » (phase 2, avant la porte 2, L54 l'attend) : étape 1 diagnostic mesure seule, aucun code avant le résultat ; il porte D-36 […] et D-37 […]. Hypothèse « ballon couvert » et hypothèse « receveur en difficulté » écrites avant la série, avec critères, puissance et dénominateur pré-enregistrés. Gardes dures : couverture du presseur, PPDA, espace dans le dos, courses dans le dos, face-à-face. La phase 2 décide quand l'équipe presse ; L174 ne règle que la facilité du style. »

**Origine :**
- **D-36** (requalifiée au `L183b`, DEC-167) : « la défense ne monte pas derrière le pressing parce que l'attaquant le plus avancé fixe sa hauteur ». Sonde M1 du `L183b` (100 matchs, PC) : pendant le pressing d'équipe en moitié adverse, sans couvreur attribué, la dernière ligne est collée à son plafond (`attaquant le plus avancé + TRAP_DEPTH_M − gain`, `v2engine/bloc.py:641`) dans 79,6 % [78,9 ; 80,4] des secondes (marge 0,23 m contre 8,55 m de montée requise). Le plafond ne lit pas l'état du porteur : il est le même, que le porteur puisse jouer dans le dos ou non.
- **D-37, volet temps** (reformulée au `L184b`, DEC-170) : l'équipe passe 75,6 % de son temps de défense face à un porteur en fenêtre de pressing (borne basse réelle 17 %, DEC-168) ; la passe en retrait et la réception en reculant tiennent 76,0 % du temps actif ; l'atteinte n'en est pas la cause (31,7 % [31,2 ; 32,3] hors d'atteinte, issue « négatif ») ; hypothèse de cause : le déclencheur lit l'événement (le ballon recule, `v2engine/defense.py:557-559`) et non la difficulté du receveur (85,8 % des réceptions en reculant face au jeu, 50,7 % des receveurs sans adversaire à moins de 5 m).
- Une seule lecture pour les deux (DEC-170) : un ballon couvert justifie à la fois la montée de la ligne et le pressing.

**Ce que fera le joueur (après l'étape 2, si elle est créée) :** quand le porteur adverse est atteint avant d'avoir pu décider et qu'il n'est pas tourné vers notre but, la ligne monte derrière le pressing au lieu de rester calée sur l'attaquant le plus avancé, et l'équipe presse ; quand le porteur a le temps et voit le jeu (ballon découvert), la ligne garde sa hauteur protectrice et l'équipe ne lance plus le pressing collectif sur une simple passe en retrait. À l'écran : un central adverse qui reçoit face au jeu, sans personne sur lui, ne déclenche plus la course de cinq joueurs ; un milieu qui reçoit dos au jeu avec un attaquant dans le dos déclenche la montée de toute l'équipe.

**Frontière avec `L174`** (DEC-170) : la phase 2 décide **quand** une situation est objectivement favorable au pressing (loi de base, attributs) ; `L174` (phase 5) règle seulement **avec quelle facilité** une équipe de style Pressing l'accepte (une couche, DEC-131). Aucun levier de style ni dose dans ce lot.

## Étape 1 — Diagnostic (mesure seule)

### Définition du ballon couvert (Fred, niveau 1, 19/12/2026, DEC-171)

Le ballon est **couvert** à un instant donné si les deux conditions tiennent :
- **temps (« receveur en difficulté »)** : le défenseur le plus rapide de l'équipe qui défend arrive à portée de tacle du porteur avant la fin du temps de décision qui reste au porteur. Arrivée = `arrival_time_s` (`v2engine/defense.py:257`) jusqu'au point situé à `TACKLE_RADIUS_M` du porteur (`v2engine/match.py:112`, constante existante), plus `reaction_delay_s` (`v2engine/anticipation.py:36`). Temps restant = `ball.next_decision_s − now` (`v2engine/match.py:1720`, calculé par `reception_delay_s`, `v2engine/possession.py:494`). Cette lecture corrige les deux limites relevées au `L184b` (A2 de l'expert) : temps de décision calculé et non garde observée ; arrivée à portée d'engagement et non au point exact du receveur ;
- **orientation** : le porteur n'est pas tourné vers le but adverse, soit `facing_to_goal_deg` (`v2engine/reception.py:43`) supérieur à 90° (frontière géométrique, pas une constante).

Le ballon est **découvert** dans tous les autres cas. Liaison « et » et non « ou » : un porteur face au jeu atteint à temps peut encore jouer dans le dos ; un porteur dos au jeu mais libre a le temps de se retourner ; avec « ou », presque tout serait couvert et H1 jouée d'avance.

**Sensibilités rapportées (jamais lues pour la règle) :** (a) lecture du bloc, porteur pressé `free` = 0 (`v2engine/bloc.py:619`) ; (b) version « ou » ; (c) sans délai de réaction. Option « aucune ligne de passe dans le dos » rejetée (modèle de lignes de passe absent du moteur : une couche de plus).

### Hypothèses écrites avant la série (DEC-108 point 3)

- **H1 « ballon couvert » (D-36) :** quand la dernière ligne est collée à son plafond pendant le pressing d'équipe, le ballon est couvert la majorité du temps : le plafond retient la ligne alors que le porteur ne peut pas jouer dans le dos. **Dénominateur :** les pas du domaine M1 du `L183b` (pressing d'équipe actif, moitié adverse, aucun `COUVERTURE` attribué), au plafond selon la définition du `L183b` reprise telle quelle, avec un porteur adverse sur le ballon ; pas avec passe en vol exclus et rapportés à part. **Statistique :** part de ces pas où le ballon est couvert.
- **H2 « receveur en difficulté » (D-37, volet temps) :** la majorité du temps actif ouvert par les deux déclencheurs sur porteur suit des réceptions où le ballon est **découvert** (le receveur n'est pas en difficulté). **Dénominateur :** le temps actif T_act (définition du `L184`, D2 : porteur adverse ou passe adverse en vol pendant la fenêtre ouverte) attribué aux lancements « passe en retrait » et « réception en reculant », relances comprises, **attribution au dernier lancement** (celui qui tient la fenêtre ouverte, comme au `L184b`). **Statistique :** part de ce temps ouverte sur une réception découverte, l'état lu au pas du lancement. Information : la même part en nombre de lancements et selon la partition Init / Rel du `L184`.

### Règle de décision (seuils de lecture, jamais des constantes du moteur)

Pour chaque hypothèse, contre 50 %, intervalle à 95 % par grappes de match : **positive** si l'intervalle est entièrement au-dessus ; **négative** s'il est entièrement au-dessous ; **ambiguë** s'il chevauche 50 %.

Issues croisées (une seule série donne les deux) :
- **H1 et H2 positives** : un seul ticket correctif (étape 2), une seule lecture du ballon couvert, partagée et inscrite au registre des couches (`docs/REGISTRE_COUCHES_V2.md`), lue par la hauteur de ligne (`bloc.py`) et par le déclencheur (`_watch_triggers`) ; systémique, attend la porte 2 ; tout changement de `TRAP_DEPTH_M`, `CUSHION_RUN_M` ou `PRESSURE_STEP_M` est soumis au propriétaire avant le code (DEC-167) ; double comptage d'Anticipation (lue au déclenchement, DEC-169, et dans le « couvert ») vérifié par l'expert dès le contrat ;
- **H1 positive, H2 négative** : correctif de la hauteur de ligne seulement ; le volet temps de D-37 est jugé à la porte 2 (dette acceptée ou non, DEC-170) ;
- **H1 négative, H2 positive** : correctif du déclencheur seulement ; D-36 remonte au propriétaire (niveau 3) ;
- **les deux négatives** : aucun ticket ; D-36 et D-37 (volet temps) restent des dettes, jugées à la porte 2, porteur inscrit dans `docs/DETTES.md` ;
- **une issue ambiguë** : série rejouée sur les graines 100 à 199, puis les deux hypothèses sont relues ensemble et le propriétaire tranche.

### Puissance (pré-enregistrée)

100 matchs, graines 0 à 99, PC, 18 processus. Erreur standard attendue d'une part par grappes ≈ 0,3 point (référence : `L184b`, 31,7 % [31,2 ; 32,3], même domaine de lancements) ; effet minimal détectable contre 50 % ≈ 0,8 point (puissance 80 %, risque 5 % bilatéral). Pour H1, le domaine M1 du `L183b` a donné un intervalle de ± 0,75 point sur une part : effet minimal détectable ≈ 1,1 point. Un écart à 50 % plus petit que ces valeurs n'est pas une issue : il donne « ambigu ».

### Mesure

Sonde neutre, sous-classe de la sonde du `L184b` (`.scratch/v2-realisme/mesures/l184b_sonde_atteinte.py`) étendue au domaine M1 du `L183b` (`l183b_sonde_ampleur.py`) ; moteur de la pointe de `claude/v2-realisme-staging` (identique à `main` à `25be6fa`) ; empreintes comparées au `L184b`, 100 sur 100 attendues ; environ 15 min, délai de la tâche de fond 30 min. Information : tiers du terrain ; récupérations pendant la fenêtre selon couvert / découvert ; hauteur requise au-dessus du plafond (marge du `L183b`) selon couvert / découvert ; **espace dans le dos** (défini ici, aucune clé du banc ne le mesure) : distance entre le joueur de champ le plus bas de l'équipe qui défend et son gardien, sur les pas du domaine H1, selon couvert / découvert.

**Validité de l'instrument (critère d'arrêt de la sonde) :** empreintes identiques au `L184b`, 100 sur 100 ; au moins 99 % des pas du domaine classés couvert ou découvert (temps de décision restant défini) ; autotest sur deux scènes construites : porteur dos au jeu atteint à temps → couvert ; porteur face au jeu et libre → découvert. Si un point échoue : la sonde se corrige, et la question revient à Fred.

**Classification de l'étape 1 :** mesure seule (clôture allégée). **Critère d'arrêt :** règle appliquée.

### Lancement (19/12/2026, écrit pendant la série, avant son résultat)

Sonde `.scratch/v2-realisme/mesures/l185_sonde_ballon_couvert.py` (sous-classe de la sonde du `L184b`, sonde M1 du `L183b` embarquée, échantillon par seconde) ; série de 100 matchs lancée sur `claude/v2-realisme-staging` (moteur identique à `main` à `9133a47`), 18 processus, journal `L185-couvert-100.log`, données `L185-couvert-100.json`. Autotest : les deux scènes de la définition passent (porteur dos au jeu, défenseur à 2,5 m, 2 s pour décider : couvert ; porteur face au jeu, défenseur à 30 m : découvert) ; la première version de la scène (1 s pour décider) échouait par la scène et non par la formule : arrivée 0,57 s plus délai de réaction 0,78 s. Un essai sur 2 matchs (graines 0 et 1, empreintes identiques au `L184b`, état défini 100 %, plafond limitant reproduit 80,2 % contre 79,6 %) a vérifié la sonde ; ses chiffres ne servent à aucune décision.

**Précisions de lecture (hypothèses, règle et définitions inchangées) :**
- pendant une conduite, le temps de décision restant est celui de la réévaluation suivante (`DECISION_INTERVAL_S` = 0,5 s, `v2engine/match.py:1114-1120`) : le porteur peut jouer à chacune ; la part des secondes de H1 en réception et en conduite est rapportée ;
- la sensibilité (a) (porteur pressé du bloc) est dégénérée sur H1 : le sous-ensemble du `L183` exige un presseur à moins de `PRESS_RADIUS_M` du porteur ; elle ne se lit que sur H2.

### Résultat de l'étape 1 (19/12/2026, 100 matchs, graines 0 à 99, PC, 18 processus, 14,1 min)

**Validité :** empreintes identiques au `L184b` 100 sur 100 (neutre) ; lancements classés 100 % ; fenêtre reconstruite 99,999 % ; état couvert / découvert défini pour 100 % des secondes de H1 et des lancements de H2 ; plafond limitant reproduit à l'identique (79,6 % [78,9 ; 80,4], 39 319 secondes) ; autotest des deux scènes passé.

| Lecture | H1 : au plafond, part couverte | H2 : temps actif, part découverte |
|---|---|---|
| **Critère déclaré (temps ET orientation)** | **4,9 % [4,7 ; 5,1] : négative** | **98,5 % [98,4 ; 98,6] : positive** |
| (b) temps OU orientation | 81,6 % [81,0 ; 82,2] | 58,5 % [58,0 ; 59,0] |
| (c) sans délai de réaction | 5,5 % [5,2 ; 5,7] | 98,5 % [98,4 ; 98,6] |
| (a) porteur pressé du bloc | 100 % (dégénérée) | 79,5 % [79,2 ; 79,8] |

**Information :**
- H1 : 31 313 secondes ; en réception 89,4 % (couvert 5,2 %), en conduite 10,6 % (2,0 %) ; défense placée 2,4 %, transition défensive 6,8 % ; orientation des porteurs découverts : médiane 10,2° du but adverse ; montée requise au-dessus du plafond identique, couvert ou non (7,99 m contre 8,28 m) ; espace dans le dos 28,96 m contre 27,31 m ;
- H2 : 363,8 lancements mesurés par équipe et par match, dont 4,4 couverts ; découverts 99,1 % des lancements initiaux et 98,2 % des relances ;
- récupération pendant la fenêtre selon l'état au lancement : définition déclarée, couvert 12,9 % contre découvert 15,0 % ; « ou », 15,3 % contre 14,9 % ; porteur pressé du bloc (3 m), 17,5 % contre 14,3 % ; écarts appariés par match, intervalle par grappes, calculés sur le JSON de la série sans nouvelle série : « et » − 2,2 points [− 4,7 ; + 0,3], « ou » + 0,4 [− 0,1 ; + 0,9], porteur pressé + 3,2 [+ 2,6 ; + 3,8] (la proximité d'un défenseur au lancement sépare les pressings qui récupèrent ; les définitions du ballon couvert, non).

**Règle appliquée :** issue croisée « H1 négative, H2 positive » : correctif du déclencheur seulement ; D-36 remonte au propriétaire (niveau 3).

**Lecture de Fred (19/12/2026, niveau 3) :** l'issue respecte la règle, mais elle vient de la liaison « et » de sa propre définition (DEC-171), qu'il reconnaît comme une erreur : une passe en retrait arrive de l'avant, le receveur fait face au passeur, donc au jeu, et cela est réaliste ; c'est la pression qui compte (sens du terrain : « ou »). Un correctif du déclencheur sur la définition déclarée supprimerait environ 99 % des lancements sur ces deux déclencheurs. Il propose de redéfinir « couvert » en « pressé à temps OU dos au jeu », la nouvelle définition écrite avant une relance sur les graines 100 à 199. Signal d'alarme sans effet sur ces déclencheurs : `_orient` (`v2engine/match.py:1852-1856`) tourne le joueur d'un coup au contrôle orienté.

**Lecture de Claude :** avec « ou », les lancements couverts ne récupèrent pas plus que les découverts (15,3 % contre 14,9 %) : aucune des deux définitions du ballon couvert ne sépare les situations où le pressing paie (la proximité seule le fait, voir l'information ci-dessus). Une relance sur les graines 100 à 199 protège contre le bruit, pas contre le choix de la définition après la mesure, puisque le moteur est le même.

**Décision du propriétaire (19/12/2026, DEC-172) :** « C. Clore L185 en mesure seule (avis de Claude) ». L185 clos en mesure seule ; étape 2 non créée ; aucune relance ; D-36 et D-37 (volet temps) restent des dettes, jugées à la porte 2 (`L54`) avec ces chiffres.

## Étape 2 — Correctif conditionnel (créé seulement selon la règle de l'étape 1 ; contrat complété au lancement)

**Non créée** (décision du propriétaire du 19/12/2026, DEC-172) : le contrat ci-dessous reste pour mémoire.

**Levier :** une seule lecture du ballon couvert, tirée des attributs (Pace, Acceleration et énergie par `arrival_time_s` ; Anticipation par `reaction_delay_s` ; Decisions et Composure du porteur par `reception_delay_s` ; Agility par l'orientation), lue par la hauteur de ligne et, selon l'issue, par le déclencheur. Aucune durée, distance, marge ni seuil nouveau (D-19) ; aucune rustine ; aucune cible de minutes de pressing (DEC-168) ; aucun levier de style (DEC-131, `L174`).

**Gardes dures (binding, décision du propriétaire du 19/12/2026) :**

| Garde | Mesure | Dégradation |
|---|---|---|
| Couverture du presseur | `couverture du presseur (part)` (batterie, ligne 5) | baisse |
| PPDA | sonde du `L184` (passes adverses par action défensive dans les 60 % adverses, `13i`) | **les deux sens, en bande** (décision du propriétaire du 19/12/2026, à préciser au contrat de l'étape 2) : bornes définies contre le bruit (SE) et l'effet mécanique attendu ; la hausse mécanique due au fait de moins presser un receveur tranquille n'est pas un échec, une hausse hors bande alerte ; la baisse reste une garde dure |
| Espace dans le dos | sonde de l'étape 1 (définition ci-dessus) | hausse |
| Courses dans le dos | `appels dans le dos par match` de l'adversaire (`scripts/measure_v2.py:810`) | hausse |
| Face-à-face | `gardien : face-à-face par match` (batterie, ligne 12) | hausse |

Lecture : intervalle à 95 % de l'écart apparié par graine, bande max(± 5 %, ± 1,96·SE) (DEC-155) ; plus la batterie de 12 indicateurs et les gardes des dettes acceptées (`docs/agents/portes.md`). Témoins, jamais des cibles : buts, tirs, récupérations hautes, P et durée des épisodes (règle 4 du `L136`). **Critère d'arrêt de l'étape 2 :** une garde dure ou une alerte de la batterie échoue, ou le mécanisme (sonde rejouée) ne bouge pas dans le sens de son hypothèse : pas de seconde version, retour au propriétaire.

**Tests de l'étape 2 :** scènes (porteur couvert → la ligne monte et le pressing part ; porteur découvert → la ligne garde sa hauteur et la passe en retrait ne déclenche pas) ; attributs 99 contre 11 (Pace de l'attaquant le plus proche, Anticipation, Decisions du porteur) ; `test_registre_couches_v2.py` ; suite complète ; série appariée `bench_series --comparer --criteres`, 100 matchs, graines 0 à 99, alerte rejouée sur 100 à 199.

**Classification de l'étape 2 :** systémique (cause : lecture de la difficulté du porteur, partagée par la ligne et le pressing) ; attend la porte 2 (`L54`).

**Hors de ce ticket :** le temps mort (D-35, 7,0 % du temps actif) reste décidé à la porte 2 (décision du propriétaire du 19/12/2026) ; la facilité du style Pressing reste à `L174`.

**Blocked by :** `L184b` (livré). **Bloque :** porte 2 (`L54`) ; `L174` (phase 5).

## Estimation

- **Étape 1 :** 2 h 15 de travail effectif (contrat et lecture du code 20 min ; sonde, autotest et essai 1 h ; lecture et règle 20 min ; clôture allégée 35 min). Confiance : moyenne. Hypothèses : sondes du `L184b` et du `L183b` réutilisables par sous-classe ; aucune décision de Fred de niveau 3 avant la série. Machine à part : sonde d'environ 15 min, suite complète.
- **Étape 2,** si elle est créée : environ 3 h 30 à 4 h (code de 60 à 120 lignes, tests, série appariée, clôture). Confiance : faible. Machine : séries avant et après de 100 matchs (environ 10 min chacune), rejeu éventuel.

## Acceptance criteria

- [ ] Hypothèses H1 et H2, dénominateurs, attribution, règle à trois issues, issues croisées et puissance écrits avant la série (ci-dessus)
- [ ] Sonde neutre (100 sur 100), domaine classé à 99 % au moins, autotest des deux scènes
- [ ] Règle appliquée aux deux hypothèses ; décisions de Fred listées ; retour au propriétaire selon l'issue
- [ ] Aucun fichier de `v2engine/` dans le diff de l'étape 1
- [ ] Suite complète passée, compte comparé à l'attendu ; durée réelle relevée (`docs/agents/suivi-estimations.md`)

## Comments

- 19/12/2026, Claude : créé à la reprise sur demande du propriétaire, après la fusion de `25be6fa` dans `main` (GO du propriétaire). Définition du ballon couvert, dénominateurs, issues croisées et critère d'arrêt de la sonde : Fred, niveau 1 (DEC-171). Point de niveau 3 en attente, sans effet sur l'étape 1 : sens de la garde PPDA, soumis au propriétaire au contrat de l'étape 2.
- 19/12/2026, Claude : GO du propriétaire (« GO fusion 9133a478 → main (avance rapide), puis lancer L185 étape 1 ») ; `main` sur `9133a47`. PPDA, décision du propriétaire du 19/12/2026 : « à trancher au contrat de l'étape 2 — surveillance dans les deux sens en bande, bornes définies contre le bruit (SE) et l'effet mécanique attendu ; la hausse mécanique liée au fait de moins presser un receveur tranquille n'est pas un échec, une hausse hors bande alerte ; la baisse reste une garde dure. Rien à changer à l'étape 1. » Étape 1 lancée sur `claude/v2-realisme-staging`, moteur inchangé.
- 19/12/2026, Claude : série de 100 matchs (14,1 min, annoncé environ 12) : H1 4,9 % [4,7 ; 5,1] couvert (négative), H2 98,5 % [98,4 ; 98,6] découvert (positive) ; issue croisée « correctif du déclencheur seulement ; D-36 au propriétaire ». Fred, niveau 3 : la liaison « et » de sa définition (DEC-171) produit l'issue, il recommande « ou » et une relance sur les graines 100 à 199. Claude : avec « ou », récupérations 15,3 % contre 14,9 %, aucune définition ne sépare les pressings qui paient ; recommande la clôture. Décision du propriétaire du 19/12/2026 : « C. Clore L185 en mesure seule (avis de Claude) » (DEC-172).

## Clôture (19/12/2026)

- **Estimation (étape 1) :** 2 h 15 de travail effectif. **Réel : 1 h 45 environ** (contrat, définition de Fred et lecture du code 25 min ; sonde, autotest et essai 35 min ; lecture, second avis de Fred et question au propriétaire 20 min ; documentation 25 min) ; écart − 22 %, dans la marge. Machine : sonde 14,1 min (annoncé environ 12), essai sur 2 matchs 1,9 min, suite PC.
- **Classification :** mesure seule (aucun fichier de `v2engine/`). **Critère d'arrêt atteint :** règle appliquée, retour au propriétaire, décision DEC-172.
- **Décisions de Fred :** deux : niveau 1 (définitions du diagnostic, DEC-171, appliquée ; sa liaison « et » s'est révélée trop étroite, reconnue par Fred) ; niveau 3 (redéfinition et relance, DEC-172), soumise au propriétaire et non retenue.
- **Suite complète :** PC, en parallèle (`-n 18`), 7 min 07 : 4 536 passés, 5 ignorés (tests NLG, venv absent), identique à l'attendu du `L184b`.
- **Témoins (jamais une cible), moteur inchangé :** buts et tirs identiques au `L184b` par neutralité (empreintes identiques, 100 sur 100).
- **Information pour la suite (hors de ce ticket) :** `_orient` (`v2engine/match.py:1852-1856`) tourne le joueur d'un coup au contrôle orienté (Fred : signal d'alarme sur les échelles de temps, sans effet sur ces deux déclencheurs) ; aucune dette créée, sur décision à prendre par le propriétaire.
- 19/12/2026, revue de clôture, passage 1 : expert APPROVED_WITH_RESERVATIONS ; QC VALIDÉ. A1 (FOND) : D-37 décrivait à tort l'écart « porteur pressé » comme négligeable ; intervalle calculé par grappes sur le JSON (+ 3,2 points [+ 2,6 ; + 3,8]) ; acceptée par le propriétaire le 19/12/2026 : « Accepter A1 (Recommandé) » ; D-37, `L174` et ce ticket corrigés. A2 (FOND) : D-36 surinterprétait la mesure (« aucune définition n'a montré ») ; acceptée par le propriétaire le 19/12/2026 : « Accepter A2 (Recommandé) » ; D-36 corrigée (« non tranchée par ce diagnostic »). A3 (facultatif, non repris : chiffres de récupération hors du journal) : intervalles cités ici, calculés sur le JSON. A4 (facultatif, repris en information) : lien possible entre l'orientation « face au jeu » et la rotation instantanée de `_orient`, à surveiller à la porte 2, aucune dette créée.
- 19/12/2026, clôture : VALIDÉ (expert APPROVED_WITH_RESERVATIONS, réserves A1 et A2 acceptées par le propriétaire ; QC VALIDÉ).
