# 57d: Duel du porteur face au défenseur près de la surface : diagnostic face au réel

**Chantier :** `v2-realisme` (demande du propriétaire du 04/12/2026 : « Go pour les tickets puis lance le 57d »). **Priorité :** P2. **Catégorie :** mesure (outil de relevé, moteur inchangé). Porte la condition de la réserve A1 du `57c`.

**Constat (`55`, `56`, `57c`, PC, 100 matchs) :**
- les tirs que le tireur se procure après une conduite partent d'aussi près que les tirs servis (13,5 m contre 14,1 m) et convertissent 16,0 %, contre un repère indicatif de 6,71 % pour les tirs non assistés ;
- réussite du tacle 22 % partout (`55`) ;
- un défenseur proche ne ralentit le porteur qu'à 0,72 fois sa vitesse (`56`).

Réserve A1 du `57c` : la classe « dribble » du moteur mêle les conduites après une passe reçue (tirs assistés au sens d'Opta) et les conduites après une récupération.

**Ce qui se passe dans le moteur (lecture du code) :**
- à chaque pas, parmi les défenseurs à moins de 1,5 m du porteur (`TACKLE_RADIUS_M`), le mieux placé peut tenter un tacle (`should_attempt_tackle`, taux selon Aggression, l'angle, la surface) ;
- un tacle tenté est gagné, fautif ou raté (`resolve_tackle`) ; raté, le défenseur est « engagé » et ne retente qu'après 1,5 s s'il reste à moins de 3 m ;
- le porteur peut aussi perdre le ballon en conduite (`lost_carry_outcome`).

**Repères réels (R-duel), Opta Analyst :**
- réussite des dribbles (take-ons : le porteur bat son adversaire en gardant le ballon) : 36,7 % en moyenne de Premier League en 2025-26 (« Creating Chaos: Who Are the Premier League's Most Impactful Dribblers? », https://theanalyst.com/articles/premier-league-dribblers-stats-2025-26) ;
- 52 % en moyenne de Premier League sur dix saisons, joueurs d'au moins 10 tentatives (« The Definitive Guide to Dribblers », https://theanalyst.com/articles/definitive-guide-to-dribblers-stats) ;
- fourchette retenue : **36,7 à 52 %**. Ces chiffres viennent de l'extrait du moteur de recherche ; les pages n'ont pas été lues en entier.

Le dribble réel est une tentative du porteur, alors que le moteur mesure une confrontation née de la défense : la comparaison est indicative.

**Hypothèses :**
- **(d) Le porteur gagne trop souvent son duel** : près du but, une confrontation se termine trop rarement par la perte du ballon.
- **(t) Le défenseur ne tente pas** : une part importante des confrontations se termine sans tacle tenté.
- **(u') Tirs non servis au sens strict** (condition A1 du `57c`) : conduites après une récupération, récupérations et rebonds, convertis nettement au-dessus de 6,71 %.

**What to build :**
1. Relevé `scripts/mesure_duels.py`, moteur inchangé. Il s'appuie sur des enveloppes de `match.best_placed_tackler`, `match.resolve_tackle`, `match.lost_carry_outcome`, `match.occasion_quality` et `match._shot_origin` : chacune appelle l'original sans tirage ajouté, et l'empreinte reste la même avec et sans relevé.
   - Une **confrontation** est une paire (porteur, défenseur) à moins de 1,5 m sur des pas consécutifs du même porteur. Zone : celle du porteur à l'entrée.
   - Issue d'une confrontation : dépossédé par tacle, dépossédé en conduite (le preneur est ce défenseur), faute, ballon joué par le porteur (passe ou tir, ou porteur changé autrement), ou **passé** (le défenseur sort des 1,5 m, le porteur garde le ballon). Le relevé note aussi si un tacle a été tenté.
   - Tirs (penaltys exclus) : origine, et réception d'avant la conduite pour les tirs « dribble » (passe, centre, récupération, rebond).
2. Analyse par zone (surface, 30 derniers mètres hors surface, milieu, ailleurs), IC 95 % par match :
   - confrontations par match ;
   - part avec tacle tenté ;
   - réussite du tacle ;
   - réussite du porteur, soit passé / (passé + dépossédé + faute) ;
   - part dépossédée.
3. Conversion des tirs non servis au sens strict, et des conduites après une passe, face à R-assist (6,71 % et 14,09 %).
4. Conclusion chiffrée et ticket de correction proposé (`57e`), avec ses constantes.

**Attributs :** Tackling, Aggression, Decisions, Positioning (défenseur) ; Dribbling, Agility, Balance (porteur) : lus, pas modifiés.

**Blocked by :** `57c` (livré). **Bloque :** `57e` (correction).

**Status:** livré (04/12/2026), validé expert + QC

## Seuils de mesure (validés par la consigne permanente du propriétaire du 03/12/2026 : « Considéré que je valide toujours tes recommandations et les avis d'expert »)

| Mesure | Seuil |
|---|---|
| (d) porteur qui gagne trop | dans les 30 derniers mètres (surface comprise), réussite du porteur d'au moins 65 % (1,25 fois 52 %), avec IC 95 % par match au-dessus de 52 % |
| (t) défenseur qui ne tente pas | dans les 30 derniers mètres, au moins 50 % des confrontations sans tacle tenté |
| (u') tirs non servis au sens strict | conversion d'au moins 1,25 fois 6,71 % (8,4 %), avec IC au-dessus de 6,71 % |
| Conduites après une passe | conversion face à 14,09 % : informatif |
| Intervalles | rééchantillonnage des matchs (2 000 tirages, graine sha256 fixe) |
| Échantillon | 100 matchs de Ligue 1, graines d'audit 0 à 99, PC, `--processus 10` |
| Moteur inchangé | mêmes empreintes avec et sans relevé (test sur 8 min de jeu) |

## Estimation

| Poste | Durée |
|---|---|
| Analyse (repères, lecture du duel) | 25 min |
| Développement (relevé, confrontations, analyse) | 50 min |
| Tests (scènes construites, moteur inchangé) | 25 min |
| Intégration et vérifications (relevé, conclusion, constantes du `57e`) | 30 min |
| **Total (travail effectif)** | **2 h 10** |

Confiance : moyenne. Découpage : examiné ; le relevé et son analyse vont ensemble, pas de découpage utile. Temps machine, non compté : relevé de 100 matchs (environ 30 min, 10 processus), suite complète (environ 3 min).

## Résultats (PC, 04/12/2026)

Relevé `scripts.mesure_duels 100 --processus 10` (graines 0 à 99, 21,7 min) : `mesures/57d-releve.json`, sortie `mesures/57d-duels.txt`. Moteur inchangé : même empreinte avec et sans relevé sur 8 min de jeu (`tests/test_mesure_duels.py`).

**Confrontations** (défenseur de champ à moins de 1,5 m du porteur), IC 95 % par match :

| Zone | Par match | Sans tacle tenté (décidées) | Réussite du tacle | Réussite du porteur | Dépossédé (tacle + conduite) |
|---|---|---|---|---|---|
| Surface | 43,0 | 95,9 % [95,0 ; 96,7] | 20,9 % [13,8 ; 28,8] | 92,9 % [91,8 ; 94,0] | 2,4 % |
| 30 derniers mètres (surface comprise) | 203,3 | 93,9 % [93,4 ; 94,3] | 22,7 % [19,7 ; 25,8] | **91,8 % [91,3 ; 92,3]** | 2,4 % |
| Milieu (35-70 m) | 971,6 | 94,5 % | 21,9 % | 93,9 % | 1,9 % |
| Partout | 1 489,4 | 94,4 % | 21,0 % | 93,6 % | 1,9 % |

Par match, sur tout le terrain : 734 confrontations finies par un ballon joué, 692 passées sans tacle, 14 passées sur tacle raté, 9 dépossessions par tacle, 20 en conduite, 19 fautes. Cela fait **42,6 tacles tentés par match**, dans la cible de volume du moteur (30 à 40, ticket 22). S'y ajoutent 15,4 pertes en conduite sans confrontation.

**Tirs en jeu ouvert selon la réception d'avant la conduite** (condition A1 du `57c`) :

| Classe | Conversion | Tirs | Part | Repère R-assist |
|---|---|---|---|---|
| Conduite après une passe | 14,1 % [12,3 ; 16,1] | 1 381 | 44,2 % | (assisté, 14,09 %) |
| Conduite après une récupération ou un rebond | 20,7 % [16,4 ; 25,6] | 299 | 9,6 % | — |
| **Non servis au sens strict** (conduite après récupération, récupérations, rebonds) | **20,2 % [17,0 ; 23,7]** (3,01 fois) | 639 | 20,5 % | 6,71 % |
| Servis au sens d'Opta (conduite après une passe comprise) | 15,8 % [14,4 ; 17,2] (1,12 fois) | 2 484 | 79,5 % | 14,09 % |

### Verdicts

- **(d) retenue** : dans les 30 derniers mètres, le porteur sort gagnant de 91,8 % de ses confrontations décidées, IC entièrement au-dessus de 52 %. La comparaison reste indicative. Une confrontation du moteur est une simple proximité (plus de 200 par match dans les 30 derniers mètres). Un dribble réel est une tentative du porteur ; on en compte quelques dizaines par match.
- **(t) retenue** : 93,9 % des confrontations décidées des 30 derniers mètres se terminent sans tacle tenté. Le taux de tentative est un taux par seconde (environ 0,047 par seconde à Aggression médiane, `attempt_tackle_probability`). Il est calé sur le volume de tacles (42,6 par match, dans la cible). Un défenseur au contact pendant une ou deux secondes ne tente donc presque jamais rien, et il ne gêne pas autrement le porteur (rapport de vitesse 0,72, `56`).
- **(u') retenue** : les tirs non servis au sens strict convertissent 20,2 %, soit 3,01 fois le repère, IC au-dessus de 6,71 %. En revanche, les conduites après une passe convertissent 14,1 %, au niveau du repère des tirs assistés. Au sens d'Opta, les tirs servis ne dépassent le repère que de 1,12 fois.

## Conclusion

1. **Le duel est passif, mais il n'explique pas l'excès de conversion des tirs servis.** Le porteur passe ses défenseurs neuf fois sur dix, faute de tentative. Pourtant, les tirs qui suivent une conduite après une passe convertissent comme le réel (14,1 % contre 14,09 %). Rendre le défenseur plus actif changerait la circulation du ballon et le nombre de tirs, mais pas le taux de conversion par tir, qui est le défaut mesuré au `56`. Monter le taux de tentative ferait aussi sortir le volume de tacles de sa cible (déjà 42,6 par match).
2. **L'excès se concentre sur les tirs non servis au sens strict** : récupérations, rebonds et conduites après récupération. Ils ne font que 20,5 % des tirs en jeu ouvert et convertissent 3 fois le repère. Au réel, environ la moitié des tirs ne seraient pas assistés : c'est un ordre de grandeur déduit des deux taux R-assist pour une conversion en jeu ouvert voisine de 10 %, non sourcé directement. Ordre de grandeur de l'excès, à titre indicatif : 6,39 tirs non servis par match × (20,2 − 6,71) % ≈ 0,86 but de trop par match, contre 24,84 tirs servis × (15,8 − 14,09) % ≈ 0,42 pour les tirs servis. Le repère n'est pas apparié par distance : au réel, les tirs non assistés sont surtout des frappes lointaines. Le `57c` notait déjà que les tirs après une récupération partent sans défenseur dans le cône dans 74 % des cas.
3. Réserve sur le repère R-assist : extrait seul, non apparié. Réserve sur R-duel : la définition diffère (tentative du porteur contre proximité).

**Ticket suivant proposé : `57e`, tirs après une récupération ou un rebond : où, en combien de temps, face à quelle défense (diagnostic).** C'est la classe qui porte l'excès.
1. Pour chaque tir non servi au sens strict, relever :
   - le lieu de la récupération (distance au but) ;
   - le temps et la distance entre la récupération et le tir ;
   - le nombre de défenseurs entre le ballon et le but au moment de la récupération, puis au moment du tir ;
   - la façon dont le ballon a été récupéré : tacle, interception, perte en conduite, rebond du gardien.
2. Repère : les tirs consécutifs aux récupérations hautes, à chercher (Opta, « high turnovers » : part des récupérations hautes suivies d'un tir, puis d'un but).
3. Constantes de correction proposées ensuite, selon le diagnostic : replacement défensif après la perte, ou pression sur le tir rapide.

La correction du duel passif est notée pour plus tard, sans constante à ce stade. Elle passerait par une contestation continue (le défenseur au contact ralentit le porteur ou lui fait perdre le ballon) plutôt que par plus de tacles, pour que le volume de tacles reste dans sa cible. Elle attend un repère réel de dépossession sous pression.

## Acceptance criteria

- [x] Seuils de mesure validés avant le code
- [x] Moteur inchangé (mêmes empreintes avec et sans relevé)
- [x] Confrontations par zone : tentative, réussite du tacle, réussite du porteur, avec IC 95 % par match
- [x] Verdicts (d) et (t)
- [x] Tirs « dribble » séparés selon la réception d'avant la conduite ; verdict (u')
- [x] Conclusion chiffrée et ticket de correction proposé
- [x] Suite complète passée, compte comparé à l'attendu (PC, en parallèle, 2 min 30 : 3 966 passés, 5 ignorés, soit 3 962 + 4 tests ajoutés)

## Durée

Estimé 2 h 10 ; réel environ 1 h 55 (− 12 %), non chronométré, estimé après coup. Temps machine hors total : relevé de 100 matchs (21,7 min, 10 processus), suite complète (2 min 30).

## Comments

- **04/12/2026, passage 1** : expert APPROVED, QC VALIDÉ, clôture VALIDÉ (base `2025cde`, fichiers `scripts/mesure_duels.py`, `tests/test_mesure_duels.py`).
  - Facultatifs de l'expert : A1, durée du relevé (21,7 min, et non 31) : corrigé ; A2, « pertes sans confrontation » mêle touches trop longues, preneurs hors confrontation et pertes isolées : à séparer si le `57e` réutilise ce compteur ; A3, part réelle des tirs non assistés non sourcée : présentée comme un ordre de grandeur déduit des deux taux R-assist (corrigé).
  - QC, non bloquants : durée du relevé (corrigée) ; formule de l'excès sans division par 100 (corrigée) ; un défenseur sorti des candidats est clos en « passé » (biais possible, sans effet sur (d) : 92 % même en comptant toutes les pertes isolées pour le défenseur).
  - Points à surveiller au `57e` (expert) : apparier le repère des tirs non assistés par distance ; ne pas monter le taux de tentative de tacle sans repère de dépossession sous pression.

