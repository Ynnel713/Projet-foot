# L101: Gardien sur balle en profondeur : sortir plutôt que reculer

**Lot créé le 09/12/2026** (visionnage d'un match par le propriétaire : incohérences jugées rédhibitoires ; propositions de tickets analysées et tranchées par Claude, confrontées au code réel). Constat à l'écran : sur une balle en profondeur trop longue pour l'attaquant, le gardien, plus avancé que lui et plus près du ballon, recule au lieu de sortir.

**Ce qui existe déjà, lu dans le code (09/12/2026), à confirmer par le diagnostic :**

- La sortie sur ballon libre existe (`gardien.SORTIE`, tickets `03d`, `L35`, `L35b`) : course comparée au point de contact, marge de sortie selon Rushing Out (0,80 s à 25, 0,15 s à 90), distance maximale de sortie, sortie engagée sans demi-tour, sorties inattendues selon Eccentricity.
- Causes possibles à départager : la passe en vol n'est pas encore un « ballon libre » pour le gardien (il attend qu'elle retombe), la distance maximale de sortie est trop courte pour un gardien déjà avancé, ou la marge de sortie le fait renoncer quand l'attaquant est encore loin derrière.

**What to build :**

1. **Diagnostic d'abord (mesure, jeu inchangé)** : balles en profondeur dans le dos de la défense où le gardien est le premier au ballon d'après les temps de course ; pour chacune, décision du gardien (sortir, rester, reculer), cause du refus, issue (ballon au gardien, à l'attaquant, en touche ou en sortie de but). Repère réel à rechercher (part des ballons en profondeur interceptés par le gardien).
2. **Correction selon la cause, proposée au propriétaire** : le gardien qui gagne la course au point de chute sort dès que la passe part (lecture selon Anticipation), sans reculer d'abord ; Rushing Out règle toujours jusqu'où il ose aller.
3. **Reculer reste possible** quand l'attaquant gagne la course : le gardien se replace alors pour le face-à-face (`L100`).

**Attributs :** Rushing Out (tendance), Anticipation (lire la passe), Acceleration et Pace (course), Decisions. Rayons existants. Rayons et règle anti double comptage : `docs/CARTE_ATTRIBUTS_V2.md`.

**Blocked by :** aucun lot ouvert.

**Lien :** `L35`, `L35b` (sorties, livrés), `L100` (face-à-face si l'attaquant gagne), `L51` (profondeur tenue par les centraux), `L67` (fautes du gardien sur ballon libre).

**Bloque :** `L80`.

**Status:** livré (26/12/2026), validé expert + QC ; fusion dans `main` après la porte 3 (lancé le 26/12/2026, phase 3, après le `L199`)

**Autorisation :** lancé le 26/12/2026 sous la délégation du propriétaire du même jour, qui a pris fin avec « Je reprends le contrôle ». Étape 1 poursuivie sur son accord : « Corrige l'outil puis lance la mesure sur 100 matchs ». La correction se choisit ensuite avec lui, après l'avis de Fred ; les réserves de fond de l'expert lui sont soumises une par une.

**Classification :** systémique (la sortie du gardien change les face-à-face, les ballons longs et la profondeur) ; fusion après la porte 3 (`L106`).

**Critère d'arrêt :** hypothèses fausses à l'étape 1 : pas de code, question en dette. Après le code, garde confirmée hors bande au rejeu : retrait.

## Étape 1 : diagnostic (moteur du `L164d`, aucun changement ; contrat du 26/12/2026)

- **Épisode** : passe adverse (tirs et ballons déviés exclus ; une remise ou un dégagement de la tête compte comme passe) que le gardien pourrait toucher avant tout adversaire (passeur exclu) et tout partenaire, au départ de la passe. Vrai vol du ballon, temps d'arrivée commun, hauteurs du moteur (tête en saut ; mains si le ballon est dans sa surface), portées du moteur (1 m pour le receveur visé et les défenseurs, 0,41 m pour les autres, gardien compris).
- **Population B**, celle qui décide : il doit courir (point à plus de 5 m de lui), il a au moins sa marge d'avance (`rush_margin_s`, Rushing Out) et le point est à sa portée (`rush_max_from_goal_m`).
- **H1, la question vient trop tard** : tant que le ballon est à plus de 15 m et un partenaire plus près (`cerveau.CHASE_RADIUS_M`), il ne se demande pas s'il doit sortir ; quand il se le demande enfin, il n'est plus premier avec sa marge (ou la passe est finie).
- **H2, posée dès le départ, sa course dirait non**, en trois causes exclusives : **a** jugée au point visé, vers l'arrêt du ballon, et non là où il peut le prendre ; **b** un adversaire coupe, au contact ; **c** refus dû au seul passeur, compté parmi ses rivaux.
- Lecture : une cause **compte** si la borne basse à 95 % de sa part dans B dépasse 15 %, est **négligeable** si la borne haute est sous 15 %, **ambiguë** sinon. Seuil passé de 50 à 15 % après le pilote et avant la série : H2 est découpée en trois causes exclusives, qui ne peuvent pas dépasser 50 % ensemble.
- **H2b et H2c sont des minimums** (contrôleur de sonde, écrit avant l'ouverture du résultat) : `gardien.race` n'examine la coupe au contact que si la course au point visé est gagnée ; un ballon classé H2a peut cacher une coupe, d'un adversaire ou du passeur. Sous 15 %, elles se lisent « non établies, peut-être masquées par H2a », jamais « négligeables ». Si H2a compte, la correction doit vérifier que ni l'un ni l'autre ne refuse ensuite la sortie au contact.
- **Écartés de B à la lecture** : épisodes que personne ne touche et qui finissent avant l'instant prévu pour le gardien (ballon sorti avant lui) ; leur nombre est donné (0 dans le pilote).

| Résultat | Suite |
|---|---|
| H1 compte | la question posée dès le départ de la passe |
| H2a compte | la course jugée au point de prise |
| H2c compte | le passeur retiré des rivaux tant que sa passe s'éloigne |
| H2b compte | relire le calcul au contact avant toute correction |
| aucune ne compte | pas de correction, dette |
| une ambiguë | dite telle quelle à Fred et au propriétaire ; extension possible, graines 2 600 à 2 699 |

Les causes qui comptent se traitent dans **une seule** correction : H1 et H2 s'enchaînent, l'une sans l'autre ne ferait pas sortir le gardien.

- **Puissance** : environ 0,6 ballon par match dans B, soit environ 60 en 100 matchs ; demi-intervalle d'environ 12 points à 50 %, 10 points à 20 %.
- **Repère réel** (StatsBomb, 60 matchs) : 1,83 sortie « Keeper Sweeper » par match, dont 1,5 ballon capté et 0,33 dégagé. Rapporté, jamais une cible (règle d'or).
- **Contrôle de sonde** (26/12/2026) : À CORRIGER. Corrigé : tête des joueurs oubliée, mains du gardien hors de sa surface, passeur mêlé aux autres causes, H1 vraie presque par construction (remplacée par la mesure du retard), filtre de vitesse à 9,5 m/s, ballons déviés comptés comme passes, toucheur non relevé. Relue : SÉRIE POSSIBLE, avec la règle de lecture ci-dessus.
- **Connu avant la série** (18 matchs, graines 0 à 17, `L101-validation.log`) : B 11 ballons ; H1 73 % ; H2a 82 %, H2b 0 %, H2c 18 % ; il ne part jamais 10 fois sur 11, recule 11 fois, l'adversaire prend le ballon 9 fois. Série sur les graines 2 500 à 2 599, sans usage connu.
- **Limites déclarées** : les attaquants signalés hors-jeu comptent comme rivaux, comme dans le moteur ; les dégagements comptent comme passes.
- Instrument : `mesures/l101_sonde.py`, sans tirage ajouté ; 18 empreintes sur 18 ; vol prévu et vol réel identiques ; 1,1 % des 20 248 touches relevées arrivent plus de 0,2 s avant le premier instant prévu.

### Résultat de l'étape 1 (26/12/2026, 100 matchs, graines 2 500 à 2 599, PC, 908 s)

Relevés : `L101-serie.log`, `L101-lecture.log`. B : 47 ballons (0,47 par match, moins que les 0,6 prévus), aucun écarté par le filtre.

| Part dans B | Valeur | Lecture |
|---|---|---|
| H1, la question vient trop tard | 70,2 % [55,3 ; 83,6] | compte |
| H2a, course jugée au point visé | 72,3 % [57,5 ; 84,7] | compte |
| H2c, refus dû au seul passeur | 27,7 % [15,8 ; 41,3] | compte, de peu |
| H2b, un adversaire coupe | 0 | non établie, peut-être masquée par H2a |
| Course accordée d'emblée | 0 | |
| Ne part jamais au ballon | 80,9 % [68,1 ; 91,8] | |
| Recule d'au moins 1 m | 89,4 % [80,0 ; 97,6], médiane 9,2 m | |
| L'adversaire prend le ballon | 74,5 % [62,2 ; 85,2] | |

- Le gardien a 1,2 s d'avance en médiane ; le ballon est prenable à 2,5 s, il ne se pose la question qu'à 1,9 s ; 77 % des points sont hors de sa surface.
- Parti (9 fois), il prend le ballon 5 fois ; resté (38 fois), l'adversaire le prend 32 fois. Comparaison descriptive, 9 cas seulement.
- **Suite selon la table** : les trois causes se traitent dans une seule correction, à proposer par Fred puis au propriétaire. Aucun code écrit.

## Étape 2 : correction (Fred, niveau 3 ; validée par le propriétaire le 26/12/2026 : « Oui, applique la règle avec le temps de réaction »)

**Règle unique, pour tous les ballons libres** : le gardien sort s'il touchera le ballon, sur son vrai vol, avant tout adversaire (avec sa marge de Rushing Out) et avant tout partenaire, dans sa distance maximale. Sur une passe adverse, il se pose la question dès qu'il l'a lue (`reaction_delay_s`, 0,4 à 1,0 s selon Anticipation), sans condition de distance. Il court au point de prise, sans freiner si le ballon ne l'attend pas. Elle remplace la course au point visé et `gardien.contact` ; aucune constante nouvelle. Le passeur suit la règle de contact du moteur : il ne compte pas tant que sa passe s'éloigne de lui.

- **Vérifié dans les relevés** : aujourd'hui 6,46 sorties par match, 24,3 % réussies (`L164d-banc-100.log`) ; avance au-delà de la marge d'au moins 0,4 s dans 32 cas sur 47, 0,7 s dans 23 : la moitié aux deux tiers des cas resteraient gagnables après le délai.
- **Sonde à corriger d'abord** : 3 cas sur 47 finissent en 0,3 à 0,4 s, touchés par un adversaire prévu bien plus tard ; cause probable, le passage du ballon entre deux instants (défaut du `L195`). Le verdict de l'étape 1 tient sans eux.
- **Étape 0, sans code** : sonde corrigée, graines 2 500 à 2 599 rejouées ; part de B encore gagnable après le délai et avec la marge : au moins 40 %, on code ; sinon propriétaire.
- **Critères** (graines 2 500 à 2 699, deux moteurs, environ 94 cas ; **estimation remplacée**, voir « Puissance » et le troisième passage) : K1, part de B prise par le gardien, 11 % aujourd'hui, borne basse de la hausse d'au moins 10 points ; K2, recul d'au moins 1 m, 89 % aujourd'hui, borne basse de la baisse d'au moins 15 points ; K3, parti, il prend le ballon : borne basse au-dessus de 50 % ; contrôle : cas encore gagnable après le délai, il part, au moins 95 %.
- **Gardes** (bande DEC-155, rejeu 100 à 199) : sorties perdues par match, tirs dans les 5 s et buts dans les 15 s après une sortie ; batterie des 12, face-à-face compris, DC, MDC, `ECRAN-01` ; demi-tours en sortie ; durée + 5 % au plus.
- **Arrêt** : un critère manqué ou une garde confirmée : correctif retiré, propriétaire, pas de seconde version (issue incertaine : **DEC-296**).
- **Risques** : `L35b` avait échoué sur une partie de l'idée (courir au point de contact en freinant) ; Anticipation agit aussi par `pass_readers` : départs comptés par voie ; jeu du gardien hors de sa surface laissé au `L102`.
- **Délai de réaction** : 1,0 / 0,78 / 0,44 s à Anticipation 11 / 55 / 85 (Fred a corrigé ses premiers chiffres : courbe centrée sur 62).
- **Sonde** : les trois cas suspects sont des receveurs à 2 m du ballon, touchés à quelques centimètres de la portée calculée ; ils finissent avant la réaction du gardien et comptent donc comme non gagnables. Ajouts : passage du ballon entre deux instants, gain encore possible après le délai.

### Résultat de l'étape 0 (26/12/2026, graines 2 500 à 2 599, moteur inchangé, 962 s)

B : 40 ballons ; encore gagnables après le délai : **57,5 %** [42,9 ; 71,1], au-dessus du seuil de 40 % : on code. H1 70 %, H2a 75 % comptent toujours ; H2c 25 % [12,5 ; 39,1] devient ambiguë, sans effet sur la règle, qui traite les trois causes. Relevé : `L101-etape0.log`.

### Protocole des mesures (écrit pendant le premier contrôle de l'outil, 18 matchs déjà lancés sur le nouveau moteur, résultats pas encore lus)

- **Contrôle de l'outil** : 18 matchs, graines 0 à 17, deux moteurs ; empreintes du moteur d'avant égales à celles du pilote.
- **Essai court** : graines 2 700 à 2 749, deux moteurs. Pas de série si la part de B prise par le gardien ne monte pas, ou si les sorties perdues par match montent de plus de 25 % (**remplacé par DEC-296** : bande DEC-155, sorties d'au moins 1 m). Aucun autre verdict.
- **Série** : graines 2 500 à 2 699, deux moteurs, `l101_sonde.py comparer`, critères K1 à K3, contrôle, G1 et G3 ci-dessus ; G1 et G3 en bande DEC-155. Une sortie se compte une fois par ballon libre ; perdue : un adversaire touche le premier.
- **Corrigé au contrôle de l'outil (18 matchs), avant l'essai court** : les demi-tours passaient de 0,2 à 3,3 par match. Cause : le calcul exigeait un point exact au bord de la portée, que le gardien lancé dépassait ; il se croyait en retard de 3 s à un mètre du ballon. Le premier contact se juge maintenant par la même question que le `L164d` (« peut-il l'avoir à sa portée à cet instant ? », `movement.first_within_s`), sans constante nouvelle. Sonde : un ballon qu'il vient de toucher lui-même ne compte plus comme demi-tour, dans les deux moteurs.
- **Batterie** (G2) : `bench_series`, graines 0 à 99 contre le `L164d`, rejeu 100 à 199 si alerte. G4 : durée des séries, mêmes conditions.

### Contrôle de sonde de l'étape 2 (26/12/2026) : À CORRIGER, six points repris avant l'essai court

**Écrit après lecture de 18 matchs du nouveau moteur** (graines 0 à 17, jouées sur trois états de l'outil ou du moteur ; deux lus). Les seuils de K1, K2, K3 n'ont pas bougé ; la définition de K1 et K3 est devenue plus sévère, et la règle d'issue ambiguë est nouvelle.

1. **« Pris » voulait dire « touché en premier ».** K1 et K3 se lisent maintenant sur **« gardé »** : touché le premier par le gardien, et au toucher suivant il le tient, un partenaire l'a ou le ballon est sorti ; repris par un adversaire : perdu. « Touché le premier » et « touché puis perdu » sont donnés à côté. Pas de seconde sortie comptée tant que l'issue n'est pas connue.
2. **Même calcul de premier contact que le moteur corrigé**, pour les deux moteurs ; le passeur compte une fois sa passe sortie de sa portée. Écart restant : la sonde donne 1 m de portée à tous les défenseurs, le moteur aux seuls lecteurs de la passe (B n'en est que plus petite). B est donc à recompter : la part encore gagnable de l'étape 0 (57,5 %) vient de l'ancien calcul et se relit sur la série.
3. **Contrôle à 95 %** : il porte sur la valeur ; chaque échec est imprimé et relu, seul un échec non expliqué par un écart déclaré compte.
4. **Puissance** (simulation du contrôleur, 200 matchs, environ 80 ballons par moteur et non 94) : si le gardien prend 70 % des ballons encore gagnables, K1 0,93, K2 0,77, K3 0,77 ; à 80 % : 0,97, 0,74, 0,99. K2 ne dépasse pas 0,8 même avec une règle parfaite (il compte le recul d'avant la lecture de la passe) ; donné à côté, sans seuil : recul après le délai sur les ballons encore gagnables. Issue ambiguë : voir le second passage.
5. **Neutralité** : nouveau moteur avec et sans sonde, empreintes égales sur 3 matchs ; moteur d'avant, 18 sur 18 contre le pilote ; sur la série, 100 attendues contre l'étape 0.
6. **Sorties, contrôle fait sur 18 matchs** (`L101-controle-outil.log`) : ancien moteur, 6,44 sorties par match (banc : 6,46) et 21,6 % gardées (banc : 24,3 % réussies, 100 matchs). Issues, demi-tour, tir et but atteints ; « perdu ensuite » dans le nouveau moteur seulement (3 cas). Relues dans le relevé : 8 sorties de l'ancien moteur, 8 du nouveau et 3 ratés, sur leurs champs, pas à l'écran. Demi-tours de l'ancien moteur : 3,4 % des sorties contre 7,9 % au banc, définition différente.

**Lu sur ces 18 matchs, sans valeur de verdict** : seulement 10 et 5 ballons B ; sorties gardées 1,39 -> 3,17 par match ; demi-tours 0,22 -> 0,56, au-dessus de la bande de G3. Le compte « perdues 3,56 -> 1,22 » lu d'abord était faux et trompeur : voir le second passage.

Aussi : tirs et buts suivis après chaque ballon B, sorti ou non ; surface jugée à la place du ballon en fin de sortie ; filtre des ballons sortis et bande DEC-155 appliqués ; moteur enregistré ; `ECRAN-01`, DC et MDC lus avec la batterie. « Sorties disputées », « très disputées », « course gagnante masquée » et « ballons libres à sa portée laissés » changent de définition : non comparés (le dernier passe de 67,8 à 1 045 par match au banc : le gardien se pose maintenant la question sur tout ballon libre, ce n'est pas un comportement). Les ballons B des deux moteurs sont deux populations, pas les mêmes ballons. Les graines 2 500 à 2 599 de l'ancien moteur sont déjà connues. L'essai court peut seulement arrêter, jamais valider.

#### Second passage du contrôleur (26/12/2026) : À CORRIGER ; deux comptages corrigés, trois règles à trancher

- **Corrigé** : une passe sortie du terrain comptait comme une sortie perdue (le moteur efface alors le passeur). Un ballon B repris par son passeur compte maintenant comme pris par l'adversaire.
- **Corrigé** : l'ancien moteur compte beaucoup de sorties d'un instant (0,2 s ou moins, gardien à 10 m du ballon en médiane), invisibles à l'écran. La distance courue est relevée ; les lignes G1 sont données sur les sorties d'au moins 1 m, le compte brut à côté.
- **Rejoué sur les 18 mêmes matchs** (`L101-controle-outil.log`) : sorties perdues, au moins 1 m, 0,83 -> 1,22 [écart - 0,28 ; + 1,06] ; suivies d'un tir 0,28 -> 0,78 [- 0,06 ; + 1,17] ; compte brut 2,89 -> 1,22. Aucun avantage établi sur les sorties perdues, et peut-être une hausse. Tirs des deux équipes 36,0 -> 33,5 et buts 6,8 -> 5,4 par match, écarts non établis.
- **Neutralité** : 18 empreintes sur 18 pour l'ancien moteur ; 3 sur 3 pour le nouveau contre des matchs joués sans sonde (« 3 sur 18 » au relevé : la référence n'en contient que 3).
- **À trancher par le propriétaire, car proposé après avoir vu ces 18 matchs** : (a) G1 lue sur les sorties d'au moins 1 m ; (b) critère tenu si tout l'intervalle dépasse le seuil, manqué si tout l'intervalle est en dessous, ambigu sinon ; (c) essai court arrêté sur la bande DEC-155 des sorties perdues d'au moins 1 m au lieu de + 25 %. Tant que ce n'est pas tranché, les règles de l'étape 2 restent celles d'origine.
- **Risques avant la série** : G3 déjà en alerte sur 18 matchs ; moins de ballons B avec le nouveau moteur (5 contre 10, compatible avec le hasard) : si cela se confirme, puissance de K2 environ 0,6.

#### Avis de Fred (26/12/2026, niveau 3, au propriétaire) et mesure M1 : les demi-tours

- **Règles de mesure** : Fred accepte (a), (b) et (c), avec des verrous. (a) Compte brut et part perdue donnés à côté. (b) Pour K1 à K3 seulement ; ambigu : pas de fusion, retrait par défaut sauf décision du propriétaire ; aucun match ajouté sans son accord. (c) « Passé » veut dire « pas de gros dégât », jamais « sans effet ». Non encore tranché par le propriétaire.
- **M1, relire chaque demi-tour avant toute série** (18 mêmes matchs, moteur inchangé, `l101_demi_tours.py`, `L101-demi-tours.log`). Règle de Fred, écrite avant la relecture : 5 défauts ou plus sur 10, la cause est montrée au propriétaire, qui autorise ou non une seule correction de calcul.
- **Résultat : 9 défauts sur 10** au sens de Fred (7 sauts du calcul de plus de 0,3 s en un pas, 2 contacts introuvables) ; 1 gardien devancé peu à peu. Personne n'a touché le ballon entre les deux pas.
- **Lecture des traces (interprétation, pas encore vérifiée par une correction)** : le gardien vise le tout premier instant où il peut toucher le ballon, donc sans aucune marge ; il court sans freiner, manque le ballon de quelques dizaines de centimètres, et le calcul suivant doit le faire revenir en arrière (0,2 s devient 1,6 à 4 s). Deux cas (match 5) ont une autre part : il ne pouvait pas encore agir après une action (0,2 à 0,6 s), ce que la course ignore.
- **Vu en même temps, non expliqué** : 15 des 22 sorties perdues d'au moins 1 m du nouveau moteur suivent un ballon qu'il venait de toucher lui-même (37 sorties de ce type, contre 15 et aucune perdue avec l'ancien). La sonde ne compte pas de demi-tour dans ce cas : G3 est donc sous-comptée.
- **Durée** : 167 s contre 218 s pour 18 matchs, une seule mesure ; G4 (+ 5 %) est à vérifier sans sonde avant la série.
- **État** : essai court et série non lancés, aucune correction codée après M1, rien de commité.

#### Correction de la course (26/12/2026)

- **Accord** : question posée, « Est-ce que je corrige ce défaut avant l'essai sur 50 matchs, ou est-ce que je retire la nouvelle règle ? » ; réponse du propriétaire : « Oui, corrige ce défaut avant l'essai ». L'accord porte sur le gardien qui manque le ballon et fait demi-tour.
- **Cause, prouvée hors match** (`l101_course.py`, gardien et ballon seuls) : le temps d'arrivée suppose l'élan de côté compensé (`movement._gap_m`), l'exécution courait droit vers le point. 400 ballons au sol : 211 touchés normalement, 158 après un saut du calcul, 31 perdus ; élan compensé, 400 touchés. Relevé gardé, 300 scènes (`L101-course.log`) : au sol 161 -> 300 ; en l'air 151 -> 297, 2 perdus, 1 après un saut.
- **Correction** : `movement.way_to`, direction de course tirée du même modèle que le temps d'arrivée, lue par `cerveau._keeper`. Aucune constante. Test de courses entières ajouté, en échec sans la correction.
- **Pas 1 de Fred, 18 mêmes matchs** (règle écrite avant : au plus 3 demi-tours « défaut ») : **3** (9 avant), tenu de justesse. Les 3 viennent de l'autre défaut : un gardien qui ne peut pas encore toucher le ballon (0,1 à 0,2 s restantes) et que la course croit déjà arrivé. `L101-direction.log`, `L101-demi-tours-2.log`.
- **Lu en même temps, sans valeur de verdict** : demi-tours 0,22 -> 0,17 par match ; ballons gardés 1,39 -> 3,22 ; perdues d'au moins 1 m 0,83 -> 0,83 ; tirs 36,0 -> 36,1. 13 des 15 sorties perdues suivent encore sa propre touche. 10 et 6 ballons B seulement.
- **Second défaut, non corrigé, au propriétaire** (Fred, niveau 3, le recommande) : le premier contact de chacun ne compterait qu'à partir du moment où il peut toucher le ballon (`control_ban_until_s`, `unsettled_until_s`, `offside_out_until`, `down_until_s`), par une seule fonction commune au contact et à la course. Risque nommé par Fred : le gardien pourrait reculer sur un ballon qu'il vient de relâcher. Contrôle prévu, pas 2, contre le pas 1 : ballons relâchés repris par l'adversaire, reculs et tirs dans la bande DEC-155 ; sinon cette partie est retirée et devient une dette.

#### « Peut-il jouer ce ballon ? » (26/12/2026)

- **Accord** : question posée, « Est-ce que je corrige aussi ce second défaut avant l'essai (recommandé), ou est-ce que je passe directement à l'essai ? » ; réponse du propriétaire : « Oui, corrige aussi ».
- **Codé** : `portee.can_touch_from_s`, une seule règle lue par le contact (`match`) et par la course du gardien (`anticipation.first_touch`, instant du match passé par `gardien.race`) ; à terre, le joueur ne court qu'une fois relevé. Elle vaut pour le gardien, ses partenaires et les adversaires. Aucune constante. Deux tests ajoutés ; tests du gardien, de l'anticipation et du registre : 109 passés. Suite complète non lancée.
- **Pas 2 de Fred, règle écrite avant la mesure** : 18 mêmes matchs, contre le pas 1 (course corrigée seule). Gardé si aucune sortie n'est décidée sur un contact prévu avant qu'il puisse toucher le ballon, et si les ballons relâchés repris par l'adversaire, les reculs et les tirs qui suivent restent dans la bande DEC-155. Sinon cette partie est retirée, devient une dette, et l'essai se fait avec le pas 1. Relevé : `L101-contact-possible.log`.
- **Résultat du pas 2** (18 matchs, contre le pas 1) : **tenu**. Pas de sortie décidés trop tôt 52 -> 0 ; ballons relâchés repris par l'adversaire 1,78 -> 1,78 par match (bande 0,61) ; reculs d'au moins 1 m 2,89 -> 2,67 (bande 0,77) ; tirs qui suivent 0,94 -> 1,00 (bande 0,40).
- **Lu en même temps contre l'ancien moteur, sans valeur de verdict** : ballons gardés après une sortie 1,39 -> 3,39 par match ; perdues d'au moins 1 m 0,83 -> 0 ; demi-tours 0,22 -> 0 ; tirs 36,0 -> 35,3 (non établi) ; buts 6,8 -> 5,0 (écart -3,4 à -0,2). Issues des 66 sorties du nouveau moteur : gardien 63, personne 2, adversaire 1. Aucune sortie perdue sur 18 matchs : le gardien ne se trompe presque jamais, ce qui rejoint la remarque du propriétaire sur l'erreur de jugement, à traiter après la règle de base.

#### Troisième passage du contrôleur (26/12/2026) : À CORRIGER, trois points avant l'essai court

- **Zéro sortie perdue : vrai, mais surtout parce qu'il ne tente plus.** Ballons relâchés par le gardien puis repris par l'adversaire : 34 (ancien moteur), 32 (pas 1, dont 13 où il était sorti), 32 (nouveau, aucun où il était sorti). G1 devient presque vide par construction ; elle se cite avec les ballons relâchés, les suites des ballons B, les tirs et les buts.
- **Corrigé dans la sonde** : (1) un ballon qui sort vite du terrain était pris pour un ballon arrêté (match 16, 34,76 min) ; (2) causes affichées lues à l'instant du match ; (3) demi-tours après sa propre touche comptés sur une ligne à part, G3 inchangée ; (4) bande DEC-155 aussi sur le compte brut ; (5) compteur « sorties trop tôt » réservé au nouveau moteur : pour l'ancien, dont la course n'est pas un contact, il n'a pas de sens.
- **G4, mesure précisée avant sa lecture** : temps processeur par match, sans sonde, 36 matchs par moteur (graines 0 à 35) en ordre avant, après, après, avant ; écart relatif apparié par match. Seuil inchangé, + 5 %.
- **Ce que les critères mesurent** : le contrôle à 95 % vérifie que le code applique la règle, pas que la règle est bonne (presque le même calcul des deux côtés). K1 et K3 lisent l'issue réelle du match, mais sur des ballons choisis par le même modèle ; à côté de K1 : sorties gardées par match et ballons gagnables hors B. K3 n'a pas de cas dans l'ancien moteur : seule la borne basse du nouveau se lit.
- **Étape 0** : reste valable comme feu vert ; pas comme point de départ chiffré. K1 et K2 partent du côté « avant » de la série. Si la part encore gagnable après le délai y tombe sous 40 %, le verdict de l'étape 0 est caduc : arrêt et retour au propriétaire.
- **Rejoué après correction** (`L101-controle-3.log`, 18 matchs) : mêmes empreintes qu'avant pour les deux moteurs, et mêmes empreintes avec et sans sonde (18 sur 18 chacun) ; aucun demi-tour, y compris après sa propre touche. **G4 tenue** : 151,2 -> 154,8 s de processeur par match, + 2,4 % [+ 1,4 ; + 3,4] sur 36 matchs, pour + 5 %.
- **Quatrième passage : SÉRIE POSSIBLE** (26/12/2026) pour l'essai court, et pour la série de 200 matchs si la sonde (sha256 `6ad7acfdb751fe86`) et les deux moteurs restent inchangés, si l'essai passe la règle (c), si chaque ligne « resté malgré tout » est expliquée, et si l'ancien moteur redonne 100 empreintes de l'étape 0.
- **Règles de mesure tranchées par le propriétaire (26/12/2026, avant l'essai court)**, une question chacune, options « (Recommandé) » choisies :
  - (a) « Au moins 1 m » : G1 se juge sur les sorties où le gardien a couru au moins 1 m ; compte brut donné à côté.
  - (b) « Retirer, sauf votre avis » : K1 à K3, critère tenu si tout l'intervalle dépasse le seuil, manqué si tout l'intervalle est en dessous, incertain sinon ; incertain : règle retirée, sauf décision du propriétaire au vu des chiffres ; aucun match ajouté sans son accord.
  - (c) « Au-delà du hasard » : l'essai court s'arrête si les sorties perdues d'au moins 1 m dépassent la bande DEC-155 (et non + 25 %), ou si la part de B gardée ne monte pas. Le passer ne valide rien.

#### Essai court (26/12/2026, graines 2 700 à 2 749, 50 matchs par moteur, `L101-essai.log`) : passé, sans valeur de validation

- **Règle (c)** : sorties perdues d'au moins 1 m 1,26 -> 0,14 par match (bande 0,28) ; ballons B gardés 0 sur 33 -> 71,4 % de 21. Aucune ligne « resté malgré tout ».
- **Lu à côté** : gardés après une sortie 1,48 -> 3,56 par match ; demi-tours 0,28 -> 0,06 ; après sa propre touche 0,02 -> 0,14 ; tirs 34,7 -> 34,4 et buts 5,9 -> 5,4, non établis.
- **Hors bande, à surveiller** : ballons relâchés par le gardien puis repris par l'adversaire 1,54 -> 2,12 par match [+ 0,08 ; + 1,10], bande 0,52. Ce n'est pas une règle d'arrêt de l'essai ; aucun critère n'est changé. Écrit avant la lecture de la série : cette ligne y sera relue sur 200 autres matchs et soumise au propriétaire avec le verdict si elle sort encore de sa bande.
- **K2 fragile** : recul 97,0 -> 71,4 %, écart - 25,5 [- 47,6 ; - 5,9] pour une borne à - 15 ; la série peut rester incertaine.

#### Série (26/12/2026, graines 2 500 à 2 699, 200 matchs par moteur, `L101-serie-200.log`) : K2 incertain

Conditions du contrôleur tenues : sonde et moteurs inchangés (mêmes sha256), 100 empreintes de l'étape 0 retrouvées, aucune ligne « resté malgré tout ». Part encore gagnable après le délai, ancien moteur : 55 ballons B sur 88 (63 %), au-dessus de 40 %.

| Critère ou garde | Ancien -> nouveau | Seuil | Lecture (DEC-296) |
|---|---|---|---|
| **K1**, B gardé | 6,8 -> 58,6 %, + 51,8 [+ 40,6 ; + 62,9] | + 10 | **tenu** |
| **K2**, B, recul d'au moins 1 m | 90,9 -> 72,7 %, - 18,2 [- 27,8 ; - 8,6] | - 15 | **incertain** : retrait par défaut, sauf décision du propriétaire |
| **K3**, parti, il garde | 86,6 % [78,0 ; 94,3] | 50 % | **tenu** |
| Contrôle, encore gagnable : il part | 100 % | 95 % | tenu |
| **G1**, perdues, au moins 1 m, par match | 1,21 -> 0,13 (tir 0,66 -> 0,17 ; but 0,23 -> 0,10) | bande | tenue |
| **G3**, demi-tours par match | 0,38 -> 0,09 (après sa propre touche 0,04 -> 0,14, à part) | bande | tenue |
| **G4**, temps de calcul | + 2,4 % [+ 1,4 ; + 3,4] | + 5 % | tenue |

- **Ballons relâchés repris par l'adversaire** : 1,86 -> 2,08 par match [- 0,05 ; + 0,47], bande 0,25 : dans la bande, l'alerte de l'essai n'est pas confirmée. Tirs 35,3 -> 34,6 et buts 5,7 -> 5,4 : non établis.
- **Annoncé sans seuil avant la série** (contrôle de sonde, point 4) : sur les ballons B encore gagnables, recul après avoir lu la passe 96,4 -> 22,2 %, - 74,1 [- 84,8 ; - 62,6]. Ne remplace pas K2.
- **Calcul exploratoire, fait après la lecture, pour comprendre et non pour juger** : 10 des 14 ballons où il recule encore après lecture sont gardés ; recul médian sur B 10,0 -> 1,8 m ; K2 compte aussi le recul d'avant la lecture (35 -> 36 ballons) et celui sur les ballons qui ne sont plus gagnables (28 sur 33 -> 29 sur 36). Les ballons des deux moteurs ne sont pas les mêmes.
- **Avis de Fred (niveau 3, au propriétaire après la batterie)** : garder si la batterie ne confirme aucune garde ; il a conçu la règle et le seuil de K2. Hausse des ballons relâchés repris : « possible, non établie », à relire à la porte 3. Recul d'avant la lecture : dette à diagnostiquer, `gardien.approach_anchor` le place dès le départ de la passe selon son arrivée, alors qu'il attend de l'avoir lue pour sortir. Le gardien calcule presque sans erreur, quel que soit son niveau : limite connue, pas réussite ; pour l'erreur de jugement, attention à ne pas compter Anticipation deux fois.
- **Relevé de l'étape 1 écrasé puis refait** : `L101-serie.log` avait été remplacé par celui-ci ; régénéré depuis `L101-serie.json`, intact, avec la sonde d'aujourd'hui : 47 ballons B et mêmes parts que le tableau de l'étape 1 ; bornes d'intervalle déplacées de 0,6 point au plus (ordre du tirage).
- **G2 tenue** (graines 0 à 99, contre le `L164d` ; `L101-batterie.log`, `L101-ecran-comparaison.log`, `L101-banc-comparaison.log`) : 12 clés sur 12 au vert, dont face-à-face 17,8 -> 17,2, tirs par équipe 17,3 -> 17,2, buts 5,5 -> 5,7 ; `ECRAN-01` dans la bande (course inutile 1 565 -> 1 537 m, attaquant laissé seul 19,9 -> 20,0 %) ; course rapide des centraux - 20 m par joueur [- 30 ; - 11], des milieux défensifs - 18 m [- 39 ; + 3], donc aucune dette aggravée. Pas de rejeu nécessaire.

- **Aussi relevé** (ajouté après la revue de l'expert, réserve A1) :
  - suites des ballons B : tir adverse en 5 s 34,1 -> 16,2 %, - 17,9 [- 30,7 ; - 5,8] ; but en 15 s 11,4 -> 7,1 %, non établi ; ballons gagnables hors B gardés 9,4 -> 12,5 %, + 3,1 [- 1,6 ; + 7,7], non établi : la règle ne montre rien hors de B ;
  - sorties de but (critère 4) 14,47 -> 13,64 par match, - 0,83 [- 1,68 ; + 0,02], non établi ; sorties finies hors de la surface 0,80 -> 1,38 par match (`L102`) ;
  - demi-tours au banc (100 autres matchs) 0,51 -> 0,33 par match, part des sorties inchangée (7,9 -> 8,0 %) : amélioration moins forte que dans la sonde ; à lire à la porte 3 pour `ABANDON_LEAD_S` ;
  - passes en profondeur gardées par l'attaque 60,5 -> 53,9 %, - 6,6 points [- 10,2 ; - 3,0], significatif après contrôle des fausses découvertes : effet attendu, le gardien en prend davantage.
- **À la porte 3** (expert) : relire Rushing Out et Eccentricity entre 60 et 85 sur ce moteur (`ATT-02b` date d'avant) ; un ballon prenable d'abord trop loin de son but, puis à sa distance, est refusé au départ, et la sonde ne voit pas ce cas.

#### Décision du propriétaire (26/12/2026) : règle gardée

Question posée avec les chiffres ci-dessus, l'avis de Fred et le risque ; réponse : « Garder (Recommandé) » (DEC-297). Recul d'avant la lecture : D-103 (porteur proposé `L100a1`, à confirmer). Joueurs de champ qui courent sans compenser leur élan de côté : D-104. Hausse possible des ballons relâchés repris : relue à la porte 3.

### Second changement, demandé par le propriétaire (26/12/2026), à faire après la règle de base

« Il y a aussi les fameux cas où le gardien sort mais l'attaquant le devancé d'extrême justesse puis s'empale sur le gardien ce qui provoque un penalty ou coup franc plus rouge » ; « Donc le gardien peut mal apprécier sa capacité à arriver en avance » ; « Son anticipation doit jouer ».

- **Erreur de jugement** (proposition de Fred, niveau 3) : il juge chaque adversaire avec la part de son élan qu'il sait lire (`decision.anticipation_share`, 0,30 / 0,55 / 0,96 à 11 / 55 / 85), soit environ 0,5 / 0,3 / 0,02 s d'erreur sur un attaquant lancé ; aucun tirage, aucune constante nouvelle. Mesurée à part ; pas de code si moins de 5 % des sorties changent au contrôle, ou si la règle de base échoue.
- **Faute** : aucune faute du gardien en sortie dans le moteur (`21c2`, fusionné dans le `L67`, retiré le 17/12/2026, DEC-098) ; rouvrir le `21c2` demande une décision du propriétaire. Le carton dépend du `L86`, après la calibration.

## Test de légitimité des constantes de calcul (`docs/AUTHORED_RULES.md`, section 2 ; DEC-295, DEC-265)

`anticipation.TRACK_STEP_S` (0,1 s) et `TRACK_HORIZON_S` (10 s). `portee.PLAYER_RADIUS_M` (0,3 m) n'est pas nouvelle : déplacée de `match.py`, même valeur.

- **(a) Type** : constantes de calcul ; ni `authored`, ni constantes physiques (b et c sans objet). Pas : celui du moteur, égalité gardée par un test.
- **(d) Ablation** : le premier contact est cherché entre deux pas (`movement.first_within_s`) ; horizon porté à 30 s sur 6 000 situations tirées au hasard : aucune décision ni aucun temps ne change ; un ballon à 30 m/s s'arrête en 8,7 s.
- **(e) Contradiction** : aucune, vol et course suivent les lois du moteur.

## Code

- `v2engine/gardien.py` : `race`, une seule règle au premier contact (remplace la course au point visé et `contact`) ; `has_read_pass` (délai de réaction sur une passe adverse) ; `whim_window` lue sur la même course.
- `v2engine/anticipation.py` : `ball_track` (vol prévu avec les lois du moteur), `first_touch` (premier contact d'un joueur). `v2engine/movement.py` : `first_within_s`, `way_to`. `v2engine/portee.py` : portée, plafond et `can_touch_from_s`, partagés par le contact (`v2engine/match.py`) et la course. `v2engine/ball_state.py` : `keeper_reads`. `v2engine/cerveau.py` : la sortie est décidée et dirigée par la course.
- Ne change pas : marges, distances et probabilités (Rushing Out, Eccentricity), arrêts, tirs, joueurs de champ.

## Tests

- Nouveau : `tests/test_v2engine_gardien_premier_contact.py` (28 tests), dont la scène de cette fiche, jouée par le moteur entier jusqu'au contact : passe trop longue pour l'attaquant, il sort et prend le ballon ; attaquant devant, il garde sa place et l'attaquant l'a. Sept ajoutés après le contrôle qualité (premier passage) : ballon au-dessus de lui, mains jugées à la place du contact, ballon qui sort du terrain, joueur à terre lancé, interdiction qui finit entre deux pas, scène jouée jusqu'au bout.
- Adaptés à la règle au premier contact : `test_v2engine_gardien.py`, `test_v2engine_gardien_sortie_engagee.py`, `test_v2_indicators.py`.
- **Première suite complète : 8 échecs, corrigés sans toucher au moteur.** Cinq dans `test_sonde_gardien.py` : l'enveloppe de `scripts/sonde_gardien.py` ne transmettait pas l'instant du match. Un dans `test_sonde_profils.py` : graine 9 -> 4, le match n'avait plus de tacle gagné. Deux scènes (`test_v2engine_une_decision.py`, `test_v2engine_evitement.py`) où un défenseur était au ballon avant le gardien : la règle validée le lui laisse ; défenseurs éloignés dans l'une, gardien déjà sorti dans l'autre, vérifications inchangées.

## Décisions de Fred

Toutes de niveau 3, donc décidées par le propriétaire, une par une : la règle au premier contact avec le délai de réaction (DEC-295) ; la course qui compense l'élan de côté, puis « peut-il jouer ce ballon ? » (« Oui, corrige ce défaut avant l'essai », « Oui, corrige aussi ») ; les règles de lecture (DEC-296) ; règle gardée (DEC-297). Aucune décision de niveau 1 ou 2.

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 30 min |
| Diagnostic (mesure) | 40 min |
| Développement | 45 min |
| Tests | 30 min |
| Intégration et vérifications | 35 min |
| **Total** | **3 h 00** |

Confiance : moyenne. Temps machine à part : série diagnostic de 100 matchs, série avant/après de 100 matchs (environ 10 min chacune, PC), suite complète.

## Acceptance criteria

- [x] Diagnostic rapporté (100 matchs, PC) : décisions du gardien sur les balles en profondeur qu'il gagnerait à la course, causes des refus ; repère réel sourcé ou « non trouvé »
- [x] Cause et correction validées par le propriétaire avant le code
- [x] Scène : passe longue dans le dos, gardien à 18 m de son but, attaquant 6 m derrière le point de chute : le gardien sort et prend le ballon ; attaquant devant : le gardien reste pour le face-à-face
- [x] En match (**partiel**, 200 matchs, PC : recul 90,9 -> 72,7 %, critère incertain, règle gardée par le propriétaire, DEC-297) : plus de gardien qui recule quand il gagne la course (seuil posé après le diagnostic) ; buts et sorties de but dans le bruit ou écart expliqué
- [x] Déterminisme à graine fixée (deux exécutions, PC) ; suite complète passée

## Comments

- 26/12/2026, Claude : suite complète (PC, `-n 18`, 8 min 04) : **5 264 passés, 5 ignorés** (NLG), 0 échec (`L101-suite.txt`) ; passages précédents, même moteur : 8 échecs, décrits dans « Tests », puis 5 257 passés avant les sept tests ajoutés. Contrôle complet « attribut 99 contre 11 », 32 graines, réparti par graine sur 17 processus (`l101_controle_complet.py`) : les deux tests d'intégration passent, 200 s ; graines 0 et 1 calculées d'un bloc et réparties : résultat identique (`L101-controle-complet.log`). Déterminisme : mêmes empreintes sur 18 matchs rejoués et 100 empreintes de l'étape 0 retrouvées par la sonde finale (`L101-controle-3.log`, `L101-serie-200.log`). Temps réel : environ 2 h 30 pour 3 h estimées (− 17 %, déduit de l'horloge) ; machine : environ 3 h 10, pour deux séries de 100 matchs et une suite estimées.
- 26/12/2026, validation, passage 1 : expert `APPROVED_WITH_RESERVATIONS` (A1 et A2, RÉDACTION : relevés manquants, indicateurs du banc changés de sens), corrigées ; facultatif A3 fait, A4 fait pour `scripts/v2_indicators.py` seulement (un commentaire changé dans `v2engine/` périmerait la série du banc). Contrôle qualité `REFUSÉ` : aucun défaut de jeu démontré, tests manquants (hauteur, sortie du terrain, prise du ballon) ; sept tests ajoutés, moteur inchangé. Son hypothèse, une passe jugée « déjà lue » grâce à une passe précédente du même passeur : 0 cas sur 21 502 passes adverses lues (16 matchs, PC, `L101-lecture-ancienne.log`).
- 26/12/2026, validation, passage 2 : expert `APPROVED`, sans réserve ; contrôle qualité `VALIDÉ` ; clôture `VALIDÉ`. Facultatifs : en-tête de `gardien.py` à rafraîchir au prochain ticket qui touche ce fichier ; relevé ci-dessus archivé ; l'écart de D-104 est à mesurer en match par le lot qui la prendra.
- 26/12/2026, à vérifier à l'écran : sur une passe longue dans le dos de la défense, le gardien sort dès qu'il a lu la passe ; il peut encore reculer un court instant avant (D-103) ; un défenseur mieux placé garde le ballon, le gardien reste.

