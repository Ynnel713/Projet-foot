# L177: Diagnostic de visibilité des attributs entre 65 et 80 (SCURVE-01-DIAG)

**Status:** à faire (19/12/2026) ; phase 1, ajouté à la fin, avant la porte 1 (`L142`) (règle 2 du `L136`) ; **mesure seule**, non conditionnel ; créé par l'audit de la feuille de route du 19/12/2026, lot 6 (visibilité des attributs), sur décision écrite du propriétaire du 19/12/2026 (« Créer le diagnostic SCURVE-01-DIAG (3 h, mesure seule, avant L175) […] Phase 1 (avant L142 si possible, sinon immédiatement après L142), 3 h, mesure seule, non conditionnel ») : dérogation à DEC-108 point 1 (règle 3 du `L136`), valable pour ce seul ticket (DEC-150). Nom de travail de l'audit : `SCURVE-01-DIAG`.

**Origine :** décision d'audit du 19/12/2026 (DEC-150) : les écarts de notes doivent se voir sur le terrain, en priorité dans la plage 60–85 où vit la majorité des joueurs (`DIST-01` : P90 entre 65 et 83 pour les 33 notes, `.scratch/v2-realisme/mesures/dist-01.md`) ; moyen retenu : sigmoïde sur le **percentile** de chaque attribut (pas sur la note brute), appliquée une seule fois à l'entrée, courbes locales retirées. Ce diagnostic dit, attribut par attribut, si la courbe est bien la cause avant tout code. Dettes lues : D-25, D-26, D-27, D-28 (`docs/DETTES.md`). Remplace l'activation de `SCURVE-01` (mapping global, non activé, DEC-125, DEC-136).

**Prémisse à vérifier, pas une hypothèse :** `ATT-01c` (70 contre 80, DEC-124) trouve des écarts compatibles avec une croissance proportionnelle à la note entre 60 et 85, sans distinguer une droite d'une courbe en S (tableau 4 de `docs/ATTRIBUTS_VISIBLES.md`) ; `ATT-01b` (60 contre 85) établit déjà Aggression, Tackling et Decisions visibles. La courbe n'est donc pas établie comme cause : c'est l'objet du diagnostic.

**Hypothèse actionnable (écrite avant le lancement, DEC-108 point 3) :** pour une partie des attributs, l'effet existe et va dans le bon sens, mais sa pente est logée hors de 60–85 (saturation, plateau, seuil) ; une transformation d'entrée sur le percentile rendrait l'écart 65 → 80 visible sans changer le comportement à l'extrême.

**Attributs mesurés (19 ; liste de la demande, plus Pace qui porte une cible) :**
- les 7 `visible` d'ATT-01 : Passing, First Touch, Tackling, Aggression, Decisions, Anticipation, Long Shots ;
- les 8 `jaune` (D-27) : Dribbling, Flair, Finishing, Work Rate, Off the Ball, Reflexes, One on Ones, Handling ;
- Vision (`rouge`, D-26) ;
- Teamwork, Positioning (non mesurés, D-25 ; Work Rate figure déjà parmi les jaunes) ;
- Pace (non mesuré, D-25 ; cible écrite ci-dessous).

**Ce que le lot fait (moteur inchangé, aucun fichier de `v2engine/`) :**
1. **Tables de percentiles par attribut**, sans machine, depuis `DIST-01` (moyenne, écart-type, P10 à P90 de la base) : position de 65, 80 et 95 dans chaque distribution. **Population** : tous les joueurs de champ ; les gardiens seuls pour les attributs de gardien ; **jamais de percentile par poste** (une note est une capacité du joueur : un 70 en Tackling tacle pareil, stoppeur ou avant-centre ; un rang par poste serait une exception par poste, donc une rustine).
2. **Forme de chaque courbe lue dans le code**, sans machine : effet calculé à 20, 50, 65, 80 et 99 à partir de la formule de l'attribut (lecture seule, fichier et ligne cités), classée `linéaire`, `saturant`, `seuil` ou `autre`, comme la pré-tâche de `DIST-01`.
3. **Calcul de puissance avant de déclarer les critères** (DEC-148) : dispersion d'`ATT-01b` et d'`ATT-01c`, nombre de matchs nécessaire pour qu'un écart égal à la cible soit établi ; dénominateur de chaque métrique déclaré avant la série. **Critère de lecture** (réserve A3 acceptée) : écart estimé ≥ cible **et** borne basse de l'IC 95 % > 0 dans le bon sens, dénominateur déclaré avant la série ; le calcul de puissance fixe aussi la taille des séries des lots `L178` à `L181` (au moins 100 matchs appariés, puissance de 80 % pour qu'un effet vrai égal à la cible donne une borne basse > 0).
4. **Série 65 contre 80** : protocole d'`ATT-01` (DEC-115) : équipe entière à 80 contre équipe entière à 65 sur l'attribut testé, autres attributs inchangés, chaque affiche jouée deux fois rôles inversés ; métriques d'`ATT-01` reprises ; métriques nouvelles pour Pace, Teamwork, Positioning (non mesurés à ATT-01) écrites avant la série.
5. **Table de faisabilité**, calculée à la main depuis `DIST-01`, sans machine (réserves A1 et A2 acceptées) : pour chaque attribut, écart 65 → 80 et écart 80 → 95 de la meilleure courbe admissible (sigmoïde σ(k·(p − c)) sur le percentile p, monotone, extrémités 1 et 99 fixes), comparés à la droite actuelle ; **deux centres tabulés** selon une règle unique pour tous les attributs : c = 0,5 (médiane) et c = percentile de la note 72,5 (milieu de la plage 60–85) ; **garde du haut** : écart 80 → 95 transformé ≥ r × écart actuel, r = 0,95 (constante produit fixée par le propriétaire le 19/12/2026, bande de ± 5 %). Limite écrite : l'approximation normale donne un ordre de grandeur pour les distributions bimodales, pas une valeur de `k`.
6. **Sortie par attribut** : effet actuel 65 → 80 (avec IC 95 %), cause, cible observable, ligne de faisabilité, centre `c` et `k` de la sigmoïde qui atteindraient la cible sous la garde du haut (proposés, jamais codés ici : constantes produit, proposées au propriétaire au lancement du lot de famille).

**Cibles observables (binding, écart 65 → 80, équipe entière ; lues par le critère du point 3) :**
- **Passing** : au moins **8 points** de réussite des passes sous pression ;
- **Tackling** : au moins **10 points** de duels gagnés ;
- **Pace** : au moins **0,4 m/s** de vitesse moyenne sur 30 m ;
- **Anticipation** : au moins **0,15 s** de réaction en moins ;
- **Decisions** : écart de part de choix risqués ; **seuil chiffré à poser avant la série**, proposé au propriétaire (la demande ne le chiffre pas).
- Autres attributs : la sortie propose une cible observable chiffrée, soumise au propriétaire avant que le lot de sa famille ne démarre.

**Causes et règle de décision (binding, DEC-108 point 3), par attribut :**
- **visible** (cible atteinte, IC excluant 0 dans le bon sens) : rien à transformer ; l'attribut sort du périmètre des lots.
- **courbe plate** (effet établi ou visible à l'extrême, bon sens, pente concentrée hors 65–80 : saturation, plateau, seuil, lue dans le code et confirmée par la série) : **la famille de l'attribut devient activable** ; le lot de la famille ne traite que les attributs classés ainsi.
- **branchement faible** (pente faible sur toute la plage, effet dilué par d'autres termes ou lu en un seul endroit marginal) : **pas de sigmoïde** ; ticket de re-branchement, hors de ce lot, créé à la reprise selon DEC-108 (dette nommée d'ici là).
- **mauvais sens** (IC excluant 0 dans le mauvais sens ; Vision, D-26) : **pas de sigmoïde** ; ticket de re-branchement, hors de ce lot.
- **transformation inadéquate** (réserve A1 acceptée : la table de faisabilité montre qu'aucune courbe admissible, à l'un ou l'autre centre, n'atteint la cible sans enfreindre la garde du haut, ou ne fait pas mieux que la droite actuelle) : **pas de sigmoïde**, aucun lot activé pour cet attribut, aucune courbe locale ajoutée ; retour au propriétaire.
- **ambigu** (puissance insuffisante, ni cible atteinte ni cause établie) : extension de la série (graines suivantes) proposée au propriétaire, sans conclure.
- Un attribut n'est classé « courbe plate » que si sa ligne de faisabilité montre un gain sur la droite actuelle (écart 65 → 80 transformé > écart actuel) sous la garde du haut.
- Une famille sans aucun attribut `courbe plate` : son lot conditionnel est **retiré**, sans ligne orpheline (`L178` mental, `L179` technique, `L180` physique, `L181` gardien).

**Interdits :** aucun buff, aucun seuil, aucune constante codée ; toute transformation proposée doit rester monotone ; test « attribut 99 contre 11 » (`L138`) inchangé ; règle d'or : buts, tirs, centres, corners ne sont ni cibles ni critères (témoins au plus).

**Classification :** mesure seule (clôture allégée, aucun fichier de `v2engine/` dans le diff). **Critère d'arrêt :** les 19 attributs classés (effet 65 → 80 avec IC, cause, cible, ligne de faisabilité, `c` et `k` proposés), la règle de décision appliquée famille par famille (activable ou retirée) ; ou retour au propriétaire si une métrique demande du code moteur.

**Témoins (règle 4 du `L136`) :** sans objet (moteur inchangé, aucune série avant/après).

**Blocked by :** aucun (`DIST-01`, `ATT-01`, `ATT-01b`, `ATT-01c` livrés). **Bloque :** porte 1 (`L142`) ; lots conditionnels `L178`, `L179`, `L180`, `L181`.

## Estimation

3 h 45 de travail effectif (3 h de la demande, + 45 min pour la table de faisabilité, réserve A1 acceptée le 19/12/2026) : percentiles et formes lues dans le code 50 min ; table de faisabilité (deux centres, garde du haut) 45 min ; puissance et critères 25 min ; série (script repris d'`ATT-01c`) 30 min ; lecture, causes, `c` et `k` 45 min ; rapport et clôture allégée 30 min. **Confiance : faible.** Hypothèse : les métriques d'`ATT-01` couvrent les 16 attributs déjà mesurés. Risque nommé : Pace, Teamwork et Positioning n'ont pas de métrique (D-25 : « métrique par attribut écrite sur la trace, outil hors moteur, 6 à 8 h estimées par Fred ») ; si l'outil doit être écrit, le périmètre change et la nouvelle estimation est annoncée au propriétaire avant de continuer. Machine à part : 19 attributs × 10 matchs (5 affiches jouées deux fois) ≈ 190 matchs, PC, 18 processus, environ 30 min (repère `ATT-01c` : 40 matchs en 6,6 min) ; davantage si le calcul de puissance le demande.

## Comments

- 19/12/2026, Claude : créé par l'audit de la feuille de route, lot 6 (DEC-150) ; ordre : `L172` → `L177` → `L142`. Prémisses de la demande signalées : 18 attributs distincts dans la liste « 17 » (Work Rate compté deux fois), plus Pace, qui porte une cible : 19 ; seuil de Decisions non chiffré ; métriques de Pace, Teamwork, Positioning absentes (D-25).
- 19/12/2026, clôture de l'audit, lot 6, passage 1 : expert APPROVED_WITH_RESERVATIONS ; QC VALIDÉ. Réserves FOND soumises une par une au propriétaire avec l'avis de Fred (niveau 3, d'accord avec l'expert, calcul d'A1 vérifié : Tackling 0,10 contre 0,153 pour la droite), réponses du 19/12/2026 : A1 « Accepter A1 (Recommandé) » (deux centres tabulés, table de faisabilité, cause « transformation inadéquate », rang sur tous les joueurs de champ, L177 à 3 h 45) ; A2 « Garde r = 0,95 (Recommandé) » ; A3 « Estimé ≥ cible, borne > 0 (Recommandé) ». Réserve RÉDACTION A4 (test de légitimité dans `L178` à `L181`) corrigée ; amélioration facultative A5 (table des percentiles figée et versionnée) appliquée.
