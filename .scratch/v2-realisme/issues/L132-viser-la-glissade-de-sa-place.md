# L132: Viser la glissade de sa place (option (a) du `L129`) : contrat

**Status:** contrat validé par le propriétaire (12/12/2026), réserve A1 incluse ; **exécution bloquée** jusqu'à : `L133` (correction du placement de construction) livré → rejeu de la série « avant » sur ce moteur (graines 0 à 99) → seuils refigés selon la règle A1 → code de (a).

**Origine :** `L129` (arrêts de la ligne 3b, à moins de 1 m de sa place) ; `L131` (régime de la glissade mixte ; à l'écran, 6 arrêts avec demi-tour en 20 s). Décision du propriétaire du 12/12/2026 : option (a), garde de l'expert d'abord. **Classification : systémique** (loi de retour, trois rôles). Fusion après la porte de son thème. Le `L128` est fusionné dans `main` (12/12/2026, `a8f0f34`).

## 1. Hypothèse causale

- **Cause des arrêts** (établie au `L129`) : dans les trois rôles de retour, le joueur vise sa place à vitesse nulle (`cerveau.py:102`, rien n'est passé à `make` pour `tenir sa place`, `replacement` et `garde`). Or la place glisse : médiane 1,6 m/s, 90e centile 4,4 (`L131`). Il s'arrête dessus, puis repart quand elle s'éloigne.
- **Cause des sauts en conduite** (hypothèse, lue dans le code, non mesurée) : en possession, la place est `Bloc.reference` sans erreur de Positioning (`bloc.py:803-804`). Ses termes discontinus sont des candidats :
  - (i) la ligne perçue avec retard, lue dans un historique par paliers (`_line_for`, `bloc.py:709-726`) ;
  - (ii) le placement de construction, qui s'allume et s'éteint, avec un compte d'adversaires entier (`build_up`, `bloc.py:700-703`, 25b) ;
  - (iii) la largeur tenue, qui dépend de la situation (`_held_width`, 09b) ;
  - (iv) le changement de situation perçue, qui change de forme (`shapes_ball`).
- **Étape 0, sans code moteur** : attribuer chaque saut de 1 m ou plus à son terme. Faite au sous-ticket `L132a` (12/12/2026, 100 matchs) : 72 % des sauts viennent du placement de construction appliqué en tout ou rien, un défaut ; le reste est une glissade légitime.
  - Si un terme est un défaut, sa correction est une décision séparée du propriétaire. On ne le lisse pas (rustine, réserve de l'expert au `L131`).
  - Sinon, on passe à (a).

## 2. Changement proposé

- La vitesse visée sur sa place est celle de la place, au lieu d'un arrêt. C'est le mécanisme `target_velocity` du marquage et de la couverture.
- Cette vitesse est **bornée par son allure de retour**, déjà calculée (Work Rate, `replacement_intensity`). Pas de buff : il ne va jamais plus vite qu'aujourd'hui, et aucun attribut ne gagne de rôle (R1).
- Elle est **lissée** si la borne seule ne suffit pas (constante, section 6).
- La loi du dernier mètre du `L128` reste.

## 3. Effet attendu chiffré (100 matchs, PC, graines 0 à 99, contre la référence du `L128`)

| Métrique (sonde) | `L128` | Attendu |
|---|---|---|
| Arrêts 3b par minute (porte A) | 5,50 | 5,05 ou moins (niveau d'avant le `L128`) |
| Arrêts à moins de 1 m de sa place, par match (`L129`) | 2 017 | 1 900 ou moins (au moins la moitié de la hausse du `L128` effacée) |
| Cycles arrêt-départ-arrêt en 3 s ou moins, par match (`L129`) | 361 | 290 ou moins (au moins la moitié de la hausse effacée) |
| Demi-tours du joueur (plus de 90° entre deux fenêtres de 0,5 s), par minute de rôle | **4,84** (étape 0, 100 matchs ; moyenne des matchs 4,83 ± 0,07) | **4,36 ou moins** (baisse d'au moins 10 %), et sous ceux de sa place (12,50 à l'étape 0) |

- **Raison** : en suivant la vitesse de sa place, il ne passe plus sous 0,5 m/s que quand elle s'arrête elle-même.
- La métrique des demi-tours du joueur est celle de la sonde `mesures/L132-etape0.py` (`L132a`), la même pour les séries « avant » et « après ».

## 4. Effets secondaires surveillés

- **DC figés** (ligne 5, dette n° 1) : 5,21 par match au `L128`.
- **Coulissement** (ligne 6, dette n° 2) : 0,2617 au `L128`. Concerné directement : le rôle `replacement` sans ballon change aussi.
- **Ligne 3b**, lignes 1 à 15 de la porte A (`porte.py`).
- **Garde de volume** (dette n° 10) : km par joueur dans ± 5 % du `L128` ; course au-dessus de 19,8 km/h par poste dans ± 5 %.
- La ligne 4 n'est pas fiable avant le `L130` (étiquette) : rapportée sans verdict.

## 5. Plan de mesure

- Métriques, seuils et graines sont figés et commités **avant** la série « avant ».
- « Avant » : moteur du `L128`, sondes `L129` et `L131` (avec les demi-tours du joueur), plus les relevés de la porte A.
- « Après » : mêmes sondes, 100 matchs, graines 0 à 99, PC, comparaison appariée.
- Toute alerte est rejouée sur les graines 100 à 199, soit 200 matchs.
- **Si un correctif du placement de construction précède (a)** (réserve A1 de l'expert au `L132a`, acceptée par le propriétaire le 12/12/2026) : la série « avant » de (a) est rejouée sur ce nouveau moteur, mêmes graines 0 à 99, et les seuils des demi-tours sont refigés selon la même règle (−10 % pour l'effet, +5 % pour la garde) avant le code de (a). Les valeurs 4,84, 4,36 et 5,08 ne valent que pour le moteur du `L128`.
- Profils Work Rate 99 contre 11 : la borne ne doit pas créer d'écart d'allure nouveau à distance égale, critère 1 du `L128` (± 5 % pour Teamwork).

## 6. Constantes (soumises au propriétaire, une par une, avant le code)

- **C1, durée de lissage** de la vitesse de la place, **seulement si l'étape 0 et la borne ne suffisent pas**.
  - Proposition à justifier par la mesure : la plus courte durée qui ramène les demi-tours du joueur sous ceux de sa place.
  - Aucune valeur ne sera codée sans GO.
- Aucune autre constante : la borne vient de l'allure de retour existante.

## 7. Critères d'arrêt (une seule clôture, pas de seconde version)

- La ligne 3b ne remonte pas au-dessus de 5,50 par minute (bande de 5 %).
- Pas d'à-coups de direction : les demi-tours du joueur restent sous ceux de sa place et ne dépassent pas **5,08 par minute** (4,84 + 5 %, seuil figé à l'étape 0).
- DC figés non amplifiés : pas de hausse significative au-delà de la bande de 5 % contre le `L128`.
- Coulissement non dégradé : pas de baisse significative au-delà de 5 %.
- Si un critère échoue, ou si l'effet attendu de la section 3 n'est pas atteint : arrêt, retour au propriétaire, sans seconde version.

## Estimation

**4 h 35** = étape 0 1 h + code 30 min + tests 45 + sondes 30 + lecture et rapport 50 + clôture complète 80. Confiance : moyenne. Au-dessus du seuil de 4 h : l'étape 0 peut être détachée si le propriétaire le souhaite. Temps machine à part : environ 1 h 45 (étape 0 5 min ; « avant » et « après » environ 27 min chacune pour les sondes du `L129` et du `L131` ; porte A environ 45 min ; profils environ 18 min).

## Comments

- 12/12/2026, l'étape 0 est exécutée et clôturée à part, au sous-ticket `L132a` (choix du propriétaire : « Sous-ticket L132a »). Les seuils des demi-tours (sections 3 et 7) y sont mesurés et figés. Contrat toujours en attente de validation, aucun code.
- 12/12/2026, **décision du propriétaire** : « GO validation du contrat (a), A1 incluse. Mais exécution de (a) bloquée jusqu'à : correction construction → rejeu de la série « avant » sur le nouveau moteur (graines 0–99) → refige des seuils selon la règle A1 (−10 % effet, +5 % garde) → puis code de (a). » ; « Ordre : fusion L128 → ticket correction construction → rejeu/refige A1 → (a). » Ticket de la correction : `L133`.
