# Registre des dettes nommées

Créé le 17/12/2026 (DEC-102), lot `methode/DETTES` (2 h), section « Outillage et méthode ». Revue de la feuille de route, partie 3. Relu le 17/12/2026 par le lot : quinze dettes vérifiées à leur source, lots porteurs fermés remplacés par la porte qui relit la dette, rapprochement avec `docs/agents/portes.md` (sections en fin de document). **Instrument de lecture : aucune dette n'est corrigée par ce registre.**

**Pourquoi :** les dettes sont éparpillées (onglet « Fait », tableau des lots, réserves de l'expert, tableau des dettes de `docs/agents/portes.md`). Un registre unique, avec un lot porteur et un seuil, permet à `CAL-01` de nommer une dette sans la réinventer à chaque porte.

**Lien avec `docs/agents/portes.md` :** le « Tableau des dettes » de `portes.md` (numéros 1 à 21) reste le tableau des portes, avec leurs références et seuils appariés ; ce registre-ci rassemble les dettes de la feuille de route et renvoie à ses numéros (colonne Origine). `docs/CAL_01_PROTOCOLE.md` (section 5) cite encore « le tableau des dettes (`docs/agents/portes.md`) » : un CAL-01 inscrit la dette ici et, si elle touche une métrique de porte, dans `portes.md` aussi.

## Règles

- Toute dette hors bande à un CAL-01 est ajoutée ici par Claude Code, avec un identifiant, un lot porteur et un seuil.
- Une dette dont le lot porteur est clos sans correction passe en `acceptée`, avec son motif en une ligne.
- Une question laissée ouverte par une clôture sans correction devient une dette de ce registre, pas un ticket (règle du juste-à-temps, DEC-108).
- Statuts : `ouverte`, `acceptée`, `renvoyée post-cal`, `à nommer` (à la porte indiquée), `à vérifier`.

## Registre

Mesures de référence : main post-`L43b` (100 matchs, `docs/SANITY_BAND.md`) pour les volumes ; staging du 17/12/2026 (20 matchs, graines 1 à 20) quand c'est précisé.

| ID | Description | Origine | Mesure actuelle ; cible ; bande | Lot porteur | Statut | Seuil CAL-01 |
|---|---|---|---|---|---|---|
| D-01 | Buts par match trop nombreux | Fait §1 ; DEC-087, DEC-088 | 6,02 (build staging, 100 matchs, 18/12/2026, DEC-118 ; main 100 matchs : 5,7 ; référence appariée CAL-01, graines 1 à 20 : 5,1) ; 2,7 ; 2,3 – 3,2 | `L80` – `L82` | renvoyée post-cal | buts par match, écart > ± 15 % à la baseline |
| D-02 | Tirs par équipe trop nombreux | Fait §1 | 18,6 (staging 20 : 17,4) ; 12 – 13 ; 11 – 14 | `L80` – `L82` | renvoyée post-cal | tirs par équipe |
| D-03 | Centres trop rares | Fait §1 | 4,8 par équipe (staging 20 : 4,4) ; 12 – 15 ; 10 – 16 | `L39`, puis `L80` – `L82` | renvoyée post-cal | centres par équipe |
| D-04 | Corners trop rares | Fait §1 | 4,6 par match (staging 20 : 4,0) ; 9 – 10 ; 8 – 11 | `L59` à `L64`, puis `L80` – `L82` | renvoyée post-cal | corners par match |
| D-05 | Passes trop nombreuses | Fait §1 | 1 274 (staging 20 : 1 299) ; 900 – 1 000 ; 850 – 1 050 | `L80` – `L82` | renvoyée post-cal | passes (2 équipes) |
| D-06 | Volume de course au trot en hausse après le `L128` | `portes.md`, dette n° 10 | km par joueur de champ + 5,8 % (12,89 → 13,63) ; non dégradé ; ± 5 % | `L80` (calibration) | renvoyée post-cal | aucun volume CAL-01 ; relue aux portes (`portes.md`) |
| D-07 | Arrêts en possession (tenir sa place) en hausse après le `L128` | `portes.md`, dette n° 11 | 5,05 → 5,50 par minute (+ 9,0 %) ; base ; ± 5 % | `L80` (calibration) | renvoyée post-cal | aucun volume CAL-01 ; relue aux portes |
| D-08 | Hors-jeu de staging au-dessus de la bande | partie 1, staging 20 matchs | 5,2 par match ; 3 – 4 ; 3 – 5 | nommée au premier CAL-01 | à nommer à `L142` | hors-jeu par match |
| D-09 | Coulissement latéral : les joueurs suivent moins leur place qu'elle ne bouge | `L125` ; `portes.md`, dette n° 2 ; Fait | joueurs 0,25 contre place 0,39 (`portes.md` ; le brief du 17/12 cite 0,19) ; à définir ; — | porte D (`L124`), relecture (`portes.md`, n° 2) ; `L51` (héritage) clos le 16/12/2026 | ouverte | aucun volume CAL-01 ; relue aux portes |
| D-10 | Sauts de la ligne sans ballon, surtout à la passe | `L120`, `L119` ; `portes.md`, dette n° 3 | 14,6 par minute (65 % à la passe) ; à définir ; non-régression | porte 1 (`L142`) et porte D (`L124`), relecture et non-régression (`portes.md`, n° 3) ; `L51` clos le 16/12/2026 (`L51b` a traité la ligne pendant le vol de la passe) | ouverte | aucun volume CAL-01 ; relue aux portes |
| D-11 | Défenseurs centraux figés plus souvent | `L119d` ; `portes.md`, dette n° 1 | 14,1 figés par match tous postes (+ 75 %), 3,81 DC ; — ; — | aucun : prix du retour progressif (réserve du `L119` acceptée, `L119d`, 11/12/2026) ; relue à la porte D (`L124`, `portes.md`, n° 1) | acceptée | aucun |
| D-12 | Sauts de place des centraux (terme du porteur pressé) | Fait §2 (défense) ; `L51` (ancien `10b3`) | non chiffrée ; — ; — | porte 1 (`L142`), à nommer avec une mesure ; `L51` clos le 16/12/2026 (`L51a` : la ligne fait du yo-yo parce que sa place oscille) | ouverte | aucun |
| D-13 | La dernière ligne monte pendant le vol de la passe (`L53c` retiré) | `L53c` | non chiffrée ; — ; — | `PER-01` (audit) | ouverte | aucun |
| D-14 | Face-à-face du gardien − 8 %, buts − 6 % (effets non significatifs) | `L51b`, `L53b`, `L163` | 100 matchs : non significatifs ; — ; — | `POOL-01` | ouverte (statistique) | aucun (test apparié de `POOL-01`) |
| D-15 | Durée d'un match de staging plus longue que main | partie 1, staging 20 matchs | 172 s contre 124 s (18 contre 10 processus) ; — ; — | `POOL-01` (machine seule, 10 processus) | à vérifier | durée par match (rapport CAL-01) |
| D-16 | Garde de l'axe du côté faible : position forcée à 1 m de l'axe (`bloc._SLIDE_AXIS_M`, garde du ticket `v2-collectif/04`), contraire à DEC-105 (biais doux seulement) | `CON-01` (`docs/REGISTRE_CONSTANTES.md`) ; DEC-105 | latéral opposé à 5,0 m de l'axe en défense placée (`L96`, diagnostic) ; biais continu dans le score de placement ; — | `PER-01` (audit), puis ticket seulement après lui (DEC-105) | ouverte | aucun volume CAL-01 |
| D-17 | Seuils binaires de distance des comportements défensifs (`FOLLOW_M` 15 m et 20 autres seuils de `defense.py` et `bloc.py` sans repère réel), rustines candidates | `CON-01` (`docs/REGISTRE_CONSTANTES.md`, famille « seuils binaires ») | 21 seuils tout ou rien ; loi continue (distance ou temps d'arrivée pondéré) ou repère réel ; — | `PER-01` (audit des comportements défensifs) | ouverte | aucun volume CAL-01 |
| D-18 | Vitesse de frappe fixe à 30 m/s : tous les tirs (penalties, têtes, parades, tirs dévissés compris) partent à `possession.MAX_PASS_MPS` (`match.SHOT_SPEED_MPS`), quel que soit le tireur | `CON-01` ; DEC-112 | 30 m/s pour tout tireur ; vitesse selon Long Shots et l'élan ; — | `L32` (phase 4, avant `L144`) ; au lancement, `L32` reprend tous les usages de `SHOT_SPEED_MPS` (`match.py:497`, `:768`, `:788`, `:1371`, `:1414`), la vitesse de la parade dérivant du tir reçu (remarque de l'expert du `CON-01`), sinon la dette n'est résolue qu'en partie | ouverte (renvoi, pas de ticket nouveau) | aucun volume CAL-01 |
| D-19 | Durées et effectif fixes, tout ou rien, des comportements défensifs : `TRIGGER_S` 5 s (durée du pressing d'équipe), `HESITATION_S` 1,5 s (flottement du défenseur qui lève la main), `OFFSIDE_OUT_S` 1,5 s (attaquant fautif écarté), `REST_DEFENDERS` 2 (joueurs restés derrière au contre-pressing) ; validées par le propriétaire, reclassées `constante de réglage` (DEC-113) | `AUTHORED-RULES` (réserve A1 de l'expert) ; `docs/REGISTRE_CONSTANTES.md` | 4 constantes sans attribut ni repère réel ; fin ou effectif tirés d'une loi (attributs, temps d'arrivée, situation) ; — | `PER-01` (audit des comportements défensifs) | ouverte | aucun volume CAL-01 |
| D-20 | Pendant une passe adverse, les rôles défensifs (presseur, couvreur, marqueurs, compensation) se recalculent sur le receveur placé à son point de réception exact (trajectoire réelle freinée) : omniscient | `PER-01` (`.scratch/v2-realisme/mesures/per-01-audit.md`, sections 5 et 8 ; `defense.py:625`, `defense.py:891`) | non chiffrée ; rôles sur ce que la défense voit du ballon (direction, vitesse) ; — | `L164` (temps d'arrivée commun, phase 2) | ouverte | aucun volume CAL-01 |
| D-21 | La lecture de passe vise la ligne du passeur vers la cible visée (intention), connue au départ de la passe | `PER-01` (`anticipation.py:50`, `match.py:1469`) | non chiffrée ; lecture sur la direction et la vitesse du ballon ; — | `L164` (phase 2) | ouverte | aucun volume CAL-01 |
| D-22 | Pressing d'équipe et contre-pressing déclenchés pour toute l'équipe au même pas (situation réelle, pas perçue) | `PER-01` (`defense.py:534-559`, `defense.py:551-554`) | non chiffrée ; départ de chacun après son délai de réaction (Anticipation) ; — | `L169`, puis `L08b-d` (phase 1) | ouverte | aucun volume CAL-01 |
| D-23 | Ballon, porteur, receveurs et attaquants dans le dos lus sans test de champ (lignes de passe fermées, sortie du central, attaquants dangereux, presseur et couvreur choisis sur les temps d'arrivée réels) | `PER-01` (sections 1, 3, 4, 5 de l'audit) | non chiffrée ; lecture par la mémoire de perception ; — | `L54` (porte 2), diagnostic à son lancement | ouverte | aucun volume CAL-01 |
| D-24 | Hauteur de ligne : pression sur le porteur en positions réelles, gain de vitesse sur les vitesses atteignables réelles (fatigue du partenaire et de l'attaquant), émetteur de la consigne (l'ancre) sans attribut | `PER-01`, avis de Fred (`bloc.py:618`, `bloc.py:636-637`) ; DEC-063 | non chiffrée ; émetteur : Communication du gardien (`v2-attributs-restants/03a`, DEC-063) ; — | porte 1 (`L142`), relecture ; `03a` après la calibration | ouverte | aucun volume CAL-01 |
| D-25 | Dix-huit attributs branchés sans mesure de visibilité : Pace, Acceleration, Agility, Balance, Strength, Jumping Reach, Stamina, Teamwork, Positioning, Marking, Composure, Technique, Crossing, Kicking, Throwing, Rushing Out (Tendency), Eccentricity, Taille (forçage inopérant) ; aucune métrique par équipe dans l'outil de profil | `ATT-01` (`docs/ATTRIBUTS_VISIBLES.md`, DEC-115) | non mesurée ; métrique par attribut écrite sur la trace (outil hors moteur, 6 à 8 h estimées par Fred) ; — | premier VIS-xx | ouverte | aucun volume CAL-01 |
| D-26 | Vision classée `rouge` : à 80, écart au meilleur choix plus élevé qu'à 20 (0,197 contre 0,126, IC [+0,035 ; +0,107]) ; hypothèse non vérifiée : la meilleure option disponible monte avec les options perçues (`decision.py:1194`) | `ATT-01` (`.scratch/methode/mesures/att01-analyse.txt`) | +43,8 % dans le mauvais sens ; cause établie (métrique ou comportement) ; — | premier VIS-xx (lecture), diagnostic à sa reprise | ouverte | aucun volume CAL-01 |
| D-27 | Huit attributs `jaune` (effet non établi à 10 matchs, équipe entière) : Dribbling, Flair, Finishing, Work Rate (sens établi, +14,1 %), Off the Ball, Reflexes, One on Ones, Handling | `ATT-01` (`docs/ATTRIBUTS_VISIBLES.md`, tableau 1) | écarts de +3,4 à +18,2 % sans IC concluant ; effet établi ou absence assumée ; — | premier VIS-xx | ouverte | aucun volume CAL-01 |
| D-28 | Plage réelle 60 → 85 : quatre des 7 attributs `visible` d'ATT-01 (20 contre 80) ne sont pas établis visibles entre 60 et 85 : effet faible mais établi pour Anticipation (+13 %, IC excluant 0) et Passing (−9,5 %, IC à 9 ddl contenant 0, IC par affiche excluant 0) ; non concluants faute de puissance pour First Touch (−19 %, IC contenant 0) et Long Shots (−12 %, IC contenant 0) ; Aggression (+91 %), Tackling (+75 %), Decisions (−50 %) visibles à 60 → 85 | `ATT-01`, réserve du propriétaire (18/12/2026, DEC-116) ; mesurée par `ATT-01b` (tableau 3 de `docs/ATTRIBUTS_VISIBLES.md`, DEC-119) | 4 sur 7 sous 15 % ou IC contenant 0 à 85 contre 60 (équipe entière, 70 matchs) ; écart ≥ 15 % à 60 contre 85 ; — | premier VIS-xx (l'œil du propriétaire tranche pour ces quatre) | ouverte | aucun volume CAL-01 |
| D-29 | Aucun runner d'injection d'état initial (minute, score, énergie, personnel) : `simulate_match` part toujours du coup d'envoi ; S1 et S2 de `SCE-01` se lisent en fenêtre observée sur des matchs entiers | `SCE-01` (`v2engine/match.py:2131`, DEC-117) | absent ; injection d'un score réel à la 85e quand le score changera le jeu ; — | `L78` | ouverte | aucun volume CAL-01 |
| D-30 | S3 et S4 de `SCE-01` (supériorité et infériorité numériques) non mesurables : V2 n'a ni carton rouge ni exclusion | `SCE-01` (DEC-117) | non mesurable ; match à dix jouable ; — | `L91` (après la calibration) | renvoyée post-cal | aucun volume CAL-01 |
| D-31 | S1 observé : l'équipe qui mène à la 85e joue plus haut qu'une équipe à égalité (joueurs de champ dans ses 30 m 1,21 contre 1,58 ; à plus de 40 m 7,20 contre 6,76 ; IC excluant 0), l'inverse d'un bloc bas ; le moteur ne lit pas le score : cause probable la force des équipes (38 matchs sur 60 à 2 buts d'écart ou plus à la 85e), non vérifiée | `SCE-01` (`.scratch/v2-realisme/mesures/sce-01-S1-20261218.md`, DEC-117) | écarts ci-contre (60 matchs, indices 201 à 260, PC) ; bloc qui recule quand l'équipe mène ; — | `L78` (diagnostic de la cause à sa reprise) | ouverte | aucun volume CAL-01 |
| D-32 | S5 à S8 de `SCE-01` (corner à la 90e, centre en retrait, relance du gardien sous pressing, contre après une perte au milieu) non définis et non mesurés : sources de trace notées, non vérifiées | `SCE-01`, réserve du propriétaire (18/12/2026) | non mesurés ; définition, source vérifiée et baseline au lancement du lot repris ; — | S5 `L60`, S6 `L52`, S7 `L148`, S8 `L150` (après la calibration) | ouverte | aucun volume CAL-01 |
| D-33 | Buts du build staging au-dessus de main : 6,02 par match (100 matchs, indices 21 à 120) contre 5,7 (main, 100 matchs, post-`L43b`), + 5,6 % ; cause non établie (différence de build ou d'échantillon) | réserve du propriétaire au `SCE-01` (18/12/2026, DEC-118) | + 5,6 % ; écart attribué à sa cause ; — | `POOL-01` | ouverte | buts par match |
| D-34 | Sortie du pressing d'équipe hors arrêt de jeu : après (a) (DEC-122), deux cas restent ouverts : changement de porteur sans receveur à `FOLLOW_M` ou moins (l'épisode continue, texte du `L08c`), partie (b) de Fred non adoptée ; pressings tenus avec courses gagnées (sans fin propre que la relance ou la récupération) | `L169`, DEC-122 | contre-pressings longs (100 matchs, PC, règle du `L08c` rejouée) : aucun receveur proche 2,7 %, pressings tenus 32,4 % [29,6 ; 35,3] ; à remesurer après (a) ; cible : C3 ≤ 5 % | `L170` (résiduel post-(a), cause par cause) | ouverte | aucun volume CAL-01 |

## Vérification à la source (lot `DETTES`, 17/12/2026)

Lecture seule : aucune dette n'est corrigée.

| ID | Source lue | Résultat |
|---|---|---|
| D-01 à D-05 | `docs/SANITY_BAND.md` (lignes du match moyen et baseline staging) ; onglet « Fait » du tableau | Chiffres conformes (5,7 / 5,1 ; 18,6 / 17,4 ; 4,8 / 4,4 ; 4,6 / 4,0 ; 1 274 / 1 299 ; bandes identiques). Lots porteurs ouverts : `L39` (phase 4), `L59` à `L64` (phase 5), `L80` à `L82` |
| D-06, D-07 | `portes.md`, dettes n° 10 et 11 | Conformes (12,89 → 13,63 km, + 5,8 % ; 5,05 → 5,50 par minute, + 9,0 %) ; `L80` ouvert |
| D-08 | `.scratch/v2-realisme/mesures/staging-comparaison-20.md` | Conforme : 5,2 par match sur staging contre 3,5 sur main (+ 45,1 %, 20 matchs) ; bande 3 – 5 |
| D-09 | `portes.md`, n° 2 ; `L125` | Chiffres conformes ; **lot porteur fermé** : `L51` n'est plus au tableau (`L51a`, `L51b`, `L51c` livrés le 16/12/2026) ; remplacé par la porte qui la relit (porte D, comme `portes.md`) |
| D-10 | `portes.md`, n° 3 ; `L120` | Chiffres conformes ; **lot porteur fermé** (`L51`) ; remplacé par les portes de relecture de `portes.md` (porte 1, porte D) |
| D-11 | `portes.md`, n° 1 ; `L119d` | Chiffres conformes ; acceptation retrouvée (réserve du `L119`, « acceptés comme prix des gains validés ») ; `portes.md` la relit à la porte D : ajouté |
| D-12 | onglet « Fait » (défense collective : « sauts de place des centraux ») ; `L51` (ticket fusionné `10b3`) | Non chiffrée ; **lot porteur fermé** (`L51`) ; rattachée à la porte 1, qui devra la mesurer (à nommer) |
| D-13 | `L53c` (livré le 17/12/2026, clos sans correction) | Conforme ; `PER-01` ouvert |
| D-14 | `docs/POOL_01_PROTOCOLE.md` ; `L53b` | Conforme (face-à-face − 8 %, buts − 6 %, non significatifs) ; `POOL-01` ouvert, après `L142` |
| D-15 | `.scratch/v2-realisme/mesures/staging-*-20.log` ; `docs/CAL_01_PROTOCOLE.md`, `docs/POOL_01_PROTOCOLE.md` | Conforme (18 processus contre 10 ; 172 s contre 124 s cités par les deux protocoles) |
| D-16 à D-19 | `docs/REGISTRE_CONSTANTES.md` ; DEC-112, DEC-113 | Ajoutées le 17/12/2026 par `CON-01` et `AUTHORED-RULES`, vérifiées à leur clôture |

## Rapprochement avec le tableau des dettes de `docs/agents/portes.md` (n° 1 à 21)

| `portes.md` | Dette | Ici | Lot porteur et relecture (`portes.md`) | Écart relevé le 17/12/2026 |
|---|---|---|---|---|
| 1 | Joueurs figés, DC d'abord | D-11 | réserve du `L119` ; suivi `L124` ; porte D | aucun |
| 2 | Coulissement latéral | D-09 | porte D | aucun (lot porteur aligné ici) |
| 3 | Sauts de la ligne sans ballon | D-10 | `L120` clos ; porte 1 (non-régression) ; porte D | aucun (lot porteur aligné ici) |
| 4 | Course rapide MDC et MC | — | réserve du `L117` ; suivi `L124` ; porte D | aucun |
| 5 | Course rapide DC | — | réserve A1 du `L121b` ; suivi `L124` ; porte D | aucun |
| 6 | Teamwork dans la distance (double comptage) | — | `L128` livré (Teamwork dans ± 2 %) ; porte D | aucun |
| 7 | Compensation (rôle) | — | réserve A2 du `L117` ; suivi `L124` ; porte D | aucun |
| 8 | Cinq écarts du `L105`, face-à-face d'abord | — | suivi `L124` ; porte D | voisine de D-14 (face-à-face) ; `POOL-01` la lira |
| 9 | Départ arrêté ignoré par `return_time_s` | — | limite connue, bornée par un test ; porte D | aucun |
| 10 | Volume de course après le `L128` | D-06 | calibration (`L80` à `L82`) ; porte D | aucun |
| 11 | Arrêts en possession, tenir sa place | D-07 | `L132` clos ; calibration ; porte D | aucun |
| 12 | Ligne 4 de la porte A (sonde) | — | **levée** au `L130` | aucune dette ouverte |
| 13 | Virages lents, tous rôles | — | porte 0 faite ; porte D | aucun |
| 14 | Règle sans effet : frappe de loin | — | décision à la calibration (`L80`) | aucun |
| 15 | Hystérésis de la sortie du gardien (`ABANDON_LEAD_S` 0,3 s) | — | porte 3 (`L106`) | marge sans attribut : **constante de réglage** au sens de DEC-113, non inscrite au registre des constantes (hors des familles défensives classées par `CON-01`) |
| 16 | Règle sans effet : ancien tir analytique | — | décision à la calibration (`L80`) | aucun |
| 17 | Course rapide en baisse après le retrait de R10 | — | `L150` ; porte 1 (`L142`) ; porte D | **`L150` reporté après la calibration** (DEC-082) : il ne peut plus porter la dette avant la porte 1 ; restent les relectures (porte 1, porte D) |
| 18 | Ballons libres disputés en hausse après le retrait de R9 | — | `L149` ; porte 0 faite ; porte 2 (`L54`) | **`L149` reporté après la calibration** (DEC-082) ; reste la relecture de la porte 2 |
| 19 | Issue de l'arrêt lue sur la chance d'avant la frappe | — | porte 3 (`L106`) | aucun |
| 20 | Passes dans une ligne fermée pendant la rotation | — | `L157` (phase 4) ; porte 4 (`L144`) | aucun |
| 21 | Allers-retours en 2 s, défense replacement | — | `L51` ; porte 1 (`L142`) ; porte D | **`L51` clos** le 16/12/2026 (`L51a` diagnostic, `L51b` : − 3,7 % contre `df572f6`) ; restent les relectures (porte 1, porte D) |

Les écarts en gras (n° 17, 18, 21) et la marge du gardien (n° 15) touchent la colonne « lot porteur » de `portes.md`, que ce lot ne modifie pas : ils sont à reporter dans `portes.md` par le ticket de porte qui relit chaque dette (`L142` pour 17 et 21, `L54` pour 18, `L106` pour 15), ou plus tôt sur décision du propriétaire.

Les dettes n° 4 à 9 et 12 à 21 de `portes.md` (course rapide, Teamwork dans la distance, compensation, virages lents, règles sans effet, hystérésis du gardien, ballons libres, issue de l'arrêt, passes dans une ligne fermée pendant la rotation, allers-retours) restent suivies dans `portes.md` ; elles entrent ici quand un CAL-01 ou une clôture sans correction les touche.
