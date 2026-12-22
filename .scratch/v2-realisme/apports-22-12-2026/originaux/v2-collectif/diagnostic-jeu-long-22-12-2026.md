# Diagnostic : absence de jeu long en V2 (22/12/2026)

Demandé par le propriétaire. Moteur à `fc8b8e7`, aucun code du moteur modifié. Report dans les tickets validé par le propriétaire (« Reporte dans les tickets ») ; portée de Vision aérienne, dégagement à 45 m sans seuil de pression et passage de 15a, 15b et 15e en P1 validés par le propriétaire (« Oui, je valide tout », 22/12/2026).

## Conclusion

Le coût d'une perte est déjà dans la valeur d'une option (`decision.option_value`, `danger.loss_cost`). Le jeu long manque parce que le porteur ne voit presque jamais la passe longue, et parce qu'elle est évaluée comme une passe au sol dont l'échec est toujours une perte. Ni bonus au jeu long, ni coût de perte gonflé.

## Mesure

7 extraits de match de 25 min (affiches 7 à 13, graines 20260930 à 20260936), 1 139 décisions du porteur dans son propre tiers. Passe longue : plus de 32 m, vers l'avant. Dans l'échantillon : aucune passe longue jouée dans ce tiers, conduite 65 % des décisions. Référence : 1,1 % des passes sur 500 matchs (`v2-realisme/mesures/18f-500.txt`).

| Verrous levés (cumulés) | Passe longue = meilleure option, tiers défensif | Pressé (gêne au moins 0,7) | DC |
|---|---|---|---|
| Aucun | 0 % | 0 % | 0 % |
| Portée de Vision | 0,7 % | 1,2 % | 1,7 % |
| + passe aérienne (sans adversaires du couloir, perte au point de chute) | 3,6 % | 5,5 % | 5,7 % |
| + 20 % des échecs récupérés | 7,7 % | 11,0 % | 10,6 % |
| + 40 % des échecs récupérés | 24,7 % | 31,4 % | 34,6 % |
| Coût de perte x 3 seul, aucun autre verrou levé | 0 % | 0 % | 0 % |

**Verrous** : une option longue existe dans 79 % des décisions, à portée de Vision dans 1 % (portée 30 m à Vision 55, 32 m atteints vers 75) ; chaque adversaire du couloir ajoute 12 de difficulté, même sous un ballon long ; une passe ratée vaut une perte certaine (ni duel aérien, ni second ballon) ; le dégagement sans destinataire n'est pas une option ; la taille, Jumping Reach et Heading du receveur ne sont pas lus.

**DC peu techniques** : sous 55 en Passing, 96 % de conduites (177 décisions, peu de joueurs).

## Limites

- Meilleure option **réelle**, pas fréquence en match : ni erreur de perception, ni tirage de la passe clé (`_KEY_PASS_SPOT`), ni valeur de la suite, ni plan de passe.
- Les taux de 20 et 40 % sont des hypothèses, à remplacer par la mesure de `v2-realisme/15e`.
- 7 extraits seulement, décisions voisines corrélées, pas d'intervalle de confiance : ordres de grandeur.
- Le coût d'une perte dépend du lieu, pas du nombre de défenseurs encore en place : limite connue, non traitée ici.

## Chiffres réels

- Premier League 2024-25 : 10,5 % de passes longues, de 6,0 % (City) à 16,3 % (Everton) ([Opta Analyst](https://theanalyst.com/articles/premier-league-long-balls-pressing-errors-stats)).
- Brentford allonge face aux pressings hauts (constat sans chiffre). Conservation du ballon estimée par un modèle : environ 45 % avec un joueur dominant de la tête, 25 % avec un attaquant du 75e centile ([StatsBomb](https://blogarchive.statsbomb.com/articles/soccer/death-of-a-target-man-exploring-the-efficiency-of-route-one-football/)).
- Part de jeu long selon le pressing subi, effet d'un grand attaquant sur une ligue entière, taux de seconds ballons : **non trouvés**.

## Ordre proposé

1. `v2-hauteur-ballon/03`, puis `v2-collectif/32b` (après 32a) : passe aérienne et portée de Vision.
2. `v2-realisme/15a`, `15b`, `15e` : duel aérien et seconds ballons.
3. `v2-collectif/15` : choix court ou long, dégagement.

La part des conduites reste suivie par `v2-realisme/18g` et `v2-collectif/22a`.

## Reproduire

`mesures/jeu-long-sonde.py <affiche> <minutes> <sortie.json>`, lancée depuis la racine du dépôt avec le python du `.venv` (affiches 7 à 13, 25 min, fichiers `p<affiche>.json`), puis `mesures/jeu-long-analyse.py <dossier>` ; résultats : `mesures/jeu-long-resultats.txt`.
