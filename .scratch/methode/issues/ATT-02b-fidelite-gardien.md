# ATT-02b: Fidélité aux attributs, les sept attributs du gardien entre 60 et 85

**Status:** livré (25/12/2026), validé expert + QC

**Origine :** deuxième des quatre sous-lots d'`ATT-02` (DEC-278). Délégation du propriétaire du 25/12/2026 : « Go l54c puis enchaine automatiquement sur les suivants. Considére que je valide automatiquement toutes les recommandations d'experts donc ne me sollicite pas tant que tu n'auras pas d'infos contraire. »

**En quoi il consiste :** rien ne change dans le jeu. Un gardien fait trop peu de gestes par match pour le juger en match. On prend donc ses vrais gestes (tirs qui lui arrivent, arrêts, relances, ballons libres) et on demande au moteur ce qu'aurait donné le même geste avec une note de 60, puis de 85.

**Classification :** mesure seule. **Critère d'arrêt :** 108 matchs rejoués, 108 de contrôle, une extension de 108 au plus ; rejeu à la vraie note différent du match, sur un seul tir, une seule relance ou un seul ballon libre : arrêt ; contrôle en match établi en sens inverse : verdict suspendu, propriétaire. Aucun ticket pour un attribut non tranché (DEC-108).

**Blocked by :** `ATT-02a`. **Bloque :** `ATT-02c`, porte 3 (`L106`).

## Contrat figé avant toute série (DEC-278, Fred, niveau 3)

**Rejeu.** 108 matchs, vraies notes, sauf Rushing Out posé à 60 chez les deux gardiens (sa première sortie à 85 changerait la suite). À chaque geste, les fonctions du moteur sont rappelées avec la note à 60 puis à 85 : même situation, mêmes tirages, remis en place. Unité : le match. Le rejeu ne voit pas ce que l'adversaire ferait d'un autre gardien, ni la place que le gardien prendrait (Rushing Out règle aussi sa hauteur).

| Attribut | Mesure rejouée, qui vote | Sens | Effet attendu à l'écran | Formule du moteur, 60 puis 85 |
|---|---|---|---|---|
| Reflexes | tirs cadrés arrêtés, part | + | il sort la frappe proche | réaction 0,360 → 0,260 s |
| One on Ones | tirs cadrés arrêtés en face-à-face, part | + | il reste debout et ferme | portée debout 0,873 → 1,085 m |
| Handling | arrêts captés sans être relâchés, part attendue | + | il garde le ballon | 0,240 → 0,367 (tir axial, 30 % de chance de but) |
| Kicking | détour que le long ballon impose au receveur (m) ; **proxy**, indicateur direct : longs ballons gardés par l'équipe | − | l'attaquant a moins à se détourner pour prendre le ballon | écart-type 2,83 → 1,98° |
| Throwing | détour que le ballon lancé impose au partenaire (m) ; **proxy**, indicateur direct : ballon encore à l'équipe 5 s après | − | la relance arrive dans les pieds | écart-type 2,83 → 1,98° |
| Rushing Out (tendance) | ballons libres ou passes adverses à sa portée où il gagne la course, part | libre | il sort balayer devant sa surface | avance demandée 0,450 → 0,200 s |
| Eccentricity (tendance) | tirs non masqués où il part avant le ballon, part | libre | il plonge trop tôt, parfois du mauvais côté | 0,180 → 0,280 |

**Définitions.** *Tir cadré* : tir du jeu qui passe à hauteur du gardien et finirait dans le cadre ; contrés et penalties exclus ; au-dessus de ses mains, il compte comme non arrêté aux deux notes. *Face-à-face* : condition du moteur, relevée à la frappe. *Relance à la main* : ballon en main, au sol, à portée de son bras à 85 ; si elle est hors de portée à 60, il la joue au pied avec Passing, et c'est ce que le rejeu calcule (comptée à part). *Ballon libre* : suite ininterrompue d'instants où le moteur fait courir le gardien contre un attaquant ; seule la première course gagnée compte. *Gardé* : long ballon, premier contrôle ou remise en jeu à son équipe ; 5 s, 0,25 s : réglages d'instrument.

**Kicking et Throwing, précision du 25/12/2026, avant le pilote et toute série (contrôleur de sonde ; Fred, niveau 1).** Mesure qui vote, inchangée : distance entre le point où le ballon arrive et l'endroit où serait le receveur s'il gardait sa vitesse du départ. Elle se lit « détour que la relance impose au receveur », pas « distance vue à l'écran » : en match, il court au ballon et se trouve en moyenne à 1,6 m de la chute. Temps de trajet : celui du ballon joué, en l'air pour Kicking, au sol pour Throwing ; chute réelle si la frappe est bornée.
Enregistrés sans vote : (1) erreur de frappe seule, distance entre le point tiré et le point visé avant l'écart d'exécution ; (2) part due à la course, distance entre ce point visé et le receveur prolongé, qui dépend du dosage, donc de Passing ; (3) pour Throwing, nombre de relances à portée de bras à 85 mais pas à 60. Ils expliquent un « effet dilué » et ne changent aucun verdict.
Essai vu, signalé : 12 longs ballons, 400 tirages chacun : − 20,3 % sur la mesure qui vote, − 46,5 % sur l'erreur seule. Contrôle technique : il ne fixe ni seuil, ni mesure.
Attendu avant la série : l'indicateur direct ne détecte qu'environ 13 à 14 % ; « établi, indicateur direct non tranché » est une issue possible, à rapporter telle quelle à la porte 3, sans changer de mesure.

**Limites.** Le rejeu garde le partenaire choisi en match, alors que le choix d'une passe lit la même note que son exécution : il ne voit pas un gardien à 85 qui relancerait vers un partenaire plus risqué (ajouté à la clôture, réserve A3). Eccentricity règle aussi la sortie inattendue du gardien : le verdict ne porte que sur le départ avant la frappe. Handling, Reflexes et One on Ones : au rejeu, une meilleure note ne peut pas faire pire, un sens inverse ne peut venir que du contrôle en match. L'écart de Handling du tableau est celui d'un tir axial ; sur de vrais arrêts il est plus petit.

**Contrôle en match, sans vote.** 54 graines jouées deux fois (108 matchs) : un gardien noté 85 sur les sept attributs contre un gardien noté 60, rôles inversés, joueurs de champ intacts. Les mêmes gestes, tels que joués. Deux usages : (1) sens inverse établi sur une mesure : le verdict du rejeu est suspendu (tendance : contrôle établi du côté opposé au rejeu) ; (2) indicateur direct de Kicking et de Throwing. Limite : les sept notes bougent ensemble.

**Puissance.** Pilote de 36 matchs rejoués, qui n'affiche que la dispersion, jamais l'effet : écart détectable (8 fois sur 10) à 108 matchs ; 13 % ou moins : une absence pourra se démontrer ; sinon, « absence non démontrable » écrit avant la série.

**Verdicts** : ceux d'`ATT-02a` (visible, établi peu visible, inverse, absence démontrée deux fois, non tranché ; Holm sur les sept, sans vote, un résultat fragile part à l'extension). Kicking et Throwing : « visible » seulement si l'indicateur direct est établi ; imprécis, « établi, indicateur direct non tranché ». L'extension est une seule série de 108 matchs rejoués pour tous les attributs, jugée seule ; elle ne précise pas l'indicateur direct, qui vient du contrôle.

**Cause unique**, première ligne vraie, seulement pour ce qui n'est pas visible : non tranché : trop peu de gestes ; formule qui bouge de moins de 15 % : saturation ; aucun geste changé par la note : mauvais branchement ; des gestes changés, mais pas assez : effet dilué ; sens inverse : inconnue, propriétaire.

**Témoins (règle 4)** : buts ; jamais une cible.

**Ce qu'on fera (DEC-108)** : non visible avec cause « saturation », « mauvais branchement » ou « effet dilué » : lot correcteur nommé à la clôture, dans la phase 3 (gardien) ; absence démontrée : rouge de la porte 3 si rien n'est corrigé d'ici là ; non tranché : propriétaire (DEC-257), sans ticket.

**Graines** : rejeu 2900 à 3007 ; contrôle 3010 à 3063 ; pilote 3070 à 3105 ; extension 3110 à 3217. Aucune trace d'emploi antérieur dans `.scratch` et `docs`.

## Pilote et plan (25/12/2026, PC, 36 matchs rejoués, graines 3070 à 3105, 4,7 min)

Relevés : `mesures/ATT-02b-pilote.log`, `mesures/ATT-02b-plan.json`. Écrit avant la série ; aucun effet lu.

| Attribut | Gestes par match (deux gardiens) | Écart détectable au rejeu, 108 matchs | Absence démontrable | Écart détectable au contrôle en match |
|---|---|---|---|---|
| Reflexes | 13,2 tirs cadrés | 3,6 % | oui | 12,9 % |
| One on Ones | 1,6 face-à-face | 15,9 % | **non** | 62,2 % |
| Handling | 7,4 arrêts | 0,1 % | oui | 17,0 % |
| Kicking | 14,1 longs ballons | 2,3 % | oui | **15,4 %** (indicateur direct) |
| Throwing | 3,8 lancers | 2,4 % | oui | **6,2 %** (indicateur direct) |
| Rushing Out | 64,8 ballons libres | 5,9 % | oui | 21,4 % |
| Eccentricity | 29,0 tirs non masqués | 9,5 % | oui | 42,0 % |

- Au rejeu, quand 85 ne peut que faire mieux, la dispersion vient des gestes changés et grandit avec l'effet : ces écarts détectables ne sont pas neutres.
- Kicking : si les longs ballons gardés bougent de moins de 15 %, l'indicateur direct sortira « non tranché ». One on Ones : absence non démontrable, écrit avant la série.
- Rejeu à la vraie note : 476 tirs sur 476, 646 relances sur 646, 2 331 ballons libres sur 2 331 ; arrêts captés 157, attendus 140,9.
- Chiffres connus : 55,7 % des tirs cadrés arrêtés (68,3 % dans l'ancien relevé, autre moteur, Rushing Out non réglé) ; longs ballons gardés 49,7 % (44,1 et 36,4 %). Même ordre de grandeur.
- Question du propriétaire (« 1.6 face a face par match est ce cohérent ? », 25/12/2026) : 1,6 ne compte que les face-à-face **cadrés** ; 3,04 tirs en face-à-face par match en tout. La même règle appliquée à 1 517 vrais matchs (`mesures/ATT-02b-face-a-face-reel.py`, `.txt`) : 1,65 par match, dont 1,02 cadré. Part des tirs cadrés : 12 % au moteur, 13 % au réel. Le nombre est trop haut comme celui des tirs (calibration, `L80`), la part est juste. StatsBomb n'étiquette pas les mêmes tirs (0,38 en commun). Lecture seule, sans vote.

## Résultat de la série (25/12/2026, PC, 108 matchs rejoués et 108 de contrôle, `mesures/ATT-02b-lecture.log`)

Sonde inchangée pendant la série (`6f4c9fcd`). Rejeu à la vraie note identique au match : 1 429 tirs, 1 889 relances, 7 218 ballons libres. Aucune extension demandée. **Throwing suspendu ; décision reportée par le propriétaire : « Gardons cela pour plus tard » (25/12/2026, à la question : « Veux-tu que je rejoue 216 matchs où seul Throwing change ? »).** Dette D-94, à trancher avant l'ouverture de la phase 3.

| Attribut | À 85 | À 60 | Écart au rejeu [IC 95 %] | Contrôle en match (sept notes ensemble) | Verdict | Plafonne dès |
|---|---|---|---|---|---|---|
| Reflexes | 62,9 % arrêtés | 54,7 % | + 13,9 % [+ 11,5 ; + 16,5] | + 3,1 % [- 6,4 ; + 12,8] | établi, peu visible (sous 15 % au point estimé, l'intervalle contient 15 %) ; effet dilué | 99 |
| One on Ones | 52,9 % arrêtés | 42,4 % | + 22,0 % [+ 13,0 ; + 32,2] | + 0,5 % [- 30,3 ; + 34,0] | **visible** | 98 |
| Handling | 66,0 % captés | 52,8 % | + 22,3 % [+ 22,0 ; + 22,7] | + 18,8 % [+ 6,1 ; + 32,7] | **visible** | 99 |
| Kicking | détour 2,90 m | 4,01 m | - 32,1 % [- 34,0 ; - 30,2] | longs ballons gardés - 8,7 % [- 19,2 ; + 2,4] (direct) | établi, indicateur direct non tranché ; trop peu de gestes | 99 |
| Throwing | détour 3,08 m | 3,29 m | - 6,8 % [- 8,4 ; - 5,1] | relances gardées 5 s **- 4,4 % [- 8,8 ; - 0,2]** (direct), sens inverse | **SUSPENDU**, propriétaire | 99 |
| Rushing Out | 10,2 % | 7,2 % | + 33,6 % [+ 29,0 ; + 38,5] | + 21,2 % [+ 5,4 ; + 37,6] | **visible** | 90 |
| Eccentricity | 20,2 % | 12,9 % | + 44,1 % [+ 39,2 ; + 49,5] | + 53,2 % [+ 34,0 ; + 70,8] | **visible** | 99 |

Témoin, jamais une cible : buts de l'équipe du gardien à 85, 3,05 ; à 60, 2,31.

**Reflexes, le match ne retrouve pas l'effet (réserve A1 de l'expert)** : contrôle + 3,1 % [- 6,4 ; + 12,8], dont la borne haute est sous le + 13,9 % du rejeu, alors que 12,9 % y étaient détectables et que One on Ones était aussi à 85 (écart entre les deux mesures : z environ 2,1, lu après coup). En même temps, le gardien à 85 subit 595 tirs cadrés, celui à 60 en subit 741, environ 20 % de moins. Cause non établie ; hypothèses : le tireur, qui lit les notes du gardien (`shooting.py:806`), renonce à certains tirs ; la sortie du gardien coupe l'action ; les tirs restants seraient alors plus durs. Le verdict du rejeu tient (seul un sens inverse établi le suspend), mais « établi » veut dire ici « sur le même tir ».

**Throwing, exploratoire, calculé après avoir vu le résultat, sans pouvoir de lever la suspension** : 16 pertes sur 213 lancers à 85, 7 sur 206 à 60 (Fisher p = 0,085, lancers comptés comme indépendants) ; graines paires 0,945 contre 0,944, impaires 0,903 contre 0,983 ; gardiens à leurs vraies notes, 24 pertes sur 417 au rejeu. Sept contrôles lus sans correction de famille. Portée du bras écartée comme cause principale : 2 lancers seulement hors de portée à 60, au contrôle comme au rejeu. Hypothèse de plus (réserve A3) : le gardien choisit son partenaire avec la même note que son geste (`possession.py:50`), donc à 85 il peut viser un partenaire plus risqué.

**Faiblesse du contrat, à dire** (calcul de Fred, à la main) : la loi du moteur n'annonce qu'environ 0,5 à 0,9 ballon perdu de moins pour 100 lancers de 60 à 85 ; le contrôle, qui détecte 6,2 % au mieux, ne pouvait pas établir le bon sens.

**Avis de Fred, niveau 3 (25/12/2026, après lecture)** : (1) Throwing suspendu ; proposer au propriétaire un amendement postérieur au résultat, Throwing seul à 85 contre 60, 108 graines, 216 matchs, jugé seul : intervalle entier sous 0, inverse confirmé, propriétaire ; intervalle contenant 0 ou au-dessus et borne basse au-dessus de - 4,4 %, le verdict du rejeu revient ; tout le reste, suspendu, porte 3, pas de troisième série. (2) Reflexes : dette D-95, porteur `L100a1`, aucun ticket. (3) Kicking : dette D-96, rapporté, question inscrite au `L106`. (4) `L106` : contrôle attribut par attribut, règle contre le bruit étendue à One on Ones. Points (2) à (4) appliqués sous la délégation du 25/12/2026 et rapportés au propriétaire ; registre : DEC-279.

## Validation de la sonde

- Neutralité : mi-temps graine 7 (session), graine 11 en rejeu (`3439d23a`) et graine 12 en contrôle (`65d2a7a0`) (contrôleur) : empreintes et scores égaux avec et sans sonde.
- Rejeu à la vraie note : 19 tirs sur 19, 133 ballons libres sur 133 (trois mi-temps) ; captés attendus 1,17 pour 1, 1,72 pour 2, 3,83 pour 3.
- Cas relus par le contrôleur : graine 11, 4 tirs, 3 arrêts, 1 battu, score 0-1 ; graine 12, 10 tirs, 6 arrêts, 4 battus, score 2-2 : les battus égalent les buts (sur ces deux mi-temps seulement ; au contrôle, 614 tirs battus pour environ 579 buts, compte de l'expert, cause non vérifiée).
- Chiffres connus, nommés avant l'ouverture du pilote (`docs/INDICATEURS_V2.md`) : 68,3 % des tirs cadrés arrêtés ; longs ballons du gardien gardés, 44,1 % et 36,4 %. Anciens, définitions voisines : ordre de grandeur, pas un seuil. Seul « joué » est lu dans le pilote, jamais « rejeu », qui contient l'effet.
- Contrôleur de sonde, 25/12/2026 : passage 1 `À CORRIGER` (durée de vol du long ballon, relance rendue au gardien jugée trop tard, puissance du contrôle et validation à écrire), tout corrigé ; passage 2 `SÉRIE POSSIBLE` ; 15 relances sur 15 identiques au moteur, un long ballon intouché tombé à 0,04 m du point calculé.
- « Ancien moteur » : sans objet, aucun fichier de `v2engine/` ne change.

## Décisions de Fred

- 25/12/2026, niveau 1 : la distance au receveur garde seule le vote pour Kicking et Throwing ; erreur de frappe seule et part de la course enregistrées sans vote (texte ci-dessus). Critère d'arrêt : même ballon que le moteur sur toutes les relances ; receveur arrêté, mesure = erreur de frappe à 0,01 m près ; empreinte inchangée. À noter pour un éventuel « effet dilué » : `pass_aim` anticipe la course avec un temps de ballon au sol alors que le long ballon vole.

## Estimation

1 h 45 : analyse 20 min, sonde 35 min, tests 25 min, lecture, documentation et clôture 25 min. Confiance moyenne. Machine : environ 35 min de matchs (252), extension 15 min, suite complète 7 min.

**Réel : environ 1 h 20** (− 24 %), déduit de l'horloge, à dix minutes près : travail mêlé à la clôture d'`ATT-02a`. Machine : pilote 4,7 min, rejeu 13,7 min, contrôle 14,6 min.

## Acceptance criteria

- [x] Aucun fichier de `v2engine/` dans le diff
- [x] Rejeu à la vraie note identique au match sur tous les tirs, toutes les relances et tous les ballons libres ; empreinte inchangée
- [x] Contrôleur de sonde avant le rejeu (DEC-260)
- [x] Droit de conclure à une absence écrit par attribut avant la série
- [x] Sept attributs classés (Throwing : suspendu) ; cause unique et lot correcteur pour chaque attribut non visible, ou propriétaire s'il est non tranché ou suspendu (Kicking, D-96 ; Throwing, D-94)
- [x] Contrôle en match lu ; Throwing suspendu, porté au propriétaire, qui reporte (D-94)
- [x] Note où la formule plafonne écrite par attribut
- [x] Suite complète passée, compte comparé à l'attendu

## Comments

- 25/12/2026, Claude : créé pendant la série d'`ATT-02a` (machine occupée) ; aucune série du gardien avant la fin de celle-ci.

**25/12/2026, clôture, passage 1** (empreinte `3c4115a1`) : expert `APPROVED_WITH_RESERVATIONS`, contrôle qualité `VALIDÉ`. Réserve de fond A1 (le contrôle en match ne retrouve pas Reflexes, à écrire dans la fiche, D-95 et le `L106`), acceptée sous la délégation du propriétaire du 25/12/2026 citée en tête (« Considére que je valide automatiquement toutes les recommandations d'experts ») et rapportée. Réserves de rédaction A2 et A3 corrigées ; facultatifs A4 et A5 faits. Aucun verdict ne change. Tests ajoutés à la demande du contrôle qualité : sens du contrôle des cinq attributs à bon sens, ballon libre à 5 s, résultat fragile.

**25/12/2026, clôture, passage 2** (empreinte `095847ee`) : expert `APPROVED` sans réserve, contrôle qualité `VALIDÉ` ; clôture `VALIDÉ`. Suite complète finale : 5 178 passés, 5 ignorés (PC, `-n 18`). À reposer au propriétaire avant la phase 3 : Throwing (D-94).
