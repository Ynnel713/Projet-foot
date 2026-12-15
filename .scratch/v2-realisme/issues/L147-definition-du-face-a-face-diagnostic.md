# L147: Définition du face-à-face (diagnostic, Q3 du L139b)

**Status:** livré (15/12/2026), validé expert + QC

**Origine :** Q3 du `L139b`, décision du propriétaire du 14/12/2026 : « GO pour Q3 ». La définition (`shooting.one_on_one` : porteur à 25 m ou moins, aucun défenseur dans le cône de 1 m du tir, `block_probability` = 0, `shooting.py:383`, héritée du cône du 28a) range 35 % des tirs en face-à-face (35,6 % au rejeu), à 15,9 m en médiane (`L139b`, PC, graines 0 à 99 et 100 à 199). One on Ones y change la chance de but de 34 % (25 contre 90) et devient une note d'arrêt générale des tirs de près, alors que la carte la réserve à l'occasion franche ; le gardien avance (`FACE_ADVANCE_SHARE`) dans des situations qui n'en sont pas.

**Avis de Fred (niveau 1 pour la mesure, 3 pour la décision) :** comparer la définition actuelle (cône de 1 m) à une définition par temps d'arrivée (un défenseur peut-il intervenir avant la frappe, `decision.arrival_s` existe), sans seuil nouveau sans attribut ; donner la part de tirs selon chaque définition avant tout choix. S'il se trompe (définition trop stricte) : One on Ones devient presque inerte. Le cône `block_probability` (ex-Q7 du `L139b`) se traite ici.

**What to build :** sonde hors moteur, sans tirage : pour chaque tir, définition actuelle et définition par temps d'arrivée (défenseurs à portée de contre ou de retour avant la frappe) ; part des tirs selon chacune, distance, chance de but, écart One on Ones 25 contre 90 ; rôle du cône `block_probability`. Décision de la définition au propriétaire, avis de Fred d'abord. À trancher avant la porte gardien (`L106`).

**Interdit :** seuil nouveau sans attribut ni repère.

**Classification :** diagnostic (mesure seule) ; le correctif éventuel sera classé à son contrat. **Critère d'arrêt :** à poser au contrat, avant la série.

**Blocked by :** `L139b`. **Bloque :** `L141`, `L106`.

## Estimation

Contrat 20 min ; sonde 45 ; lecture et rapport 30 ; clôture allégée 40. **Total 2 h 15**, confiance moyenne. Temps machine, hors total : série de la sonde (environ 18 min).

## Comments
- 14/12/2026, création (session du `L139b`) sur décision du propriétaire : « GO pour Q3 ».

## Lancement (15/12/2026)

Sous la délégation du propriétaire du 14/12/2026 (« Enchaine les tickets assainissement de manière automatique sans me consulter. Je valide automatiquement tous les avis d'expert donc continue sans me solliciter jusqu'à ce que je te dises stop »). Branche `claude/v2-realisme-L147`, depuis `main` `9353cc5`. Estimation inchangée : 2 h 15, confiance moyenne.

**Ce que fait le ticket, sans code moteur :** pour chaque tir, regarder s'il est rangé en face-à-face (ce qui donne au gardien sa note One on Ones et le fait avancer), et si un défenseur aurait pu atteindre le tireur avant le gardien ; compter combien de « face-à-face » actuels n'en sont pas.

**Lecture du code :** `shooting.one_on_one` (shooting.py:380-383) : tireur à 25 m ou moins (`ONE_ON_ONE_RANGE_M`) et `block_probability` nulle, c'est-à-dire aucun défenseur de champ dans le cône de 1 m (`BLOCK_WIDTH_M`) entre le tireur et le but ; appelée au départ du tir (match.py:1385, profil du gardien : One on Ones sur sa portée debout), à l'xG (shooting.py:801) et par `gardien.face_to_face` (gardien.py:253, avance du gardien). `decision.arrival_s` (decision.py:996) : temps pour qu'un joueur atteigne un point (élan pendant sa réaction, puis course droite à sa vitesse max, Pace), sans seuil nouveau.

**Définitions comparées :** D1, actuelle ; D2, course au tireur : à 25 m ou moins, aucun défenseur de champ n'atteint le point de frappe avant le gardien (`arrival_s`, même fonction pour tous) ; D3 = D1 et D2.

**Sonde** (`mesures/L147-sonde-face-a-face.py`, enveloppe de `match.one_on_one` à l'appel du tir, qui rend le résultat tel quel ; issue et qualité lues dans `trace.shots` après le match ; aucun tirage ; empreintes vérifiées identiques sans sonde).

**Critères déclarés avant la série (graines 0 à 99, PC) :**
- **G1 (vérification)** : part des tirs en face-à-face selon D1 égale au relevé du `L139b` (35 %, 35,6 % au rejeu) à 2 points près.
- **G2 (décisif)** : part des tirs, distance médiane, distance du défenseur de champ le plus proche, qualité moyenne et part de buts selon D1, D2, D3 et « D1 sans D2 ». **Définition actuelle trop large confirmée** si D3 compte au plus la moitié des tirs de D1.
- **G3 (rôle du cône)** : mêmes grandeurs pour les tirs à 25 m ou moins hors D1 (cône occupé).
- L'écart de chance de but One on Ones 25 contre 90 (34 %) est repris du `L139b`, non remesuré : la sonde mesure le champ des situations où il joue.

**Critère d'arrêt :** décision de la définition au propriétaire (avis de Fred d'abord), sans code ; aucun seuil nouveau sans attribut ni repère.

**Classification :** diagnostic (mesure seule) ; clôture allégée.

## Mesure (15/12/2026, PC, graines 0 à 99, `main` `9353cc5`)

Sonde `mesures/L147-sonde-face-a-face.py`, relevé `mesures/L147-face-100.log` (24,0 min, 15 processus ; 3 802 tirs en jeu). Neutralité : empreintes identiques avec et sans sonde (match 0, 10 min).

| Définition | Part des tirs | Distance médiane | Défenseur le plus proche (médiane) | Qualité moyenne | Part de buts |
|---|---|---|---|---|---|
| **D1** actuelle (G1 : L139b 35 %) | 35,0 % (1 329) | 15,9 m | 1,8 m | 0,227 | 22,4 % |
| D2 course au tireur | 5,2 % (196) | 4,8 m | 2,8 m | 0,430 | 38,3 % |
| D3 = D1 et D2 | 3,3 % (126) | 13,1 m | 5,5 m | 0,476 | 42,1 % |
| D1 sans D2 | 31,6 % (1 203) | 16,0 m | 1,6 m | 0,201 | 20,4 % |
| **D4** = D1 et hors du rayon de pression (M1) | 9,2 % (349) | 14,2 m | 4,7 m | 0,357 | 35,8 % |
| D1 sans D4 (défenseur dans le rayon) | 25,8 % (980) | 16,2 m | 1,4 m | 0,181 | 17,7 % |
| G3 : 25 m ou moins, cône occupé | 49,9 % (1 896) | 12,9 m | 1,1 m | 0,156 | 16,2 % |

- **G1** tenu (35,0 %). **G2** : D3 / D1 = 9,5 % (seuil déclaré : la moitié) : **définition actuelle trop large confirmée**.
- **M1** (demandée par Fred, niveau 1, après la série) : calculée sur le même relevé (`mesures/L147-face-100-M1.log`, mode `--analyse`, sans rejouer les matchs : distance au but et défenseur le plus proche y sont relevés à 1 cm près), rayon `min(4,5 ; 0,15 × distance + 0,85)` m lu dans `shooting` (constantes importées). D4 / D1 = 26,3 %. « D1 sans D4 » (qualité 0,181) reste loin de D3 (0,476) : le rayon de pression trie bien ; l'avis de Fred tient.

## Avis de Fred (niveau 3, 15/12/2026)

« 15/12/2026, avis de Fred (niveau 3 pour la définition, niveau 1 pour la mesure M1) :
- G1 tenu (35,0 %). Définition actuelle trop large confirmée (D3/D1 = 9,5 %, seuil : la moitié).
- D2 écartée par construction : elle compare la course des défenseurs à celle du gardien jusqu'au tireur, alors que le gardien n'avance que de 25 % de la distance, 6 m au plus. Elle ne garde donc que les tirs à moins de 5 m environ. D3 est écartée avec elle.
- Proposition D4 = D1 et aucun défenseur de champ dans le rayon de pression du tir (`shooting.shot_pressure`, repère StatsBomb, aucun seuil nouveau). Pression et One on Ones se partagent alors les tirs sans chevauchement.
- Cône `block_probability` gardé tel quel comme test de ligne de tir occupée.
- Correctif systémique (arrêt, xG et décision de tir, avance du gardien), proposé en phase 0, ajouté à la fin, avant le `L141`.
- Mesure M1 (D4) avant la question au propriétaire. »

Lecture par temps d'arrivée avant la frappe écartée par Fred : elle demande une durée de préparation de la frappe, constante nouvelle.

**Question au propriétaire, en attente (Q-L147)** — niveau 3 (définition au propriétaire selon le critère d'arrêt ; changement systémique sur trois couches ; choix de phase) : hors de la délégation du 14/12/2026, posée au rapport de fin de série.
- À l'écran aujourd'hui : un tir sur trois compte comme un face-à-face, même avec un défenseur à moins de 2 m du tireur ; le gardien avance comme s'il était seul face à l'attaquant, et sa note One on Ones pèse sur l'arrêt (environ 34 % d'écart de chance de but entre 25 et 90, `L139b`).
- Avec D4 : le gardien ne sort au face-à-face et One on Ones ne compte que si aucun défenseur ne peut gêner la frappe : 9,2 % des tirs mesurés par le rayon de pression (défenseur le plus proche à 4,7 m en médiane, 35,8 % de buts), 9,5 % si la règle retenue est « pression au tir nulle » (D4b, réserve A1 de l'expert) ; les autres tirs restent régis par la pression et la Composure du tireur.
- (a) Avis de Fred : D4, correctif rangé en fin de phase 0, avant le `L141`. (b) D4 en phase 3 (gardien) : les phases 1 et 2 mesurent leurs témoins avec la définition actuelle. (c) Garder D1 : le défaut continue.
- Si Fred se trompe : D4 trop stricte, One on Ones presque inerte et le gardien sort trop rarement ; trop large, le défaut reste en partie ; l'une ou l'autre erreur se verrait à la porte gardien (`L106`), une seule fonction à changer.

Numéro réservé pour le correctif : `L153` (« Face-à-face : cône vide et hors du rayon de pression »), créé seulement après la réponse du propriétaire. DEC-047 (proposée).

**Classification :** diagnostic (mesure seule, aucun fichier de `v2engine/` modifié). **Critère d'arrêt** appliqué : définition au propriétaire (avis de Fred d'abord), sans code, aucun seuil nouveau.

**Suite complète** (PC, 15 processus, 15/12/2026, aucun code moteur modifié) : **4 469 passés, 5 ignorés** (`mesures/L147-suite.txt`) ; l'ajout de M1 à la sonde est postérieur au lancement de la suite, sans effet sur elle (la sonde n'est lue par aucun test).

## Clôture (15/12/2026)

- Passage 1 : expert APPROVED_WITH_RESERVATIONS ; QC VALIDÉ ; clôture VALIDÉ avec la réserve acceptée.
- **Réserve A1 de l'expert, acceptée sous la délégation du propriétaire du 14/12/2026** (« Je valide automatiquement tous les avis d'expert donc continue sans me solliciter jusqu'à ce que je te dises stop ») : D4 mesurée par le rayon de pression (`gap > rayon`) n'équivaut pas à « pression au tir nulle » (dernier palier de `SHOT_PRESSURE_TIERS` à 3,5 m, rayon jusqu'à 4,5 m : au-delà de 17,7 m, une bande sans pression ni face-à-face) ; la phrase de Fred « sans chevauchement » est inexacte. Traitement : variante D4b = D1 et `shot_pressure == 0` calculée sur le même relevé (`mesures/L147-face-100-D4b.log`, constantes importées ; le facteur « derrière » divise par deux sans annuler, il n'entre pas dans le test) : **9,5 % des tirs** (363), plus proche 4,5 m, qualité 0,347, 35,8 % de buts ; bande D4b sans D4 : 14 tirs (0,4 %), à 20,4 m en médiane. Q-L147 et DEC-047 corrigées en conséquence avant la question au propriétaire. **Condition reportée au contrat du `L153`** : définir le face-à-face par `shot_pressure(...) == 0` (une seule règle partagée, recommandation de l'expert) ou par le rayon en assumant la bande, et remesurer la part avec la règle retenue.
- A2 (facultatif, noté pour le `L153`) : mesurer la part du temps passé par le gardien en FACE_A_FACE (`gardien.face_to_face`, évalué à chaque pas) avant et après.
- Points à surveiller au `L153` (expert) : part de face-à-face et One on Ones à la porte gardien (`L106`), effet cumulé pression et One on Ones sur la chance de but, témoins buts, tirs et face-à-face (la baisse mécanique du compte de face-à-face n'est pas une variation de volume de jeu).
- Durée : estimée 2 h 15, réelle environ 2 h (écart sous 30 %).

## Décision du propriétaire (15/12/2026)

Réponse du propriétaire du 15/12/2026 à la question Q-L147 : « Q-L147, face-à-face […] Quelle définition ? » : « (a) D4, en phase 0 (Recommandé) ». Option (a) retenue : face-à-face seulement si la ligne de tir est libre (cône `block_probability` gardé) et qu'aucun défenseur de champ ne gêne la frappe, par la règle « pression au tir nulle » (`shot_pressure(...) == 0`, une seule règle partagée, réserve A1 de l'expert) : environ 9,5 % des tirs ; correctif en fin de phase 0, avant la porte `L141`. DEC-047 validée. Correctif créé : [`L153`](L153-face-a-face-cone-vide-et-pression-nulle.md), phase 0, ajouté à la fin, avant le `L141` (règle 2).
