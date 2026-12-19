# ATT-01: Cibles d'effet visible par attribut

**Status:** livré (18/12/2026), validé expert + QC ; section « Outillage et méthode » ; créé par la revue de la feuille de route, partie 2 (DEC-094).

**Document :** `docs/ATTRIBUTS_VISIBLES.md`.

**What to build :** Audit de visibilité des attributs branchés : attribut à 20 puis à 80, 5 matchs appariés (graines 301 à 305), métrique du comportement branché, candidat visible au-delà de 15 % d'écart.

**Classification :** mesure seule (aucun code moteur). **Critère d'arrêt :** à poser au lancement, avant la série.

**Blocked by :** aucun.

## Protocole déclaré avant la série (17/12/2026, DEC-115)

**Classification :** mesure seule (aucun code moteur). **Critère d'arrêt** (avis de Fred, niveau 3, option du propriétaire « Équipe entière, comme Fred ») : arrêt et retour au propriétaire si moins de 2 des 3 témoins (Passing, Tackling, Flair) ont un IC 95 % qui exclut 0 dans le bon sens ; si plus de 2 attributs ont un forçage inopérant (les deux matchs d'une même affiche, rôles inversés, identiques sur toutes les métriques, pour les 5 affiches) ; si la série s'arrête deux fois. Aucun attribut n'est reclassé après lecture des résultats.

**Série :** toute l'équipe à 80 contre toute l'équipe à 20 (`scripts.measure_v2.run`, `--niveaux 80 20`), indices 602 à 611 (graines d'affiche 301 à 305, chacune jouée deux fois rôles inversés), PC, 18 processus, pilote `.scratch/methode/mesures/att01_serie.py` (le banc `bench_series` ne garde pas les compteurs par équipe de `profile_tally`, dictionnaire imbriqué écarté par `_numeric`).

**Calcul :** par match, la métrique de l'équipe haute et celle de l'équipe basse ; écart apparié haut − bas sur les 10 matchs, IC 95 % Student (9 degrés de liberté) ; écart relatif = moyenne des écarts / moyenne de (haut + bas) / 2. `visible` : |écart relatif| ≥ 15 % et IC qui exclut 0 dans le sens attendu ; `rouge` : IC qui exclut 0 dans le sens contraire ; `jaune` : sinon ; `non mesuré` : forçage inopérant ou métrique absente.

| Attribut | Métrique (par équipe et par match) | Sens attendu (haut par rapport à bas) |
|---|---|---|
| Passing | part de passes perdues (1 − passes réussies) | plus faible |
| First Touch | contrôles ratés / passes réussies de l'équipe | plus faible |
| Dribbling | pertes en conduite | plus faible |
| Flair | gestes du duel | plus élevé |
| Tackling | tacles gagnés | plus élevé |
| Aggression | fautes | plus élevé |
| Decisions | écart au meilleur choix (moyenne) | plus faible |
| Vision | écart au meilleur choix (moyenne) | plus faible |
| Anticipation | interceptions | plus élevé |
| Finishing | buts sur tir / somme de la qualité des tirs (buts rapportés à l'xG) | plus élevé |
| Long Shots | part des tirs hors surface | plus élevé |
| Work Rate | temps de pressing par match (s) | plus élevé |
| Off the Ball | appels par joueur (ajout : métrique par équipe trouvée au rapport du banc après l'avis de Fred) | plus élevé |
| Reflexes, One on Ones, Handling | buts encaissés / qualité des tirs concédés (xG concédé) | plus faible |

**Non mesurés (métrique absente ou forçage inopérant), une dette :** Pace, Acceleration, Agility, Balance, Strength, Jumping Reach, Stamina, Teamwork, Positioning, Marking, Composure, Technique, Crossing, Kicking, Throwing, Rushing Out (Tendency), Eccentricity, Taille (forçage inopérant : `height_m`).

**Témoins (jamais critères) :** passes, tirs, buts sur tir par équipe.

## Estimation

**3 h** (décision du propriétaire du 17/12/2026). Confiance : moyenne. Temps machine à part.

## Acceptance criteria

- [x] Tableau 1 rempli pour chaque attribut branché (34 : 7 `visible`, 1 `rouge`, 8 `jaune`, 18 `non mesuré`)
- [x] Tableau 2 (les 7 `visible` : moins de dix attributs mesurés le sont) préparé pour la note du propriétaire au premier VIS-xx
- [x] Attributs jaunes ou rouges listés pour la partie 3 (ticket ou dette) : dettes D-26 (rouge), D-27 (jaunes), D-25 (non mesurés), D-28 (plage réelle des visibles)
- [x] Aucun fichier de `v2engine/` modifié

## Comments

- 17/12/2026, Claude : créé à la revue de la feuille de route, partie 2 (DEC-094).
- 17/12/2026, Claude : lot lancé (« lance att-01 ») ; estimation 3 h, confiance moyenne, plus environ 40 min de machine. Avis de Fred (niveau 3) : équipe entière, métriques par action, non mesurés en une dette ; décision du propriétaire « Équipe entière, comme Fred » (DEC-115) ; protocole, métriques et critère d'arrêt déclarés ci-dessus avant la série.
- 17/12/2026, Claude : série jouée (PC, 160 matchs, 18 processus, 23 min ; `.scratch/methode/mesures/att01-serie.jsonl`, `att01-analyse.txt`). Critère d'arrêt non atteint : témoins Passing et Tackling significatifs dans le bon sens, Flair non (2 sur 3) ; aucun forçage inopérant ; série complète. Résultat : 7 `visible` (Aggression, First Touch, Tackling, Long Shots, Decisions, Passing, Anticipation), 1 `rouge` (Vision, écart au meilleur choix plus élevé à 80 : hypothèse de métrique non vérifiée), 8 `jaune`, 18 `non mesuré` ; dettes D-25 (non mesurés), D-26 (Vision), D-27 (jaunes) ; aucun ticket créé (DEC-108). Document soumis au propriétaire.
- 18/12/2026, Claude : document et dettes acceptés par le propriétaire, avec une réserve inscrite : « Document et D-25 à D-27 acceptés — avec une réserve inscrite dedans. » Le test 20 → 80 mesure l'amplitude maximale, pas l'écart entre deux joueurs ordinaires (notes entre 60 et 90) : phrase en tête de la limite de lecture de `docs/ATTRIBUTS_VISIBLES.md` ; dette D-28 « plage réelle 60 → 85 non testée » (lot porteur premier VIS-xx, sans ticket maintenant) ; lot `ATT-01b` (environ 1 h, 70 matchs, 7 visibles à 60 contre 85) rangé avant VIS-02 dans `docs/NEXT_ACTIONS.md` (DEC-116).
- 18/12/2026, clôture (passage 1) : expert APPROVED (empreinte 8786ea79) ; QC VALIDÉ ; clôture VALIDÉ. Remarques facultatives de l'expert, reportées à `ATT-01b` : A1, la métrique de Passing ne compte que les passes interceptées (écrire « part de passes interceptées » ou déclarer une métrique avec les passes sorties) ; A2, publier aussi l'IC sur les 5 moyennes par affiche (4 degrés de liberté ; Passing reste `visible` ainsi, IC [−0,049 ; −0,013]) ; A3, Anticipation en part d'interceptions par passe adverse (+36 % ainsi). Remarque du QC : témoins de tirs de Finishing à +33 %, au-delà du « ± 30 % » écrit (témoin, sans effet sur un classement). Durée : estimée 3 h, réelle environ 2 h 40 (− 11 %), plus 23 min de machine.
