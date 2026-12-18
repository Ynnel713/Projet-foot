# ATT-01c: Visibilité d'un écart de 10 points (70 contre 80)

**Status:** livré (18/12/2026), validé expert + QC. Créé le 18/12/2026 (DEC-124) ; section « Outillage et méthode ».

**What to build :** répondre à « 10 points d'écart sont-ils visibles ? » : même protocole et mêmes métriques qu'ATT-01 (DEC-115), toute l'équipe à 80 contre toute l'équipe à 70, 5 + 5 matchs (graines d'affiche 306 à 310, chacune jouée deux fois rôles inversés ; indices fixés au lancement). Critère : au moins un attribut passe le test 70 contre 80. Attributs testés fixés au lancement, avant la série.

**Classification :** mesure seule (aucun code moteur).

## Protocole déclaré au lancement, avant la série (18/12/2026)

- **Série** : `.scratch/methode/mesures/att01c_serie.py`, copie de `att01b_serie.py` (seuls changent les niveaux, 80 contre 70, la liste d'attributs et les indices) ; indices **612 à 621** (affiches 306 à 310, `match // 2`, chacune jouée deux fois rôles inversés) ; 10 matchs par attribut, PC, 18 processus.
- **Attributs testés (4)**, avec les métriques d'ATT-01 (DEC-115) et le même sens attendu : Aggression (fautes, +), Tackling (tacles gagnés, +), Decisions (écart au meilleur choix, −), Anticipation (interceptions, +). Ce sont les quatre dont l'effet est établi entre 60 et 85 à ATT-01b (visibles ou sens établi).
- **Écartés, avec raison** : First Touch (au plafond à 70 comme à 80 sans pression, DIST-01 : un « invisible » serait attendu par construction) ; Passing et Long Shots (non établis à 25 points d'écart à ATT-01b, demi-IC relatif attendu à 10 matchs de 18 % et 75 %, au-delà de la bande d'équivalence : aucune conclusion possible).
- **Classement** (lecture `att01c_analyse.py`, copie de celle d'ATT-01b) : `visible` = IC 95 % de l'écart apparié (Student, 9 ddl) excluant 0 dans le sens attendu **et** écart relatif ≥ 15 % ; `invisible` (réserve A1, « Accepter A1 ») = IC 95 % de l'écart relatif (IC de l'écart rapporté au niveau moyen des deux équipes) entièrement dans ] −15 % ; +15 % [ ; `rouge` = IC excluant 0 dans le mauvais sens ; `jaune` sinon (un jaune ne compte jamais comme invisible).
- **Puissance** (dispersion d'ATT-01b, effet supposé proportionnel à l'écart de notes, 10/25) : Decisions écart relatif attendu −20 %, demi-IC 7 % (mesurable) ; Aggression +36 %, demi-IC 33 % (à la limite) ; Tackling +30 %, demi-IC 58 % (insuffisante) ; Anticipation +5 %, demi-IC 5 % (`visible` inatteignable, `invisible` atteignable). Pour Aggression et Tackling, `invisible` est inatteignable à 10 matchs : extension seulement sur accord du propriétaire (réserve A1).
- **Critère du ticket** : au moins un attribut `visible` à 80 contre 70.
- **Critère d'arrêt** : série jouée et les 4 attributs classés ; aucun correctif.
- **Hypothèse actionnable (DEC-108)** : positif (au moins un `visible`) → clôture, résultat versé à la lecture de SCURVE-01 par le propriétaire ; négatif (aucun `visible` et au moins un `invisible`) → clôture en dette nommée (10 points invisibles), argument pour une pente plus forte à SCURVE-01 ; ambigu (aucun `visible`, aucun `invisible`) → extension de la série proposée au propriétaire.
- **Témoins** (jamais critères) : passes, tirs, buts sur tir par équipe.

**Blocked by :** `DIST-01`. **Bloque :** `SCURVE-01` (lecture du propriétaire).

**Écart à la demande (tranché le 18/12/2026, DEC-124) :** ATT-01 est clos et `ATT-01b` déjà pris (60 contre 85) : lot séparé, ATT-01 inchangé à 3 h.

## Résultat (18/12/2026, PC, 40 matchs, 18 processus, 6,6 min)

Tableau 4 de `docs/ATTRIBUTS_VISIBLES.md` (série `att01c-serie.jsonl`, lecture `att01c-analyse.txt`, protocole inchangé après lecture, aucun forçage inopérant). **Positif** : Aggression **visible** (fautes +30 %, IC relatif [+12 % ; +47 %]) et Decisions **visible** (écart au meilleur choix −23 %, [−34 % ; −12 %]) ; Tackling **jaune** (+24 %, [−19 % ; +68 %], non concluant faute de puissance, prévu) ; Anticipation **invisible** au seuil de 15 % sur la métrique déclarée (+6,2 %, [−0,6 % ; +13,0 %]) ; effet établi, mais la lecture A3 par passe adverse (+12,6 %, IC relatif ≈ [+7 % ; +18 %]) n'établit pas l'équivalence sous 15 %. Écarts compatibles avec une croissance proportionnelle à la note entre 60 et 85 (10/25 de 60 → 85), sans distinguer une loi linéaire d'une courbe en S (10 matchs, affiches différentes d'ATT-01b). Suite selon l'hypothèse : clôture, résultat versé à la lecture de SCURVE-01 par le propriétaire ; aucun ticket, aucune dette. Témoins (passes, tirs, buts sur tir) relevés, jamais critères.

**Durée réelle :** environ 1 h 20 de travail effectif (estimation 1 h, écart + 33 % : deux réserves de l'expert, second passage, et correction d'une ligne du registre des estimations laissée incomplète par DIST-01) ; temps machine 6,6 min de série, plus la suite de tests.

## Estimation

**1 h** (protocole 15 min, série et lecture 20 min, document 10 min, clôture 15 min). Confiance : moyenne. Temps machine à part : environ 10 min par attribut à 18 processus.

## Comments

- 18/12/2026, clôture de l'ajout à la feuille de route (`projet/roadmap-mapping-attribut-effet`) : réserve A1 de l'expert acceptée par le propriétaire le 18/12/2026 : « Accepter A1 ». Condition à écrire au lancement, avant la série, dans le protocole déclaré : « invisible » exige un IC 95 % de l'écart relatif entièrement sous 15 % en valeur absolue (critère d'équivalence) ; un `jaune` ne compte pas comme « invisible » ; si la puissance calculée sur la dispersion d'ATT-01b est insuffisante, extension de la série au-delà de 5 + 5 matchs sur accord du propriétaire.
- 18/12/2026, clôture, passage 1 : expert **APPROVED_WITH_RESERVATIONS** (empreinte 65588817) ; QC **VALIDÉ**. Réserve A1 (linéarité affirmée plus fortement que les données ne le permettent) et réserve A2 (lecture A3 d'Anticipation présentée « sous 15 % » alors que son IC relatif va d'environ +7 % à +18 %) acceptées par le propriétaire le 18/12/2026 : « Accepter A1 et A2 ». Formulations corrigées dans le tableau 4 de `docs/ATTRIBUTS_VISIBLES.md`, `docs/NEXT_ACTIONS.md` et la section Résultat ; amélioration facultative A3 (registre des estimations hors FICHIERS, suivi documentaire) sans suite.
- 18/12/2026, clôture, passage 2 : expert **APPROVED** (empreinte 8678aeee) ; QC **VALIDÉ** ; clôture **VALIDÉ**. Réserves A1 et A2 levées par les corrections ; amélioration facultative (registre des estimations hors FICHIERS) : suivi documentaire, ligne ATT-01c ajoutée. Suite PC 4 523 passés, 5 ignorés.
