# L20a2: Tenue du marquage : le marqueur ne tient pas sa distance au départ de la passe

**Status:** à faire ; phase 2 (défense), deuxième partie de `L20a`, découpé le 20/12/2026 sur décision du propriétaire (« GO découpage L20a1, L20a2, L20a3, lancer L20a1 ») ; après `L20a1`.

**Constat mesuré (M2 du `L20a`, 100 matchs, PC, `L20a-m2-100.log`) :** au départ d'une passe vers un receveur marqué, le marqueur est à 7,17 m en médiane (quartiles 4,30 / 11,53) de son attaquant pour une distance de marquage visée de 2,92 m : écart médian 4,38 m ; il est à 7,17 m de son point de marquage et court vers lui à 3,18 m/s ; son titre date de moins de 1 s dans 31,9 % des cas. Pendant le vol, il perd son titre (`v2engine/defense.py:620-629`, M1 : jamais presseur dans 81,4 % des cas).

**Systémique : diagnostic d'abord (aucun code avant le résultat).** Hypothèses à départager, écrites au lancement avec leur règle à trois issues (DEC-108) : le titre change trop souvent (attribution `_closest_to` recalculée, `:701-721`) ; le point de marquage bouge plus vite que le marqueur (cible sur la position perçue de l'attaquant) ; le marqueur arrive d'une autre tâche (bloc, couverture) au moment où l'attaquant entre dans `DANGER_M`. Puis correctif à la cause, et conservation du titre pendant le vol (conception de Fred).

**Blocked by :** `L20a1`. **Bloque :** `L20a3`, `L20b`, `L54`.

## Estimation

2 h (diagnostic 1 h, correctif 1 h). Confiance : faible. Machine : sonde et séries avant et après.
