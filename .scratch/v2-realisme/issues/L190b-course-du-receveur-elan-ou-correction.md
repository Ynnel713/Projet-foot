# L190b: Pourquoi le receveur se rapproche-t-il de l'adversaire pendant la passe : son élan, ou ce qu'il change ensuite ?

**Status:** livré (29/12/2026), validé expert + QC ; suite : règle du receveur validée (DEC-334), codée puis retirée au `L190c`

**Origine :** décision du propriétaire du 29/12/2026, « A », en réponse à la question posée à la clôture du `L190a` (DEC-333) : une dernière mesure courte sur la course du receveur, puis une règle proposée ou le choix du passeur.

**En quoi il consiste :** rien ne change dans le jeu. Pendant que le ballon voyage, notre receveur se rapproche de l'adversaire qui sera le plus proche à la réception, le vrai s'en éloigne (`L190a` : réel − moteur − 2,53 m). On partage ce rapprochement en deux : ce qu'il aurait fait en gardant sa course du moment de la passe (l'**élan**), et le reste, ce qu'il change une fois le ballon parti (la **correction**).

**Classification :** mesure seule (aucun fichier de `v2engine/`). **Critère d'arrêt :** une série, **aucune extension** ; dernier ticket de mesure sur la course du receveur (DEC-256 : `L45a`, `L190a` et celui-ci n'auront gardé aucun code). Aucun code avant la réponse du propriétaire.

**Blocked by :** rien. **Bloque :** la suite du `L190`.

**Hypothèse (DEC-108) :** l'écart vient de la correction : le receveur court au premier point où il peut toucher le ballon (`anticipation.receiving_point`, rôle `RECEVEUR` de `cerveau.py`), sans lire l'adversaire.

**Effet attendu à l'écran, et indicateur qui le mesure (DEC-187) :** aucun pour ce ticket. Si une règle suit : un receveur libre prend le ballon loin du défenseur au lieu d'aller vers lui ; indicateur : rapprochement dû au receveur pendant le vol.

## Contrat, écrit avant toute mesure

Plan de Fred (DEC-333). Seuils d'instrument ; aucun n'est une constante du moteur.

**Déjà vu, à déclarer :** tout le `L190a` (rapprochement dû au receveur, brut : moteur + 1,86 m, réel − 0,68 m ; à passe égale − 2,53 m [− 2,62 ; − 2,45], stable à ± 5 images). Aucun chiffre d'élan ni de correction n'a été lu, ni au moteur ni au réel.

**Population :** celle du `L190a`, sans changement (passes au pied, au sol, du jeu, reçues par un coéquipier de champ), quand l'adversaire le plus proche à la réception était déjà là au départ.

**Mesures**, même fonction au moteur et au réel :
- **Rapprochement R** : part du receveur dans la distance perdue avec cet adversaire, exactement comme au `L190a`.
- **Direction** : à chaque point de son trajet, de sa place au départ à celle de la réception (ligne droite), sens où il se rapproche de l'adversaire, moyenne de sa place au départ et de celle à la réception. Moyenne sur le trajet : son produit par le déplacement redonne R.
- **Élan** : (vitesse au départ × durée du vol) projeté sur cette direction. Vitesse = déplacement des 0,3 s d'avant le départ, lue sur les places des deux côtés, jamais sur la vitesse interne du moteur. La mesure est linéaire en vitesse : le bruit du suivi réel la biaise très peu (contrôleur : − 0,02 m pour 0,1 m de bruit par axe, − 0,08 m pour 0,3 m).
- **Correction** = R − élan. **S** = écart de correction / écart de R (réel − moteur).
- **Axe et travers** (ajoutés après le premier passage du contrôleur) : la correction se partage selon la ligne du ballon, du passeur au départ au receveur à la réception. **En travers**, le receveur doit rejoindre la ligne, où que le ballon passe : la visée le lui impose. **Dans l'axe**, il lui reste un choix, venir ou attendre. **A** et **T** : parts de l'écart de R entier ; élan + A + T = 1, S = A + T.

**À passe égale :** cases de distance passeur-receveur **au départ** (10, 15, 20, 30 m : la course du receveur ne la change pas, défaut relevé au `L190a`), durée du vol (0,7, 1,1, 1,6 s), tiers du terrain ; cases d'au moins 20 passes de chaque côté, poids de nos passes, intervalles par rééchantillonnage des matchs.

| Résultat | Verdict | Suite |
|---|---|---|
| S ≥ 50 %, borne basse > 30 %, dans tous les cas qui votent | **correction** | selon A et T, ci-dessous |
| S < 30 % en borne haute, dans tous les cas qui votent | **élan** | aucun code sur la course ; partie « choix du passeur » du `L190` (juger la place où le ballon sera reçu). Se dit « compatible avec l'élan, à vitesse tenue » ; si S atteint 50 % quand l'élan s'éteint, « non robuste à cette hypothèse ». D-137 reste ouverte dans les deux cas |
| moins de 80 % de nos passes couvertes, ou écart de R pas établi au-delà de 1 m (borne la plus proche de zéro), cas de base | aucun verdict | dette, puis partie « choix » |
| tout le reste | ambigu | dette, sans extension, puis partie « choix » |

Si le verdict est « correction », dans les six cas qui votent (Fred, niveau 2 ; seuils de S) :

| Résultat | Cause nommée | Suite |
|---|---|---|
| A ≥ 50 %, borne basse > 30 % | **course du receveur** | règle du receveur proposée au propriétaire, avec Fred, avant tout code |
| T ≥ 50 %, borne basse > 30 % | **visée de la passe** | présentée au propriétaire ; aucune règle du receveur |
| aucun des deux, ou les deux | part non tranchée | parts présentées, aucune règle, dette, partie « choix » |

Pourquoi la moitié de l'écart entier : le futur code devrait réduire l'écart de moitié (DEC-333), ce qu'il corrige doit donc en porter au moins la moitié.

**Cas qui votent (six) :** base ; vitesse lue sur 0,5 s ; réel décalé de − 2 et + 2 images au départ, puis à la réception.

**Sans vote :** valeurs brutes de l'élan et de la correction des deux côtés ; vitesse au départ, et vitesse vers l'adversaire ; élan et correction projetés vers le passeur (vient-il au ballon ?) ; élan qui s'éteint (vitesse qui décroît, 1 s) ; receveur vu par la caméra sur toute la fenêtre ; ± 5 images ; par tiers ; toutes passes confondues ; adversaire vu par la caméra au départ et à la réception ; **moteur seul** : point visé par la passe, tel que le match l'a tiré (relevé au passage de `pass_launch`, jamais recalculé), par rapport à la place où l'élan menait le receveur, dans l'axe et en travers, et de combien il prend le ballon avant ce point. L'élan qui s'éteint ne vote pas (Fred, contre l'avis du contrôleur) : il ne garde que 43 à 63 % de l'élan, ce qui rendrait le verdict « élan » presque impossible, et sa durée n'a pas d'origine réelle ; il est affiché à côté du verdict.

**Dit d'avance :**
- « Correction » désigne le moment où l'écart naît (après le départ du ballon) ; A et T disent ce qui le porte.
- **A est un majorant du choix du receveur** : une passe dosée derrière sa course l'oblige aussi à ralentir ou à revenir le long de la ligne. A élevé autorise à proposer une règle, il ne la prouve pas. « Visée » dit que la ligne du ballon ne passe pas par sa course, sans départager le dosage, l'écart d'exécution et la vitesse lue à l'instant de la passe.
- L'écart de R sera voisin des − 2,53 m du `L190a`, pas identique : la distance est prise au départ et non à la réception.
- L'adversaire est choisi à la réception : une course au hasard « rapproche » un peu (contrôleur, 8 matchs réels : + 0,08 m pour 2 m de course, + 0,32 m pour 4 m, + 0,71 m pour 6 m), surtout dans la correction. Les deux côtés y sont soumis.
- Un vrai receveur peut partir avant que le ballon parte, parce qu'il voit venir la passe ; le nôtre ne le fait pas. Cette avance compte dans l'élan réel. Les décalages au départ en donnent l'ampleur.
- Garder sa vitesse pendant tout le vol est une référence, pas une prévision : personne ne court ainsi. Elle est la même des deux côtés, mais elle grossit l'écart d'élan dès que les vitesses diffèrent : elle pousse donc vers « élan ». « Élan … non robuste » ne s'annonce pas comme une cause établie.
- « Visée de la passe » n'est pas une erreur du passeur : au réel, le travers contient aussi l'entente entre les deux joueurs, et le point visé n'est lisible que dans le moteur.

**Série :** 36 matchs, vraies notes, graines 13 100 à 13 135 (neuves ; 12 400, prévu d'abord, avait servi au `L106`), GitHub ; 20 matchs réels. **Puissance** : demi-largeurs de S, A et T de 2 à 5 points, part du réel surtout, sans le bruit propre au moteur ; zone ambiguë de S d'environ 0,25 à 0,57.

**Contrôles avant la série :** empreintes identiques avec et sans la sonde ; population et R identiques à ceux du `L190a` ; relecture indépendante depuis les places brutes ; fautes plantées vues par les tests ; chaque verdict atteignable **sur les vraies passes**, avec un écart planté connu ; contrôleur de sonde (DEC-260).

## Validation de la sonde (29/12/2026, avant la série)

`scripts/sonde_course_receveur.py`, `tests/test_sonde_course_receveur.py` (63 tests). `scripts/sonde_espace_receveur.py` : un paramètre ajouté (`collector`), l'écriture des relevés rendue publique ; population et calculs inchangés, ses 67 tests passent.

- **Elle ne change pas le match** : empreintes identiques avec et sans elle (graines 3 et 5, 12 min ; graine 4 dans les tests).
- **Mêmes passes que le `L190a`** : réel, 9 130 passes, dont 9 126 avec un adversaire suivi depuis le départ ; rapprochement identique passe à passe à l'arrondi près (17 matchs comparés rang à rang ; dans les trois autres, une passe de moins, soit trois des quatre écartées). Moteur : mêmes passes, mêmes comptes (graine 4).
- **Relecture indépendante** (direction par différences finies sur 400 points, places brutes) : moteur, 211 passes (graines 3 et 5, 10 min), élan à 0,003 m près, part dans l'axe à 0,03 m près ; réel, 60 passes d'un match, à 0,001 m près.
- **Verdicts atteignables sur les vraies passes** : 2,5 m de rapprochement plantés dans les passes réelles, lues contre elles-mêmes, dont une part connue en correction : 100 % et 60 % donnent « correction », 40 % « ambigu », 20 % et 0 % « élan » ; correction entière dont 100 ou 60 % dans l'axe : « course du receveur » ; 40 ou 0 % : « visée de la passe » ; moitié-moitié : « non tranchée ». S retrouvé à la base à 0,00 près, à 0,07 près dans les cas décalés ; demi-largeur 2 à 5 points ; couverture 0,97 ou plus. La zone ambiguë va d'environ 0,25 à 0,57. Cette part ne compte pas le bruit propre au moteur.
- **73 fautes plantées** : 49 sur la première version (44 vues d'emblée, 5 après l'ajout de tests), puis toutes rejouées avec 24 autres sur l'axe, le travers et le point visé (71 vues, 2 après l'ajout de tests) ; 73 sur 73. À la revue de clôture, 19 de plus sur l'affichage des valeurs (deux tests ajoutés) : 19 sur 19.

**Contrôleur de sonde, passage 1 (29/12/2026) : `À CORRIGER`**, relevés sans reproche, deux défauts dans la conclusion : (1) « correction » mélangeait la course du receveur et la visée du passeur : axe et travers séparés, suites écrites ; (2) « élan » dépend de la vitesse supposée tenue : dit dans l'énoncé du verdict (Fred a refusé d'en faire une condition) ; (3) rédaction : puissance, écart de R voisin et non identique, adversaire deviné, bruit, graines déjà servies : corrigés.

**Passage 2 : `SÉRIE POSSIBLE`** (sonde `28aeb099`) : partage exact, règle codée conforme au ticket, point visé bien celui de la passe lue (194 passes), neutralité, relecture et écart planté rejoués sur d'autres graines.

**Chiffres vus avant la série** : aucune moyenne d'élan ni de correction, ni au moteur ni au réel. Le relevé réel est écrit, non lu ; l'essai ci-dessus compare le réel à lui-même et ne montre que l'écart planté.

## Résultats (29/12/2026, GitHub, moteur `217221a2`, `mesures/L190b-serie.log`)

36 matchs du moteur (37 453 passes lues), 20 réels (9 126). Neuf lots, empreintes des fichiers vérifiées.

**Verdict déclaré : correction, course du receveur**, dans les six cas qui votent.

| Écart réel − moteur, base | Valeur | Part |
|---|---|---|
| Rapprochement dû au receveur (R) | − 2,51 m [− 2,60 ; − 2,42] | 1 |
| Élan | − 1,15 m [− 1,26 ; − 1,06] | 0,46 |
| Correction | − 1,35 m [− 1,41 ; − 1,30] | S 0,54 [0,51 ; 0,57] |
| dont dans l'axe du ballon | − 1,65 m [− 1,70 ; − 1,60] | A 0,66 [0,63 ; 0,68] |
| dont en travers | + 0,30 m (différence des deux) | T − 0,12 [− 0,13 ; − 0,10] |

Les six cas : S de 0,51 à 0,59, A de 0,62 à 0,71, T de − 0,10 à − 0,13, couverture 0,99.

**Sans vote : ce que fait le receveur**

- **Il vient au ballon, le vrai non.** Déplacement vers le passeur pendant le vol : 3,13 m au moteur, − 0,24 m au réel. L'élan n'y est pour rien d'un côté comme de l'autre (− 0,04 et − 0,05 m).
- **La passe vise bien, dans l'axe** : le point visé est à 0,12 m en deçà de la place où l'élan menait le receveur ; il prend le ballon 3,13 m avant ce point. En travers, le point visé tombe à 1,27 m de cette place.
- **Une fois le ballon parti, le vrai ne fuit pas l'adversaire** : correction + 0,25 m vers lui. S'il s'en éloigne (− 0,68 m), c'est par la course qu'il avait déjà (élan − 0,93 m ; le nôtre + 0,15). Au départ de la passe, vitesse vers l'adversaire : + 0,03 m/s au moteur, − 0,68 au réel, pour des vitesses voisines (2,51 et 2,70 m/s).

**Solidité et réserves**

- S passe de justesse : 0,51 dans deux des six cas ; « ambigu » dans trois lectures sans vote (départ + 5 images, réception − 5 images, tiers 1 : S 0,48 à 0,49) ; réception + 5 images, couverture trop basse. A est solide partout : 0,55 à 0,82, borne basse jamais sous 0,53.
- Près de la moitié de l'écart (0,46) est de l'élan : une règle pour le vol n'y toucherait pas.
- A est un majorant du choix du receveur (écrit d'avance). Passes réussies seulement : un vrai receveur qui attend et se fait prendre le ballon n'est pas dans la mesure. Un seul championnat réel.
- La mesure ne dit pas combien d'espace une règle rendrait : le défenseur aurait aussi plus de temps pour arriver.
- « Le vrai receveur vient quand il est menacé » n'est pas mesuré ici : le réel n'est lu qu'en moyenne.

### Suite, soumise au propriétaire (avis de Fred, niveau 3, DEC-334 proposée)

Rien n'est appliqué, aucun ticket créé (DEC-108). Règle proposée : libre, le receveur reste sur sa course et laisse venir le ballon ; menacé, il vient juste assez pour le toucher avant l'adversaire. Elle réviserait la règle du propriétaire du 25/10/2026 (`v2-socle/01` : le point « qu'il atteint le plus tôt ») et ajouterait une lecture d'attribut : bien voir la menace dépend de Vision et d'Anticipation, déjà lues dans la posture du receveur. La piste de la DEC-333, « s'écarter du défenseur », est retirée : le vrai receveur ne le fait pas. Autre choix : garder la règle et passer au choix du passeur.

## Points à vérifier à l'écran

Aucun, le jeu ne change pas.

## Décisions de Fred

DEC-333, amendement (niveau 2, avant la série : partage axe / travers, seuils sur l'écart entier ; élan qui s'éteint sans vote) ; DEC-334 (niveau 3, proposée).

## Estimation

| Poste | Durée |
|---|---|
| Contrat | 10 min |
| Sonde et tests | 40 min |
| Lecture, avis de Fred | 20 min |
| Documentation et clôture | 35 min |
| **Total** | **1 h 45** |

Confiance : moyenne. Hypothèses : sonde du `L190a` réutilisée. Machine à part : série d'environ 10 à 25 min sur GitHub, suite complète d'environ 30 min.

Réestimé à 2 h 15 après le premier passage du contrôleur de sonde. Durée réelle : environ 1 h 15, clôture comprise (− 29 % sur 1 h 45 ; approchée, déduite de l'horloge). Écart : sonde du `L190a` reprise presque entière. Machine : série 11 min environ, suite 27 min 45, en recouvrement.

## Acceptance criteria

- [x] Règles écrites avant la série ; contrôleur de sonde `SÉRIE POSSIBLE`
- [x] Sonde neutre, population du `L190a` retrouvée, relecture indépendante, fautes plantées prises
- [x] Série lue selon la règle, sans extension : correction, course du receveur
- [x] Témoins de la phase : aucun, moteur inchangé
- [x] Suite complète passée : cloud, 29/12/2026, code figé : 5 912 passés, 0 ignoré, 27 min 45 ; attendu 5 849 + 63 = 5 912 ; puis 2 tests ajoutés à la revue (affichage du rapport), fichier rejoué : 5 914
- [x] Aucun code ; suite présentée au propriétaire

## Comments

- 29/12/2026, Claude : moteur inchangé. Chiffres du moteur lus avec la révision `217221a2`, inchangée depuis le `L205` pour `v2engine/`.
- 29/12/2026, passage 1 : expert `APPROVED` (trois remarques facultatives : travers cité « rien » dans D-137 et le tableau, « en moyenne » oublié, lecture d'attribut à dire au propriétaire ; toutes corrigées) ; contrôle qualité `REFUSÉ` : vitesse vers l'adversaire, annoncée au contrat, non affichée ; valeurs brutes et point visé affichés sans test. Corrigé : ligne ajoutée au rapport, deux tests, 19 fautes plantées prises sur 19 ; même relevé relu avec la sonde complétée, toutes les autres lignes identiques, aucune nouvelle série.
- 29/12/2026, passage 2 : expert `APPROVED`, contrôle qualité `VALIDÉ`, clôture `VALIDÉ`. Facultatif, non traité : la vitesse vers l'adversaire suit la direction moyenne du trajet, pas l'instant exact de la passe ; elle divise par la durée sans garde contre zéro. À lire si la DEC-334 est retenue (expert) : la dispersion du déplacement réel vers le passeur, pas seulement sa moyenne ; les passes coupées en même temps que l'espace gagné ; l'élan, 0,46 de l'écart, resterait non traité.
