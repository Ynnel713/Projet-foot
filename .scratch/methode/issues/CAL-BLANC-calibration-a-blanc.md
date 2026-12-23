# CAL-BLANC: Calibration à blanc

**Status:** à faire (24/12/2026, DEC-261) ; section « Outillage et méthode » ; copie jetable, aucun réglage gardé.

**What to build :** une réponse écrite à une question : avec les leviers qui existent aujourd'hui, peut-on approcher **4,5 puis 2,7 buts par match**, par lesquels, et les attributs restent-ils visibles ? Les essais se font dans une copie du moteur hors du dépôt, effacée à la fin.

**Classification :** mesure seule ; aucun fichier de `v2engine/` modifié dans le dépôt. **Critère d'arrêt :** environ 3 h, ou 4,5 buts jamais approchés après les leviers de la liste : réponse « non atteint, levier manquant ».

## Contrat (écrit avant tout essai)

- **Leviers** : valeurs continues déjà présentes dans le moteur, listées ci-dessous avant le premier essai ; ni règle nouvelle, ni seuil. Chacun est essayé seul, puis les plus efficaces ensemble.
- **Liste des leviers (écrite le 24/12/2026, avant le premier essai)**, un seul essai par levier, valeur choisie large pour voir une direction :

| Levier | Valeur du moteur → essai | Ce que verrait le spectateur |
|---|---|---|
| conduite | garder le ballon au contact, `_KEEP_BALL` 0,83 → 0,70 | le porteur perd plus souvent le ballon quand on le serre |
| lecture | lire la passe adverse, `_READ_PASS` 0,40 → 0,60 | plus de passes coupées |
| marquage | distance au joueur marqué, `_MARKING_M` 2,5 → 1,5 m | des attaquants moins libres |
| ligne | hauteur de la dernière ligne, `LINE_HEIGHT_M` 35 → 28 m | moins d'espace dans le dos |
| appels | appels en profondeur, `_DEPTH_RUN` 0,35 → 0,15 | moins de courses dans le dos |
| contre | tir contré par un défenseur sur la trajectoire, `BLOCK_CHANCE` 0,6 → 0,9 | plus de tirs contrés |
| dispersion | imprécision du tir, `SHOT_ERROR_SIGMA_RAD` 0,18 → 0,25 | plus de tirs à côté |
| gêne | effet du défenseur sur le tir, `SHOT_ERROR_PRESSURE_GAIN` 1 → 2 | tir plus raté quand on est serré |
| gardien | réaction, `KEEPER_REACTION_S` 0,30 → 0,22 s | plus d'arrêts |

- **Combinaison** : les leviers dont l'écart apparié est négatif, du plus fort au plus faible, ajoutés ensemble : les trois premiers, puis tous ; au plus trois combinaisons.
- **Protocole** : 20 matchs, graines 1 à 20, PC, comparés graine par graine au moteur d'aujourd'hui ; combinaison retenue rejouée sur 79 matchs, graines 21 à 99. Moteur de base : série existante `L57b-apres2-100.json` (même moteur ; match d'essai identique).
- **Lecture** (corrigée le 24/12/2026 avant la série ; seul un contrôle technique d'un match par levier, graine 1, avait été joué, aucun choix n'en a été tiré ; réserve A5 de l'expert : l'ancienne règle, « l'intervalle contient la cible », pouvait être remplie sans aucun réglage) : une cible est **atteinte** si la baisse appariée est démontrée (intervalle à 95 % sous 0) et si la moyenne est au plus égale à la cible ; **établie** si la borne haute de l'intervalle l'est aussi ; sinon **non atteinte**. À 20 matchs, l'intervalle vaut environ ± 1,0 but (± 19 %) : une direction seulement ; à 79 matchs, environ ± 0,5 but.
- **Moteur de base sur les graines 1 à 99** : environ 5,4 buts par match, donc au-dessus des deux cibles.
- **Prix payé** : tirs, tirs cadrés, passes réussies, centres, corners et face-à-face rapportés à côté (`docs/SANITY_BAND.md`).
- **Attributs** : sur la combinaison retenue, Aggression, Tackling et Decisions (visibles aujourd'hui entre 60 et 85), équipe à 85 contre équipe à 60, 20 matchs par attribut ; Finishing en information (aucun effet établi aujourd'hui, D-27) ; « reste visible » : intervalle hors de 0 dans le bon sens et écart d'au moins 15 %.
- **Issues** : positif : leviers cités à `L80` à `L82` ; négatif : dette nommée avec le levier manquant, avant la phase 5 ; ambigu : la réponse dit ce qui manque. Dans tous les cas, aucune valeur trouvée ici n'est reprise.

## Estimation

3 h (choix des leviers 40 min, essais et lecture 1 h 20, attributs 20 min, réponse et clôture 40 min). Confiance : faible. Temps machine : environ 1 h 30 (18 matchs à la fois ≈ 2 min 30).

## Acceptance criteria

- [ ] Liste des leviers écrite avant le premier essai
- [ ] Réponse écrite aux trois questions, avec intervalles
- [ ] Copie effacée, `git diff` vide sur `v2engine/`

## Comments

- 24/12/2026, Claude : créé (DEC-261).
