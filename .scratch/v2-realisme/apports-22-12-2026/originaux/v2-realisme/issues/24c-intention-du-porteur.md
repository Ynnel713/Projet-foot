# 24c: Une intention tenue par le porteur

**Chantier :** `v2-realisme`, sous-chantier « QI foot » (`spec.md`, section 13). **Priorité :** P0 (sans intention, les choix successifs d'un joueur n'ont pas de fil conducteur). **Catégorie :** décision.

**Origine :** constat du propriétaire (22/12/2026) : l'intelligence de jeu fait la différence entre beaucoup de joueurs et d'équipes, elle est à revoir dans sa globalité ; chantier jugé urgent.

**Constat vérifié :** toutes les 0,5 s, le porteur réévalue tout sans mémoire de son idée. Seules son erreur sur les directions de conduite (`ball.felt`) et la suite prévue par son passeur (`ball.plan`, `v2-collectif/14`) sont gardées. Rejouée hors match, une erreur gardée pendant la possession ramène les possessions finissant par un mauvais retrait de 12,5 à 7,7 % (22/12/2026, voir 24b ; combinaison avec le 24b non mesurée).

**What to build:**
1. À sa première décision, le porteur se fait une idée de chaque option, et la garde pendant sa possession.
2. Il la révise quand la situation change vraiment : ligne de passe ouverte ou fermée, pression nouvelle, appel d'un coéquipier, tir devenu possible.
3. Son intention (conserver, progresser, déséquilibrer, finir) est écrite dans le journal des décisions avec la cause de chaque révision, pour expliquer un choix à l'écran.

Decisions règle la qualité de la révision ; Anticipation garde son rôle (lire l'espace). L'intention décrit et stabilise le choix : elle n'ajoute aucun bonus de valeur sans constante validée.

**Hors de ce ticket :** intention collective, surnombres (`v2-collectif/17`) ; consignes du coach (13a à 13i) ; personnalités (`v2-collectif/19`).

**Attributs :** Decisions ; Teamwork pour le plan reçu (inchangé). Conforme à `docs/CARTE_ATTRIBUTS_V2.md`, sans double comptage.

**Blocked by:** 24b.

**Bloque :** `v2-collectif/19`, `v2-collectif/20`.

**Status:** à faire (constantes à proposer avant le code)

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 35 min |
| Développement | 65 min |
| Tests unitaires et comportementaux | 40 min |
| Intégration et vérifications | 30 min |
| **Total (travail effectif)** | **2 h 50** |

Confiance : faible. Hypothèses : `ball.felt` étendu à toutes les options. Au-delà de 2 h : découpage à examiner avant le code (mémoire et révision ; journal et écran).
Temps machine, non compté : séries de 50 matchs, suite complète (environ 40 min).

## Acceptance criteria

Seuils proposés le 22/12/2026, **à valider par le propriétaire avant le code**.

- [ ] Constantes et liste des événements de révision validées par le propriétaire avant le code
- [ ] Situation inchangée : le porteur change de meilleur choix perçu dans au plus 10 % des décisions successives (valeur de départ à mesurer)
- [ ] Scène fixe : la ligne de passe prévue se ferme : il change d'idée à la décision suivante, plus souvent à Decisions 99 qu'à 11
- [ ] Mauvais retraits : pas de hausse par rapport au 24b
- [ ] Taux de bon choix du 24b tenu, à 3 points près
- [ ] Intention et cause de révision lisibles dans le journal des décisions
- [ ] Durée réelle relevée, comparée à l'estimation et expliquée si l'écart dépasse 30 % (rapport de clôture et `docs/agents/suivi-estimations.md`)
- [ ] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions
- [ ] Suite V2 verte ; V1 inchangée ; compte de la suite complète comparé à l'attendu de `CLAUDE.md`
