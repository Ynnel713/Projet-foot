# 03j: Frappes de loin : moins de tirs à 28 m, plus entre 16 et 25 m

**Status:** en cours (01/01/2027)

**Origine :** relecture du `03h` (D-169, D-170) : 28 % des tirs partaient de plus de 25 m (réel 11 à 13 %), parce qu'une frappe de 28 m valait mieux qu'une de 20.

**Ce que voit le spectateur :** moins de frappes lointaines sans espoir, davantage à l'entrée de la surface ; les lucarnes battent le gardien plus souvent qu'un ballon à mi-hauteur ; sur une frappe lobée de loin, on voit le gardien courir vers sa ligne.

**Classification :** systémique. **Critère d'arrêt :** buts hors de 2,3 à 3,5 ; tirs cadrés arrêtés sous 60 % ; milieux ou buteurs reconnus moins de 85 % sur un match ; grappes au-dessus de 14 % ; couloirs sous 28 % ; attribut à l'envers.

**Critères :** chance d'un tir propre décroissante de 8 à 29 m, gardien à sa vraie place (condition B1 de l'expert, testée) ; au plus 15 % de tirs au-delà de 25 m ; davantage de 16 à 25 m (17 % au `03h`) ; ni plafond de distance, ni malus.

**Dettes portées :** D-169, D-170.

## Test de légitimité

(a) Types : `KEEPER_HANDS_M`, `KEEPER_DIVE_REACH_M`, `KEEPER_DIVE_MPS`, paramètres de loi ; `DEPTH_POINTS`, mesurée ; `_REACH_EDGES`, `_REACH_MIDS`, constantes de calcul ; `_STEP_SPEED_MPS`, `_STEP_TAU_S`, tirées des lois de course. (b) Aucune séquence écrite : ni distance interdite, ni part de tirs codée. (c) Attributs : Reflexes, Agility, One on Ones et Jumping Reach du gardien, Pace et Acceleration pour son recul ; rôles inchangés. (d) Suppression : chaque morceau retiré un à un fait échouer un test.

## Causes

- Le gardien atteignait une lucarne aussi loin qu'un ballon à mi-hauteur : de 17 à 23 m il arrêtait trop (0,43 fois le réel à 20 m).
- À 30 m il se tenait à 3,5 m de sa ligne (réel 2,8 à la frappe) et le tireur ne voyait pas qu'il pouvait reculer : frappe de 28 m surestimée (2,31 fois le réel à 29 m).
- Sur une frappe lointaine, il ne faisait aucun pas de côté avant de plonger.

## Contenu

1. `shooting.lateral_reach_m` : un ballon plus haut que ses mains demande aussi de monter ; même loi à l'arrêt, au jugement du tireur (trois bandes) et dans l'xG après frappe.
2. `shooting.keeper_reach_m` : pas chassés pendant le temps qui reste avant de plonger ; plongeon 4,5 → 5,0 m/s, 2,8 → 2,4 m au plus.
3. `gardien` : 2,9 m de sa ligne à 30 m (3,5 avant) ; il se prépare à la frappe dès 30 m, toute la portée de tir, et non 25.
4. `match._falls_back` : recul décidé à la frappe ; `cerveau` : il y court vraiment, dès qu'il a réagi, à sa vitesse.

Chance d'un tir propre rapportée au réel, à 8, 11, 14, 17, 20, 23, 26 et 29 m : 1,26, 1,24, 1,00, 0,95, 1,06, 0,99, 1,05, 1,32.

## Essais (96 matchs par variante, GitHub)

- Jugement selon la hauteur seul (`gj1`, à moitié codé) : tirs de plus de 25 m 28 → 21 %, buts 2,75.
- Moteur complet, plongeon 5,0 et 4,5 m/s (`gj3`) : tirs de plus de 25 m 18 et 20 % (28), de 16 à 25 m 27 et 29 % (17), cadrés arrêtés 62 et 59 %, buts 2,80 et 3,12. 5,0 retenu.
- Gardien prêt dès 30 m (`gj4`, 192 et 96 matchs) : 17 et 28 %, cadrés arrêtés 62 %, buts 3,03.
- **Pourquoi pas moins de 17 %** (8 matchs suivis pas à pas, `mesures/03j-gardien-avance.log`) : près de la moitié de ces frappes partent de la première touche après une longue passe rapide ; le ballon fait 45 → 28 m en 1,5 s, le gardien, à 8-10 m, revient en courant et il lui reste 5 à 8 m. Elles valent alors 10 à 14 %. Geste réel, gardien à la limite de sa vitesse ; rien à corriger ici.

  L'effet de ce dernier réglage n'est pas établi (18 et 17 %) ; gardé pour la cohérence avec la portée de tir.

## Série finale `fh3` : attendus, écrits avant lecture (01/01/2027)

- Tirs au-delà de 25 m 17 % à ± 1,5 ; de 16 à 25 m 28 % (192 matchs). **Critère de 15 % déjà connu comme manqué de 2 points.**
- Buts 2,95 à ± 0,18 (392 matchs) ; tirs par équipe 9,8 ; cadrés arrêtés 62 % à ± 2,7.
- Couloirs 31 %, grappes 9,7 %, à ± 1 ; fautes 5,9 ; centres 12.
- Reconnaissance, 36 matchs par joueur : milieux 90, buteurs 91, ailiers 71 %, à ± 6 points.
