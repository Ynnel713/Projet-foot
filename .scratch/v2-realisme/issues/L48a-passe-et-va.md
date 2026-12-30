# L48a: Passe et va, le passeur accompagne l'action

**Status:** livré (30/12/2026), validé expert + QC ; règle arrêtée après A1, avant tout code : elle aurait compensé un autre défaut ; aucun code moteur ; phase 4 (attaque, collectif) ; première moitié du `L48` (`31a`), chantier « circuits de jeu » (DEC-340, DEC-347) ; forme au titre de la délégation du propriétaire du 29/12/2026 (DEC-343, DEC-351)

**Origine :** après une passe vers l'avant, notre passeur se retrouve derrière le ballon ; le code l'exclut alors des appels et il trotte vers sa place (`cerveau._call_rank`, rôle `TENIR`). Plus d'une-deux n'est pas un but. (Rectifié après A1 : les retours étaient dits « déjà fréquents chez nous » en comparant deux définitions ; à définition égale, c'est l'inverse, 3,2 % contre 10,0 en 3 s.)

**Ce que verrait le spectateur, si la règle tenait :** le milieu qui vient de passer vers l'avant accompagne l'action de quelques mètres et se montre dans un espace libre ; parfois le ballon lui revient en mouvement. Ni beaucoup plus d'une-deux, ni des ailes mieux remplies.

**Écarts au `31a`, à dire au rapport :** pas de plan de passe avec retour au passeur, pas de chance de repartir selon Off the Ball, pas de place prise à un appelant ; « une-deux en hausse » n'est plus un critère. Les 3 points de D-140 : contrat à part.

**Dettes :** D-140 (lue dans la valeur, inchangée). Lues sans être closes : D-59, D-131, D-135, D-136.

**Blocked by :** aucun. **Bloque :** seconde moitié du `L48` (dédoublement), à sa place dans l'ordre de la DEC-340.

## Règle (Fred, niveau 3, DEC-351)

Nouveau module `v2engine/passe_et_va.py`. Champ `ball.go = (passeur, receveur, G, fin_s)`, `None` par défaut.

```
A. DÉPART : dans la boucle du match, juste après _step_ball, au pas où une passe vient de partir
   conditions : passe au sol (ni centre, ni l'air, ni tête), hors coup de pied arrêté,
                passeur P de champ, avant * (R.x - P.x) >= 0
     R = receveur à son point visé (_aimed), vitesse nulle
   sinon : ball.go = None, comportement actuel

   vus       = memory.perceived_opponents(P, adversaires, now_s, gardien)
   situation = situations.perceived(P, now_s)
   place     = bloc.reference(P, R.position, situation, now_s)
   rayon     = search_radius_m(effective_rating(P, "Off the Ball"))     # SEULE lecture
   candidats = P.position + (avant*fx*rayon, fy*rayon)
               fx dans (1/3, 2/3), fy dans (-1/2, 0, 1/2)   # partie avant de la grille actuelle
               bornés au terrain (clamp_to_pitch)
   ligne = offside_line(équipe, R.position, vus)
           si elle existe : candidat = clamp_to_onside(équipe, candidat, ligne)
   retirer un candidat :
     - à moins de SPACING_MIN_M d'un coéquipier, de R ou d'un espace visé (runs encore actifs)
     - qui n'est plus devant P après la ligne
     - devant R.position, si situation est POSSESSION_INSTALLEE ou DERNIER_TIERS et si P est dans
       _rest_defenders(équipe, R, avant, rest_defense_count(équipe, R.position, joueurs))
   valeur(X) = _pass_option(R, P placé en X, vitesse nulle, vus, [], équipe, mode, share=0,
                 held=None, margin, seen_line, gene=0, turn=0, backheel=False).value
               # calcul actuel du porteur ; margin et seen_line : ceux de la passe jouée,
               # à transporter depuis evaluate_options, sans nouveau tirage
   G = candidat de plus grande valeur (égalité à 1e-9 : le plus proche de P)
   si G existe et valeur(G) > valeur(place) :
        ball.go = (P, receveur, G, now_s + SPACE_HOLD_MAX_S) ; runs[P] = (G, now_s + SPACE_HOLD_MAX_S)
   sinon : ball.go = None                                   # il rejoint sa place, comme aujourd'hui

B. RÔLE : _runs_or_holds, après les tests GARDE et ATTAQUE_SURFACE (prioritaires)
   si ball.go concerne ce joueur : retourner APPEL, sans délai d'appel
   hors CALLER_CAP : il ne compte pas dans `better` et n'entre pas dans ball.callers

C. COURSE : decide, branche APPEL, tout en haut
   si ball.go le concerne : cible G, run_intensity(False), raison « il a passé, il repart »
   ni depth_run, ni choose_space, ni respects_the_line

D. FIN : ball.go = None et runs.pop(P) au premier de ces cas
   G atteint à SPACE_REACHED_M ; fin_s dépassé ; ballon mort ou perdu ; un autre que le receveur touche
   le ballon ; le receveur passe ou tire ; P est désigné GARDE ou ATTAQUE_SURFACE
   ensuite : règles actuelles. Si le retour lui est destiné, il devient RECEVEUR, comme aujourd'hui.
```

- **Constantes** : aucune nouvelle. Réutilisées : `SPACING_MIN_M` (8 m), `SPACE_REACHED_M` (2 m), `SPACE_HOLD_MAX_S` (3 s) et les pas de la grille ; allure 0,55. Validées par le propriétaire ou écrites au ticket, mais **sans repère réel** : à dire au rapport.
- **Off the Ball** : lu une fois, par le rayon. Ni délai d'appel, ni tirage du meilleur espace, ni tirage de la ligne pendant cette course. À 55, il cherche 2,7 et 5,3 m devant lui ; à 99, 5 et 10 m ; à 11, 0,7 et 1,3 m. Vision agit par la ligne vue et la perception. À lire par tranches : le même joueur profite aussi d'Off the Ball dans ses autres appels.
- **Hors-jeu** : il ne vise jamais au-delà de la ligne qu'il voit ; elle peut bouger ensuite, l'arbitre juge au retour.
- **Couverture** : les derniers défenseurs ne dépassent pas le ballon.
- **Receveur** : aucun signal. Il voit un coéquipier mieux placé, ou non.
- **D-140** : les 3 points de `SATURATED_EXTRA_LOSS_PASS` entrent dans `valeur`. Inchangés ici ; retrait dans un contrat à part.

## Contrat (30/12/2026, avant toute lecture)

**Classification :** systémique (déplacement sans ballon après chaque passe vers l'avant). Fusion avec la phase 4.
**Critère d'arrêt :** un point manqué avant le code, pas de code ; un critère ou une garde manqué deux fois, retrait. Aucune seconde forme.
**Hypothèse :** nos passeurs avancent moins que les vrais parce que le code les exclut des appels dès qu'ils sont derrière le ballon.
**Issue négative :** cause nommée, dette « passeur après sa passe », puis lot suivant de la DEC-340.

Les puissances sont **mes estimations**. La sonde les recalcule sans lire d'écart et le contrôleur les relit avant chaque lecture. Si l'effet visible 8 fois sur 10 dépasse le seuil, on ne lit pas.

**Étape 1, réel et moteur** (SkillCorner 20 matchs ; moteur 36 matchs, graines 12800 à 12835, à vérifier neuves)

| | Mesure | Tenu si | Puissance estimée |
|---|---|---|---|
| A1 | avance propre, réel − moteur | au moins + 0,5 m au point, intervalle entier au-dessus de 0 | ± 0,2 m |
| A2 | Metrica 1 et 2, notes à 55 : déplacement propre réel projeté vers G, quand la règle dit « va » | au-dessus de 0 dans chaque match, intervalle réuni entier au-dessus de 0 | ± 0,25 m |

- **A2** : la place dans le bloc n'existe pas au réel. On prend la position du passeur au départ, déplacée comme la moyenne de ses coéquipiers.
- **Limite dite d'avance** : A2 prouve la direction, pas que la valeur du retour motive le vrai joueur. Sans vote : même lecture quand la règle dit « reste ».

**Étape 2, à blanc** (mêmes 36 matchs, moteur inchangé). Le passeur est rejoué par `movement.step` vers G ; les autres gardent leur course relevée.
**Validité** : le témoin (sa course actuelle rejouée) redonne l'avance propre du match à 0,1 m près. Sinon, sonde corrigée une seule fois, mêmes graines, règle et seuils intacts.

| | Mesure | Refus si | Puissance estimée |
|---|---|---|---|
| B1 | écart d'avance propre au réel, en valeur absolue | plus de la moitié de l'écart de départ (**trop avancer refuse aussi**) | ± 0,05 m |
| B2 | à la première décision du receveur, valeur du retour au passeur | hausse non établie | à calculer |
| B3 | passes suivies d'une perte en 5 s : joueurs de champ derrière le ballon à la perte | baisse établie de plus de 0,10 joueur | ± 0,03 |
| B4 | passeur à moins de 8 m du receveur à 2 s (D-135) | hausse établie | ± 0,5 point |

**Limite** : les adversaires ne réagissent pas, donc B2 est optimiste ; seule la série juge le marquage.

**Étape 3, code et série** (graines 0 à 99 ; manqué ou alerte rejoué sur 100 à 199 ; manqué puis tenu vaut tenu, les deux chiffres donnés)

| | Critère | Tenu si |
|---|---|---|
| S1 | avance propre | écart au réel réduit d'au moins la moitié, sans le dépasser d'autant |
| S2 | avance du passeur entre sa passe et le retour (3 s) | hausse établie |
| G1 | passes perdues, interceptions comprises | max(5 % ; 1,96 SE) |
| G2 | contre-attaques adverses et tirs adverses dans les 15 s après une perte | même bande |
| G3 | batterie, 12 lignes ; ligne 2 de la porte 3 (+ 5 % au plus) | aucune alerte confirmée |
| G4 | effet écran (course inutile après une passe, attaquant laissé seul) | aucun « dégradé » confirmé |
| G5 | dettes, « 99 contre 11 », suite complète, mêmes empreintes sur deux exécutions | tenus |

**Témoins, jamais des buts** : une-deux, retours en 3 s, passes, buts, tirs, face-à-face, hors-jeu, distance et course rapide par poste, D-131 (Off the Ball), D-135, D-136, D-141.

**Tests**
- passe en retrait, en l'air, centre, tête, coup de pied arrêté, gardien : comportement actuel ;
- place meilleure que tout candidat : pas de course ; candidat au-delà de la ligne : ramené ; dernier défenseur : jamais devant le ballon ;
- rayon croissant avec Off the Ball, lu une seule fois ; plafond d'appelants inchangé pour les autres ;
- chaque cause de fin efface `ball.go` et `runs` ; `valeur` égale celle du porteur à 1e-12 ;
- registre des couches et carte des attributs à jour.

**Seconde moitié du `L48`** (dédoublement) : hors de ce contrat, à sa place dans l'ordre de la DEC-340.

**Précisions de mise en place, A1 (30/12/2026, avant toute lecture)** : `scripts/sonde_passe_et_va.py`, même fonction des deux côtés. (1) Avance propre : comparée aux **cinq** coéquipiers de champ les plus proches au départ, et non à tous : la caméra ne montre pas tout le bloc, une moyenne sur tous serait lue sur d'autres joueurs au réel que chez nous. Au réel, les cinq plus proches parmi ceux vus au départ et à 2 s. (2) La moitié des passes réelles est écartée, presque toujours faute de cinq coéquipiers vus : limite déclarée ; deux lectures sans vote l'encadrent (places estimées comprises ; cinquième coéquipier à 20 m ou moins des deux côtés). (3) Équipe encore en possession : aucun adversaire n'a tenu le ballon, aucun arrêt, dans les 2 s. (4) Vitesse maximale lue sur 0,3 s. (5) A1 est lue seule et d'abord : manquée, ni A2 ni la suite. **Puissance** : `puissance`, sans lire d'écart, recalculée avant lecture ; si l'effet visible 8 fois sur 10 dépasse 0,5 m, on ne lit pas.

**Amendement (30/12/2026, avant toute lecture ; contrôle de sonde : `À CORRIGER`, trois points, corrigés, série autorisée ensuite)** : (1) une passe que personne ne contrôle avant 5 s était suivie plusieurs fois et pouvait arrêter la série ; suivie une seule fois, au départ. (2) `puissance` affiche l'effet visible 8 fois sur 10 et « lire » ou « ne pas lire ». (3) **Validation** : départ de la passe identique à l'image de l'observateur, 21 images ; empreinte et score égaux avec et sans sonde sur 90 min ; aucun retour ni touche adverse manqués sur 2 049 passes (2 matchs hors série) ; un vrai match relu par un calcul indépendant, 145 lignes sur 145 retrouvées, sans afficher de valeur. Passes réelles vers l'avant : 2 318 gardées ; écartées, moins de cinq coéquipiers vus (1 566), passeur non vu au départ (65), passeur sorti du champ à 2 s (339). (4) **Tri lié au résultat** : un passeur resté derrière sort plus facilement du champ de la caméra ; biais estimé de − 0,05 à − 0,10 m, contre A1. (5) « Au sol » : chez nous, ni en l'air ni centre ; au réel, ballon sous 1 m pendant la première seconde. (6) Le seuil porte sur le point : un vrai manque de 0,5 m pile ne passe qu'une fois sur deux ; établi mais plus petit, il donne « pas de code ».

## Étape 1 : résultat (30/12/2026, `mesures/L48a-a1.log`, branche `mesure/l48a-a1`) : A1 tenu, règle arrêtée

14 162 passes vers l'avant dans 36 matchs, 2 318 dans 20 vrais ; effet visible 0,18 m.

| En 2 s après la passe | Nous | Réel | Réel − nous |
|---|---|---|---|
| Avance propre du passeur (**A1**) | − 0,84 m | + 0,13 | + 0,97 [+ 0,85 ; + 1,10], **tenu** |
| Avance brute du passeur | 1,68 m | 1,34 | − 0,34 [− 0,66 ; − 0,06] |
| Avance de ses cinq partenaires (ajouté après lecture) | 2,52 m | 1,21 | − 1,31 [− 1,55 ; − 1,08] |
| Avance du passeur quand le ballon lui revient | 2,31 m | 0,58 | sans intervalle |
| Retour en 3 s ; en 5 s | 3,2 ; 8,9 % | 10,0 ; 19,8 % | sans vote |
| Adversaire du passeur à la passe | 2,5 m | 5,8 m | sans vote |

- **L'hypothèse est fausse** : notre passeur n'avance pas moins que le vrai, il avance même un peu plus. Le retard relatif vient de ses partenaires, qui montent deux fois plus. La règle l'aurait fait avancer encore : un excès corrigé par un autre.
- **Arrêt non prévu au contrat** (DEC-352) : A1 reste **tenu**, sans requalification ; le contrat disait « A2 ensuite ». L'arrêt est décidé après lecture, dans le sens prudent (rien n'est codé), sur l'avis de Fred, au titre de la délégation du propriétaire (DEC-343) ; il lui est dit au rapport et il peut le lever.
- **Retours trop rares** : à pression égale aussi (adversaire à moins de 3 m : 2,8 contre 6,8 % ; à 3 à 8 m : 3,7 contre 9,7 ; à 8 m et plus : 7,4 contre 14,1). La pression n'explique donc pas tout ; cause non établie.
- **Dettes ouvertes** : D-143 (partenaires qui montent trop), D-144 (retours trop rares), porteur `L27`.
- **Leçon de méthode** : une avance relative ne dit pas qui bouge ; lire la part de chacun avant de proposer un remède.

## Points à vérifier à l'écran

Aucun : le jeu n'a pas changé.

## Décisions de Fred
- DEC-352 (niveau 3) : arrêt, dettes, rectification de la DEC-351. Appliquée au titre de la délégation du propriétaire (DEC-343).
- DEC-351 (niveau 3) : règle et contrat. Appliquée au titre de la délégation du propriétaire (DEC-343).

## Estimation

Contrat, sonde et tests 1 h 30 ; lectures 40 min ; code et tests 1 h 10 ; lecture de série 30 min ; documentation et clôture 45 min. **Total ≈ 4 h 35** (≈ 2 h 30 si refus avant le code), confiance faible ; gardé en un ticket, arrêts prévus. Machine à part : 36 matchs ≈ 20 min sur GitHub, séries 45 min à 1 h 30, suite complète 38 min.

Durée réelle : environ 1 h 05 de travail effectif contre 4 h 35 (− 76 % ; 2 h 30 prévues si refus avant le code, − 57 % ; approchée). Écart : arrêt après la première lecture. Machine à part : série GitHub (36 matchs, environ 20 min), suite complète.

## Acceptance criteria

- [x] Contrat daté avant toute lecture ; contrôle de sonde avant chaque lecture
- [x] A1 lue ; arrêt avant A2 (DEC-352), calcul à blanc sans objet
- [x] Sans objet, pas de code : série, gardes, retrait si un point est manqué deux fois
- [x] Tests, suite complète, tableau des tickets restants

## Comments

- 30/12/2026, Claude : créé à l'ouverture de la première moitié du `L48`.
- 30/12/2026, clôture, passage 1 : contrôle qualité `VALIDÉ` (trois trous de tests non bloquants : retour après une perte, arrêt après la réception, perte avant 2 s au réel ; à combler si la sonde ressert), expert `APPROVED`, clôture `VALIDÉ`.
