# 01b2: Accélérer `bloc.reference` et `defense.update`, résultat identique

**Chantier :** `acceleration-v2` (`spec.md`). **Catégorie :** mesure (outillage, performance).

**Constat vérifié (30/11/2026, profil après le `01b`, 15 min de jeu, cProfile) :** `bloc.reference` 3,9 s cumulées sur 54 s (255 000 appels : `bloc.target` 137 000, `defense.update` 80 000, `defense._compensate` 36 000), soit la même place calculée 2 à 3 fois par joueur et par pas ; `defense.update` 8,6 s cumulées, dont `_leaves_uncovered` 3,2 s (187 000 appels).

**What to build :** éviter les calculs répétés de `bloc.reference` dans un même pas (mémoire par pas), et alléger `_leaves_uncovered` sans déplacer aucun tirage (`cover_draws`). Préalable : inventaire de tout ce que lit `reference` (champs du joueur, état du bloc) et de tout ce qui l'écrit en place (`match.py` modifie `position` des joueurs : collisions, gardien, tireur ; le bloc écrit `depth_cover`, `build_up`, historiques de ligne), pour prouver que la mémoire n'est jamais relue après un changement.

**Blocked by:** 01b.

**Status:** à faire

## Estimation

À poser au lancement, après l'inventaire.

## Acceptance criteria

- [ ] Empreintes identiques avant / après (`k = 0, 1, 2, 3`), rapport `measure_v2` identique (avec et sans `--profil`)
- [ ] Inventaire des lectures et écritures joint au ticket, mémoire vidée à chaque écriture recensée
- [ ] Temps moyen d'un match de 90 min réduit d'au moins 5 % par rapport à l'état après le `01b`
- [ ] Aucune constante, règle ni tirage modifié ; suite complète verte
