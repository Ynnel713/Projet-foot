# ATT-02c1: Fidélité aux attributs, neuf attributs d'attaque et de contact, mêmes gestes à 60 puis à 85

**Status:** livré (29/12/2026), validé expert + QC

**Origine :** première moitié d'`ATT-02c` (DEC-280, DEC-328), premier lot de la phase 4 (DEC-327). Délégation du propriétaire (DEC-312, 28/12/2026) : « Continue et enchaine les tickets automatiquement jusqu'à indication contraire de ma part. Je valide automatiquement les avis d'experts donc ne me sollicite pas » (redit à 23 h : « Continue et enchaine les tickets tout seul. Je valide automatiquement toutes les recommandations des experts donc ne me sollicite pas jusqu'à nouvel ordre »).

**En quoi il consiste :** rien ne change dans le jeu. À chaque tir, centre, contrôle, tête, tacle subi ou contact d'un vrai match, on rejoue le même geste avec un joueur noté 60, puis noté 85, et on regarde si la différence se voit.

**Classification :** mesure seule. **Critère d'arrêt :** un seul geste rejoué à la vraie note qui diffère du match ; Strength (témoin) non visible ; sens inverse établi au rejeu ou au contrôle, ou cause inconnue ; à 60, un contact qui avance le joueur de 0,6 m aussi souvent qu'il le retarde d'autant ; 324 matchs, 432 avec l'extension. Alors : arrêt, propriétaire. Aucun ticket pour un attribut non tranché (DEC-108).

**Blocked by :** `L204`. **Bloque :** `ATT-02c2`, porte 4 (`L144`).

## Contrat figé avant toute série (DEC-328, Fred, niveau 3)

**Rejeu** : à chaque geste d'un joueur de champ, la fonction du moteur est rappelée avec sa note à 60 puis à 85, un attribut à la fois, même situation et mêmes tirages, remis en place ensuite : le match ne bouge pas. Verdict « à geste égal » : le rejeu ne voit ni les choix, ni ce que le geste change à la suite.

| Attribut | Mesure qui vote | Sens | À l'écran | Formule, 60 puis 85 |
|---|---|---|---|---|
| Finishing | tirs du pied dans la surface, sans les contres : part qui finit au but ; **indicateur direct** : part cadrée | + | il cadre et marque plus sur la même occasion | écart d'angle 10,3° → 8,2° |
| Long Shots | tirs du pied hors de la surface : part cadrée | + | la frappe de loin trouve le cadre | 10,3° → 8,2° |
| Crossing | centres : écart entre la chute et le point voulu (m) ; **proxy**, indicateur direct : part qui retombe à 1 m ou moins du receveur | − | le centre arrive sur le partenaire | écart en direction 2,8° → 2,0° |
| First Touch | contrôles ratés, part des contrôles tentés | − | le ballon lui échappe moins | raté 3 % → 3 % sans pression |
| Technique | ballons reçus à 12 m/s ou plus : part des contrôles orientés | + | il oriente un ballon dur au lieu de l'arrêter | 0,436 → 0,470 à 15 m/s |
| Heading | dégagements de la tête : portée (m) | + | sa tête repousse le ballon plus loin | 23,4 → 25,8 m |
| Jumping Reach | duels aériens gagnés, part | + | il prend le ballon au-dessus de l'adversaire | 0,500 → 0,618 |
| Strength (témoin) | tacles subis où il perd le ballon, part | − | il résiste au tacle | 0,565 → 0,257 face à Tackling 65 |
| Balance | contacts perdus qui lui coûtent **0,6 m ou plus** (une largeur de joueur, 2 × `PLAYER_RADIUS_M`) vers là où il court, une seconde après, part ; **plancher** : au moins 20 cas de moins par match à 85 qu'à 60 | − | après un choc, il ne se retrouve plus un corps derrière | vitesse perdue 22 % → 7 % |

**Attentes écrites avant la série** :
- Technique, Heading et First Touch (ratés) : formule qui bouge de moins de 15 % ; « visible » est peu probable.
- Finishing : le but est le vote le **plus sévère**, pas le plus facile. Tirs plantés par le contrôleur (5 positions, 1 500 tirs chacune, gardien à 70) : + 6,5 à + 15,7 % de buts, + 7,5 à + 20,4 % de cadrés. « Établi, peu visible » ou « non tranché » est donc probable. La DEC-328 supposait l'inverse ; mesure et indicateur direct gardés.
- Crossing : 1 à 5 centres par match, aucun à 1 m ou moins du receveur sur les 8 de l'essai ; « indicateur direct non tranché » est probable.
- Jumping Reach : environ 10 % des duels devraient changer (1 sur 74 à l'essai, à recompter au pilote).
- Balance : 15 % est presque acquis par la formule ; **c'est le plancher de 20 cas qui juge**. Sous lui : « établi, peu visible », effet dilué, sans extension pour ce motif.

**Définitions.** *Tir du pied* : jeu ou coup franc direct, ni tête, ni penalty ; rejoué par le moteur lui-même (`match._execute` puis `_step_ball`) de la frappe à la ligne, gardien et montants compris, sans défenseur pour le contrer. *Point voulu* du centre : où sera le receveur visé, au dosage de cette note. *Contact perdu* : `match._unsettle` ; un accrochage dont les chocs se suivent à moins de 1 s compte une fois, à son premier choc (la règle n'écarte que 3,5 à 6 % des contacts) ; la course suivante est rejouée 1 s avec la cible et l'allure de son premier pas, figées, sans contact puis avec le contact à 60 et à 85. *Duel aérien* : les deux hommes sont jugés, chacun à son tour, mêmes instants de saut. Gardiens exclus partout. 12 m/s : seuil du banc (`HARD_BALL_MPS`) ; 1 m : portée du receveur (`RECEIVER_REACH_M`) ; 1 s : réglage d'instrument.

**Identité exigée** : à la vraie note, chaque geste rejoué redonne celui du match (tir contré : son cadre seul) ; empreinte du match identique avec et sans sonde. Pour Balance, l'identité ne couvre que la vitesse juste après le choc et la touche lâchée, pas la seconde de course. Un tir en vol coupé par la mi-temps, que le match ne finit pas, est compté à part.

**Contrôle en match, sans vote** (leçon de D-94) : Finishing, Strength et Balance, un attribut à la fois ; dix joueurs de champ à 85 contre dix à 60, 36 graines, deux sens, 216 matchs. Finishing : mêmes tirs rejoués à la note jouée. Strength : tacles subis perdus. Balance : part des contacts où il est vraiment 0,6 m ou plus en retard sur sa course libre rejouée. Changements de but et freinages y pèsent bien plus que Balance (environ 0,07 m sur 0,66 m à l'essai) : il vérifie le **sens**, pas l'ampleur. Celui de Finishing ne voit qu'un écart d'environ 20 %. Un sens inverse établi suspend le verdict.

**Verdicts, règles et extension : DEC-278, inchangées** (`ATT-02a`) : visible à 15 % au moins, intervalle à 95 % hors de 0 dans le bon sens ; absence : 13 % détectable au pilote, intervalle dans ± 15 %, deux séries ; une extension au plus (108 matchs neufs, jugée seule) si non tranché, fragile (Holm sur les neuf) ou absence à confirmer. Intervalles par rééchantillonnage des matchs.

**Cause unique** de ce qui n'est pas visible, première ligne vraie : (1) non tranché après l'extension : trop peu de gestes ; (2) sens inverse, indicateur direct compris : inconnue, propriétaire ; (3) formule qui bouge de moins de 15 % : **saturation** si elle ne monte plus à 85, **amplitude étroite** si elle monte encore (ligne ajoutée par DEC-328 ; elle n'autorise pas à élargir la loi : repère réel et accord du propriétaire) ; (4) la note change des gestes : effet dilué ; aucun : mauvais branchement.

**Sans vote** : buts des tirs de loin ; contrôles orientés, tous ballons (First Touch) ; duels d'épaule (Strength) ; Balance : perte et avance moyennes (m), écart de position de 0,6 m ou plus, contacts qui l'avancent de 0,6 m ou plus, touches lâchées du porteur, nombre de contacts ; **Taille**, duels aériens gagnés à taille réelle − 5 cm puis + 5 cm (10 cm valent Jumping Reach 60 → 85). Sortir la Taille du critère de la porte 4 concerne une porte : question au propriétaire, inscrite à la porte 4, pas tranchée ici.

**Ce qu'on fera (DEC-108)** : non visible : lot correcteur nommé à la clôture d'après la cause. Déjà nommés : First Touch `L27`, Long Shots `L32` (retiré, à renommer), Technique `L31`. Non tranché : rapporté tel quel. Visible : base de la porte 4.

**Témoins** : buts des contrôles ; jamais une cible.

**Graines** : pilote 10 000 à 10 035 ; rejeu 10 100 à 10 207 ; extension 10 300 à 10 407 ; contrôles 10 500 à 10 535 (Finishing), 10 540 à 10 575 (Strength), 10 580 à 10 615 (Balance). Aucun emploi antérieur dans `.scratch` et `docs`.

**Limites de Balance** : la mesure ne voit que la course, ni le délai avant d'agir, ni la touche lâchée, ni le geste en déséquilibre. « Peu visible » voudrait dire « sur sa course ». Le plancher dépend du nombre de contacts (950 à 1 250 par match à l'essai), pour lequel aucun repère réel vérifié n'est connu.

## Amendement avant le pilote (28/12/2026, contrôleur de sonde puis Fred, DEC-328)

Mesure d'origine de Balance : terrain perdu moyen (m). Le contrôleur l'a refusée : 6,7 cm d'écart donnaient − 110 %, alors que la même course lue en avance donnait + 4 % ; 38 % des contacts ont une perte négative (il freinait ou courait ailleurs). **Essai vu avant l'amendement** : trois matchs, lus à 0,25 et 0,5 m (47 à 54 cas par match à 60, 0 à 85). 0,6 m et 20 ont été fixés sans avoir été lus ; la validation qui a suivi a montré 19 cas sur la graine 3 : l'issue est incertaine, et ni 0,6 m ni 20 ne changent.

## Validation de la sonde (DEC-185)

- **Neutralité** : graine 3 en rejeu, graine 4 en contrôle Balance, matchs entiers : empreintes égales avec et sans sonde.
- **Identité** : sur ces deux matchs, 77 tirs, 7 centres, 2 615 contrôles, 2 529 orientations, 11 dégagements de la tête, 25 duels aériens, 88 tacles, 47 duels d'épaule, 2 096 contacts, 295 touches du porteur : aucun écart.
- **Comptes de la trace** : 34 tirs suivis pour 34 ; 43 pour 44 (le dernier suit un centre) ; 13 et 12 duels aériens, comme la trace ; 3,2 % de contrôles ratés à 60 pour 3,4 % au `18g`.
- **Cas relus** : dix contacts de la graine 3 à 0,6 m ou plus (116,6 à 2 416,2 s) : un choc chacun, 3,4 à 7,4 m/s au contact, 0,61 à 1,06 m perdus à 60, 0,15 à 0,33 m à 85 ; 1,1 m attendu sans reprise à 5,1 m/s, 0,66 m lu, il réaccélère.
- **Catégories atteintes** : toutes, sauf « centre à 1 m ou moins du receveur », atteinte seulement en scène plantée.
- **« Ancien moteur »** : sans objet, aucun fichier de `v2engine/` ne change.
- **Contrôleur de sonde** : passage 1 `À CORRIGER` (Balance, tir coupé par la mi-temps, relevé perdu à l'arrêt, indicateur direct inverse, contrôle Balance, textes) ; tout corrigé et testé.

### Pilote (28/12/2026, 36 matchs, graines 10 000 à 10 035, GitHub, `mesure/att02c1-pilote`)

- **Une fausse alerte de l'instrument** : un « écart » sur tous les gestes, graine 10 023, 2 081,5 s, touche lâchée (sans vote). Le porteur reçoit deux chocs au même pas ; sa touche lâchée au premier l'est encore au second, que le contrôle lisait comme un effet du second. Le moteur et le rejeu sont d'accord ; la comparaison est corrigée et testée (scène du même pas). Aucune mesure ne change. La graine 10 023 est rejouée avec la sonde corrigée ; les 35 autres matchs n'ont aucun écart et ne sont pas rejoués.
- **Jumping Reach** : 112 duels changés sur 1 043 (10,7 %), comme attendu (environ 10 %).
- Seuls le plan et ce compte ont été lus avant la série.
- **Droit de conclure à une absence, écrit avant la série** (écart détectable à 108 matchs, limite 13 %) :

| Attribut | Gestes par match | Détectable | Absence démontrable |
|---|---|---|---|
| Finishing (cadrés, indicateur direct) | 20,1 | 7,6 % (3,1 %) | oui (oui) |
| Long Shots | 13,6 | 6,7 % | oui |
| Crossing (à portée, indicateur direct) | 6,3 | 3,0 % (29,7 %) | oui (**non**) |
| First Touch | 1 332 | 1,2 % | oui |
| Technique | 33,2 | 1,7 % | oui |
| Heading | 5,3 | 0,9 % | oui |
| Jumping Reach | 29,0 | 3,4 % | oui |
| Strength | 45,3 | 5,1 % | oui |
| Balance | 1 095 | 14,4 % | **non** |

## Résultat (29/12/2026, 108 matchs rejoués et 216 de contrôle, GitHub, sans extension)

Relevés : `.scratch/methode/mesures/ATT-02c1-*` (`ATT-02c1-lecture.log` pour le tableau complet). Contrôleur de sonde : passages 2 et 3 `SÉRIE POSSIBLE` ; aucun changement de la sonde depuis. Rejeu à la vraie note identique au match partout (430 000 contrôles, 380 000 contacts, 11 479 tirs comptés sur les trois séries), aucun arrêt.

| Attribut | 85 | 60 | Écart [IC 95 %] | Verdict | Cause | Porteur |
|---|---|---|---|---|---|---|
| Finishing : buts sur tir du pied dans la surface | 0,285 | 0,257 | + 10,6 % [+ 5,0 ; + 16,3] | établi, peu visible | effet dilué | `v2-modele-de-frappe/01` |
| Long Shots : cadrés hors de la surface | 0,367 | 0,303 | + 19,3 % [+ 15,6 ; + 23,7] | **visible** | — | — |
| Crossing : écart au point voulu (m) | 2,16 | 3,37 | − 43,6 % [− 44,3 ; − 42,9] | **visible** (indicateur direct + 88 %) | — | — |
| First Touch : contrôles ratés | 0,032 | 0,034 | − 8,4 % [− 9,2 ; − 7,5] | établi, peu visible | saturation | `L27` |
| Technique : ballon dur orienté | 0,533 | 0,499 | + 6,5 % [+ 5,5 ; + 7,6] | établi, peu visible | amplitude étroite | `L31` |
| Heading : portée du dégagement (m) | 11,7 | 10,9 | + 7,2 % [+ 6,8 ; + 7,7] | établi, peu visible | amplitude étroite | reprise de la tête au but, à la clôture du `L39` (D-122) |
| Jumping Reach : duels aériens gagnés | 0,617 | 0,511 | + 18,7 % [+ 16,6 ; + 20,7] | **visible** | — | — |
| Strength (témoin) : tacles subis perdus | 0,155 | 0,315 | − 68,3 % [− 73,0 ; − 64,0] | **visible** | — | — |
| Balance : contacts qui coûtent 0,6 m ou plus | 0,000 | 0,022 | − 200 % | **visible**, de peu | — | — |

- **Balance tient à son plancher** : 23,5 cas de moins par match à 85 (intervalle à 95 % [22,4 ; 24,5], calculé après coup sur les 108 matchs, 10 000 rééchantillonnages), pour 20 exigés. L'effet est réel et rare : 24 contacts sur 1 091 par match. Contacts qui l'avancent d'autant à 60 : 0,9 %, contre 2,2 % qui le retardent : pas d'arrêt.
- **Contrôles en match, sans vote** : Strength − 66,2 % [− 77,4 ; − 55,6], confirme ; Balance − 6,1 % [− 7,8 ; − 4,3], bon sens ; Finishing − 5,5 % [− 19,9 ; + 8,4], non tranché, comme annoncé (il ne voit qu'un écart d'environ 20 %) : **l'effet de Finishing n'est donc pas confirmé en match**.
- **Attentes tenues** : Technique, Heading et First Touch peu visibles ; Jumping Reach change 10,6 % des duels. **Démentie** : « indicateur direct non tranché » pour Crossing (il l'est, + 88 %).
- **Sans vote** : First Touch se voit ailleurs que dans les ratés : contrôles orientés + 23,8 % ; Strength à l'épaule + 44,8 % ; touche lâchée après un choc − 70,6 % (Balance) ; buts des tirs de loin + 4,3 % [− 10,8 ; + 19,8] : mieux cadrés, pas plus de buts établis. **Taille** : 10 cm valent + 21,3 % de duels aériens gagnés, soit autant que Jumping Reach entre 60 et 85.
- **Porteurs** : nommés d'après la cause ; aucun ticket créé (DEC-108) ; dette D-130 pour Finishing, Technique et Heading. « Amplitude étroite » n'autorise pas à élargir la loi.
- **Un lot de contrôle sur 54** (Finishing, graines 10 518 et 10 519) coupé à 25 min par une machine GitHub bloquée (les autres : 9 min au plus), relancé tel quel, mêmes graines et même code.
- **Suite complète** : premier passage, 5 échecs sur 5 531 ; deux tests de ce ticket laissaient une fonction du moteur remplacée derrière eux et faussaient des tests voisins (passés seuls). Tests corrigés, contrôle automatique des fuites sur le fichier : aucune ; suite rejouée en entier : **5 531 passés, 0 ignoré** (cloud, 33 min 25). La sonde n'a pas changé.

## Décisions de Fred

- Niveau 3, amendement du 28/12/2026 : Balance, 0,6 m et plancher de 20 cas. Appliqué sous la DEC-312, à dire au propriétaire à la clôture.
- Niveau 3, DEC-328 : méthode, mesures, découpage, cause « amplitude étroite », porteurs. Appliquée sous la DEC-312, sauf la Taille à la porte 4, soumise au propriétaire.

## Estimation

3 h 30 : analyse 30 min, sonde 80 min, tests 45 min, lecture, documentation et clôture 55 min. Confiance moyenne. Machine : pilote environ 15 min, série environ 35 min (GitHub), extension éventuelle 15 min, suite complète environ 25 min.

**Réel : environ 2 h** (approché, heures de l'horloge moins les attentes et le travail avancé sur l'`ATT-02c2`), soit − 43 %. Cause de l'écart : outils de l'`ATT-02a` et de l'`ATT-02b` repris (verdicts, intervalles, plan), aucune extension, lecture directe. Machine : pilote 12 min, série 40 min dont un lot relancé, deux suites complètes (27 et 33 min, la première rejouée pour deux tests à corriger).

## Acceptance criteria

- [x] Aucun fichier de `v2engine/` dans le diff
- [x] Forçage : `with_ratings` pose aussi `acceleration` et `stamina` ; un test par attribut (20) montre que la note posée change ce que lit sa fonction
- [x] Sonde validée sur de vrais matchs (DEC-185) : empreinte inchangée, gestes identiques à la vraie note, cas relus
- [x] Contrôleur de sonde avant le pilote et avant la série (DEC-260)
- [x] Droit de conclure à une absence écrit par attribut avant la série
- [x] Témoin Strength visible
- [x] Neuf attributs classés ; cause unique et lot correcteur pour chaque attribut non visible
- [x] Suite complète passée, compte cité avec la machine

## Comments

- 29/12/2026, contrôle qualité : VALIDÉ. Cinq trous de test non bloquants, à combler à l'`ATT-02c2` : branche extension de `report` ; nombre de chocs au même pas non discriminé ; contrôle Balance sans cas négatif ; sens des lois non testé ; plan sans contrôle de ce qu'il affiche. Borne d'exactement 1 s entre deux chocs non testée.
- 29/12/2026, expert, passage 1 : APPROVED_WITH_RESERVATIONS, empreinte `6702e171`. Trois réserves de rédaction, corrigées : A1 durée réelle (section « Estimation », registre) ; A2 baisse d'angle de Finishing, 20,5 % (D-130) ; A3 Balance à lire avec le nombre de contacts (tableau 7, `L144`). Facultatifs : A4 corrigé ; A5 (intervalle de Balance imprimé par la sonde) reporté à l'`ATT-02c2`.
- 29/12/2026, expert, passage 2 : APPROVED, même empreinte, aucune anomalie.
- 29/12/2026, clôture VALIDÉ.
