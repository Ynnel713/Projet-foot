# 22d: Couches du terrain autonomes (V2Pitch superpose lui-même ses deux SVG)

**Ouvert le 29/11/2026** (réserve A1 de l'expert à la clôture du `22c2-correction-du-cout-de-dessin.md`, acceptée par le propriétaire avec correction dans un ticket de suite).

**Constat :** depuis le 22c2, `ui/src/components/match/V2Pitch.jsx` renvoie deux `<svg>` frères (`data-pitch-layer="fond"` et `"jeu"`) avec le même `className`. Leur superposition ne tient que parce que l'unique appelant (`MatchScreen.jsx`) les place en position absolue ; avec la valeur par défaut (`w-full max-w-4xl rounded-lg`), ils s'empileraient l'un sous l'autre.

**What to build:**
1. `V2Pitch` superpose lui-même ses deux couches : conteneur positionné interne (le `className` de l'appelant s'y applique), SVG du jeu en `absolute inset-0` par-dessus le fond, sans changer ce qui est affiché sous `MatchScreen` ni la fluidité acquise au 22c2.
2. Contrat écrit en commentaire (deux couches, pointeur, `will-change`).
3. Test de structure (`node --test`, utilitaire ou rendu statique) : deux `[data-pitch-layer]`, couche du jeu superposée, `pointer-events` du jeu à `none`, joueurs et remplaçants à l'échauffement en `visiblePainted` (réserve facultative A3 du 22c2).

**Blocked by:** aucun.

**Bloque :** aucun.

**Estimation** (29/11/2026) : analyse 10 min, développement 20 min, tests 20 min, captures et mesure de contrôle 20 min, intégration 15 min ; total 1 h 25 ; confiance moyenne. Temps machine à part : captures, une série de mesure, suite complète.

**Status:** à faire

## Acceptance criteria

- [ ] `V2Pitch` sans `className` : les deux couches superposées (même boîte)
- [ ] Affichage sous `MatchScreen` identique à l'état du 22c2 (captures sur l'image figée, 6 tailles : aucun pixel différent hors curseur de la frise)
- [ ] Fluidité non dégradée : ≥ 90 % de `443e8c9`, 3 passages alternés à ordre permuté
- [ ] Test de structure ajouté à `npm test` ; `npm run build` OK, `npm run lint` sans nouvelle erreur ; suite complète au compte attendu

## Comments
