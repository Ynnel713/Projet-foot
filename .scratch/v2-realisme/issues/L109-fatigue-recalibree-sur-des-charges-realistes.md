# L109: Fatigue recalibrée sur des charges de course réalistes

**Origine :** prérequis B du `L08a` (décision du propriétaire du 09/12/2026 : « Deux tickets, A puis B »), après `L108a` et `L108b`.

**Constat (09/12/2026, sonde de 12 matchs) :** la réserve d'énergie (ticket `12e`) a été calée sur un banc où les joueurs couraient trop (attaquants ≈ 2,9 fois le repère réel au-dessus de 14,4 km/h). Les défenseurs centraux, dont la charge est proche du réel (1,2 fois), finissent à 1,00 d'énergie : leur course à haute intensité ne baisse que de 7 % dans le dernier quart d'heure, contre environ 20 % au réel pour tous les postes (Bradley 2009, résumé lu : défenseurs centraux 344 → 276 m). Après `L108a` et `L108b`, plus personne ne se fatiguerait.

**What to build :** recaler la réserve d'énergie (taille, recharge, seuil de vidange, genou, plancher) sur les charges corrigées, pour que la fatigue touche tous les postes comme au réel. Constantes à proposer au propriétaire au lancement, une fois les charges du `L108b` mesurées.

**Blocked by :** `L108a`, `L108b`.

**Bloque :** `L08a`.

**Status:** à faire

## Estimation

2 h de travail effectif (analyse et sondes 40 min, développement 20 min, tests 30 min, mesures et documentation 30 min). Confiance : faible. Temps machine à part : sondes de 12 matchs, deux séries de 100 matchs, suite complète.

## Acceptance criteria

- [ ] C1. Course au-dessus de 14,4 km/h, dernier quart d'heure contre premier : entre − 12 % et − 28 % à chaque poste, défenseurs centraux compris (repère − 20 %)
- [ ] C2. Une Stamina basse baisse plus qu'une Stamina haute (sens mesuré)
- [ ] C3. Buts et tirs sans écart significatif au-delà de ± 10 %
- [ ] Déterminisme, suite complète, durée réelle relevée

## Comments

**09/12/2026, suivi repris du `L108b` (réserve A2 acceptée par le propriétaire) :** buts par match et buts en transition à mesurer contre `main` et contre l'état `L108a` + `L108b` : cumul `L108a` + `L108b` contre `main`, buts 5,80 → 6,80 (+ 17 %), buts en transition + 0,60, attribués en partie aux attaquants plus frais en fin de match (énergie des ailiers 0,52 → 0,72) ; la fatigue recalibrée devrait en reprendre une partie.
