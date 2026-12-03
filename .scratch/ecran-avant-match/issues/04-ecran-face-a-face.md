# AM-04 — Écran face-à-face : cartes d'équipe et VS — 2 h (moyenne)

**Status:** à faire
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

## Comments
- 03/12/2026 (clôture d'AM-03) : remarques facultatives de l'expert à traiter ici : `error` de `useMatchSetup` (séparer
  catalogue et feuilles de match, ou effacer dans `setTeam`) ; motif `HEX` de `teamTheme` aligné sur `valid()` de
  `teamColors.js` (`#rgb`) ; vérifier à l'écran halo et ombre du logo (`--c1-ui`) et filet (`--c1`, `--c2`) pour PSG,
  Angers et un club sans kit.
