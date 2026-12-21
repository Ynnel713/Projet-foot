# L164: Interception, point de rencontre et ballon libre sur le temps d'arrivée commun

**Status:** découpé (21/12/2026, DEC-207) en `L164a` (diagnostic, mesure seule, en cours), `L164b` (créé si H1 est positive) et `L164c` (créé à la clôture du `L164b`) ; à l'origine : à faire (17/12/2026) ; phase 2 (défense), ajouté à la fin, avant la porte 2 (`L54`) (règle 2) ; créé par DEC-076 (décision du propriétaire du 17/12/2026 : « GO, calcul unique pour la défense et le gardien d'abord »).

**Origine :** inventaire de l'étape 1 du `L163` : `anticipation.py` (l. 68, 87, 132 : interception, point de rencontre) et `occasion._arrival_s` (chance de toucher un ballon libre, `reach_probability`) estiment le temps d'arrivée par distance / vitesse de pointe, sans montée en vitesse ni énergie : un joueur arrêté s'y croit 0,3 à 0,5 s plus rapide qu'il n'est sous 5 m (tableau du `L163`).

**What to build :** ces lecteurs passent sur la fonction publique du temps d'arrivée créée au `L163` (élan, vitesse atteignable, montée exacte ; délai par l'appelant) ; `TOUCH_M` gardé (portée du contact). Une série avant/après par changement de comportement. Aucune marge retouchée sans proposition au propriétaire.

**Classification :** systémique (à confirmer au lancement). **Critère d'arrêt :** posé avant la série.

**Blocked by :** `L163`. **Bloque :** porte 2 (`L54`).

## Estimation

≈ 2 h 30 (analyse 30 min, développement 40 min, tests 40 min, séries et intégration 40 min), confiance faible. Temps machine à part : deux séries de 100 matchs, suite complète.

## Acceptance criteria

- [ ] Critères chiffrés posés avant la série (comportements, pas volumes ; témoins de la règle 4)
- [ ] Une seule grandeur de temps d'arrivée pour ces lecteurs ; registre des couches à jour
- [ ] Déterminisme, suite complète, durée réelle relevée

## Comments

- 17/12/2026, Claude : créé à partir de l'inventaire du `L163` (DEC-076).
- 17/12/2026, Claude : à examiner ici (A3 de l'expert au `L163`) : `time_to_reach_s` compte nulle la part de vitesse qui s'éloigne du point et ignore la vitesse latérale, donc le freinage et le demi-tour (Agility, `decel_max_mps2`, déjà lu par `movement.step`) ; optimiste pour un joueur lancé dans le mauvais sens.
- 19/12/2026, Claude (porte 1, DEC-154) : porteur des dettes n° 18 étendue (ballons libres disputés − 5,9 % après le `L163`) et n° 22 / D-41 (course rapide DC + 8,3 %) : ses critères déclarent, avant sa série, ballons libres disputés et course au-dessus de 19,8 km/h des DC et des MDC contre le candidat de la porte 1 (`L142-cand-banc-100.json`).

- 21/12/2026, Claude (`L99`, réserve A3 de l'expert, décision du propriétaire du 21/12/2026 : « Rattacher à D-21 ») : D-21 porte désormais aussi le constat du `L99` : une passe au sol frôlée par un seul adversaire (à moins de 2 m de la ligne, 10,6 % des passes) est perdue bien plus souvent que dans le réel (non perdue 0,592 contre réussie 0,750 à 0,801, SkillCorner, 20 matchs ; limites : « réussie » contre « non perdue », tri sol / air asymétrique). Le lot mesure cette réussite contre le réel avec l'instrument du `L99` (`.scratch/v2-realisme/mesures/l99_sonde_passes_bloc.py`, `l99_reel_passes_bloc.py`, `l99_analyse.py`) ; si elle ne se rapproche pas du réel, la question revient au propriétaire.
- 21/12/2026, Claude (lancement) : lot estimé à environ 9 h (cinq sujets : lecteurs, A3, D-44, D-41 et n° 18, D-21) ; découpé sur l'avis de Fred (niveau 3), décision du propriétaire du 21/12/2026 : « Découpage de Fred (Recommandé) » (DEC-207). Suite : `L164a`.
- 21/12/2026, Claude : `L164a` implémenté (H1 positive, H2 impossible à mesurer, DEC-208 et DEC-209) ; `L164b` créé ; A3 en dette D-54 portée par le `L164c`.
