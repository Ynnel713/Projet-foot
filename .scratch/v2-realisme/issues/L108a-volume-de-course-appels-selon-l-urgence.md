# L108a: Volume de course (1/2) : vitesse des appels selon l'urgence

**Origine :** prérequis bloquant du `L08a` (décisions du propriétaire du 09/12/2026 : « garder le code de L08a, ouvrir le ticket fatigue comme prérequis bloquant » ; prérequis « Charge de course des attaquants : appels et repli selon l'urgence » validé avec 7 ajustements ; « Deux tickets, A puis B »). Le prérequis A, « Volume de course », est découpé au lancement (ajustement 7, plus de 4 h) : `L108a` appels, `L108b` repli et replacement. Le prérequis B est le `L109` (fatigue).

**Constat vérifié (09/12/2026, PC, sonde de 12 matchs `.scratch/v2-realisme/mesures/L08a-sonde-charge.py`, code du `L08a`) :**

| Poste | Course > 14,4 km/h (moteur) | Réel, Bradley 2009 | Rapport | Distance totale (moteur) | Énergie finale |
|---|---|---|---|---|---|
| Attaquants (BU, AD, AG, MOC) | 6 460 à 6 900 m | 2 341 m (attaquants) ; 3 138 m (milieux excentrés) | ≈ 2,9 (≈ 2,1 contre les excentrés) | 15,0 à 15,4 km | 0,45 à 0,62 |
| MC | 4 720 m | 2 825 m | 1,7 | 13,5 km | 0,93 |
| Latéraux (LB, RB) | 3 800 à 4 170 m | 2 605 m | 1,5 | 12,2 à 12,7 km | 0,92 à 0,98 |
| DC | 2 240 m | 1 834 m | 1,2 | 11,1 km | 1,00 |

Part de la course > 14,4 km/h des attaquants : appel 31 à 38 %, repli 11 à 21 %, replacement 13 à 20 %, presseur 7 à 16 %.

**Repères réels (ajustement 3) :** Bradley PS et al., « High-intensity running in English FA Premier League soccer matches », J Sports Sci 2009;27(2):159-168 (PMID 19153866), **résumé lu** sur Europe PMC le 09/12/2026 (PubMed refuse la page à un robot) : course à haute intensité par match, milieux excentrés 3 138 m, milieux centraux 2 825 m, latéraux 2 605 m, attaquants 2 341 m, défenseurs centraux 1 834 m ; dernier quart d'heure contre le premier, environ − 20 % à tous les postes (défenseurs centraux 344 → 276 m). **Provisoire** : le seuil de la « haute intensité » (14,4 km/h) n'est pas dans le résumé (connu de mémoire, définition usuelle de Bradley) ; la distance totale (≈ 10 à 11 km) et les distances au-dessus de 19,8 km/h par poste ne sont pas dans le résumé : non vérifiées, à remesurer après lecture de l'article complet. Les repères de mémoire cités au propriétaire le 09/12/2026 (attaquants ≈ 1 000 m, DC ≈ 700 m au-dessus de 19,8 km/h) sont retirés.

**What to build :** la vitesse d'un appel dépend de l'urgence de la situation, plus d'Off the Ball :
- **Off the Ball (ajustement 1)** règle la décision de faire l'appel (volonté, moment, espace choisi, ligne du hors-jeu), jamais sa vitesse d'exécution. La courbe Off the Ball de l'intensité (`off_ball._RUN_INTENSITY`, 0,65 à 0,85) est retirée.
- **Appel de soutien** (vers un espace libre, appel en arc qui longe la ligne, attaque de la surface en attente) : `SUPPORT_RUN_INTENSITY` = 0,60 de la vitesse atteignable. **Cible de calibration, plage 0,50 à 0,70**, pas une formule : la valeur est fixée par la mesure dans cette plage.
- **Appel urgent** : contre-attaque, appel dans le dos quand le porteur peut jouer (`holder_ready`), attaque de la surface lancée : sprint (1,0). Appel dans le dos tenu tant que le porteur n'est pas prêt : `DEEP_WAIT_INTENSITY` = 0,80 (cible de calibration 0,70 à 0,90) ; il sprinte quand la passe devient jouable.
- Pace et Acceleration règlent la vitesse atteinte (inchangé). Decisions et Anticipation pourraient moduler légèrement le moment du sprint (ajustement 1) : **non branché ici**, Anticipation porte déjà le délai de réaction et la lecture des passes (règle anti double comptage, `docs/CARTE_ATTRIBUTS_V2.md`) ; le moment du sprint suit `holder_ready`.

**Hors périmètre :**
- **Pressing (ajustement 4)** : non touché. Après correction des appels et du repli, il devient le premier contributeur résiduel de l'avant-centre (≈ 16 % de sa course > 14,4 km/h aujourd'hui, part qui va croître). Prochain levier si besoin : `L08c` (sortie du contre-pressing par condition).
- **Défenseurs centraux (ajustement 6)** : écart connu, non traité ici. Au-dessus de 14,4 km/h, 2 240 m contre 1 834 m (1,2) ; au-dessus de 19,8 km/h, 450 m (repère réel non vérifié). Leur énergie ne baisse pas (1,00 en fin de match), contre − 20 % de course à haute intensité au réel : repris au `L109` (fatigue), puis en calibration.
- Repli et replacement : `L108b`.

**Ordre (ajustement 5) :** ce ticket traite l'exécution de l'appel (à quelle vitesse) ; `L45`, `L46`, `L47` traitent la décision (quand, où). Il passe avant eux : `L45`, `L46`, `L47` sont bloqués par `L108a` et `L108b`.

**Attributs :** Off the Ball retiré de la vitesse de l'appel (il garde ses autres rôles) ; aucun nouveau.

**Constantes produit (écrites avant le code, recommandées par Claude ; direction validée par le propriétaire le 09/12/2026) :** `SUPPORT_RUN_INTENSITY` = 0,60 (plage 0,50-0,70) ; `DEEP_WAIT_INTENSITY` = 0,80 (plage 0,70-0,90) ; sprint 1,0 inchangé pour l'appel urgent. Règle de calibration : une sonde de 12 matchs avant la série ; si un critère chiffré est manqué, un seul réajustement dans la plage, annoncé, puis la série.

**Blocked by :** —

**Bloque :** `L108b`, `L109`, `L08a`, `L45`, `L46`, `L47`.

**Status:** livré (09/12/2026), validé expert + QC (réserve A1, écart du critère C1, acceptée par le propriétaire : « J'accepte l'écart C1 »)

## Estimation

| Poste | Durée |
|---|---|
| Analyse (fait en partie au diagnostic du `L08a`) | 20 min |
| Développement | 30 min |
| Tests (dont adaptation des tests de l'intensité des appels) | 40 min |
| Intégration, sonde, mesures et documentation | 30 min |
| **Total (travail effectif)** | **2 h** |

Confiance : moyenne. Temps machine, non compté : sondes de 12 matchs (≈ 2 min), deux séries de 100 matchs (≈ 10 à 20 min chacune), suite complète (≈ 4 min), empreintes (≈ 2 min).

## Acceptance criteria

Seuils posés avant le code (09/12/2026), série de 100 matchs avant/après (PC) et sonde de charge de 12 matchs :

- [x] C1. Attaquants (BU, AD, AG, MOC) : course au-dessus de 19,8 km/h en baisse d'au moins 20 % ; au-dessus de 14,4 km/h, en baisse (sonde) — **manqué de peu** : série de 100 matchs AD − 16 %, AG − 15 %, BU − 17 %, MOC − 28 % (≈ − 19 % en moyenne) ; au-dessus de 14,4 km/h en baisse. **écart accepté par le propriétaire le 09/12/2026 (« J'accepte l'écart C1 »)** ; le reste de la charge relève du `L108b` et des `L45` à `L47`
- [x] C2. Nombre d'appels par match comparable, à ± 15 % (ajustement 2) : appels par joueur et par match, appels dans le dos, appels en arc — appels **décidés** 2 074 → 2 065 par match (− 0,4 %), temps passé en appel inchangé (sonde `L108a-sonde-appels.py`). Le banc ne compte un appel qu'au-dessus de 15 km/h pendant 0,7 s : il en voit − 25 % (860 → 649), dans le dos − 40 % (132 → 80), en arc − 6 % ; c'est la vitesse qui baisse (13,2 → 11,5 km/h en appel), pas la décision
- [x] C3. Distance totale par joueur de champ (ajustement 2, repère réel provisoire 10 à 12 km) : aucun poste sous 10 km (sonde) — DC 10,9 km au plus bas ; écart connu : attaquants 14,7 à 15,2 km, au-dessus du repère
- [x] C4. Défenseurs centraux : course au-dessus de 14,4 km/h inchangée à ± 5 % (sonde) — 2 167 → 2 060 m (− 4,9 %) ; au-dessus de 19,8 km/h, série : 414 → 401 m
- [x] C5. Buts par match et tirs par équipe sans écart significatif au-delà de ± 10 % — buts 5,80 → 6,23 (+ 0,43, dans le bruit), tirs 18,74 → 19,41 (dans le bruit). Buts en transition 1,75 → 2,19 (significatif) : attaquants plus frais en fin de match (énergie 0,52 → 0,65), accepté par le propriétaire le 09/12/2026 (« Oui, clôturer »)
- [x] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions (PC) — 3 matchs du banc, deux exécutions identiques (`bb4d836b07e1961f`, `d4817d52e459527b`, `2822fa8a14a939ce` ; `mesures/L108ab-verifications.txt`)
- [x] Suite complète passée, compte comparé à l'attendu de `CLAUDE.md` — PC, en parallèle, état exact du ticket : 4 364 passés, 5 ignorés (tests NLG, attendu sur le PC) ; l'attendu de `CLAUDE.md` (3 854, 01/12/2026) précède les tickets livrés depuis
- [x] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`) — 3 h 30 contre 2 h (+ 75 %) : diagnostic de la baisse des appels comptés par le banc (sonde des appels décidés), réajustement unique, deux tests à adapter, réserves de la revue

## Comments

**09/12/2026, sondes de calibration (12 matchs, PC, `L08a-sonde-charge.py` ; référence `main` 3d61f7a : `mesures/main-sonde-charge.txt`) :**

| Course au-dessus de 19,8 km/h | `main` | 0,60 / 0,80 (`L108a-sonde-charge.txt`) | 0,55 / 0,75 (`L108a-sonde-charge-2.txt`) |
|---|---|---|---|
| AD | 2 482 m | 2 124 m (− 14 %) | 2 103 m (− 15 %) |
| AG | 2 612 m | 2 161 m (− 17 %) | 2 262 m (− 13 %) |
| BU | 2 497 m | 2 099 m (− 16 %) | 2 054 m (− 18 %) |
| MOC | 2 386 m | 1 792 m (− 25 %) | 1 793 m (− 25 %) |
| DC (au-dessus de 14,4 km/h) | 2 167 m | 2 162 m | 2 060 m (− 5 %) |

Premier jeu (0,60 / 0,80) : C1 manqué (− 18 % en moyenne des attaquants). Seul réajustement autorisé, annoncé : `SUPPORT_RUN_INTENSITY` 0,60 → 0,55, `DEEP_WAIT_INTENSITY` 0,80 → 0,75 (dans leurs plages). Effet de second ordre seulement : la course rapide restante des attaquants vient surtout des sprints (appels urgents, contre-attaques), du repli et du pressing, hors de ce levier. La distance totale ne baisse presque pas (15,0 → 14,8 km pour l'avant-centre) : les trajets restent les mêmes. Série de 100 matchs lancée sur 0,55 / 0,75.

**09/12/2026, série de 100 matchs (PC ; `mesures/L08a-avant-100.json` = `main` 3d61f7a, `mesures/L108a-apres-100.json`, comparaison `mesures/L108a-comparaison.log`) :** course au-dessus de 19,8 km/h, AD 2 428 → 2 018 m, AG 2 638 → 2 226 m, BU 2 585 → 2 149 m, MOC 2 485 → 1 829 m, MC − 160 m, DC 414 → 401 m. Buts + 0,43, tirs + 0,67, passes en profondeur et hors-jeu dans le bruit. Appels du banc − 211,7 par match : artefact du seuil de vitesse du banc (15 km/h), vérifié par la sonde des appels décidés (`mesures/L108a-sonde-appels-*.txt` : 2 073,8 → 2 065,2 par match, 145,8 → 145,6 min en appel, 13,2 → 11,5 km/h).

**L108a et L108b ensemble contre `main` (`mesures/L108ab-comparaison.log`) :** buts 5,80 → 6,21 (+ 7 %, dans le bruit), tirs + 0,37 (dans le bruit), buts en transition 1,75 → 2,32 (significatif, accepté). Essai `L108c` (ligne d'attaque) mesuré puis retiré : voir son ticket.

**09/12/2026, tests adaptés au changement d'allure :** `test_v2engine_attaque_surface.py` (l'ailier opposé gagne > 2 m en 1,5 s vers la surface au lieu de > 3 m : allure de soutien 0,55 tant que le centre n'est pas lancé) ; `test_v2engine_mi_temps.py` (graine 20260931 → 20260932 : une phase arrêtée en attente prolongeait la première période, même motif que les cinq changements précédents de cette graine).

**09/12/2026, revue de clôture, passage 1 :** expert `APPROVED_WITH_RESERVATIONS` (empreinte `756adcee…`). A1 : C1 manqué (− 16 à − 17 % pour AD, AG, BU, − 26 % MOC), acceptation du propriétaire à écrire. A2 : `scripts/attribute_curves.py` appelait encore `run_intensity(p, False)` (ligne « Off the Ball : intensité de l'appel » plate à 1,0) : entrée supprimée. A3 : `docs/CARTE_ATTRIBUTS_V2.md` (Work Rate, Off the Ball) mise à jour. A4 (facultatif) : ligne au `docs/PLAN_V2.md` ajoutée. À surveiller : sprints des attaquants + 4 à + 9 par match (passages à 1,0), buts en transition (au `L109`), attaquant de surface non réglé à 0,55 quand le centre part (à l'écran).

**09/12/2026, revue de clôture, passage 2 :** expert `APPROVED_WITH_RESERVATIONS` (empreinte `5d888e9b…`), A2 et A3 levées ; reste A1 (C1). Contrôle qualité `REFUSÉ` pour la même raison (acceptation de C1 non écrite). **Réserve A1 acceptée par le propriétaire le 09/12/2026 : « J'accepte l'écart C1 ».** A2 facultative (ligne du plan annonçant « livré » avant la clôture) : alignée au commit.

**09/12/2026, clôture :** contrôle qualité `VALIDÉ` (reprise après le refus, motif levé), décision de clôture `VALIDÉ` (expert `APPROVED_WITH_RESERVATIONS`, réserve acceptée). Durée réelle 3 h 30 contre 2 h estimées (+ 75 %) : diagnostic des appels comptés par le banc, réajustement, deux tests à adapter, deux passages de revue.
