# Attributs visibles à l'œil (ATT-01)

Créé le 17/12/2026 (DEC-094), lot `methode/ATT-01` (3 h), section « Outillage et méthode ». **Statut : protocole ; audit à exécuter par le lot, aucun attribut mesuré à ce jour.**

**Pourquoi :** « branché » veut dire qu'un attribut change un nombre (onglet « Fait » du tableau, section 3 ; `docs/CARTE_ATTRIBUTS_V2.md`) ; « visible » veut dire qu'il change ce qu'on voit sur un match. La cible du propriétaire est le réalisme perçu.

**Effectif à auditer :** les attributs branchés de la section 3 de l'onglet « Fait ». Écart signalé au propriétaire : la décision parle de 44 attributs branchés sur 52 ; l'onglet « Fait » en compte 34 sur 52 au 17/12/2026 (physique 7, mental 10, technique 9, gardien 7, autres 1). Le lot part de la liste de l'onglet et de la carte des attributs.

## Protocole

- Pour chaque attribut branché : même joueur, même poste, même équipe, tout le reste inchangé ; l'attribut à **20**, puis à **80** (la décision dit « test ± 20 pts » et « à 20 et à 80 » : le lot applique 20 et 80).
- **5 matchs, graines 301 à 305**, pour chaque valeur (appariés par graine), PC, machine seule.
- Mesure : la métrique du comportement branché (exemples : Pace → vitesse de pointe atteinte ; Passing → écart à la cible de passe ; Positioning → écart à la place de bloc). La métrique de chaque attribut est tirée de la carte des attributs avant la série.
- Candidat `visible` si l'écart relatif dépasse **15 %** ; sinon candidat `jaune` ou `rouge` selon que la métrique bouge dans le bon sens ou non.
- Le contrôle « attribut 99 contre 11 » (`L138`) reste le test de cohérence ; ATT-01 mesure l'ampleur, pas le sens.

Volume de machine estimé : 34 attributs × 10 matchs = 340 matchs (environ 40 min à 18 processus).

## Tableau 1 — audit (à remplir par le lot)

| Attribut | Branché sur quoi (comportement, mécanisme) | Test 20 / 80 (métrique, écart) | Visible à l'œil ? | Preuve |
|---|---|---|---|---|
| | | | | |

## Tableau 2 — dix attributs les plus visibles (note du propriétaire au premier VIS-xx)

Un écart de plus de 15 % est nécessaire, pas suffisant.

| Attribut | Écart mesuré | Observable à l'œil sur un match ? (propriétaire) | Créneau |
|---|---|---|---|
| | | | |

## Suite

Pas de correctif dans ATT-01. Un attribut `jaune` ou `rouge` devient un ticket de partie 3 ou une dette acceptée par le propriétaire.
