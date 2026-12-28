# L56a: Tête au but

**Status:** livré (28/12/2026), validé expert + QC ; clos sans code gardé (DEC-318)

**Origine :** découpage du `L56` au lancement (DEC-317, Fred, niveau 3), phase 3. Reprend le `v2-realisme/15c3`. Délégation du propriétaire du 27/12/2026 (DEC-312 : « Finis ce ticket puis enchaîne automatiquement avec les tickets suivant. Je valide automatiquement les recommandations des experts donc enchaine sans me solliciter jusqu'à indication contraire »).

**Blocked by :** `L55`, `L100e`. **Bloque :** plus rien (clos sans code gardé ; la tête au but revient à la clôture du `L39`, dette D-122).

**À l'écran :** aujourd'hui une tête au but part du sol, à la vitesse d'une frappe du pied (30 m/s, 108 km/h). Après : elle part du front, à la vitesse que le choc permet (17 à 19 m/s sur un centre tendu), le gardien a donc plus de temps pour plonger ; les buts de la tête viennent surtout de près. Un bon joueur de tête (Heading), et un peu un bon finisseur (Finishing), cadrent mieux.

**Classification :** local (cause : la tête jouée avec la loi du pied). **Critère d'arrêt :** A1 à A8 ci-dessous ; un critère manqué : arrêt, retour à Fred, aucune retouche.

## Constats du code (moteur `e4d0bf4948f0d48e`)

- `match._execute` tire toujours à `shooting.SHOT_SPEED_MPS` (30 m/s), depuis le sol, tête comprise ; le gardien, le contre et la chance de but lisent la même vitesse.
- `decision.header_twin` met Finishing à une note neutre (50, avec Technique, Crossing et Long Shots) ; la loi du tir ne lit pas Heading, qui n'agit donc pas sur la tête au but.
- Volume actuel : 1,38 tir de la tête par match sur 16 matchs d'essai, à mesurer sur la série. Réel, Ligue 1 2015/16, 377 matchs StatsBomb (`mesures/L56-reel-tetes.log`) : 4,22 tirs de la tête par match, distance médiane 8,5 m, 31,3 % cadrés, 9,7 % de buts, vitesse de vol médiane 10,2 m/s [quartiles 8,1 ; 13,1].

## Loi (DEC-317, écrite avant le code)

1. Force du choc = vitesse **totale** (`tete.header_max_speed_mps`, comme le dégagement du `L57b`). Vitesse horizontale : la plus grande qui amène le ballon à la hauteur visée (1 m, inchangée) depuis la hauteur du contact. Force trop faible : pas de tir proposé (règle de la DEC-250).
2. Le double du joueur (`decision.header_twin`) porte le ballon reçu et la hauteur du contact ; toutes les lois du tir les lisent (chance de but, gardien, contre, tir manqué, ballon repoussé), à la décision comme au départ.
3. Précision : contexte « tête au but » (exécution), Heading 0,7, Finishing 0,3 ; écart × sensibilité du choc (S / `tete.S_REF`, comme la remise du `L55b`). Finishing sort des notes neutres ; Long Shots, Technique, Crossing y restent.
4. Pas de coût de rotation pour la tête : le choc porte déjà l'orientation du corps.
5. Visée et choix du côté inchangés (DEC-310). Tir de la tête piqué au sol : non modélisé, simplification déclarée.
6. Au passage (remarque du contrôle qualité au `L57b`) : plancher à 0 sous la racine de `possession.header_clearance_launch`.

**Constantes :** les deux poids seulement ; source : proposition du `L14`, remarque du propriétaire du 22/12/2026 (« finishing devrait avoir un % je pense »), repère réel non trouvé. Appliquées sous la DEC-312, **à rapporter au propriétaire, qui n'a pas validé ces poids lui-même**.

**Double comptage examiné (Fred) :** Heading agit sur la hauteur du saut, le duel, la force et la précision ; S est la physique du choc, pas une note de plus ; cumul mesuré canal par canal en A4.

## Critères (écrits par Fred avant le code)

**En scène, avant la série.** Situations : contacts de la tête à 16 m ou moins relevés sur le moteur actuel, tirs forcés, 20 tirages par situation, intervalle par situation. Un critère manqué : pas de série.

| N° | Critère | Attendu |
|---|---|---|
| A1 | Tir au pied identique au bit près, à graine égale | 100 % |
| A2 | Chance évaluée contre résolue, 20 positions × 4 000 tirs : écart moyen ≤ 2 points, aucun > 5 | < 1 point |
| A3 | Vitesse moyenne de vol, médiane entre 8,1 et 13,1 m/s (quartiles réels) | 10 à 13 |
| A4 | 60 → 85, apparié. Heading : cadrés et buts en hausse, intervalle au-dessus de 0. Finishing : cadrés en hausse, buts sans baisse établie | Heading net ; Finishing proche de 0 sur les buts |
| A5 | Buts des tirs forcés entre 4,9 et 19,4 % (moitié et double du réel) : vraisemblance, pas cible | 5 à 12 % |

**En série, avant contre après.**

| N° | Critère | Attendu |
|---|---|---|
| A6 | Tirs de la tête partis du sol ou au-dessus de la force du choc | 0 |
| A7 | Batterie sans alerte confirmée, gardes dans la bande | tenu ; buts environ − 0,3 par match, non détectable |
| A8 | Tirs de la tête, après / avant : arrêt si l'intervalle est entièrement sous 0,5 (garde, pas cible ; convention de Fred) | prédit en rejouant les choix avant la série |

- **Formule de A6 :** par tir de la tête non dévissé, hauteur du ballon juste après le départ (au sol : défaut) et √(vitesse horizontale² + vitesse verticale²) contre la force que le choc permet vers le but, recalculée au même instant (`tete.header_max_speed_mps`). Un tir dévissé suit sa propre loi (`match._shank`) : compté à part, sans verdict.
- **Tolérance numérique de A6, déclarée avant la série :** 1 % de la force. La vitesse est cherchée avec un temps de vol continu, le ballon avance par pas de 0,1 s.
- **Sans verdict :** buts et cadrés de la tête en match, disputés contre non disputés, contrés (réel 10,2 %). Témoins (règle 4) : buts, tirs, face-à-face.

## Série d'avant (photos), contrat écrit avant l'envoi (28/12/2026)

- **Moteur actuel, jeu inchangé**, 300 matchs, graines 7 200 à 7 499, GitHub, plus 4 matchs déjà joués ici (7 100 à 7 103) pour l'égalité. Sonde `mesures/l56_sonde.py` : relais sans tirage autour du choix et du départ de la tête ; premier match de chaque centaine et tout match à gardien sorti rejoués sans relais, même empreinte exigée ; un tir de la tête sans trace fait échouer la réunion.
- **Elle ne juge rien** : elle fournit les situations de la scène (A2 à A5, A8 prédit), le volume actuel des têtes, les cas de gardien sorti (`L56b`) et les exemples de D-79. Elle sert d'« avant » à A6 et A8.
- **Essai** (16 matchs, graines 7 100 à 7 115, `mesures/L56a-essai-16.log`) : 30 contacts à 16 m ou moins, 1,38 tir de la tête par match, à 30 m/s du sol (un dévissé, à 12 m/s), aucun gardien sorti concerné. Ces 16 matchs ont servi à écrire et corriger la loi : ils ne comptent pas dans la scène.
- **Contrôle de sonde (DEC-260), premier passage : À CORRIGER.** Repris : le relevé tirait le saut d'un gardien sorti (flux DUEL décalé) ; hauteur relevée au contact et non au départ ; gardien compté deux fois après un duel gagné ; catégorie « dessous » trop large. Trois scènes de contrôle, 200 graines chacune, ballon et état complet de tous les flux identiques avec et sans relevé (un premier contrôle, sur le seul tirage suivant, ne voyait pas le défaut) (`mesures/l56_sonde_controle.py`, `L56-sonde-controle.log`). **Deuxième passage : SÉRIE POSSIBLE.**
- **Deux photos d'un même ballon** (laissé descendre, puis joué) ne sont pas indépendantes : les intervalles de A4 se calculent par match (rééchantillonnage des matchs).

### Résultat (28/12/2026, GitHub, moteur `e4d0bf4948f0d48e`, `mesures/L56a-avant.log`)

- Égalité GitHub / poste : 4 matchs sur 4 identiques. Aucun match changé par le relevé.
- 1,74 contact de la tête à 16 m ou moins par match (522), **1,36 tir de la tête par match** (407), dont 390 non dévissés : les 390 partent du sol et dépassent la force du choc. Buts 84 sur 407 (20,6 %, réel 9,7), contrés 109 (26,8 %, réel 10,2).
- Gardien sorti : 15 ballons touchés de la tête, dans 15 matchs ; aucun duel où il était à portée. Donc 10 cas ou plus pour le `L56b`.

## Scène officielle (28/12/2026, cloud, `mesures/L56a-scene-1.log`) : A3 et A5 manqués, pas de série

522 contacts de 300 matchs ; code candidat, moteur `ba640f8452d192a6`, jamais porté dans le dépôt.

| N° | Résultat | Verdict |
|---|---|---|
| A1 | 4 000 tirs au pied, empreinte `85de1ea421e8f925` sur les deux moteurs | tenu |
| A2 | écart moyen 0,53 point, plus grand 2,41 | tenu |
| A3 | vitesse de vol médiane 7,8 m/s [6,8 ; 8,8] (8,1 au moins) | **manqué** |
| A4 | Heading 60 → 85 : cadrés + 3,0 points [2,0 ; 4,0], buts + 1,8 [1,1 ; 2,5] ; Finishing : cadrés + 0,55 [0,32 ; 0,78], buts + 0,39 [0,17 ; 0,62] | tenu |
| A5 | 31,4 % de buts (19,4 au plus) ; cadrés 53,4 (réel 31,3), contrés 26,3 (réel 10,2) | **manqué** |
| A8, prédit | 0,42 tir de la tête par match contre 1,36, rapport 0,31 | sous 0,5 |

**Cause mesurée, en amont : le ballon reçu est trop lent.** Il arrive à 9,1 m/s à l'horizontale, déciles 8,5 à 9,7 (522 cas), parce que `possession._launch_speed` dose tout ballon, en l'air compris, comme une passe au sol qui arrive à 6 m/s dans les pieds. Au réel, le ballon qui précède une tête au but vole à 19,3 m/s de moyenne [16,9 ; 21,6] (1 502 cas, `mesures/L56-reel-centres.log`) ; dans le moteur, un centre de 30 m vole à 12,3 m/s de moyenne, en 2,4 s au lieu de 1,5 (calculé par les lois du moteur, `mesures/L56a-avant.log`). Le choc n'a presque rien à renvoyer : but hors d'atteinte sur 71 % des contacts, ballon en cloche sur les autres, souvent au-dessus des mains du gardien.

**Calcul d'essai** (même scène, loi inchangée, seule la vitesse du ballon reçu multipliée ; places des joueurs inchangées ; ne vaut pas critère ; `mesures/L56a-essai-ballon.log`) :

| Ballon reçu | Tir possible | Vitesse de vol | Buts | Cadrés | Contrés | Tirs prédits par match |
|---|---|---|---|---|---|---|
| × 1 | 29 % | 7,8 m/s | 31,4 % | 53,4 % | 26,3 % | 0,42 |
| × 1,4 | 70 % | 10,2 m/s | 25,2 % | 46,4 % | 21,8 % | 0,98 |
| × 1,8 | 95 % | 13,1 m/s | 20,2 % | 41,0 % | 20,9 % | 1,27 |

Même avec un ballon plus rapide, cadrés et contrés restent au-dessus du réel : la vitesse du centre n'explique pas tout.

## Demandes du propriétaire pendant le ticket (28/12/2026, DEC-319)

- « Pense aux diversités des têtes, qui partent en hauteur, tête piquée avec rebond ou pas, croisée, décroisée, cadrée, non cadrée, poteau, barre, claquette gardien qui met en corner, gardien qui bloque, qui repousse, etc tout doit être possible »
- « D'ailleurs les réactions des gardiens par rapport aux rebond sont particulières dans la réalité, c'est piegeux et certains se font surprendre »
- « Les poteaux, barres, rebonds, le fait que le gardien soit surpris (repousse plutôt que bloque par exemple) doivent avoir des fréquences réaliste »
- « Inclu également les arrêts du pied du gardien car parfois c'est la meilleure solution, pareil toujours a fréquence réaliste »

- **Déjà possible aujourd'hui** (lu dans le code) : but, à côté, au-dessus, poteau, barre, contrée, captée, repoussée, claquée en corner, relâchée ; côté croisé ou décroisé.
- **Absent** : rebond avant la ligne (pied et tête), arrêt du pied, gardien surpris, parade qui repart à sa hauteur.
- **Suites** (Fred, DEC-319) : la tête haute ou piquée entre au contrat de reprise de la tête, avec un critère de présence de chaque issue (A9) ; le reste devient les dettes D-124 et D-125. Repères : `mesures/L56-variete-tetes.log`, `L56-frequences-reel.log`, `L56-arrets-du-pied.log`.

## Estimation

| Poste | Durée |
|---|---|
| Analyse et sondes | 45 min |
| Développement | 1 h |
| Tests | 35 min |
| Intégration et vérifications | 40 min |
| **Total (travail effectif)** | **3 h** |

Confiance : moyenne. Machine à part : essai 20 min, scène 20 min, suite 25 min, série avant/après environ 1 h 10 sur GitHub. Hypothèse : la scène passe du premier coup.

## Comments

- 28/12/2026, implémentation : **clos sans code gardé** (DEC-318, critère d'arrêt : A3 et A5 manqués en scène, pas de série). Moteur et tests du dépôt inchangés (`e4d0bf4948f0d48e`). Code candidat et ses 19 tests conservés : `mesures/L56a-candidat.patch` ; scène : `mesures/l56a_scene.py` ; relevés : `mesures/L56a-*.log`. Dettes ouvertes : D-121 à D-125 ; D-79 relue (exemples prêts, à voir à la porte 3), D-78 et D-81 portées par le `L58`.
- **Non exécuté** : A6, A7 et A8 en match (pas de série d'après) ; aucune tête vue à l'écran.
- **Constantes** : aucune gardée ; les deux poids du contexte « tête au but » (0,7 et 0,3) restent dans le patch, jamais validés par le propriétaire.
- **Durée** : estimée 3 h, réelle environ 2 h 30 (− 17 %).
- 28/12/2026, revue, passage 1 : expert `APPROVED_WITH_RESERVATIONS`, contrôle qualité `VALIDÉ`. Trois réserves `FOND`, acceptées sous la délégation du propriétaire du 27/12/2026 (« Je valide automatiquement les recommandations des experts », DEC-312) et inscrites :
  - **A1** : part des ballons captés périmée (53,7 %, moteur d'avant le `L100a1`) ; sur le moteur actuel, 56,6 % [54,5 ; 58,7], donc la prise des mains est aussi trop facile (DEC-319 point 5, D-125, `L58`, `L106`).
  - **A2** : la reprise de la tête échouerait sans doute encore : diagnostic sans code et valeurs attendues exigés avant la scène (DEC-318, D-122, `L39`).
  - **A3** : F5 et F6 mal définis : F5 en ablation, F6 sur les tirs du pied seuls (DEC-319).
  - **A4** (`RÉDACTION`) : vitesse au contact comparée à une vitesse moyenne, corrigé ici ; la cellule du tableau l'est au `L56b`.
  - **Décision de clôture** : VALIDÉ.
