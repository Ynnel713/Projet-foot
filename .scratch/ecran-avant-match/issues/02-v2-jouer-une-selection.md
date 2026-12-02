# AM-02 — V2 : jouer une sélection — 1 h 30 (faible)

**Status:** livré (02/12/2026), validé expert + QC

Chantier : `.scratch/ecran-avant-match/spec.md`.

- **Objectif** : que le moteur V2 accepte une sélection nationale (onglet SÉLECTIONS de la modale).
- **En clair** : le moteur physique ne change pas ; on lui donne l'effectif d'une sélection (23 joueurs déjà transposés
  par `_as_national_player`) au lieu de celui d'un club.
- **Tâches** :
  - `_find_club` (`api/routers/v2.py`) : chercher aussi dans `load_national_teams` (nom exact, emoji compris).
  - `/api/v2/lineup` : formation, numéros et kit d'une sélection (`kit_for` couvre déjà les 91).
  - Vérifier que les attributs FM des joueurs transposés suffisent au moteur (profil complet repris depuis le 28/09/2026).
  - Club contre sélection : accepté par l'API (décision d'interface au ticket 05).
- **Critères** : 3 matchs entre sélections (dont un hors UEFA) jusqu'à 90 min sans erreur ; deux exécutions à graine
  fixée, mêmes empreintes (PC) ; `/lineup` d'une sélection : 11 titulaires, gardien n° 1.
- **Tests** : pytest de `_find_club` (club, sélection, inconnu = 404) et de `/lineup` d'une sélection ; un match court
  (quelques minutes) entre sélections dans la suite.
- **Estimation** : analyse 30 min, développement 20 min, tests 25 min, vérifications 15 min ; total 1 h 30 (faible).
  Temps machine : 3 matchs environ 10 min, suite complète environ 2 min 30 (PC).
- **Risque** : effectifs de sélection jamais passés dans le moteur physique (postes, gardiens remplaçants). Si un défaut
  moteur apparaît : ticket séparé, onglet SÉLECTIONS masqué en attendant.

## Livré (02/12/2026)

- `_find_club` (`api/routers/v2.py`) cherche d'abord parmi les clubs (`load_all_clubs`, inchangé), puis parmi les
  sélections complètes (`load_national_teams`, nom exact, emoji drapeau compris) ; sinon 404. `/api/v2/lineup`,
  `/api/v2/matches` et `/api/v2/matches/start` passent tous par `_find_club` : une sélection y est donc acceptée, contre
  une sélection ou contre un club. Moteur inchangé.
- Tests : `tests/test_api_v2_nations.py` (5) : club et sélection trouvés, nom inconnu et nom sans emoji (« France »)
  en 404, `/lineup` d'une sélection (11 titulaires, gardien n° 1, kit connu), match de 4 min entre sélections.

## Résultats (PC, 02/12/2026)

- **Effectifs** : les sélections comptent **18 joueurs**, pas 23 (classeur : « COMPLET (18/18) » ; les docstrings de
  `nations.py` et deux tableaux de la documentation disent encore 23/23). Attributs FM absents pour 57 joueurs sur 1 638
  (3,5 %), contre 246 sur 6 200 en club (4,0 %) : même couverture, déjà gérée par le moteur.
- **Compositions des 91 sélections** : 11 titulaires et gardien n° 1 partout ; 9 formations (4-2-3-1 38, 4-3-3 Attacking
  22, 4-4-2 15...). Gardien remplaçant présent pour 90 sur 91.
- **Matchs de 90 min** (graine 20261202 + i, chacun deux fois, 6 processus, environ 94 s par match) :

  | Match | Score | Images | Empreintes des deux exécutions |
  |---|---|---|---|
  | France – Brésil | 6-0 | 6 300 | `38237ef520d9d663`, identiques |
  | Maroc – Japon (hors UEFA) | 2-6 | 6 319 | `50be17f2c33fd915`, identiques |
  | Espagne – Angleterre | 3-15 | 6 660 | `20ca01e14069a23d`, identiques |

  Critères tenus : aucune erreur jusqu'à 90 min, déterminisme à graine fixée.
- **Défaut trouvé (hors périmètre, ticket séparé `02b`)** : `pick_best_formation` titularise **deux gardiens pour
  l'Espagne** (David Raya en défense, n° 5), seule équipe touchée sur 91 sélections et 214 clubs. L'effectif n'a aucun
  latéral droit (4 LB) ; le dernier recours de `_assign_slots` complète une place vide « avec les meilleurs joueurs
  restants quel que soit leur poste », gardien compris. Effet en jeu, Espagne – Angleterre sur 3 graines : 4-18, 5-13,
  3-15 avec l'effectif réel ; 2-9, 4-7, 4-8 sans Raya (un seul gardien titulaire). Le défaut double environ les buts
  encaissés ; `lineup.py` sert aussi au V1.
- **À surveiller** : même sans le défaut, ces matchs de sélections marquent 6 à 12 buts (clubs : environ 5,4 par match,
  ticket `v2-realisme/44`) ; 6 matchs ne suffisent pas à conclure.
- Suite complète : 3 890 passés, 5 ignorés (NLG), 0 échec, 2 min 17 en parallèle. Scripts de mesure hors dépôt
  (scratchpad de la session) : `am02_matchs.py`, `am02_espagne.py`.
- Non vérifié à l'écran : rien d'affiché avant AM-07 (onglet SÉLECTIONS).

## Comments

- 02/12/2026, passage 1 : expert APPROVED_WITH_RESERVATIONS (A1 deux gardiens de l'Espagne, A2 docstring « 23 joueurs »,
  A3 facultative). A2 corrigée (docstring : 18 joueurs), revue rouverte.
- 02/12/2026, passage 2 : expert APPROVED_WITH_RESERVATIONS (A1 seule ; A3 et A4 facultatives : buts des sélections à
  remesurer, « 23/23 » dans `nations.py`) ; QC VALIDÉ ; clôture VALIDÉ avec réserve acceptée.
  - A1 acceptée par le propriétaire : « Oui, j'accepte A1 ». Ticket séparé `02b-un-seul-gardien-titulaire.md`, à
    traiter avant AM-07 (ajouté à ses dépendances) ; A4 y est reprise.
- Durée : travail effectif environ 1 h 45 pour 1 h 30 estimées (+ 17 %) ; temps machine à part : 12 matchs de 90 min
  (environ 3 min 30 en parallèle), une suite (2 min 17).
