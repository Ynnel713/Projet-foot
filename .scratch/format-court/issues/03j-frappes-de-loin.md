# 03j: Frappes de loin : moins de tirs à 28 m, plus entre 16 et 25 m

**Status:** livré (01/01/2027), validé expert + QC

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
- **Pourquoi pas moins de 17 %** (43 frappes suivies pas à pas, `mesures/03j-gardien-avance.log`) : pour 16 d'entre elles (37 %) le gardien est encore à 5 m ou plus de sa ligne, souvent après une longue passe rapide (ballon de 45 à 28 m en 1,5 s) ; elles valent alors 7 à 18 %. Il court à sa vitesse ; mais au réel trois gardiens sur quatre sont à 3,5 m ou moins à la frappe : sa place quand le ballon est entre 30 et 45 m reste à comparer (D-169).

  L'effet de ce dernier réglage n'est pas établi (18 et 17 %) ; gardé pour la cohérence avec la portée de tir.

## Série finale `fh3` : attendus, écrits avant lecture (01/01/2027)

- Tirs au-delà de 25 m 17 % à ± 1,5 ; de 16 à 25 m 28 % (192 matchs). **Critère de 15 % déjà connu comme manqué de 2 points.**
- Buts 2,95 à ± 0,18 (392 matchs) ; tirs par équipe 9,8 ; cadrés arrêtés 62 % à ± 2,7.
- Couloirs 31 %, grappes 9,7 %, à ± 1 ; fautes 5,9 ; centres 12.
- Reconnaissance, 36 matchs par joueur : milieux 90, buteurs 91, ailiers 71 %, à ± 6 points.

## Résultat (série `fh3`, moteur livré, GitHub ; `mesures/FC3j-serie.log`, `03j-buts.log`, `fh3-cadres.log`, `fh3-grappes.log`, `fh3-gardiens.log`, `fh3-identite.log`, `03j-essais.log`)

| | Avant (`03h`) | Livré | Réel |
|---|---|---|---|
| Tirs à plus de 25 m (192) | 28 % | 17 % | 11 à 13 % |
| Tirs de 16 à 25 m (192) | 17 % | 28 % | 43 % |
| Buts par match (392) | 2,77 | 2,98 | objectif 2,7 à 3 |
| Tirs par équipe (100) | 10,0 | 9,6 | |
| Tirs cadrés arrêtés (192) | 65 % | 62 % | |
| Gardien figé sur le but encaissé | 28 % | 27 % | |
| Milieux, buteurs, ailiers reconnus sur un match (36 par joueur) | 90, 91, 71 % | 94, 92, 70 % | |
| Variété des tirs, des buts (sortes également fréquentes) | 31,9 ; 24,2 | 31,8 ; 25,6 | |
| Ballon dans un couloir ; cinq joueurs à 8 m (96) | 31,0 ; 9,7 % | 31,2 ; 9,6 % | 44,9 ; 7,5 % |
| Centraux, course rapide (garde, plafond 138,8 m) | 132 m | 130 m | |

**Contre les attendus** : tous dans leur marge ; buts 2,98 (2,95 ± 0,18).

**Critères d'arrêt** : tous tenus. **Critère de 15 % de tirs au-delà de 25 m : manqué de 2 points** ; la condition de l'expert sur la chance (décroissante jusqu'à 29 m) est tenue et testée. Reste inscrit dans D-169.

**Ce qui se dégrade ou reste imparfait** : **réussite des frappes de plus de 25 m 3 → 6 %**, autant que de 20 à 25 m (D-169) ; centres par équipe 5,8 → 6,2 (+ 0,42 [0,02 ; 0,83]), corners 2,25 → 1,89 (− 0,36 [− 0,72 ; 0,00]) ; buts 2,77 → 2,98, hausse non établie (+ 0,22 ± 0,24) ; encore trop peu de tirs de 16 à 25 m (28 contre 43 % au réel) ; estimation du tireur basse avec un défenseur en course (0,099 contre 0,117) et à 23 m (0,044 contre 0,054), juste à 28 m (D-171) ; un gardien collé à sa ligne sur une frappe de 28 m, place qu'il ne prend pas, serait presque imbattable.

## Contrôles

- `tests/test_v2engine_portee_hauteur.py` (7 tests), scènes ajoutées à `test_v2engine_chance_tir.py` (frappes de 23 et 28 m rejouées) et `test_v2engine_frappes_et_gardien.py` (ballon haut non frappé). Vingt et une erreurs plantées dans le code, toutes vues ; témoin sans erreur passé.
- Une condition du recul retirée : sur 420 tirs essayés, elle ne changeait rien.
- Tests recalés, aucun retiré : plongeon, portée et scènes de portée ; frappe de loin « à peine meilleure » jugée à 24 m au lieu de 18,8 ; choix médiocre à 21 m au lieu de 25 ; frappe difficile avec le gardien à sa vraie place, à 29,7 m au lieu de 34 (hors de portée de tir) ; défenseur en course, tolérance 10 % ; « avant le 18k, le tir l'emportait » n'est plus vrai à 27 m.
- Contrôle complet (32 graines) : au dernier lot de l'étape 3 (DEC-374).

## Consigne du propriétaire (01/01/2027, DEC-383)

« Continue automatiquement je valide automatiquement toutes les recommandations des experts donc ne me sollicite pas ».

## Relecture (01/01/2027)

- **Passage 1** (empreinte c4bb7159). Contrôle qualité : REFUSÉ, deux comportements sans test (ballon haut non frappé, gardien masqué qui recule) : tests ajoutés, moteur inchangé. Expert : APPROVED_WITH_RESERVATIONS. A1, A2, A3 : chiffres corrigés ici et dans D-169. A4 : frappes de 23 et 28 m rejouées ; écart à 23 m, D-171. A5 : D-172. A6 à A8 : corrigées ; le commentaire de `gardien.py:37` cite une mesure réelle, exact. A9 : appliquée.
- **Passage 2** (empreinte 1e4624d4). Contrôle qualité : VALIDÉ. Expert : APPROVED_WITH_RESERVATIONS. A1 (frappes de plus de 25 m, 17 % pour 15) : D-169. A2 (tireur qui se sous-estime à 23 m) : D-171. A3 : feuille de route complétée. Réserves acceptées d'avance par le propriétaire (citation ci-dessus, DEC-383).

## Estimation

Prévu 2 à 4 h. Réel : environ 4 h de travail, plus les attentes de séries.
