# 15c: Qualité de la tête : Heading

**Chantier :** `v2-realisme` (audit de réalisme du 05/11/2026, `spec.md`). **Priorité :** P2 (gagner le duel ne suffit pas à bien jouer le ballon). **Catégorie :** exécution.

**Constat vérifié :** voir 15b.

**What to build:** Le vainqueur du duel joue le ballon de la tête (tir, passe, dégagement) avec une précision et une puissance réglées par Heading ; la tête au but passe par la résolution physique du tir (05a).

**Attributs :** Heading

**Lien avec l'existant :** découpe (validée le 05/11/2026) de `v2-attributs-restants/01` : tête.

**Blocked by:** 15b (Duel aérien : taille, Jumping Reach, Strength au contact); 05a (Tir : le ballon part vers son point d'arrivée, le but n'est plus tiré au départ).

**Bloque :** 15d, 15f ; 31b (ajouté le 26/11/2026, audit des combinaisons).

**Repris du 15b (réserve A2 de l'expert, acceptée par le propriétaire le 28/11/2026, « A2 au 15c »)** : le receveur visé que le 15a2 juge non contesté garde son contact poitrine même quand un rival entre dans la fenêtre du duel ; poser `ball.aerial_contested = True` dans `match._wins_aerial_duel` dès qu'un rival est trouvé au premier vol, et tester qu'une réception disputée se fait de la tête.

**Décisions du propriétaire (29/11/2026, avant le code, par délégation : « Considère que je valide automatiquement toutes tes recommandations ainsi que tous les conseils d'experts. Allez dans le sens d'un réalisme optimal »)** :

| Constante | Valeur | Source |
|---|---|---|
| Quand la tête est jouée | le joueur de champ qui gagne un duel aérien (15b : rival trouvé dans la fenêtre, ou duel tranché plus tôt sur ce ballon) et touche le ballon à la tranche tête ne le contrôle pas, il le joue aussitôt ; sans rival, la tête reste un contrôle (inchangé) | conception |
| A2 | receveur visé qui allait à la poitrine (15a1) : si un adversaire peut lui disputer le ballon à l'instant où sa tête l'atteindrait, il l'attaque de la tête (ballon disputé) ; `ball.aerial_contested` posé aussi dans `_wins_aerial_duel` dès qu'un rival est trouvé | réserve A2 du 15b |
| Choix du geste | dans la surface qu'il attaque, à 12 m du but au plus (`HEADER_SHOT_RANGE_M`, ajouté après la 2e série : plus loin, les têtes au but partaient du bord de la surface, très excentrées, et ne cadraient pas) : tête au but ; dans la sienne : dégagement ; ailleurs : remise au coéquipier de champ le plus avancé, à 5-20 m, sans adversaire à moins de 2 m ; sinon dégagement | conception (Decisions et dégagement vers l'extérieur au 15d) |
| Puissance | vitesse de départ 19 / 22 / 25 m/s à Heading 11 / 55 / 99 (linéaire) ; remise : vitesse de la passe au sol pour la distance (`freinage.launch_speed`), plafonnée à celle de sa tête | tête « puissante » plus rapide que le ballon servi à 13,1 m/s (Central European Journal of Sport Sciences) ; par note : non trouvé ; calée en scène (ligne suivante) |
| Tête au but | résolution physique du tir (05a) ; Heading à la place de Finishing et Long Shots ; écart × 1,8 (`shooting.HEADER_SIGMA_FACTOR`) ; jamais dévissée ; vitesse ci-dessus ; xG neutre et qualité d'occasion tracés : ceux de la frappe au même endroit × 0,5 | conversion d'une tête ≈ la moitié d'une frappe à lieu égal ([StatsBomb](https://blogarchive.statsbomb.com/articles/soccer/how-do-headers-compare-to-shots/)) ; têtes converties en Premier League 9,9 à 12,2 % (2018-19 à 2020-21, premierleague.com, relevé par recherche web ; article exact non vérifié) ; calage scène `15c-calib.py` : rapport moyen 0,49 sur cinq endroits (0,86 à 6 m, 0,46 à 11 m, 0,27 à 14 m) |
| Remise, dégagement | direction : écart gaussien 20° / 12° / 5° à Heading 11 / 55 / 99 ; dégagement : en l'air, à l'opposé de son but, distance visée 20 / 28 / 35 m ; remise en l'air vers le coéquipier (sélection aérienne 15a2, hors-jeu jugé comme une passe) | non trouvé (ordres de grandeur) |
| Battu du duel | l'adversaire qui vient de perdre le duel (encore en l'air) ne gêne ni ne contre cette tête au but (ajouté après la 1re série : il en contrait 56 % en scène) ; les autres défenseurs comptent | conception |
| Parade d'une tête | vitesse du ballon repoussé calculée sur la vitesse de départ de la tête (au lieu de 30 m/s) | conséquence |

**Status:** livré (29/11/2026), validé expert + QC (réserve A1 acceptée par délégation du propriétaire, « Considère que je valide automatiquement toutes tes recommandations ainsi que tous les conseils d'experts », reportée au 15d avec A2 et A3)

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 20 min |
| Développement | 45 min |
| Tests unitaires et comportementaux | 30 min |
| Intégration et vérifications | 20 min |
| **Total (travail effectif)** | **1 h 55** |

Confiance : moyenne. Hypothèses : tête au but : vitesse plus faible qu'un tir du pied.
Temps machine, non compté : suite complète (environ 40 min).

## Tests

- **Comportementaux (profils comparés) :** Heading 99 contre 11 : têtes cadrées plus souvent

## Acceptance criteria

- [x] Constantes produit et chiffres réels (sourcés ou « non trouvé ») validés par le propriétaire avant le code
- [x] Effet de Heading mesuré en scène A/B
- [x] Rayon des attributs conforme à `docs/CARTE_ATTRIBUTS_V2.md`, sans double comptage ; test de rayon à jour
- [x] Durée réelle relevée, comparée à l'estimation et expliquée si l'écart dépasse 30 % (rapport de clôture et `docs/agents/suivi-estimations.md`)
- [x] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions
- [x] Suite V2 verte ; V1 inchangée ; compte de la suite complète comparé à l'attendu de `CLAUDE.md`

## Comments

**29/11/2026, implémentation.**

*Réestimation annoncée avant le code* : 2 h 50 (analyse 30 min, développement 50 min, tests 30 min, intégration 1 h : série de 50 matchs et documentation, sous-estimées depuis le 15a1).

*Code* : `v2engine/tete.py` (nouveau) : choix du geste (`choose_header`), puissance, direction, distance de dégagement selon Heading. `match._step_loose_ball` : un duel aérien disputé sur ce contact (rival trouvé, ou duel tranché plus tôt sur ce ballon) et un contact à la tranche tête : `_play_header` au lieu de `attempt_control`. Tête au but par le chemin du tir (`_execute`, action `_HeaderShot`, Heading à la place de Finishing et Long Shots, écart × 1,8, jamais dévissée, vitesse de la tête, parade à cette vitesse, battu du duel ni en pression ni en contre) ; remise et dégagement en l'air (`_launch_aerial`, nouvelle sélection aérienne 15a2, hors-jeu par `_flag_offside`, extrait du chemin de la passe sans changer l'ordre des tirages). Réserve A2 : le receveur visé qui allait à la poitrine attaque de la tête si un rival peut lui disputer le ballon à l'instant de sa tête ; `ball.aerial_contested` posé aussi dans `_wins_aerial_duel` dès qu'un rival est trouvé (qui rend désormais (garde le contact, duel disputé)). `shooting` : argument `header` (note Heading, `HEADER_SIGMA_FACTOR`, pas de dévissé) ; xG neutre et qualité tracés d'une tête : frappe au même endroit × 0,5 (`HEADER_XG_FACTOR`). Trace : `HeaderEvent` (`MatchTrace.headers`), `ShotEvent.header`, `ShotFlight.speed_mps` ; journal : la remise et le dégagement sont des événements `passe` précisés « remise de la tête » / « dégagement de la tête ». Indicateurs : têtes jouées par match et par geste, têtes au but, cadrées, converties, part des buts de la tête.

*Rayon* : Heading ne joue qu'une fois le ballon touché (puissance, direction, précision) ; arriver au ballon et gagner le duel restent à la taille, à Jumping Reach (hauteur) et à Strength ; Finishing et Long Shots ne sont pas lus sur une tête. Carte mise à jour ; Heading sort des exceptions de couverture et entre dans la liste de transition (aucun contexte du registre, ticket `v2-attributs-contextes/08`) ; garde des attributs : Heading annoncé avec effet.

*Tests* : `tests/test_v2_tete.py`, 13 tests. Calage en scène (`.scratch/v2-realisme/mesures/15c-calib.py`, `15c-calib.txt`, 2 000 tirs par endroit, gardien à 1 m de sa ligne, sans défenseur) : conversion tête / pied 0,86 à 6 m, 0,64 à 8 m excentré, 0,46 à 11 m, 0,23 à 11 m excentré, 0,27 à 14 m, **moyenne 0,49** (repère StatsBomb : environ 0,5). Scène A/B depuis 9 m, 300 tirages : **Heading 99 contre 11 : têtes cadrées plus souvent** (au moins 15 points d'écart, et plus de buts). Scène duel à 9 m du but, 150 tirages : aucun contre du battu (56 % de contres sans la règle). Choix du geste, repères des courbes, tête qui lit Heading et pas Finishing, dégagement plus long à 99 qu'à 11 (plus de 8 m d'écart moyen), réception disputée de la tête (A2), receveur seul à la poitrine, sans rival la tête reste un contrôle, déterminisme.

*Séries de 50 matchs* (graines 0 à 49, `bench_series 50 --processus 3`) ; avant = `15b-apres2` (même code `16f3748`, réutilisée). Trois séries « après » : `15c-apres1` (code sans la règle du battu : têtes au but 0,34 par match, 6 % cadrées), `15c-apres2` (avec : 0,36 par match, 11 % cadrées ; les têtes au but partaient de 15 à 19 m, à 8-12 m de l'axe), `15c-apres` (avec la portée de 12 m, retenue) ; comparaison appariée `15c-comparaison.txt` (et `-1`, `-2` pour les essais).

| Indicateur (par match) | Avant | Après |
|---|---|---|
| Têtes jouées sans contrôle | — | **8,3** (remises 83 %, dégagements 16 %, têtes au but 0,2 %) |
| Têtes au but | — | 0,02 (une en 50 matchs) |
| Réceptions contrôlées de la tête | 8,06 | 3,4 (− 4,6, significatif) |
| Réceptions « centre » | 8,96 | 7,5 (− 1,5, significatif) |
| Duels aériens | 8,2 | 9,8 (+ 1,6, significatif) |
| Passes longues réussies | 62,7 % | 64,7 % (bruit) |
| Buts | 4,36 | 4,10 (bruit) |
| Tirs par équipe, tirs cadrés, touches, corners, possession | | dans le bruit |

170 des 2 977 indicateurs (5,7 %) hors de l'intervalle à 95 %, l'ordre du hasard. Écarts expliqués :
- **têtes contrôlées − 4,6, « centres » − 1,5** : le gagnant d'un duel ne contrôle plus, il joue de la tête ;
- **duels + 1,6** : remises et dégagements de la tête relancent des ballons aériens, eux-mêmes disputés ; et le receveur disputé attaque désormais de la tête (A2), plus tôt.

*Constat* (pas de changement ce ticket) : **la tête au but n'existe presque pas en match** (1 en 50 matchs ; réel : environ 15 à 20 % des tirs), parce que le moteur ne lance presque aucun ballon aérien dans la zone des 12 m : pas de centres dans le jeu (`v2-attributs-restants/01`), corners et coups francs centrés (16d) encore sommaires. Le mécanisme est en place et calé en scène ; le volume viendra des centres. Les remises (83 % des têtes) sont nombreuses : la règle trouve presque toujours un coéquipier démarqué à 5-20 m ; le choix remettre / dégager selon Decisions est au 15d.

*Déterminisme* : empreintes complètes (`15c-empreinte.py`, graines 0 et 1) identiques sur deux exécutions : `b42c413747aef2b8`, `c940c5b83adf7034` (`15c-empreintes-1.txt`, `-2.txt`). V1 : aucun fichier touché.

*Suite complète* : **3 698 passés, 0 échoué, 0 ignoré, 14 désélectionnés** (19 min) : 3 684 attendus + 14 (13 de `test_v2_tete.py` ; 1 cas paramétré de `test_v2engine_garde_attributs.py`, Heading désormais annoncé avec effet).

*Incidents* : conflit de nom (`REMISE` importé de `tete` masquait le type d'événement du journal) trouvé par la suite V2 et corrigé avant toute série retenue (une série tuée) ; deux séries « après » refaites après diagnostic (battu du duel, portée de la tête au but).

*Durée* : estimée 1 h 55, réestimée 2 h 50 (annoncée) ; réelle environ 3 h 20, non chronométrée (horloge de la session hors attentes machine) : analyse 35 min (sources comprises), développement 1 h, tests 35 min, intégration 1 h 10 (deux diagnostics après série). + 18 % sur la réestimation (sous 30 %). Temps machine hors total : quatre séries de 50 matchs (une interrompue), deux passages des tests V2, deux suites complètes, calage, empreintes.

**Points à vérifier à l'écran** : sur une relance longue disputée, le gagnant du duel renvoie le ballon de la tête, sans arrêt, vers un coéquipier ou vers l'avant ; un dégagement de la tête monte puis retombe à 20-35 m.

**29/11/2026, clôture (passage 1)** : expert `APPROVED_WITH_RESERVATIONS` ; QC `VALIDÉ` ; clôture journalisée `VALIDÉ`.
- A1 [réserve] : le dégagement de la tête part à plat (18-20°, sommet 2 à 4 m) et roule bien au-delà de la distance visée (40 à 55 m au total, environ 26 % finissent en touche) ; correctif recommandé au 15d : vitesse de la tête comme vitesse totale, départ à 35-40°, distance par Heading en borne.
- A2 [facultatif] : `disputed` hérité de `ball.aerial_beaten` trop large (coéquipier du battu, gardien hors de sa surface) ; au 15d.
- A3 [facultatif] : le geste ignore la trajectoire d'arrivée ; au 15d avec Decisions.
- Réserves acceptées par le propriétaire (délégation du 29/11/2026, dans cette conversation : « Considère que je valide automatiquement toutes tes recommandations ainsi que tous les conseils d'experts ») ; conseil de l'expert suivi : correctifs au 15d.

