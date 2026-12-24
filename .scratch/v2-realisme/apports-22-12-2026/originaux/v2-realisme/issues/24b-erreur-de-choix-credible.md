# 24b: Des erreurs de choix crédibles

**Chantier :** `v2-realisme`, sous-chantier « QI foot » (`spec.md`, section 13). **Priorité :** P0 (des choix perçus comme aléatoires, dont les passes en retrait abusives). **Catégorie :** décision.

**Origine :** constat du propriétaire (22/12/2026) : l'intelligence de jeu fait la différence entre beaucoup de joueurs et d'équipes, elle est à revoir dans sa globalité ; chantier jugé urgent.

**Constat vérifié :** dans `decision.choose_action`, l'erreur de perception est la même pour toutes les options et proportionnelle à la valeur de la **meilleure** (`perception_error` x `best.value`). Plus la situation est belle, plus une option banale peut paraître excellente. L'erreur des passes et du tir est retirée toutes les 0,5 s, sur environ 8 options : plus le joueur garde le ballon, plus il a de chances de faire un choix absurde.

**Mesures (22/12/2026, 7 extraits de 30 min) :** à 70 m et plus de son but, dans la moitié des décisions où la meilleure option vaut le plus : 41 passes reculant d'au moins 10 m, soit 45 % des passes ; ce n'est jamais la meilleure option (conduire l'est dans 31 cas sur 41) et plus de la moitié de la valeur est perdue dans 88 % des cas. **Hors conduite** (comparé aux seules passes et tirs) : le retrait est la meilleure option dans 34 % des cas, et plus de 30 % de valeur est perdue dans 56 %. Cible MDC ou DC dans 2 cas sur 41. Même tirage rejoué hors match sur ces décisions :

| Forme de l'erreur | Possessions finissant par un mauvais retrait | Bons choix |
|---|---|---|
| Actuelle | 12,5 % | 81 % |
| Gardée pendant la possession | 7,7 % | 87 % |
| Proportionnelle à la valeur de chaque option | 3,4 % | 90 % |
| Actuelle, divisée par deux | 1,5 % | 95 % |

Limites : petits échantillons, décisions voisines corrélées, pas d'intervalle de confiance.

**What to build:** Une erreur proportionnelle à la valeur de chaque option : un joueur moyen hésite entre deux bonnes solutions, sans confondre une occasion avec une passe anodine. Puis recaler l'ampleur (`_ERROR_POINTS`) pour garder les taux de bon choix validés au `v2-collectif/33` : Decisions 99, 95 % ; 55, 70 % ; 11, 45 %. Ne pas diviser l'erreur au point que Decisions ne serve plus.

**Hors de ce ticket :** interdire ou pénaliser la passe en retrait (souvent juste sous pression) ; tenir une idée dans la durée (24c) ; valeur des options (04k, 18g).

**Point de vigilance :** une option de valeur nulle ou négative aurait une erreur nulle ou mal définie ; prévoir un plancher, à proposer comme constante.

**Attributs :** Decisions (ampleur), Composure (sous pression) ; rayons inchangés.

**Blocked by:** 24a, 04k, 18g.

**Bloque :** 24c, 18e, 20b.

**Status:** à faire (constantes à proposer avant le code)

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 25 min |
| Développement | 40 min |
| Tests unitaires et comportementaux | 35 min |
| Intégration et vérifications | 30 min |
| **Total (travail effectif)** | **2 h 10** |

Confiance : faible. Hypothèses : le calage réutilise `scripts/measure_v2_meilleur_choix.py`.
Temps machine, non compté : calage, séries de 50 matchs, suite complète (environ 40 min).

## Acceptance criteria

Seuils proposés le 22/12/2026, **à valider par le propriétaire avant le code**.

- [ ] Constantes validées par le propriétaire avant le code
- [ ] Bonne situation haute : possessions finissant par un mauvais retrait (plus de 30 % de valeur perdue) divisées au moins par deux, mesurées juste avant ce ticket
- [ ] Taux de bon choix : 95 / 70 / 45 % à Decisions 99 / 55 / 11, à 3 points près
- [ ] Scène fixe : occasion nette et passe en retrait banale : à Decisions 55, le retrait est choisi moins souvent qu'avant ; il reste possible
- [ ] Scène fixe : porteur pressé sans solution devant : la passe en retrait reste choisie
- [ ] Écart de xG de Decisions 99 contre 11 rapporté avec le banc 24a, avant et après
- [ ] Passes en arrière sur tout le terrain rapportées avant et après
- [ ] Durée réelle relevée, comparée à l'estimation et expliquée si l'écart dépasse 30 % (rapport de clôture et `docs/agents/suivi-estimations.md`)
- [ ] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions
- [ ] Suite V2 verte ; V1 inchangée ; compte de la suite complète comparé à l'attendu de `CLAUDE.md`
