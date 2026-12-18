# ATT-01b: Visibilité des 7 attributs visibles dans la plage réelle 60 → 85

**Status:** livré (18/12/2026), validé expert + QC ; section « Outillage et méthode » ; créé à son lancement (DEC-116, DEC-108).

**Dérogation :** DEC-119, décision du propriétaire du 18/12/2026 : « ATT-01b exécuté avant POOL-01 et CAL-01, mesure seule, 60→85 sur les 7 attributs visibles » ; valable pour ce seul ticket ; POOL-01 attend toujours `L142`.

**Document :** `docs/ATTRIBUTS_VISIBLES.md` (dette D-28).

**What to build :** même protocole qu'ATT-01 (DEC-115), équipe entière à 85 contre équipe entière à 60, sur les 7 attributs `visible` d'ATT-01 : Aggression, First Touch, Tackling, Long Shots, Decisions, Passing, Anticipation.

**Classification :** mesure seule (aucun code moteur).

**Blocked by :** aucun (dérogation DEC-119).

## Estimation

**1 h** (tableau des lots, DEC-116) : protocole et critères 15 min, pilote et lecture 15 min, document 15 min, clôture 15 min. Confiance : moyenne. Temps machine à part : 70 matchs, environ 11 min à 18 processus (ATT-01 : 160 matchs en 23 min).

## Protocole déclaré avant la série (18/12/2026)

- **Série :** pour chacun des 7 attributs, toute l'équipe à 85 contre toute l'équipe à 60 (`scripts.measure_v2.run`, `levels=(85, 60)`), indices 602 à 611 (mêmes affiches qu'ATT-01 : graines d'affiche 301 à 305, chacune jouée deux fois rôles inversés), soit 70 matchs ; PC, 18 processus ; pilote `.scratch/methode/mesures/att01b_serie.py`, lecture `.scratch/methode/mesures/att01b_analyse.py`.
- **Métriques et calcul :** ceux d'ATT-01, inchangés, pour que les deux audits se comparent : Passing, part de passes perdues (1 − passes réussies), qui ne compte en fait que les passes interceptées (remarque A1 de l'expert d'ATT-01, nommée ainsi au rapport) ; First Touch, contrôles ratés par passe réussie ; Tackling, tacles gagnés ; Aggression, fautes ; Decisions, écart au meilleur choix (moyenne) ; Anticipation, interceptions ; Long Shots, part des tirs hors surface. Écart apparié haut − bas sur 10 matchs, IC 95 % Student (9 degrés de liberté), écart relatif = moyenne des écarts / moyenne de (haut + bas) / 2.
- **Classement (avant lecture, inchangé) :** `visible à 60 → 85` si |écart relatif| ≥ 15 % et IC qui exclut 0 dans le sens attendu ; `rouge` si l'IC exclut 0 dans le sens contraire ; `jaune` sinon (« sens établi » si l'IC exclut 0 dans le bon sens sous 15 %).
- **Lectures secondaires (publiées, sans effet sur le classement) :** A2, IC sur les 5 moyennes par affiche (Student, 4 degrés de liberté) ; A3, Anticipation en interceptions par passe adverse.
- **Critère d'arrêt :** forçage inopérant sur un attribut (les deux matchs d'une affiche identiques sur tout le relevé par équipe, pour les 5 affiches), arrêt et retour au propriétaire ; série incomplète relancée une fois, puis arrêt ; aucun attribut reclassé après lecture.
- **Hypothèse et suite écrites avant :** négatif (un ou plusieurs attributs sous 15 % ou `jaune`) : notés « visible à l'extrême seulement » dans `docs/ATTRIBUTS_VISIBLES.md`, D-28 gardée ouverte pour eux seuls, lot porteur premier VIS-xx, aucun ticket ; positif (les 7 `visible à 60 → 85`) : D-28 close ; `rouge` : dette nommée, aucun correctif dans ce lot.
- **Témoins (jamais critères) :** passes, tirs, buts sur tir par équipe.

## Acceptance criteria

- [x] Série jouée (70 matchs) et lue selon le protocole ci-dessus — PC, 18 processus, 10,1 min ; aucun forçage inopérant, série complète
- [x] `docs/ATTRIBUTS_VISIBLES.md` complété (tableau 3) et D-28 mise à jour
- [x] Aucun fichier de `v2engine/` modifié

## Comments

- 18/12/2026, Claude : créé et lancé sur dérogation du propriétaire (DEC-119) ; protocole et critère d'arrêt déclarés ci-dessus avant la série.
- 18/12/2026, Claude : série jouée (`.scratch/methode/mesures/att01b-serie.jsonl`, `att01b-analyse.txt`) ; lecture vérifiée en rejouant `att01b_analyse.py` sur la série d'ATT-01 (tableau d'ATT-01 retrouvé, IC A2 de Passing [−0,049 ; −0,013] et A3 +36 % cités par son expert). Résultat : Aggression, Tackling, Decisions visibles à 60 → 85 ; First Touch, Long Shots, Passing jaunes ; Anticipation jaune, sens établi ; D-28 gardée ouverte pour ces quatre ; aucun ticket, aucun correctif.
- 18/12/2026, clôture passage 1 : QC VALIDÉ ; expert APPROVED_WITH_RESERVATIONS, réserve A1 (la Lecture du tableau 3 affirmait un effet logé sous 60 pour First Touch et Long Shots, non démontré : non concluant faute de puissance) ; réserve acceptée par le propriétaire le 18/12/2026 : « Accepter A1 » ; paragraphe Lecture de `docs/ATTRIBUTS_VISIBLES.md` corrigé (effet faible établi : Anticipation, Passing ; non concluant : First Touch, Long Shots). A2 facultatif (libellé `<lambda>` du tableau brut) non repris. Nouveau passage de l'expert sur la correction.
- 18/12/2026, clôture (passage 2) : expert APPROVED ; QC VALIDÉ ; clôture VALIDÉ. Remarques facultatives non reprises : libellés abrégés « à l'extrême seulement » dans la Suite, `NEXT_ACTIONS.md` et D-28 (le paragraphe Lecture fait foi) ; Passing « établi » sur la seule base de l'IC A2. Durée réelle : environ 1 h 10 de travail effectif pour 1 h estimée (+ 17 %, sous 30 %) ; machine : 10 min de série.
