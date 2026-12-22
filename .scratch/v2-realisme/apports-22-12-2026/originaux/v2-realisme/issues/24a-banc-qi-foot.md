# 24a: Banc « QI foot » : ce que chaque attribut change en match

**Chantier :** `v2-realisme`, sous-chantier « QI foot » (`spec.md`, section 13). **Priorité :** P0 (sans cette mesure, aucune correction de l'intelligence de jeu ne peut être jugée). **Catégorie :** mesure.

**Origine :** constat du propriétaire (22/12/2026) : l'intelligence de jeu fait la différence entre beaucoup de joueurs et d'équipes, elle est à revoir dans sa globalité ; chantier jugé urgent.

**Constat mesuré (22/12/2026, moteur à `fc8b8e7`) :** deux équipes dont un seul attribut est forcé à 99 contre 11, 4 extraits de 12 min par attribut (2 affiches, dans les deux sens) :

| Attribut | Tirs, 99 / 11 | xG, 99 / 11 | Extraits où 99 a le meilleur xG |
|---|---|---|---|
| Decisions | 41 / 3 | 4,96 / 0,04 | 4 sur 4 |
| Off the Ball | 10 / 7 | 1,45 / 0,36 | 4 sur 4 |
| Composure | 18 / 9 | 1,09 / 0,96 | 3 sur 4 |
| Anticipation | 14 / 10 | 1,20 / 0,62 | 2 sur 4 |
| Positioning | 13 / 16 | 1,27 / 2,36 | 2 sur 4 |
| Vision | 8 / 16 | 0,60 / 1,41 | 2 sur 4 |
| Teamwork | 6 / 15 | 0,16 / 1,05 | 0 sur 4 |
| **Passing** | **3 / 30** | **0,26 / 3,35** | **0 sur 4** |

Decisions écrase tout ; **Passing a un effet inversé**. Ce sont les deux écarts les plus larges ; Off the Ball (4 sur 4) et Teamwork (0 sur 4, effet inversé possible) sont à confirmer sur plus de matchs. Cause probable de Passing, à confirmer ici : un bon passeur passe davantage alors que le moteur surévalue la conduite (04k). Limites : petits échantillons, décisions voisines corrélées, pas d'intervalle de confiance.

**What to build:** Un banc rejouable qui mesure, pour chaque attribut, l'effet sur le jeu d'une équipe :
1. écart extrême (99 contre 11) et écart réaliste (75 contre 50), mêmes affiches dans les deux sens, plusieurs processus ;
2. différence de xG, de tirs, de possession et de réussite des passes, avec intervalle de confiance ;
3. qualité des choix du porteur : part de bons choix (moins de 10 % de valeur perdue), d'erreurs grossières (plus de 50 %), valeur perdue par type de choix et par zone ;
4. deux profils groupés : « mental » et « technique ».

Il s'appuie sur `scripts/measure_v2.py --profil`. Lecture seule : aucun changement du jeu. Il est rejoué après 04k, 18g, 24b et 24c.

**Attributs :** tous ceux que le moteur lit ; aucun rôle modifié.

**Blocked by:** 01e, 19d (livrés) ; 10k (ajouté le 22/12/2026).

**Bloque :** 24b (et donc 24c). À faire avant 04k et 18g, pour mesurer leur effet.

**Status:** à faire (seuils à proposer avant le code)

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 25 min |
| Développement | 50 min |
| Tests unitaires et comportementaux | 25 min |
| Intégration et vérifications | 20 min |
| **Total (travail effectif)** | **2 h** |

Confiance : faible. Hypothèses : `--profil` et les séries en parallèle réutilisés.
Temps machine, non compté : séries de profils, durée à mesurer puis à annoncer ; suite complète (environ 40 min).

## Acceptance criteria

- [ ] Nombre de matchs et seuil de détection proposés et validés par le propriétaire avant les séries
- [ ] Tableau de tous les attributs lus par le moteur, effet et intervalle de confiance, écart extrême et réaliste
- [ ] Chaque effet inversé ou non détecté est nommé, avec sa cause ou un ticket
- [ ] Cause de l'inversion de Passing établie
- [ ] Mesure sans effet sur le jeu : même match à graine égale avec et sans le banc
- [ ] Résultat inscrit dans `docs/INDICATEURS_V2.md`
- [ ] Durée réelle relevée, comparée à l'estimation et expliquée si l'écart dépasse 30 % (rapport de clôture et `docs/agents/suivi-estimations.md`)
- [ ] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions
- [ ] Suite V2 verte ; V1 inchangée ; compte de la suite complète comparé à l'attendu de `CLAUDE.md`
