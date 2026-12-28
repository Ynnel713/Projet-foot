# L106: Validation des face-à-face

**Lot créé le 09/12/2026.** Identifiant tranché par le propriétaire le 09/12/2026 (revue du découpage du `L100`, option A) : `L106` = validation des face-à-face ; la validation géométrique du bloc et de la bascule devient le `L107`.

**What to build :** mesure seule, jeu inchangé, par `scripts/diagnostic_face_a_face.py` (créé au `L100`), complété : 100 matchs avant/après (PC). Cas extrêmes listés avec minute et joueurs, vérifiables à l'écran.

**Les 8 métriques :**

1. Face-à-face par match (cible 1 à 3).
2. **Distribution des issues sur les 8 catégories** du `L100a1` (capté ; repoussé, axe ou latéral ; dévié en corner ; faute → penalty ; raté → gardien au sol ; but ; tir à côté ou arrêté ; passe ou feinte ratée) : variée, pas binaire.
3. Conversion, par situation : **45 à 50 %** gardien avancé au contact ; **30 à 40 %** gardien sur sa ligne, angle fermé (repère indirect : conversion des « grosses occasions » d'Opta, pas une mesure de face-à-face ; définition documentée dans le rapport).
4. Penalties sur face-à-face (cible 5 à 10 %).
5. Passes (retrait, latérale, en avant), chacune non nulle.
6. Feintes tentées et réussies.
7. **Corrélation attributs** : One on Ones et Positioning hauts → plus d'arrêts ; Finishing et Composure hauts → plus de buts.
8. Géométrie : angle de but laissé au tireur à la frappe ou au geste, écart du gardien à la bissectrice et à la profondeur visée, distance d'engagement, gardien dépassé de près sans geste (dette acceptée D-113 ; question au propriétaire si l'intervalle entier dépasse 0,25 par match).

**Lob (option A, tranchée par le propriétaire le 09/12/2026)** : le `L100d` vient après la calibration. Le `L106` mesure donc **sans lob** : les métriques 2 (distribution des issues) et 3 (conversion) sont **incomplètes** et notées comme telles dans le rapport ; elles sont **remesurées après le `L100d`**, par la mesure propre du `L100d` (même script, mêmes 8 métriques).

**Constantes** : celles du `L100a1`, `L100a2`, `L100b` et `L100c` sont figées dans leurs tickets **avant le `L106`** (pas seulement avant le code de chaque lot), pour que le `L106` sache ce qu'il mesure.

**Critère de refus :** distribution {80 % arrêt, 20 % but} ou {100 % but} : le lot mesuré est refusé.

## À écrire au contrat de la porte 3 avant sa série (reports d'`ATT-02a`, 25/12/2026)

Fidélité aux attributs de défense, sonde `scripts/sonde_fidelite.py` rejouée sur le candidat (`docs/agents/portes.md`, règle commune, DEC-257). À régler avant la série :

- **Marking au ras du seuil** : - 15,4 % [- 17,7 ; - 13,2] pour 15 % exigés. « Déjà visible, ne l'est plus » peut devenir rouge par simple bruit : écrire la règle qui l'évite. Même règle pour **One on Ones** (+ 22,0 % [+ 13,0 ; + 32,2], borne basse sous 15 %).
- **Sens inverse avec une formule saturée** : la table des causes répond « saturation », le critère d'arrêt demande de revenir au propriétaire ; le second doit l'emporter.
- **Mesure sans aucun geste** : la sonde affiche « extension à jouer » alors qu'aucune n'est demandée ; corriger le libellé.
- **Gardien (`ATT-02b`, DEC-279)**, sonde `scripts/sonde_gardien.py` : contrôle en match **attribut par attribut**, et non les sept notes ensemble ; relever aussi les tirs cadrés subis, en témoin et jamais en cible (Reflexes non retrouvé en match, D-95). Reçu du `L100a1` (27/12/2026) : lire la réussite des tirs par distance, pour D-83 (occasions trop faciles) et D-95 (tirs arrêtés, battus et changés entre deux notes de Reflexes).
- **Question au propriétaire, Kicking (D-96)** : le long ballon du bon gardien oblige l'attaquant à se détourner d'un tiers de moins, mais on ne voit pas son équipe garder plus de ballons ; cela suffit-il ?
- **Question au propriétaire, Throwing (D-97)**, avec celle de Kicking : le bon lanceur envoie le ballon plus près du point visé, mais cela ne se voit presque pas (suspension levée à un ballon près, sans preuve d'un gain en match, `ATT-02e`) : le partenaire court, et l'avance donnée dans sa course dépend du jeu au pied du gardien ; on laisse ainsi jusqu'au `L77`, après la calibration ? Sinon, un diagnostic sans code entre en phase 3, avant cette porte.
- **Throwing, proposé au contrat (DEC-282, Fred)** : le rejeu vote ; le contrôle en match n'est refait que si la phase 3 a changé la relance à la main ou le choix du partenaire.
- **Question groupée au propriétaire (DEC-293, 26/12/2026)** : porteur de D-49 (part du presseur et du couvreur), D-46, D-99 et de la garde des milieux défensifs, que le `L187` retiré ne porte plus. D-48 y est citée sans bloquer.

**Blocked by :** `L100a1`, `L100a2`, `L100b`, `L100c`, `L101`, `L33` (livré), `L37b`, `L65` ; `L155` fusionné dans `L100a1` le 17/12/2026 (DEC-085). Pas le `L68` ni le `L100d` (après la calibration, remesure à part). Audit du 18/12/2026 (DEC-134) : `L56` (tête au but et tête du gardien, phase 3) ajouté ; le `L100a2` ne bloque plus depuis la décision du propriétaire du 09/12/2026 (après la calibration ; le `L106` mesure sans faute du gardien jusqu'à lui) et le `L37b` est livré : prérequis ouverts selon le tableau, `L56`, `L65`, `L100a1`, `L100b`, `L100c`, `L101`. Ajout du 27/12/2026 (DEC-311) : `L100e` (duel avec le gardien, métrique 6, « Feintes tentées et réussies ») ; prérequis encore ouverts : `L56b` (le `L56a` est clos sans code gardé, DEC-318). Mise à jour du 28/12/2026 (DEC-316) : le `L100e` est clos sans code gardé ; à sa place, la porte se joue sans le duel (réponse du propriétaire du 28/12/2026, ci-dessous) ; la série du candidat attend le `L56b`, les outils et les références (DEC-322) ; contrat validé (DEC-323).

**Question au propriétaire, avant la série (DEC-316, 28/12/2026)** : l'attaquant ne sait toujours ni éviter le plongeon du gardien, ni choisir de le dribbler ; l'essai a été retiré. Joue-t-on la porte 3 ainsi, avec cette partie notée incomplète, et on y revient en phase 4 (`L25`) ? Avis de Fred : oui, la porte juge le placement, les sorties et les arrêts. S'il se trompe, le gardien y paraît meilleur ou plus sollicité qu'il ne le sera, et une partie est à remesurer. **Réponse du propriétaire (28/12/2026) : « oui, on joue la porte 3 sans le dribble ».**

**Seconde question, jointe à la première (DEC-319, 28/12/2026 ; remplace celle de la DEC-318)** : à cette porte, on juge le gardien alors qu'il lui manque plusieurs choses : il n'arrête jamais du pied, aucun tir ne rebondit devant lui, il bloque trop de ballons (57 % de ses arrêts, 48 au plus au réel), et la tête au but part encore du sol à 108 km/h (1,4 par match, 4 % des tirs). **Option 1 (avis de Fred)** : on joue la porte 3 en mesurant ces manques, et on refait l'arrêt du gardien d'un seul bloc en phase 4 (pied, rebond, bloquer ou repousser, parade en l'air), quand les tirs auront leur vraie vitesse. **Option 2** : on le fait maintenant, avant la porte 3, avec des tirs encore tous à 108 km/h ; on le verrait plus tôt, mais il faudrait sans doute le reprendre. Si Fred se trompe, le gardien reste trop simple à l'écran jusqu'à la phase 4, et ses arrêts seront à remesurer. **Réponse du propriétaire (28/12/2026) : « Option 1 ».**

**Lignes témoins ajoutées à la métrique 2, sans verdict (option 1 retenue)** : suites des arrêts (capté, repoussé, claqué, relâché) par distance et par hauteur, montants par tir non contré, tête et pied à part, arrêts du pied « 0 par construction, incomplet » ; lecture des captés : DEC-319, point 5, par distance de tir et sur 300 matchs. Départ connu : 56,6 % des arrêts [54,5 ; 58,7] sur le moteur actuel (`L100c-comparaison.log`, 300 matchs, cloud), au-dessus des 48 % réels et des 54 % des mains seules ; montants non rentrés environ 2,5 % des tirs (1,8 au réel).

**D-79, à voir à l'œil à cette porte** : remises de la tête, têtes tendues, dégagements ; exemples prêts dans `../mesures/L56a-exemples-d79.log`.

**À écrire au contrat (réponse : oui)** : métrique 6, gestes contre le gardien « 0 par construction, incomplète, sans verdict » (`duel.take_on_defender` exclut le gardien) ; gestes contre un défenseur à part ; un plongeon raté n'est pas une feinte réussie. Même mention aux métriques 2 (« passe ou feinte ratée ») et 3. One on Ones se lit avec cette réserve : 3,47 plongeons par match au total, dont 2,26 ballon au pied (`L100e-avant.log`, classes A + D), contre 0,19 à 0,25 au réel, ballon au pied. Remesure au `L25`, même script. D-110 et D-118 relues.

**À relire à la porte 3 (`L100c`, 27/12/2026)** : tirs de l'adversaire dans les 15 s d'une perte (ligne 7 de la batterie), 6,90 → 8,01 par match, acceptés par le propriétaire jusque-là : « Oui, j'accepte ce tir de plus, relu à la porte 3 ».

**Status:** à faire ; **porte 3** de l'ordre unique (`L136`, 13/12/2026) : **contrat écrit dans `docs/agents/portes.md` et validé par le propriétaire le 28/12/2026 : « oui aux cinq points » (DEC-323)** ; il remplace les critères ci-dessous là où ils diffèrent. Projet complet et code de sonde manquant : `../mesures/L106-contrat-propose.md`. Découpage : outils et références d'abord (DEC-322), puis la porte.

**Ajout du 24/12/2026 (DEC-256 à DEC-258), à reprendre dans le contrat :** dérive cumulée bloquante contre la porte 1 (D-82 comprise, sans exception) ; fidélité aux attributs bloquante (défense et gardien : rouge si un attribut n'a pas d'effet établi dans le bon sens entre 60 et 85 (deux précisions du propriétaire du 24/12/2026 : DEC-257), ou si un attribut déjà visible ne l'est plus) ; tableau de bord d'effet écran rapporté. Règles : `docs/agents/portes.md`, règle commune.

**Ligne défensive (DEC-270, 24/12/2026) :** la ligne reste environ 6 m trop haute pendant la phase 3 (D-86) ; aucune valeur du gardien ne se cale sur l'espace derrière elle avant l'essai rejoué au `L27`.

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 20 min |
| Développement | 1 h 00 |
| Tests | 20 min |
| Intégration et vérifications | 20 min |
| **Total** | **2 h 00** ; réestimé le 28/12/2026 : outils de mesure 7 h 15, puis la porte ; machine 7 à 20 h sur GitHub |

Confiance : moyenne. Temps machine à part : séries de 100 matchs avant/après.

## Acceptance criteria

- [ ] Les 8 métriques rapportées selon le contrat de la porte 3 (300 matchs, cloud, candidat seul), repères sourcés et définition de la conversion documentée
- [ ] Critère de refus appliqué
- [ ] Cas extrêmes listés avec minute et joueurs

## Comments
- 14/12/2026, Décisions du propriétaire sur le `L139b` : **Q8** (« GO pour Q8 ») : Eccentricity gardée, le départ anticipé reste une tendance (K2 tenu : − 0,50 % puis − 0,25 % de chance de but entre 25 et 99) ; à mesurer à cette porte : les sorties inattendues (`whim`, `gardien.py`), non mesurées au `L139b`. **Q3** : la définition du face-à-face (`L147`) est tranchée avant cette porte ; One on Ones agit aujourd'hui sur 35 % des tirs.
- 24/12/2026, Claude : à la porte 3, remesurer D-68 (défenseurs devant le ballon près de leur but, C2') sur le moteur courant, même sonde ; ses chiffres datent d'avant le `L195` (réserve A1 de l'expert au `L54a`, acceptée par le propriétaire le 24/12/2026).
- 26/12/2026, DEC-294 (Fred) : **repère réel de D-82**, à mesurer avant le contrat de cette porte.
  - Définition, des deux côtés : ouverture quand un adversaire de champ passe à moins de 3 m du porteur, sans fenêtre déjà ouverte ; succès si l'équipe qui presse tient le ballon dans les 5 s, passes intermédiaires de l'adversaire permises (comme `_pressing`), sans arrêt de jeu avant ; une fenêtre coupée par un arrêt est un échec. Ce chiffre n'est pas celui du banc (0,2075, 0,1588), qui ne tient pas compte des arrêts : la non-baisse contre le `L164d` se lit avec cette même définition. Réel : SkillCorner, `player_possession`, touches successives du même joueur fusionnées ; Metrica en contrôle. Moteur : `ball.holder`.
  - Chiffre qui décide : part standardisée sur 6 cases (tiers du terrain ; distance à l'ouverture, moins de 1,5 m ou 1,5 à 3 m), poids du réel. Rapportés : part brute, nombre de pressings, variante où porteur et presseur sont à l'image.
  - **Ordre** (expert, A1) : réel, `L164d` et porte 1 (`236986c`) d'abord, 100 matchs par moteur, graines 0 à 99 ; puis décision du propriétaire, datée ; **puis seulement** le candidat de la porte.
  - **Puissance** calculée et écrite avant toute mesure.
  - Lecture, E = (moteur - réel) / réel, intervalle à 95 % par tirage des matchs. Instrument refusé (la définition d'origine ne redonne pas 0,2075 et 0,1588 match par match, une erreur parmi 10 fenêtres relues, ou demi-intervalle au-dessus de 12 %) : porte 1 gardée, propriétaire. E sous - 5 % et intervalle entièrement sous 0 : vrai défaut, bloquante, propriétaire, avec D-76 lue par zone ; aucune cause ni correctif supposés d'avance. **Non inférieur** : borne basse de E d'au moins - 5 % : déplacement de la référence **proposé** au propriétaire. **Ambigu**, tous les autres cas : porte 1 gardée, propriétaire ; une absence de preuve ne lève jamais le blocage. Si la référence est déplacée, D-82 est verte quand le candidat est non inférieur au réel et ne baisse pas hors bande contre le `L164d`.
  - **Question au propriétaire** (niveau 3, en attente, après la mesure) : juger les pressings contre les vrais matchs, sans baisse par rapport à aujourd'hui (avis de Fred, si le moteur est non inférieur au réel), ou toujours contre la porte 1 ? **À savoir** (expert, A2) : aucun lot de la phase 3 ne corrige D-82 ; sans déplacement de la référence ni amélioration imprévue, cette porte sera rouge, et la correction du défaut de lecture est rangée au `L27`, en phase 4, donc après elle. Si Fred se trompe : des pressings trop peu payants jusqu'à la phase 4.
- 27/12/2026, DEC-306 : `L200` clos sans code ; relire **D-112** à cette porte (le gardien juge presque sans erreur son avance sur un ballon libre) et faire nommer son porteur par le propriétaire (le `L100a2`, proposé, traite le contact et la faute, pas le jugement de la course, et vient après la calibration).
- 27/12/2026 : relire **D-113** à cette porte (le gardien ne tente aucun geste quand le ballon passe hors de sa portée) et faire nommer son porteur par le propriétaire.
