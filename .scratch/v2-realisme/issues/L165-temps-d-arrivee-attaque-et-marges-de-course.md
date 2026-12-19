# L165: Attaque sur le temps d'arrivée commun ; marges de course à leur cause

**Status:** à faire (17/12/2026) ; phase 4 (attaque), ajouté à la fin, avant la porte 4 (`L144`) (règle 2) ; créé par DEC-076 (décision du propriétaire du 17/12/2026 : « GO, calcul unique pour la défense et le gardien d'abord »).

**Origine :** inventaire de l'étape 1 du `L163` : `movement.reach_in_m` (coureur de surface : élan et montée exacte, sans énergie), `decision.race_arrival_s` (passe en profondeur : élan pendant `REACTION_S`, montée exacte, sans énergie) et `decision.arrival_s` (point libre de la conduite : élan pendant `REACTION_S` puis distance / vitesse de pointe, sans montée, « ponytail ») estiment chacun à leur façon le temps d'arrivée.

**What to build :** ces lecteurs passent sur la fonction publique du temps d'arrivée du `L163` (énergie comprise). Rustines candidates à traiter à leur cause, au niveau 3 (risque de double comptage d'Anticipation) : `decision.REACTION_S` (0,3 s), `DRIBBLE_MARGIN_S` (0,3 s), `THROUGH_RACE_MARGIN_S` (0,3 s), sans attribut ni repère trouvés (avis de Fred, DEC-076) ; chaque retrait ou remplacement proposé au propriétaire. Une série avant/après par changement de comportement.

**Classification :** systémique (à confirmer au lancement). **Critère d'arrêt :** posé avant la série.

**Blocked by :** `L163`. **Bloque :** porte 4 (`L144`).

## Estimation

≈ 3 h 30 (analyse 40 min, développement 60 min, tests 50 min, séries et intégration 60 min), confiance faible ; à examiner pour découpage au lancement (trois lecteurs et trois marges). Temps machine à part : deux à trois séries de 100 matchs, suite complète.

## Acceptance criteria

- [ ] Critères chiffrés posés avant la série (comportements, pas volumes ; témoins de la règle 4)
- [ ] Une seule grandeur de temps d'arrivée pour ces lecteurs ; registre des couches à jour
- [ ] Marges : chacune justifiée par un attribut ou un repère, ou retirée, sur décision du propriétaire
- [ ] Déterminisme, suite complète, durée réelle relevée

## Comments

- 17/12/2026, Claude : créé à partir de l'inventaire du `L163` (DEC-076).
- 17/12/2026, Claude : à examiner ici (A3 de l'expert au `L163`) : `time_to_reach_s` compte nulle la part de vitesse qui s'éloigne du point et ignore la vitesse latérale, donc le freinage et le demi-tour (Agility, `decel_max_mps2`, déjà lu par `movement.step`) ; optimiste pour un joueur lancé dans le mauvais sens.
