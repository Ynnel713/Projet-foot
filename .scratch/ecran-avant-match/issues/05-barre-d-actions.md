# AM-05 — Barre d'actions : « LANCER LE MATCH » et « Équipes aléatoires » — 1 h 15 (moyenne)

**Status:** à faire
**Blocked by:** 04

Chantier : `.scratch/ecran-avant-match/spec.md`.

- **Objectif** : les deux boutons du bas de l'écran.
- **En clair** : aucun changement du moteur ; le lancement appelle les mêmes routes qu'aujourd'hui.
- **LANCER LE MATCH** : jetons du ticket 00 ; états repris de `MatchSetup` (désactivé si deux équipes identiques ou
  catalogue absent ; préparation) ; pendant la préparation, la progression remplit le bouton (`width: progress%`, couche
  claire à 25 %) avec « Préparation… 42 % » ; `aria-busy`, progression annoncée (`aria-live="polite"`, par paliers de 25 %).
- **Équipes aléatoires** : bouton secondaire en contour, icône `Dices` (lucide) qui tourne de 360° en 500 ms ; tire deux
  équipes distinctes. **Décision ouverte** : tirage du type d'abord (deux clubs ou deux sélections, recommandé) ou
  mélange libre. `Math.random` (choix d'interface, hors résultat sportif : la règle de déterminisme ne s'applique pas).
- **Critères** : sur 1 000 tirages (test), jamais deux fois la même équipe, les deux types représentés ; lancement inchangé
  (mêmes appels `startV2Match` et `getV2Lineup`, sans second appel si la lineup est en cache).
- **Tests** : `node --test` du tirage (générateur injecté) ; build, lint ; essai réel d'un lancement.
- **Estimation** : analyse 10 min, développement 40 min, tests 15 min, vérifications 10 min ; total 1 h 15 (moyenne).

## Comments
- 03/12/2026 (clôture d'AM-04) : l'écran face-à-face est en aperçu (`/v2?apercu=1`, `components/match/setup/`) ; le
  lancement se branche ici sur `useMatchSetup` (feuilles de match en cache : `loadLineup`) et doit appeler
  `saveLastMatch` comme l'ancien écran. Remarque A1 de l'expert à AM-04, ici ou en AM-07 : après un échec du catalogue,
  remplacer les squelettes par un état vide ou un bouton « Réessayer ».
