# 01c: Raccourcir la suite pytest (tests de matchs les plus lents)

**Chantier :** `acceleration-v2` (`spec.md`). **Catégorie :** mesure (outillage, performance).

**Constat :** suite complète de 10 à 19 min en session cloud (registre des estimations). Relevé `--durations` du 30/11/2026, avant le `01a` (`mesures/01c-durees-avant.txt`, 972 s au total) : deux tests de match simulé font 20 % de la suite (`test_v2engine_scan` 106 s, `test_v2engine_issues_tir` 87 s) ; les 20 plus lents font 572 s (59 %), presque tous des matchs V2 simulés ou des rendus V1.

**What to build :** à partir du relevé refait après le `01a` et le `01b`, réduire la durée des tests les plus lents (matchs simulés partagés entre tests par une fixture de module, durées de match réduites quand le test le permet), sans supprimer ni désélectionner aucun test et sans affaiblir ce qu'il vérifie.

**Blocked by:** 01a.

**Status:** à faire

## Estimation

À poser au lancement.

## Acceptance criteria

- [ ] Même compte de tests passés, 0 échec, 0 ignoré
- [ ] Durée de la suite complète réduite d'au moins 25 % (même conteneur, mesure avant / après)
- [ ] Chaque test modifié vérifie toujours la même propriété (revue test par test dans le rapport)
