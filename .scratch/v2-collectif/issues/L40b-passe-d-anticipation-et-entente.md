# L40b: Passe d'anticipation, entente passeur-receveur et mésententes

**Découpé du lot `L40` le 08/12/2026** (demande du propriétaire du 08/12/2026 : « une passe en profondeur peut partir sans qu'il y ait forcément eu d'appel : mésentente passeur / receveur ; les fortes équipes sont coordonnées et se connaissent parfaitement »).

**What to build :**

1. **Passe d'anticipation** : le porteur joue dans l'espace derrière la ligne (au moins `THROUGH_SPACE_M`) vers un coéquipier près de la ligne, **avant** que son appel démarre, en pariant qu'il va partir.
2. **Lecture du receveur** : au départ du ballon, un tirage décide s'il lit l'intention. Lue : il part à la seconde où le ballon part. Non lue (**mésentente**) : il attendait dans les pieds, réagit avec son délai de réaction plus `MISREAD_TURN_S` ; le ballon file vers le défenseur ou le gardien.
3. **Entente du duo** : note d'entente = 0,6 × lecture du receveur (contexte « lire l'intention du passeur » : Anticipation 0,4, Off the Ball 0,4, Teamwork 0,2) + 0,4 × automatismes d'équipe (moyenne du même contexte sur les joueurs de champ) + `NEIGHBOUR_BONUS` pour les postes voisins (latéral et ailier du même côté, meneur et avant-centre, deux milieux axiaux) ; chance de lire 25 % à 11, 55 % à 55, 85 % à 99 (linéaire).
4. **Le passeur connaît ses partenaires** : la valeur de l'option lit la chance que la passe soit lue, perçue avec l'erreur de Decisions déjà en place.
5. **Mésententes tracées** (passe d'anticipation non lue, et appel servi dans les pieds par un passeur au timing en retard, `L40a`), affichées à l'écran.

**Constantes (proposées par Claude, validées par le propriétaire le 08/12/2026 ; chiffres réels non trouvés) :** `MISREAD_TURN_S` = 0,5 s ; `NEIGHBOUR_BONUS` = 8 points ; poids et courbe ci-dessus. Données de cohésion d'équipe : aucune dans la base (attributs FMInside seuls).

**Hors périmètre :** entente qui grandit pendant le match (un duo qui réussit plusieurs combinaisons se trouve mieux ensuite) : ticket à part, plus tard.

**Blocked by :** `L40a`.

**Status:** à faire

## Estimation

Analyse 30 min, développement 1 h 15, tests 30 min, intégration et vérifications 15 min : **2 h 30**. Confiance faible. Temps machine à part : série après de 100 matchs, suite complète.

## Acceptance criteria

- [ ] Test de scène : un receveur à forte entente lit la passe d'anticipation nettement plus souvent qu'un receveur à faible entente ; non lue, il réagit en retard
- [ ] En match (100 matchs, PC), tiers supérieur contre tiers inférieur des équipes par entente moyenne : au moins deux fois moins de mésententes par match ; réussite des passes en profondeur supérieure d'au moins 15 points
- [ ] Passes d'anticipation : moins de la moitié des passes en profondeur
- [ ] Mésententes tracées et affichées
- [ ] Déterminisme à graine fixée ; suite complète passée ; V1 inchangée

## Comments

