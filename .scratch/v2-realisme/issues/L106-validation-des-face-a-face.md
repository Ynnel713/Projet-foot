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

**Status:** livré (28/12/2026), validé expert + QC ; porte jouée : **rouge, arrêtée** ; suite validée par le propriétaire le 28/12/2026 (DEC-325, `L203`) ; **porte 3** de l'ordre unique (`L136`, 13/12/2026) : **contrat écrit dans `docs/agents/portes.md` et validé par le propriétaire le 28/12/2026 : « oui aux cinq points » (DEC-323)** ; il remplace les critères ci-dessous là où ils diffèrent. Projet complet et code de sonde manquant : `../mesures/L106-contrat-propose.md`. Découpage : outils et références d'abord (DEC-322), puis la porte.

**Ajout du 24/12/2026 (DEC-256 à DEC-258), à reprendre dans le contrat :** dérive cumulée bloquante contre la porte 1 (D-82 comprise, sans exception) ; fidélité aux attributs bloquante (défense et gardien : rouge si un attribut n'a pas d'effet établi dans le bon sens entre 60 et 85 (deux précisions du propriétaire du 24/12/2026 : DEC-257), ou si un attribut déjà visible ne l'est plus) ; tableau de bord d'effet écran rapporté. Règles : `docs/agents/portes.md`, règle commune.

**Ligne défensive (DEC-270, 24/12/2026) :** la ligne reste environ 6 m trop haute pendant la phase 3 (D-86) ; aucune valeur du gardien ne se cale sur l'espace derrière elle avant l'essai rejoué au `L27`.

## Porte jouée le 28/12/2026 (cloud) : rouge, arrêtée

Moteur `b9b6e26ebc81bcb6` (`04da999f`), inchangé par ce ticket : aucun fichier de `v2engine/` touché. Tableau et chiffres complets : `docs/agents/portes.md`, « Relevés et verdict (28/12/2026, `L106`) ». **Classification** : mesure seule, porte jouée. **Critère d'arrêt** : premier rouge confirmé (contrat, I) : **atteint**.

**Verdict par ligne**

| Partie du contrat | Résultat |
|---|---|
| A. Défense, 8 lignes | 7 vertes ; **ligne 2 rouge confirmée** (+ 8,9 %, rejeu + 7,7 %) |
| B. Dérive, 12 lignes | 11 sans dérive confirmée ; **ligne 4 rouge confirmée** (D-82 : − 21,2 %, rejeu − 23,2 %) |
| C. Gardien, G1 à G3 | tenues |
| D. Gardes, hors-jeu, « 99 contre 11 », suite | tenus |
| E. Fidélité, 7 + 7 attributs | 14 tenus, aucune extension |

**Les 8 métriques** (300 matchs, graines 7 500 à 7 799, `L106-face-300.log`)

1. Face-à-face : 14,97 par match [14,38 ; 15,58], loin du repère de 1 à 3 ; déjà connu, baissé d'environ 30 % depuis la porte 1.
2. Issues, variées : passe 38,8 %, tir à côté, contré ou montant 23,1 %, ballon perdu 12,3 %, but 9,6 %, capté 8,8 %, repoussé 5,7 %, corner 1,7 %, faute du gardien 0 (par construction). **Critère de refus appliqué : non atteint.** Incomplet : duel, lob.
3. Conversion, part des tirs en face-à-face qui marquent, selon la place du gardien à la frappe : au contact 38,7 % (29 sur 75) pour un repère de 45 à 50 ; sur sa ligne 33,3 % (13 sur 39) pour 30 à 40 ; à distance 20,7 % ; dépassé 55,9 %. Repères indirects (« grosses occasions » d'Opta), peu de cas sur les deux premiers.
4. Penaltys : 0,21 par match, aucun sur faute du gardien (`L100a2`).
5. Passes : en avant 2,5 %, latérales 18,3 %, en retrait 18,0 % : aucune nulle.
6. Gestes contre le gardien : 0, incomplet (`L25`) ; contre un défenseur, une fois en face-à-face : 0,93 par match [0,81 ; 1,05], réussis 46,8 % (130 sur 278) ; le dribble qui élimine le dernier défenseur, avant le face-à-face, n'y est pas. Relevé corrigé après la première revue.
7. Attributs, réussite du tir en face-à-face, tiers haut contre tiers bas : Finishing 31,9 contre 21,3 %, Composure 28,2 contre 21,6 %, One on Ones 25,2 contre 27,1 %, Positioning 24,3 contre 27,2 % : tous dans le bon sens ; les intervalles se recouvrent, ce n'est pas une preuve.
8. Géométrie : tireur à 14,8 m du but et 9,4 m du gardien, gardien à 0,82 m de la bissectrice et à 1,84 m de la profondeur visée, angle laissé libre 18,7° sur 29,7° ; D-113 0,13 par match.

Cas extrêmes, avec graine, minute et joueurs : fin de `L106-face-300.log`.

**Lignes témoins et relectures demandées**
- Arrêts : captés 55,7 % (48 au plus au réel), repoussés 27,9, claqués 14,3, relâchés 2,1 ; par distance et hauteur au relevé ; du pied 0 par construction. Montants non rentrés : 3,3 % au pied, 4,0 % de la tête (1,8 au réel).
- Tirs de l'adversaire dans les 15 s d'une perte : 8,04 et 7,98 par match, 19 à 20 % sous la porte 1 : relus, sans alerte.
- Sorties inattendues du gardien (`whim`, Q8 du `L139b`), **mesurées** au rejeu : occasion 1,70 fois par match (gardiens d'Eccentricity au-dessus de 40 seulement), il tente sa chance 0,31 fois [0,25 ; 0,38], 93 cas. Ensuite le ballon est joué par lui 55,9 % du temps, par sa défense 20,4 %, par l'attaque 22,6 % ; tir de l'attaque dans les 5 s : 5 sur 93. C'est la réponse tirée par le moteur, pas une course mesurée. En information, sans verdict.
- D-79 : **pas vue à l'œil**, dette ouverte.
- D-68, D-87, D-49, D-09, D-95 à D-97, D-111, D-113, D-115, D-116, D-118 : relues, chiffres dans `docs/DETTES.md`. D-110 et D-112 : pas de mesure nouvelle, rangement du propriétaire inchangé (DEC-323).
- **Origine de la ligne 2** (`L106-attribution.log`, règle écrite avant la série) : le `L164c2` (loi du virage), + 10,1 % [+ 8,2 ; + 12,0] à lui seul ; aucun autre lot de la phase n'en ajoute de façon établie, les trois derniers en retirent 2,8 % ; dette D-126. À l'écran : un défenseur part suivre un receveur, le lâche, puis y retourne en moins de 2 s, un peu plus souvent qu'avant la phase 3.

**Outils** : `scripts/lecture_face_a_face.py` (nouveau), `diagnostic_face_a_face.py` (deux séries, 8 catégories), `sonde_gardien.py` et `sonde_fidelite.py` (règle unique du contrat, une extension), `porte.py` (tableau de la porte 3, sous-commande `derive`), `rapport_defensif.py` (but porté sans tir préalable), `serie_github.py` (listes de 30 travaux) ; dans `mesures/` : `l106_releves.py`, `l106_pressings.py`, `l106_g2.py`, `l106_face_rejeu.py`, `l106_fidelite.py`, `l106_attribution.py`. Limite connue : un but balle au pied qui suit un tir de la même action reste rattaché à ce tir dans `rapport_defensif`.
**Contrôle de sonde** (`simulafoot-test-advisor`) : trois points corrigés avant l'envoi (fenêtre du plongeon, lecteur de G2, relecture des seuls attributs « extension à jouer ») ; `SÉRIE POSSIBLE`, puis deux phrases ajoutées avant la série d'attribution ; `SÉRIE POSSIBLE` aussi pour le rejeu du relevé corrigé.
**Rejeu du relevé des face-à-face** (après la première revue ; `L106-face-rejeu.log`, règle écrite avant l'envoi au `L106-plan-series.md`) : gestes et plongeons ratés étaient comptés depuis la prise du ballon, pas depuis le début du face-à-face. 300 matchs rejoués, empreintes et tous les autres champs identiques 300 fois sur 300 ; gestes 313 → 278, face-à-face avec plongeon raté 242 → 214 (4,8 % au lieu de 5,4 %). Aucun verdict ne change.
**Contrôle des outils** : mêmes empreintes avec et sans sonde (`L106-outils-controle.log`) ; D-82 : 8 matchs sur 200 différaient du banc d'un pressing (arrondi à 5 s pile dans la copie de contrôle), corrigé ; 0 écart sur 300 matchs, définition qui décide inchangée.
**Décisions** : DEC-324 (référence de D-82, règle écrite d'avance).
**Décisions de Fred** : DEC-325 (niveau 3, validée par le propriétaire le 28/12/2026) : un contrôle court et sans code sur la ligne 2, correctif seulement si le point de réception est devenu faux, puis phase 4 ouverte par dérogation écrite avec ce qui reste rouge. Chiffres relus par la session (`L106-attribution.log`) : au `L164c2` seul, le suivi du pressing passe déjà de 736,8 à 901,3 allers-retours par match (905,2 au candidat). Lu dans le code : un receveur est suivi à 15 m ou moins du porteur ou du point de réception, sans engagement ; ce point lit la loi du virage. Le lien entre les deux est une hypothèse, pas un fait mesuré.

**Contrôle à écrire à sa reprise** (aucun ticket créé ici, DEC-108) :
- M1, graines 0 à 99, moteur `6d52f4a0`, sonde seule : l'ancienne loi rendue à un lecteur à la fois (point de réception ; lecteurs de passe ; temps d'arrivée de la défense). Lecteur désigné si la ligne 2 baisse d'au moins 5 points de la référence, intervalle à 95 % sous 0.
- M2, mêmes passes, jeu inchangé : distance entre le point prévu et le vrai premier contact du receveur, ancienne loi contre nouvelle ; « moins juste » si l'erreur monte, intervalle à 95 % au-dessus de 0.
- Positif (point de réception désigné et moins juste) : correctif de ce point, à la cause. Négatif ou ambigu : D-126 garde son porteur, sans extension.
- Interdits : ancienne loi pour un seul lecteur dans le jeu, marge sur les 15 m, durée minimale de rôle.

**Fusion** : aucune ; la porte n'est pas verte. Le `L56b`, local, est empilé sur les lots systémiques : il reste avec eux.

**Tests** : suite complète 5 423 passés, 0 ignoré (cloud, 25 min 32) ; puis 16 tests ajoutés à la revue (tir, arrêt, plongeon, fin de match, fenêtres de pressing), fichiers touchés rejoués, 56 passés ; seul un libellé de la lecture a changé dans les scripts. Marqueur `integration` : « 99 contre 11 » 2 passés ; en tout 9 passés, 5 ignorés, 2 échecs V1 identiques sans ce ticket (`docs/known_issues.md`, 51). **Non exécuté** : visionnage de D-79 ; UI non touchée.

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 20 min |
| Développement | 1 h 00 |
| Tests | 20 min |
| Intégration et vérifications | 20 min |
| **Total** | **2 h 00** ; réestimé le 28/12/2026 : outils de mesure 7 h 15, puis la porte ; machine 7 à 20 h sur GitHub |

Confiance : moyenne. Temps machine à part : séries de 100 matchs avant/après.

**Réel (28/12/2026)** : environ 7 h 40 pour 9 h 15 (outils 3 h 30 pour 7 h 15 ; porte, attribution, reprise après la première revue et clôture 4 h 10 pour 2 h), − 17 % ; déduit de l'horloge, très approché. Outils plus rapides que prévu ; l'attribution de la ligne 2 n'était pas prévue. Machine : séries environ 6 h sur GitHub, en recouvrement ; rejeu du relevé 55 min ; suite jouée deux fois, 46 min.

## Acceptance criteria

- [x] Les 8 métriques rapportées selon le contrat de la porte 3 (300 matchs, cloud, candidat seul), repères sourcés et définition de la conversion documentée
- [x] Critère de refus appliqué
- [x] Cas extrêmes listés avec minute et joueurs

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
- 28/12/2026, clôture, passage 1 : contrôle qualité `REFUSÉ`, expert `APPROVED_WITH_RESERVATIONS`, donc non validé.
  - Contrôle qualité : gestes et plongeons ratés comptés hors du face-à-face ; part de gestes réussis non publiée ; tests manquants (gestes, issue d'un arrêt, tir qui suit, tir rattaché). Corrigé, 300 matchs rejoués.
  - Réserves de l'expert, acceptées par la délégation du propriétaire (DEC-312, redite par lui dans la session du 28/12/2026 : « Je valide automatiquement les avis d'experts donc ne me sollicite pas »), toutes appliquées :
    - **A1** (`FOND`) : sorties inattendues non mesurées, dette à créer. Mesurées au rejeu, donc aucune dette ; D-67 passe au `L58`, porte 4.
    - **A2** (`FOND`) : les centraux aux notes hautes en Anticipation coupent maintenant moins de passes, de façon établie (− 13,8 % [− 21,7 ; − 5,4]) : écrit à la D-90 et dans `portes.md` ; porteur `L27`, porte 4.
    - **A3** (`RÉDACTION`) : Rushing Out, + 33,6 % puis + 18,1 %, populations différentes : écrit dans `portes.md`.
    - **A4** (`RÉDACTION`) : dettes n° 15 et 19 au `L58`, porte 4, dans `portes.md` et `DETTES.md`.
    - **A5** (facultatif) : référence déplacée dite définitive (DEC-322) et coquille corrigées. Non fait : valeurs de la porte 3 dans `docs/ATTRIBUTS_VISIBLES.md`.
- 28/12/2026, clôture, passage 2 : expert `APPROVED`, sans réserve ; contrôle qualité `REFUSÉ` : aucun test sur la lecture du tir, de l'arrêt et du plongeon, ni sur le lien entre un tir et son arrêt (G1, G3, D-116). Tests ajoutés, avec ceux des fenêtres de pressing (`tests/test_l106_pressings.py`) ; huit erreurs introduites une à une dans une copie, toutes attrapées. Aucun relevé ni verdict ne change.
- 28/12/2026, clôture, passage 3 : expert `APPROVED`, sans réserve ; contrôle qualité `VALIDÉ` ; décision `VALIDÉ`. Restes non bloquants du contrôle qualité : pas de test sur les notes relevées au tir, ni sur `follow`, `share` et `gap` de `l106_pressings.py`. Durée réelle : compter environ 15 min de plus pour cette deuxième reprise.
