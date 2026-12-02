# AM-01 — Catalogue des équipes (API) — 1 h 45 (moyenne)

**Status:** livré (02/12/2026), validé expert + QC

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

## Livré (02/12/2026)

- `GET /api/v2/teams` (`api/routers/v2.py`, `list_teams`) : modèle `TeamOut` (`kind`, `name`, `display_name`, `group`,
  `subgroup`, `color`, `secondary`, `known_kit`, `flag_code`), sans `strength`. `subgroup` est la source (championnat
  d'un club, confédération d'une sélection) : Angleterre a donc ses deux sous-titres, Premier League puis Championship.
- Liste calculée une fois (`team_catalog`, `lru_cache`) : clubs de `list_perso_clubs`, puis sélections de
  `load_national_teams` ; groupes dans l'ordre de la spec, puis sous-groupe, puis nom d'affichage sans accents ni casse.
- Emoji drapeau retiré par `split_flag` (même décodage que `ui/src/utils/flags.js`, y compris les drapeaux de
  subdivision : « gb-eng », « gb-sct », « gb-wls »), code drapeau dans `flag_code`.
- Client : `getV2Teams()` dans `ui/src/api/client.js`.
- Risque du ticket écarté : aucun nom de club en double dans le vivier, aucun nom commun à un club et une sélection
  (vérifié par test : `name` unique sur les 305 équipes).

## Résultats (PC, 02/12/2026)

- 214 clubs + 91 sélections ; groupes de clubs : Angleterre 44 (20 + 24), France 18, Belgique 18, Italie 20, Pays-Bas 18,
  Espagne 20, Portugal 18, Allemagne 18, Autres clubs 40 ; sélections : Europe 41, Amérique du Sud 9, Afrique 20,
  Asie 12, Amérique du Nord et centrale 7, Océanie 2. Aucun groupe vide, aucune équipe sans groupe.
- Aucun `display_name` ne commence par un emoji ; les 91 sélections ont un `flag_code` et un kit, 183 clubs sur 214.
- Temps de réponse : premier appel environ 4 s (lecture du classeur, cache existant), ensuite 0,2 ms pour valider et
  sérialiser les 305 équipes (57 Ko), critère < 50 ms.
- Tests : `tests/test_api_v2_teams.py`, 8 tests (schéma, comptes, groupes et sous-groupes, confédérations dont Suriname
  en CONCACAF, tri sans accents, retrait de l'emoji, `split_flag`, réponse en cache < 50 ms). Suite complète : 3 885
  passés, 5 ignorés (NLG), 0 échec, 2 min 20 en parallèle. UI : build OK, lint 0 erreur, 5 avertissements (inchangé).
- Non vérifié à l'écran : rien d'affiché avant AM-03 et AM-07.

## Comments

- 02/12/2026, passage 1 : expert APPROVED ; QC VALIDÉ ; clôture VALIDÉ. Remarques facultatives (non appliquées, le code
  revu reste tel quel) :
  - A1 : une source inconnue (championnat nouveau, confédération « ? ») serait rangée sans bruit dans le dernier groupe ;
    les tests de comptes la détecteraient.
  - A2 : `team_catalog` n'est pas vidé par `clear_cache` des clubs ou des sélections (sans effet sans modification du
    classeur en cours de session).
  - A3 : ordre alphabétique des imports (`ligue1sim.nations` avant `ligue1sim.coaches`).
  - Rappel de l'expert : les sélections sont listées mais pas encore jouables (`_find_club`, 404) : c'est l'objet d'AM-02.
- Durée : travail effectif environ 1 h 15 pour 1 h 45 estimées (− 29 %) ; temps machine à part : une suite (2 min 20),
  build et lint.
