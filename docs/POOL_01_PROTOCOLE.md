# POOL-01 — Regroupement statistique des effets de staging

Créé le 17/12/2026 (DEC-096), lot `methode/POOL-01` (3 h), section « Outillage et méthode ». **Prérequis : `L142` (porte 1 verte, staging fusionné dans main sur GO du propriétaire). Non lancé.**

**Pourquoi :** `L51b` (buts, face-à-face), `L53b` (face-à-face − 8 %, buts − 6 %) et `L163` laissent des effets « non significatifs, à relire à la porte 1 ». À environ 5,7 buts par match (écart-type ≈ 1,5), un effet de − 0,34 but vaut environ 0,23 écart-type : le brief du 17/12/2026 estimait environ 150 à 200 matchs appariés pour une puissance de 80 % à α = 0,05, en supposant un écart-type de la différence de 1,5. **Correction (réserve A1 de l'expert, acceptée par le propriétaire le 17/12/2026 : « Accepter, trancher au lancement (Recommandé) ») :** sur les 20 paires du 17/12, l'écart-type de la différence staging − main par graine est d'environ 3,4 buts (deux révisions ne donnent pas des matchs corrélés à graine égale) ; 100 paires donnent une puissance d'environ 17 %, 200 paires environ 29 %, et il en faudrait environ 800 pour − 0,34 but à 80 %. Trois lectures séparées de 100 matchs concluraient chacune « non significatif ». On regroupe sur staging, où les branches sont déjà empilées.

## Question

Les effets cumulés de `L51b`, `L53b` et `L163` (face-à-face, buts) sont-ils réels sur staging ?

## Plan

- **100 paires appariées par graine**, graines 1 à 100 : staging contre main d'avant la fusion.
  - Staging : les graines 1 à 20 existent (`.scratch/v2-realisme/mesures/staging-staging-20.json`, 18 processus) ; 80 matchs de plus, graines 21 à 100.
  - Main : **la révision d'avant la fusion de staging** (`6b61a2b`), jouée dans un worktree de `C:\simulafoot-series\`, mêmes graines 1 à 100 ; les graines 1 à 20 existent (`staging-main-20.json`). Point signalé au propriétaire : la décision cite « main post-L43b graines 1-100 », mais la série post-`L43b` porte sur les graines 0 à 99 et sur une révision antérieure à la phase 0 ; elle ne s'apparie pas graine par graine avec staging. Une fois staging fusionné, « main » égale staging : la comparaison se fait donc contre `6b61a2b`.
- **Machine seule**, sans autre série en parallèle ; **même nombre de processus des deux côtés (10)**. Les graines 1 à 20 de staging ont tourné à 18 processus : volumes inchangés, durée non comparable (à rejouer à 10 processus si la durée est lue).
- **Tests** : un test apparié par graine et par métrique (buts, face-à-face, hors-jeu, tirs par équipe), différence moyenne, IC à 95 %, p ; contrôle des fausses découvertes de Benjamini-Hochberg à 5 % sur les quatre tests (`bench_series --comparer` avec `--criteres`, `L115a`).
- **Durée par match** relevée des deux côtés : elle tranche le point de l'expert (124 s main, 172 s staging à 18 processus).

## Choix à faire au lancement (réserve A1)

Avant de lancer, recalculer l'écart-type de la différence sur les paires disponibles, puis soumettre au propriétaire : (a) environ 800 paires (environ 2 h de machine à 18 processus, en tranches) ; (b) viser les face-à-face, s'ils sont moins bruités ; (c) garder 100 paires et publier l'effet avec son intervalle de confiance, sans verdict binaire. Rien n'est lancé avant sa réponse.

## Résultat

`.scratch/v2-realisme/mesures/pool-01.md` : tableau `métrique / main 100 / staging 100 / écart / IC 95 % / p / significatif (BH)`.

## Extension

Si aucun test n'est significatif et qu'un effet reste plausible (écart supérieur à 3 %) : extension à 200 paires (graines 101 à 200 de plus, des deux côtés, soit 100 matchs de chaque côté) **sur décision du propriétaire**, pas avant.

Machine : environ 160 matchs (80 de chaque côté) à 10 processus, environ 35 min.
