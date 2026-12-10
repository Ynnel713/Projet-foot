# L112: Audit du déplacement sans ballon (diagnostic, moteur inchangé)

**Origine :** `L98`, `L98b`, `L98c` (09 et 10/12/2026). La course d'un défenseur sans ballon passe par plus d'une dizaine de couches venues de tickets différents, chacune réglée sur l'état du moteur de son époque : place dans le bloc (02d, 02e, 10e, 09b, 25b), erreur de Positioning tirée toutes les 5 s, tolérance de Teamwork et point tenu (`L98`), choix du rôle à chaque pas, allure et urgence (12d, `L108b`), repli et retour derrière le ballon (10, 10m3), suivi de la place qui glisse (`L98c`). Indices d'incohérence relevés :
- point tenu suivi par bonds d'un mètre, arrêt puis redémarrage (`L98c`, avant son extension au joueur qui tient sa place) ;
- cible visée à 9,2 m en moyenne quand sa place est à 4,5 m (6 matchs, hors dépôt) ;
- 13,5 changements de rôle par minute, un sur six revenu au rôle quitté dans les 2 s (`L98b`) ;
- 14 % des relevés à plus de 1 m devant sa place dans le sens du glissement, avant tout changement du `L98c` ;
- vitesse plus basse 2 s après un départ en replacement qu'après 1 s (1,86 contre 2,09 m/s, 100 matchs) : il repart et se rarrête aussitôt.

**Décision du propriétaire (10/12/2026) :** ticket d'audit à ouvrir après le `L98c` (« Oui », à la proposition : audit par comportement et trace pas à pas, sans modification du moteur ; retraits de couches, invariants et réécriture seulement ensuite, chacun sur sa décision).

**What to build (diagnostic seul, moteur inchangé) :**

1. **Inventaire par comportement** : pour le joueur de champ sans ballon (équipe sans ballon, puis équipe avec ballon hors porteur), chaque couche qui modifie sa situation perçue, son rôle, sa cible, son allure ou sa vitesse de cible : fichier et fonction, ticket d'origine, attribut lu, constante, ce qu'elle corrigeait à l'époque. Doublons, contradictions, doubles comptages d'attributs (`docs/CARTE_ATTRIBUTS_V2.md`), compensations d'un défaut disparu depuis.
2. **Trace pas à pas** : sonde du dépôt, moteur inchangé (empreinte), qui enregistre pour quelques joueurs et quelques minutes la chaîne complète de chaque pas : situation, rôle, cible brute (`Bloc.reference`), erreur de Positioning, point tenu, cible finale, allure, vitesse de cible, évitement, vitesse réelle. Lecture des bonds, allers-retours de rôle, sauts de cible et arrêts, avec la couche qui les provoque.
3. **Mesure en match** (100 matchs, PC) : part de chaque couche dans les arrêts et départs, les sauts de cible d'un pas, les allers-retours de rôle et l'écart cible-place.
4. **Rapport** : couches classées par poids dans les incohérences, avec chiffres ; pour chacune, proposition au propriétaire (garder, retirer après essai mesuré, réécrire), sans code. Invariants en match proposés comme critères permanents (pas de bonds quand la place glisse, cible continue d'un pas à l'autre, pas d'aller-retour de rôle dans la seconde).

**Attributs concernés (lecture seulement) :** Positioning, Teamwork, Anticipation, Decisions, Work Rate, Marking.

**Blocked by :** aucun lot ouvert (`L98c` retiré le 10/12/2026).

**Lien :** `L98`, `L98b`, `L98c`, `L105` (bascule homogène), `L107` (validation géométrique), `L54` (validation de la défense).

**Status:** livré (10/12/2026), validé expert + QC

## Estimation

| Poste | Durée |
|---|---|
| Analyse et inventaire des couches | 1 h 15 |
| Sonde de trace et son test | 1 h |
| Lecture des traces et mesures | 1 h |
| Rapport et propositions | 30 min |
| Intégration et vérifications | 15 min |
| **Total** | **4 h** |

Confiance : faible (nombre de couches à confirmer à la lecture du code). Temps machine à part : une série de 100 matchs (environ 20 min, PC), suite complète.

## Acceptance criteria

- [x] Inventaire des couches du déplacement sans ballon, avec ticket d'origine, attribut, constante et rôle
- [x] Sonde de trace pas à pas, moteur inchangé (empreinte identique avec et sans sonde), test
- [x] Part de chaque couche dans les arrêts et départs, sauts de cible, allers-retours de rôle et écart cible-place, 100 matchs, PC
- [x] Couches classées et propositions (garder, retirer après essai, réécrire) au propriétaire, sans modification du moteur ; invariants en match proposés
- [x] Suite complète passée (PC, en parallèle, 4 394 passés, 5 ignorés NLG, 4 min 34)

## Comments

*Rapport (10/12/2026). Mesure : `scripts/sonde_trace_sans_ballon.py`, 100 matchs, PC, moteur inchangé (`mesures/L112-trace-100.log`, 101 760 minutes-joueur sans ballon). Hauteur de ligne : script hors dépôt, 6 mi-temps, à titre d'explication.*

**Inventaire : ce qui décide, à chaque pas, du déplacement d'un joueur de champ sans ballon (équipe qui défend)**

| Couche | Où | Ticket | Attribut | Ce qu'elle fait |
|---|---|---|---|---|
| Situation perçue | `SituationTracker.perceived` | 03, 10 | Anticipation (délai) | une situation pour toute l'équipe, lue avec un délai par joueur |
| Attributions de l'équipe | `DefensiveRoles.update`, à chaque pas | 07, 08, 10a, 10b, 10f, 10m | Work Rate, Teamwork, Marking (via `marking_distance_m`) | presseur, couverture, marquage, compensation, zones, suiveurs ; **presseur, couverture, zones et compensation gardent leur titulaire** (`_keep`, marge de 0,3 s) ; **le marquage non** : marqueur recalculé à chaque pas (le plus proche parmi les libres, filtrés par les réservations et `_leaves_uncovered`), après que presseur et couverture ont pris leurs joueurs ; tout est effacé sur ballon libre |
| Règles locales | `cerveau.interpret` | 02f, 08, 11g | Teamwork (sortie du bloc) | rayon de chasse de 15 m, lecture de passe, ballon libre au plus proche |
| Tête tournée | `cerveau.think` | 08e | — | intention du pas précédent gardée |
| Place dans le bloc | `Bloc.reference` | 02d, 02e, 04, 09b, 09e, 10c, 10e, 25b | — | forme avec ou sans ballon, glissement avec le ballon, coulissement, largeur tenue |
| Hauteur de ligne | `Bloc.update` | 05, 09j, 23, L08a | Pace (vitesse atteignable), Teamwork (retard de lecture) | hauteur voulue (ballon, plus ou moins 5 m selon que le porteur est pressé ou libre, 0 pendant une passe), plafonnée par l'attaquant le plus avancé perçu |
| Erreur de Positioning | `Bloc.placement_error` | R3, 07 | Positioning | **nouveau tirage toutes les 5 s**, direction quelconque, 0 à 2 fois l'erreur moyenne (jusqu'à 8 m) |
| Tolérance et retour | `Bloc.replacement` | 04, 02f, L98 | Teamwork | immobile tant qu'il est à moins de 2 à 9 m de sa place, puis retour jusqu'à 1 m, puis à nouveau immobile ; point tenu qui glisse (L98) |
| Allure | `replacement_intensity`, `retreat_urgent`, repli | 12d, L108b, 10, 10m3 | Work Rate, Anticipation, Decisions | trot ou course sans ballon selon l'urgence ; repli ; retour derrière le ballon |
| Course | `movement.step`, `avoid_teammates` | 25, 07b, 12a, 12b, 11f | Pace, Acceleration, Agility, fatigue | loi d'arrivée, montée en vitesse, course de côté, évitement |

**Mesures, par couche** (par joueur et par minute sans ballon) :
- *Changements de rôle* : 15,7 par minute.
  - Attaquant **resté dans les 25 m** que l'équipe marque un pas, puis plus au suivant (ou l'inverse) : **4,2 par minute (27 %)** ; marquage gagné ou perdu pour une autre raison : 2,1 (13 %). Le marquage pèse donc 40 % des changements de rôle et 57 % des allers-retours en 2 s.
  - Attaquant qui entre ou sort réellement des 25 m : 0,5 (3 %).
  - Presseur gagné ou perdu : 1,6 (10 %) ; couverture : 1,4 (9 %) ; tenir sa place à la récupération : 0,8 (5 %) ; phase du ballon et situation perçue : 1,3 (8 %).
- *Arrêts* (environ 7,9 par minute) : **« tenir sa place » 38 %, « arrivé à sa cible » 36 %** ; changement de rôle dans la demi-seconde 15 % ; saut de cible 9 %. Les trois quarts des arrêts sont le cycle de la tolérance de Teamwork : arrivé à 1 m de sa place, il s'arrête ; sa place bouge ; il attend d'en être à 2 à 9 m ; il repart.
- *Sauts de cible de plus de 1 m en un pas, même rôle* (30 par minute) : **hauteur de ligne 35 %** (10,7 par minute), **nouveau tirage de l'erreur de Positioning 17 %** (5,1), passage entre « tenir sa place » et « se replacer » 17 % (5,1), cibles attribuées qui suivent leur adversaire (marquage, presseur, couverture) 15 %.
- *Hauteur de ligne* (6 mi-temps) : un saut de plus de 0,5 m en un pas dans 7,6 % des pas ; 42 % suivent le ballon (passe), 24 % le terme « porteur pressé ou libre » (qui retombe à 0 pendant chaque passe), 33 % le plafond de l'attaquant le plus avancé (changé, perçu ailleurs, ou plafond qui s'applique puis cesse).
- *Écart cible-place* en replacement : 3,45 m en moyenne (3,0 m sans point tenu, 5,3 m avec, 19 % des relevés) ; la norme moyenne de l'erreur de Positioning est de 2,1 m. Ce n'est pas une décomposition additive : le reste (environ 0,9 m sans point tenu) n'est pas expliqué ici (lignes de passe fermées, décalage d'un pas du ballon ; réserve A4 de l'expert).

**Couches classées par poids dans les incohérences** (lecture de Claude, à confirmer par le propriétaire) :
1. **Le marquage clignote** : sans titulaire gardé, le marqueur d'un attaquant dans les 25 m change ou disparaît d'un pas à l'autre. C'est la première cause des changements de rôle (40 %) et des allers-retours (57 %), donc de la course lente et mal orientée relevée au `L98b`.
2. **Le cycle de la tolérance** : immobile, puis retour, puis immobile ; les trois quarts des arrêts. Il est entretenu par les sauts de la place (3 et 4).
3. **La hauteur de ligne saute** : le terme de pression qui s'annule à chaque passe et le plafond de l'attaquant le plus avancé font sauter la place de tout le bloc.
4. **L'erreur de Positioning est retirée toutes les 5 s** : la cible saute jusqu'à 8 m sans que le jeu ait changé (5 sauts par minute).
5. La situation perçue et la phase du ballon pèsent peu ici (8 % des changements de rôle). Les sauts de 10 m entre les deux formes (`L98b`) restent l'affaire du `L105`.

**Propositions, une à une, chacune mesurée avant/après sur décision du propriétaire** (aucun code dans ce ticket) :
- P1. **Marquage stable**. Le mécanisme reste à établir (réserve A1 de l'expert) : un attaquant des 25 m reste sans marqueur quand plus aucun joueur n'est libre, quand tous les libres sont réservés à une couverture (`_reserve_coverer`), ou quand tous sont écartés par `_leaves_uncovered` ; un titulaire gardé sur le choix du marqueur (`_keep`) n'agit pas quand il n'y a aucun candidat. Premier pas du ticket : ventiler les pas « attaquant non marqué » par raison, puis viser la bonne couche, par exemple la marge du titulaire dans `_leaves_uncovered` (`HOLD_MARGIN_S`, comme la couverture) et des réservations stables, sans constante nouvelle. L'effet n'est pas chiffré tant que cette ventilation n'est pas faite. Le plus lourd et le plus localisé : à faire en premier.
- P2. **Hauteur de ligne continue** : le terme de pression garde sa valeur pendant une passe (porteur précédent) au lieu de retomber à 0 ; le passage d'un plafond d'attaquant à l'autre suit la perception au lieu de sauter.
- P3. **Erreur de Positioning qui dérive** au lieu d'être retirée d'un bloc toutes les 5 s (même amplitude, même attribut) : choix de modèle à trancher par le propriétaire.
- P4. **Tolérance progressive** (réécriture du retour à la place : allure selon l'écart au lieu d'immobile puis retour) : seulement après P1 à P3 et une nouvelle mesure, avec la sonde du `L98c`, car les sauts de place entretiennent une bonne part du cycle.
- **Invariants en match**, critères permanents des tickets du déplacement sans ballon, avec la sonde de ce ticket : changements de rôle par joueur et par minute, allers-retours en 2 s, arrêts par minute, et sauts de cible exprimés en m/s hors de la part due au déplacement du ballon (le seuil de 1 m en un pas vaut 10 m/s et compte aussi la ligne qui suit une passe rapide, mouvement légitime ; réserve A3 de l'expert) ; aucun ne doit monter.
- Limite de la sonde (réserve A3) : l'observateur passe après le ballon ; les causes « phase du ballon » et « place déplacée par le ballon » sont lues sur l'état d'après le pas, décalées d'un pas (environ 8 % des cas).
- Périmètre (réserve A2) : inventaire limité à l'équipe qui défend, sans analyse des doubles comptages (Teamwork dans trois couches) ni lecture pas à pas de la trace ; suite au `L112b`.

*Clôture (10/12/2026)* : expert APPROVED_WITH_RESERVATIONS (`L112-expert-1.md`), QC VALIDÉ (réserves non bloquantes du QC : inventaire limité à l'équipe qui défend, cause du marquage déduite par élimination, causes « ballon » décalées d'un pas), clôture journalisée VALIDÉ (base `f8adb97`). Diagnostic seul, moteur inchangé ; commités avec ce ticket : la sonde `scripts/sonde_trace_sans_ballon.py` et la sonde du `L98c` retiré (`scripts/sonde_suivi_place.py`), avec leurs tests.
- A1 (cause exacte du clignotement du marquage non établie, effet de P1 non chiffré), A2 (inventaire limité à l'équipe qui défend, doubles comptages et trace complète manquants), A3 (causes « ballon » décalées d'un pas ; invariants à exprimer en m/s hors mouvement du ballon) : **acceptées comme réserves bloquantes** par le propriétaire : « Décision : accepte A1, A2, A3 comme réserves bloquantes. Clôture L112 en diagnostic seulement et commite la sonde L98c + rapport, sans correctif moteur. P1 est bloqué jusqu’à : (A1) mesure exacte de la cause du clignotement de marquage ; (A2) ouverture de L112b avec équipe en possession, double comptage Teamwork et trace complète ; (A3) invariants en m/s hors mouvement du ballon, par rôle. Ensuite P1→P4 séquentiels, une correction par ticket, mesure avant/après et effets secondaires (pressing, couverture, compacité, fatigue, transitions, attaquant). Si P1 dégrade couverture/pressing, stop et retour diagnostic. »
- Conséquence : P1 (`L113`) est bloqué par le `L112b`, qui porte les trois conditions (A1, A2, A3) ; ensuite P1, P2, P3, P4 dans cet ordre, une correction par ticket, mesure avant/après avec effets sur le pressing, la couverture, la compacité, la fatigue, les transitions et les attaquants ; si P1 dégrade la couverture ou le pressing : arrêt et retour au diagnostic.
- A4 (facultatif, écart cible-place non additif) : texte du rapport corrigé.
- Durée réelle : environ 3 h pour 4 h estimées (- 25 %).
