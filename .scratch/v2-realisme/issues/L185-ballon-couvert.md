# L185: Ballon couvert — hauteur de ligne et déclenchement du pressing d'équipe (diagnostic, puis correctif tiré du résultat ; lot porteur de D-36 et du volet temps de D-37)

**Status:** à faire ; phase 2 (défense), après `L184b` (livré le 19/12/2026, DEC-170), **avant la porte 2 (`L54`), qui l'attend** (réserve A1 de l'expert à la clôture du `L183b`, option a du propriétaire : « a. La porte 2 (L54) attend le diagnostic « ballon couvert ». ») ; créé le 19/12/2026 à la reprise (DEC-108 point 1), sur demande du propriétaire ; **étape 1 : diagnostic, mesure seule** (aucun fichier de `v2engine/`), aucun code moteur avant son résultat ; étape 2 : correctif conditionnel, créé seulement selon la règle de l'étape 1.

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

## Étape 2 — Correctif conditionnel (créé seulement selon la règle de l'étape 1 ; contrat complété au lancement)

**Levier :** une seule lecture du ballon couvert, tirée des attributs (Pace, Acceleration et énergie par `arrival_time_s` ; Anticipation par `reaction_delay_s` ; Decisions et Composure du porteur par `reception_delay_s` ; Agility par l'orientation), lue par la hauteur de ligne et, selon l'issue, par le déclencheur. Aucune durée, distance, marge ni seuil nouveau (D-19) ; aucune rustine ; aucune cible de minutes de pressing (DEC-168) ; aucun levier de style (DEC-131, `L174`).

**Gardes dures (binding, décision du propriétaire du 19/12/2026) :**

| Garde | Mesure | Dégradation |
|---|---|---|
| Couverture du presseur | `couverture du presseur (part)` (batterie, ligne 5) | baisse |
| PPDA | sonde du `L184` (passes adverses par action défensive dans les 60 % adverses, `13i`) | **sens à trancher par le propriétaire au contrat de l'étape 2** (Fred, niveau 3) : moins presser un receveur tranquille fait monter le PPDA par construction ; Fred recommande une garde dans les deux sens, en bande (DEC-155) |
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
