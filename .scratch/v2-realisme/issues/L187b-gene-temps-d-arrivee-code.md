# L187b: Gêne = temps d'arrivée, étape 2 : le code

**Status:** en cours (créé et lancé le 26/12/2026, `L187a` positif, DEC-290) ; phase 3, après le `L187a`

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
- Garde hors bande : rejeu sur 100 à 199 ; confirmée : propriétaire.
- **Rapportés sans décision** : part des passes en une touche (la gêne du receveur l'augmente), D-82 et D-76, réussite des passes devant un adversaire lancé contre le réel (− 1,1 point [− 2,9 ; + 1,0] ; au-delà de − 2,9 : signalé), buts, tirs et face-à-face, D-46 (dépassement du porteur), durée d'un match (+ 5 % au plus attendu).

## Critères d'acceptation

- [ ] Généralisation seule : empreintes identiques
- [ ] Scènes, égalité avec la sonde, tests
- [ ] Essai d'allure tenu
- [ ] Sondes contrôlées, série, K1, K2, G1 à G4
- [ ] Carte des attributs, registre des couches et indicateurs à jour ; suite complète ; contrôle « 99 contre 11 »
- [ ] D-48 relue ; D-82, D-76, D-49 et D-46 relevées

## Estimation

3 h 30 (développement 1 h, tests 45 min, sondes et lecture 1 h, dettes et clôture 45 min), confiance moyenne. Machine : environ 2 h.

## Comments
