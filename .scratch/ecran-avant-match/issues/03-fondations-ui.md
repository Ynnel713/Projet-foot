# AM-03 — Fondations UI : logo, thème d'équipe, normalisation — 1 h 30 (moyenne)

**Status:** livré (03/12/2026), validé expert + QC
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

## Livré (03/12/2026)

- `ui/src/utils/teamSearch.js` : `normalize(text)` : emoji drapeau retiré (indicateurs régionaux, drapeau noir et
  étiquettes des subdivisions), NFD sans diacritiques, minuscules, lettres sans décomposition ramenées à l'ASCII
  (ø, æ, œ, ß, đ, ł, ı, þ, ð : sinon « bodo » ne trouverait pas « FK Bodø/Glimt »), espaces réduits.
- `ui/src/utils/teamTheme.js` : `teamTheme(team)` donne `--c1` (principale du maillot), `--c2` (secondaire, ou la
  principale si absente), `--c1-ui` (`uiColor(--c1)`, 4,5:1 sur le fond) ; repli `#5c6878` (`TEAM_FALLBACK`, jeton
  `--color-team-fallback` d'AM-00) si le kit est inconnu ou la couleur invalide.
- `ui/src/components/common/TeamLogo.jsx` : club, `clubLogoUrl` ; sélection, drapeau flagcdn (160 px au-delà de 40 px,
  `flagUrl(code, width)` ajouté à `flags.js`, 40 par défaut, appelants inchangés) ; image invisible tant qu'elle n'a pas
  chargé, puis fondu et échelle 0,92 → 1 en `--am-dialog-ms` ; échec ou image absente : écusson SVG (bouclier sur la
  couleur de repli, initiales `clubInitials`) ; `alt` vide ; état remis à zéro à chaque changement d'équipe (`key`).
- `ui/src/hooks/useMatchSetup.js` : catalogue chargé une fois par page (`loadCatalog`, promesse en cache, vidée si
  échec), feuilles de match en cache par nom (`loadLineup`, réutilisable par le lancement de `V2Match.jsx` au ticket 05),
  `home`, `away`, `picker: { open, side }`, `lineups`, actions `setTeam`, `openPicker`, `closePicker`, `choose`. Pas
  encore monté (tickets 04 à 07).
- `ui/src/index.css`, remarques facultatives de l'expert à AM-00 : durées `--am-*-ms` à 0 sous
  `prefers-reduced-motion` ; repli `var(--color-team-fallback)` dans `am-halo`, `am-stripe`, `am-logo-glow` ;
  `-webkit-backdrop-filter` dans `am-glass`. Halo et ombre du logo lisent `--c1-ui` (décision AM-00 : halo sur
  `uiColor`), le filet lit les vraies couleurs `--c1` et `--c2`.
- Tests `node --test` : `teamSearch.test.js` (4) et `teamTheme.test.js` (4), ajoutés au script `test`.

## Résultats (PC, 03/12/2026)

- `normalize("Atlético") === normalize("atletico")` (test) ; PSG `#293657` : 1,61:1 sur le fond, `--c1-ui` `#737da3` à 4,75:1
  ≥ 4,5:1 (test, et pour les 341 kits de `teamColors.sample.json`).
- Vérifié dans le navigateur intégré (serveur Vite, composant rendu à part, fond `#0b0f14`) : logo du PSG et drapeau de
  la France chargés et visibles ; Birmingham City et Bolton Wanderers (sans logo, 58 clubs sur 214 dans ce cas) :
  écusson « BC », « BW », aucune image cassée visible. Halo, filet et ombre du logo non visibles sur ce rendu : Tailwind
  n'émet les utilitaires `am-*` que s'ils sont employés dans le code, ce qui arrive au ticket 04 (à vérifier à l'écran).
- UI : `npm test` 108 passés (100 + 8), `npm run build` OK, `npm run lint` 0 erreur, 5 avertissements (inchangé).
  Suite Python : 3 894 passés, 5 ignorés (NLG), 2 min 17.

## Comments

- 02/12/2026 (clôture d'AM-00) : à traiter ici ou en AM-04, remarques facultatives de l'expert : durées `--am-*-ms` à 0 sous `prefers-reduced-motion` ; repli `var(--c1, var(--color-team-fallback))` dans `am-halo`, `am-stripe`, `am-logo-glow` ; `-webkit-backdrop-filter` pour `am-glass`. Le halo se calcule sur `uiColor` (décision AM-00).
- 03/12/2026, passage 1 : expert APPROVED ; QC VALIDÉ ; clôture VALIDÉ. Remarques d'AM-00 traitées ici (durées à 0,
  repli `--color-team-fallback`, `-webkit-backdrop-filter`). Remarques facultatives reportées à AM-04 :
  - A1 : `error` de `useMatchSetup` partagé entre catalogue et feuilles de match, jamais remis à null : séparer ou
    effacer dans `setTeam` au montage du hook.
  - A2 : `teamTheme` n'accepte que `#rrggbb` (`teamColors.js` accepte aussi `#rgb`) : aligner sur `valid()`.
  - À vérifier à l'écran en AM-04 : halo et ombre du logo sur `--c1-ui`, filet sur `--c1`/`--c2` (PSG, Angers, club
    sans kit).
- Durée : travail effectif environ 1 h 20 pour 1 h 30 estimées (− 11 %) ; temps machine à part : tests UI, build, lint,
  une suite Python (2 min 17).
