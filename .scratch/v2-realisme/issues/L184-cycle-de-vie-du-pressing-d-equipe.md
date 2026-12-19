# L184: Cycle de vie du pressing d'équipe (déclenchement, relance, fin) — diagnostic, puis correctif tiré du résultat (lot porteur de D-37 et D-35)

**Status:** livré (19/12/2026), validé expert + QC ; étape 1 (diagnostic, mesure seule) mesurée : issue « lancements initiaux dominants », hypothèse non confirmée ; étape 2 créée : `L184b` (DEC-169). Historique : phase 2 (défense), **après `L183b` (clos en mesure seule le 19/12/2026, partie correctif retirée sans code moteur, DEC-167), avant la porte 2 (`L54`)** (décision écrite du propriétaire du 19/12/2026, DEC-163) ; lot porteur du volet temps de D-37 et de D-35 (DEC-162) ; **étape 1 : diagnostic, mesure seule** (aucun fichier de `v2engine/`), sur le moteur de la branche de staging (aucun correctif de `L183b` : DEC-167) ; aucun code avant son résultat ; étape 2 (correctif) créée à partir du résultat (DEC-108 point 1). Créé à la reprise, sur décision du propriétaire du 19/12/2026.

**Décision du propriétaire (19/12/2026, DEC-163) :** « Créer ensuite le lot porteur de D-37/D-35 (cycle de vie du pressing), après le correctif D-36, avant la porte 2, commençant par diagnostic. »

**Origine :** D-37 (reformulée au `L175`, DEC-162 : « en nombre de joueurs, l'engagement est dans la cible ; l'excès soupçonné est dans le temps passé en pressing d'équipe, à diagnostiquer ») ; D-35 (sortie du pressing d'équipe par condition ; durée des épisodes) ; `L175` (palier d'entrée, 100 matchs, PC, `.scratch/v2-realisme/mesures/L175-palier-100.log`) : part réellement engagée 32,1 % [31,8 ; 32,4], pressing d'équipe actif avec porteur adverse 37,1 min par match (deux équipes) ; `L171` (DEC-133) : 237 épisodes par équipe et par match, 53,4 % des lancements pendant un épisode actif, durée moyenne 8,3 s pour une fenêtre fixe de 5 s (`TRIGGER_S`), chaque lancement remettant 5 s, vidant `followed` et refaisant le tirage (`v2engine/defense.py:517-523`) ; PPDA du moteur 6,1 (bande réelle 11–12, information seulement).

**Ce que fera le joueur (après le correctif, s'il est créé) :** l'équipe presse moins souvent et moins longtemps, sur les déclencheurs qui en valent la peine, et sort du pressing quand il n'a plus de raison d'être ; à l'écran, des pressings plus rares et plus courts, entre lesquels le bloc tient sa place.

## Étape 1 — Diagnostic (mesure seule)

**Question actionnable :** d'où vient le temps passé en pressing d'équipe : de la **fréquence des lancements initiaux** (déclencheurs trop nombreux), des **relances** pendant un épisode actif (chaque déclencheur remet la fenêtre de 5 s), ou de la **durée fixe** de la fenêtre (fin qui ne dépend pas du jeu) ?

**Mesure (sonde du `L171` ou du `L175` étendue ; moteur de la pointe de la branche de staging `claude/v2-realisme-staging` (`L183b` clos sans code moteur, DEC-167 : moteur identique à celui de `main` à b61c37f) ; graines 0 à 99, PC, 18 processus) :** épisodes par équipe et par match ; lancements par déclencheur (passe en retrait, réception en reculant, contrôle raté, contre-pressing) ; part des lancements pendant un épisode actif et temps ajouté par ces relances ; durée des épisodes (médiane, 9e décile) ; **temps en pressing d'équipe par minute de défense face à un porteur** (dénominateur demandé par l'expert au `L175`) ; PPDA en information. Définitions, dénominateurs et éventuel repère réel (part du temps de défense passée en pressing dans le football réel, à sourcer) fixés au lancement avec Fred, **avant la série**, dans une section « Lancement ».

**Hypothèse écrite avant la série (DEC-108 point 3) :** l'excès vient surtout des **relances** : un épisode se prolonge parce que chaque déclencheur pendant l'épisode remet la fenêtre de 5 s, plus que par la fréquence des lancements initiaux.

**Règle de décision (déclarée avant la série ; seuils de lecture, pas des constantes du moteur) :**
- **relances dominantes** (au moins la moitié du temps en pressing d'équipe vient des relances) : étape 2 = correctif de la relance dans le cycle de vie existant (une seule couche), tiré du jeu et des attributs, sans durée fixe nouvelle ;
- **lancements initiaux dominants** : étape 2 = correctif des déclencheurs, dans la loi existante (frontière avec `L174`, qui ne module que cette loi en phase 5) ;
- **durée fixe dominante** (épisodes sans relance qui durent la fenêtre entière) : étape 2 = fin d'épisode par condition (D-35), avec les leçons des `L08c` et `L170` (signature : bloc desserré, presseur découvert) relues contre le correctif de `L183` ;
- **pas d'excès établi** (temps en pressing par minute de défense dans un repère réel sourcé, ou PPDA expliqué par la relance adverse, phase 4) : pas de correctif ; D-37 et D-35 closes en dette nommée, retour au propriétaire.

### Lancement (19/12/2026, avant la série ; Fred niveau 1 pour les définitions, niveau 3 pour l'issue 4 tranché par le propriétaire, DEC-168)

Hypothèse et règle ci-dessus inchangées. Deux précisions de lecture : la parenthèse de l'issue 3 (« épisodes sans relance qui durent la fenêtre entière ») est vraie par construction (`defense.py:519`) et se lit par le **temps mort** (D4), sa forme littérale étant rapportée en information ; l'issue 4 se lit par la décision du propriétaire ci-dessous.

- **D1. Lancement et classe** : un appel de `start_team_press`, classé par la sonde en lecture seule (pile d'appel et variables du déclencheur) : contre-pressing (`_counter_press`), contrôle raté (boucle `control_ban_until_s`), passe en retrait (progression < précédente − `BACKWARD_PASS_M`), réception en reculant (vitesse de recul > `BACKWARD_MPS` sans passe en retrait) ; chevauchement retrait + recul compté à part, en information. **Relance** : lancement alors que la fenêtre de l'équipe est ouverte (`trigger_until` au-delà de l'instant).
- **D2. États du ballon** pour un pas de fenêtre ouverte de l'équipe d, exclusifs dans cet ordre : S1 ballon mort (`ball.restart` ou but) ; S2 porteur adverse ; S3 passe en vol vers un receveur adverse ; S4 ballon à d (porteur ou passe vers un partenaire) ; S5 ballon libre. **Temps actif T_act = S2 + S3** (seul temps où le moteur lit la fenêtre, `defense.py:616-626` et `:741`). Toutes les issues se lisent sur T_act ; temps total et S1, S4, S5 en information.
- **D3. Dénominateur** : D = pas hors S1 où l'équipe défend face à un porteur adverse ou une passe adverse en vol, fenêtre ouverte ou non. Indicateur principal **P = T_act / D** par équipe, intervalle à 95 % par grappes de matchs ; minutes par match en plus.
- **D4. Temps mort** : pas de T_act où la raison du dernier lancement de d s'est éteinte depuis ce lancement : E1 ballon mort ; E2 ballon à d (porteur de d) ; E3 (passe en retrait seulement) porteur adverse à une progression au moins égale à celle du passeur au lancement ; E4 (contre-pressing seulement) fin de la situation `TRANSITION_DEFENSIVE` de d. Contrôle raté et réception en reculant : E1 et E2 seulement (aucun seuil nouveau, D-34) ; M est donc un minorant pour eux. Part morte rapportée par extinction.
- **D5. Relances, contrefactuel** : par équipe et par mi-temps, les lancements dans l'ordre ; un lancement ouvre une fenêtre de la chaîne s'il survient fenêtre fermée, sinon il ne fait rien dans le contrefactuel (« une relance ne prolonge pas », instants fixes, rétroactions non jouées). Pas non mort de T_act couvert par la chaîne : **Init** ; couvert seulement par une prolongation : **Rel**. Option A (5 premières secondes au lancement initial, le reste aux relances) en information, comme majorant.
- **D6. Lecture** : T_act = M + Rel + Init, sans recouvrement. Ordre : 0. validité de l'instrument (ci-dessous ; échec : aucune lecture, sonde corrigée et rejouée, définitions inchangées) ; 1. excès (issue 4) ; 2. une part ≥ 50 % désigne l'issue : M « durée fixe », Rel « relances », Init « lancements initiaux » ; 3. sinon, part la plus grande retenue si la borne basse de son intervalle dépasse la borne haute de la deuxième (« majoritaire relatif », étape 2 au propriétaire), sinon ambiguë : extension aux graines 100 à 199, puis le propriétaire.
- **D7. Par déclencheur** : lancements par équipe et par match, part de relances, part de T_act possédée (Init au lancement qui ouvre la chaîne, Rel au dernier lancement qui couvre le pas, M au type dont la raison s'est éteinte) ; durée des épisodes (médiane, 9e décile, moyenne) ; PPDA en information.
- **Issue 4, décision du propriétaire (19/12/2026, DEC-168)** : « L184 : 1 (a). La borne de 17 % (temps sans ballon en pressing haut / contre-pressing, FIFA Women's WC 2023) est un repère de lecture enregistré comme borne basse, pas une cible de volume dans le code. Au-dessus de 17 % : suivre la part dominante. Le pressing qui continue alors que sa raison a disparu est un défaut en soi, corrigé sans repère de volume. Aucun correctif ne vise des minutes de pressing ; les gardes couverture et PPDA restent dures. PPDA classé en information, pas en preuve. » Lecture : P ≤ 17 % : pas d'excès ; au-dessus, part dominante. Source : FIFA Training Centre, analyse de la Coupe du monde féminine 2023 (54 s de pressing haut et 252 s de contre-pressing par 30 min sans ballon, soit 17,0 %), borne basse.
- **Validité de l'instrument** : empreintes identiques au `L183b` (`L183b-couche-100.json`), 100 sur 100 ; lancements classés ≥ 99,5 % ; fenêtre reconstruite depuis les lancements contre `trigger_until` lu à chaque pas, accord ≥ 99,9 % des pas ; M + Rel + Init = T_act à 1 pas près par équipe et par match ; aucune relance à travers la mi-temps.
- **Sonde** : `.scratch/v2-realisme/mesures/l184_sonde_cycle_pressing.py` ; graines 0 à 99, PC, 18 processus ; autotest du découpage D5 ({0, 4, 7} : Init 10 s, Rel 2 s ; {0, 6} : Init 10 s, Rel 0 ; {0, 1, 2, 3} : Init 5 s, Rel 3 s). Témoins (buts, tirs, face-à-face) rapportés, jamais cible.

**Classification :** mesure seule. **Critère d'arrêt de l'étape 1 :** règle appliquée, étape 2 décrite (levier, couche, attributs) ou D-37 et D-35 reformulées.

### Résultat (19/12/2026 ; 100 matchs, graines 0 à 99, PC, 18 processus, 13,7 min ; `.scratch/v2-realisme/mesures/L184-cycle-100.log` et `.json`)

**0. Validité de l'instrument :** empreintes identiques au `L183b` 100 sur 100 ; lancements classés 100,00 % ; fenêtre reconstruite = `trigger_until` sur 99,999 % des pas ; M + Rel + Init = T_act exactement (écart max 0 pas) ; état de la sonde remis à zéro à la mi-temps ; autotest D5 juste sur les trois cas. Instrument valide.

**1. Excès (issue 4, DEC-168) :** P = T_act / D = **75,6 % [75,2 ; 76,0]**, très au-dessus de la borne basse de 17 % : excès, on suit la part dominante. Par équipe et par match : T_act 27,5 min, D 36,4 min, fenêtre ouverte (tout état) 32,8 min. États pendant la fenêtre : ballon mort 2,3 %, porteur adverse 56,4 %, passe adverse en vol 27,3 %, ballon à l'équipe qui presse 9,5 %, ballon libre 4,5 % ; aucun pas de ballon mort avec porteur désigné.

**2. Partition du temps actif :**

| Part | Valeur [IC 95 %] | Minutes par équipe et par match |
|---|---|---|
| Temps mort (durée fixe) | 7,0 % [6,9 ; 7,2] | 1,93 |
| Relances | 17,2 % [17,0 ; 17,3] | 4,72 |
| **Lancements initiaux** | **75,8 % [75,6 ; 76,0]** | 20,85 |

Temps mort entièrement E3 (terrain repris après une passe en retrait). E1, E2 et E4 valent 0 sur le temps actif : c'est structurel, vérifié sur le match 0 (posées 36, 207 et 23 fois). Quand l'adversaire reprend le ballon, soit un contre-pressing relance, soit la fenêtre est déjà fermée. Information : option A (majorant des relances) 39,5 % [39,1 ; 40,0] ; lecture littérale de l'issue 3 (temps actif des épisodes sans relance) 45,5 %.

**3. Par déclencheur** (par équipe et par match) :

| Déclencheur | Lancements | Relances | Part du temps actif |
|---|---|---|---|
| Contre-pressing | 105,4 | 8,0 % | 27,5 % |
| Contrôle raté | 39,2 | 43,8 % | 2,8 % |
| Passe en retrait | 199,0 | 61,8 % | 40,8 % (dont temps mort 7,0) |
| Réception en reculant | 164,8 | 74,6 % | 28,9 % |
| **Total** | **508,3** (un toutes les 10,6 s environ) | **53,4 %** | — |

Épisodes : 236,9 par équipe et par match ; durée médiane 6,8 s, 9e décile 14,3 s, moyenne 8,3 s ; 45,4 % sans relance. PPDA 5,87 (information). Témoins, jamais cibles, moteur inchangé : buts 5,78 et tirs 35,5 par match ; face-à-face identiques à ceux du `L183b` par neutralité (empreintes identiques).

**Règle appliquée (ordre D6) :** instrument valide ; excès ; lancements initiaux ≥ 50 %. **Issue « lancements initiaux dominants ».** Hypothèse (« relances dominantes ») **non confirmée** : les relances représentent 53,4 % des lancements, mais seulement 17,2 % du temps actif, et le majorant de l'option A reste sous 50 %. Étape 2 = correctif des déclencheurs dans la loi existante. Elle commence par un diagnostic (Fred, niveau 3, DEC-169) : `L184b`.

**Lecture pour le propriétaire :** l'équipe qui défend passe les trois quarts de son temps face à un porteur dans une fenêtre de pressing. Ce n'est pas parce que les relances prolongent les épisodes. C'est parce que presque chaque passe en retrait d'au moins 3 m, et presque chaque réception en reculant, lance un nouveau pressing, sans vérifier si quelqu'un peut atteindre le receveur (`defense.py:557-559`) ; la part de ces lancements hors d'atteinte est la question de `L184b`.

## Étape 2 — Correctif (créé à partir du résultat de l'étape 1)

**Créée le 19/12/2026 : `L184b`** (« Déclencheurs du pressing d'équipe sur porteur : atteinte du receveur », 2a diagnostic puis 2b correctif conditionnel, DEC-169). Les garde-fous ci-dessous s'y appliquent.

**Garde-fous écrits dès maintenant (binding) :** aucune durée fixe nouvelle ni seuil de durée (D-19) ; une couche par comportement (`docs/REGISTRE_COUCHES_V2.md`) ; aucun buff ni dose de style (DEC-131, DEC-073 ; le style reste à `L174`) ; aucun réglage visant un volume ; gardes : couverture du presseur « ne baisse pas », PPDA « ne baisse pas » (intervalle à 95 % de l'écart apparié pas entièrement sous 0), compacité dans sa bande et batterie de non-dégradation (DEC-155) ; durée des épisodes relevée (D-35) ; témoins obligatoires : buts, tirs, face-à-face, jamais une cible.

**Classification attendue de l'étape 2 :** systémique (cause : cycle de vie du pressing d'équipe) ; attend la porte 2 (`L54`).

**Blocked by :** `L183b` (livré en mesure seule, partie correctif retirée, DEC-167 : plus bloquant). **Bloque :** porte 2 (`L54`) ; `L174` (style Pressing, phase 5, qui module la loi de base fixée ici sur le déclenchement).

## Estimation

Étape 1 : 2 h 30 de travail effectif (contrat et définitions avec Fred, repère réel à sourcer 40 min, sonde 50 min, lecture et règle 30 min, clôture allégée 30 min). Confiance : moyenne. Machine à part : sonde de 100 matchs, environ 12 min. Étape 2 : estimée à sa création (comptée 2 h dans le tableau tant qu'elle n'est pas estimée).

## Comments

- 19/12/2026, Claude : créé sur décision du propriétaire du 19/12/2026 (DEC-163), après `L183` et avant la porte 2 ; porteur du volet temps de D-37 et de D-35.
- 19/12/2026, Claude (DEC-165) : le correctif de D-36 est `L183b` (étape 2 du `L183`, issue « mixte » de son diagnostic) ; `L184` l'attend.
- 19/12/2026, Claude (DEC-167) : `L183b` clos en mesure seule, partie correctif retirée sans code moteur (décision du propriétaire : « L184 démarre ensuite ») ; `L184` se mesure sur le moteur de la branche de staging, inchangé ; D-36 requalifiée, portée par un lot de hauteur de ligne « ballon couvert » à nommer, rendez-vous porte 2.
- 19/12/2026, Claude : lancé sur GO du propriétaire (« lancer L184 : diagnostic du cycle de vie du pressing d'équipe, mesure seule, moteur inchangé, hypothèse et règle à quatre issues pré-enregistrées avant la série ») ; `main` avancé sur b678ef1 juste avant. Définitions de Fred, niveau 1 ; issue 4 tranchée par le propriétaire (DEC-168), avant la série.
- 19/12/2026, Claude (DEC-169) : issue « lancements initiaux dominants » ; Fred, niveau 3 : étape 2 = `L184b`, qui commence par un diagnostic sans code (2a : les déclencheurs sur porteur se lancent-ils sans qu'on puisse atteindre le receveur ?) puis, si positif, un correctif (2b). Décisions du propriétaire du 19/12/2026, sur les trois points de Fred, toutes selon son avis :
  - seuils 3 m et 0,5 m/s : « Avis de Fred (Recommandé) », gardés comme détection de l'événement, avec l'orientation à la place de la vitesse si 2a le montre ;
  - Anticipation au déclenchement : « Oui, Anticipation (Recommandé) » ;
  - temps mort (7,0 %) : « Après 2b, porte 2 (Recommandé) », remesuré après 2b ; D-35 reste ouverte.
  Le lot « ballon couvert » (D-36) reste à créer après `L184` et avant la porte 2, que la porte attend (DEC-167).

- 19/12/2026, revue de clôture, passage 1 : expert APPROVED_WITH_RESERVATIONS ; QC VALIDÉ. A1 (RÉDACTION) : « même quand personne ne peut atteindre le receveur » (lecture pour le propriétaire, NEXT_ACTIONS) présentait comme mesurée l'hypothèse de `L184b` ; corrigé (« sans vérifier si quelqu'un peut atteindre le receveur ») sans solliciter le propriétaire (DEC-148). A2 et A3 facultatifs, non repris : face-à-face inchangés par neutralité ; écart de PPDA (5,87 contre 6,1 au `L171`) d'information, instrument du `L08b`.
- 19/12/2026, revue de clôture, passage 2 : expert APPROVED (A1 vérifiée corrigée, aucune anomalie) ; QC VALIDÉ ; clôture VALIDÉ. À surveiller dans `L184b` (expert) : condition de 2b calculable au lancement ; seuil « ≤ 10 % » à classer au contrat ; effet cumulé d'Anticipation au test 99 contre 11 ; temps mort remesuré après 2b.

## Clôture (19/12/2026)

- **Estimation :** 2 h 30 de travail effectif. **Réel : 1 h 50 environ** (contrat et Fred 30 min, sonde et essai 35 min, lecture, contrôle des extinctions et seconde question à Fred 20 min, documentation et `L184b` 25 min) ; écart − 27 %, dans la marge. Le repère réel est venu de Fred, sans recherche à part. Machine : sonde 13,7 min (annoncé environ 12 min), essai sur 2 matchs 1,8 min, contrôle sur 1 match, suite PC.
- **Classification :** mesure seule (aucun fichier de `v2engine/`). **Critère d'arrêt atteint :** règle appliquée, étape 2 décrite (levier, couche, attributs) dans `L184b`.
