# L153: Face-à-face : ligne de tir libre et pression au tir nulle

**Status:** à faire (15/12/2026) ; phase 0, ajouté à la fin, avant le `L141` (règle 2) ; correctif moteur.

**Origine :** `L147` (diagnostic, livré le 15/12/2026) : la définition actuelle (`shooting.one_on_one` : 25 m ou moins, cône de 1 m vide) range 35,0 % des tirs en face-à-face, défenseur de champ le plus proche à 1,8 m en médiane ; trop large confirmée. Décision du propriétaire du 15/12/2026 sur Q-L147 : « (a) D4, en phase 0 (Recommandé) » (DEC-047).

**Ce que verra le spectateur :** le gardien ne sort au face-à-face, et sa note One on Ones ne compte, que si le tireur a la ligne de tir libre et qu'aucun défenseur ne peut gêner sa frappe (environ un tir sur dix au lieu d'un sur trois) ; sur les autres tirs, le gardien reste sur son placement habituel et la frappe est jugée sous la pression du défenseur et la Composure du tireur.

**What to build :**
- `shooting.one_on_one` : ajouter à la définition actuelle (25 m, cône `block_probability` vide, gardé tel quel) la condition « pression au tir nulle » (`shot_pressure(...) == 0`, une seule règle partagée, réserve A1 de l'expert du `L147`) ; aucun seuil nouveau.
- Une seule fonction, lue par trois consommateurs : profil du gardien à l'arrêt (match.py:1385), xG et décision de tirer (shooting.py:801), avance du gardien (`gardien.face_to_face`, gardien.py:253) ; registre des couches mis à jour.

**Critères (à déclarer au contrat, avant la série ; sonde du `L147` rejouée, graines 0 à 99, PC) :**
- Part des tirs en face-à-face égale à la part de D4b mesurée au `L147` (9,5 %, 363 tirs) à l'échelle de la série, défenseur le plus proche au-delà du rayon de pression.
- Part du temps passé par le gardien en FACE_A_FACE (`gardien.face_to_face`, évalué à chaque pas) avant et après (réserve A2 de l'expert du `L147`).
- **Témoins** (lus, jamais visés) : buts, tirs, face-à-face, effet cumulé pression et One on Ones sur la chance de but, métriques de la porte `L141` ; la baisse mécanique du compte de face-à-face n'est pas une variation de volume de jeu.

**Interdit :** seuil nouveau sans attribut ni repère ; remplacer le cône par le modèle physique du contre (second changement, hors de ce ticket) ; cible de volume.

**Classification :** systémique (une définition lue par trois couches : arrêt, xG et décision de tir, avance du gardien) ; attend la porte 0 (`L141`) pour fusionner. **Critère d'arrêt :** à poser au contrat ; part de face-à-face hors de l'attendu ou témoin hors de sa bande sans explication : arrêt et retour au propriétaire (avis de Fred d'abord).

**Blocked by :** `L147`. **Bloque :** `L141`, `L106`.

## Estimation

Contrat 30 min ; développement 30 ; tests (unitaires de `one_on_one` : défenseur dans le rayon ; hors rayon et hors cône ; registre) 45 ; série avant/après, sonde et rapport 50 ; clôture complète 80. **Total 3 h 55**, confiance moyenne. Temps machine, hors total : séries avant/après (2 × 10 min), sonde (environ 25 min), suite complète (environ 7 min).

## Comments
- 15/12/2026, création (session du `L147`) sur décision du propriétaire : « (a) D4, en phase 0 (Recommandé) ».
