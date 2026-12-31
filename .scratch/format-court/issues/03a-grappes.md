# 03a: Grappes : les joueurs s'écartent du ballon

**Status:** livré (31/12/2026), validé expert + QC

**Origine :** propriétaire, 31/12/2026 (DEC-375) : « Corriger l'effet grappe également est prioritaire. Les joueurs sont un peu trop agglutinés » ; « Pars de l'essai A et continue ».

**Ce que voit le spectateur :** loin de son but, le défenseur contient le porteur au lieu de lui coller aux pieds ; l'équipe ne sort presser que si l'un des siens gêne déjà le receveur ; un joueur libre laisse venir le ballon et garde sa place ; pendant son contrôle, il avance en s'écartant de l'adversaire ; la ligne arrière monte quand l'équipe a le ballon.

**Classification :** systémique. **Critère d'arrêt :** grappes (cinq joueurs à 8 m du ballon) non réduites d'un tiers ; buts hors de 2,3 à 3,3 ; milieux ou buteurs reconnus moins de 85 % sur un match ; attribut à l'envers.

**Dettes portées :** D-49, D-135, D-77 (toutes trois allégées, ouvertes), D-155 (close). D-22 (départs au même pas) : non traitée, le déclencheur est seulement plus rare.

## Test de légitimité

(a) Types : `defense.CONTAIN_SLOPE` et `cerveau.CONTROL_AWAY_SHARE`, `paramètre de loi` ; `bloc.LINE_HEIGHT_WITH_BALL_M` et `bloc.LINE_BALL_FOLLOW`, recalées sur le réel (DEC-377). (b) Aucune séquence écrite ni volume visé : la distance laissée, le rendez-vous et l'écart sont des lois continues, le jeu en découle. (c) Attributs : Aggression (distance d'arrêt), Pace, Acceleration et Agility des adversaires (temps d'arrivée), Vision et Anticipation du receveur par ce qu'il perçoit. (d) Ablation (`mesures/03a-essais.log`) : sans contenir, le rendez-vous seul laisse 25,6 % de grappes et le contrôle seul 28,1 % ; tout réuni, 18 à 21 % ; pressing d'équipe lancé sans gêne : 24,6 %. (e) Contradiction : contenir réduit les duels (D-157).

## Ce que disent les vrais matchs (20 matchs SkillCorner, même lecteur, ballon en jeu avec un porteur de champ ; `mesures/03a-reel.log`)

| | Moteur, départ (48 matchs) | Réel |
|---|---|---|
| Cinq joueurs ou plus à 8 m du ballon | 35,5 % | 7,5 % |
| Trois joueurs ou plus à 2 m | 8,4 % | 0,1 % |
| Adversaire le plus proche | 3,0 m | 7,4 m |
| Coéquipier le plus proche | 7,4 m | 11,1 m |
| Passe avec un adversaire à moins de 3 m | 69 % | 39 % |
| Porteur dans un couloir | 16 % | 45 % |
| Passes en arrière | 33 % | 24 % |

Adversaire le plus proche selon la distance au but défendu, au réel : 3,3 m à 15 m, 4,1 à 25, 5,3 à 35, 6,5 à 45, 7,5 à 55, 8,3 à 65, 8,9 à 75.

Quand il a une solution devant, notre porteur la joue autant que le vrai (48 contre 47 %) : ce sont les partenaires et les adversaires qui sont mal placés, pas le choix.

## Essais (96 à 48 matchs chacun)

- Place seule (latéraux, milieux ou ligne plus haut, bloc adverse plus court) : aucun effet sur les grappes ni sur les côtés.
- Porteur plus attiré par le but (`envie`) : tirs en plus, ailiers moins reconnus, côtés inchangés : écarté.
- Garder sa course ou s'écarter pendant le contrôle, sans avancer : tirs divisés par trois, écarté ; repris en avançant.
- Erreur d'outil trouvée et corrigée : un réglage s'ajoutait à lui-même d'un match à l'autre ; essais refaits, conclusion inchangée.
- Pressing d'équipe : actif 68 et 74 % du temps (deux périodes courtes), relancé pour 5 s par toute passe en retrait. Lancé seulement si le receveur est gêné : grappes 25 → 15 à 19 %.
- Place : ligne avec ballon recalée sur le réel (47 m ballon au centre, 0,65 m par mètre de ballon). Milieux et latéraux 4 à 7 m plus haut, ligne à 50 m : pas de gain clair, écartés.
- Couverture limitée au dernier tiers : grappes 20 contre 23 %, mais un seuil de plus et le cas retenu par le propriétaire le 02/11/2026 (ailier servi pressé et couvert) perdu. À la place, le couvreur se tient derrière celui qui contient.

## Contenu

1. `defense.contain_margin_m` : 0,1 m laissé au porteur par mètre qui le sépare du but, jusqu'à la ligne médiane ; Aggression le raccourcit ; rien quand l'équipe presse ou quand le presseur prendrait le ballon le premier. Le couvreur recule d'autant.
2. `defense._watch_triggers` : une passe en retrait, ou une réception en reculant vers son but, ne lance le pressing d'équipe que si le receveur est gêné (`possession.pressure`, 5 m).
3. `v2engine/rendez_vous.py` : receveur que personne ne peut gêner, il laisse venir la passe au sol (adversaires perçus).
4. `cerveau.control_target` : pendant son contrôle, il avance dans son couloir, puis vers le but à la surface, et s'écarte de l'adversaire qui le gêne.
5. `bloc.LINE_HEIGHT_WITH_BALL_M` 47 (40), `bloc.LINE_BALL_FOLLOW` 0,65 (0,5).

## Série finale `f31` : attendus et puissance, écrits avant lecture (31/12/2026)

- **Match d'ensemble** : 200 matchs ; buts attendus 2,4, à ± 0,23 ; refus hors de 2,3 à 3,3 au point. Sur 100 graines communes avec l'étape 2, un écart de 0,6 but est vu 8 fois sur 10.
- **Grappes, côtés** : 96 matchs ; attendu 20 % ou moins de cinq joueurs à 8 m (35,5 au départ) ; écart entre matchs d'environ 6 points, donc ± 1,2.
- **Reconnaissance** : 36 matchs par joueur, 108 essais par poste ; erreur type 5,4 points sur un écart ; refus si milieux ou buteurs sous 85 %.
- **Variété des buts** (D-155) : environ 700 buts ; part née d'un dribble à ± 3,5 points ; attendu 46 % ou moins.

## Résultat (série `f31`, moteur livré ; `mesures/f31-grappes.log`, `f31-identite.log`, `FC3a-serie.log`)

| Ballon en jeu, avec un porteur de champ (96 matchs) | Avant | Livré | Réel |
|---|---|---|---|
| Cinq joueurs ou plus à 8 m du ballon | 35,5 % | **21,2 %** | 7,5 % |
| Trois joueurs ou plus à 2 m | 8,4 % | 3,4 % | 0,1 % |
| Adversaire le plus proche | 3,0 m | 4,4 m | 7,4 m |
| Coéquipier le plus proche | 7,4 m | 8,3 m | 11,1 m |
| Passe avec un adversaire à moins de 3 m | 69 % | 45 % | 39 % |
| Porteur dans un couloir | 16 % | 25 % | 45 % |
| Passes en arrière | 33 % | 27 % | 24 % |

| Contre l'étape 2, 100 mêmes matchs | Étape 2 | Livré | Écart [IC 95 %] |
|---|---|---|---|
| Buts | 1,86 | 2,52 | + 0,66 [0,27 ; 1,05] |
| Tirs par équipe | 5,66 | 6,28 | + 0,62 [0,20 ; 1,05] |
| Centres par équipe | 1,47 | 4,59 | + 3,12 [2,78 ; 3,47] |
| **Tacles** | 10,64 | **3,40** | − 7,24 [− 7,83 ; − 6,65] |
| **Fautes** | 5,93 | **3,35** | − 2,58 [− 3,11 ; − 2,05] |

Sur 200 matchs : 2,35 buts [2,13 ; 2,58]. **Variété des buts** (805 buts) : nés d'un dribble 52 → 28 %, d'un centre 4 → 18 %, 17,7 → 24,1 sortes (20,0 sans personnalité) : D-155 close.

**Reconnu sur un match** (36 matchs par joueur) : milieux 95 %, buteurs 94 %, ailiers 81 % (96, 92 et 81 % à l'étape 2) : rien de perdu. Tirs de Kane 2,4 → 4,2 (4,8 sans personnalité).

**Contre les attendus écrits** : buts 2,35 (attendu 2,4, dans la bande) ; grappes 21,2 % (attendu 20 % ou moins : **manqué de 1,2 point**, dans l'incertitude ; baisse de 40 %, critère d'arrêt d'un tiers tenu) ; reconnaissance et variété tenues.

**Ce qui se dégrade** : tacles divisés par trois et fautes presque par deux (D-157). Le défenseur contient et ne s'engage presque plus. Soumis au propriétaire (31/12/2026) : « Garder, pressing juste après » (DEC-376). Hors-jeu 1,70 → 1,12. Course rapide des centraux − 7 %, des milieux défensifs + 9 % : « Oui, nouveaux repères ».

**Limites** : côtés et grappes encore loin du réel ; les 20 matchs réels sont d'une seule source (SkillCorner) ; jugement à l'œil à faire.

## Contrôles

- Suite courante (GitHub, `suite13`) : 5 094 passés, 0 échec, 5 ignorés ; six tests ajoutés ensuite à la relecture, passés à part (33 dans `tests/test_v2engine_grappes.py`), moteur inchangé
- « 99 contre 11 » complet : avec le dernier lot de l'étape 3 (DEC-374) ; les quatre graines de la suite passent.
- Altérations automatiques de `rendez_vous.py`, `cerveau.control_target` et `defense.contain_margin_m` : 70, 61 attrapées, 9 sans effet possible (égalités exactes, vecteurs nuls) ; 13 erreurs plantées dans les branchements, toutes attrapées.
- Tests adaptés : places de la ligne avec ballon, couverture derrière celui qui contient, scènes et graines engendrées par le moteur (la garde de la surface tient sur autant de graines qu'avant, 40 graines comparées).
- Défaut ancien trouvé : tir cadré jamais jugé par le gardien (D-156, étape 4).

## Estimation

2 à 4 h prévues ; environ 4 h de travail effectif, calculs non compris.

## Relecture (31/12/2026)

- Contrôle qualité, passage 1 : refusé, moteur sans défaut ; aucun test d'un receveur qui recule vers son but, gêné ou non. Ajouté, avec trois cas limites (ballon qui rebondit, receveur hors d'atteinte ou absent, bord du terrain) ; sept erreurs plantées de plus, six attrapées, une sans effet possible (le trajet du ballon est déjà limité au terrain).
- Expert, passage 1 : approuvé avec réserves. **Réserves acceptées par le propriétaire, une par une (31/12/2026)** : A1, effet du suivi du ballon sur la montée des partenaires non mesuré : « Oui, au lot pressing » (D-143, `03c`) ; A2, repère des ballons libres déplacé : « Oui, nouveau repère » ; A3, poids de l'écart au contrôle sans repère réel : « Oui, provisoire » (comparé au réel au `03f`). A4 à A6, rédaction : registre à une seule entrée par constante, dettes mises à jour, relevés archivés (`mesures/03a-reel.log`).
- Passage 2 : contrôle qualité **validé**, expert **approuvé** sans réserve. Pour le `03c` : tester celui qui contient pendant une passe en vol ; contenir à plus de 5 m du porteur, au-delà de 38 m du but, réduit sans doute aussi le déclenchement du pressing d'équipe.
