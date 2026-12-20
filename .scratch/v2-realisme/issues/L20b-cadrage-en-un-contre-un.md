# L20b: Cadrage en un contre un : fermer l'intérieur, temporiser, sortir fort (ancien `10o`, seconde moitié de `L20`)

**Status:** à faire ; phase 2 (défense), lot `L20` découpé le 19/12/2026 sur décision du propriétaire (« GO découpage L20a puis L20b, lancer L20a ») ; après `L20a`.

**Origine :** `v2-realisme/10o` (fusionné dans `L20` le 04/12/2026) : le presseur se présente à sa distance d'arrêt (Aggression), du côté de la ligne de passe ou de tir qu'il ferme (`defense.press_point`, `v2engine/defense.py:403`) ; aucune règle n'oriente le porteur vers la touche, le presseur n'a ni recul ni attente du soutien ; « sortir fort » sur un receveur dos au jeu dépend de `L20a`.

**What to build :** repris du `10o` (fermer l'intérieur, temporiser sans soutien, sortir fort sur un receveur dos au jeu ou un contrôle raté, ne pas plonger), contrat chiffré au lancement : inventaire du code, base mesurée d'abord, hypothèse et critère d'arrêt écrits avant le code ; le volet « attendre le soutien » réintroduit un volet abandonné au `v2-attributs-contextes/04a` : décision explicite du propriétaire avant le code.

**Volet candidat « coller » (DEC-178, 20/12/2026, décision du propriétaire au `L20a3`) :** quand le marqueur à sa distance peut être au contact côté but du receveur avant le ballon (7,9 % [7,2 ; 8,6] de ces départs, environ 1,1 cas par match avec passe reçue, modèle A, `L20a3`), « sortir fort » dans la couche du presseur du point de réception, pas par un titre de marquage gardé pendant le vol (seconde couche refusée par Fred). Au lancement, mesurer d'abord la part des cas atteignables où le presseur du point de réception est déjà l'ancien marqueur, et la part au contact à la réception (base 25,9 %) ; la règle de temps suit la loi du délai tranchée par D-44 (`L164`), jamais deux lois dans une décision.

**Blocked by :** `L20a`. **Bloque :** `L21`, `L24`, `L26`, `L54`, `L80`.

## Estimation

2 h 15 (inventaire et base 30 min, code 45 min, tests 30 min, série et clôture 30 min). Confiance : moyenne. Machine à part : séries avant et après de 100 matchs.

## Comments

- 19/12/2026, Claude : créé au découpage de `L20` (décision du propriétaire).
