# AM-02 — V2 : jouer une sélection — 1 h 30 (faible)

**Status:** à faire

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
