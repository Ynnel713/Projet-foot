# L174: Style Pressing visible sur une grandeur non saturée (lot conditionnel)

**Status:** à faire, **conditionnel** (18/12/2026) : ne démarre qu'après `L171` (livré), le verdict de la porte 1 (`L142`) sur D-37 et la porte 2 (`L54`), qui contient le lot couvreur (`L173`) ; phase 5 (match complet et calibration), avant la porte 5 (`L124`) ; créé par l'audit de la feuille de route du 18/12/2026, lot 2, sur décision écrite du propriétaire du 18/12/2026 (« Lot conditionnel « Style Pressing » […] Phase 5 (Match complet et calibration), 3 h 50, conditionnel ») : dérogation à DEC-108 point 1 (règle 3 du `L136`), valable pour ce seul ticket (DEC-140).

**Origine :** D-37 (`docs/DETTES.md`) ; `L08b` (DEC-130) ; `L171` (DEC-133) : la base d'engagement (0,873) n'est pas la cause du style invisible et aucun levier sur le tirage d'engagement ne peut se voir (facteur 19) ; DEC-131.

**Ce que fera le joueur :** une équipe de style Pressing se reconnaît à l'écran par la grandeur que le propriétaire aura choisie à `L142` (fréquence des déclenchements, hauteur, rayon ou orientation sur l'homme, ou durée de l'épisode), à partir d'une base non saturée.

**What to build :** style Pressing visible sur la grandeur choisie (référence D-37). **Aucun buff, aucune dose** : pas de dose au-delà de DEC-073 (levier de 2 ou 3, L^k), pas de série du style avant le choix de l'emplacement (DEC-131, DEC-133 ; refus automatique 6 de l'expert) ; le patch du `L08b` reste abandonné comme piste.

**Avant le code (DEC-133) :** une sonde de non-saturation de la grandeur choisie et un calcul de puissance écrit : effet attendu au-delà de 0,77 récupération haute par équipe et par match à 200 matchs (écart-type apparié 3,67, `L08b`) ; si `L142` s'appuie sur la lecture C du `L171`, remesurer les suiveurs actifs par pas contre les receveurs proches non marqués (réserve A1 de l'expert au `L171`).

**Classification :** systémique (style d'équipe, effets sur tout le pressing). **Critère d'arrêt :** contraste mesurable entre équipes Pressing et autres sur la grandeur choisie, au seuil calculé avant la série ; sinon retour au propriétaire. Témoins : buts, tirs, face-à-face, jamais une cible.

**Retrait :** si `L142` tranche D-37 « dette acceptée », ce lot est retiré (ligne retirée du tableau, D-37 statuée) ; si le propriétaire reporte le style après `L82` (DEC-133), le lot passe dans « Après la calibration ».

**Blocked by :** `L171` (livré), `L142`, `L54`. **Bloque :** porte 5 (`L124`).

## Estimation

3 h 50 de travail effectif (décision du propriétaire du 18/12/2026) : sonde de non-saturation et calcul de puissance 50 min, code 1 h, tests 40 min, série et lecture 50 min, clôture 30 min. Confiance : faible (grandeur choisie à `L142`). Machine à part : 200 matchs appariés (environ 40 min, PC, 18 processus, en tranches si besoin).

## Comments

- 18/12/2026, Claude : créé par l'audit de la feuille de route, lot 2 (DEC-140).
