# L187b: Gêne = temps d'arrivée, étape 2 : le code

**Status:** livré (26/12/2026), validé expert + QC ; clos sans correction, code retiré (DEC-293) ; phase 3, après le `L187a`

**Autorisation :** délégation du propriétaire du 26/12/2026 : « Finis ce ticket puis enchaine automatiquement sur les tickets suivants logiques. Je valide systématiquement les recommandations des experts donc ne me sollicite pas tant que je ne reprends pas le contrôle ». Avis de Fred de niveau 3 (DEC-290 à DEC-292) appliqués à ce titre.

**Origine :** `L187` (DEC-200, D-48). `L187a` : à distance égale, un adversaire qui se rapproche vite n'écarte pas plus la passe qu'un adversaire qui se rapproche lentement ou s'éloigne (+ 0,2 %) ; sous la loi en temps d'arrivée, + 16,4 %.

**Ce que fera le joueur :** un défenseur qui fonce sur le joueur en train de passer, de contrôler ou de conduire le gêne davantage qu'un défenseur arrêté ou qui recule à la même distance.

**Ce qui se verra** (prévu au `L187a`, à jeu inchangé) : le receveur chargé joue environ 0,17 s plus tôt et rate un peu plus de contrôles (3,84 -> 4,04 %) ; le porteur perd un peu moins de ballons en conduite (− 6,7 %) ; la passe garde son niveau moyen.

**Classification :** systémique (la gêne est lue par le contrôle, la réception, la passe, la conduite, les décisions, les remises en jeu et le regard) ; fusion après la porte 3 (`L106`).

**Critère d'arrêt :** essai d'allure hors critère : pas de série, propriétaire. K1 ou K2 manqué, ou garde confirmée hors bande au rejeu : retrait, propriétaire ; pas de seconde version, ni coefficient, ni lissage.

## La loi (DEC-290)

- Gêne = max(0 ; 1 − plus petite distance équivalente / 5 m) ; forme et rayon inchangés.
- À 1 m ou moins (`portee.LEG_REACH_M`) : distance réelle.
- Au-delà : T = premier instant où un corps de référence (note 55 en Pace, Acceleration et Agility), parti de la place et de l'élan réels de l'adversaire, est à 1 m du joueur en mouvement. Distance équivalente = 1 m + ce que ce corps couvre en T, parti arrêté.
- Un adversaire planté garde la gêne d'aujourd'hui. Aucun attribut lu : la note 55 est celle de la courbe commune, pas une note de joueur. Aucune constante nouvelle.
- Tir hors de la loi (`shooting.shot_pressure`), DEC-292.
- **Risque connu : saut à 1 m** (réserve A2 de l'expert au `L187a`, acceptée par délégation). À 1 m, la gêne vaut 0,80 quel que soit l'élan ; juste au-delà, un adversaire qui s'éloigne, ou que le porteur vient de dépasser, compte beaucoup moins (0,36 s'il s'éloigne à 3 m/s, 0 à 5 m/s). Ni lissage, ni marge : deux scènes, et la part des inversions de l'allure nées d'un franchissement de 1 m, rapportée à l'essai et en série.

## Étapes

1. `movement.time_to_meet_s` généralisée (portée, corps de référence, arrêt de la recherche au temps où la gêne est nulle), **sans** toucher à la gêne : empreintes identiques au moteur du `L164d`.
2. `possession.pressure` branchée. Copie en distance dans `scripts/v2_indicators.py` pour les seules classes « conduite libre » et « conduite serrée ». Journal des décisions (`match.py`) : reste en distance, c'est un compte d'adversaires à 5 m.
3. Essai d'allure, puis série.

## Critères (écrits avant le code)

**Scènes** (gêne à 0,01 près, valeurs du `L187a`) : planté à 1, 2, 3, 4 m = gêne d'aujourd'hui ; lancé vers le joueur : plus ; lancé à l'opposé : moins ; joueur qui fuit : moins ; joueur qui vient : plus ; adversaire à 1 m ou moins : distance seule ; au-delà de la portée utile : 0 ; joueur arrêté ou presque arrêté : même gêne (continuité) ; plusieurs adversaires : le plus gênant compte ; saut connu à 1 m : adversaire qui s'éloigne, puis joueur qui le dépasse, de part et d'autre.

**Égalité avec la sonde** : 0,005 de gêne au plus, loin des lignes ; écart près des lignes rapporté.

**Essai d'allure** (graines 200 à 205, avant et après) : inversions de la **vitesse réelle** du porteur d'au moins 0,5 m/s, par minute de conduite. Hausse au-delà de + 5 % dont l'intervalle à 95 % exclut 0 : pas de série, propriétaire.

**Série** (graines 0 à 99, moteur du `L164d` contre moteur modifié) :

| Critère | Condition |
|---|---|
| **K1**, contrôle | contraste d'élan de la chance de rater, calculée au geste dans chaque moteur, net du moteur d'avant : borne basse d'au moins + 7,0 % (moitié de + 14,0) |
| **K2**, passe | même lecture sur l'écart de direction : borne basse d'au moins + 8,1 % (moitié de + 16,2) |
| **G1**, allure | inversions de la vitesse réelle d'au moins 0,5 m/s : dans la bande DEC-155 |
| **G2**, relais du `L164d` | relais au contact du presseur et reprises en 2 s : pas de hausse hors bande |
| **G3**, grappes | temps en grappe (`l23c_sonde_melees.py`) : pas de hausse hors bande |
| **G4** | batterie des 12, gardes des dettes (centraux au plus 435 m, milieux défensifs au plus 714,8 m), `ECRAN-01` |

- Contraste : même définition qu'au `L187a` (tranches de 1 m de 1 à 5 m, tiers des vitesses de rapprochement, tirages par match). Issues réellement tirées : rapportées, sans décision.
- Garde hors bande : rejeu sur 100 à 199 (l'ancien moteur aussi pour G1, G2, G3 et `ECRAN-01` ; seul le banc existe) ; confirmée : retrait proposé, le propriétaire tranche.
- **Rapportés sans décision** : part des passes en une touche (la gêne du receveur l'augmente), D-82 et D-76, réussite des passes devant un adversaire lancé contre le réel (− 1,1 point [− 2,9 ; + 1,0] ; au-delà de − 2,9 : signalé), buts, tirs et face-à-face, D-46 (dépassement du porteur), durée d'un match (+ 5 % au plus attendu).

## Essai et série (écrit avant la série)

**Étape 1** : généralisation seule, six matchs (graines 0 à 5), empreintes 6 sur 6 contre `L164d-empreintes-0-99.json`.

**Essai d'allure** (graines 200 à 205, PC, `L187b-essai-g200-205.log`) : 17,7 -> 18,2 inversions par minute de conduite (+ 0,5 ± 1,6) : **série autorisée**. Dans la demi-seconde qui suit un franchissement de 1 m : 7,2 -> 7,2. Six matchs : une hausse de moins de 9 % ne se verrait pas ; G1 la jugera à 100 matchs. Vu aussi, sans amender aucun critère : passes en une touche + 14 %, pas de conduite + 17 %, gêne du porteur en conduite − 20 %.

**Séries** (graines 0 à 99, 18 processus, copie figée `C:\simulafoot-series\L187b`, sha256 de `v2engine/` relevé avant et après) :

| Sonde | Lit | Base (moteur du `L164d`) |
|---|---|---|
| `l187b_sonde.py jouer 100`, deux moteurs | K1, K2, G1, niveaux, réussite des passes | rejouée (`L187-base`), empreintes contre `L164d-empreintes-0-99.json` |
| `l164d_essai.py jouer aucune 100` | G2 | `L164d-serie-apres-100.pkl.gz` |
| `l23c_sonde_melees.py 100` | G3 | `L187a-grappes-100.json` |
| `bench_series` 100 | G4 : batterie, gardes, témoins, D-76, D-82, durée | `L164d-banc-100.json` |
| `scripts.tableau_ecran jouer 100` | G4 : `ECRAN-01` | `L164d-ecran-100.json` |

- **Même jeu** : la sonde du `L187b` écrit les empreintes du moteur modifié ; les sondes G2 et G3 s'y comparent.
- **K1 et K2 au geste** : la gêne et l'issue sont celles du moteur qui joue, relevées sans tirage ; le net est le rapport des contrastes des deux séries. Les situations diffèrent d'un moteur à l'autre (matchs divergents) : c'est l'effet dans le jeu, pas à jeu inchangé.
- **Issues tirées** (contrôle raté ou non ; angle de la passe jouée) : même contraste, sans décision ; au contrôle, environ ± 13 points sur le net, donc peu puissant.
- **Commande de G3** : la copie de `l23c_sonde_melees.py` qui se trouve dans `C:\simulafoot-series\L187b` (la sonde joue le moteur du dossier où elle est).
- **Lecture de G2 et G3** : `l187b_gardes.py`, hausse seulement ; G3 : moyenne des parts par match.
- **G2** : `relais au contact` (délogé à 2 m ou moins, 5,5) et `reprises en 2 s ou moins` (20,0), bande max(± 5 %, ± 1,96·SE appariée), hausse seulement.
- **G3** : part du temps en grappe (7,12 %), même bande, hausse seulement.
- **Réussite des passes** : première prise de balle suivante par un partenaire, passes au pied des joueurs de champ, remises en jeu servies à un partenaire comprises (le réel ne compte que des passes en jeu) ; même comparaison que `l187a_reel.py`.
- **Dérive** : batterie lue aussi contre la porte 1 (`L142-cand-banc-100.json`), sans match de plus.
- **« Après un franchissement de 1 m »** : seul l'écart avant/après se lit ; la part vaut déjà 41 % dans l'ancien moteur, qui n'a pas de saut.
- **Puissance à 100 matchs** (contrôleur de sonde ; K1 et K2 extrapolés de six matchs, G2 et G3 sur la dispersion des séries de base) :

| Critère | Demi-intervalle attendu | Lecture |
|---|---|---|
| K1 | ± 3,4 points | net attendu + 14, seuil 7,0 : assez puissant |
| K2 | ± 0,2 point | seuil 8,1 : assez puissant |
| G1 | ± 0,4 (2,2 %) | bande de 5 % (± 0,9) |
| G2, relais au contact | ± 0,7 au plus (13 % de 5,5) | une hausse plus faible ne se verra pas |
| G2, reprises en 2 s | ± 1,7 au plus (8,5 % de 20,0) | de même |
| G3 | ± 2,4 % au plus | bande de 5 % |

- **Contrôle de sonde** : `À CORRIGER` (trois points : issues tirées absentes, commande de G3, puissance non écrite), traités. Neutralité montrée par le contrôleur sur le moteur modifié (graine 200, quatre fois la même empreinte : sans sonde, `l187b_sonde`, `l164d_essai`, `l23c`) ; inversions recomptées par un autre algorithme : 102 contre 101 (contrôle de session, non archivé, comme la quadruple empreinte).
- D-46 : contraste du dépassement avec et sans soutien, non relevé (la sonde du `L20b` visait un moteur antérieur) ; laissé à son porteur, dit au rapport.

### Résultats de la série (graines 0 à 99, PC, 26/12/2026)

Même `v2engine/` avant et après (`d5fb9f0253403c0c`) ; base : empreintes 100 sur 100 contre le `L164d`. `L187b-lecture.log`, `L187b-batterie.log`, `L187b-batterie-porte1.log`.

| Critère | Avant -> après | Lecture |
|---|---|---|
| **K1**, contrôle | contraste d'élan − 6,8 % -> + 8,4 %, net + 16,3 [+ 13,5 ; + 19,1] | **tenu** (seuil 7,0) |
| **K2**, passe | + 0,2 % -> + 17,3 %, net + 17,1 [+ 16,7 ; + 17,6] | **tenu** (seuil 8,1) |
| **G1**, allure | 16,01 -> 17,07 inversions par minute (+ 6,6 % ; + 1,06 ± 0,46), bande ± 0,80 | **hors bande** : rejeu |
| **G4**, batterie, clé 7 | tirs de l'adversaire dans les 15 s d'une perte 7,46 -> 8,77 (+ 17,6 %, bande 10,6 %) | **alerte** : rejeu |
| **G4**, batterie, clé 12 | face-à-face 17,82 -> 20,52 par match (+ 15,2 %, bande 8,1 %) | **alerte** : rejeu |
| **G4**, dette des centraux | 447,6 m de course rapide, plafond 435 m | **dépassé** : rejeu |
| **G4**, dette des milieux défensifs | 731,4 m, plafond 714,8 m | **dépassé** : rejeu |
| **G2**, relais au contact, reprises en 2 s | 5,48 -> 5,15 ; 19,96 -> 20,75 (+ 4,0 %, bande 7,2 %) | tenu |
| **G3**, temps en grappe | 7,12 -> 6,37 % (− 10,5 %) | tenu, mieux |
| **G4**, `ECRAN-01`, course inutile après une passe | 1 565 -> 1 695 m par match (+ 8,3 %, bande 5 %) | **hors bande** : rejeu |
| **G4**, `ECRAN-01`, attaquant seul | 19,90 -> 20,89 % (+ 0,99, bande 0,99) | à la limite, dans la bande |
| **G4**, autres clés et ballons libres | dans leur bande | tenu |

- Part des inversions dans la demi-seconde après un franchissement de 1 m : 6,37 -> 6,81 (+ 0,44 ± 0,29), soit moins de la moitié de la hausse.
- Contre la porte 1 : deux alertes, déjà présentes au `L164d` et un peu réduites (pressings suivis d'une récupération − 23,5 % -> − 21,5 % ; part de course rapide − 9,1 % -> − 6,1 %).
- Rapportés sans décision : passes en une touche 16,6 -> 19,2 % ; contrôles ratés 3,91 -> 4,15 % ; pas de conduite + 9,9 % ; réussite des passes, adversaire rapide moins lent, − 0,8 -> − 1,5 point, changement non retrouvé au rejeu (− 1,5 -> − 1,4) ; réel − 1,1.
- **Issues réellement tirées**, sans décision : contrôle, net + 17,1 [+ 1,8 ; + 33,9], puis + 17,9 [+ 3,4 ; + 33,4], cohérent avec K1. Passe, net + 2,3 [+ 0,3 ; + 4,2], puis + 3,4 [+ 1,5 ; + 5,4], bien moins que les + 17,1 calculés : la sonde mesure l'angle vers la place du receveur alors que la passe vise devant sa course, ce qui dilue l'écart (explication probable). K1 et K2 sont des écarts **calculés par la loi** ; seul celui du contrôle se retrouve dans les issues tirées, avec un intervalle large.

**Rejeu** (graines 100 à 199, écrit avant de le lancer) : G1 dans les deux moteurs, `bench_series` du moteur modifié contre `L164d-banc-g100-199.json` (existant), et G2, G3 ou `ECRAN-01` seulement s'ils sortent aussi. Un dépassement est **confirmé** s'il sort de la même bande, dans le même sens, sur ces graines ; pour les plafonds : moyenne au-dessus du plafond. Une seule garde confirmée : retrait proposé (critère d'arrêt).

### Rejeu (graines 100 à 199, PC, 26/12/2026)

`L187b-lecture-g100-199.log`, `L187b-batterie-g100-199.log`, `L187b-ecran-comparaison-g100-199.log`, `L187b-dettes.log` (deux séries), `L187b-gardes.log` (G2, G3), `L187b-ecran-comparaison.log`.

| Garde | 0 à 99 | 100 à 199 | Lecture |
|---|---|---|---|
| G1, allure | + 6,6 % (hors bande) | 16,95 -> 17,18 (+ 1,4 %, bande 5 %) | non confirmée |
| Tirs de l'adversaire dans les 15 s d'une perte | + 17,6 % | 7,21 -> 8,89 (+ 23,3 %, bande 10,4 %) | **confirmée** |
| Face-à-face | + 15,2 % | 17,53 -> 21,50 (+ 22,6 %, bande 8,0 %) | **confirmée** |
| Course rapide des centraux, plafond 435 m | 447,6 m | 444,3 m (avant : 418,8) | **confirmée** |
| Course rapide des milieux défensifs | 731,4 m | 717,6 m (avant : 702,2) | confirmée selon ce ticket (714,8 m) ; non confirmée selon DEC-289 (731,0 m au rejeu) |
| `ECRAN-01`, course inutile après une passe | + 8,3 % | 1 567 -> 1 670 m (+ 6,6 %, bande 5 %) | **confirmée** ; passes arrivées + 5,7 % |
| `ECRAN-01`, attaquant seul | + 0,99 point, à la limite | 19,85 -> 20,42 % (+ 0,58, bande 0,99) | dans la bande |

K1 et K2 tenus aussi : net + 15,4 [+ 12,8 ; + 18,0] et + 16,7 [+ 16,2 ; + 17,2].

### Conclusion : code retiré (DEC-293)

- **Critère d'arrêt appliqué** : gardes confirmées, donc retrait, par la délégation du 26/12/2026. Aucun plafond, aucune référence déplacés.
- `v2engine/`, `scripts/` et `tests/` du dépôt n'ont pas changé : le code n'a existé que dans la copie `C:\simulafoot-series\L187b`. Moteur de référence : `L164d`. Diff gardé pour le diagnostic, jamais comme candidat : `mesures/L187b-code-retire.patch` (28 tests compris).
- **Indice sur la cause, non établi** (Fred, relu dans les deux bancs) : la loi ne compte presque plus l'adversaire que le porteur vient de dépasser. Conduites avec une gêne de 0 à 0,1 : 27,2 -> 100,3 par match (rejeu 25,8 -> 102,7) ; perte réelle 0,59 -> 1,74 % pour 0,54 % évalués (rejeu 0,54 -> 1,62 %). Le porteur se croit libre et perd le ballon trois fois plus que prévu.
- **Cette cause est trop petite pour tout expliquer** (réserve A1 de l'expert, acceptée) : environ + 1,6 puis + 1,5 perte par match dans cette classe, contre + 9,6 puis + 6,7 pertes au total et + 2,7 puis + 4,0 face-à-face. Même si chacune donnait un face-à-face, elles en expliqueraient au plus 58 % puis 38 %. Le taux de perte sur l'ensemble des conduites ne bouge presque pas (1,48 -> 1,51 %, puis 1,51 -> 1,53 %).
- **Piste concurrente, non établie** : le jeu s'accélère. Gêne au contrôle + 54 %, délai de réception − 8,5 %, passes en une touche + 15 %, passes + 5,8 %, pertes au tiers médian + 7,5 par match (0 à 99). Elle passe par le receveur, pas par le porteur.
- **Témoins** (règle 4) : buts 5,50 -> 5,45, puis 5,54 -> 5,69 ; tirs par équipe 17,28 -> 17,55, puis 17,46 -> 17,88 ; face-à-face en hausse, ce qui effaçait la baisse acquise à la porte 2 (18,92 et 18,24 au `L195`).
- **Dettes** : D-48 au `L21` (phase 4), avant son volet `04p`, reprise sans code d'abord ; D-82 au ticket du lecteur de passe (pressings suivis d'une récupération + 2,6 et + 2,9 % avec la loi : elle n'aurait presque rien rendu) ; D-49 « duel non tranché » au `L21` ; D-49 (presseur, couvreur), D-46, D-99 et garde des milieux défensifs : question groupée à la porte 3.
- **Non relevés** : D-76 (passes touchées d'abord par un adversaire), D-46 et le contrôle « 99 contre 11 », sans objet une fois le code retiré. D-76 n'est pas dans le banc (il faut la sonde du `L193`) ; sa base est à remesurer au ticket du lecteur de passe.
- **Durée** : + 5,4 et + 5,8 % par match au banc (178,5 -> 188,2 s ; 177,3 -> 187,6 s), un peu au-dessus des + 5 % attendus ; + 9 % sur la sonde des relais (903 -> 989 s).
- **Écart à DEC-290 dans le code retiré** : un adversaire plus rapide que le corps de référence (8,52 m/s) garde sa vitesse. À savoir pour qui rouvrira le diff.

**Réserves de l'expert** (passage 1, 26/12/2026) : A1 et A2, de fond, acceptées par la délégation du propriétaire citée en tête ; A3 à A6 corrigées.

**Décisions de Fred :** retrait et porteurs (niveau 3, DEC-293), appliqués par la délégation du propriétaire citée en tête ; à lui signaler à son retour, avec la question : chercher la cause au début de la phase 4 (recommandé), ou avant le gardien (dérogation à l'ordre des phases) ?

## Critères d'acceptation

- [x] Généralisation seule : empreintes identiques (6 sur 6)
- [x] Scènes, égalité avec la sonde, 28 tests, dans la copie. Égalité refaite et archivée (`l187b_egalite.py`, `L187b-egalite.log`) : loin des lignes, 0,0027 au plus sur 4 000 situations ; **à 3 m au plus d'une ligne**, 261 situations sur 4 000 au-delà de 0,005, jusqu'à 0,78 : le code arrête la course du joueur à la ligne, la sonde le laisse sortir
- [x] Essai d'allure tenu
- [x] Sondes contrôlées, série, rejeu ; K1, K2, G1, G2, G3 tenus ; **G4 manqué**, critère d'arrêt appliqué
- [x] Code retiré ; indicateurs à jour (carte des attributs et registre des couches : inchangés, le moteur ne change pas) ; suite complète
- [x] D-48 relue ; D-82, D-49 relevées ; D-76 et D-46 non relevées (voir ci-dessus)

## Estimation

3 h 30 (développement 1 h, tests 45 min, sondes et lecture 1 h, dettes et clôture 45 min), confiance moyenne. Machine : environ 2 h.

**Réel** : environ 2 h (déduit de l'horloge ; − 43 %). Écart : code écrit pendant les travaux machine du `L187a`, et retrait, donc ni carte, ni registre, ni contrôle « 99 contre 11 ». Machine : environ 4 h, le double de l'estimation (cinq sondes au lieu d'une, puis rejeu à deux moteurs).

## Comments

- 26/12/2026, clôture : expert APPROVED_WITH_RESERVATIONS (A1, A2 de fond ; A3 à A5 de rédaction ; A6 facultatif), puis APPROVED ; QC VALIDÉ aux deux passages ; suite complète 5 237 passés, 5 ignorés (PC, `-n 18`, 8 min 13). Réserve ouverte du QC, sans effet : `l187b_gardes.py` n'exige ni le nombre de graines ni l'égalité des empreintes, il les affiche.
