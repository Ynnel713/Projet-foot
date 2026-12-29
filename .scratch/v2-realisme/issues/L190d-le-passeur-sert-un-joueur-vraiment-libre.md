# L190d: Le passeur sert un joueur vraiment libre

**Status:** livré (29/12/2026), validé expert + QC ; règle refusée par le calcul à blanc : aucun code moteur, question close au `L190` ; phase 4 (attaque, collectif) ; suite du `L190` (DEC-336, DEC-338, 29/12/2026 : « A »)

**Origine :** D-137 (`L190a`, 36 matchs contre 20 vrais) : au départ de la passe, notre passeur sert un joueur à peine plus libre que la moyenne de ses coéquipiers (+ 0,46 m [0,38 ; 0,54]), un vrai passeur nettement plus (+ 1,63 m [1,50 ; 1,76]). Part née au départ 0,82 m sur 1,87, fragile (16 à 58 % à ± 2 images du réel). Porte aussi D-59 (**non relue ici** : le dernier essai s'est arrêté au calcul à blanc).

**Ce que fait le moteur aujourd'hui** (lu dans le code, `c1aeb3e0`) : la gêne du receveur (`decision._pass_option`, `possession.pressure`) est lue **au départ** de la passe et vaut zéro dès 5 m : un coéquipier à 6 m d'un adversaire et un autre à 14 m valent pareil. Or l'adversaire gagne 2,8 m en moyenne pendant le vol : « libre à 6 m » au départ devient serré à la réception.

**Ce que verra le spectateur :** le porteur sert plus souvent un partenaire vraiment seul, au lieu d'un partenaire à peine plus libre que les autres.

**What to build :** un lot qui code (DEC-336, DEC-256).
1. Étape 1, sans toucher au moteur : base et calcul à blanc.
2. Règle et constantes soumises au propriétaire.
3. Étape 2 : code, série avant/après, verdict.

**Classification :** systémique (la valeur d'une passe se lit pour toutes les passes). **Critère d'arrêt :** ci-dessous, figé avant toute lecture.

**Blocked by :** aucun. **Bloque :** porte 4 (`L144`).

## Contrat de l'étape 1 (29/12/2026, avant toute lecture ; Fred, niveau 3, DEC-337)

**Hypothèse.** Un vrai passeur ne mesure pas une distance : il juge si son partenaire aura **le temps de jouer** quand le ballon lui arrivera. Trois formes de gêne du receveur, de 0 (libre) à 1 (serré), jugées sur les mêmes passes :
- **actuelle** : 1 − adversaire le plus proche au départ / 5 m ;
- **A, prolongée** : la même, joueurs prolongés à leur vitesse pendant la durée prévue du vol ;
- **C, temps libre** : 1 − (arrivée du premier adversaire au point de contact − arrivée du ballon) / 2,3 s.

**Population.** Passes au pied, au sol, dans le jeu courant, vers un joueur de champ, **reçue ou non** : le choisi est celui qui reçoit, ou le receveur visé quand elle est manquée (au réel, `player_targeted_id`). 20 vrais matchs (SkillCorner). Candidats de chaque passe : les coéquipiers de champ du passeur vus par la caméra (au moteur : tous).

**Tout se prédit depuis l'image du départ**, pour le choisi comme pour les autres : durée = 0,376 + 0,0640 × longueur au réel, 0,248 + 0,0811 × longueur au moteur (droites ajustées sur les relevés du `L190a`) ; vitesses lues sur 0,3 s ; course du receveur tenue ; adversaires : réaction 0,3 s, puis `movement.time_to_reach_s` avec les notes moyennes de nos joueurs de champ. La vraie réception n'est jamais lue dans le choix.

**a. Choix des vrais passeurs** (logit conditionnel : quel coéquipier parmi les candidats). Toujours présents : longueur (0-6, 6-10, 10-15, 15-20, 20-30, 30 m et plus), direction (avant, côté, arrière) croisée avec le tiers du passeur, adversaire le plus proche du trajet (0-1, 1-2, 2-4, 4 m et plus). Intervalles à 95 % par matchs (500 tirages).
- **V1** : adversaire au départ en tranches (0-3, 3-5, 5-8, 8-12, 12 m et plus) ; « 12 et plus » préféré à « 5-8 », borne basse au-dessus de 0, à 0, − 2 et + 2 images. Sinon : **pas de code**.
- **V2** : une seule gêne à la fois ; vraisemblance par passe sur le match laissé de côté (20 essais). A ou C meilleure que l'actuelle, borne basse au-dessus de 0, dans les trois cas. Sinon : **pas de code**. Les deux meilleures : la plus prédictive si l'écart C − A est établi dans les trois cas, sinon C.
- Sans vote : ± 5 images ; tous les coéquipiers, vus ou non ; passes reçues seulement ; par tiers.

**b. Poids de la gêne** (forme retenue). Passes reçues : ballon perdu dans les 5 s qui suivent la réception (l'adversaire prend le ballon, ou il sort avec remise pour lui ; ni tir, ni faute obtenue avant), selon la gêne prévue. Part gardée = k × (1 − p × gêne) ; p et son intervalle par matchs. Même calcul au moteur, pour information. Le poids se propose au propriétaire, il ne se choisit pas ici.

**c. Base et calcul à blanc au moteur** (36 matchs, graines neuves 12380 à 12415), **seulement si V1 et V2 passent.**
- **Validité** : sur les passes reçues, avance de liberté + 0,46 m, adversaire au départ 7,8 m, réceptions à 3 m ou moins 30 %, à 10 % près. Sinon aucune conclusion.
- Chaque décision du porteur est rejugée avec la règle et **les mêmes tirages**. **Refus** si un seul point manque : avance de liberté du receveur visé en hausse établie ; réceptions serrées prévues (taux du moteur par longueur × espace au départ) : baisse de 0,7 point ou plus dans l'intervalle (100 matchs ne verraient pas moins : ± 0,5 point au `L190c`) ; parts de passes, de conduites et de passes vers l'avant dans la bande max(5 % ; 1,96 × erreur type), une sortie des passes vers l'avant qui rapproche du réel étant permise.
- Il sert à refuser, jamais à valider : au `L190c`, le calcul à blanc s'était trompé de sens.

**Amendement (29/12/2026, avant toute lecture d'un vrai choix ; contrôleur de sonde : `À CORRIGER`).**
- **Termes continus ajoutés** aux contrôles, les mêmes pour toutes les formes (longueur et son carré, cosinus de l'angle par tiers, cosinus du double de l'angle, distance au trajet plafonnée à 8 m et son carré). Sans eux, un passeur qui ne regarde que la longueur donnait raison au temps libre, qui contient la durée du ballon (7 fois sur 12 sur des choix fabriqués).
- **Population complétée** : les passes dites réussies mais sans réception enregistrée (environ 3 %) comptent comme non reçues.
- **« Tous les coéquipiers, vus ou non »** garde aussi les passes vers un joueur non vu. Lecture sans vote ajoutée : seulement les candidats dont l'adversaire le plus proche est vu par la caméra.
- **Poids proposé au propriétaire : celui à tiers du receveur et longueur égaux** ; un receveur haut est à la fois plus serré et plus souvent dépossédé. Le poids brut est donné à côté ; receveurs vus au départ seulement.
- **Limites déclarées** : 12 % des passes ont un receveur non vu au départ ; au-delà de 30 m, la durée prévue est trop courte de 0,36 s (199 passes) ; la justesse des visés de SkillCorner sur les passes manquées n'est pas vérifiable. Si « passes reçues seulement » donne un autre verdict, c'est dit au propriétaire.

- **V1 de justesse** (contrôleur, `SÉRIE POSSIBLE` le 29/12/2026) : les intervalles sont un peu trop étroits avec 20 matchs (3 faux sur 24 choix fabriqués) ; V1 établi avec un coefficient sous 0,15 dans un des trois cas se dira « établi de justesse », sans changer le verdict.

**Issues.** Un point manqué : pas de code, pas d'essai d'une autre forme, D-137 en dette, propriétaire. Tout passe : règle et valeurs (2,3 s ; 0,3 s ; poids) soumises au propriétaire avant le code.

**Étape 2, si elle a lieu** (graines 0 à 99 ; manqué ou alerte rejoué sur 100 à 199) : **C1** avance de liberté du receveur visé en hausse établie ; **C2** réceptions à 3 m ou moins en baisse établie ; gardes : passes perdues et contrôles ratés par passe, part de passes vers l'avant, batterie, ligne 2 (+ 5 % contre 2,493, puis 2,533), dettes, « 99 contre 11 », suite complète. C1 ou C2 manqué et confirmé, ou garde non tenue : retrait, pas de second essai, D-137 en dette, propriétaire.

**Double comptage à surveiller (R1)** : un adversaire proche du trajet pèse dans la coupe (`_cut_chance`) et dans la gêne ; devant le receveur, dans `receiver_space_danger` et dans la gêne ; le surcroît de la zone saturée devra lire la nouvelle gêne.

## Résultats de l'étape 1, points a et b (29/12/2026, `mesures/L190d-choix-reel.log`)

20 vrais matchs, 10 178 passes jugées. **V1 établi, V2 manqué : pas de code avec cette règle.**

| Adversaire du coéquipier au départ, contre 5 à 8 m | image 0 | − 2 | + 2 |
|---|---|---|---|
| 0 à 3 m | − 1,05 | − 0,99 | − 1,07 |
| 3 à 5 m | − 0,63 | − 0,63 | − 0,64 |
| 8 à 12 m | + 0,81 | + 0,75 | + 0,88 |
| **12 m et plus** | **+ 1,93 [+ 1,86 ; + 2,03]** | **+ 1,86** | **+ 2,00** |

- **V1** : à longueur, direction, tiers et trajet égaux, un vrai passeur sert un coéquipier seul à 12 m environ 7 fois plus volontiers qu'un coéquipier seul à 5-8 m (rapport de chances, association). Même ordre dans les trois tiers et à ± 5 images. La gêne du moteur vaut zéro dès 5 m ; ce que font nos choix dans ce modèle n'est pas mesuré.
- **V2**, gain de vraisemblance par passe contre la gêne actuelle : temps libre − 0,0115, + 0,0166 à − 2, − 0,0383 à + 2 ; prolongée − 0,026, − 0,010, − 0,043. Le temps libre bat la prolongée partout, l'actuelle non.
- **Après coup, sans preuve** : dès que le ballon part, les adversaires courent vers le choisi, ce qui charge sa gêne prévue ; le temps libre gagne avant le départ (+ 0,048 à − 5 images) et perd après (− 0,044 à + 5).
- **Trou du contrat** (Fred) : la place au départ sans plafond, que V1 mesurait, n'était pas candidate à V2. Le poids (point b) n'a pas été lu ; le point c n'a pas été joué.

**Suite proposée** : DEC-338, exception à « pas d'essai d'une autre forme », seulement sur accord écrit du propriétaire ; sinon D-137 en dette et clôture.

## Contrat du dernier essai (29/12/2026, DEC-338, avant toute lecture de perte ou de choix du moteur)

**Règle candidate.** Dans `_pass_option`, passes au sol ordinaires : `garder = réussite × K(d) / K(12 m et plus)` à la place de `réussite × (1 − 0,5 × gêne)` ; `d` : adversaire du receveur le plus proche au départ. `K` : part des ballons encore à nous 5 s après la réception **sur les vrais matchs**, par tranche de V1 (0-3, 3-5, 5-8, 8-12, 12 m et plus), à tiers du receveur et longueur égaux ; droite entre les places moyennes des tranches, constante au-delà. Un receveur très libre garde sa valeur d'aujourd'hui. Aucun attribut nouveau. La préférence de V1 sert de juge, jamais de réglage ; aucune valeur n'est retouchée.

1. **P1, vrais matchs** (passes reçues, receveur vu au départ, ballon perdu comme au point b) : on garde mieux le ballon à 12 m et plus qu'à 5-8 m, borne basse au-dessus de 0, à − 2, 0 et + 2 images. Sinon : **pas de code**. Relevé à part, sans vote : perdu par lui-même, sur sa passe suivante, plus tard.
2. **P2, nos choix** (36 matchs neufs, même modèle que V1) : préférence pour 12 m et plus contre 5-8 m plus faible que la vraie ; borne basse de l'écart réel − moteur au-dessus de 0, contre le réel à − 2, 0 et + 2 images. Sinon : **pas de code**.
3. **Même courbe au moteur**, sans vote : si nos joueurs perdent le ballon autrement que les vrais, c'est dit au propriétaire.
4. **Calcul à blanc** : validité et refus du point c, inchangés.
5. **Propriétaire** : courbe et calcul à blanc, avant tout code. Puis étape 2 du contrat, inchangée.

**Amendement (29/12/2026, avant toute lecture ; contrôleur : P1 `À CORRIGER`, P2 `SÉRIE POSSIBLE`).**
- `K` se lit à tiers du receveur, **sens de la passe** et longueur égaux : un receveur très libre reçoit rarement une passe vers l'avant, et la perte propre à ces passes passait pour l'effet de la place (12 faux sur 12 choix fabriqués).
- `K` vient de l'image 0. La profondeur dans le tiers peut gonfler l'écart d'environ 0,01 : borne basse sous 0,015 dans un des trois cas, « établi de justesse » dit au propriétaire, verdict inchangé.
- P2 : d'abord les chiffres connus du moteur (+ 0,46 m ; 7,8 m ; à 10 % près) ; écart contre le réel « tous coéquipiers » ajouté sans vote, dit s'il change le verdict. P2 ne se lit que si P1 passe.

**P1 lu le 29/12/2026 (`mesures/L190d-garde-reel.log`) : établi.** 12 m et plus moins 5-8 m : + 8,3 points [+ 5,4 ; + 11,5] ; + 7,2 [+ 4,7 ; + 9,9] à − 2 ; + 8,2 [+ 5,4 ; + 10,9] à + 2.

| Adversaire au départ (place moyenne) | Ballon gardé 5 s | K(d) / K(12 m et plus) | Moteur d'aujourd'hui, 1 − 0,5 × gêne |
|---|---|---|---|
| 2,1 m | 71,7 % | 0,809 | 0,71 |
| 4,0 m | 77,4 % | 0,873 | 0,90 |
| 6,5 m | 80,3 % | 0,906 | 1 |
| 9,9 m | 84,7 % | 0,955 | 1 |
| 14,1 m | 88,7 % | 1 | 1 |

Un receveur serré à 3 m ou moins serait donc **moins** puni qu'aujourd'hui (risque annoncé par la DEC-338) : la valeur réelle est gardée telle quelle.

**P2 lu le 29/12/2026 (`mesures/L190d-choix-moteur.log`) : établi.** Validité tenue (+ 0,42 m ; 7,80 m). Préférence pour un receveur à 12 m et plus contre 5-8 m : moteur + 0,15 [+ 0,11 ; + 0,19], réel + 1,93 [+ 1,86 ; + 2,03] ; écart + 1,78 [+ 1,70 ; + 1,89], + 1,71 à − 2, + 1,85 à + 2 ; + 1,68 contre le réel « tous coéquipiers ».

**Même courbe au moteur (sans vote) : elle est presque plate.** À passe comparable, nos joueurs gardent le ballon 5 s dans 84,2 % des cas avec un adversaire à moins de 3 m et 86,2 % à 12 m et plus (écart 12 et plus moins 5-8 : + 0,3 point [− 0,9 ; + 1,3]) ; les vrais, 71,7 % et 88,7 %. Perdu par le receveur lui-même à moins de 3 m : 2,5 % contre 8,6 % au réel. La règle ferait donc juger au passeur un risque réel que notre match ne fait presque pas payer.

**Calcul à blanc, précisions écrites avant toute lecture** (`scripts/sonde_passeur_a_blanc.py`, mêmes 36 matchs que P2)
- Décisions ballon en jeu, coups francs, têtes et ballon en main exclus. Mêmes options, mêmes tirages, chaque option garde le sien. Témoin : le choix du moteur redonné dans 99 % des décisions au moins, sinon aucune conclusion.
- « Vers l'avant » : passe au sol à moins de 60 degrés de l'attaque. Parts de passes et de conduites sur toutes les décisions.
- Sans vote : genres d'action, décisions changées, préférence de V1 relue sur les choix de la règle.
- **Zone saturée** (surcroît de 3 points pour un receveur sans adversaire à 5 m), passes reçues, perdues dans les 5 s. D'abord le chiffre connu (brut, + 3,1 ± 1,1 points) ; puis receveurs à 5-8 m, à tiers, sens, longueur et place égaux (à 8 m et plus, le cas n'existe presque pas). Borne haute sous 3 points : compté en partie deux fois, soumis au propriétaire avec la courbe. Borne basse au-dessus de 0 : à garder. Sinon : non tranché, dit comme tel.
- **Tolérance de l'avance de liberté** (contrôleur, avant toute lecture de P2 et du calcul à blanc, le 29/12/2026) : ± 0,11 m autour de + 0,46 m, soit 1,96 × l'erreur type des deux séries réunies, au lieu de ± 10 % (0,046 m), que deux séries saines dépassent environ 4 fois sur 10 par hasard. Inchangé : 10 % pour 7,8 m et 30 %. Vaut pour P2 et pour le calcul à blanc.
- **Limites** : une passe de première remplacée par un contrôle compte comme une passe en moins, alors qu'une passe suit souvent (parts hors de ces décisions données sans vote) ; la table des réceptions serrées est la même dans tous les tirages et suppose que le taux par case ne change pas avec la règle.
- Le calcul à blanc ne se lit que si P2 passe.
- Ajouts sans vote, avant lecture (Fred, DEC-339) : passes vers un joueur à moins de 3 m ; gain venu d'un autre partenaire ou d'une conduite ; passes perdues prévues dans notre match selon la longueur et la place.

**Arrêt** : un point manqué, C1 ou C2 manqué et confirmé, ou garde non tenue : pas de code ou retrait, D-137 en dette, **question close au `L190`**.

## Résultat du dernier essai (29/12/2026, `mesures/L190d-a-blanc.log`) : règle refusée, pas de code

Calcul valide : 80 653 décisions, choix du moteur redonné à 100 % ; chiffres connus retrouvés (+ 0,42 m ; 7,80 m ; 30,3 %) ; mêmes empreintes que P2.

| Point du contrat | Moteur → règle | Lecture |
|---|---|---|
| Avance de liberté du visé en hausse établie | 0,458 → 0,390 m, − 0,068 [− 0,092 ; − 0,043] | **manqué, sens contraire** |
| Réceptions serrées prévues, − 0,7 point possible | 30,5 → 32,4 %, + 1,9 [+ 1,8 ; + 2,1] | **manqué, sens contraire** |
| Part de passes dans la bande (± 2,7 points) | 54,8 → 51,5 %, − 3,3 | **manqué** |
| Part de conduites dans la bande (± 1,4 point) | 27,4 → 30,1 %, + 2,7 | **manqué** |
| Part des passes au sol vers l'avant | 25,6 → 26,9 % (réel 33,5) | tenu : hors de la bande, vers le réel |

**Pourquoi** (sans vote) : la valeur réelle punit **moins** qu'aujourd'hui un receveur serré (0,81 contre 0,71 à 2 m), et plus un receveur entre 3,6 et 14 m environ. Le passeur va donc plus souvent vers des joueurs à moins de 3 m (8,8 → 14,6 % des passes au sol), ou garde le ballon (3,6 % des décisions passent d'une passe à une conduite). Quand il change de partenaire (4,0 %), il n'y gagne pas d'espace (− 0,02 m). Entre 12 m et plus et 5-8 m, la règle va dans le bon sens mais reste loin du réel : préférence + 0,15 [+ 0,11 ; + 0,19] → + 0,62 [+ 0,56 ; + 0,67] ; réel + 1,93. Le gain est annulé par les joueurs serrés, mieux notés qu'aujourd'hui. Passes perdues prévues dans notre match : 23,9 → 24,2 %.

**Ce qui est établi, et reste :**
1. nos passeurs distinguent à peine un partenaire à 12 m et plus d'un partenaire à 5-8 m (+ 0,15 contre + 1,93) ;
2. dans notre calcul de valeur, les autres termes inchangés, le risque de perte réel ne suffit pas à produire ce choix : la règle qui le pèse n'atteint qu'un tiers environ de la préférence réelle entre 12 m et plus et 5-8 m, et sert en moyenne des joueurs moins libres. Ce que le vrai passeur cherche de plus n'est pas établi ;
3. dans notre match, une réception avec un adversaire proche au départ ne coûte presque rien (84,2 contre 86,2 % de ballons gardés ; réel 71,7 contre 88,7). Selon la distance **à la réception** : non mesuré.

**Zone saturée** : chiffre connu non retrouvé (brut − 0,8 point [− 2,7 ; + 0,9], connu + 3,1 ± 1,1) : aucune conclusion sur le double compte ; le chiffre qui fonde la constante `SATURATED_EXTRA_LOSS_PASS` est à remesurer avec la même définition (D-140).

**Suite** (DEC-338, DEC-339) : question close au `L190`, aucun autre essai ; D-137 reste ouverte (porteur `L27`), D-139 (`L27`) et D-140 (`L190e`) ouvertes, D-59 au `L190e` (propriétaire, 29/12/2026 : « A ») ; rendez-vous porte 4 ; aucun ticket créé (DEC-108). Le reste du `L190` (suite avec centre, plan, espace devant le receveur) n'est pas touché.

## Points à vérifier à l'écran

Aucun : le jeu n'a pas changé.

## Décisions de Fred

- DEC-337 (niveau 3, formes « à l'arrivée ») : écartée par l'étape 1.
- DEC-338 (niveau 3) : validée par le propriétaire le 29/12/2026 (« A »), appliquée jusqu'au calcul à blanc.
- DEC-339 (niveau 3) : son point (2) s'applique, prévu par la DEC-338 validée ; porteur de D-139 : `L27` (DEC-340, propriétaire, 29/12/2026).
- DEC-340 (niveau 3) : ordre du chantier « circuits de jeu », validée par le propriétaire le 29/12/2026 (« A ») ; hors de ce ticket, inscrite ici parce qu'elle en est la suite.

## Estimation

Analyse et contrat (avis de Fred) 45 min ; sonde de l'étape 1, tests, lecture 1 h 30 ; règle, tests 1 h ; série, documentation, clôture 1 h 15. **Total ≈ 4 h 30**, confiance faible ; au-delà de 4 h : gardé en un seul ticket parce que la DEC-336 interdit un nouveau ticket de mesure seule. Temps machine à part : étape 1 environ 15 min sur GitHub ; étape 2 environ 1 h ; suite complète environ 30 min.

Durée réelle : environ 2 h 15 de travail effectif contre 4 h 30 (− 50 % ; approchée, déduite de l'horloge). Écart : règle refusée avant le code, donc ni règle, ni série de jugement, ni documentation du moteur. Machine à part : deux séries de 36 matchs (15 à 20 min chacune, GitHub), lectures 10 min chacune, suite complète environ 30 min.

## Comments

- 29/12/2026, Claude : créé à la reprise (DEC-336, propriétaire : « A »).
- 29/12/2026, Claude : étape 1 (V1 établi, V2 manqué), puis dernier essai (DEC-338, propriétaire : « A ») : P1 et P2 établis, calcul à blanc refusé sur quatre points ; pas de code. Une lecture sans vote (origine du gain) a été corrigée après un arrêt du programme sur les passes au gardien ; aucun point qui vote n'a changé.
- 29/12/2026, clôture, passage 1 : contrôle qualité `VALIDÉ` ; expert `APPROVED_WITH_RESERVATIONS`. A1 (FOND) : trois dettes sans porteur net ; soumise au propriétaire avec la répartition proposée par l'expert (D-137 au `L27`, D-59 et D-140 au `L190e`, rendez-vous porte 4), réponse du 29/12/2026 : « A » ; inscrite. A2 à A4 (RÉDACTION) : portée de la conclusion, statuts de D-138 et D-139, calcul des passes au sol ajouté au script du portrait ; corrigées. A5 (facultatif) : corrigé. Contrôle qualité, réserves non bloquantes : invariant de test sur la passe au gardien corrigé ; tests du suivi « ballon perdu » demandés avant de réutiliser D-139 ; fonctions qui impriment les verdicts et branchement « zone saturée » sans test propre, notés dans la fiche `L190`.
- 29/12/2026, clôture, passages 2 et 3 : expert `APPROVED` sans réserve (passage 3 : même contenu, empreinte limitée au code, aux tests, à `CLAUDE.md` et au tableau) ; contrôle qualité `VALIDÉ` ; clôture `VALIDÉ`.
