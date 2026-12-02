# AM-03 — Fondations UI : logo, thème d'équipe, normalisation — 1 h 30 (moyenne)

**Status:** à faire
**Blocked by:** 00, 01

Chantier : `.scratch/ecran-avant-match/spec.md`.

- **Objectif** : les briques partagées par l'écran et la modale.
- **En clair** : aucun changement du moteur ; affichage seulement.
- **Tâches** :
  - `TeamLogo` (`components/common/`) : club, `clubLogoUrl` ; sélection, drapeau (`flags.js`) ; échec de chargement,
    écusson SVG neutre (bouclier, initiales `clubInitials`). Apparition : fondu et échelle 0,92 vers 1 en 280 ms après
    `onLoad`. `alt` vide (le nom est toujours affiché à côté).
  - `teamTheme(team)` (`utils/`, fonction pure) : `--c1`, `--c2`, `--c1-ui` (contraste ≥ 4,5:1 sur le fond par la règle de
    `teamColors.js`), repli neutre si `known_kit` faux.
  - `normalize(str)` (`utils/teamSearch.js`) : NFD sans diacritiques, minuscules, emoji drapeau retiré, espaces réduits.
  - `useMatchSetup` (`hooks/`) : catalogue chargé une fois, `home`, `away`, `picker: { open, side }`, lineups en cache par
    nom (réutilisées par le lancement de `V2Match.jsx`).
- **Critères** : `normalize("Atlético")` = `normalize("atletico")` ; thème d'un club sombre (PSG) lisible à 4,5:1 ; club
  sans logo : écusson, aucune image cassée.
- **Tests** : `node --test` pour `normalize` et `teamTheme` (ajoutés au script `test` de `ui/package.json`).
- **Estimation** : analyse 15 min, développement 45 min, tests 20 min, vérifications 10 min ; total 1 h 30 (moyenne).

## Comments

- 02/12/2026 (clôture d'AM-00) : à traiter ici ou en AM-04, remarques facultatives de l'expert : durées `--am-*-ms` à 0 sous `prefers-reduced-motion` ; repli `var(--c1, var(--color-team-fallback))` dans `am-halo`, `am-stripe`, `am-logo-glow` ; `-webkit-backdrop-filter` pour `am-glass`. Le halo se calcule sur `uiColor` (décision AM-00).
