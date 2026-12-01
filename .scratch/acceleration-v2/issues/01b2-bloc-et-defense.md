# 01b2: Accélérer `bloc.reference` et `defense.update`, résultat identique

**Chantier :** `acceleration-v2` (`spec.md`). **Catégorie :** mesure (outillage, performance).

**Constat vérifié (30/11/2026, profil après le `01b`, 15 min de jeu, cProfile) :** `bloc.reference` 3,9 s cumulées sur 54 s (255 000 appels : `bloc.target` 137 000, `defense.update` 80 000, `defense._compensate` 36 000), soit la même place calculée 2 à 3 fois par joueur et par pas ; `defense.update` 8,6 s cumulées, dont `_leaves_uncovered` 3,2 s (187 000 appels).

**What to build :** éviter les calculs répétés de `bloc.reference` dans un même pas (mémoire par pas), et alléger `_leaves_uncovered` sans déplacer aucun tirage (`cover_draws`). Préalable : inventaire de tout ce que lit `reference` (champs du joueur, état du bloc) et de tout ce qui l'écrit en place (`match.py` modifie `position` des joueurs : collisions, gardien, tireur ; le bloc écrit `depth_cover`, `build_up`, historiques de ligne), pour prouver que la mémoire n'est jamais relue après un changement.

**Blocked by:** 01b.

**Status:** livré (30/11/2026), validé expert + QC (clos sur diagnostic, aucun code moteur)

## Estimation

Posée après l'inventaire, comme prévu : le diagnostic a conclu avant le code (voir Comments). Travail effectif réel du diagnostic : environ 20 minutes. Analyse : 15 minutes ; mesure : 5 minutes.

## Acceptance criteria

- [~] Empreintes identiques avant / après (`k = 0, 1, 2, 3`), rapport `measure_v2` identique (avec et sans `--profil`) : sans objet, aucun code moteur modifié
- [x] Inventaire des lectures et écritures joint au ticket (Comments) ; mémoire non codée (gain insuffisant)
- [~] Temps moyen d'un match de 90 min réduit d'au moins 5 % par rapport à l'état après le `01b` : non visé, gain estimé de 3 à 4 % au mieux (20 % d'appels répétés) ; décision du propriétaire : « Clore 01b2, lancer 01c »
- [x] Aucune constante, règle ni tirage modifié ; suite complète : non relancée, aucun fichier de code ni de test modifié depuis le `01b` (3 694 passés)

## Comments

**30/11/2026, lancement.** Demande du propriétaire : « lance le 01b2 ». Inventaire préalable fait avant toute estimation, comme prévu au ticket.

**30/11/2026, inventaire et diagnostic.**
- **Lectures de `Bloc.reference`** :
  - champs du joueur : `team`, `poste`, `name`, `home_target`, `role`, et la note de Teamwork par `line_lag_s` ;
  - jamais `position` ni `velocity` : les écritures en place de `match.py` (collisions, gardien, tireur) ne le concernent pas ;
  - état du bloc : `shapes`, `shapes_ball`, `shapes_low`, `lines`, `lines_ball`, leurs historiques, `gap_knots`, `build_up`, `depth_cover` ;
  - arguments : ballon, situation, instant.
- **Écritures de cet état** : seulement `Bloc.update` et `_update_build_up`, qu'elle appelle, une fois par pas ; plus la construction (`from_players`). Aucune écriture hors de `bloc.py`, ni dans `v2engine/`, `api/`, `scripts/`, ni dans les tests (`measure_v2` appelle la vraie `update`). Une mémoire vidée à chaque `update` serait donc exacte.
- **Taux de répétition** (`mesures/01b2-repetitions-reference.py`, 10 min de jeu, graine d'audit) : 31 532 répétitions sur 156 343 appels, soit **20 %**. La défense calcule la place depuis la position du porteur, le cerveau depuis celle du ballon : les clés diffèrent presque toujours.
- **Gain attendu** : environ 0,8 s sur 54 s de profil, soit environ 1,5 %. Allègement possible de `_leaves_uncovered` sans déplacer ses tirages : environ 1 à 2 %. Total estimé : 3 à 4 % au mieux, sous le critère de 5 %.

**30/11/2026, décision du propriétaire** : « Clore 01b2, lancer 01c ». Ticket clos sur diagnostic. Si un gain de 3 à 4 % devient utile plus tard, la mémoire de `reference` est exacte à condition d'être vidée dans `Bloc.update` et protégée par un test de garde qui interdit toute autre écriture de l'état lu.

**30/11/2026, clôture.** Expert : APPROVED (facultatifs : statut « clos sur diagnostic » explicité, fait ; durée réelle, ci-dessous). QC : VALIDÉ (réserves mineures : clé de mesure sur `id(attributes)`, taux mesuré sur 10 min appliqué à un profil de 15 min ; conclusion inchangée). Décision de clôture : VALIDÉ.
**Durée réelle.** Environ 20 min (analyse 15, mesure 5), sans estimation de développement posée puisque le diagnostic a conclu avant le code. Durée à l'horloge de la session hors attentes machine, non chronométrée.
**Registre des estimations.** Pas de ligne dans `docs/agents/suivi-estimations.md` : aucune estimation n'a été posée (diagnostic avant code), et le registre exige des durées chiffrées (`scripts/analyse_estimations`). Une première ligne avec « — » avait cassé `tests/test_analyse_estimations.py::test_registre_reel_lu_sans_rejet_et_sortie_deterministe` dans le commit de clôture ; elle a été retirée dans le commit suivant.
