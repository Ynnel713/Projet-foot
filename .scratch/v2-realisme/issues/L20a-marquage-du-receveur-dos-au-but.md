# L20a: Marquage du receveur dos au but : coller, passer devant ou rester à distance (ancien `10l`, première moitié de `L20`)

**Status:** découpé (20/12/2026) en `L20a1` (receveur pris dans le dos), `L20a2` (tenue du marquage) et `L20a3` (conduite du marqueur), décision du propriétaire du 20/12/2026 : « GO découpage L20a1, L20a2, L20a3, lancer L20a1 » ; étape 1 (base, M1, M2) faite le 19-20/12/2026 ; phase 2 (défense), lot `L20` découpé le 19/12/2026 sur décision du propriétaire (« GO découpage L20a puis L20b, lancer L20a ») ; `L20b` (cadrage) après lui.

**Origine :** `v2-realisme/10l` (fusionné dans `L20` le 04/12/2026), volet receveur compris (fusion du 29/11/2026, repris du `10p`). Constat du 26/11/2026 : 0,4 % de réceptions dos au jeu pour l'avant-centre (`07c`), « le dos au jeu réel de l'avant-centre vient surtout d'un marqueur collé dans son dos qui l'empêche de se tourner, mécanisme absent ici ».

**Ce que fera le joueur (après l'étape 2, si elle est créée) :** quand une passe part vers l'attaquant qu'il marque, le défenseur choisit entre coller dans son dos (au contact à l'arrivée du ballon), passer devant pour intercepter, ou rester entre lui et le but ; un receveur qui a un adversaire au contact dans son dos ne peut plus s'ouvrir vers le but pendant le vol : il reçoit dos au jeu et doit se retourner en éliminant ou remiser (`L24`).

## Inventaire du moteur (19/12/2026, lecture du code)

- **Rester à distance, entre l'attaquant et son but : existe.** Le marqueur se place côté but à `marking_distance_m` (1 à 4 m selon Marking, `v2engine/defense.py:153`, `:265`, `:716-718`) ; même chose pour les suiveurs du pressing d'équipe, côté ballon (`:765-768`).
- **Passer devant : existe.** Lecture de la passe par Anticipation (`anticipation.pass_readers`, `v2engine/match.py:855`, `:1469`), point de coupe dans l'intention (`cerveau.py:114`).
- **Coller dans le dos à l'arrivée du ballon : absent.** Aucune décision n'amène le marqueur au contact pour la réception ; sa cible reste à sa distance de marquage.
- **Contrainte du receveur : absente.** Pendant le vol, le receveur visé s'ouvre vers le but adverse (`reception.open_facing`, `v2engine/match.py:2042-2043`), que quelqu'un soit dans son dos ou non ; le type de réception est lu au contact (`match.py:1691`) et tracé (`trace.ReceptionEvent`, `v2engine/trace.py:256`).

## Étape 1 — Base (mesure seule, aucun fichier de `v2engine/`)

**Population :** réceptions des passes visées (`ReceptionEvent.intended`), receveur joueur de champ.

**Définitions :**
- **adversaire au contact dans le dos** : un adversaire de champ à `TACKLE_RADIUS_M` (1,5 m, `match.py:112`, constante existante) ou moins du receveur, du côté du but que le receveur attaque (produit scalaire de (adversaire − receveur) et (but attaqué − receveur) > 0), positions lues au pas de la réception ;
- **marqueur attitré** : défenseur dont l'affectation `MARQUAGE` vise le receveur au dernier pas avec un porteur avant la réception, soit au départ de la passe (précision du 19/12/2026, avant la série : l'essai sur 2 matchs a montré qu'aucune affectation n'existe pendant le vol) ; sa distance au receveur et son côté à la réception ;
- **type de réception** : celui du moteur (`ReceptionEvent.kind`, lu au contact avant toute orientation).

**Hypothèse écrite avant la série (DEC-108 point 3) :** **H-a (receveur)** : parmi les réceptions avec un adversaire au contact dans le dos, moins de la moitié sont dos au jeu : le receveur s'ouvre malgré le contact. **Dénominateur :** ces réceptions. Statistique : part dos au jeu, intervalle à 95 % par grappes de match.

**Règle (seuil de lecture, jamais une constante du moteur) :**
- **positive** (intervalle entièrement sous 50 %) : la contrainte du receveur entre dans l'étape 2 avec la conduite du marqueur ;
- **négative** (entièrement au-dessus) : la contrainte joue déjà ; l'étape 2 se limite à la conduite du marqueur ;
- **ambiguë** : graines 100 à 199, puis le propriétaire tranche.

**Information (pour le contrat de l'étape 2, jamais lue pour la règle) :** part des réceptions avec contact dans le dos, par poste (avant-centre `BU` et `ATT` à part) ; part dos au jeu par poste (avant-centre : 0,4 % au `07c`) ; passes visant un attaquant marqué : distance du marqueur à la réception (quartiles), part au contact, part côté but ; réceptions orientées selon le contact.

**Puissance :** non calculable avant la série (fréquence du contact inconnue) ; la sonde rapporte le nombre de réceptions avec contact ; sous 1 000 sur 100 matchs, la lecture est déclarée ambiguë.

**Essai (2 matchs, graines 0 et 1, ne sert à aucune décision) :** neutre 2 sur 2, appariement 100 %, environ 38 réceptions avec contact par match.

**Validité de l'instrument :** neutralité 100 sur 100 (empreintes de `.scratch/v2-realisme/mesures/L185-couvert-100.json`, même moteur) ; réceptions appariées au pas du moteur ≥ 99 % ; autotest du côté « dans le dos » sur deux scènes.

**Classification de l'étape 1 :** mesure seule. **Critère d'arrêt :** règle appliquée.

### Résultat de la base (19/12/2026, 100 matchs, graines 0 à 99, PC, 18 processus, 13,7 min)

Sonde `.scratch/v2-realisme/mesures/l20a_sonde_marquage.py`, journal `L20a-base-100.log`, données `L20a-base-100.json`. **Validité :** empreintes identiques au `L185` 100 sur 100 (neutre) ; 992,4 réceptions visées de joueurs de champ par match, appariées 100 % ; 3 464 réceptions avec contact dans le dos (seuil 1 000) ; autotest des deux scènes passé.

**H-a (critère déclaré) :** avec un adversaire au contact dans le dos, réception dos au jeu **0,5 % [0,3 ; 0,7]** (de face 87,8 %, de profil 11,7 %) : **issue positive** ; sans contact, 0,3 %. Le receveur s'ouvre vers le but que quelqu'un soit dans son dos ou non : la contrainte du receveur entre dans l'étape 2, avec la conduite du marqueur.

**Information :**
- contact dans le dos : 3,5 % des réceptions (avant-centre 6,1 %) ; réceptions orientées malgré le contact 58,7 % ;
- dos au jeu, toutes réceptions : 0,3 % (avant-centre 1,1 %, contre 0,4 % au `07c`) ; le commentaire de `v2engine/possession.py:452-453` (60 % de face, 19 % de profil, 21 % dos au jeu, 4 matchs) ne décrit plus le moteur actuel ;
- passes vers un receveur marqué au départ de la passe (`MARQUAGE`) : 32,6 % des réceptions ; distance du marqueur à la réception 3,48 / 6,16 / 10,45 m (quartiles), alors que sa distance de marquage visée est de 1 à 4 m ; au contact 5,2 %, côté but 56,3 %, au contact et côté but 2,7 % ; avant-centre marqué : 5,57 m en médiane, au contact côté but 3,1 % ;
- plus proche adversaire à la réception : 3,12 / 4,87 / 7,17 m ;
- témoins, moteur inchangé : buts 5,78, tirs 35,5 par match.

**Règle appliquée :** issue positive : l'étape 2 porte la conduite du marqueur et la contrainte du receveur ; contrat écrit avant le code (Fred, puis constantes produit au propriétaire).

## Étape 2 — Correctif (contrat écrit après la base)

Avant le code : avis de Fred sur la décision du marqueur (coller, passer devant, rester) et la contrainte du receveur ; **constantes produit proposées au propriétaire** (distance de contact visée, bornes de la décision ; repère réel de la part des réceptions d'avant-centre dos au jeu, sourcé ou « non trouvé »), comme l'exigeait le `10l`. Attributs : Marking, Anticipation, Aggression, Decisions (aucun effet nouveau, carte des attributs, R1). Classification probable : systémique (marquage et réception) ; attend la porte 2. Critères repris du `10l` : trois conduites tracées, part des réceptions dos au jeu de l'avant-centre nettement au-dessus de 0,4 %, interceptions et passes vers les attaquants sans régression non expliquée, tenue de la ligne (A2 de l'expert du 26/11/2026), batterie de 12 indicateurs, témoins buts, tirs, face-à-face.

**Avis de Fred (19/12/2026, niveau 3) :**
- **Cause amont, lue dans le code et vérifiée par Claude :** pendant le vol, le receveur devient le « porteur » placé à son point de réception (`v2engine/defense.py:620-626`) ; il sort donc des attaquants à marquer (`:703`) et son marqueur perd son titre (`:629`). Ce qui ferme sur lui est le presseur du point de réception, le plus rapide de la zone (`:585-605`), placé à sa distance d'arrêt du côté de la passe suivante (`press_point`, `:403`), pas côté but. D'où les 6,16 m en médiane. Fred rejette une conduite « coller » ajoutée au marquage : ce serait une seconde couche « fermer sur le receveur » à côté du presseur.
- **Conception proposée (une couche) :** le titre de marquage survit au départ de la passe. Le marqueur, s'il était côté but, devient le candidat au rôle de presseur du point de réception. S'il peut y être au contact avant le ballon (temps d'arrivée et délai de réaction contre le temps de vol restant), il presse côté but (variante `aim=goal` existante) : c'est « coller ». Sinon il garde le marquage côté but, à sa distance de marquage : c'est « rester ». « Passer devant » reste la lecture de passe (Anticipation), inchangée. La tenue de la ligne (`_leaves_uncovered`) s'applique au point de contact. Aucun attribut nouveau.
- **Receveur, même règle de temps :** un adversaire perçu (mémoire, scan `08c`) peut être au contact dans son dos à l'arrivée du ballon. Il ne s'ouvre alors pas (`v2engine/match.py:2043`) et regarde le ballon. Constat de géométrie : avec un cône d'ouverture de 90° (`reception.py:22`), un receveur qui s'ouvre ne peut jamais finir dos au jeu (seuil de 120°), d'où les 0,5 %.
- **Ordre :** le receveur d'abord, puis le marqueur, chacun avec sa série avant/après, dans `L20a`.
- **Mesure M1, avant le code :** parmi les passes vers un receveur marqué, le marqueur attitré n'est pas le presseur pendant le vol dans plus de 50 % des cas (extension de la sonde, 100 matchs). Si plus de 50 %, la cause amont est confirmée. Si le marqueur est déjà presseur mais arrive en retard, la conception est fausse et la question revient.
- **Questions au propriétaire :** Q1, rayon du contact dans le dos (`TACKLE_RADIUS_M` = 1,5 m, `match.py:112`, repère réel non trouvé) ; Q2, contrôle orienté au contact (`_orient`, `match.py:1852`, dette D-42) : (A) bloqué par la même règle jusqu'au `L24`, ou (B) laissé.
- **Repère réel de la part de réceptions dos au jeu d'un avant-centre :** non trouvé. Le blog PFF « Receiving on the turn » ne donne pas ce chiffre pour l'avant-centre. Les 21 % du commentaire de `possession.py:452` sont une mesure du moteur.
- **Critère d'arrêt proposé :** avec contact dans le dos, part dos au jeu entièrement au-dessus de 50 % ; avant-centre au-dessus de 1,1 % ; trois conduites tracées ; distance médiane du marqueur en baisse (base 6,16 m) ; interceptions et passes vers les attaquants dans leur bande de garde ; batterie de 12 indicateurs ; témoins buts, tirs, face-à-face. Classification systémique (attend la porte 2). En cas d'échec, arrêt et retour au propriétaire.
- **Vigilance :** la conception touche le presseur pendant le vol, à signaler (pressing en excès, `L184`) ; interaction avec D-42.

**Décisions du propriétaire (19/12/2026, avant le code) :** Q1 « 1,5 m, distance de tacle (Recommandé) » : le contact dans le dos reprend `TACKLE_RADIUS_M`, repère réel non trouvé ; Q2 « A. Bloquer jusqu'au L24 (Recommandé) » : au contact dans le dos, ni ouverture pendant le vol ni contrôle orienté à la réception, jusqu'au `L24`.

### Mesures M1 et M2 (19-20/12/2026, demandées par Fred, mesure seule, 100 matchs, graines 0 à 99, PC)

- **M1** (`l20a_m1_sonde_role_vol.py`, `L20a-m1-100.log`, neutre 100 sur 100) : le marqueur attitré n'est jamais presseur du receveur pendant le vol dans **81,4 % [80,9 ; 81,8]** des cas, ce qui confirme la cause amont (règle de Fred). Rôles pendant le vol : aucun 45,6 %, marquage d'un autre attaquant 35,7 %, presseur 18,6 %, couverture 10,1 %. En information, le marqueur peut atteindre le point côté but avant le ballon dans 1,1 % des cas seulement.
- **Fred, au vu de M1 (niveau 1) :** la conception tient sous condition. Il refuse d'étendre la règle au contact pendant le contrôle (ce serait une seconde couche, celle du presseur sur porteur) et de retoucher la règle de temps pour faire apparaître « coller » (rustine). Il admet le temps de vol réel du moteur (`freinage.travel_time_s`). Il demande M2 avant le code de la conduite du marqueur ; le volet receveur ne dépend pas de M2.
- **M2** (`l20a_m2_sonde_tenue.py`, `L20a-m2-100.log`, neutre 100 sur 100), au départ de la passe :
  - distance marqueur–receveur 4,30 / 7,17 / 11,53 m, pour une distance de marquage visée de 2,09 / 2,92 / 3,72 m ; **écart médian 4,38 m** (seuil 2 m) ;
  - titre récent (< 1 s) 31,9 % [31,4 ; 32,5] ; ancienneté 0,60 / 1,40 / 2,50 s ;
  - distance du marqueur à son point de marquage 3,79 / 7,17 / 11,31 m ; vitesse vers ce point 1,70 / 3,18 / 4,14 m/s ;
  - atteignable avec le temps de vol réel : 1,6 % [1,4 ; 1,8] ; temps de vol 0,50 / 0,60 / 0,80 s ;
  - **issue « manque en amont »** : le marqueur ne tient pas sa distance de marquage au moment où la passe part.
  - Point à signaler : parmi les marqueurs qui tiennent leur distance (écart ≤ 1 m, 20,7 %), atteignable 5,0 %, exactement au seuil « conception fausse » de Fred. Les passes durent 0,5 à 0,8 s : même bien placé, le marqueur arrive rarement au contact avant le ballon.

**Blocked by :** `L18` (livré). **Bloque :** `L20b`, `L21`, `L24`, `L26`, `L54`, `L80`.

## Estimation

- **Étape 1 :** 1 h (contrat et inventaire 25 min, sonde et autotest 25 min, lecture 10 min). Confiance : moyenne. Machine à part : sonde d'environ 12 min.
- **Étape 2 :** environ 2 h 15 (Fred et constantes 20 min, code 60 à 120 lignes 50 min, tests 30 min, série appariée et clôture 35 min). Confiance : faible. Machine : séries avant et après de 100 matchs.

## Comments

- 19/12/2026, Claude : créé au découpage de `L20` (décision du propriétaire) ; inventaire du moteur fait avant la base.
