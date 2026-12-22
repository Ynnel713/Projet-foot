# Apports du 22/12/2026 : tickets écrits dans une ancienne copie du projet

Le 22/12/2026, le propriétaire a fait diagnostiquer plusieurs défauts dans une copie arrêtée au 12/11/2026 (`fc8b8e7`). Les tickets portaient des numéros déjà pris ici et citaient un moteur dépassé. Les constats ont été remesurés sur `2b83ca6b` (défense et choix du porteur) ; **aucun original n'est perdu** : dossier `originaux/`. Il ne faut pas recopier `originaux/` par-dessus la spec, le plan ou les tickets actuels.

## Où va chaque ticket

| Original | Constat sur le moteur récent | Destination |
|---|---|---|
| 10k, ligne derrière le ballon | toujours vrai, réduit : 61 % des instants (89 % avant) | **`L191`** |
| 10l, attaquants entre 25 et 40 m | presque inchangé : 55 % libres (61 % avant) | **`L192`** |
| 10m, marqueur en retard | toujours vrai, réduit : 30 % (47 % avant) | **`L192`** |
| 04k, défenseurs et gardien qui portent trop | possessions de plus de 6 s dans son tiers : 0 % (avant : gardien 20 %, DC 9 %) ; durée d'un DC 1,8 s (3,2 s avant). Le risque pris en conduisant n'a pas été remesuré | **`L148`**, note ci-dessous |
| 24b, erreurs de choix (dont passes en retrait) | toujours vrai, voir ci-dessous | **`L148`** (cause 3) et dette D-52 |
| 24a, banc des attributs | `ATT-01` existe et l'effet inversé de Passing n'y apparaît pas | aucun lot ; idées à relire |
| 24c, intention tenue par le porteur | non remesuré | à examiner au lancement du `L157` et du `L148` |
| 18g et 18e | déjà livrés | rien |
| Jeu long (diagnostic) | non remesuré ; `L43b` livré depuis | à relire au lancement du `L40c` et du `L57` |
| 25, inscription en roadmap | propre à l'ancienne copie | sans objet |

## Note pour le `L148` : passes en retrait et erreur de choix

6 extraits de 20 min, ballon à 70 m ou plus de son but, moitié des décisions où la meilleure option vaut le plus :
- 61 passes reculant d'au moins 10 m, 39 % des passes ; c'est la meilleure option réelle dans 11 % des cas ; valeur perdue médiane 44 %.
- Comparé aux seules passes et tirs : meilleure option dans 25 % des cas, plus de 30 % de valeur perdue dans 46 %.
- **Piste de cause :** `decision.choose_action` tire la même ampleur d'erreur pour toutes les options, proportionnelle à la valeur de la **meilleure** (`sigma`). Une option banale peut donc paraître excellente quand la situation est belle.
- Même tirage rejoué hors match sur ces décisions (approximation : valeurs réelles, sans perception ni goût du risque) :

| Forme de l'erreur | Possessions finissant par un mauvais retrait | Bons choix |
|---|---|---|
| Actuelle | 15,8 % | 62 % |
| Gardée pendant la possession | 12,6 % | 66 % |
| Proportionnelle à la valeur de chaque option | 6,7 % | 75 % |
| Actuelle, divisée par deux | 4,4 % | 83 % |

Changer la forme obligerait à recaler `_ERROR_POINTS`. Idée validée par le propriétaire pour le 04k : compter ce que le porteur, et le receveur, devront faire ensuite, avec le risque là où ils se trouvent ; jamais de règle par poste.

## Ordre demandé par le propriétaire le 22/12/2026

10k, puis « QI foot » (jugé urgent : 24a, 04k, 18g, 24b, 24c), puis 10l et 10m. Traduction ici : **`L191` → `L148` → `L192`**. Le `L148` est en phase 4 : l'avancer demande une dérogation écrite (règle 3 du `L136`). Sans elle : `L191` puis `L192` en phase 2, `L148` à sa place. **Décision du propriétaire à recueillir.** Recueillie le 22/12/2026 : dérogation accordée, ordre `L191` → `L148` → `L192` en tête de la phase 2 (DEC-233).

## Limites

Petits échantillons, pas d'intervalle de confiance, mesures faites sur un autre poste que le PC : elles orientent, elles ne concluent pas. Scripts et sortie complète : `mesures-moteur-recent/`.
