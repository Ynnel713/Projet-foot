# AM-01 — Catalogue des équipes (API) — 1 h 45 (moyenne)

**Status:** à faire

Chantier : `.scratch/ecran-avant-match/spec.md`.

- **Objectif** : une seule liste pour la modale, avec le type, le groupe d'affichage et les couleurs de chaque équipe.
- **En clair** : aucun changement du moteur ; l'API décrit les équipes que l'on peut choisir.
- **Tâches** :
  - `GET /api/v2/teams` : `kind` (`club` ou `nation`), `name` (identifiant envoyé au moteur), `display_name` (sans emoji
    drapeau), `group` et `subgroup` (tableau de correspondance de la spec), `color`, `secondary`, `known_kit`,
    `flag_code` (sélections).
  - Clubs : `list_perso_clubs` (214) ; sélections : `load_national_teams` (91). Pas de `strength` (exclusion « bilan des
    forces »).
  - Ordre : groupes dans l'ordre de la spec, équipes par nom d'affichage (tri insensible aux accents).
  - Formation non incluse : lue à la sélection via `/api/v2/lineup` (ticket 03).
  - Client : `getV2Teams()` dans `ui/src/api/client.js`.
- **Critères** : 214 clubs + 91 sélections ; 9 groupes de clubs et 6 de sélections, aucun groupe vide ni équipe sans
  groupe ; aucun `display_name` ne commence par un emoji ; réponse < 50 ms après le premier chargement (cache existant).
- **Tests** : pytest du schéma, des comptes par groupe, de la correspondance des confédérations, du retrait de l'emoji.
- **Estimation** : analyse 15 min, développement 45 min, tests 30 min, vérifications 15 min ; total 1 h 45 (moyenne).
  Temps machine : suite complète environ 2 min 30 (PC).
- **Risque** : un même nom de club dans deux championnats (`load_all_clubs` groupe par couple) : vérifier l'unicité.
