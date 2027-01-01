# 03d: Ballons en l'air : passes lobées, ballon piqué, hauteur visible

**Status:** en cours (01/01/2027)

**Origine :** propriétaire, 31/12/2026, après un match vu à l'écran : « Peu de sensation de hauteur… » (D-165) ; « certaines passes sont faites… adversaires sur la trajectoire… » (D-167). Propriétaire, 01/01/2027 : « Finis le 03d ».

**Ce que voit le spectateur :** quand un adversaire ferme la ligne, le passeur lève le ballon par-dessus lui, partout sur le terrain ; un appel dans le dos peut être servi d'un ballon piqué ; un ballon en l'air se voit : il grossit, son ombre reste nette au sol, un trait les relie. Moins de dégagements au hasard.

**Classification :** systémique. **Critère d'arrêt :** buts hors de 2,3 à 3,5 ; tirs cadrés arrêtés sous 60 % ; ballon dans un couloir sous 28 % ; grappes au-dessus de 14 % ; milieux ou buteurs reconnus moins de 85 % sur un match ; attribut à l'envers.

**Critères :** passes en l'air (ballon au-dessus de 1,8 m) de 3,6 à 8 % au moins (réel 18,7) ; réussite jugée par le passeur et réussite obtenue à 10 points près pour les lobées ; un défenseur que personne ne gêne joue au sol (au plus 5 % de ballons levés, testé).

**Périmètre ramené** à ce lot (méthode DEC-374, lots de 2 à 4 h). Reportés au lot `03k` : dédoublement (`L48`), centres variés (`L39`), jeu vers l'avant (D-166), D-03, D-09, D-16, D-39, D-140, D-142, place du gardien ballon à 30-45 m (D-169), D-172.

**Dettes portées :** D-165, D-167, D-121 (seconde partie), D-61, D-171 (recul jugé comme joué).

## Test de légitimité

(a) Types : `AERIAL_WON`, `CLEARANCE_KEEP_SHARE`, mesurées sur le moteur ; `LOB_MIN_M` (validée par le propriétaire au `L40c`, 08/12/2026), `LOB_GROUND_MAX`, paramètres de loi. (b) Aucune séquence écrite : la valeur de la passe décide, aucune part de lobées n'est codée. (c) Attributs : Passing pour la précision, Vision pour voir le partenaire et l'appel, Decisions et Composure pour choisir, comme toute passe ; aucune lecture nouvelle. (d) Suppression : essais ci-dessous.

## Causes

- Un ballon ne se levait que dans trois cas : relance longue du gardien ou d'un défenseur, centre, dégagement. Ailleurs, face à une ligne fermée, le joueur passait à travers ou en retrait.
- La durée du vol était calculée comme celle d'une passe au sol, 10 à 15 % trop longue : le receveur arrivait en retard.
- L'ombre du ballon pâlissait et rapetissait en montant : on perdait la hauteur au moment où elle compte.
- Un dégagement était supposé gardé à 40 % ; il l'est à 21 % (mesuré au `03h`).

## Ce que disent les vrais matchs (20 matchs SkillCorner ; `mesures/03d-passes-hautes.log`)

18,7 % des passes montent au-dessus de 1,8 m ; 47 % d'entre elles arrivent, 93 % au sol.

## Contenu

1. `decision.evaluate_options` : passe lobée vers tout partenaire vu à 15 m ou plus, si la même passe au sol a moins de 90 % de chances à ses yeux ; ballon piqué vers un appel dans le dos (`through_spot(lofted=True)`), qui retombe devant le coureur à la vitesse d'une passe.
2. Retombée jugée selon la gêne du receveur (`AERIAL_WON`) ; les centres gardent `LONG_BALL_WON`.
3. `possession.pass_travel_s(lofted=True)` : vraie durée du vol, au jugement, à la visée et aux centres.
4. `CLEARANCE_KEEP_SHARE` 0,4 → 0,21.
5. `shooting._goal_angles` : le gardien ne recule, aux yeux du tireur, que sur un ballon plus haut que ses mains, comme dans le match (D-171, première piste ; sans effet mesuré à 23 m).
6. Écran : `v2BallHeight.js`, `V2Pitch.jsx`. Journal : « passe lobée », « ballon piqué ».

## Essais (48 à 96 matchs, GitHub ; `mesures/03d-essais.log`)

- Lobée seulement si la ligne au sol est à moins de 70 % : 6,5 % de passes en l'air ; 85 % : 8,1 à 9,0 ; 93 % : 10,2 ; sans seuil : 14 à 22 %, mais un défenseur libre levait alors 31 % de ses passes : seuil gardé, à 90 %.
- Passeurs plus audacieux (gain compté 1,2 fois) : passes vers l'avant 36 → 39 %, mais pertes et grappes en hausse (48,8 et 11,2 %) : écarté.
- Retombée d'un receveur libre supposée gagnée à coup sûr : 99 % jugés, 88 % obtenus ; recalé.

## Série finale `fd1` : attendus, écrits avant lecture (01/01/2027)

- Passes en l'air 9 à 10 % (96 matchs, ± 0,4), 62 à 70 % réussies ; lobées : jugé et obtenu à 5 points près.
- Buts 2,95 ± 0,18 (392 matchs ; 2,98 avant) ; tirs 19 à 20 ; cadrés arrêtés 62 % ± 2,7.
- Couloirs 30 % ± 1 (31,2 avant : en baisse à l'essai) ; grappes 10 % ± 1,2 ; pertes de balle 45 (40 avant).
- Reconnaissance : milieux 92, buteurs 91, ailiers 71 %, à ± 6 points.
