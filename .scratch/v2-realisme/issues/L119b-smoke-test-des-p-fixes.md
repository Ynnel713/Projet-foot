# L119b: Smoke test des P-fixes (thème A, avant le `L105`)

**Origine :** roadmap « portes » (décision du propriétaire du 10/12/2026, point 5) : vérifier d'un coup, avant le `L105`, que les correctifs P (`L116` P3, `L117` P1, `L119` P4, `L120` P2 s'il est déclenché, `L118b` S1 s'il est créé) n'ont rien cassé ensemble. **Ce n'est pas une porte complète** : pas de rejeu, pas de thème, pas de tableau de bord ; 8 à 10 métriques, une seule série.

**What to build :** une mesure, moteur inchangé. 100 matchs, graines 0 à 99, PC, sonde `L112b` et banc, comparés à la **base d'avant les P-fixes** (état après le `L116`, sonde `.scratch/v2-realisme/mesures/L116-apres-sonde-analyse.log` et banc `L116-apres-100.json` ; si le `L116` est fusionné entre-temps, même état) ; critères déclarés au comparateur (`--criteres`) avant la série :

| Métrique | Base (après `L116`, PC) | Rouge si |
|---|---|---|
| Sauts de place (cible de plus de 1 m en un pas, même rôle), toutes causes | environ 25,8 par minute (défense) | hausse significative |
| dont tirage de l'erreur de Positioning | 0,50 par minute | au-delà de 1 par minute (acquis du `L116`) |
| Arrêts (défense replacement ; possession tenir sa place) | 8,57 ; 10,86 par minute | hausse significative |
| Allers-retours en 2 s (défense replacement) | 2,50 par minute | hausse significative |
| Changements de rôle | 15 554 par match | hausse de plus de 5 % |
| Joueurs figés | à lire sur la série de base (après `L116`), pas sur la série « après » (41 par match au `L98`) | hausse significative |
| Coulissement sur 5 s | à lire sur la série de base (après `L116`) (0,25 au `L112`) | baisse significative |
| Compacité autour du ballon | 11,95 m | significatif et hors de ± 5 % |
| Course rapide (au-dessus de 19,8 km/h) de l'ailier gauche et du meneur (AG, MOC) | banc `L116-apres-100` | significatif et hors de ± 5 % (réserve A2 du `L114`) |

**Règle de décision (réserve A1 de l'expert, roadmap « portes ») :** neuf métriques testées ensemble donnent environ 15 % de faux rouges à 95 % chacune. Une métrique n'est rouge que si son écart est **significatif après correction de Holm dans la famille des 9** (même comparateur, `--criteres` avec les 9 métriques) **et**, pour celles dont la ligne dit « hausse » ou « baisse significative », supérieur à 5 % de la base dans le mauvais sens. **Exécution** (réserve A1 bis de l'expert : le comparateur teste les critères déclarés seuls à 95 %, sans Holm, et la sonde n'a pas de mode avant/après) : pour les 3 métriques du banc, p se déduit de l'intervalle affiché par `--comparer`, z = écart / (demi-largeur / 1,96), comme `bench_series.p_value` ; pour les 6 métriques de la sonde, test apparié par match (graines 0 à 99, même approximation normale) sur les deux relevés JSON de la sonde, par un petit script d'analyse hors moteur (environ 20 min de plus, à compter si l'outillage du `L121` ne le fournit pas encore) ; Holm s'applique ensuite à la main sur les 9 valeurs de p. Le rapport montre les 9 valeurs de p, leur rang de Holm et la bande de 5 %. Pas de rejeu (ce n'est pas une porte) ; une métrique significative sans correction mais pas après est rapportée comme alerte, sans arrêt.

**Règle d'arrêt :** une métrique rouge : **arrêt**, le `L105` ne démarre pas ; retour au propriétaire avec le ticket P qui en est la cause probable. Vert : le `L105` démarre.

**Blocked by :** `L119` (et `L120` s'il est déclenché ; `L118b` passe après la porte A, décision du propriétaire du 10/12/2026). **Bloque :** `L105`.

**Status:** à faire

## Estimation

**30 min de travail** (critères déclarés et base lus 10 min, lecture des deux sorties 15, rapport 5 ; + 20 min si le script d'appariement de la sonde n'existe pas encore, soit 1 h 30 ; la série elle-même est du temps machine, environ 40 min pour sonde et banc) + **1 clôture allégée 40 min** (ticket de mesure seule, décision du propriétaire du 10/12/2026) = **1 h 10** (1 h 30 avec le script d'appariement). Règle : travail + **80 min par clôture** (intégration × 1,5 du registre, environ 30 min, plus la clôture expert + QC, environ 50 min). Alternative proposée au propriétaire : clore ce smoke test avec la clôture de l'étape correction du `L119` (même série « après »), possible seulement si le `L120` n'est pas déclenché : 30 min, sans clôture propre. Confiance : élevée.

## Acceptance criteria

- **Classification** : local (mesure seule, aucun code moteur).
- **Critère d'arrêt** : une métrique du tableau rouge : arrêt de la chaîne avant le `L105`.
- [ ] Critères déclarés au comparateur avant la série ; base citée avec sa machine
- [ ] 100 matchs, graines 0 à 99, PC ; tableau rempli (valeur, écart, intervalle, vert ou rouge)
- [ ] Verdict au propriétaire ; `v2engine/` hors diff

## Comments
