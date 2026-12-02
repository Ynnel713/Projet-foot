# AM-00 — Choix visuels à valider (jetons du design system) — 30 min (élevée)

**Status:** livré (02/12/2026), validé expert + QC

Chantier : `.scratch/ecran-avant-match/spec.md`.

- **Objectif** : fixer les constantes produit avant tout code ; la demande s'écarte de `docs/DESIGN.md` (pas d'ombres,
  bouton principal bleu, or réservé aux trophées).
- **En clair** : rien ne change dans le moteur ; on décide l'apparence de l'écran avant de le construire.
- **Proposition à valider** :
  - Bouton « LANCER LE MATCH » : fond ivoire `#f2efe6` (déjà `OFF_WHITE` dans `teamColors.js`), texte `#0b0f14`,
    Barlow Condensed 20 px gras, majuscules, interlettrage 0,18 em, hauteur 56 px, rayon 16 px ; au survol, liseré
    dégradé des deux couleurs d'équipe et élévation de 2 px. Le bleu `accent` reste aux actions secondaires.
  - Cartes d'équipe : halo radial de la couleur principale à 35 % (`color-mix` en oklab), filet de 4 px principale vers
    secondaire en haut, bordure blanche à 10 %, rayon 24 px.
  - Logo : ombre portée colorée (couleur principale à 45 %, flou 32 px) — **exception à « pas d'ombres »**.
  - VS : cercle de 96 px en verre dépoli (`backdrop-blur-xl`, blanc à 6 %, bordure blanche à 15 %, reflet interne),
    « VS » en Barlow Condensed 32 px italique.
  - Repli d'une équipe sans kit connu : halo neutre `#5c6878` (gray-600).
  - Typographie inchangée (Barlow Condensed, IBM Plex Sans).
  - Durées d'animation : 200 ms (survol), 280 ms (modale), 500 ms (tirage aléatoire) ; toutes coupées sous
    `prefers-reduced-motion`.
- **Livrable** : décisions notées ici, section ajoutée à `docs/DESIGN.md` (écran avant-match), jetons dans `ui/src/index.css`.
- **Critères** : chaque jeton validé ou remplacé par le propriétaire ; contraste du texte du bouton ≥ 4,5:1 (attendu
  environ 17:1).
- **Estimation** : analyse 10 min, rédaction 15 min, vérification 5 min ; total 30 min (élevée). Hypothèse : une seule
  séance de validation.

## Décisions (02/12/2026)

Maquette : `.scratch/ecran-avant-match/maquettes/00-jetons.html` (servie par `maquettes-statiques` de `.claude/launch.json`), captures `00-jetons.jpg` (bureau) et `00-jetons-mobile.jpg` (375 px). Deux variantes présentées : A (premium, exceptions à `docs/DESIGN.md`) et B (conforme).

- **Choix du propriétaire : variante A entière**, « ok la variante A est superbe » : bouton ivoire `#f2efe6` / `#0b0f14` (16,7:1, mesuré avec `contrast` de `teamColors.js`), halo radial à 35 %, filet dégradé de 4 px, ombre colorée du logo (45 %, flou 32 px), VS en verre dépoli (96 px), rayons 24 px (carte) et 16 px (bouton), durées 200 / 280 / 500 ms, repli `#5c6878`.
- **Défaut relevé sur la maquette, corrigé** : le halo d'un club sombre disparaît sur le fond (PSG `#293657`) ; le halo se lit sur la variante d'interface `uiColor` (PSG `#737da3`, Angers `#808080`).
- **Défaut relevé par le propriétaire, corrigé** : boutons dont le texte passait sur deux ou trois lignes et sortait du bouton (« attention certains boutons sont ratés ») ; le texte ne revient plus à la ligne, et sur mobile le bouton principal passe en pleine largeur au-dessus du tirage aléatoire (interlettrage 0,12 em). Vérifié par calcul à 375 px : aucun bouton dont le contenu dépasse (largeur et hauteur), page sans défilement horizontal.
- **Livré** : section « Écran avant-match (exception) » et ligne du journal des décisions dans `docs/DESIGN.md` ; jetons `kickoff`, `kickoff-ink`, `team-fallback`, `radius-hero`, `radius-cta`, durées `--am-*-ms` et classes `am-halo`, `am-stripe`, `am-logo-glow`, `am-glass` dans `ui/src/index.css` (utilisées à partir d'AM-03 et AM-04).

## Comments

- 02/12/2026, passage 1 : expert APPROVED ; QC VALIDÉ ; clôture VALIDÉ. Remarques facultatives de l'expert, reportées à AM-03 et AM-04 :
  - A1 : remettre à 0 les durées `--am-*-ms` sous `prefers-reduced-motion` (aucun composant ne les utilise encore).
  - A2 : repli `var(--c1, var(--color-team-fallback))` dans `am-halo`, `am-stripe`, `am-logo-glow`.
  - A3 : vérifier `-webkit-backdrop-filter` pour `am-glass` (anciens Safari iOS).
- Durée : travail effectif environ 1 h 05 pour 30 min estimées (+ 117 %) : maquette à deux variantes non prévue (le conflit avec `docs/DESIGN.md` demandait de montrer les deux), serveur de maquette, correction des boutons relevée par le propriétaire et vérification à 375 px ; temps machine à part : build, lint, tests UI, suite Python (4 min 34).
