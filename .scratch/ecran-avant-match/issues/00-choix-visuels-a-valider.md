# AM-00 — Choix visuels à valider (jetons du design system) — 30 min (élevée)

**Status:** à faire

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
