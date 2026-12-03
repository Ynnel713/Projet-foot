# AM-04 — Écran face-à-face : cartes d'équipe et VS — 2 h (moyenne)

**Status:** livré (03/12/2026), validé expert + QC
**Blocked by:** 03

Chantier : `.scratch/ecran-avant-match/spec.md`.

- **Objectif** : remplacer les deux menus déroulants par deux cartes d'équipe et un « VS » central.
- **En clair** : aucun changement du moteur ; seul l'écran de réglage change.
- **Mise en page** : à partir de 768 px, `grid grid-cols-[1fr_auto_1fr] items-center gap-6 max-w-6xl mx-auto` ; mobile :
  cartes empilées, VS entre les deux (`flex flex-col`).
- **TeamCard** (proposition) :

  ```jsx
  <article style={{"--c1": t.c1, "--c2": t.c2}}
    className="relative isolate overflow-hidden rounded-3xl border border-white/10 bg-surface p-8 flex flex-col items-center gap-4 text-center">
    <div aria-hidden className="absolute inset-0 -z-10 bg-[radial-gradient(120%_80%_at_50%_0%,color-mix(in_oklab,var(--c1)_35%,transparent),transparent_70%)]" />
    <div aria-hidden className="absolute inset-x-0 top-0 h-1 bg-[linear-gradient(90deg,var(--c1),var(--c2))]" />
    <TeamLogo team={team} size={144} />
    <span className="text-caption uppercase tracking-[0.2em] text-gray-400">Domicile</span>
    <h2 className="font-display text-4xl font-bold uppercase tracking-wide text-white">{name}</h2>
    <span className="rounded-full border border-white/10 bg-white/5 px-3 py-1 font-display text-lg tracking-widest">4-2-3-1</span>
    <button className="min-h-11 rounded-full border border-white/15 px-4 text-data hover:bg-white/10 focus-visible:outline-2 focus-visible:outline-white">Changer d'équipe</button>
  </article>
  ```

- **VsBadge** : cercle `size-24 rounded-full border border-white/15 bg-white/[0.06] backdrop-blur-xl` ; filet vertical
  dégradé `--home` vers `--away` au-dessus et en dessous (horizontal sur mobile).
- **Animations** : changement d'équipe par `AnimatePresence` (clé = nom), logo et nom glissent de 12 px ; formation en
  squelette tant que `/lineup` n'a pas répondu ; cartes squelettes pendant le premier chargement (environ 15 s mesurées).
- **UX** : un seul bouton explicite par carte (cible ≥ 44 px), la carte entière n'est pas cliquable ; nom long tronqué
  sur deux lignes au plus avec `title` ; libellés « Domicile » et « Extérieur » lus par les lecteurs d'écran
  (`aria-labelledby`).
- **Critères** : aucun `<select>` dans l'écran ; pas de défilement horizontal de 375 à 1920 px ; nom le plus long du
  vivier sur deux lignes au plus à 375 px ; formation identique à celle de `/api/v2/lineup`.
- **Tests** : `npm run build`, `npm run lint` (0 erreur) ; captures à 375, 768, 1280 et 1920 px.
- **Estimation** : analyse 15 min, développement 1 h 05, tests 15 min, vérifications 25 min ; total 2 h (moyenne).

## Décisions du propriétaire (03/12/2026, avant le code)

- Transition jusqu'à AM-07 : « Nouvel écran en aperçu (Recommandé) » : l'ancien écran reste celui de `/v2` (on peut
  toujours jouer) ; le nouvel écran s'ouvre par `/v2?apercu=1` jusqu'à AM-07, puis devient l'écran par défaut.
- Affiche d'ouverture : « Dernier match, sinon PSG–OM (Recommandé) » : les deux équipes du dernier match lancé
  (mémorisées dans le navigateur), sinon Paris Saint-Germain – Olympique Marseille.
- Estimation revue en conséquence : 2 h 10 (mémoire du dernier match et mode aperçu, environ 10 min).

## Livré (03/12/2026)

- `ui/src/components/match/setup/` : `MatchSetup.jsx` (assembleur, `MotionConfig reducedMotion="user"`, en-tête
  « Match amical », note d'aperçu), `TeamCard.jsx` (carte et `TeamCardSkeleton`), `VsBadge.jsx`. Mise en page : mobile
  en colonne (carte, VS, carte) ; à partir de 768 px, grille `minmax(0,1fr) auto minmax(0,1fr)`, cartes étirées à la
  même hauteur, VS centré ; largeur maximale `max-w-6xl`.
- Carte : `am-halo` (sur `--c1-ui`), filet `am-stripe` (`--c1` vers `--c2`), logo `TeamLogo` 112 px puis 144 px avec
  `am-logo-glow`, côté (`Domicile`, `Extérieur`), nom en Barlow Condensed majuscules (30 px jusqu'à 1024 px, 36 px
  au-delà ; deux lignes au plus, `title` ; interligne 1,1 et marge de 2 px pour ne pas rogner les accents), formation de
  `/api/v2/lineup` ou squelette, bouton « Changer d'équipe » (44 px, en bas de carte, `aria-label` avec le côté) ;
  carte non cliquable ; `aria-labelledby` sur le côté et le nom ; changement d'équipe : `AnimatePresence` (clé = nom),
  glissement de 12 px. Squelettes pendant le chargement du catalogue.
- VS : disque `am-glass` 72 px puis 96 px, « VS » italique 26 puis 32 px ; filets dégradés (`--c1-ui` domicile vers
  extérieur), horizontaux sur mobile, verticaux à partir de 768 px.
- `ui/src/utils/teamCatalog.js` : `initialTeams` (dernier match s'il existe encore, sinon PSG – OM, sinon les deux
  premières équipes), `readLastMatch` et `saveLastMatch` (clé `simulafoot.v2.dernierMatch`, stockage injecté, erreurs
  tolérées) ; `DEFAULT_HOME`, `DEFAULT_AWAY` (décision ci-dessus).
- `useMatchSetup` : affiche d'ouverture posée au chargement du catalogue, feuilles de match demandées pour les deux
  équipes ; remarque A1 d'AM-03 : `error` (catalogue) et `lineupError` (feuille de match, effacée par `setTeam`) séparées.
- `teamTheme` : remarque A2 d'AM-03, forme courte `#rgb` acceptée comme `valid()` de `teamColors.js` (test ajouté).
- `V2Match.jsx` : `/v2?apercu=1` affiche le nouvel écran tant qu'aucun match n'est en cours ; le lancement de l'ancien
  écran mémorise les deux équipes (`saveLastMatch`). « Changer d'équipe » ouvre l'état `picker` du hook ; la modale qui
  le lit arrive en AM-06.
- Tests `node --test` : `teamCatalog.test.js` (3), `teamTheme.test.js` (+ 1).

## Résultats (PC, navigateur intégré, 03/12/2026)

- Aucun `<select>` dans le nouvel écran (0 compté) ; l'ancien écran de `/v2` en garde 2, inchangé.
- Formation affichée = `/api/v2/lineup` : PSG « 4-3-3 Attacking », OM « 4-2-3-1 » (lu dans la page et dans l'API).
- Pas de défilement horizontal à 375, 768, 1280 et 1920 px (`scrollWidth` = largeur de la fenêtre).
- Noms les plus longs du vivier (« Borussia Mönchengladbach », « Bosnie-Herzégovine », mot le plus long du catalogue) :
  à 375 px, 2 lignes et 1 ligne, aucun dépassement ; à 768 px, 2 et 1 ; à 1280 et 1920 px, 1 et 1.
  Défauts trouvés et corrigés pendant la vérification : à 768 px, en 36 px, « MÖNCHENGLADBACH » (226 px en 30 px) était
  coupé au milieu du mot et tronqué (3 lignes) ; d'où 30 px et marges de 20 px jusqu'à 1024 px. Accents rognés de 1 à
  2 px (interligne 1,05) : interligne 1,1 et marge de 2 px. Cartes de hauteurs différentes : étirées, bouton en bas.
- Couleurs (remarque d'AM-03) : PSG halo sur `#737da3` ; Angers `#191919`, halo sur `#808080`, filet du noir vers
  `#ebebeb` ; Bolton Wanderers (sans kit ni logo, 31 équipes sans kit) : halo gris de repli, écusson « BW ».
- Console du navigateur : aucune erreur.
- Captures prises à 375, 768, 1280 et 1920 px (navigateur intégré).
- UI : `npm test` 112 passés, `npm run build` OK, `npm run lint` 0 erreur, 5 avertissements (inchangé). Suite Python :
  3 894 passés, 5 ignorés (NLG), 2 min 17.
- Non vérifié : la mémoire du dernier match par un vrai lancement depuis l'ancien écran (une ligne, fonctions testées
  par `node --test`) ; l'animation de changement d'équipe (aucun moyen de changer d'équipe avant AM-06/07) ; le rendu
  sous `prefers-reduced-motion`.

## Comments
- 03/12/2026 (clôture d'AM-03) : remarques facultatives de l'expert à traiter ici : `error` de `useMatchSetup` (séparer
  catalogue et feuilles de match, ou effacer dans `setTeam`) ; motif `HEX` de `teamTheme` aligné sur `valid()` de
  `teamColors.js` (`#rgb`) ; vérifier à l'écran halo et ombre du logo (`--c1-ui`) et filet (`--c1`, `--c2`) pour PSG,
  Angers et un club sans kit.
- 03/12/2026, passage 1 : expert APPROVED ; QC VALIDÉ ; clôture VALIDÉ. Remarques facultatives de l'expert, reportées :
  - A1 (AM-05 ou AM-07) : après un échec du catalogue, les squelettes pulsent sans fin à côté du message : état vide ou
    bouton « Réessayer ».
  - A2 : catalogue d'une seule équipe, `away` nul et squelette (sans conséquence réelle).
  - A3 (AM-06) : « Changer d'équipe » sans effet visible tant que la modale ne lit pas `picker`.
  - À vérifier dès qu'on peut changer d'équipe : animation de changement et rendu sous `prefers-reduced-motion` ;
    retirer le paramètre `apercu` quand le nouvel écran deviendra celui par défaut (AM-07 ou AM-10).
- Durée : travail effectif environ 2 h 30 pour 2 h 10 estimées (+ 15 %) ; temps machine à part : tests UI, build,
  lint, une suite Python (2 min 17).
