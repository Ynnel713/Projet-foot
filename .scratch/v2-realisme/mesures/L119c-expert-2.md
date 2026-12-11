Ticket : v2-realisme/L119c
Empreinte : 041e217501e1aec9cab027f9b20886062e4fd030eeb36021a99d697a2ea2111e
Verdict : APPROVED
Résumé : Les trois réserves du passage 1 (A1, A2, A3) sont corrigées dans le texte du ticket, chiffres exacts, et le code n'a pas changé ; le diagnostic est validé sans réserve.

## Identification
- Second passage, clôture allégée (mesure seule).
- Code inchangé : l'empreinte est identique, pour `scripts/sonde_figes.py` et `tests/test_sonde_figes.py` (base ee414ba). Le patch du passage 2 (`C:\Users\olivi\AppData\Local\Temp\claude\s\918383094427\scratchpad\L119c-ticket-passage2.patch`) ne contient qu'un seul fichier, le ticket `C:\simulafoot\.scratch\v2-realisme\issues\L119c-diagnostic-des-joueurs-figes.md`.
- Relus : les points 3 et 4 du Résultat, la section « Deux décisions distinctes » et le commentaire « Passage 1 ».
- Historique : mon rapport du passage 1, `C:\simulafoot\.scratch\v2-realisme\mesures\L119c-expert-1.md`.

## Analyse du réalisme
Aucune conclusion nouvelle sur le moteur : le passage 1 reste valable. Le moteur est inchangé, le critère d'arrêt est atteint (100 % des épisodes classés) et environ 80 % des « figés » sont un artefact de la définition, présent dans les deux moteurs. Il reste de 8,40 à 14,93 vrais figés par match, soit environ 0,7 par joueur et par match. Le texte attribue désormais correctement leur cause à la loi de retour du `L119`.

## Vérifications
J'ai comparé chaque correction aux journaux du passage 1 (`L119c-comparaison.log`).
- **A1 :** le point 4 donne maintenant le groupe « se replacer, part < 1 » : 0,076 contre 0,127, sur 117 789 contre 591 196 relevés. Ces chiffres correspondent aux lignes 80 et 163 du journal. Le texte explique l'effet de composition et ne retient que l'agrégat (0,141 contre 0,144). Il précise aussi que la loi ralentit ceux qui reviennent de près sans changer le coulissement de l'équipe. C'est la lecture juste.
- **A2 :** le point 3 cite 1,1 m/s à 1,19 m de la cible, contre 8,37 m/s à 0,01 m avant le `L119`. Cela correspond aux lignes 69 et 153 du journal. La part due à la loi passe à « + 4 à + 6 » vrais figés par match, et l'option B reprend cette fourchette. Les bornes sont cohérentes : 1,62 + 2,40 = 4,02 sans la catégorie « cible distincte », et + 1,94 au plus avec elle.
- **A3 :** les options sont séparées en deux décisions : (1) définition de la métrique, (2) décision sur le rouge (B ou C). Le texte dit explicitement que le rouge demeure avec la nouvelle métrique (+ 78 %). Il précise aussi que la porte A ne change ses métriques figées que sur décision explicite du propriétaire.
- Aucun chiffre n'a été modifié, en dehors de ceux que les réserves demandaient d'ajouter.

## Anomalies
Aucune.

## Recommandation finale
Validation sans condition.

À surveiller à la porte A :
- **Cause non établie :** pourquoi les sauts de place tombent plus souvent sur un joueur arrêté (1,2 % contre 0,8 %).
- **Concentration sur les DC :** les vrais figés se concentrent sur les défenseurs centraux.
- **Décisions en attente du propriétaire :** la définition de la métrique d'une part, l'option B ou C pour le rouge d'autre part. Elles conditionnent le démarrage du `L105`.
