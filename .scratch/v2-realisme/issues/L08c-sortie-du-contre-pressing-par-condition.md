# L08c: Sortie du contre-pressing par condition, sans délai fixe

**Lot :** découpage du `L08` (décision du propriétaire du 09/12/2026). Reprend une part du ticket `v2-realisme/13b`.

**Constat (09/12/2026) :** le contre-pressing dure un délai fixe (`defense.TRIGGER_S`, 5 s) ; il ne s'arrête pas parce que les joueurs n'arrivent plus à temps.

**What to build :** le délai est remplacé par une condition de sortie : temps d'arrivée au porteur (qui contient déjà l'énergie depuis le `L08a` : l'énergie n'est pas lue une seconde fois), distance au ballon, densité adverse autour du porteur. Le style Pressing pèse sur cette condition (`L08b`).

**Constantes produit :** à proposer au propriétaire avant le code.

**Blocked by :** `L08a`.

**Bloque :** `L12`, `L13`, `L80`, `L81`.

**Status:** à faire

## Estimation

2 h 30 de travail effectif (analyse 30 min, développement 60 min, tests 35 min, intégration 25 min). Confiance : faible. Temps machine à part : une série de 100 matchs avant/après.

## Acceptance criteria

- [ ] Condition de sortie proposée et validée avant le code, sans seuil de minute
- [ ] Durée du contre-pressing qui baisse avec la fatigue (tranches de 15 min), récupérations en 5 s et buts dans le bruit
- [ ] Déterminisme, suite complète, durée réelle relevée

## Comments
