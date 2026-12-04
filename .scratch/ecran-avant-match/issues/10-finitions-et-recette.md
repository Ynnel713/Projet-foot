# AM-10 — Finitions et recette de l'écran avant-match — 1 h 30 (moyenne)

**Status:** fusionné dans `E08` (04/12/2026, `.scratch/ecran-avant-match/issues/E08-ecran-avant-match-recherche-et-recette.md`, décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)) ; statut précédent : à faire
**Blocked by:** 02, 03, 04, 05, 06, 07, 08, 09 → lots : `E07`

Chantier : `.scratch/ecran-avant-match/spec.md`.

- **Objectif** : un écran complet, cohérent et vérifié.
- **En clair** : aucun changement du moteur.
- **Tâches** :
  - `prefers-reduced-motion` partout ; focus visible sur tout élément interactif ; cibles ≥ 44 px.
  - Ancien `MatchSetup.jsx` retiré, imports nettoyés.
  - Vérifications à l'écran : club sans logo, club sans kit, deux équipes de couleurs proches, nom le plus long, sélection
    contre sélection, premier chargement lent.
  - Documentation : `docs/DESIGN.md` (écran avant-match), `docs/PLAN_V2.md`, spec du chantier.
- **Critères** : `npm run build` OK ; `npm run lint` 0 erreur (5 avertissements existants, aucun nouveau) ; `npm test`
  OK ; suite Python complète conforme à l'attendu (PC) ; captures à 375, 768, 1280 et 1920 px ; un match lancé depuis
  l'écran va jusqu'au rejeu.
- **Estimation** : analyse 10 min, développement 30 min, tests 20 min, vérifications 30 min ; total 1 h 30 (moyenne).
  Temps machine : suite complète environ 2 min 30 (PC), build environ 30 s.
