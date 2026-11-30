# 01c: Raccourcir la suite pytest (exécution sur plusieurs processus)

**Chantier :** `acceleration-v2` (`spec.md`). **Catégorie :** mesure (outillage, performance).

**Constat :** suite complète de 10 à 19 min en session cloud (registre des estimations). Relevé `--durations` du 30/11/2026, avant le `01a` (`mesures/01c-durees-avant.txt`, 972 s au total) : deux tests de match simulé font 20 % de la suite (`test_v2engine_scan` 106 s, `test_v2engine_issues_tir` 87 s) ; les 20 plus lents font 572 s (59 %), presque tous des matchs V2 simulés ou des rendus V1. Le plus lent joue 8 matchs de 10 min (4 graines, avec et sans scans) : une mesure statistique qu'on ne raccourcit pas sans l'affaiblir. Les 35 fichiers qui simulent des matchs sèment chacun leur graine et leurs `monkeypatch` : peu de matchs à partager.

**Essai du 30/11/2026 (sans modifier le dépôt) :** `PYTHONHASHSEED=0 uv run --with pytest-xdist pytest tests -q -p no:cacheprovider -n 4` : 3 693 passés en 4 min 02 (contre 13 min 03 en série au même état), un échec, `test_registre_reel_lu_sans_rejet_et_sortie_deterministe`. Il échouait aussi en série : une ligne du registre ajoutée à la clôture du `01b2` le cassait. Cette ligne a été retirée (commit `0966bd0`).

**What to build (périmètre revu, décision du propriétaire « pytest-xdist ») :** ajouter `pytest-xdist` aux dépendances de développement (`pyproject.toml`, `uv.lock`) et vérifier que la suite parallèle est équivalente à la suite série : même liste de tests passés, isolement, déterminisme. La commande série reste valable. La commande de référence de `CLAUDE.md` est mise à jour par une clôture `projet/…` séparée, car le verrou refuse `CLAUDE.md` dans un commit de ticket. Le partage de matchs entre tests, prévu d'abord, est écarté : gain de 15 à 25 % au plus, avec un risque d'affaiblir les tests.

**Blocked by:** 01a.

**Status:** livré (30/11/2026), validé expert + QC

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 10 min |
| Développement | 15 min |
| Tests unitaires et comportementaux | 20 min |
| Intégration et vérifications | 30 min |
| **Total (travail effectif)** | **1 h 15** |

Confiance : élevée. Hypothèses : la suite est déjà isolée par test (conftest ressème les flux, aucun fichier partagé écrit) ; l'essai l'a montré.
Temps machine, non compté : deux suites parallèles (environ 4 min chacune), une suite série (environ 13 min).

## Acceptance criteria

- [x] `pytest-xdist` en dépendance de développement, `uv.lock` à jour, installé par `uv sync` sans autre changement de version : `uv add --dev "pytest-xdist>=3.6"` ajoute `pytest-xdist` 3.8.0 et `execnet` 2.1.2, aucune autre version du verrou ne change
- [x] Suite parallèle (`-n 4`) : même liste de tests passés qu'en série (identifiants comparés), 0 échec, 0 ignoré, mêmes 14 désélectionnés : rapports JUnit comparés (`mesures/01c-compare-junit.py`) ; série 3 694 passés, 14 désélectionnés ; parallèle 3 694 passés, mêmes identifiants. Le résumé parallèle n'affiche pas les désélectionnés, mais le filtre `addopts` est le même et la liste des tests exécutés est identique
- [x] Deux exécutions parallèles donnent le même résultat (même liste de tests passés) : 3 694 identifiants identiques, tous passés
- [x] Durée de la suite parallèle réduite d'au moins 50 % par rapport à la série (même conteneur, même état du code) : série 766 s (12 min 46 s), parallèle 238 s puis 250 s (3 min 58 s, 4 min 10 s), soit − 67 % à − 69 %
- [x] La commande série (`PYTHONHASHSEED=0 uv run pytest tests -q -p no:cacheprovider`) reste valable : exécutée, 3 694 passés
- [x] Aucun test supprimé, désélectionné ou modifié : seuls `pyproject.toml` et `uv.lock` changent
- [x] Durée réelle relevée et comparée à l'estimation : 30 min pour 1 h 15 estimées (− 60 %, voir Comments)

## Comments

**30/11/2026, lancement et révision du périmètre.** Demande du propriétaire : « lance le 01c » (après le `01b2`). Analyse : partage de matchs peu rentable ; essai pytest-xdist concluant. Question posée au propriétaire, réponse : « pytest-xdist (Recommandé) ». Estimation annoncée : 1 h 15, confiance élevée.

**30/11/2026, clôture.** Expert : APPROVED. Points facultatifs : A1, `conftest.py` ne ressème pas `random` global, donc un test qui tirerait sans semer pourrait devenir intermittent sous `-n` (aucun cas observé ; parade : `--dist loadfile` ou une graine dans le test) ; A2, durée réelle (relevée ci-dessous) ; A3, compte et commande de `CLAUDE.md`, à faire par une clôture `projet/…`. QC : VALIDÉ. Décision de clôture : VALIDÉ.
**Durée réelle.** Environ 30 min de travail effectif (analyse 10, développement 5, tests 5, intégration 10) pour 1 h 15 estimées, soit − 60 %. Cause : l'essai préalable sans modifier le dépôt avait déjà établi l'essentiel ; le développement se limite à une dépendance. Durée à l'horloge de la session hors attentes machine, non chronométrée. Temps machine hors total : une suite parallèle d'essai (4 min 02), deux suites parallèles (3 min 58, 4 min 10), une suite série (12 min 46). Aucun test ajouté (suite : 3 694 passés).
