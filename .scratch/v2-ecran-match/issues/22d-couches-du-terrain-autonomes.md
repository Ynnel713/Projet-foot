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

**Status:** livré (29/11/2026), validé expert + QC (aucune réserve bloquante ; points facultatifs A1 à A3 de l'expert ci-dessous)

## Acceptance criteria

- [x] `V2Pitch` sans `className` : les deux couches superposées (même boîte) : conteneur `relative`, couches en `absolute inset-0` (test `V2Pitch.test.js`, rendu statique réel)
- [x] Affichage sous `MatchScreen` identique à l'état du 22c2 (captures sur l'image figée, 6 tailles : aucun pixel différent hors curseur de la frise) : 0 pixel différent aux 6 tailles, frise comprise ; boîtes des couches identiques ; clic joueur et survol du banc inchangés (`mesures/22d-captures.json`)
- [x] Fluidité non dégradée : ≥ 90 % de `443e8c9`, 3 passages alternés à ordre permuté : 101,9 % (55,28 contre 54,22 images/s ; état d'avant 54,94), série `22d-ordre-permute` de `mesures/22-fps-resultats.jsonl`
- [x] Test de structure ajouté à `npm test` ; `npm run build` OK, `npm run lint` sans nouvelle erreur ; suite complète au compte attendu : `ui/src/components/match/V2Pitch.test.js` (3 tests, rendu statique réel par rolldown, échoue sur l'état d'avant : 2 sur 3) ; `npm test` 100/100 ; build OK ; lint 0 erreur, 5 avertissements (inchangé) ; suite 3 663 passés, 5 ignorés (venv NLG absent du worktree), 14 désélectionnés, puis les 5 tests NLG passés une fois le venv créé : 3 668 passés, 0 ignoré, 14 désélectionnés

## Comments

**29/11/2026, clôture, passage 1.** Expert : APPROVED. QC : VALIDÉ (réserve non bloquante : le cas sans `className` est couvert par le test de structure, pas par une capture). Clôture : VALIDÉ.
- Réalisé : conteneur `data-pitch` interne qui porte le `className` et les proportions de l'appelant (`relative` ajouté seulement s'il n'est pas déjà positionné, l'écran de match le place en absolu) ; les deux SVG en `absolute inset-0 w-full h-full rounded-[inherit]` ; contrat des couches en commentaire ; test `ui/src/components/match/V2Pitch.test.js` (rendu statique réel par rolldown et `react-dom/server`), ajouté à `npm test`. Réserves A1 et A3 du 22c2 levées.
- Mesures : captures sur l'image mise en pause, 6 tailles, 0 pixel différent (premier essai sans pause écarté : la lecture n'était pas figée à la dernière taille) ; fluidité 101,9 % de `443e8c9` (série `22d-ordre-permute`) ; réponses figées régénérées sur `145a292`, empreintes identiques à `22-trace-figee.json`.
- A1 [facultatif] : `rolldown` importé par le test sans être déclaré dans `ui/package.json` (dépendance de Vite 8, épinglée par le fichier de verrouillage) ; à déclarer en devDependency si une mise à jour de Vite le retire.
- A2 [facultatif] : un arrêt brutal du test pendant l'import laisserait un dossier `ui/.v2pitch-test-*` non ignoré par git.
- A3 [facultatif] : la détection d'un `className` déjà positionné ignore les variantes préfixées (`md:absolute`) ; sans effet aujourd'hui.
- À vérifier à l'écran : rien de nouveau (affichage identique au pixel) ; le cas sans `className` n'a pas d'appelant aujourd'hui, capture à faire le jour où un appelant l'utilise.
- Durée : estimée 1 h 25 ; réelle environ 1 h 35 (15/20/30/30), + 12 % ; temps machine : régénération des réponses figées (3 min), deux séries de captures (2 × 4 min), mesure de fluidité (9 min), suite complète (16 min).
