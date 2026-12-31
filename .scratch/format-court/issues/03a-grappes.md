# 03a: Grappes : les joueurs s'écartent du ballon

**Status:** en cours (31/12/2026)

**Origine :** propriétaire, 31/12/2026 (DEC-375) : « Corriger l'effet grappe également est prioritaire. Les joueurs sont un peu trop agglutinés » ; « Pars de l'essai A et continue ».

**Ce que voit le spectateur :** loin de son but, le défenseur contient le porteur au lieu de lui coller aux pieds ; l'équipe ne sort presser que si l'un des siens gêne déjà le receveur ; un joueur libre laisse venir le ballon et garde sa place ; pendant son contrôle, il avance en s'écartant de l'adversaire ; la ligne arrière monte quand l'équipe a le ballon.

**Classification :** systémique. **Critère d'arrêt :** grappes (cinq joueurs à 8 m du ballon) non réduites d'un tiers ; buts hors de 2,3 à 3,3 ; milieux ou buteurs reconnus moins de 85 % sur un match ; attribut à l'envers.

**Dettes portées :** D-49, D-135, D-77 (en partie), D-22.

## Ce que disent les vrais matchs (20 matchs SkillCorner, même lecteur, ballon en jeu avec un porteur de champ)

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
2. `defense._watch_triggers` : une passe en retrait ne lance le pressing d'équipe que si le receveur est gêné (`possession.pressure`, 5 m).
3. `v2engine/rendez_vous.py` : receveur que personne ne peut gêner, il laisse venir la passe au sol (adversaires perçus).
4. `cerveau.control_target` : pendant son contrôle, il avance dans son couloir, puis vers le but à la surface, et s'écarte de l'adversaire qui le gêne.
5. `bloc.LINE_HEIGHT_WITH_BALL_M` 47 (40), `bloc.LINE_BALL_FOLLOW` 0,65 (0,5).

## Série finale `f31` : attendus et puissance, écrits avant lecture (31/12/2026)

- **Match d'ensemble** : 200 matchs ; buts attendus 2,4, à ± 0,23 ; refus hors de 2,3 à 3,3 au point. Sur 100 graines communes avec l'étape 2, un écart de 0,6 but est vu 8 fois sur 10.
- **Grappes, côtés** : 96 matchs ; attendu 20 % ou moins de cinq joueurs à 8 m (35,5 au départ) ; écart entre matchs d'environ 6 points, donc ± 1,2.
- **Reconnaissance** : 36 matchs par joueur, 108 essais par poste ; erreur type 5,4 points sur un écart ; refus si milieux ou buteurs sous 85 %.
- **Variété des buts** (D-155) : environ 700 buts ; part née d'un dribble à ± 3,5 points ; attendu 46 % ou moins.
