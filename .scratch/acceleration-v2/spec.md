# Chantier acceleration-v2 : des matchs V2 plus rapides à simuler, résultat identique

Ouvert le 30/11/2026 à la demande du propriétaire (« accélérer les tests matchs afin qu'ils soient moins longs »).

## Constat (30/11/2026, conteneur cloud à 4 cœurs)

- Un match V2 de 90 minutes prend environ 75 s à 140 s sur un cœur, selon la charge (75 s au ticket `v2-realisme/01d` ; 138 s mesurés le 30/11 pendant qu'une suite complète tournait). Une série de 50 matchs coûte 45 à 50 min de temps machine ; plusieurs tickets récents en enchaînent trois à six.
- Le parallélisme existe déjà (`scripts/bench_series.py --processus`, ticket `v2-realisme/01e`, accélération mesurée × 2,6). Le levier restant est la **vitesse d'un match sur un cœur**.
- Profil (cProfile, match de 15 min, graine d'audit) : aucun point chaud dominant. Temps propre par module : chargement des données 11 % (une fois par processus), `movement` 11 %, `geometry` (`Vec2`) 9 % (+ 3 % `math.hypot`), `freinage` 6 %, `bloc` 5 %, `defense` 5 %, `match` 5 %, `cerveau` 4 %, `min`/`max` 5 %, `attributes` 3 %, `dataclasses.replace` 2 %.

## Règle du chantier

Optimisations **à résultat identique bit à bit** : même empreinte sha256 (positions, vitesses, ballon, score, événements à chaque pas) pour une graine donnée, avant et après. Aucune constante, aucune règle de jeu, aucun tirage aléatoire déplacé. Une optimisation qui change une empreinte, même au dernier bit d'un flottant, est retirée.

## Tickets

- `01a` : briques de bas niveau (`Vec2`, courbes d'attributs, lecture des notes, pas de mouvement).
- `01b` : calculs des modules de jeu (freinage, possession, perception), après le 01a.
- `01b2` : `bloc.reference` et `defense.update` (mémoire par pas à prouver), après le 01b.
- `01c` : suite pytest (tests de matchs les plus lents), après le relevé des durées.
