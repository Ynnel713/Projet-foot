# Chantier `v2-modele-de-frappe` : un seul modèle de frappe, tirs et passes

**Décision du propriétaire (27/12/2026) :** « Oui, crée le chantier modèle de frappe en phase 4 » (DEC-309).

**Demandes du propriétaire (27/12/2026) :**
- « Concernant les frappes il faut prendre en compte la course d'élan, l'angle etc en prenant en compte le pied fort des joueurs, les mouvements, trajectoires de frappes etc tout ceci doit être coherent »
- « Ça vaut pour les passes aussi »
- « Une bonne finition devrait améliorer la pertinence du choix final (dribbler le gardien, frapper, frapper fort, frapper enroulé, lobber, frapper croisé, frapper décroisé etc) »

## Effet attendu à l'écran

Le ballon part comme le corps du joueur le permet. Lancé, il frappe plus fort et moins juste ; sur son pied faible, moins bien ; un droitier qui repique depuis la gauche peut enrouler vers le second poteau. La trajectoire dessinée est celle du geste.

## Principe

Une seule description de la frappe, lue par le choix, par l'exécution et par l'affichage :
1. **situation** : place du ballon par rapport au corps, vitesse et direction de la course, arrivée du ballon, angle vers la cible, pression ;
2. **pied** : celui que la situation appelle, ou le temps de se remettre sur l'autre ;
3. **geste** : intérieur, cou-de-pied, enroulé, extérieur ;
4. **résultat** : vitesse, précision, hauteur, courbe.

Un attribut garde un seul rôle dans ce calcul (`docs/CARTE_ATTRIBUTS_V2.md`, R1 à R3).

## État du moteur (lu dans le code le 27/12/2026)

- Tir : 30 m/s pour tous (D-18), visée toujours à 1 m du sol (`shooting.SHOT_AIM_HEIGHT_M`), précision selon la note, la pression et le déséquilibre après contact.
- Passe : vitesse selon la distance, plafond 30 m/s ; précision propre au jeu de première.
- Les deux : temps pour se tourner. Ni pied, ni élan, ni arrivée du ballon.
- Effet latéral : écrit (`effet.py`, `L29`), jamais donné au ballon. Rétro sur les ballons levés.
- Données (`data/joueurs.xlsx`, 7 473 joueurs) : pied fort renseigné pour 2 922 (39 %), note du pied faible pour 7 138 (96 %).

## Lots, dans l'ordre (phase 4, après `L25`)

| Ordre | Lot | Contenu | Avant cette décision |
|---|---|---|---|
| 1 | `01` de ce chantier | cadrage du modèle, sans code moteur | nouveau |
| 2 | `L30` | tir de première, arrivée du ballon | phase 4 |
| 3 | `L31` | volée, passe selon l'arrivée du ballon | après la calibration |
| 4 | `L32` | puissance, course d'élan | phase 4 |
| 5 | `L83`, partie pied (`04a`) | pied fort, pied faible | après la calibration |
| 6 | `L84` | frappe placée, forte, enroulée, piqué | après la calibration |

Les fiches `L30` à `L84` restent la référence de leur contenu ; le ticket `01` dit ce que chacune doit lire du modèle commun, et peut proposer un autre ordre. Aucun autre ticket n'est créé d'avance (DEC-108).

## Hors du chantier

- Postes naturels (`L83`, partie `04b`) : après la calibration, inchangé.
- Côté visé : `L100c`. Dribbler et fixer le gardien : lot suivant du face-à-face.

## Questions à poser au propriétaire, une par une

1. Le lob (`L100d`) rejoint-il aussi la phase 4 ? Non couvert par la décision du 27/12/2026.
2. Que faire des joueurs sans pied fort connu (61 %) : compléter la base, ou une règle provisoire ? (ticket `01`)
