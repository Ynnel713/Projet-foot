# L197: Largeur de la forme sans ballon : centraux, puis ballon en couloir

**Status:** livré (25/12/2026), validé expert + QC

**Origine :** dettes D-88 (trous entre défenseurs) et D-39 (équipe qui se tasse). Phase 2, avant la phase 3 par dérogation du propriétaire du 24/12/2026 (« Avant le gardien (Recommandé) », « Un seul ticket (Recommandé) »). Un échec ne bloque pas la phase 3.

**En quoi il consiste :** quand notre équipe défend, ses deux centraux sont trop loin l'un de l'autre, et elle se resserre quand le ballon va sur le côté, alors qu'une vraie équipe s'étire. On essaie deux corrections de la place des joueurs, l'une après l'autre, d'abord en copie.

**Mesures de départ (100 matchs, PC, `9a55a608`)**
- Ballon à 25-40 m : plus grand écart entre défenseurs voisins 14,71 m contre 12,46 au réel (`L54b2a`).
- Équipe entière, défense placée, axe puis couloir : 34,4 puis 31,5 m, contre 30,3 puis 35,7 au réel (`L54b2b`).
- Suivi du côté faible : - 14,6 % à l'image, - 8,0 % positions estimées comprises (`L54b2b`).

**Contrat proposé par Fred (24/12/2026) ; toute valeur et tout seuil non encore validés sont soumis au propriétaire au lancement**

1. **Essai 1, centraux** : 0,75 m de baisse du plus grand écart, borne basse (DEC-272).
   - Sans ballon seulement : `formation._AXIAL_SPACING_M` sert aussi avec ballon ; entrée naturelle : `bloc.ROLE_PLACE_WITHOUT_BALL`.
   - Lire central-central et central-latéral, ballon dans l'axe et hors de l'axe, à composition égale (réserve A1 du `L54b2a`). Attendu écrit d'avance : l'écart central-latéral, déjà trop grand dans l'axe (9,4 m contre 8,0), s'aggrave.
2. **Essai 2, largeur ballon en couloir**, seul contre la même base ; si les deux passent, un troisième passage les cumule. Ne pas toucher la largeur ballon dans l'axe (sens contraire selon la distance).
   - Loi continue : la rentrée du côté opposé reste proportionnelle à l'écart du ballon à l'axe ; une seule valeur remplace `bloc.SLIDE_FAR_TUCK` (0,5, sans repère réel cité).
   - Valeur tirée de la courbe réelle (distance à l'axe du joueur le plus excentré de chaque côté, selon la place du ballon), ajustée sur 10 matchs SkillCorner, vérifiée sur les 10 autres et Metrica ; écrite avant l'essai, sans balayage.
   - Si l'élargissement réel vient surtout du côté du ballon : pas d'essai 2, retour au propriétaire.
   - D-16 (garde à 1 m de l'axe) relue : combien de fois agit-elle encore ?
   - Critère proposé, 36 matchs appariés, graines neuves, ballon à 25-40 m, défense placée : retenu si la variation axe -> couloir est au-dessus de 0 en borne basse ; écarté si la borne haute est sous 0 ; entre les deux, propriétaire.
   - Gardes proposées, toutes exigées : suivi du côté faible au-dessus de - 20 % du réel sur les deux lectures SkillCorner (moins rentrer ce côté le fait aussi moins bouger : estimation de Fred, 0,23, soit - 24 à - 28 %) ; largeur en couloir au plus 36,2 m ; trous de plus de 18 m sans hausse ; largeur à 40-70 m qui ne s'éloigne pas du réel.
3. **Interdits** : marge, zone, position forcée, réglage par poste sans repère réel, glissement augmenté du côté du ballon pour compenser des joueurs en retard.

**Témoins :** attaquant seul en couloir (82,5 % contre 51,6 %), suivi du côté fort, demi-tours, défenseur qui traîne (D-87), marqueurs en retard (D-73, base 28,2 %), hors-jeu, buts, tirs, face-à-face ; batterie de non-dégradation et tableau de bord d'effet écran.

## Lancement (24/12/2026) : table de faisabilité avant tout essai

**Instrument :** `scripts/sonde_largeur.py`. Réel : 20 matchs SkillCorner, 2 Metrica. Moteur inchangé : 18 matchs, graines 0 à 17 (déjà vues). Relevés : `mesures/L197-controle-18.log`, `L197-valeurs.log`.

**Essai 1, centraux**
- Première valeur de Claude, 3,0 m par central : écartée, elle comparait des places à des joueurs (Fred ; même erreur que dans DEC-272).
- Valeur retenue : (excès central-central moins excès central-latéral) / 3, joueurs contre joueurs, quatre cases à poids égal : 1,48 m sur 10 matchs réels, 1,60 m sur les 10 autres.
- Gain à positions inchangées, comme si les joueurs suivaient entièrement leur place, ballon à 25-40 m : 0,61 m [0,44 ; 0,76] à 1,5 m par central, pour 0,75 m exigés en borne basse. Dans l'axe 0,19 m [- 0,04 ; 0,44], hors de l'axe 0,97 m [0,85 ; 1,06].
- Ce n'est pas une borne stricte. Dans l'axe, 0,19 m mêle - 0,20 m (deux centraux : le trou passe sur les côtés) et + 1,02 m (trois centraux) ; là où le gain est négatif, suivre sa place à moitié ferait mieux que la suivre entièrement. Cette case comptée à zéro : 0,67 m [0,54 ; 0,80] (contrôle de sonde).
- À 2,8 m par central (les 3,0 m écartés, à l'échelle de la forme), 0,92 m [0,60 ; 1,24] : **descriptif, ne décide rien**. Valeur écartée pour une autre raison : elle mettrait les deux centraux à environ 3 m l'un de l'autre dans l'axe près du but, contre 6,9 m au réel (calcul de Fred).
- Non pris en compte : l'intensité du style multiplie ce décalage (0,625 à 1,5 ; vaut 1 pour les centraux lus au premier pas des affiches du championnat).

**Essai 2, largeur ballon en couloir** : clause d'arrêt remplie. À 25-40 m, de l'axe au couloir, le côté du ballon s'élargit de 9,63 m au réel et le côté opposé rentre de 4,32 m.
- La clause regarde d'où vient l'élargissement réel, pas d'où vient notre défaut.
- **Première lecture, corrigée après la revue de l'expert (réserve A1)** : « défaut partagé », « côté ballon, places bonnes, joueurs en retard ». Elle comparait des moyennes de couloir alors que le vrai ballon est bien plus près de la touche que le nôtre. Lecture à distance égale du ballon : « Comments ».
- Côté opposé, les places rentrent de 0,59 m par mètre d'écart du ballon contre 0,19 (25-40 m) et 0,27 (40-70 m) au réel : la rentrée supplémentaire (`SLIDE_FAR_TUCK`, 0,5) n'a aucun appui réel, la valeur tirée du réel est 0.
- D-16 : la garde pose 2,2 % des places à 1 m de l'axe (minimum : les places déjà plus près de l'axe, que la garde retient aussi, ne sont pas comptées).

**Décision (DEC-275, niveau 3 ; propriétaire, 24/12/2026 : « Attendre (Recommandé) »)** : aucun essai, aucun code.

**Ordre des faits :** le relevé réel et les 18 matchs ont été joués avant le contrôle de sonde, comme contrôle technique ; la décision du propriétaire s'appuie sur eux. D'où la confirmation ci-dessous.

**Confirmation, règle écrite avant la série :** 36 matchs, graines 400 à 435, jamais jouées ; moteur inchangé ; ballon à 25-40 m, toutes lignes, 1,5 m par central.
- Moyenne sous 0,75 m : clôture confirmée.
- Moyenne à 0,75 m ou plus : retour au propriétaire, la décision reposant sur ce chiffre.
- Rapportés sans décider : 2,8 m, lignes à deux et à trois centraux, 40-70 m.
- Demi-largeur attendue : environ 0,11 m.

**Contrôle de sonde (25/12/2026) : À CORRIGER**, cinq points de texte, aucun défaut de code ni de calcul (20 000 lignes recalculées à part, 0 désaccord ; empreintes égales à celles du `L54b2b`, 18 sur 18). Les cinq sont corrigés ci-dessus et DEC-275 est inscrite au registre ; pas de second passage exigé.

**Classification :** systémique ; livré en mesure seule (aucun fichier de `v2engine/`). **Critère d'arrêt :** essai 1 sous 0,75 m, ou essai 2 non retenu, ou garde rompue : aucun code pour cet essai, pas de second jeu de valeurs, dette à la porte 3 (`L106`).

**Blocked by :** `L54b2b`. **Bloque :** lot « cible du marqueur » (D-87), `L54c`, phase 3.

## Estimation

Analyse et courbe réelle 35 min, essais en copie et code 50 min, tests 25 min, lecture et vérifications 30 min, clôture 40 min, total **3 h**, confiance moyenne ; hypothèse : sondes du `L54b2a` et du `L54b2b` réutilisées telles quelles. Machine : trois essais de 36 matchs, puis séries avant et après de 100 matchs et suite, environ 1 h 30.

## Acceptance criteria

- [x] Seuils, valeurs et gardes soumis au propriétaire avant tout essai : il a choisi de n'en jouer aucun (DEC-275)
- [ ] Essai 1 et essai 2 joués séparément, critères appliqués : **non joués** (DEC-275), gain calculé et confirmé sur 36 matchs
- [x] Sans objet, aucun essai retenu. Si un essai est retenu : code, tests, registre des couches et des constantes, série de 100 matchs, batterie, effet écran
- [x] D-39, D-88, D-16 mises à jour dans `docs/DETTES.md`
- [x] Déterminisme, suite complète, durée réelle relevée

## Décisions de Fred

- DEC-275 (niveau 3, validée par le propriétaire). Premier avis (essai à 1,6 m dans la table, seuil de 0,75 m) retiré par Fred une fois le gain possible calculé.
- Avis du 25/12/2026 sur les réserves A1 et A2 (niveau 3) : accepter A1 et préciser DEC-275 ; maintenir « Attendre » malgré A2. Suivi par le propriétaire.

## Comments

**Résultats (25/12/2026, PC)** : 36 matchs, graines 400 à 435, moteur inchangé (`mesures/L197-confirmation.log`, `L197-confirmation-courbe.log`).

Gain sur le plus grand trou entre voisins, à positions inchangées, 1,5 m par central :

| Ballon | Toutes lignes | Deux centraux | Trois centraux |
|---|---|---|---|
| **25-40 m, tout (décide)** | **0,64 m [0,52 ; 0,76]** | 0,44 [0,32 ; 0,58] | 1,00 [0,95 ; 1,05] |
| 25-40 m, axe | 0,26 [0,09 ; 0,45] | - 0,17 [- 0,26 ; - 0,08] | 1,03 [0,96 ; 1,10] |
| 25-40 m, hors de l'axe | 0,99 [0,91 ; 1,07] | 1,00 [0,88 ; 1,12] | 0,98 [0,92 ; 1,03] |
| 40-70 m, tout | 1,08 [1,02 ; 1,15] | 1,05 [0,96 ; 1,14] | 1,15 [1,10 ; 1,19] |

1. **Règle appliquée : moyenne 0,64 m, sous 0,75 m : clôture confirmée.**
2. **À 2,8 m par central (descriptif)** : 0,97 m [0,75 ; 1,20], tout juste au seuil, avant ce que les joueurs en reprennent. Le gain vient des lignes à trois centraux (1,84 m [1,73 ; 1,93]) ; à deux centraux dans l'axe, le trou grandit de 0,50 m [0,39 ; 0,62].
3. **Pour le futur lot** : lignes à deux et à trois centraux à traiter séparément, une seule valeur ne convient pas aux deux.
4. D-16 : 2,2 % des places posées à 1 m de l'axe, un minimum.

**Largeur à distance égale du ballon (réserve A1 ; relecture des mêmes relevés, aucune série ; `mesures/L197-poids.log`)** : ballon à 25-40 m, défense placée, 36 matchs, chaque pas de 5 m avec le même poids au moteur et au réel.

| | Poids du réel | Poids du moteur | Sans égaliser (première lecture) |
|---|---|---|---|
| Variation manquante des joueurs, côté ballon | **2,01 m [1,29 ; 2,78]** | 2,94 [2,20 ; 3,74] | 4,24 [3,52 ; 4,99] |
| Variation manquante des joueurs, côté opposé | **5,59 m [4,75 ; 6,32]** | 4,55 [3,70 ; 5,35] | 4,06 [3,20 ; 4,80] |
| En couloir, joueurs, côté ballon | - 0,06 m [- 0,49 ; 0,31] | - 0,94 [- 1,38 ; - 0,55] | - 2,32 [- 2,77 ; - 1,90] |
| En couloir, places, côté ballon | + 2,36 m [2,00 ; 2,67] | + 2,08 [1,69 ; 2,40] | + 0,70 [0,31 ; 1,04] |
| En couloir, joueurs, côté opposé | - 3,32 m [- 3,93 ; - 2,78] | - 2,27 [- 2,93 ; - 1,70] | - 1,73 [- 2,35 ; - 1,19] |

- Côté ballon, nos joueurs sont presque à la bonne largeur en couloir ; ils sont surtout trop larges ballon dans l'axe. Leurs places dépassent les vrais joueurs d'environ 2,4 m : places contre joueurs, donc pas une valeur de correction (Fred).
- Côté opposé, ils rentrent trop. C'est le plus gros du défaut D-39, qui reste réel.
- À 40-70 m (sans décider), côté ballon en couloir : joueurs trop étroits (- 0,81 m [- 1,13 ; - 0,50]), places trop larges (+ 1,19 m [0,92 ; 1,47]) : une part de retard des joueurs existe là, à lire au lot « aller au bout de sa course ».
- Les vrais joueurs se resserrent près du but, à distance égale du ballon, de 1,29 m [0,95 ; 1,58] côté ballon et 2,33 m [2,05 ; 2,62] côté opposé (ballon dans l'axe : 2,43 et 3,57 m), et non « environ 3 m par côté ».

**Gain des centraux si le ballon était dans l'axe aussi souvent qu'au réel (réserve A2, descriptif)** : 15,4 % des instants contre 47,6 % au moteur ; gain 0,88 m [0,79 ; 0,96], au-dessus de 0,75 m. Le critère écrit avant la série (répartition du moteur, 0,64 m) n'est pas modifié ; à recalculer à la reprise.

**Limites** : gain calculé à positions inchangées, pas mesuré en jeu, et dépendant de la part du temps où le ballon est dans l'axe ; matchs réels d'une seule source principale, deux de contrôle ; positions réelles estimées hors de l'image pour la courbe (les paires de défenseurs ne prennent que des joueurs vus) ; effet du style non compté ; valeurs du réel comparées au moteur sur les 18 matchs du contrôle.

**Déterminisme** : 18 matchs (graines 0 à 17) joués deux fois, empreintes égales 18 sur 18, et égales à celles du `L54b2b`.

**Tests** : 20 dans `tests/test_sonde_largeur.py` (16 au premier passage) ; sept défauts injectés dans la sonde, sept détectés ; suite complète 5 002 passés, 5 ignorés (NLG) (PC, `-n 18`, 6 min 12 ; 4 982 attendus + 20).

**Durée réelle** : environ 1 h 25 pour 3 h estimées (- 53 %), temps machine compris : ni essai, ni code, ni séries de 100 matchs, et lecteurs du `L54b2b` réutilisés ; second passage de revue environ 30 min ; lu sur l'horloge. Machine : environ 30 min (deux contrôles, confirmation, deux suites).

**Passage 1 (25/12/2026)** : expert `APPROVED_WITH_RESERVATIONS`, contrôle qualité `REFUSÉ`.
- A1 [FOND], partage de D-39 par côté faussé par la place du ballon : recalculée, exacte. **Acceptée par le propriétaire le 25/12/2026 : « Accepter (Recommandé) »** (largeur des deux côtés dans un même lot).
- A2 [FOND], gain au-dessus du seuil à la répartition réelle du ballon : recalculée, exacte. **Propriétaire, 25/12/2026 : « Maintenir Attendre (Recommandé) »**.
- A3 [RÉDACTION], « au mieux » et lectures non jouées dans D-09 et D-84 : corrigées. A4 (facultatif) : libellé corrigé ; test chiffré de `compare` à écrire avant son premier usage.
- Contrôle qualité : la lecture qui décide n'était pas testée de bout en bout, et le test de non-modification du match passait avec une sonde non installée : quatre tests ajoutés.

**Passage 2 (25/12/2026)** : contrôle qualité `VALIDÉ` ; expert `APPROVED_WITH_RESERVATIONS`, une réserve [RÉDACTION] : la garde de l'axe « agit sur 2,2 % des places » était un minimum. Corrigée ici et dans D-16.

**Passage 3 (25/12/2026)** : expert `APPROVED`, aucune réserve. Au futur lot : relire la garde de l'axe en comptant aussi les places retenues à moins de 1 m. Clôture `VALIDÉ`.
