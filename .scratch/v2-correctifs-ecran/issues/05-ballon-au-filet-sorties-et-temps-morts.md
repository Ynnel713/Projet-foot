# 05: Ballon au fond du filet, sorties qui continuent et temps morts sautés

**Chantier :** `v2-correctifs-ecran`. **Priorité :** P1 (réalisme à l'écran). **Catégorie :** affichage (moteur inchangé, résultat inchangé).

**Demande du propriétaire (05/12/2026) :** « Quand il y a un but, on voit le filet bouger, mais le ballon ne va pas jusqu'au filet. [...] Le ballon devrait aller jusqu'au filet et c'est l'effet du ballon qui devrait faire bouger le filet. Pareil, quand le ballon sort du terrain pour une touche, un 6 mètres ou un corner, le ballon se stoppe dès qu'il a franchi la ligne. [...] Il devrait continuer un petit peu plus loin. [...] Quand il y a des arrêts de jeu, une faute, un 6 mètres, j'aimerais bien que tout le temps mort soit skippé. [...] Le chronomètre passerait directement au temps du coup franc. »
Réponses du 05/12/2026 : « garde quelques temps pour une célébration de quelques secondes » ; « un fondu très court sera très bien » ; « 3-5 mètres, c'est bien ».

**Constat vérifié (05/12/2026) :**
- But : le moteur arrête le ballon au moment où il franchit la ligne (ou un pas avant, tir cadré en ligne droite) et le pose au rond central au pas suivant ; l'écran (`v2GoalBall.js`) le fait glisser vers le **centre** de la ligne de but et l'y laisse. Le filet (`v2NetWave.js`) ondule à la minute du but, au milieu du fond, sans lien avec le point d'entrée.
- Sortie : `restart.exit_point` + `match._step_loose_ball` posent le ballon au point de sortie, vitesse nulle ; au pas suivant `_play_restart` le pose au point de remise (coin, point des 6 m).
- Temps mort : le ballon reste mort `restart.DEAD_S` secondes (touche 15, sortie de but 25, corner 30, coup franc 33, engagement 45, penalty 60) ; l'écran les lit en entier.

**What to build (écran seulement, `ui/`) :**
1. **Temps morts** lus dans la piste du ballon (`ball_track`, un point par pas) : chaque suite de points « ballon mort » donne un arrêt (début, fin = premier point vivant suivant), de type but, sortie (premier point mort sur une ligne) ou arrêt (faute, hors-jeu, penalty).
2. **But** : le ballon continue sur sa direction d'arrivée (deux derniers points vivants), passe la ligne entre les poteaux et va jusqu'au fond du filet (profondeur dessinée, 2 m), à sa vitesse d'arrivée ; il retombe au sol au fond. Le filet ondule **à l'instant où le ballon le touche** et **au point touché** (le creux du fond se place à la hauteur du ballon le long de la ligne), au lieu du milieu à la minute du but.
3. **Sortie** : le ballon continue sur sa direction en ralentissant (décélération constante) de 3 à 5 m selon sa vitesse, puis s'arrête ; il ne saute plus au point de remise sous les yeux.
4. **Saut du temps mort** : après la courte pause (sortie, faute) ou la célébration (but), fondu court ; la lecture repart 1 s avant la reprise du jeu, chronomètre compris (le temps reste compté). Pas de saut pendant un ralenti de but, à cheval sur la mi-temps, ni tant que la reprise n'est pas encore calculée (lecture en direct : saut dès qu'elle l'est). Préférence système « moins d'animations » : saut sans fondu.

**Hors de ce ticket :** moteur (`v2engine/`), durées `DEAD_S` (inchangées : le temps de jeu compté reste le même) ; animation de la célébration elle-même (`v2-mise-en-scene`) ; ballon qui rebondit sur le filet.

**Attributs :** aucun.

**Constantes (proposées le 05/12/2026, acceptées d'avance : règle d'enchaînement autonome du 03/12/2026, valeurs tirées des réponses du propriétaire) :**
- distance après la ligne : **3 m** à 5 m/s ou moins, **5 m** à 20 m/s ou plus, linéaire entre les deux (« 3-5 mètres, c'est bien ») ; bornée par le bord de pelouse dessiné (3 m autour des lignes, `MARGIN` de `V2Pitch`) moins le rayon du ballon : au-delà, le ballon sortirait de l'image ;
- pause avant le saut (sortie, faute) : **2 s** de match (le temps de voir la sortie ou le coup de sifflet) ;
- célébration gardée après un but : **5 s** de match (« quelques secondes ») ; le ralenti du but (lancé 2 s après le but) se joue avant ;
- reprise de la lecture : **1 s** de match avant que la remise soit jouée ;
- fondu : **0,2 s** réelle vers le noir (lecture figée), saut, **0,3 s** réelle de retour (« un fondu très court ») ;
- vitesse de référence d'un ballon trop lent ou sans direction : direction perpendiculaire à la ligne franchie, 4 m/s.

**Blocked by:** aucun. **Bloque :** aucun.

**Status:** livré (05/12/2026), validé expert + QC

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 30 min |
| Développement | 90 min |
| Tests unitaires (`node --test`) | 40 min |
| Intégration et vérifications (build, lint, suite, vérification à l'écran) | 50 min |
| **Total (travail effectif)** | **3 h 30** |

Confiance : moyenne. Hypothèses : fonctions pures dans un nouveau module `utils/v2DeadBall.js`, appelées par `interpolatedTick` (ballon) et `useMatchPlayback` (saut) ; filet : un paramètre de plus à `GoalFrame` ; aucun fichier protégé, aucun changement d'API.
Temps machine, non compté : build et lint de l'UI, `npm test`, suite Python complète (environ 3 min).

## Acceptance criteria

1. But : le ballon affiché atteint le fond du filet (|x − ligne| = 2 m ± 0,05) entre les poteaux, et le filet commence à onduler à l'instant de ce contact (± 0,05 s), creux centré sur le y du ballon.
2. Sortie : distance parcourue après la ligne entre 3 et 5 m (ou le bord visible si plus proche), vitesse décroissante, ballon immobile ensuite jusqu'au saut.
3. Saut : pour un arrêt de durée D (fin connue), la lecture passe de « début + pause » à « fin − 1 s » ; le chronomètre affiché saute d'autant ; aucun saut pendant un ralenti, à travers la mi-temps, ou sans fin connue.
4. Rien ne change dans le score, les buts, les statistiques ni les instants des événements (trace inchangée).
5. `npm test`, `npm run build`, `npm run lint` (0 erreur, 5 avertissements) ; suite Python inchangée (4 123 passés, 5 ignorés, PC).
6. Vérification à l'écran sur un match réel : un but, une sortie, une faute.

## Résultats (05/12/2026, PC)

**Réalisation (écran seulement, aucun fichier protégé, moteur et API inchangés) :**
- `ui/src/utils/v2DeadBall.js` (nouveau) : arrêts lus dans la piste du ballon (`deadSpans`, mémorisés par piste), ballon dessiné au filet ou après la ligne (`deadBallAt`), contact avec le filet (`goalImpacts`), cible du saut (`skipTarget`). Tir en l'air : le moteur arrête le ballon au point où il franchit la ligne, repris comme point d'entrée ; vitesse : la plus grande de l'arrivée et du dernier pas (un ballon frappé depuis le dernier point vivant) ; dans le filet, au plus 2 m de côté (un ballon presque parallèle à la ligne bute sur le filet latéral).
- `trace.js` : `interpolatedTick` dessine ce ballon jusqu'au saut (mort une fois arrêté) ; `v2GoalBall.js` reste le repli d'une trace sans piste.
- `v2NetWave.js`, `V2Pitch.jsx` : ondulation déclenchée au contact, creux du fond au y touché (retourné en 2e période).
- `useMatchPlayback.js`, `MatchScreen.jsx` : saut avec fondu (voile noir sous les bandeaux), lecture figée pendant le fondu vers le noir ; pause pendant un fondu : saut achevé aussitôt.

**Tests :** `v2DeadBall.test.js`, 10 cas (`npm test` : 126 passés, 0 échec ; 115 avant). `npm run build` OK ; `npm run lint` : 0 erreur, 5 avertissements (inchangés). Suite Python : 4 123 passés, 5 ignorés (PC, en parallèle, 2 min 50 ; inchangée, aucun fichier Python touché).

**Match réel (AEK Athens – Al-Ahli, API locale, PC) :** 54 arrêts lus (9 buts, 23 sorties, 22 arrêts de jeu), 53 sauts, 22,9 min de temps mort sautées sur le match ; calcul des arrêts 3,7 ms pour 61 800 points, 0,5 µs par image. Buts : vitesse d'arrivée 20,6 à 30 m/s, contact avec le fond du filet 0,08 à 0,43 s après le dernier point vivant, point touché entre les poteaux. Sorties : 2,7 à 5 m après la ligne (moyenne 3,06 m), dont **13 sur 23 bornées par le bord de pelouse dessiné** (2,7 m : ballons qui sortent presque perpendiculairement à la ligne ou vite derrière le but).

**À l'écran (lecture réelle, ×8, 1 400 × 900) :** trois temps morts sautés en 38 s de lecture (horloge 1:41 → 2:03, 3:43 → 4:05, 5:24 → 5:54), voile du fondu monté à 1 ; ballon arrêté relevé dans le dessin : au fond du filet après le but de la 10e (x = 107 m, ligne à 105), derrière la ligne de but sur deux sorties (x = −2,7 m) ; aucune erreur dans la console. Critère 4 : la trace n'est pas modifiée (aucun fichier moteur ni API touché).

**Point ouvert pour le propriétaire :** la pelouse dessinée ne dépasse les lignes que de 3 m (`MARGIN`, validé le 18/11/2026, 6 m avant) ; au-delà, le ballon sortirait de l'image. La plupart des sorties s'arrêtent donc à 2,7 m au lieu de 3 à 5 m. Pour avoir les 3 à 5 m partout, il faudrait élargir le bord de pelouse (ticket de suivi possible).

**À vérifier à l'écran par le propriétaire :** lisibilité du fondu (0,5 s) aux vitesses ×1 et ×32 ; ballon dans le filet pendant le ralenti du but.

**Corrections après le passage 1 de l'expert (05/12/2026) :**
- A1 (bloquant) : le ballon dessiné restait jusqu'à `skipAt` seulement ; pendant le fondu vers le noir (lecture figée après `skipAt`), l'écran remontrait le ballon du moteur au point de remise. `deadBallAt` dessine désormais le ballon jusqu'à la reprise de la lecture (`end` − 1 s ; l'infini tant que la reprise n'est pas calculée). Tests : ballon immobile après la ligne et au fond du filet à `skipAt` + ε, piste du moteur à la reprise. À l'écran (×8, match réel, nouvelle trace) : déplacement du ballon pendant le fondu vers le noir 0 m (5 images), aucune erreur dans la console.
- A3 (facultatif, appliqué) : pas de saut entre un but atteint et le lancement de son ralenti (`useMatchPlayback`).
- A2 (réserve) : sorties bornées par le bord de pelouse dessiné ; décision du propriétaire en attente (ticket de suivi possible), déjà au « Point ouvert ».
- `npm test` 126 passés, 0 échec ; build OK ; lint 0 erreur, 5 avertissements. Suite Python non relancée : aucun fichier Python touché depuis (4 123 passés, 5 ignorés).

## Comments

- 05/12/2026, passage 2 : expert APPROVED_WITH_RESERVATIONS (A2 réserve : sorties bornées à 2,7 m par le bord de pelouse dessiné ; A3 facultatif, non appliqué : un ballon qui sort derrière la ligne de but près d'un poteau, en rentrant vers le but, peut traverser le filet latéral dessiné), QC VALIDÉ. Rapport reconfirmé sur le seul code (8 fichiers `ui/`, empreinte `0695da41…`), le ticket et le plan étant mis à jour après la clôture. Réserve A2 acceptée par le propriétaire le 05/12/2026 : « J'accepte ». Clôture VALIDÉ.
- 05/12/2026, passage 1 : expert REJECTED (A1 bloquant : ballon au point de remise pendant le fondu ; A2 réserve : sorties bornées à 2,7 m ; A3 facultatif : garde du ralenti), QC VALIDÉ ; clôture REFUSÉ. A1 et A3 corrigés, voir ci-dessus.
