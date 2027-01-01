# 03d: Ballons en l'air : passes lobées, ballon piqué, hauteur visible

**Status:** implémenté (01/01/2027) — en attente de /valider-ticket-simulafoot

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

## Résultat (série `fd2`, moteur livré, GitHub ; `mesures/FC3d-serie.log`, `03d-buts.log`, `03d-passes-hautes.log`, `03d-lobees-prevues.log`, `fd2-cadres.log`, `fd2-grappes.log`, `fd2-gardiens.log`, `fd2-identite.log`)

| | Avant (`03j`) | Livré | Réel |
|---|---|---|---|
| Passes en l'air (48, 96) | 3,6 % | 14,4 % | 18,7 % |
| … réussies | 41 % | 71 % | 47 % |
| Passes en l'air au milieu de terrain | 0,4 % | 10,3 % | 14,5 % |
| Passes réussies, toutes (100) | 93 % | 89 % | 84 % |
| Passes vers l'avant de plus de 5 m | 36 % | 38 % | 43 % |
| Buts par match (392) | 2,98 | 2,94 | objectif 2,7 à 3 |
| Tirs cadrés arrêtés (192) | 62 % | 63 % | |
| Milieux, buteurs, ailiers reconnus sur un match (36 par joueur) | 94, 92, 70 % | 93, 94, 71 % | |
| Variété des tirs, des buts (sortes également fréquentes) | 31,8 ; 25,6 | 33,8 ; 28,1 | |
| Cinq joueurs ou plus à 8 m (96) | 9,6 % | 10,3 % | 7,5 % |
| Ballon dans un couloir (96 ; 192 autres) | 31,2 ; 30,5 % | 29,6 ; 29,5 % | 44,9 % |

**Réussite jugée et obtenue** (2 979 ballons) : 73 et 71 %. Lobées : serré 63 et 67, gêné 84 et 87, libre 95 et 89 : à 6 points près. **Ballon piqué : 80 jugés, 56 obtenus** (104 cas, 2 par match) ; centres 50 et 35 (loi d'avant, non touchée).

**Contre les attendus** : passes en l'air 14,4 % (9 à 10 : plus, le receveur libre compté à 0,95 au lieu de 0,89) ; pertes de balle 50 (45) ; buts, tirs, arrêts, couloirs, grappes, reconnaissance dans leur marge.

**Critères d'arrêt** : tous tenus. Couloirs 29,6 % pour un plancher de 28.

**Ce qui se dégrade ou reste imparfait**
- Ballon dans un couloir 31,2 → 29,6 % : repris au lot suivant (`03k`).
- Pertes de balle 40 → 50 par match ; hors-jeu 1,2 → 1,7.
- Courses rapides + 22 % : défenseurs centraux 130 → 157 m, le niveau réel (156 m en 24 min, `03d-courses-reelles.log` ; garde-fou relevé, propriétaire, 01/01/2027 : « Oui pour la feuille de route et le garde-fou ») ; milieux défensifs 201 → 235 (239) ; **attaquants au-delà du réel, déjà avant** : ailiers 426 → 527 m (292), buteurs 743 → 793 (265).
- Ballon piqué trop optimiste ; les passes lobées arrivent plus souvent qu'en vrai (71 contre 47 %), comme toutes nos passes : l'axe est trop facile (`03k`, lot 1.02).

## Contrôles

- `tests/test_v2engine_ballons_en_lair.py` (14 tests). Dix-huit erreurs plantées dans le code, toutes vues ; témoin sans erreur passé.
- Tests recalés, aucun retiré : partenaire lancé à moins de 15 m dans deux scènes de suite de passe ; dégagement comparé aux passes dans l'axe et en retrait ; options lobées mises à part là où l'on compare ce que le joueur perçoit ; gêne d'un ballon en l'air lue une fois à sa retombée ; autre instant pour le faux effet connu.
- Écran : 151 tests, compilation, contrôle à l'œil sur quatre hauteurs.
- Contrôle complet « 99 contre 11 » : à la fin de la priorité 1 (feuille de route).

## Relecture (01/01/2027)

## Estimation

Prévu 2 à 4 h. Réel : environ 5 h de travail, plus les attentes de séries ; périmètre réduit en route (dédoublement, centres et jeu vers l'avant au `03k`).
