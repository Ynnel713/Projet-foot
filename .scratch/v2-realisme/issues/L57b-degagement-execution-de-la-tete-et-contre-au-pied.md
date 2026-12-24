# L57b: Dégagement, exécution de la tête et contre au départ du pied

**Status:** livré (23/12/2026), validé expert + QC

**Origine :** découpage du `L57` (DEC-249). Phase 2, avant la porte 2 (`L54`). Porteur de la dette D-61.

**Blocked by :** `L57a`. **Bloque :** `L57c`, porte 2 (`L54`), `L58`, `L80`.

## What to build (DEC-249)

- **Tête :** vitesse **totale** donnée par le choc (`tete.header_max_speed_mps`), à 45° (`hauteur.MAX_LAUNCH_ANGLE_DEG`), départ à la hauteur du contact ; distance émergente ; écart selon Heading seul (propriétaire, 23/12/2026 : « Heading seul (Recommandé) »).
- **Pied :** la valeur du dégagement compte le contre au départ (`decision.launch_blocked`).
- **Direction :** inchangée (droit devant) ; dette D-80. Question posée au propriétaire à la fin du `L57a` (« Est-ce que je lance le L57b […] en laissant les dégagements partir droit devant, ou préfères-tu attendre ? »), réponse du 23/12/2026 : « lance l57b ».

**Effet à l'écran :** le ballon dégagé de la tête part du front, monte à 45° et retombe à une dizaine de mètres, plus loin et plus droit si Heading est haut ; un défenseur collé de face dégage moins souvent dans l'adversaire.

## Contrat (critères de Fred, avant le code)

- **Classification :** systémique ; fusion après la porte 2.
- Tête, dans ses 35 m : premier toucher entre 13 et 23 m (base 29,7 ; réel 17,1) ; touchés en 0,2 s ou moins 10 % au plus (base 20,0 %).
- Pied, dans ses 35 m : touchés en 0,3 s ou moins 18 % au plus (base 36,9 %).
- Batterie, gardes DEC-155. Témoins : axe, écart latéral, angle, tirs adverses dans les 10 s d'un dégagement, mètres dégagés par ballon disputé à Heading 99 contre 11 et 75 contre 45 (au-delà de × 1,5 à 75 contre 45 : propriétaire).
- **Critère d'arrêt :** un critère non tenu : propriétaire, pas de seconde version.

**Complément écrit le 23/12/2026, avant la série qui fait foi** (expert, passage 1, A2 ; DEC-148) :

- **Série qui fait foi :** les trois critères se jugent à la sonde (`l57b_sonde.py`) sur les graines 100 à 199, que la première série n'a pas lues ; batterie et gardes sur les graines 0 à 99, contre `L57a-apres-100.json`. Les deux séries sont rapportées.
- **Dénominateurs :** dégagements joués depuis ses 35 m, « jeu courant » : premier toucher par un joueur ; ballons sortis ou arrêtés exclus, comptés à part.
- **Puissance** (demi-largeurs à 95 % attendues, d'après la base) : distance ± 2,0 m (environ 290 têtes) ; part touchée en 0,2 s ± 5 points (environ 290) ; part au pied ± 7,4 points (environ 150 ; un peu plus si les dégagements au pied sont moins nombreux).
- **Lecture :** critère tenu si la moyenne est dans la borne ; si l'intervalle touche la borne, écrit « tenu, non démontré ».
- **Correction de l'anomalie A1 (DEC-250) :** 0 dégagement et 0 remise de la tête à vitesse nulle ; 0 duel répété par la même paire sur un même vol après « aucun geste possible » ; sinon, propriétaire. Témoins : remises de dernier recours (plus de 20 m), « aucun geste possible », départs sous 4,85 m/s, tirs adverses en 10 s.
- **Alerte de batterie :** rejouée sur les graines 100 à 199, soumise au propriétaire dans tous les cas.

## Diagnostic de la direction (M2, M4 ; aucun code moteur)

- M2 (`L57-m2-directions.log`) : grille actuelle, tête : angle médian 10°, 17 % à plus de 30° de l'axe, 1,6 m vers sa touche.
- M4, réel (`L57b-m4-reel.log`, règle écrite avant) : départ hors de l'axe, vers l'extérieur 67,8 % [60,0 ; 75,1] (tête) et 76,5 % [70,1 ; 83,0] (pied) : choix ; touches exclues, 52,9 et 43,4 % (l'extérieur passe surtout par la touche). Côté d'où vient le ballon : tête 49,9 % (ambigu), pied 70,8 %.
- Prix réel de la perte : xG adverse en 10 s, 16,5 à 25 m : axe 0,029, côté 0,004 ; touche : 0 tir sur 399.
- Rejeu sur les photos (`L57b-m4-photos.log`) : tête 37 % à plus de 30° et 1,4 m, pied 6 % et - 2,7 m : règle (40 % et 2 m) non tenue. Cause non établie : D-80.

## Ce qui a changé

- `possession.header_clearance_reach` : vitesse totale du choc à 45° depuis la hauteur du contact, portée au sol ; seul calcul, pour la valeur (`decision.header_options`) et pour l'exécution (`possession.header_clearance_launch`).
- Écart : loi de la remise de la tête (`pass_error_sigmas` : pression, déséquilibre, difficulté du geste), lue sur Heading seul ; l'écart de longueur retire de la force, il n'en ajoute jamais au choc.
- `decision.foot_clearance_options` : contre au départ (`launch_blocked`, probabilité validée le 03/12/2026) ; contré, ballon perdu sur place ; perçu sur les adversaires que le joueur voit.
- Choc impossible vers l'avant (vitesse 0, DEC-250) : ni dégagement, ni remise vers ce coéquipier ; remise de dernier recours dans les deux moitiés ; sinon il ne touche pas le ballon (`decision.header_options`, `decision.choose_action` rend `None`, `match._step_loose_ball`). `scripts/measure_v2.py` accepte ce `None`.
- `CLEARANCE_DISTANCE_M` (30 m) ne sert plus qu'au pied. Aucune constante nouvelle, Strength non lue. Registre des couches et carte des attributs à jour.

## Résultats de la série qui fait foi (moteur corrigé, PC, 18 processus)

Critères : 100 matchs, graines 100 à 199, avant (`26febe2d`) et après (`L57b-base-g100-199.log`, `L57b-apres-sonde-g100-199.log`, `L57b-lecture2.log`). Batterie : graines 0 à 99 (`L57b-batterie2.log`).

| Critère (dans ses 35 m, jeu courant) | Attendu | Avant | Après | Verdict |
|---|---|---|---|---|
| Tête, premier toucher | 13 à 23 m (réel 17,1) | 26,7 m | 17,1 m [16,0 ; 18,1] (243 cas) | tenu |
| Tête, touchée en 0,2 s ou moins | 10 % au plus | 19,8 % | 0,8 % [0,0 ; 2,3] | tenu |
| Pied, touché en 0,3 s ou moins | 18 % au plus | 35,0 % | 13,0 % [6,4 ; 21,1] (123 cas) | tenu, non démontré (l'intervalle dépasse la borne) |
| Départs de la tête à vitesse nulle (DEC-250) | 0 | 0 dégagement, 3 remises | 0 sur 543 dégagements, 0 sur 1 805 remises | tenu |
| Duels répétés sur un même vol après « aucun geste » | 0 | | 0 | tenu |
| Batterie des 12 indicateurs | sans alerte confirmée | | 1 alerte (hors-jeu), non confirmée au rejeu | tenu ; alerte acceptée par le propriétaire (ci-dessous) |
| Gardes des dettes | dans la bande | | 3 sur 3 | tenu |
| Cumul de Heading, 75 contre 45 | × 1,5 au plus | | × 1,32 [1,30 ; 1,34] (`L57b-metres2.log`) ; 99 contre 11 : × 2,30 | tenu |

- **Exclus du jeu courant (sortis ou arrêtés) :** tête 4,3 %, pied 4,7 %.
- **Puissance :** 243 têtes et 123 pieds, moins que les 290 et 150 prévus, parce que les dégagements sont plus rares.
- **Hors-jeu :** 4,91 → 4,08 par match (- 16,9 %, bande ± 13,0 %, graines 0 à 99) ; rejeu, graines 100 à 199 : 4,22 → 4,24 (+ 0,5 %, bande ± 12,1 %), 0 alerte (`L57b-rejeu-batterie2.log`) : **non confirmée**. Les 200 graines ensemble : - 8,9 % ± 9,0 % ; une petite baisse n'est pas exclue. Acceptée par le propriétaire le 23/12/2026 (« Accepter l'alerte (Recommandé) »), relue à la porte 2.
- **Correction A1 :** « aucun geste possible » 12 fois en 100 matchs, dont 4 après un duel ; remises de dernier recours (plus de 20 m) 0,93 → 1,19 par match, dont 0,04 dans sa moitié ; départs sous 4,85 m/s : 4 dégagements et 6 remises (remises : 7 avant).
- **Ballons laissés descendre** (`l57b_drops.py`, `L57b-drops.log`) : 4,09 → 5,24 par match (+ 28,1 %, hors bande ± 13,5 %) ; repris par le joueur 90,7 → 87,8 % ; perdus à l'adversaire 0,13 → 0,38 par match (hors bande ; graines 0 à 99, première série : 0,18 → 0,25, dans la bande). Deux familles :
  - joueur lancé (5 m/s ou plus) plus vite qu'un ballon lent qui a rebondi : 8 → 80 cas en 100 matchs, l'essentiel de la hausse ; repris 77,5 %, perdus 15 (18,8 %), dont les 6 pertes sur 11 « aucun geste possible » ;
  - ballon très plongeant (7 m/s ou plus vers le bas) : 363 → 396 cas, perdus 11 → 23 (5,8 %).
  - Une partie du gain du `L57a` est reprise. Cause non établie : dette D-78 rouverte, familles lues par le `L57c`.
- **Risque annoncé (tirs adverses) :** dégagements suivis d'un tir adverse en 10 s, 0,34 → 0,17 par match ; de la tête dans ses 35 m, 5,7 % [3,1 ; 8,5] → 5,5 % [2,7 ; 8,5] : pas de hausse.
- **Reprise par son équipe :** tête 34,6 → 48,1 % [42,0 ; 54,5] (réel 41,4 %) ; pied 8,2 → 8,9 % [4,2 ; 13,9] : le 0,4 de `CLEARANCE_KEEP_SHARE` est faux au pied, écrit dans D-61, non recalé.
- **Retombée :** la tête retombe à 10,7 m en moyenne (ou au premier toucher), 10,0 m/s au départ ; elle est prise plus loin parce qu'elle rebondit et roule. Le repère réel est aussi le lieu du premier toucher.
- **Direction (témoin, D-80) :** 5,5 % à plus de 30° de l'axe, inchangé comme prévu : il ne cherche ni la touche ni le corner.
- **Volumes (témoins) :** dégagements de la tête 6,76 → 5,43 par match (- 19,7 %, bande ± 9,2 %), au pied 1,89 → 1,29 (- 31,7 %, bande ± 18,8 %) : attendu, le joueur juge le dégagement à sa vraie portée et compte le contre ; duels aériens + 5,3 % (bande ± 6,5 %).
- **Second ballon au gagnant du duel :** 69,0 → 74,0 % (réel 45,0 %) : objet du `L57c`.
- **Témoins (règle 4, graines 0 à 99) :** buts 6,05 → 5,41 (- 10,6 %, bande ± 10,0 %) ; tirs par équipe 16,92 → 16,23 (- 4,1 %) ; face-à-face 19,51 → 17,63 (- 9,6 %, bande ± 6,5 %). Rejeu : - 2,5 %, - 1,4 % et - 1,7 %, dans leurs bandes. Contre le `L191` (`L57b-batterie2-contre-L191.log`) : buts + 1,3 %, 0 alerte.
- **Déterminisme :** 18 matchs rejoués sans sonde, empreintes 18 sur 18 (`L57b-empreintes2.log`).
- **Non vérifié à l'écran.** Limites : vitesse verticale du ballon reçu négligée (loi du choc horizontale, `L55a`) ; angle de départ toujours 45°.

## Première série (moteur avant correction A1, graines 0 à 99, écartée)

- Tête 25,4 → 16,7 m [15,6 ; 18,0] ; touchée en 0,2 s 26,4 → 0,8 % ; pied 34,5 → 10,8 % [5,0 ; 17,9] : critères déjà tenus (`L57b-apres-sonde-100.log`).
- **Défaut non signalé alors, trouvé par l'expert :** 18 dégagements de la tête sur 604 partaient à vitesse nulle, 12 ensuite touchés par l'adversaire (`L57b-nuls.log`).
- Alerte hors-jeu 4,91 → 4,15 (- 15,5 %, bande ± 12,0 %), non confirmée au rejeu (4,22 → 4,49, + 6,4 %, `L57b-rejeu-batterie.log`).

## Décisions de Fred

- Niveau 2 (DEC-249) : exécution de la tête (vitesse totale, 45°, hauteur du contact, écart de longueur sans gain de force) et contre au pied, appliquées ; critère d'arrêt : seuils du contrat, tenus. Niveau 3 : Heading seul (propriétaire : « Heading seul (Recommandé) »). 
- Niveau 2 (DEC-250, après le refus de l'expert) : dégagement impossible vers l'avant ; appliquée, critère d'arrêt tenu.

## Tests

- 11 tests nouveaux (`tests/test_v2engine_degagement_de_la_tete.py`, 10 fonctions dont une à deux cas ; 4 pour la DEC-250) ; 1 adapté (`tests/test_v2engine_geste_tete.py` : il décrivait le point visé à 30 m pour la tête).
- Suite complète (PC, 23/12/2026, deux parties l'une après l'autre, 8 min 48) : 4 698 passés (4 673 + 25), 5 ignorés, 0 échec (`L57b-suite.txt`) ; 4 687 au `L57a`, + 11.

## Estimation

2 h 15 (développement 40 min, tests 30, mesures et lecture 25, documentation et revue 40), confiance moyenne. Machine à part : environ 45 min.

**Réel : environ 2 h 30** (sur l'horloge, machine déduite), dont 45 min pour l'anomalie A1 et la reprise des mesures ; + 11 %. Machine : environ 2 h, au lieu de 45 min (deux séries complètes, deux rejeux, un banc arrêté par `measure_v2.py`).

## Comments

- 23/12/2026, règle écrite avant le rejeu : alerte de batterie sur les hors-jeu (4,91 → 4,15 par match, - 15,5 %, bande ± 12,0 %, graines 0 à 99). Rejeu du moteur du `L57a` et du candidat sur les graines 100 à 199 ; alerte **confirmée** si la ligne 8 sort de sa bande (max(± 5 %, ± 1,96·SE)) dans le même sens ; dans tous les cas, le propriétaire tranche.
- 23/12/2026, expert, passage 1 : `REJECTED`. A1 (dégagements à vitesse nulle) : corrigée (DEC-250). A2 (puissance et dénominateurs) : contrat complété avant la nouvelle série. A3 (alerte hors-jeu) : soumise au propriétaire, acceptée. A4 (temps réel, départs nuls de la première série) : écrits.
- 23/12/2026, expert, passage 2 : `APPROVED_WITH_RESERVATIONS`. A1 (FOND, ballons laissés descendre puis perdus) : acceptée par le propriétaire le 23/12/2026 (« Accepter A1 (Recommandé) ») ; D-78 rouverte, `L57c` complété. A2 et A3 (RÉDACTION) : statut de la DEC-250, registre des estimations, source des 6 pertes. A4 (facultatif) : vérifié, `mesure_ecart_meilleur_choix.py` écarte les têtes avant de lire l'action.
- 23/12/2026, contrôle qualité : `VALIDÉ` ; clôture validée. Remarque non bloquante, portée par le `L56` : racine carrée de `possession.header_clearance_launch` sans plancher à 0 : tirage extrême (Heading, Composure, Balance et Technique à 11, adversaire à moins de 0,14 m) ; non atteint en match, les corps restant à 0,6 m.
