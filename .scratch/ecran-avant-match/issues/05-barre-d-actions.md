# AM-05 — Barre d'actions : « LANCER LE MATCH » et « Équipes aléatoires » — 1 h 15 (moyenne)

**Status:** livré (03/12/2026), validé expert + QC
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

## Décision du propriétaire (03/12/2026, avant le code)

- Tirage : « Type d'abord, 50/50 (Recommandé) » : pile ou face entre « deux clubs » et « deux sélections », puis deux
  équipes au hasard dans ce type ; jamais de club contre sélection.
- Estimation revue : 1 h 30 (bouton « Réessayer », remarque A1 d'AM-04, et lancement paramétré pour les deux écrans).

## Livré (03/12/2026)

- `ui/src/utils/teamDraw.js` : `drawTeams(teams, rng = Math.random)` ; `KIND_SHARE_CLUB = 0.5` (décision ci-dessus) ;
  second tirage parmi les autres équipes (jamais la même) ; type trop petit : l'autre type ; moins de deux équipes : null.
- `ui/src/components/match/setup/SetupActions.jsx` : « LANCER LE MATCH » (jetons AM-00 : ivoire `kickoff`, texte
  `kickoff-ink`, 56 px, `rounded-cta`, Barlow Condensed 20 px gras majuscules, interlettrage 0,18 em puis 0,12 em sur
  mobile, jamais sur deux lignes ; au survol, élévation de 2 px et liseré aux couleurs `--c1-ui` des deux équipes) ;
  pendant la préparation, fond à 60 % rempli par la progression (`width: progress%`), « Préparation… 42 % »,
  `aria-busy`, annonce `aria-live="polite"` par paliers de 25 % ; désactivé si les deux équipes sont identiques ou si le
  catalogue manque. « Équipes aléatoires » : contour, icône `Dices` qui tourne d'un tour (500 ms, coupé sous
  `prefers-reduced-motion` par le `MotionConfig` de l'écran). Mobile : bouton principal pleine largeur au-dessus du
  tirage. Écart à la spec : la « couche claire à 25 % » ne se verrait pas sur un fond ivoire ; le bouton passe à 60 %
  pendant la préparation et la progression le remplit en ivoire plein.
- `useMatchSetup` : `randomize(rng)` (pose les deux équipes et demande leurs feuilles de match) et `retry()` (nouvel
  essai du catalogue). `MatchSetup.jsx` (assembleur) : barre d'actions ; échec du catalogue (remarque A1 d'AM-04) :
  message et bouton « Réessayer » au lieu des squelettes ; erreur de lancement affichée ; note d'aperçu mise à jour.
- `V2Match.jsx` : `handleLaunch(homeName, awayName)` commun aux deux écrans (l'ancien appelle
  `handleLaunch(home, away)`) ; mêmes appels qu'avant (`startV2Match`, puis lecture par `getV2Match`) ; feuilles de match
  par `loadLineup` (cache de `useMatchSetup`) au lieu de `getV2Lineup` : une feuille déjà chargée par une carte n'est pas
  redemandée ; `saveLastMatch` au lancement (AM-04) ; message « Choisis deux équipes différentes. ».
- Tests `node --test` : `teamDraw.test.js` (3).

## Résultats (PC, navigateur intégré, 03/12/2026)

- 1 000 tirages (générateur mulberry32, graine 20261203) : jamais deux fois la même équipe, jamais un club contre une
  sélection, les deux types présents (écart à 500 de moins de 60 vérifié), plus de 250 équipes différentes tirées.
- Au navigateur : 8 clics sur « Équipes aléatoires », 8 affiches du même type (7 de sélections, 1 de clubs) ; la carte
  glisse vers la nouvelle équipe.
- Essai réel d'un lancement depuis l'aperçu : Bosnie-Herzégovine – Qatar, « Préparation… 42 % » (`aria-busy`) puis
  écran de match en direct au bout de 2 à 3 s ; réseau : 1 appel `/api/v2/matches/start`, puis les lectures
  `/api/v2/matches/{id}`, **0 appel `/api/v2/lineup` au lancement** (31 avant, 31 après : feuilles reprises du cache) ;
  dernier match mémorisé.
- 375 px : « LANCER LE MATCH » 343 × 56 px au-dessus d'« Équipes aléatoires » 343 × 48 px, texte sans débordement, pas
  de défilement horizontal.
- Incident de vérification, sans défaut du code : panneau du navigateur masqué et onglet en arrière-plan, les animations
  (`requestAnimationFrame`) étaient suspendues et la carte restait figée ; onglet remis au premier plan, l'animation se
  termine normalement.
- UI : `npm test` 115 passés, `npm run build` OK, `npm run lint` 0 erreur, 5 avertissements (inchangé). Suite Python :
  3 894 passés, 5 ignorés (NLG), 2 min 27.
- Non vérifié : l'état « Réessayer » (il faudrait couper l'API) ; le liseré de survol à l'écran ; le lancement depuis
  l'ancien écran après le changement d'appel (même fonction, appelée avec `home`, `away`) ; le rendu sous
  `prefers-reduced-motion`.

## Comments
- 03/12/2026 (clôture d'AM-04) : l'écran face-à-face est en aperçu (`/v2?apercu=1`, `components/match/setup/`) ; le
  lancement se branche ici sur `useMatchSetup` (feuilles de match en cache : `loadLineup`) et doit appeler
  `saveLastMatch` comme l'ancien écran. Remarque A1 de l'expert à AM-04, ici ou en AM-07 : après un échec du catalogue,
  remplacer les squelettes par un état vide ou un bouton « Réessayer ».
- 03/12/2026, passage 1 : expert APPROVED ; QC VALIDÉ ; clôture VALIDÉ. Remarques facultatives :
  - A1 de l'expert (reportée à AM-07) : l'erreur de l'aperçu partage l'état `error` de l'ancien écran (« Impossible de
    charger les clubs. » si `/api/clubs` échoue, « Échec de la simulation. » qui reste après un nouveau tirage) :
    séparer les erreurs ou ne plus appeler `getPersoClubs` quand l'aperçu deviendra l'écran par défaut.
  - A2 : écart à la spec (fond à 60 % rempli en ivoire plein au lieu d'une couche claire à 25 %), signalé au propriétaire.
  - A3 : feuilles de match en cache pour toute la session (sans effet tant qu'aucune édition de club en direct n'existe).
  - Doute du QC sur l'ordre `aria-busy:opacity-100` / `disabled:opacity-40` : levé après clôture, barre d'actions rendue
    à part en état « préparation » au navigateur intégré : opacité 1, fond ivoire à 60 %.
- Durée : travail effectif environ 1 h 25 pour 1 h 30 estimées (− 6 %) ; temps machine à part : un vrai match, tests
  UI, build, lint, une suite Python (2 min 27).
