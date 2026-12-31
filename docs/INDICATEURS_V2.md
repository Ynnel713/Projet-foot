# Indicateurs de mesure du moteur V2

Référence du ticket `.scratch/v2-collectif/issues/01-banc-de-mesure-tactique.md`. Chaque indicateur est calculé par `scripts/measure_v2.py` sur N matchs à graines fixes.

**Principe (décision du propriétaire, 26/10/2026).** Les valeurs réelles sont des **indicateurs de calibration**, pas des objectifs. Les indicateurs sont lus comme des **distributions conditionnelles** (zone du ballon, score, minute ; phase de jeu une fois le ticket 03 livré), et pas comme une seule moyenne.

**Sources.** Les valeurs réelles des indicateurs tactiques viennent de la recherche documentaire fournie par le propriétaire le 26/10/2026. Les liens sont repris tels quels ; les chiffres sont à relire dans le texte intégral avant de servir de critère d'acceptation.

**Découpages communs.** Zone du ballon : tiers défensif, tiers médian, tiers offensif (du point de vue de l'équipe en possession). Score : mène, égalité, menée. Minute : tranches de 15 min. Situation de jeu (ticket v2-collectif/03) : possession installée, défense placée, transition offensive, transition défensive, dernier tiers ; pour les indicateurs autour du ballon, c'est la situation de l'équipe qui défend. La part du temps passée dans chaque situation est aussi rapportée.

## 1. Indicateurs classiques (cibles déjà validées)

| Indicateur | Définition | Unité | Cible |
|---|---|---|---|
| Passes par minute | Passes des deux équipes / minutes jouées | /min | 15-17 par minute de **jeu effectif** ; 10-11 par minute de match (941 passes par match, Premier League 2023-24) : à redéfinir, voir section 6, R7 |
| Temps par possession de joueur | Temps entre la prise et la perte du ballon par un joueur | s | 2-3 |
| Possession d'équipe | Temps entre deux changements d'équipe en possession | s | 11-16 |
| Passes par possession | Passes pendant une possession d'équipe | nombre | 3-5 |
| Passes réussies | Passes reçues par un coéquipier / passes | % | 70-90 |
| Passes chez l'adversaire | Passes reçues par un adversaire / passes | % | ≤ 25 |
| Receveur visé | Passes reçues par le coéquipier visé / passes | % | ≥ 50 |
| Passes longues | Passes de plus de 32 m : part et réussite | % | 10-19 % des passes, ~47 % réussies |
| Tirs | Tirs par équipe et par match | nombre | 8-15 |
| Tirs de près | Tirs pris à 16 m ou moins du centre du but adverse : part des tirs et nombre par équipe (ticket 23, demande du propriétaire) | %, nombre | Non trouvé pour ce seuil précis : ce n'est pas la statistique « tirs dans la surface » (surface = 16,5 m de profondeur × 40,3 m, soit 665 m², contre un demi-disque de 402 m² ici), donc pas de comparaison directe possible. Mesure moteur : 1,05 par équipe, 7,8 % des tirs. |
| Buts | Buts par match | nombre | 2-3,5 |
| Tacles | Tacles tentés par match | nombre | 30-40 |
| Hors-jeu | Hors-jeu sifflés par match, et par équipe | nombre | 3,2-3,5 par match, soit 1,6-1,8 par équipe (Ligue 1 2023-24 et 2024-25 ; 3,54 en Premier League 2024-25) |
| Remises en jeu | Touches, sorties de but, corners et engagements joués par match (ticket 29, `RestartEvent` de la trace) | nombre | touches ≈ 42 (PL 2018-19), corners ≈ 10 ; sorties de but : non trouvé ; critère du ticket 29 : touches 30-55, corners 6-14, sorties de but 8-25 |
| Remises jouées long | Part des remises dont le receveur visé est à plus de 25 m du preneur (`restart.LONG_RESTART_M`), par type | % | sorties de but : environ 50 % sortent de la surface (PL 2024-25, Opta) ; touches et corners : suivi |
| Issues du tir | Part des tirs tracés (`ShotEvent`, contrés et penaltys compris) cadrés (but, capté, repoussé, claqué), contrés, à côté, au-dessus, dévissés, et conversion (buts / tirs) (tickets 28b et 35b ; mesure du 35b sur 48 matchs : cadrés 32,4 %, à côté 26,1 %, au-dessus 20,9 %, dévissés 2,4 %) | % | cadrés 30-35 %, contrés 20-28 % (22,5 % Bundesliga 2015-16), conversion 10-11 % : ordres de grandeur du ticket 28 |
| Buts dans la surface | Part des buts marqués d'un tir parti de la surface de réparation (ticket 28b) | % | 80-90 % (ordre de grandeur du ticket 28) |
| Issues des arrêts | Part des arrêts captés, repoussés en jeu, claqués derrière la ligne (corner) ; arrêts par match (ticket 28b) | %, nombre | répartition non publiée (Opta la relève sans la publier) ; environ 20 % des corners viennent d'un arrêt (ordre de grandeur, sans méthode publiée) |
| Origine des tirs | Part des tirs selon la façon dont le tireur a eu le ballon : passe au sol, en retrait, en profondeur, centre, dribble (plus de 5 m porté), rebond, récupération, coup franc, penalty (ticket 28b) | % | suivi, pas de cible |
| Grosses occasions | Séquences dangereuses dont le pic de danger atteint 0,20 (`occasion.BIG_CHANCE_DANGER`), avec ou sans tir (`ChanceEvent` de la trace, ticket 28c) : nombre par match, part sans tir, danger moyen au pic, part par issue (tir et son issue, tacle, interception, gardien, dégagement, ballon non repris, danger retombé, ballon mort) et par origine. Danger d'une équipe à un instant : meilleure qualité d'occasion (28a) de ses joueurs de champ à 30 m du but ou moins, multipliée par la chance que le ballon leur parvienne (porteur 1 ; coéquipier : réussite de la passe, hors-jeu exclus ; ballon libre : course au ballon sur sa trajectoire, qualité lue au point de contact). Séquence : du premier instant à 0,10 ou plus jusqu'à la retombée sous 0,10, ou au tir. Mesure du 28c sur 50 matchs : 7,7 par match, 52 % sans tir | nombre, % | aucun chiffre réel pour cette définition large ; repère : les « big chances » d'Opta, tirs seulement, environ 3 à 5 par match (de mémoire, non sourcé) |
| Qualité moyenne de l'occasion | Moyenne, par tir tracé, de la chance de but de l'occasion au moment du tir (ticket 28a, contre compris) | probabilité | environ 0,10-0,11 (xG moyen d'un tir en Big 5, ordre de grandeur) |
| Temps de jeu effectif | 1 − temps de ballon mort / temps de match (ticket 29 ; durée réelle du match, temps additionnel compris, depuis le ticket v2-realisme/01d) | % | réel 53-56 % (CIES 2026) avec fautes, remplacements et blessures ; sans eux, critère du ticket 29 : 65-80 % |
| Fautes | Fautes commises par match, sifflées ou laissées en avantage (ticket 30, `FoulEvent` de la trace) ; aussi par profil (Aggression haute ou basse) | nombre | 21 (Premier League) à 26,4 (Ligue 1) par match ([CIES](https://football-observatory.com/Foul-analysis-at-big-5-league-level-from-2219), saison non précisée) ; critère du ticket 30 : 18-28 |
| Avantages acquis | Fautes laissées en avantage et non rappelées / fautes (ticket 30) | % | Non trouvé |
| Coups francs et penaltys | Coups francs et penaltys sifflés par match (ticket 30) | nombre | penaltys environ 0,34 par match (Ligue 1 2023-24 : 105 penaltys) ; critère du ticket 30 : 0,15-0,5 |
| Coups francs frappés au but | Coups francs joués dans le dernier tiers adverse (35 m) et frappés directement / coups francs joués dans ce tiers (ticket 30) | % | environ 19 % (Manchester City, Opta, [The Analyst](https://theanalyst.com/articles/free-kicks-why-are-teams-not-shooting-as-much)) ; critère du ticket 30 : 10-25 % |
| Gravité des fautes | Part des fautes inconsidérées (jaune) et avec excès d'engagement (rouge), loi 12 (ticket 30, pour les cartons du ticket `v2-attributs-restants/09a`) | % | Non trouvé ; constantes 12 % et 0,5 % |
| Choix du porteur | Part de passes, conduites et tirs | % | suivi |
| Distance | Km par joueur de champ, par poste | km | 9-14 ; ordre des postes de Bradley 2009 ; 10,2 à 12,0 km par poste (section 6, R4) |
| Haute intensité, en distance (ticket v2-realisme/01d) | Distance des joueurs de champ au-dessus de 19,8 km/h / distance totale ; et distance au-dessus de 19,8 km/h par joueur, par poste | %, m | 6-10 % ; 586 à 1 113 m par poste (section 6, R6) |
| Temps au-dessus de 25 km/h (ticket v2-realisme/01d) | Temps cumulé des joueurs de champ au-dessus de 25 km/h / temps cumulé | % | suivi |
| Sprints (ticket v2-realisme/01d) | Passages au-dessus de 25 km/h tenus au moins 1 s, par joueur de champ et par match, et par poste | nombre | suivi, pas de repère sourcé |
| Passes par match (ticket v2-realisme/01d) | Passes tentées des deux équipes / matchs ; et passes / minutes de jeu effectif (durée réelle du match, temps additionnel compris, moins le ballon mort) | nombre, /min | 890-940 par match ; 15-17 par minute de jeu effectif (section 6, R7) |
| Haute intensité | Part de la distance au-dessus de 25 km/h ; part du temps au-dessus de 19,8 km/h | % | 2-3 ; 2-5 (la source mesure la distance au-dessus de 19,8 km/h : à redéfinir, voir section 6, R6) |
| Baisse de fin de match | Course au-dessus de 19,8 km/h : dernier quart d'heure contre premier | % | 10-30 |

## 2. Indicateurs tactiques

| # | Indicateur | Définition | Unité | Valeur réelle |
|---|---|---|---|---|
| 1 | Longueur et largeur d'équipe | Écart en x et en y entre joueurs de champ extrêmes, avec et sans ballon | m | Environ 31-46 m de long et 35-48 m de large en match professionnel ; bloc médian de la Coupe du monde 2022 : 27,2 × 40,1 m ([PMC8805357](https://pmc.ncbi.nlm.nih.gov/articles/PMC8805357/), [FIFA](https://www.fifatrainingcentre.com/en/fwc2022/technical-and-tactical-analysis/controlling-the-game-without-the-ball--the-mid-block-and-compactness.php)) |
| 1b | Surface et stretch index | Aire de l'enveloppe convexe des joueurs de champ ; distance moyenne des joueurs au centre de l'équipe | m², m | Suivi |
| 2 | Distance entre lignes | Joueurs de champ regroupés en 3 lignes selon x ; écart entre lignes successives | m | Défense-milieu 10,2 ± 3,8 m ; milieu-attaque 13,3 ± 4,2 m ([Forcher et al. 2023](https://pure.rug.nl/ws/portalfiles/portal/1058208693/forcher-et-al-2023-is-a-compact-organization-important-for-defensive-success-in-elite-soccer-analysis-based-on-player.pdf), [PMC12511544](https://pmc.ncbi.nlm.nih.gov/articles/PMC12511544/)) |
| 1c | Suivi du ballon par le bloc | Pente de la droite des moindres carrés du centre d'équipe (joueurs de champ) en fonction de la position du ballon, en longueur et en largeur, par match (ticket 04) | sans unité | Le centre suit surtout le ballon dans la longueur (Frencken et al. 2012, cité au ticket 04) ; pente non trouvée |
| 2c | Écart ligne-ballon | Sans ballon, distance entre le ballon et la ligne défensive, dans l'axe ; aussi selon que le porteur est pressé (défenseur à moins de 3 m) ou libre (9 m ou plus) (ticket 05) | m | Médiane 27,6 m, la moitié des cas entre 18 et 37 m ([arXiv 2511.06191](https://arxiv.org/html/2511.06191v1)) |
| 2d | Passes en profondeur | Passes dont le receveur est au-delà du dernier défenseur de champ adverse : part et réussite (ticket 05) | % | Non trouvé |
| 2b | Hauteur du bloc | Position x moyenne de la ligne défensive, depuis son propre but | m | Suivi |
| 3 | Compacité autour du ballon | Distance moyenne au ballon des 5 défenseurs les plus proches | m | Légèrement plus compacte sur les séquences défensives réussies, effet faible ([Forcher et al. 2023](https://research.rug.nl/en/publications/is-a-compact-organization-important-for-defensive-success-in-elit/)) |
| 3b | Supériorité locale | Défenseurs moins attaquants dans un rayon de 10 m autour du ballon | nombre | Supériorité à 10 m : récupération en moins de 5 s portée de 30,2 % à 36,2 % ([PMC13581790](https://pmc.ncbi.nlm.nih.gov/articles/PMC13581790/)) |
| 4 | Solutions de passe ouvertes | À chaque décision du porteur, coéquipiers dont la probabilité de réception sans interception dépasse un seuil de disponibilité (0,7 depuis le ticket 06, 0,5 avant) | nombre | Pas de moyenne universelle ; méthode par probabilité de réception ([Springer 2022](https://link.springer.com/article/10.1007/s10618-022-00827-2)) |
| 5 | Défense préventive | En possession, joueurs de champ derrière le ballon, comparés aux attaquants adverses dans cette zone ; et, 1 s après une perte, part des cas avec 4 joueurs ou plus derrière le ballon | nombre, % | 3,70 défenseurs contre 2,01 attaquants en moyenne ; 4 ou plus à 1 s : signal favorable au contre-pressing ([PMC13581790](https://pmc.ncbi.nlm.nih.gov/articles/PMC13581790/), [Springer 2021](https://link.springer.com/article/10.1007/s10618-021-00763-7)) |
| 6 | Récupération après une perte | Temps entre la perte et la reprise, en classes 0-5 s, 5-12 s, 12-15 s, plus de 15 s | % par classe | Bundesliga : 30,2 % en moins de 5 s sans supériorité locale ([PMC13581790](https://pmc.ncbi.nlm.nih.gov/articles/PMC13581790/)) |
| 7 | Repli après une perte | Trois mesures distinctes : latence (délai avant que le centre de l'équipe recule à plus de 1 m/s), vitesse de recul, temps pour reformer le bloc (longueur revenue sous sa valeur défensive médiane) ; depuis le ticket v2-collectif/10, vitesse vers son but, 1,5 s après la perte, des joueurs qui étaient devant le ballon (aussi par profil) | s, m/s, s | Pas de valeur publique robuste ; Bundesliga 2010/11 : les meilleures équipes récupèrent le ballon environ 1 s plus vite que les autres (Vogelbein, Nopp et Hökelmann 2014, temps de récupération, pas de réaction) |
| 8 | Pertes en transition | Ballon reperdu moins de 5 s après une récupération : nombre par match et part des récupérations, par zone | /match, % | Définition cohérente avec la littérature ([PubMed 38045740](https://pubmed.ncbi.nlm.nih.gov/38045740/)) |
| 9 | Couverture du presseur | Part du temps de pressing pendant lequel un second défenseur est dans la zone de couverture : ellipse orientée vers le but, d'environ 3 m derrière le porteur à 9 m devant lui | % | Zone de pression elliptique selon l'angle ([KIT](https://publikationen.bibliothek.kit.edu/1000187744/170106643), [PMC5968892](https://pmc.ncbi.nlm.nih.gov/articles/PMC5968892/)) |
| 10 | Appels et redondance | Appel : course de plus de 0,7 s au-dessus de 15 km/h d'un coéquipier du porteur ; appels par joueur et par match, par poste ; part des appels simultanés visant la même zone (moins de 5 m) | /joueur/match, % | 15,1 appels par joueur et par match, de 5,5 (défenseurs centraux) à 19,2 (milieux offensifs) ([CIES, rapport mensuel n° 88, octobre 2023](https://football-observatory.com/IMG/sites/mr/mr88/en/), données SkillCorner ; la référence PLOS One 2022 citée auparavant est une revue systématique qui ne contient pas ces chiffres, voir section 6, R5) |
| 11 | Occasions de contre | Tirs dans les 15 s après une récupération, séparés selon la zone de récupération : son propre camp (contre-attaque) ou camp adverse (récupération haute) | /match | Fenêtre de 15 s jusqu'au tir ([FIFA EFI](https://www.fifatrainingcentre.com/media/native/tournaments/womens-world-cup/2023/FIFA%20Enhanced%20Football%20Intelligence%20(EFI)%20Explainations_EN%20v1.1.pdf)) |
| 12 | Passe sans gain suivie d'une passe qui fait avancer (C2) | Passe réussie qui rapproche le receveur du but de moins de 5 m, suivie d'une passe du receveur (réussie ou non) qui gagne 10 m ou casse une ligne adverse (la moyenne d'une ligne est entre le passeur et la cible) (tickets 13 et 14) | % | Non trouvé ; 39 % visé, renvoyé au ticket 22 |
| 13 | Retour au passeur et une-deux | Passe réussie dont le receveur rend le ballon au passeur dans les 3 s (passe de retour réussie ou non) ; une-deux si le ballon a avancé de 5 m ou plus entre le départ de la première passe et l'arrivée de la seconde (ticket 14) | %, /équipe/match | Fréquence des une-deux non trouvée |
| 14 | Troisième homme | Passe réussie suivie de la passe prévue par le passeur (plan de passe), réussie. Vaut 0 sans plan : ne se compare pas entre les deux modes (ticket 14) | /équipe/match | Une à deux attaques réussies par match pour les meilleures équipes, définition plus étroite ([Footballytics](https://www.footballytics.ch/post/tactics-and-data-outplay-opponents-with-pass-combinations)) |
| 15 | Triangles | À une décision du porteur, deux coéquipiers à 30 m ou moins, les trois passes du triangle à 0,7 ou plus, angle au porteur de 20 à 160 degrés : part des décisions avec au moins un triangle (ticket 14) | % | Non trouvé |
| 16 | Plans de passe | Plans lus par match, hors contre-attaque, et leur sort : tenus, abandonnés (cible vue, ligne fermée), abandonnés (cible hors de la Vision ou hors-jeu évident), refusés (Teamwork) (ticket 14) | /match, % | Mesure interne |
| 17 | Épisodes APPEL | Épisodes du rôle `APPEL` (rôle APPEL après un autre rôle, `Collector.on_role`), par joueur et par 90 min, par poste. À distinguer de #10 : #10 compte les courses rapides de n'importe quel coéquipier, #17 les appels que le moteur a **décidés** (ticket v2-realisme/02h, réserve A1 du 02g) | /joueur/90 min | Pas de repère (le repère CIES de #10 juge la course, pas la décision) |
| 18 | Rôle des appels du banc | Part des appels de #10 selon le rôle du joueur au **départ** de la course (`appel`, `tenir sa place`, `replacement`, `soutien`…) : mesure la part du replacement à pleine vitesse comptée comme appel (02h) | % | Mesure interne |
| 19 | Appelants simultanés | Joueurs de l'équipe en possession au rôle `APPEL` au même tick, par situation de jeu : moyenne sur les instants de possession, maximum d'un match et maximum de la série (02h). À lire contre `cerveau.CALLER_CAP` (2, 3, 3) ; la situation du banc est la situation réelle, celle du moteur est la situation perçue (en retard) | nombre | Mesure interne |
| 20 | Alternance APPEL / TENIR dans une possession | Passages direct APPEL → TENIR ou TENIR → APPEL d'un joueur au sein d'une même possession (un autre rôle entre les deux interrompt la suite) ; part des états qui se terminent en moins de 1,5 s (02h, réserve A2 du 02g). Le compteur du 02g (`alternances appel / tenir`) mélange les possessions successives et reste rapporté | /joueur/match, % | Diagnostic du 02g : 24 % de moins de 1,5 s (10 min, 1 match, autre définition) |
| 21 | Appelant retenu et passe ouverte | À chaque seconde d'une possession, part des joueurs au rôle `APPEL` dont la passe du porteur a une chance de réception d'au moins 0,7 à moins de 40 m (02h, réserve A3 du 02g, filtre « espace exploitable » non réalisé) | % | Mesure interne |
| 22 | Place moyenne par poste | Profondeur (m depuis sa propre ligne de but) et côté (m depuis l'axe, négatif = gauche de l'équipe vu de son but, convention de `formation._LANE`) des joueurs de champ, moyennés par joueur puis par poste, avec et sans ballon (échantillon toutes les secondes, 02h) | m | Pas de repère sourcé |
| 23 | Part du temps du côté de son poste | Pour LB, AG (côté gauche) et RB, AD (côté droit) : part des échantillons où le joueur est du bon côté de l'axe ; aussi hors transition (situations ni `transition offensive` ni `transition défensive`) (02h) | % | Seuil de contrôle du ticket 02h : plus de 90 % hors transition (à valider) |
| 24 | Passes de première (ticket `v2-collectif/31a`) | Part des passes décidées jouées de première, sans contrôle (`DecisionRecord.one_touch`), et par match ; part de ces passes non perdues, contre la chance évaluée à leur départ (même calcul que la décision, précision du geste comprise) | %, nombre | 7,4 à 9,3 % des passes au pied du jeu courant (calcul du 13/11/2026 sur les données ouvertes StatsBomb, 45 matchs, Ligue 1 et Premier League 2015-16, Bundesliga 2023-24 : passe au moment de la réception, écart de 0,0 s, méthode StatsBomb) |
| 25 | Contrôles orientés (ticket `v2-collectif/31b`) | Part des contrôles réussis tirés orientés, hors receveurs qui pensent à jouer de première (`ReceptionEvent.oriented`) ; avec le temps par possession de joueur, qui doit rester proche de sa valeur d'avant (temps moyen attendu inchangé) | % | Non trouvée |
| 26 | Contrôle d'un ballon dur (ticket `v2-collectif/31c`) | Part des contrôles d'un ballon reçu à plus de 12 m/s (`ReceptionEvent.ball_speed_mps`, mesure seule), et part de ces contrôles qui sont orientés | % | Non trouvée |
| 27 | Temps de possession individuelle par type de réception (ticket `v2-realisme/07d`) | Durée de la possession du joueur qui commence au tick de sa réception, par type de réception au contact (de face, de profil, dos au jeu, 07c) et selon que le contrôle est orienté ou non, plus le groupe « à l'aveugle » (ballon reçu dans le dos d'un joueur non lancé, `ReceptionEvent.blind`) ; part des contrôles appariés à une possession ; hors receveurs qui pensent à jouer de première ; part de chaque type parmi les contrôles appariés | s, % | Temps par possession de joueur : 2-3 s (section 1) ; par type : non trouvé |
| 28 | Validation de l'orientation (ticket `v2-realisme/07g`) | (a) Type de réception par poste : part de face, de profil, dos au jeu des contrôles de chaque poste, hors receveurs qui pensent à jouer de première ; (b) délai moyen de rotation avant la passe ou le tir, rotations nulles comprises (à côté de la durée quand il y en a une, 07e) ; (c) défenseurs (DC, LB, RB) : part du temps en mouvement (plus de 1 m/s) passée à reculons (plus de 135° entre le cap et la vitesse), vitesse moyenne et maximale à reculons, distance à reculons par joueur et par 90 min ; (d) contrôles à l'aveugle d'un joueur dont le corps est tourné vers sa course (`ReceptionEvent.facing_run`, mesure seule), part des contrôles à l'aveugle ; (e) changements du choix course / ballon du cap (07b) par joueur et par minute, et part de ces changements défaits en moins de 0,5 s (cap qui tremble) | %, s, m/s, m, nombre | Non trouvés (vitesse à reculons : 29 % plus lent que vers l'avant sur 20 m, J Sports Sci 2021, déjà cité au 07b) |

**Plus tard, dans les tickets concernés** (ils demandent des mécanismes qui n'existent pas encore) : temps d'arrivée du défenseur (ticket 09), lignes adverses cassées et valeur de l'espace créé (ticket 13 : mesurées hors du banc, dans le ticket ; lignes cassées intégrées au banc au ticket 14, valeur de l'espace créé encore hors du banc), contrôle de la profondeur (ticket 05), indicateurs par phase de jeu (ticket 03), conditionnement par style tactique et qualité relative des équipes (ticket 22).

## 3. Seuils de mesure

Ils définissent la mesure et ne changent pas le jeu (`scripts/v2_indicators.py`). Ceux qui sont marqués « proposé » sont soumis à la validation du propriétaire.

| Seuil | Valeur | Origine |
|---|---|---|
| Solutions de passe : probabilité de réception | ≥ 0,7 (ticket 06, 30/10/2026 ; 0,5 avant, sur la zone plate de la courbe de duel) | Recherche du propriétaire |
| Solutions de passe faciles : probabilité de réception | ≥ 0,8 | Validé par le propriétaire (31/10/2026, ticket 08) |
| Solutions de passe : portée | ≤ 40 m | Proposé |
| Presseur : distance au porteur | < 3 m | Proposé |
| Ellipse de couverture | 3 m derrière le porteur à 9 m devant, demi-largeur 4 m | Recherche du propriétaire ; demi-largeur proposée |
| Supériorité locale : rayon | 10 m | Recherche du propriétaire |
| Compacité autour du ballon | 5 défenseurs les plus proches | Forcher et al. 2023 |
| Appel | > 0,7 s au-dessus de 15 km/h, créant une option de passe (ou conclu par la réception) ; aussi ramené à 90 min (× 5 400 s / durée du match), comme la source (ticket v2-realisme/01d) | CIES n° 88 (section 6, R5) |
| Sprint | Au-dessus de 25 km/h pendant au moins 1 s (un sprint encore en cours au coup de sifflet final compte) | Proposé (ticket v2-realisme/01d), accepté d'office par le propriétaire |
| Appels redondants | Simultanés, finissant à moins de 5 m l'un de l'autre | Proposé |
| Alternance courte APPEL / TENIR | État qui se termine en moins de 1,5 s (`SHORT_SWITCH_S`) | Proposé (ticket v2-realisme/02h), accepté d'office par le propriétaire |
| Côté de son poste | Du bon côté de l'axe du terrain (y = 34 m), échantillon toutes les secondes, vu de son propre but | Proposé (ticket v2-realisme/02h), accepté d'office par le propriétaire |
| Perte en transition | < 5 s après la récupération | Recherche du propriétaire |
| Occasion de contre | Tir < 15 s après la récupération | Recherche du propriétaire |
| Repli : seuil de recul, fenêtre de suivi | 1 m/s ; 10 s | Proposé |
| Repli : bloc reformé | Longueur revenue sous sa médiane sans ballon du match, si elle la dépassait à la perte | Proposé |
| Passe longue | > 32 m | Opta |
| Grosse occasion : pic de danger | ≥ 0,20 (chance de but d'un face-à-face à 8-9 m, gardien sur sa ligne) ; séquence ouverte à 0,10 ; course au ballon libre : retard de r s → exp(−r / 0,2), passe adverse en vol disputée seulement par ceux qui l'ont lue | Proposé (ticket 28c), accepté d'office par le propriétaire. Défini dans le moteur (`v2engine/occasion.py`) mais sans effet sur le jeu |

**Cas particuliers.** Un but clôt la possession : l'engagement n'est compté ni comme une perte ni comme une récupération. Un appel interrompu par une perte de balle n'est pas compté. Les lignes sont obtenues en coupant aux deux plus grands écarts de profondeur : la coupe est fragile quand un attaquant est isolé (4-2-3-1).

## 4. Tests tactiques

- **Scénario rejouable** : positions de départ fixées, événement forcé (exemple : le latéral droit monte, le ballon est perdu), N graines ; un indicateur comparé avec et sans le mécanisme testé.
- **Profils** : un attribut forcé à 99 pour une équipe et à 11 pour l'autre, puis les rôles inversés pour neutraliser l'avantage du terrain.
- **Diversité** : dispersion des indicateurs d'une graine à l'autre, ni nulle ni excessive.
- **Déterminisme** : même graine, mêmes chiffres.

## 5. Mesure de référence (moteur à `07f33b3`, 26/10/2026)

`uv run python -m scripts.measure_v2 20` (graines 20260923 à 20260942). Point de comparaison pour les tickets suivants ; le découpage par zone, score et minute s'obtient avec `--detail`.

| Indicateur | Référence | Valeur réelle |
|---|---|---|
| Passes par minute | 15,1 | 15-17 |
| Passes réussies / chez l'adversaire | 75,5 % / 24,4 % | 70-90 % / ≤ 25 % |
| Receveur visé | 54,9 % | ≥ 50 % |
| Passes longues : part / réussite | 2,2 % / 81 % | 10-19 % / ~47 % |
| Tirs par équipe / buts par match | 11,4 / 3,65 | 8-15 / 2-3,5 |
| Tacles par match | 38,4 | 30-40 |
| Temps par possession de joueur / possession d'équipe | 2,0 s / 14,7 s | 2-3 s / 11-16 s |
| Km par joueur de champ | 24,3 (défenseurs centraux 20,2, avant-centres 32,5) | 9-14 |
| Distance au-dessus de 25 km/h / temps au-dessus de 19,8 km/h | 45 % / 37 % | 2-3 % / 2-5 % |
| Baisse de la course intense en fin de match | 18 % | 10-30 % |
| Longueur × largeur sans ballon | 45,0 × 35,9 m | 31-46 × 35-48 m |
| Défense-milieu / milieu-attaque (sans ballon) | 16,7 / 23,4 m | 10,2 / 13,3 m |
| Compacité autour du ballon | 19,6 m | — |
| Supériorité locale des défenseurs | -0,5 | — |
| Défense préventive : joueurs derrière le ballon / adversaires | 8,0 / 1,3 | 3,7 / 2,0 |
| 4 joueurs ou plus derrière le ballon 1 s après la perte | 98 % | — |
| Récupération 0-5 s / 5-12 s / 12-15 s / plus de 15 s | 33 / 26 / 8 / 34 % | 30 % en moins de 5 s |
| Pertes en transition (part des récupérations) | 32 % | — |
| Tirs de contre par match (récupération dans son camp / camp adverse) | 0,25 / 21,3 | — |
| Repli : latence / vitesse de recul / bloc reformé | 1,6 s / -0,25 m/s / 2,9 s | — |
| Couverture du presseur | 56 % | — |
| Solutions de passe ouvertes | 5,4 | — |
| Appels par joueur et par match | 156 (défenseurs centraux) à 507 (avant-centres) | 5,5 à 19,2 |
| Appels redondants | 28 % | — |

**Profils (20 matchs, 10 affiches jouées deux fois, rôles inversés).** Work Rate 99 contre 11 : chiffres identiques, car le moteur à `07f33b3` n'utilise pas encore Work Rate. Cela confirme que le plan d'expérience n'introduit pas d'écart parasite. Off the Ball 99 contre 11 : 271 contre 227 appels par joueur, 18,0 contre 11,1 km de course intense, 26,5 contre 19,5 km.

**Lecture.** Les écarts aux valeurs réelles reflètent les défauts connus du moteur actuel (tout le monde sprinte, bloc figé, personne ne couvre) que le chantier « intelligence collective » doit corriger : ce ne sont pas des cibles à régler une par une.

**Situations de jeu (ticket v2-collectif/03, 20 matchs, moteur à `4205ab9`).** Part du temps, deux équipes confondues : possession installée 29 %, défense placée 30 %, transition défensive 20 %, transition offensive 19 %, dernier tiers 2 %. Valeur réelle comparable : non trouvée ; le dernier tiers, très bas, est à surveiller quand le soutien du porteur et les appels (tickets 06 et 16) changeront la progression.

**Bloc de référence dynamique (ticket v2-collectif/04, 20 matchs, 27/10/2026).** Avant → après : bloc sans ballon 45,0 × 35,9 → 40,9 × 41,2 m ; avec ballon 38,2 × 39,0 → 42,5 × 48,7 m ; défense-milieu / milieu-attaque sans ballon 16,7 / 23,3 → 16,7 / 18,8 m ; suivi du ballon (pente, longueur / largeur) 0,15 / 0,16 → 0,54 / 0,40 ; compacité autour du ballon 19,6 → 13,7 m ; couverture du presseur 56 → 69 % ; passes 15,1 → 16,8 par minute ; passes chez l'adversaire 24,6 → 30,6 % ; tirs 11,1 → 13,7 par équipe ; buts 3,45 → 3,0 ; tacles 39,5 → 52,0 ; km par joueur 24,3 → 25,8 ; dernier tiers 2 → 6 % du temps. Profils : Positioning 99 contre 11, écart-type défense-milieu 4,68 contre 5,01 m ; Teamwork 99 contre 11, stretch index 19,85 contre 19,94 m (critère reporté au ticket 07).

**Hauteur de la ligne défensive (ticket v2-collectif/05, 20 matchs, 27/10/2026).** Ticket 04 → ticket 05 : hauteur de ligne sans ballon 16,7 → 32,7 m ; écart ligne-ballon 35,5 → 18,8 m ; défense-milieu / milieu-attaque sans ballon 16,7 / 18,8 → 13,0 / 13,4 m ; longueur sans ballon 40,9 → 30,1 m ; compacité autour du ballon 13,7 → 7,5 m ; passes en profondeur 4,1 % (réussies à 66 %) ; passes chez l'adversaire 30,6 → 33,8 % ; tirs 13,7 → 18,1 par équipe ; buts 3,0 → 4,7 ; tirs de contre (récupération dans son camp) 4,8 → 9,5 ; tacles 52 → 58 ; km par joueur 25,8 → 30,6. Écart sur tirs et buts reporté aux tickets 10 et 23. Profil Pace 99 contre 11 : ligne à 38,9 contre 27,1 m.

**Hors-jeu (ticket v2-collectif/23, 20 matchs, 28/10/2026).** Ticket 05 → ticket 23 (après la deuxième passe du 28/10/2026, le passeur n'est plus omniscient) : tirs 18,1 → 13,5 par équipe (fourchette réelle 8-15) ; buts 4,7 → 3,65 par match (2-3,5, donc légèrement au-dessus) ; tirs de contre après récupération dans son camp 9,5 → 5,6, dans le camp adverse 20,0 → 15,5 ; hors-jeu 3,65 par match, soit 1,83 par équipe (réel 3,2-3,5 par match, 1,6-1,8 par équipe) ; hauteur de ligne sans ballon 32,7 → 33,4 m ; écart ligne-ballon 18,8 → 17,8 m ; longueur sans ballon 30,1 → 30,3 m ; compacité autour du ballon 7,5 → 7,4 m ; passes par minute 16,8 → 17,3 ; passes chez l'adversaire 33,8 → 33,9 % ; passes en profondeur 4,1 → 0,9 % (valeur réelle non trouvée : l'attaquant est tenu derrière la ligne, donc moins de passes reçues au-delà du dernier défenseur ; cause mesurée, voir plus bas) ; tirs de près (16 m ou moins) 1,05 par équipe, soit 7,8 % des tirs ; tacles 58 → 59,9 ; km par joueur 30,6 → 30,5. Le hors-jeu fait **baisser** les tirs de contre au lieu de les faire exploser : le porteur ne sert plus un coéquipier qu'il voit nettement au-delà de la ligne (`PASS_OFFSIDE_MARGIN_M`, 0,5 m), et sans ce filtre le moteur en était à 21,5 hors-jeu et 28 tirs de contre par match (21,5 → 3,5 hors-jeu ; un seuil de 1 m laissait encore 7,5).

**Correction de la deuxième passe (29/10/2026, option S2 choisie par le propriétaire).** Le seuil du passeur grandissait avec la Vision, alors que tout ce qu'il dépasse la tolérance de l'arbitre est une passe sifflée : 5,52 passes vers un hors-jeu pour 1 000 passes à Vision 70 et plus, contre 1,55 à 50-69. Il devient un angle mort qui se resserre avec la Vision (0,79 m à 11, 0,5 m à 63,4, 0,3 m à 100). Mesure sur 20 matchs, mêmes graines : hors-jeu 3,65 → **3,1 par match, 1,55 par équipe** (réel 3,2-3,5 et 1,6-1,8, donc juste en dessous) ; passes vers un hors-jeu pour 1 000 : 6,39 (Vision < 50), 2,42 (50-69), 2,48 (70 et plus) ; tirs 13,2 par équipe ; buts 3,45 par match ; tirs de contre 5,55 (récupération dans son camp). Les chiffres de la deuxième passe ci-dessus (3,65 hors-jeu) sont ceux d'avant la correction ; les écarts autres que le hors-jeu ne sont pas attribuables (paragraphe suivant).

**Point d'ancrage du seuil du passeur (deuxième passe).** Le seuil moyen de 0,5 m devait rester 0,5 m après modulation par la Vision : il faut donc l'ancrer sur la Vision **moyenne des joueurs**, et non sur le milieu de l'échelle 11-99 (55). Mesuré sur la base (`uv run python -m scripts.vision_moyenne`) : 63,4 pour les 198 titulaires de Ligue 1 (joueurs sans attributs comptés 60, comme dans le moteur). Ancré sur 55, le seuil moyen montait à 0,58 m et le hors-jeu à 4,45 par match (20 matchs) ; ancré sur 63,4, il revient à 3,65. C'est la seule comparaison attribuable de cette passe : même code, une seule constante changée. L'erreur de lecture de la ligne est un second levier, volontairement modeste (0,25 m à Vision 0, 0,05 m à 99), à calibrer au ticket 22.

**Attribution des écarts (à lire avant les chiffres).** Le moteur est déterministe à graines fixes, mais le tirage de l'erreur de lecture consomme le flux aléatoire du match : il décale donc les scores de tous les matchs suivants. Les écarts entre la première et la deuxième passe (tacles 64,9 → 59,9, tirs 14,4 → 13,5, buts 3,25 → 3,65, hors-jeu 3,5 → 3,65) **ne sont donc pas attribuables** à la modulation par la Vision ; ils donnent un ordre de grandeur, pas une mesure d'effet. Pour un effet propre, il faudra un flux aléatoire dédié au tirage de perception (à faire au ticket 22).

**Réserve transmise au ticket 22 (validée par le propriétaire le 28/10/2026).** Les tacles sont à 59,9 par match alors que la valeur réelle est de 30 à 40 : la dérive ne vient pas du hors-jeu (elle est continue depuis le ticket 04 : 52 → 58), il faudra regarder du côté de la décision de tenter le tacle (Aggression, `should_attempt_tackle`) et de la densité des duels. Non traitée ici.

**Rôles défensifs (ticket v2-collectif/07, 10 matchs, 30/10/2026).** Avant (`4d71418`) → après : défenseurs à moins de 3 m du porteur 2,95 → 1,45 en moyenne, 3 ou plus 49 → 13 % des instants ; tirs 17,75 → 11,25 par équipe ; buts 5,3 → 1,4 par match (sous la fourchette réelle de 2-3,5) ; tacles 86 → 72,4 ; passes réussies 64,3 → 70,5 % ; hors-jeu 1,1 → 0,9 par match ; couverture du presseur (toutes zones) 79,5 → 70,4 %, la couverture n'existant plus que dans la moitié défendue ; km par joueur de champ 23,2 → 20,7. Profils : Marking 99 contre 11, distance marqueur-attaquant 4,21 contre 5,74 m (médianes, 4 matchs) ; Teamwork 99 contre 11, plus compact sur 5 affiches sur 5 (stretch index, Δ +0,26 m). Stabilité des rôles (4 matchs) : 0 % de ping-pong pour le presseur, 3,7 % pour le marqueur. Pendant une passe en vol (36 % du temps de jeu), aucun rôle défensif n'est encore attribué : reporté au ticket 09.

**Appelants et alternance (ticket v2-realisme/02g, 50 matchs, 06/11/2026, moteur à la base `a86589a` plus 02g).** Nouvel indicateur du banc : `alternances appel / tenir par joueur et par match` (passages de `APPEL` à `TENIR` ou l'inverse, `Collector.on_role`). Mesure : 136 par joueur et par match, soit un passage environ toutes les 40 s ; sur 10 minutes, 297 passages dont 24 % de moins de 1,5 s. Appels par joueur et par 90 min 48,5 → 45,4 (défenseurs centraux 22,3 → 19,8, milieux offensifs 88,0 → 80,7, avant-centres 97,2 → 99,1) : l'ordre des postes est cohérent mais les volumes restent 2 à 10 fois au-dessus du repère R5, le banc comptant aussi le replacement rapide des joueurs qui tiennent leur place.

**Soutien du porteur (ticket v2-collectif/06, 20 matchs, 31/10/2026).** Avant (`8043889`) → après : solutions de passe ouvertes (seuil 0,7) 1,86 → 1,96 ; regroupement avec ballon (coéquipiers à moins de 5 m hors duel) 6,8 → 7,0 %, dont la moitié à côté du porteur (diagnostic, 4 matchs) : le critère, validé par le propriétaire le 31/10/2026, l'exclut désormais (environ 3,3 %) ; sans ballon 8,4 → 8,6 % ; au moins un joueur derrière le ballon en possession installée 100 → 100 % ; buts 1,95 → 2,75 par match ; tirs 11,35 → 12,1 par équipe ; hors-jeu 0,6 → 1,05 par match ; appels des DC, latéraux et MC +30 à +50 % ; temps de calcul +9 %. Profils : Off the Ball 99 contre 11, solutions de passe 1,96 contre 1,92. Teamwork : la règle d'équilibre (2 joueurs de champ derrière le ballon) ne s'est déclenchée qu'une fois en 4 matchs, environ 7 joueurs y étant déjà ; son effet est vérifié par les tests unitaires, pas en match (critère validé le 31/10/2026).

**Correction C5 du ticket 06 (diagnostic, 4 matchs, 31/10/2026).** Les mesures de 20 matchs ci-dessus datent d'avant C5 : pendant une passe de son équipe, les coéquipiers autres que le receveur gardent leur appel au lieu de courir au ballon. Regroupement avec ballon, porteur inclus : 6,8 → **4,9 %**. Le reste est fait à 93 % de croisements passagers (les deux joueurs visent des points écartés de plus de 5 m), à 89 % en transition offensive. Point de départ du ticket 22, qui refera la mesure sur 20 matchs (réserve A1 du ticket 06).

**Transition défense-attaque (ticket v2-collectif/11, 4 matchs, 01/11/2026).** Avant (`e8114a0`) → après : tirs 7,9 → 9,625 par équipe ; buts 2,0 → 2,25 par match ; tirs de contre après récupération dans son camp 1,75 → 3,5 par match, dans le camp adverse 10,25 → 11,25 ; tacles 55,75 → 54,0 ; hors-jeu 1,0 → 1,0 ; pertes en transition 22,5 → 23,4 % des récupérations. Choix à la récupération (diagnostic hors dépôt) : contre-attaque sur 36 % des récupérations, 65,5 % quand elle est jouable et 29,6 % sinon ; tiers offensif atteint en 15 s 40,6 % en contre-attaque contre 25,3 % en conservation (récupération dans son camp : 31,8 contre 13,6 %). Pressé en contre-attaque, le porteur peut ressortir en retrait, mais après toute passe vers l'avant (réserve A2 de l'expert). Part réelle des contre-attaques : non trouvée. À hauteur égale, une contre-attaque non jouable progresse autant qu'une jouable ; elle est un peu plus souvent reperdue en moins de 5 s entre 20 et 40 m (27,9 contre 21,0 %) : la défense la sanctionne encore peu (tickets 10 et 22).

**Le passeur ne reprend plus sa passe (ticket v2-collectif/26, 20 matchs, 31/10/2026).** Depuis le ticket 25 (`4d71418`), une passe sur deux (53 %) revenait au passeur au pas suivant et comptait comme réussie : toutes les mesures de passes, tirs, buts et hors-jeu depuis ce commit sont faussées. Avant (`c379ba6`) → après, mêmes graines : reprises par le passeur 53 → 0,8 % (2 matchs) ; receveur visé 19,5 → 60,8 % ; passes réussies 75,4 → 64,3 % ; passes chez l'adversaire 24,6 → 35,6 % (15 à 20 % au haut niveau) ; passes par minute 23,8 → 16,2 ; tirs 18,2 → 8,2 par équipe ; buts 4,3 → 1,75 par match ; hors-jeu 0,2 → 0,75 par match ; possession d'équipe 8,9 → 9,7 s. Nouvelle base pour la recalibration du hors-jeu et le ticket 22.

**Pressing coordonné (ticket v2-collectif/08, 20 matchs, 31/10/2026).** Avant (`8043889`) → après : pressings 1130 → 1122 par match, récupérés en 5 s 37 → 39 % ; solutions ouvertes 5,21 → 5,31 ; solutions faciles (≥ 0,8) 1,42 → 1,57 ; tacles 67,9 → 52,8 ; pertes 545 → 578 ; pertes en transition 24 → 29 % ; passes 18,5 → 17,6 par minute ; buts 2,1 → 2,0. Profils (99 contre 11) : Aggression, distance presseur-porteur 1,24 contre 1,49 m ; Anticipation, solutions faciles laissées 1,51 contre 1,59 ; Teamwork 1,69 contre 1,53 (sens inverse) ; Work Rate 1,62 contre 1,61. Réserve : le pressing n'a pas d'effet mesuré sur les passes, reprise au ticket 27. Ces chiffres datent d'avant le ticket 26 et sont faussés.

**Pressing coordonné remis sur main (ticket v2-collectif/08, 20 matchs, 01/11/2026).** Avant (`e8114a0`) → après, mêmes graines, avec les corrections de l'expert (passe en retrait d'au moins 3 m, effort et ligne lue valables pour la détention en cours) : buts 2,1 → 2,65 ; tirs 9,0 → 10,3 par équipe ; tacles 55,8 → 48,6 ; pertes 555 → 613 ; passes réussies 64,5 → 60,8 % ; hors-jeu 0,85 → 0,5 ; pressings 1 060 → 1 079 par match, récupérés en 5 s 35,9 → 39,5 % (23 % au réel, CMU 2025, autre définition) ; pressings d'équipe déclenchés 685 par match ; solutions ouvertes (≥ 0,7) 2,06 → 2,16 ; solutions faciles (≥ 0,8) 1,59 → 1,68. Buts, tirs et hors-jeu varient d'une version à l'autre à graine égale (écart-type des buts d'environ 0,4 sur 20 matchs). Profils (99 contre 11, 4 matchs) : Aggression, distance presseur-porteur 1,31 contre 1,56 m ; Work Rate, temps de pressing 1 184 contre 1 150 s (+3 %) ; Anticipation, solutions faciles laissées 1,43 contre 1,43 (nul en match) ; Teamwork, 1,63 contre 1,59 (sens inverse). Suite aux tickets 27 et 12.

**Compensations et passe en vol (ticket v2-collectif/09, 20 matchs, 02/11/2026).** Avant (`81f3b3d`, sans le ticket 13 en cours) → après : passes 15,94 → 16,01 par minute ; tirs 12,3 → 12,8 par équipe ; buts 2,65 → 2,70 par match ; tacles 47,3 → 50,0 ; pertes en transition 28,8 → 27,1 % des récupérations ; tirs de contre après récupération dans son camp 3,35 → 4,55 par match (récupérations dans son camp inchangées, environ 400 par match : réserve C3, renvoyée au ticket 10), dans le camp adverse 15,5 → 15,7. Diagnostic hors dépôt, 4 matchs : rôle défensif attribué pendant 57,5 → 98,8 % de la possession adverse, passes en vol comprises ; distance médiane marqueur-attaquant à Marking 99 8,20 → 7,36 m (marquages du pressing d'équipe compris) ; milieu défensif en compensation 8,5 % du temps de possession adverse.

**Fautes, avantage et coups francs (ticket v2-collectif/30, 20 matchs, 04/11/2026).** Avant (`efa65c2`) → après, mêmes graines : fautes 3,5 (4 matchs) → 9,4 par match (réel 21-26, réserve renvoyée au ticket 22a) ; avantages acquis 16 % ; coups francs 7,75 et penaltys 0,15 par match ; coups francs du dernier tiers frappés au but 37,5 % (petit échantillon, réserve au ticket 02b) ; temps de jeu effectif 72,6 → 68,7 % ; tacles 33,7 → 30,8 ; buts 2,95 → 2,70 ; tirs 30,6 → 28,3 par équipe ; passes 10,8 → 10,3 par minute. Profil Aggression 99 contre 11 : 15,25 contre 0 faute par match.

**Compensations et passe en vol après corrections (ticket v2-collectif/09, passage 2, 20 matchs, 02/11/2026).** Avant (`7a94d64`) → après, mêmes graines, machine seule : passes 15,87 → 15,94 par minute ; tirs 12,5 → 12,3 par équipe ; buts 2,5 → 2,65 ; tacles 44,75 → 51,15 ; pertes en transition 25,9 % des récupérations ; tirs de contre après récupération dans son camp 3,45 → 4,05 par match (réserve C3, renvoyée au ticket 10), dans le camp adverse 15,5. Diagnostic hors dépôt, 4 matchs : rôle attribué 56,6 → 98,8 % ; distance médiane marqueur-attaquant à Marking 99 8,05 → 7,46 m ; milieu défensif en compensation 8,3 à 8,7 %. Le paragraphe précédent date d'avant les corrections A1 à A3 de l'expert.

## 6. Repères de calibration (ticket v2-realisme/01c, 06/11/2026)

Les 7 repères de l'audit de réalisme (`.scratch/v2-realisme/spec.md`, section 8), confrontés à une source primaire et à la définition du banc (`scripts/v2_indicators.py`, `scripts/measure_v2.py`). Statut : **bloquant** (critère d'acceptation des calibrations, la définition du banc et celle de la source coïncident), **indicatif** (ordre de grandeur, écart de définition connu et borné), **à redéfinir** (le banc ne mesure pas ce que mesure la source : à corriger au ticket 01d avant usage). Rappel du banc : pas de remplacement en V2, chaque joueur joue tout le match, temps additionnel compris ; « par minute » divise par 90 minutes.

| # | Repère | Source primaire | Population | Définition de la source | Unité | Indicateur du banc | Écart de définition | Statut |
|---|---|---|---|---|---|---|---|---|
| R1 | Tirs par équipe : 8 à 15 | Opta Analyst, « Finding Their Range » (31/03/2025) : 8,3 tirs par match hors de la surface, soit 31,7 % des tirs | Premier League 2024-25, au 31/03/2025 | Tir Opta : toute tentative au but, contrés et penaltys compris | tirs par équipe et par match | `tirs tracés par équipe` (`ShotEvent`, contrés et penaltys compris, ticket 28b) | Aucun sur le périmètre. Valeur réelle **calculée** (8,3 / 0,317 / 2 ≈ 13,1 par équipe), non publiée telle quelle. `tirs par équipe` (`on_shot`, décision de tirer) n'est pas le bon indicateur : il ne compte pas les penaltys. | **Bloquant**, sur `tirs tracés par équipe` |
| R2 | Conversion : 10 à 11 % | Même article : 14,7 % des tirs de la surface et 4,2 % des tirs extérieurs vont au but | Premier League 2024-25 | Buts / tirs, penaltys compris (« sauf mention contraire ») | % | `conversion des tirs (part)` : tirs tracés terminés en but / tirs tracés | Aucun sur le périmètre (penaltys compris, buts contre son camp exclus des deux côtés). Valeur réelle **calculée** : 14,7 % × 0,683 + 4,2 % × 0,317 ≈ 11,4 %, au-dessus de la fourchette proposée. | **Bloquant**, fourchette élargie à **10 à 12 %** |
| R3 | Buts dans la surface : 80 à 90 % | Même article : 11,5 % des buts marqués de l'extérieur de la surface en 2023-24 (plus bas historique), 11,7 % en 2024-25 au 31/03/2025 | Premier League 2023-24 et 2024-25 | Origine du tir dans la surface ou sur ses lignes, penaltys compris | % des buts | `buts dans la surface (part)` : buts sur tir dont l'origine est dans la surface / buts sur tir | Aucun (même origine, penaltys compris). Valeur réelle 88 à 89 %. | **Bloquant** |
| R4 | Distance par joueur de champ : 9 à 14 km | Modric, Versic, Morgans et Sekulic, *Biology of Sport* 2023, 40(4) : 949-958 | Ligue des champions 2020-21, phase de groupes, 20 matchs, 244 matchs complets de joueurs de champ (InStat, 25 Hz) | Distance totale des joueurs ayant joué tout le match | km par joueur et par match | `km par joueur de champ, par poste` | Le banc compte le temps additionnel ; la source aussi (match complet). Valeurs réelles par poste : 10,2 km (défenseurs centraux) à 12,0 km (milieux centraux). 9 à 14 km est une enveloppe large, pas une cible. | **Indicatif** (cible de calibration : 10 à 12 km, ordre des postes de la source) |
| R5 | Appels par joueur : 5 à 20 (15,1 en moyenne) | CIES Football Observatory, rapport mensuel n° 88 (octobre 2023), données SkillCorner. **Correction** : la section 2 citait PLOS One 2022, une revue systématique qui ne contient pas ces chiffres. | 3 261 matchs de 27 ligues (Europe et Amériques), saison 2023 ou 2023-24 | Course de plus de 0,7 s au-dessus de 15 km/h d'un joueur qui devient une option de passe, avec une forte probabilité d'être choisi par le porteur (position et orientation du corps) ; phases offensives seulement | appels par joueur et par 90 min | `appels par joueur` : course de plus de 0,7 s au-dessus de 15 km/h d'un coéquipier du porteur, comptée si le coureur est le receveur visé ou si, à la fin de la course, sa probabilité de réception atteint 0,7 | Vitesse, durée et phase identiques. Diffère sur l'option : le banc juge la réception (sans interception), la source juge la chance d'être choisi. Le banc peut donc compter des courses que la source exclut, et inversement. Moyennes par poste : 5,5 (défenseurs centraux) à 19,2 (milieux offensifs). | **Indicatif** (ordre de grandeur et ordre des postes) |
| R6 | Haute intensité : 2 à 5 % au-dessus de 19,8 km/h | Modric et al. 2023 (voir R4) | Voir R4 | Distance au-dessus de 5,5 m/s (19,8 km/h) | m, et part de la distance totale | `temps au-dessus de 19,8 km/h (part)` | La source donne une **distance** (586 à 1 113 m par poste, soit 5,8 à 10,3 % de la distance totale, part calculée), le banc une **part du temps**. 2 à 5 % ne correspond à aucune des deux mesures de la source. | **À redéfinir** (01d : part de la distance au-dessus de 19,8 km/h, cible 6 à 10 %). Par poste, distance totale et distance au-dessus de 19,8 km/h (Big 5 ; hors Big 5) : défenseurs centraux 10,24 km et 716 m (7,0 %) ; 10,17 km et 586 m (5,8 %) ; milieux centraux 11,97 km et 1 001 m (8,4 %) ; 11,82 km et 857 m (7,3 %) ; latéraux 11,07 km et 1 072 m (9,7 %) ; 10,84 km et 954 m (8,8 %) ; attaquants 10,32 km et 811 m (7,9 %) ; 10,85 km et 1 038 m (9,6 %) ; milieux excentrés 10,84 km et 1 113 m (10,3 %) ; 11,25 km et 1 070 m (9,5 %) |
| R7 | Passes par minute : 15 à 17 | Opta Analyst (16/01/2026) : 941,0 passes par match (deux équipes) en 2023-24, 893,4 en 2024-25 | Premier League 2023-24 et 2024-25 | Passes tentées des deux équipes, par match | passes par match | `passes par minute` : passes tentées des deux équipes / 90 min | 941 passes sur 90 min font **10,5 par minute de match** ; 15 à 17 ne s'obtient qu'en divisant par le temps de jeu effectif (941 / 56 min ≈ 16,8). La fourchette mêle donc un dénominateur de temps effectif et une mesure par minute de match. Le banc mesure aujourd'hui 10,96 passes par minute de match, soit environ 990 passes par match, proche de la source : la fourchette 15-17 appliquée à cette mesure pousserait à tort vers 50 % de passes en trop. | **À redéfinir** (01d : passes par match, cible 890 à 940, et passes par minute de jeu effectif, cible 15 à 17) |

**Mesure actuelle du banc (`a9a74f9`, 20 matchs, graine d'audit 20260923), pour situer chaque repère, pas pour le régler** : R1 37,7 tirs tracés par équipe ; R2 5,4 % ; R3 48 % ; R4 17,4 km par joueur (16,9 à 17,7 selon le poste, sans ordre des postes) ; R5 22 (défenseurs centraux) à 102 (avant-centres) appels par joueur ; R6 17,2 % du temps au-dessus de 19,8 km/h ; R7 10,96 passes par minute de match (temps de jeu effectif 62,8 % de 90 min, soit 17,5 par minute de jeu effectif ; recalculé au 01d sur la durée réelle du match, temps additionnel compris : 66,5 % et 14,9, voir section 7). Six repères sur sept hors de la valeur réelle (R7 seul en est proche), R1 à R6 très au-delà : les calibrations provisoires (18d, 18e) partent de loin.

**Écarts de définition à traiter au 01d** : R6 (temps → distance au-dessus de 19,8 km/h), R7 (dénominateur : passes par match et par minute de jeu effectif), R1 (lire `tirs tracés par équipe`, pas `tirs par équipe`). R5 reste indicatif tant que le banc juge l'option de passe par la réception plutôt que par la chance d'être choisi.

**Limites.** R1 et R2 sont calculés à partir de parts publiées, pas lus directement. Une seule ligue pour R1, R2, R3 et R7 (Premier League) ; pour la Ligue 1, aucune donnée publique équivalente trouvée. Bradley et al. 2009 (*Journal of Sports Sciences* 27(2) : 159-168, Premier League 2005-06), cité en section 1 pour l'ordre des postes : seuils vérifiés (course rapide 19,8-25,1 km/h, sprint au-delà de 25,1 km/h), texte intégral payant, distances totales non relues.

**Sources.**
- [CIES, rapport mensuel n° 88](https://football-observatory.com/IMG/sites/mr/mr88/en/)
- [Opta Analyst, tirs de Premier League 2024-25](https://theanalyst.com/eu/2025/03/premier-league-2024-25-shot-data)
- [Opta Analyst, passes par match](https://theanalyst.com/articles/premier-league-teams-still-more-direct-2025-26)
- [Modric et al. 2023, PMC10588580](https://pmc.ncbi.nlm.nih.gov/articles/PMC10588580/)
- [Bradley et al. 2009, PubMed 19153866](https://pubmed.ncbi.nlm.nih.gov/19153866/)

## 7. Référence physique du banc (ticket v2-realisme/01d, moteur à `adf431a`, 06/11/2026)

`uv run python -m scripts.measure_v2 50` (graine d'audit 20260923, 50 matchs, un seul processus). Indicateurs définis en section 1 et 3 ; repères réels en section 6. Mesure reproductible : deux exécutions de 2 matchs donnent la même sortie (empreinte 3abfd02d).

| Indicateur | Banc (50 matchs) | Repère réel (section 6) |
|---|---|---|
| Km par joueur de champ | 17,45 | 10,2 à 12,0 par poste (R4) |
| Distance au-dessus de 19,8 km/h (part) | 39,3 % | 6 à 10 % (R6) |
| Temps au-dessus de 19,8 km/h (part) | 17,3 % | suivi |
| Distance au-dessus de 25 km/h (part) | 14,8 % | 2-3 % (section 1) |
| Temps au-dessus de 25 km/h (part) | 5,7 % | suivi |
| Sprints par joueur et par match | 146,5 | suivi |
| Appels par joueur et par 90 min | 49,4 | 15,1 (R5) |
| Passes par match | 990 | 890 à 940 (R7) |
| Passes par minute de match / de jeu effectif | 11,00 / 14,92 | 10,5 / 15 à 17 (R7) |
| Temps de jeu effectif (part de la durée réelle du match) | 66,5 % | 53 à 56 % avec fautes, remplacements et blessures (section 1) |
| Tirs tracés par équipe | 38,05 | environ 13 (R1) |
| Conversion des tirs | 5,4 % | 10 à 12 % (R2) |
| Buts dans la surface | 57,0 % | 88 à 89 % (R3) |

**Par poste** (moyenne par joueur et par match) :

| Poste | Km | Distance au-dessus de 19,8 km/h (m) | Part de la distance | Sprints | Appels par 90 min |
|---|---|---|---|---|---|
| défenseur central (DC) | 17,33 | 6 924 | 40,0 % | 169,0 | 20,2 |
| latéral gauche (LB) | 17,72 | 7 396 | 41,7 % | 184,4 | 31,0 |
| latéral droit (RB) | 17,68 | 7 471 | 42,3 % | 194,8 | 25,3 |
| milieu défensif (MDC) | 16,96 | 6 092 | 35,9 % | 104,6 | 45,3 |
| milieu central (MC) | 17,38 | 6 616 | 38,1 % | 120,1 | 46,2 |
| milieu offensif (MOC) | 17,56 | 6 635 | 37,8 % | 112,8 | 81,8 |
| ailier gauche (AG) | 17,45 | 6 675 | 38,3 % | 121,9 | 76,7 |
| ailier droit (AD) | 17,45 | 6 723 | 38,5 % | 125,6 | 77,0 |
| avant-centre (BU) | 17,68 | 7 051 | 39,9 % | 150,5 | 91,8 |

**Lecture.** Les joueurs courent 45 à 70 % de trop (17,5 km contre 10,2 à 12,0), presque 40 % de leur distance au-dessus de 19,8 km/h (contre 6 à 10 %), et l'ordre des postes n'existe pas : 16,96 à 17,72 km pour tous, alors que la source sépare nettement les milieux centraux (11,97 km) des défenseurs centraux (10,24 km). Plus de 100 sprints par joueur, plus de 3 fois trop d'appels. Seul le volume de passes est proche du réel (990 par match, 14,9 par minute de jeu effectif, juste sous la fourchette). Les deux indicateurs de jeu effectif se calculent sur la durée réelle du match, temps additionnel compris (99,8 min en moyenne) : sur 90 min, ils valaient 62,8 % et 17,5. C'est le symptôme C5 de l'audit : la cible des calibrations provisoires (18d, 18e), pas un réglage à faire ici.

## 8. Séries longues et intervalles de confiance (ticket v2-realisme/01e, 06/11/2026)

`uv run python -m scripts.bench_series 500 --processus 7 --json serie.json` (options de `measure_v2` : `--profil`, `--pas`, `--sans-plan`, `--debut`). Un match par tâche, graine du match comme dans `measure_v2` (graine d'audit + indice), répartis sur plusieurs processus et agrégés dans l'ordre des matchs : le résultat ne dépend pas du nombre de processus (test `test_results_do_not_depend_on_the_number_of_processes`). Pour chaque indicateur, km par poste compris : valeur agrégée (celle de `measure_v2`), puis moyenne par match, écart-type et intervalle de confiance à 95 % de cette moyenne (approximation normale, valable pour les séries longues). Valeurs par match prises sur tous les matchs : une part tirée d'un compteur (choix, origine des tirs, situations, récupérations) vaut 0 dans un match où le compteur est nul ; un poste absent d'une formation est écarté. **Pour une part, la valeur agrégée (sommes) et la moyenne par match peuvent différer** : la sortie signale une valeur agrégée hors de l'intervalle ; une décision de calibration sur une part rare lit les deux. Le JSON garde les paramètres de la série et les valeurs par match.

**Comparaison appariée** : `uv run python -m scripts.bench_series --comparer avant.json apres.json` (mêmes matchs exigés : deux versions, ou deux profils ; avertissement si les paramètres diffèrent) donne l'écart moyen par match et son intervalle de confiance, et signale les écarts significatifs (intervalle qui exclut 0).

**Mémoire** : le collecteur fusionné garde toutes les valeurs brutes, comme `measure_v2` (environ 2 à 3 Go pour 500 matchs, 8 à 12 Go pour 2 000, estimation de l'expert au 01e) : mesurer le pic sur 100 matchs avant la première série de 2 000 (18b ou 18d).

**Durée machine** : estimée et affichée avant le lancement. Base : 75 s par match de 90 min sur un processus (01d) ; accélération mesurée en parallèle : 2,6 avec 7 processus sur 8 fils logiques (100 matchs en 48,5 min), soit 0,65 par cœur physique. Ordres de grandeur sur cette machine : 500 matchs en 4 h environ, 2 000 matchs en 16 h environ.

**Essai de 100 matchs (7 processus, moteur à `6b8d1b8`)** : passes par minute de match 10,97 [10,87 ; 11,07] ; passes par match 987 [978 ; 997] ; buts par match 4,13 [3,72 ; 4,54] ; tirs tracés par équipe 37,6 [36,8 ; 38,4] ; conversion 5,5 % [4,9 ; 6,0] ; temps de jeu effectif 66,3 % [65,8 ; 66,7] ; appels par joueur et par 90 min 49,7 [48,4 ; 51,0]. Écart-type par match des buts : 2,1 (une comparaison de 20 matchs ne détecte qu'un écart d'au moins 1,3 but par match).

## 9. Structure : côtés, rôles, appels (ticket v2-realisme/02h, 50 matchs, 07/11/2026)

`uv run python -m scripts.bench_series 50 --processus 7 --json .scratch/v2-realisme/mesures/02h-serie.json` (graine d'audit 20260923, moteur à `e458ee1`, aucun code moteur modifié : buts 3,88, passes 1 044, appels 45,4 par 90 min, identiques à la mesure du 02g). Indicateurs 17 à 23 de la section 2, seuils de la section 3. **Mesure seulement, aucune calibration.** Référence : section 7 (01d) pour les km et les appels du banc.

**Côté des postes latéraux (indicateur 23).** Part du temps du bon côté de l'axe, hors transition : AG 99,1 %, LB 99,4 %, RB 99,4 %, AD 98,9 % (toutes situations : 98,8 à 99,4 %). Le critère du ticket (plus de 90 % hors transition) est tenu avec une large marge, mais il est tolérant (un latéral à 1 m de l'axe du bon côté compte) : il se cite toujours avec la place moyenne (indicateur 22), qui donne la largeur (17 à 20 m de l'axe), et ne prouve pas à lui seul le couloir (réserve A2 de l'expert au 02h). Place moyenne, côté (m depuis l'axe, négatif = gauche) avec ballon / sans ballon : LB −19,1 / −17,5, AG −20,3 / −19,2, RB +18,8 / +17,4, AD +20,6 / +18,8 ; les postes axiaux restent à moins de 2 m de l'axe (MDC −1,8 / −1,7, MC +0,9 / +0,8, DC −0,1, MOC et BU à 0,1 près).

**Profondeur moyenne (m depuis son but), avec ballon / sans ballon.** DC 26,6 / 29,5 ; LB 35,2 / 34,8 ; RB 34,5 / 34,7 ; MDC 35,6 / 38,0 ; MC 40,7 / 41,7 ; MOC 54,1 / 51,5 ; AG 57,2 / 52,1 ; AD 57,5 / 51,8 ; BU 65,1 / 61,0. Sans ballon, les défenseurs centraux sont **plus hauts** (29,5 m) qu'avec le ballon (26,6 m) : écart à regarder au 09 (occupation), le bloc sans ballon montant avec la ligne défensive.

**Appels du banc et appels décidés (indicateurs 10, 17, 18), par joueur et par 90 min.**

| Poste | Appels du banc (course) | Épisodes APPEL (décision) | Km par match |
|---|---|---|---|
| DC | 19,8 | 2,3 | 14,24 |
| LB / RB | 27,5 / 25,0 | 17,5 / 10,0 | 12,95 / 12,96 |
| MDC | 41,2 | 17,4 | 14,97 |
| MC | 47,0 | 54,6 | 14,48 |
| MOC | 80,7 | 166,6 | 15,48 |
| AG / AD | 54,2 / 53,5 | 177,4 / 186,1 | 14,83 / 15,04 |
| BU | 99,1 | 211,3 | 17,02 |
| Tous | 45,4 | 78,6 | 14,59 |

Le rôle des joueurs au **départ** des courses que le banc compte comme appels (part des appels) : `tenir sa place` 32,6 %, `appel` 30,2 %, `receveur visé` 17,4 %, `ballon libre` 9,7 %, `replacement` 5,2 %, `repli` 1,1 %, `presseur` 1,1 %, `couverture` 1,1 %, `marquage` 1,1 %. **L'hypothèse du 02g est confirmée** : un tiers des « appels » du banc sont des joueurs qui tiennent leur place et la rejoignent vite, et seulement 30 % partent d'un vrai rôle `APPEL`. Les volumes du banc ne mesurent donc pas la sélection ; les épisodes APPEL le font. Les défenseurs centraux (2,3 épisodes par 90 min) n'appellent presque jamais, comme voulu. Les ailiers, milieux offensifs et avant-centres commencent en revanche 166 à 211 épisodes par 90 min (un toutes les 25 à 30 s) : voir plus bas. Asymétrie à suivre (facultatif A4 de l'expert) : LB 17,5 contre RB 10,0 épisodes alors que la place moyenne est symétrique.

**Appelants simultanés (indicateur 19).** Moyenne en possession : 1,20 en possession installée, 2,23 en transition offensive, 0,26 au dernier tiers (peu d'instants). Maximum de la série : 3 dans toutes les situations. Le plafond du moteur (2, 3, 3) est dépassé sur **2,6 % des instants de possession installée** (jamais ailleurs ; les lignes « défense placée » et « transition défensive » valent 0 par construction, `CALLER_CAP` n'ayant pas de plafond pour elles). Le maximum de 3 en possession installée vaut le plafond de la transition offensive. Hypothèse non vérifiée : la situation réelle du banc diffère de la situation perçue du joueur (en retard de son délai de réaction) ; en possession installée réelle, un joueur qui croit encore à une transition applique le plafond de 3. Ce chiffre ne se lit donc pas comme un défaut du moteur ; à recompter avec la situation perçue, ou avec le plafond effectivement appliqué, avant tout correctif de la sélection (réserve A1 de l'expert au 02h).

**Alternance APPEL / TENIR à l'intérieur d'une possession (indicateur 20).** 85,9 passages par joueur et par match (1 719 par match), dont 53 % après un état de moins de 1,5 s. Cette part mélange le délai voulu d'Off the Ball (TENIR → APPEL, 0,3 à 1,0 s) et le clignotement. Le clignotement seul, **APPEL qui s'arrête en moins de 1,5 s : 40 % des appels qui se terminent par TENIR** (diagnostic du 02g : 24 %, autre définition, 10 minutes d'un seul match). L'hystérésis du 02g réduit les alternances mais ne les supprime pas. À reprendre dans un ticket dédié si le jeu à l'écran montre des joueurs qui partent puis s'arrêtent.

**Appelant retenu et passe ouverte (indicateur 21, réserve A3 du 02g).** 30,1 % seulement des joueurs au rôle `APPEL` sont, à la seconde de la mesure, une solution de passe du porteur (chance de réception d'au moins 0,7). Le filtre « espace exploitable par une passe du porteur » non réalisé au 02g est donc visible : près de sept appelants sur dix ont une chance de réception sous 0,7 (cette chance dépend de la couverture, mais aussi de la distance et du Passing du porteur : la cause n'est pas isolée, et il n'y a pas de référence, par exemple la même part pour les joueurs en `TENIR`). Un ticket dédié peut se justifier ; ce ticket ne règle rien.

**Écarts au réel, sans réglage.** Km : 14,6 par joueur contre 10,2 à 12,0 selon le poste (R4), ordre des postes encore faible (LB / RB 12,95 à BU 17,02, la source place les milieux centraux au plus haut). Appels du banc : 45,4 contre 15,1 en moyenne (R5). Épisodes APPEL : pas de repère. Évolution depuis le 01d (50 matchs) : km 17,45 → 14,59, appels du banc 49,4 → 45,4.

## 10. Gardien : bissectrice et hauteur (tickets v2-realisme/03b et 03c, 20 matchs, 07/11/2026)

- **Au tir (03b)** : écart du gardien adverse à la bissectrice de l'angle ballon-poteaux (m), part des tirs sous `BISECTOR_TOLERANCE_M` (2 m), écart à son point visé, chance du tir (`shot_probability`). 03b : 0,25 m, 98,1 %, 1,76 m, 0,061.
- **Ballon loin (03c)** : ballon à `BALL_DISTANCE_M[1]` (40 m) ou plus de son but, distance du gardien à sa ligne de but et écart à la ligne défensive réelle (hauteur moyenne de la dernière ligne de champ), par tranche de ligne (sous 25 m, 25 à 35 m, 35 m et plus), échantillonné comme le reste de la géométrie. Avant / après le 03c : distance à sa ligne 7,1 à 7,7 → 11,5 à 13,4 m ; écart à la ligne 11,1 / 22,4 / 40,1 → 7,0 / 16,8 / 35,2 m. Pas de repère réel trouvé.
- **Sorties (03d, 50 matchs)** : épisodes de sortie par match, part réussie (de la sortie à la relance), part hors de la surface, point visé à son but, ballons libres à sa portée laissés (le gardien reste en placement ; depuis le `L101`, il se pose la question sur **tout** ballon libre, où qu'il soit : 67,8 → 1 045 par match, effet de la définition, non comparable avant / après). Avant / après le 03d : sorties 215 → 34,9 par match, part réussie 3,4 → 4,6 %, hors de la surface 43,2 → 0,17 %, distance maximale du gardien à son but 49,3 → 29,2 m. La part réussie compte aussi les remises en jeu et les rebonds ; pas de repère réel trouvé.
- **Face-à-face (03e, 50 matchs)** : au tir d'un adversaire seul face au gardien (à 25 m ou moins, sans défenseur sur la ligne de tir), vitesse du gardien, part arrêtée (sous `FACE_STOPPED_MPS`, 1,5 m/s), distance à sa ligne, distance du tireur au but, chance du tir ; épisodes de face-à-face du gardien par match. Avant / après le 03e : tirs de face-à-face 12,5 → 13,2 par match, gardien arrêté 65,2 → 92,1 %, vitesse 1,51 → 0,82 m/s, distance à sa ligne 3,57 → 4,54 m, chance 0,108 → 0,104 (sans écart significatif), 32,2 épisodes par match (l'état clignote avec les défenseurs qui entrent et sortent du cône de tir). Pas de repère réel trouvé (consigne d'entraîneur : 1 à 6 m de la ligne).


## 11. Gardien : validation du placement et des sorties (ticket v2-realisme/03g, 50 matchs, 07/11/2026)

`uv run python -m scripts.bench_series 50 --processus 7 --json .scratch/v2-realisme/mesures/03g-avant.json` puis `03g-apres.json` (graine d'audit 20260923, rapports `03g-avant.txt` et `03g-apres.txt`). **Avant** : moteur du 03e (`bdc4478`) avec les indicateurs du 03g ; **après** : même moteur avec le correctif 03e A1. **Mesure seulement, aucune calibration.** Les deux séries donnent les mêmes valeurs à tous les chiffres (voir « Correctif 03e A1 » ci-dessous) ; seuls deux indicateurs ajoutés entre les deux séries (sorties très disputées, avance sur l'adversaire) n'existent que dans « après ».

**Indicateurs ajoutés au banc (seuils de mesure proposés, acceptés d'office).**
- **Distance à sa ligne par zone du ballon** : zone = distance du ballon au but du gardien, bornes 12 m, 25 m et 40 m (`BALL_DISTANCE_M` et `FACE_RANGE_M`), échantillonnée comme le reste de la géométrie. Le « ballon loin » du 03c reste (même mesure au-delà de 40 m, par tranche de ligne défensive).
- **Sortie disputée** : au début d'une sortie, l'adversaire de champ le plus rapide arrive au point visé (depuis le `L101` : touche le ballon, premier contact de chacun sur son vol) au plus **2,0 s** après le gardien (`DISPUTED_WINDOW_S`) ; **très disputée** : au plus 1,0 s (`TIGHT_WINDOW_S`) ; avance du gardien sur lui en secondes, plafonnée à 10 s ; **gagnée** : la sortie se termine par la relance (le gardien a le ballon).
- **Course gagnante masquée** (réserve A1 du 03d) : ballon libre qui ne vient pas de son équipe, que le gardien gagnerait (`gardien.race`) mais qu'il laisse en placement parce qu'il est à 15 m ou plus du ballon sans être le plus proche de son équipe (filtre de portée ; il n'existe plus depuis le `L101` : `coéquipier` = il laisse le ballon au partenaire qui le touche avant lui, `battu` = il gagnerait mais n'a pas encore lu la passe ; non comparable avant / après). `coéquipier` : le coéquipier le plus proche arrive avant l'adversaire le plus rapide (le filtre a raison) ; `battu` : il arrive après (course perdue pour l'équipe). Épisodes, comptés à chaque changement de catégorie (aucune, coéquipier, battu) : un ballon dont la course alterne est compté plusieurs fois, le chiffre est donc un **majorant** et non un nombre de ballons (réserve A1 de l'expert).
- **Écart à la profondeur visée au tir en face-à-face** (réserve A2 du 03e) : valeur absolue entre sa distance à sa ligne et `face_depth` pour la distance du tireur.

**Distance du gardien à sa ligne selon la zone du ballon (m, moyenne des échantillons).**

| Ballon à | Moins de 12 m | 12 à 25 m | 25 à 40 m | 40 m et plus |
|---|---|---|---|---|
| Distance à sa ligne | 5,16 | 4,70 | 7,29 | 11,96 |
| IC 95 % | 5,13 à 5,19 | 4,59 à 4,79 | 7,23 à 7,39 | 11,88 à 12,03 |

La courbe monte bien avec l'éloignement du ballon (4,7 → 7,3 → 12,0 m) mais la première colonne la casse : à moins de 12 m, la distance (5,2 m) est plus grande qu'à 12-25 m. Cette zone mélange le gardien qui a le ballon (relance, remise en jeu, ballon dans ses mains : il est alors avancé), les corners et les sorties ; elle ne mesure pas seulement le placement sur la bissectrice. À lire avec l'écart à la bissectrice au tir, qui vaut **0,30 m** (98,2 % des tirs sous 2 m) et l'écart au point visé au tir, **2,06 m** (le gardien est en mouvement au tir, voir 03f). Pas de repère réel trouvé.

**Limite du 03c (réserve A2) toujours valable.** Ballon à 40 m ou plus et ligne défensive à 35 m ou plus, le gardien reste à **35,3 m** derrière sa ligne (distance à sa ligne 12,1 m, plafond de 16 m) : le 03c ne couvre pas la profondeur derrière une ligne très haute. La sortie hors de sa surface est rare (0,34 % des sorties, distance maximale à son but 29,9 m pour un plafond de 35 m) : le mécanisme de profondeur du 03d joue surtout dans la surface.

**Sorties (50 matchs).** 35,0 par match, dont **33,3 disputées** (2,0 s ou moins ; 95 %) et **9,1 très disputées** (1,0 s ou moins) ; avance moyenne du gardien sur l'adversaire **1,34 s** [1,31 ; 1,37]. La fenêtre de 2,0 s est donc peu sélective ; la part gagnée (relance) est faible, **4,9 %** des sorties disputées contre 5,0 % de toutes les sorties, comme au 03d : elle compte la relance et non la prise du ballon, et une sortie qui se termine par une interception sur remise en jeu ou un rebond n'y entre pas. Les 35 sorties sont des **épisodes** (l'état bascule entre sortie et placement quand l'avance passe par la marge de 0,5 s, comme le face-à-face du 03e : 32 épisodes par match), pas un nombre de ballons : ne pas les lire comme des sorties réelles (réserve A2 de l'expert). Ces deux chiffres ne prouvent donc ni que le gardien gagne ses sorties ni qu'il les perd ; la preuve en match du cas « passe en profondeur coupée » (réserve A1 du 03d) reste à faire avec un indicateur d'issue du ballon (prise, dégagement, but) et non de relance, au ticket `03i`.

**Filtre de portée (réserve A1 du 03d).** Courses gagnantes masquées : **18,7 par match** où un coéquipier plus proche arrive avant l'adversaire (le filtre a raison), et **2,9 par match** [2,1 ; 3,7] où ce coéquipier arrive après lui, soit 13,5 % des courses gagnantes masquées : au plus environ trois épisodes par match où le gardien aurait gagné une course que son coéquipier ne gagne pas (majorant : les épisodes clignotent, et on ne sait pas si l'adversaire va réellement au ballon). Ce chiffre ne se cite pas comme un taux de courses perdues. Mesure seule ; une règle « le gardien y va si son coéquipier le plus proche perd la course » reste à décider (ticket dédié si le propriétaire le veut).

**Face-à-face.** 13,2 tirs par match, gardien arrêté (sous 1,5 m/s) **92,1 %** [89,7 ; 93,9], vitesse au tir 0,82 m/s, distance à sa ligne 4,54 m pour un tireur à 16,7 m (profondeur visée 4,2 m), **écart à la profondeur visée 1,32 m** [1,09 ; 1,49], chance du tir 0,104. Le gardien est dans l'ordre de grandeur de sa cible mais pas dessus : 1,3 m d'écart, soit près d'un tiers de la profondeur. Lecture facultative de l'expert du 03e (A2).

**Correctif 03e A1 (profondeur de face-à-face derrière une ligne haute).** Appliqué : `bisector_point` ne place plus le gardien en face-à-face derrière le placement que demande la ligne défensive. **Effet nul en match** : les deux séries donnent les mêmes valeurs à tous les chiffres. Sur un match instrumenté (300 instants de face-à-face), la ligne vaut 5 à 26 m, alors que l'écart n'apparaît que pour une ligne plus haute que 28 m (porteur à 25 m), 31,8 m (22 m) ou 38,8 m (18 m) ; le correctif ne change aucune cible. Il est démontré par la scène (ligne à 40 m, porteur à 22 m : 5,5 → 6,7 m) et reste une garantie pour une ligne plus haute. Déterminisme : deux exécutions de 2 matchs, même empreinte (`d183e42f14c5ba1b`).

**Écarts au réel, sans réglage.** Aucun repère réel pour la position du gardien (consigne d'entraîneur de 1 à 6 m de la ligne en face-à-face, tenue). Tirs par équipe 23,8 et buts 3,08 par match : voir le point d'étape 18a. La hausse de la chance des tirs due au 03c (0,061 → 0,081, aujourd'hui 0,064) reste à décomposer au ticket 03h.


## 12. Gardien : la ligne du 03c et la chance des tirs, saut de cible (ticket v2-realisme/03h, 50 matchs appariés, 07/11/2026)

`uv run python -m scripts.bench_series 50 --processus 7 --json .scratch/v2-realisme/mesures/03h-avec-ligne.json` (A, moteur du 03g) et `PYTHONPATH=. uv run python .scratch/v2-realisme/mesures/03h-serie-sans-ligne.py 50 --processus 7 --json .scratch/v2-realisme/mesures/03h-sans-ligne.json` (B, même moteur avec `gardien.LINE_RATIO = 0`, qui redonne le placement du 03b), puis `uv run python -m scripts.decomposition_tirs avec.json sans.json`. Graine d'audit 20260923, mêmes 50 matchs. **Mesure seulement, aucune constante modifiée.** La série A redonne exactement celle du 03g (chance 0,0637, buts 3,08).

**La hausse du 03c n'existe plus.** Le 03c avait mesuré, sur 20 matchs, une chance des tirs de 0,0611 → 0,0813 et 2,75 → 3,60 buts avec la ligne. Sur le moteur actuel (50 matchs) : chance **0,0637 avec la ligne contre 0,0684 sans**, écart A − B **−0,0037** [−0,0093 ; +0,0019] (non significatif), buts **3,08 contre 3,08** (écart 0 ± 0,58), tirs par équipe 23,8 contre 23,3 (+0,49 [−0,77 ; +1,75]). La ligne du 03c ne fait donc pas monter la chance des tirs aujourd'hui. Hypothèse non démontrée par cette mesure : la hausse venait en partie des 215 sorties par match du 03d (le gardien courait sur les passes de son équipe), supprimées depuis.

**Décomposition de l'écart (quatre termes qui se somment, IC 95 % sur les 50 écarts par match).** Chances moyennes par tir, agrégées sur tous les tirs (A / B ; les termes du tableau sont des moyennes des écarts par match, d'où de petits écarts avec la différence de ces moyennes) : à la place réelle du gardien 0,0637 / 0,0684 ; à son point visé 0,0577 / 0,0617 ; sur la bissectrice du 03b sans ligne 0,0598 / 0,0628.

| Terme | Valeur | IC 95 % |
|---|---|---|
| Dynamique avec la ligne : P(A, réelle) − P(A, visé) | +0,0059 | [+0,0042 ; +0,0077] |
| Cible (ligne et face-à-face) : P(A, visé) − P(A, 03b) | −0,0022 | [−0,0026 ; −0,0017] |
| Mélange de tirs : P(A, 03b) − P(B, 03b) | −0,0021 | [−0,0070 ; +0,0028] |
| Dynamique sans la ligne : P(B, 03b) − P(B, réelle) | −0,0054 | [−0,0069 ; −0,0040] |
| **Écart total** | **−0,0037** | [−0,0093 ; +0,0019] |

- **Dynamique** : le gardien n'est jamais exactement sur son point visé au moment du tir (**1,09 m** avec la ligne, 0,97 m sans) et cela *augmente* la chance de **+0,0055 à +0,0059** dans les deux séries ; la différence entre les deux dynamiques est nulle (+0,0005 [−0,0013 ; +0,0024]). C'est le plus gros terme et il ne dépend pas de la ligne. **Hypothèse, non démontrée** (réserve A2 de l'expert) : il relèverait du ticket 03f (appuis au moment du tir) ; mais les tireurs tirent peut-être de préférence quand le gardien est décalé (biais de sélection), et s'écarter d'un point visé optimisé augmente mécaniquement la chance. Le 03f est le ticket qui peut le tester.
- **Cible** : la ligne et la profondeur de face-à-face *baissent* la chance de 0,0022. Séparées : face-à-face seul (série B) −0,0011 [−0,0018 ; −0,0004], ligne seule (A moins B) **−0,0011** [−0,0020 ; −0,0001]. Le critère « P(B, 03b) = P(B, visé) » posé au ticket était faux : le point visé contient la profondeur de face-à-face du 03e, que la bissectrice du 03b ne contient pas.
- **Mélange de tirs** : non significatif. Chance de l'endroit (`base_chance`) 0,0774 avec la ligne contre 0,0817 sans (écart −0,0026 [−0,0086 ; +0,0035]), distance au but 21,65 contre 21,70 m (−0,11 m [−0,48 ; +0,25]).
- La somme des quatre termes est vérifiée par un test (`tests/test_v2_indicators.py`) à 1e-12 près.

**Effets sur la position du gardien (A − B).** Distance moyenne du gardien à son but **+3,87 m** [+3,80 ; +3,94] (significatif) ; écart à la bissectrice sans ligne au tir 0,30 contre 0,27 m (la bissectrice reste tenue, 98,2 % contre 97,6 % sous 2 m) ; écart à son point visé réel au tir 1,09 contre 0,97 m (+0,12 m [−0,01 ; +0,25]). Cet indicateur (« gardien au tir : écart à son point visé réel ») lit la cible réelle du gardien et corrige la réserve A4 du 03g : l'écart à la bissectrice sans ligne mesure l'avancée voulue par la ligne et non une erreur.

**Saut de cible (réserve A3 du 03c, réserve A1 du 03b).** Entre deux instants consécutifs où le gardien est en placement (accumulé par match) :

| | Avec la ligne | Sans la ligne | Écart A − B |
|---|---|---|---|
| Saut moyen entre deux instants (m) | 0,151 | 0,078 | +0,073 [+0,071 ; +0,075] |
| Part des sauts de plus de 1,0 m | 1,21 % | 0,30 % | +0,91 point |
| Part du temps en course à plus de 5,0 m/s (en placement) | 2,47 % | 0,85 % | +1,62 point |
| Saut maximal du match (m) | 20,22 | 20,22 | 0 |

La ligne multiplie par deux le saut moyen et par quatre les grands sauts, mais ces sauts restent rares (1,2 % des instants) et le gardien, limité par sa vitesse et son accélération, ne court plus de 5 m/s que 2,5 % du temps en placement. **Le saut maximal est le même dans les deux séries et à chaque match (20,22 m).** Relevé sur un match : le ballon passe du centre de la ligne de but au point de corner en un seul instant (remise en jeu), et le point visé passe du centre du but au bord de la surface (20,16 m de côté, plus 1,5 m de profondeur) ; c'est un changement de place du ballon, pas un défaut du placement. Conclusion : **pas de défaut mesuré** (moyenne, grands sauts, course) ; le saut n'est pas mesuré hors remises en jeu ni sur le mouvement rendu (inversions, accélérations), et pas en fonction de la distance du ballon (réserve A1 de l'expert) ; si le gardien paraît nerveux au rendu, la piste serait de lisser la cible sur environ 0,5 s (non faite, constante à proposer).

**Limites.** (1) Les chances sont des chances de but par tir non contré selon `shot_probability`, pas des buts : les buts observés (3,08 contre 3,08) sont trop bruités pour départager (±0,5 par match). (2) La dynamique est calculée sur le dernier point visé du gardien en placement ou en face-à-face ; au tir il l'est dans 100 % des cas mesurés. (3) La limite du 03c (A2) reste : sans effet sur cette décomposition. (4) La série A n'a pas la hausse du 03c : le plafond de 16 m, la ligne de référence du bloc et la couverture de la profondeur ne sont pas modifiés ici.

## 13. Gardien : issue du ballon après une sortie, par ballon (ticket v2-realisme/03i, 50 matchs, 07/11/2026)

`uv run python -m scripts.bench_series 50 --processus 7 --json .scratch/v2-realisme/mesures/03i.json` (graine d'audit 20260923, rapport `03i.txt`), moteur du 03h (`32209f1`) avec les indicateurs du 03i. **Mesure seulement, aucune calibration, aucun réglage du filtre de portée.**

**Indicateurs ajoutés au banc (seuils du ticket).** Un **ballon** est un épisode continu de ballon libre : de la perte du porteur à la prise du ballon par un joueur ou à l'arrêt du jeu (remise en jeu en attente). Pour chaque ballon où le gardien est en sortie au moins une fois, on suit sa **première** sortie : qui a le ballon **3 s** après (gardien, coéquipier, adversaire, ballon encore libre, ou jeu arrêté par type de remise), s'il y a eu un **tir adverse dans les 5 s après** la sortie, et (ajouté pendant la mesure) si le ballon **est lui-même un tir adverse** (tir de l'adversaire dans les 5 s **avant** la sortie). Les courses gagnantes masquées du 03g sont recomptées **par ballon**. Les ballons suivis moins de 5 s en fin de match sont comptés à part (« non résolus ») : le compteur est collecté mais **pas encore affiché dans le rapport** (réserve A2 de l'expert, à ajouter à un prochain ticket de bancs ; l'égalité ballons = épisodes indique qu'il est très faible). Les instants sont ceux du tick qui précède l'appel du gardien (retard d'un tick de 0,1 s).

**Les sorties sont déjà des ballons, pas des épisodes qui clignotent.** 35,0 ballons avec sortie par match [32,7 ; 37,3] pour 35,0 épisodes de sortie : le rapport est exactement 1. Même chose pour les courses gagnantes masquées (coéquipier plus rapide 18,68 [17,34 ; 20,02] contre 18,7 par épisode ; coéquipier battu 2,92 [2,14 ; 3,70] contre 2,92). Le clignotement supposé aux réserves A1 et A2 du 03g n'existe pas pour les sorties ; il existe pour le face-à-face (32 épisodes par match, 03e). Les chiffres du 03g restent donc exacts, y compris le majorant de 2,9 courses perdues par match, qui est en fait le nombre de ballons.

**Issue à 3 s, tous les ballons avec sortie (moyenne des parts par match, IC 95 %).**

| Ballon 3 s après la première sortie | Part | IC 95 % |
|---|---|---|
| Au gardien | 4,9 % | [3,7 ; 6,1] |
| À un coéquipier | 2,2 % | [1,5 ; 2,9] |
| À l'adversaire | 0,9 % | [0,5 ; 1,4] |
| Encore libre | 12,2 % | [10,6 ; 13,9] |
| Sortie de but | 57,2 % | [55,1 ; 59,2] |
| Corner | 19,4 % | [17,6 ; 21,2] |
| Engagement (but) | 3,2 % | [2,3 ; 4,1] |
| Autre arrêt de jeu | 0 % | |

**Trouvaille : 70,9 % de ces ballons sont des tirs adverses** [69,0 ; 72,8] (tir de l'adversaire dans les 5 s qui précèdent la sortie). Le gardien est donc surtout en « sortie » sur un tir qui part, et la sortie se termine en sortie de but (57 %), en corner (19 %) ou en but (3 %), pas en prise de balle. La part de sorties « gagnées » de 4,9 % du 03g (relance) correspond au 4,9 % de ballons au gardien ici : elle ne dit presque rien sur les sorties sur ballon en profondeur. Un tir adverse **après** la sortie est rare (1,3 % [0,8 ; 1,8]).

**Ballons qui ne sont pas des tirs** (10,16 par match [9,26 ; 11,07], 29 % des ballons) : c'est le cas visé par la réserve A1 du 03d (passe en profondeur coupée).

| Ballon 3 s après | Part | IC 95 % |
|---|---|---|
| Au gardien | 14,9 % | [11,6 ; 18,2] |
| À un coéquipier | 5,8 % | [2,8 ; 8,9] |
| À l'adversaire | 2,4 % | [1,2 ; 3,5] |
| Encore libre | 24,1 % | [20,5 ; 27,7] |
| Sortie de but | 5,9 % | [3,7 ; 8,1] |
| Corner | 45,5 % | [40,9 ; 50,2] |
| Engagement (but) | 1,4 % | [0,4 ; 2,3] |

Sur ces ballons, le gardien a le ballon 3 s après environ six fois plus souvent que l'adversaire (14,9 % contre 2,4 %), et l'adversaire ne l'a que dans 2,4 % des cas : le gardien ne perd pas le ballon au profit de l'attaquant. Mais seuls 20,7 % sont des prises nettes (gardien ou coéquipier), et **45,5 % finissent en corner**, ce que cet indicateur n'explique pas. Hypothèse, non démontrée : ballons déviés ou dégagés derrière la ligne par le gardien ou un défenseur, ou tirs plus anciens que la fenêtre de 5 s. Le ballon ne distingue pas non plus une passe en profondeur adverse d'un dégagement ou d'une passe en retrait de sa propre équipe ; la preuve du cas « passe en profondeur coupée » reste donc **indirecte**.

**Limites.** (1) Environ 10 ballons hors tir par match : les intervalles sont larges (±3 à ±5 points). (2) « Tir » = tir de l'adversaire dans les 5 s qui précèdent la première sortie (fenêtre du ticket, non calibrée). (3) Le ballon est suivi depuis la première sortie : un ballon qui change de nature (déviation, rebond) reste classé selon cet instant. (4) Les ballons où la sortie arrive en fin de match, avec moins de 5 s de suivi, sont écartés (compte « non résolus »).

**Réserve A1 de l'expert (acceptée).** Le « 71 % de tirs » est une **proximité temporelle** (tir adverse dans les 5 s qui précèdent la sortie), pas l'état du ballon : un rebond ou un ballon contré y sont aussi classés « tir ». Les 45,5 % de corners des ballons hors tir restent sans explication (pistes non testées : centres ou corners joués longs, tirs plus anciens que 5 s). **Condition :** avant de régler le filtre de portée ou la sortie sur tir (05b, 18e), trier par état du ballon (tir en vol, rebond, centre) dans le ticket concerné ; ne pas prendre ce 71 % pour une preuve de tir en vol.

**À décider par le propriétaire (aucun réglage fait ici).** Le moteur traite un tir en vol comme un ballon libre pour le déclenchement de la sortie du gardien (`gardien.race`, 03d) : sur 71 % des ballons à sortie, le gardien « va chercher le ballon » vers son point d'arrêt au lieu de se placer pour l'arrêt. Le rapprocher de l'arrêt par portée (`v2-realisme/05b`) ou du calibrage 18e est une piste ; elle n'est pas dans le périmètre du 03i.

**Déterminisme.** Deux exécutions de 2 matchs (`03i-det1.txt`, `03i-det2.txt`) : sorties identiques, hors la ligne de durée de calcul.

## 14. Gardien : sorties triées par état du ballon (ticket v2-realisme/03j, 50 matchs, 08/11/2026)

`uv run python -m scripts.bench_series 50 --processus 7 --json .scratch/v2-realisme/mesures/03j.json` (graine d'audit 20260923, rapport `03j.txt`), moteur du 03i (`e76ddf5`) avec les indicateurs du 03j. **Mesure seulement : aucune constante du moteur, aucun réglage du filtre de portée, de `gardien.race` ni de la sortie sur tir.** Réserve A1 de l'expert du 03i.

**Définition de l'état (proposée avant le code, acceptée d'office).** Chaque ballon avec sortie reçoit un seul état, lu à sa première sortie. Le moteur ne pose `shot_for` que pour un tir qui entre ; un tir « à côté », contré ou arrêté n'a aucun drapeau propre. L'état vient donc de **l'issue du dernier tir tracé de l'adversaire** (`ShotEvent`) dans les 5 s qui précèdent la sortie (but, à côté, contré, repoussé, claqué ; l'instant du tir et celui de la sortie coïncident au tick près, écart minimal 0,0 s sur un match instrumenté) ; à défaut, par les drapeaux du ballon : `rebound` (rebond sans tir récent), `receiver` (passe ou centre), sinon « autre » (dégagement, déviation, ballon perdu). Le tir de sa propre équipe ou plus ancien que 5 s n'entre pas. Le compteur « non résolus » (réserve A2 du 03i) est ajouté au rapport : **0,0 par match**.

**Nombre de ballons avec sortie par état (par match, IC 95 %).**

| État du ballon à la sortie | Par match | IC 95 % | Part |
|---|---|---|---|
| Tir à côté | 22,26 | [20,67 ; 23,85] | 63,6 % |
| Tir contré | 7,32 | [6,59 ; 8,05] | 20,9 % |
| Tir claqué par le gardien | 1,80 | [1,42 ; 2,18] | 5,1 % |
| Tir qui entre (but) | 1,10 | [0,79 ; 1,41] | 3,1 % |
| Tir repoussé par le gardien | 0,80 | [0,55 ; 1,05] | 2,3 % |
| Passe ou centre | 0,58 | [0,37 ; 0,79] | 1,7 % |
| Autre (dégagement, déviation) | 1,16 | [0,89 ; 1,43] | 3,3 % |
| Rebond sans tir récent | 0 | | 0 % |
| **Total** | **35,02** | [32,73 ; 37,31] | 100 % |

La somme des états égale les ballons avec sortie du 03i (35,02), vérifié par un test et par la mesure.

**Les tirs sont 95,0 % des ballons avec sortie, pas 71 %.** Le chiffre du 03i était sous-estimé : il s'appuyait sur l'appel du banc au tir (`on_shot`), qui ne voit pas les tirs contrés (deux cas relevés sur un match instrumenté : 61 appels pour 74 événements tracés). Les 10,2 ballons « hors tir » du 03i sont pour l'essentiel des **tirs contrés** (7,3 par match). Le corner, 45,5 % de ces ballons au 03i, est expliqué : un tir contré finit en corner dans 54,9 % des cas, un tir claqué dans 96,7 %.

**Croisement avec le « hors tir » du 03i (critère 4 du ticket).** Les 10,16 ballons par match que le 03i classait « hors tir » se répartissent ainsi, avec la part qui finit en corner (somme : 4,64 corners par match, soit 45,7 % ; le 03i donnait 45,5 %) :

| État du ballon | Ballons « hors tir » du 03i par match | dont corner par match |
|---|---|---|
| Tir contré | 7,32 | 4,02 |
| Autre (dégagement, déviation) | 1,16 | 0,32 |
| Tir à côté | 0,66 | 0,08 |
| Passe ou centre | 0,58 | 0,02 |
| Tir claqué | 0,20 | 0,20 |
| Tir qui entre | 0,14 | 0 |
| Tir repoussé | 0,10 | 0 |
| Tir capté, rebond sans tir récent | 0 | 0 |

Les corners « hors tir » sont donc des **tirs contrés** à 87 % (4,02 sur 4,64), pas des centres ni des dégagements : les centres et les dégagements pèsent 0,34 corner par match. L'état « tir capté » est classé mais vaut 0 (un tir capté laisse le ballon au gardien, il n'y a pas de sortie).

**Issue à 3 s selon l'état (agrégé sur 50 matchs).**

| État | Gardien | Coéquipier | Adversaire | Encore libre | Sortie de but | Corner | But |
|---|---|---|---|---|---|---|---|
| Tir à côté (1 113 ballons) | 0,7 % | 0,6 % | 0,4 % | 5,8 % | **89,1 %** | 3,2 % | 0 % |
| Tir contré (366) | 16,4 % | 1,1 % | 0 % | 26,8 % | 0,8 % | **54,9 %** | 0 % |
| Tir claqué (90) | 0 % | 0 % | 0 % | 1,1 % | 2,2 % | **96,7 %** | 0 % |
| Tir repoussé (40) | 0 % | 15,0 % | 7,5 % | **77,5 %** | 0 % | 0 % | 0 % |
| Tir qui entre (55) | 0 % | 0 % | 0 % | 0 % | 0 % | 0 % | **100 %** |
| Passe ou centre (29) | 3,4 % | 3,4 % | 3,4 % | **72,4 %** | 10,3 % | 3,4 % | 3,4 % |
| Autre (58) | 19,0 % | 32,8 % | 17,2 % | 3,4 % | 0 % | 27,6 % | 0 % |

**Ce que cela dit du gardien.**
- **Le gardien « sort » surtout sur un tir qui s'en va.** 22,3 ballons par match sont des tirs à côté, qui finissent en sortie de but dans 89 % des cas ; le gardien a le ballon à 3 s dans 0,7 %. Ces « sorties » sont une course vers un ballon qui quitte le terrain. La part de sorties « gagnées » (4,9 % au 03g et au 03i) mélange ces 22 courses perdues d'avance avec les rares vraies sorties.
- **Le cas visé par la réserve A1 du 03d (passe en profondeur coupée) est trop rare pour être prouvé.** « Passe ou centre » : 0,58 ballon par match (29 sur 50 matchs), « autre » 1,16 (58). À 72 % encore libre à 3 s pour les passes, aucune conclusion sur le gain du ballon n'est permise. Cette preuve ne se fera pas par le banc sur matchs entiers : une scène contrôlée (`tests/scenes.py`) ou un ticket qui force la situation est la voie.
- **Sur « autre »** (dégagements, déviations), le gardien a le ballon à 3 s dans 19 % des cas, un coéquipier dans 33 %, l'adversaire dans 17 % : seul état où la sortie ressemble à une vraie prise de ballon (58 ballons, intervalle large).

**Limites.** (1) L'état « tir » est une proximité de 5 s entre le tir tracé de l'adversaire et la sortie ; un tir dévié puis un second ballon dans la fenêtre seraient classés « tir ». (2) Un tir « à côté » peut encore être dévié en route (`ShotEvent`) : classé « à côté ». (3) « Rebond sans tir récent » vaut 0 : les drapeaux `rebound` ne servent jamais seuls. (4) Parts de l'issue à 3 s agrégées (pas d'intervalle par état) ; les états rares (passe 29, repoussé 40, but 55) ont des effectifs faibles. (5) « Passe ou centre » est lu par `receiver` seul : il mélange les passes adverses coupées et les passes de sa propre équipe vers le gardien (passe en retrait) ; 0,58 ballon par match, effectif trop faible pour les séparer, à faire par `last_pass_team` dans une prochaine mesure (réserve A2 du 03j).

**À décider par le propriétaire (aucun réglage fait ici).** Le moteur traite un tir en vol comme un ballon libre pour déclencher la sortie du gardien (`gardien.race`, 03d, `loose_in_reach`) : 63,6 % des sorties sont des courses vers un tir à côté. Les candidats à écarter de ce déclencheur sont les **tirs à côté et les tirs qui entrent : 23,4 ballons par match**, les seuls dont la trajectoire est décidée au départ du tir. Les 9,9 autres tirs par match (contrés, repoussés, claqués) sont des ballons déviés, donc des seconds ballons que le gardien peut jouer (16,4 % des contrés finissent au gardien, 77,5 % des repoussés restent libres) : ils restent des ballons libres. Projection : environ 11,7 sorties par match (35,02 − 22,26 − 1,10), **à mesurer, non affirmée** ; le chiffre « environ 2 » (tous les tirs retirés) est une borne basse, qui ferait perdre au gardien le réflexe de suivre un rebond. C'est une modification de comportement du gardien, à traiter en ticket dédié (`v2-realisme/03k`) ou avec le `05b` (arrêt par portée), avec mesure avant et après sur les deux populations (tirs en vol et ballons déviés).

**Déterminisme.** Deux exécutions de 2 matchs (`03j-det1.txt`, `03j-det2.txt`) : sorties identiques, hors la ligne de durée de calcul.

## 15. Gardien : tirs en vol retirés du déclencheur de sortie (ticket v2-realisme/03k, 50 matchs appariés, 08/11/2026)

`uv run python -m scripts.bench_series 50 --processus 7 --json .scratch/v2-realisme/mesures/03k.json` (graine d'audit 20260923, rapport `03k.txt`), comparée à `03j.json` (`--comparer`, rapport `03k-comparaison.txt`). **Changement de comportement, sans aucune constante nouvelle** : le moteur pose un drapeau `shot_wide` au départ d'un tir « à côté » (le tir qui entre avait déjà `shot_for`) ; `BallState.shot_in_flight` les réunit ; dans `cerveau._keeper`, un tir en vol n'entre plus dans `reach` : le gardien reste en placement, avec la raison tracée « tir en vol : il garde sa place pour l'arrêt, le ballon ne peut pas être pris ». Le drapeau est effacé aux cinq sites qui remettent déjà `pass_from` et `rebound` à zéro (touche d'un joueur, ballon sorti, ballon mort, remise en jeu, nouvelle action d'un porteur). Un ballon contré, repoussé ou claqué (`rebound`, sans drapeau) reste un ballon libre. Deux indicateurs ajoutés : placements du gardien sur tir en vol (état « placement, tir en vol », distinct de « ballon libre laissé ») et joueurs de champ en rôle `BALLON_LIBRE` pendant un tir en vol (mesure seule).

**Sorties du gardien par match (50 matchs appariés).**

| État du ballon à la première sortie | 03j (avant) | 03k (après) | Écart apparié |
|---|---|---|---|
| Tir à côté | 22,26 | 0,74 | −21,52 ± 1,6 |
| Tir qui entre (but) | 1,10 | **0** | −1,10 ± 0,31 |
| Tir contré | 7,32 | 7,48 | bruit |
| Tir claqué | 1,80 | 1,84 | bruit |
| Tir repoussé | 0,80 | 0,74 | bruit |
| Passe ou centre | 0,58 | 0,48 | bruit |
| Autre (dégagement, déviation) | 1,16 | 1,34 | bruit |
| **Ballons avec sortie** | **35,02** | **12,62** | **−22,4 ± 1,9** |

Les sorties (épisodes de l'état) sont 12,68 par match, contre 35,02 ; elles ne coïncident plus exactement avec les ballons avec sortie (écart de 0,06, dont 0,02 ballon non résolu en fin de match). La projection du ticket (environ 11,7) est dépassée de 8 % (12,6), sous les 20 % demandés : l'écart vient de la hausse de « autre » et de « contré » dans le bruit, et des tirs à côté touchés en route (ci-dessous).

**Les 0,74 sorties restantes sur « tir à côté » (critère du ticket : 0).** Aucune n'est un tir en vol : toutes sont « tir récent » au sens de l'indicateur (croisement avec le « hors tir » du 03i : 0). Une sonde sur 4 matchs (4 cas) montre un ballon à 12 à 13 m/s, `shot_wide` déjà faux depuis 0,1 à 0,3 s, dernier joueur à l'avoir touché (un défenseur) : le tir à côté a été **touché en route**, le drapeau est tombé comme le ticket le prévoit (« effacé dès que le ballon change d'état »), le ballon est redevenu un ballon libre ordinaire et le gardien peut le disputer. Ce sont 3 % des 23,4 tirs à côté par match. Le critère « 0 » est donc tenu pour un tir en vol et non pour un tir dévié.

**Placement sur tir en vol et courses des autres.**
- Placements des deux gardiens sur un tir en vol : 63,5 par match (deux gardiens, soit 31,8 par gardien) pour environ 26,5 tirs en vol par match (23,4 à côté et environ 3,1 qui entrent), soit environ 53 épisodes pour deux gardiens : la raison « tir en vol » est produite pour les deux gardiens, y compris celui du camp du tireur (réserve A3 de l'expert, trace trompeuse, comportement identique). Les 10 épisodes en plus ne sont pas expliqués (alternance d'état d'un gardien pendant un même tir, possible) : c'est un compte d'épisodes de trace, à lire avec prudence, sans effet sur le moteur (réserve A2 de l'expert). Les « ballons libres laissés » baissent de 42,5 à 34,3 (−8,2 ± 2,4) : l'indicateur ne compte plus les tirs en vol.
- **Joueurs de champ qui courent encore derrière un tir en vol (non modifiés, critère du ticket) :** 177,6 épisodes par match sur un tir à côté (soit 7,6 joueurs par tir à côté, pour 23,4 tirs à côté par match) et 18,2 sur un tir qui entre. Ce défaut reste entier côté joueurs de champ ; l'arrêt par portée reste au 05b, la correction éventuelle à proposer au propriétaire.

**Qualité des sorties restantes.** Sorties réussies 5,0 % → 13,9 % (+8,4 points), sorties disputées gagnées 4,9 % → 13,7 % (+8,6 points, IC [5,9 ; 11,3]), sorties disputées 33,3 → 12,2 par match, sorties très disputées 9,1 → 5,6. Ballon au gardien à 3 s : 4,6 % → 12,8 %. La « sortie gagnée » mesure maintenant des ballons disputables.

**Effets de jeu, sans réglage (écarts appariés, IC 95 %).** Aucun n'est au-delà du bruit : buts par match +0,04 [−0,50 ; +0,58] (3,08 → 3,12), tirs par équipe −0,30 [−1,31 ; +0,71], chance moyenne des tirs +0,00001 [−0,006 ; +0,006], arrêts par match −0,46 [−1,48 ; +0,56], corners par match −0,5 [−1,56 ; +0,56], conversion −0,0002, distance moyenne du gardien à son but +0,007 m [−0,05 ; +0,06]. Sur les 411 lignes comparées, 40 sortent de l'IC à 95 % : 32 sont des indicateurs du gardien ou de ses sorties, attendus ; les 8 autres sont de très petits écarts (réussite moyenne des passes +0,0018, largeur avec ballon −0,04 m, quelques indicateurs du milieu défensif sur 39 matchs) sans lien avec le gardien, que le hasard seul produit (à 5 %, 411 lignes en donnent environ 20).

**À décider par le propriétaire.** Les joueurs de champ qui courent derrière un tir à côté (177,6 épisodes par match) : ticket à créer après le 05b si l'on veut qu'ils gardent leur place comme le gardien. Le tir contré (7,5 par match) reste un ballon libre pour le gardien ; il finit en corner dans 55 % des cas.

## 16. Conduite : même risque de perte à l'évaluation et à la résolution (ticket v2-realisme/04a, 50 matchs appariés, 08/11/2026)

**Ce que fait le moteur.** Une seule fonction, `decision.keep_ball_probability`, donne la chance de garder le ballon en conduisant sur une durée de référence `DRIBBLE_REFERENCE_S` = 1,5 s. L'évaluation de l'option (`dribble_loss_probability`) et la résolution en match (`dribble_lost`, un tirage par intervalle de décision de 0,5 s, flux DUEL) la lisent toutes les deux ; la perte par intervalle vaut `1 − garde^(intervalle / 1,5 s)`. La perte « sous pression » (`PRESSURE_KEEP_SHARE`) a quitté la conduite pour ne pas compter deux fois avec le tacle, qui reste tiré à part ; elle reste pour les passes. Strength et Balance ne sont pas lus (règle R1 de la carte des attributs).

**Indicateurs ajoutés** (`scripts/measure_v2.py`, `scripts/v2_indicators.py`) : intervalles de conduite par match, pertes par match et par intervalle, ventilés conduite libre (gêne < 0,1) et serrée (gêne ≥ 0,5).

**Résultat de la série (50 matchs, graine d'audit 20260923, comparée à la série du 03k).**
- Conduite : 2 277 intervalles par match [2 203 ; 2 351], 87,6 pertes par match [84,1 ; 91,1], soit 3,85 % par intervalle. Libre : 141 intervalles, 0,64 % de perte ; serrée : 1 839 intervalles, 4,30 %. Le risque réel croît avec la gêne, comme l'évaluation.
- Chiffre de référence réel : non trouvé. Aucune source chiffrée sur la réussite moyenne des dribbles en conduite serrée ; l'ordre de grandeur, environ 50 % de dribbles réussis chez les dribbleurs de volume, vaut comme indication et non comme cible. Aucune constante n'a été réglée sur ce chiffre.

**Effets sur le jeu (écarts appariés, IC 95 %, sans réglage).** Le porteur ne voit plus la pression compter deux fois dans la conduite ; elle devient donc l'option la plus attractive.
- Choix de la conduite 45,3 % → 73,7 % des décisions (+28,4 points [26,5 ; 30,3]), passe 51,6 % → 24,7 %, tir 3,05 % → 1,52 %. Part des décisions, une conduite se prolonge sur plusieurs décisions.
- Passes par match 1 032 → 816 (−215,8 [−232,7 ; −198,9]), réussite des passes 69,5 % → 72,4 % (+2,9 points), pertes de balle par match 343 → 295 (−47,8), temps par possession de joueur 2,26 s → 3,02 s (+0,76 s), possession d'équipe +2,6 s.
- Tirs par équipe 23,5 → 19,4 (−4,1 [−5,7 ; −2,5]), part des tirs issus d'une conduite 60,2 % → 69,8 %, tirs de contre −9,4 par match. Buts par match 3,12 → 2,78 (−0,34 [−1,13 ; +0,45], dans le bruit), tirs cadrés +2,1 points, arrêts par match 15,2 → 13,0.
- Tacles par match 33,1 → 42,2 (+9,2 [7,9 ; 10,5]) : plus de conduites sous pression, donc plus de tacles tentés au taux calibré. Fautes +3,0 par match, coups francs +2,6, corners −2,6.
- Appels par match −153, course à plus de 19,8 km/h −2,3 points de la distance : moins de passes à préparer.
Sur les 413 lignes comparées, 219 sortent de l'IC (le moteur change vraiment de répartition entre conduite et passe) ; le but, la conversion et la répartition des tirs de près restent dans le bruit.

**Lecture.** Les passes passent de 91 au-dessus à 125 au-dessous de la référence R7 (941 par match, Premier League 2023-24) : la baisse ne vaut pas rapprochement du réel. Les tirs tracés par équipe (23,2 contre 28,7 au 03k) restent au-dessus des 8 à 15 de R1. Le surcroît de conduite est le point à surveiller (74 % des décisions, dont 81 % des intervalles avec un adversaire à moins de 2,5 m) ; ces volumes ne sont pas une référence de réalisme (réserve A1 de l'expert, à traiter aux tickets 04b et 04c). Le tir recule de 3,05 % à 1,52 % des décisions : à regarder au 04b/04c. Le tacle (calibré à 33 par match au ticket précédent) monte à 42 : son recalibrage est à décider avec le propriétaire, non fait ici.

**Déterminisme.** Deux exécutions de `measure_v2 2` à graine fixée donnent des sorties identiques, à la ligne de temps de calcul près.

**Suite complète.** 2 544 passés, 14 désélectionnés (trois tests existants adaptés : raison « face-à-face » du gardien admise par un test à graine fixée, conduite à 99 de Finishing pour le « bon finisseur » du bord de surface, choix de la passe imposé dans le test de réception).

## 17. Conduite : où va le ballon perdu (ticket v2-realisme/04b, 20 matchs, 08/11/2026)

**Ce que fait le moteur.** Une perte de conduite (04a) a deux issues, tirées dans le flux DUEL par `decision.lost_carry_outcome`. Un adversaire à moins de 1,5 m (la portée du tacle) prend le ballon avec la probabilité de la gêne (70 % à 1,5 m, 100 % au contact) : le ballon lui passe comme sur un tacle gagné. Sinon, c'est une touche trop longue : le ballon part devant le porteur et s'arrête, après une course de 1,5 à 4 m depuis le point où il est lâché (à environ 0,4 m du porteur), dans ± 30° de sa direction de conduite, puis il est disputé comme tout ballon libre (rôle `BALLON_LIBRE`, porteur écarté 0,5 s). Sans adversaire au contact, jamais de dépossession. Aucun attribut n'est lu (la déviation ne dépend plus de la vitesse de course, de Composure ni du flux PASSE). Chiffres réels pour ces bornes : non trouvés.

**Indicateurs ajoutés** (`scripts/measure_v2.py`, `scripts/v2_indicators.py`) : pertes par dépossession et par touche trop longue par match, part des dépossessions.

**Résultat (20 matchs, graine d'audit 20260923).** 86,6 pertes de conduite par match [79,6 ; 93,5] (87,6 sur 50 matchs au 04a) : **46,2 dépossessions (53,4 %)** [42,7 ; 49,7] et **40,4 touches trop longues (46,6 %)** [35,8 ; 45,0]. Perte par intervalle : 0,42 % en conduite libre, 4,36 % en conduite serrée (0,64 % et 4,30 % au 04a). Volumes voisins du 04a, hors comparaison appariée (20 contre 50 matchs) : conduite 72,5 % des décisions (73,7 %), passes 848 par match (816), tirs par équipe 18,3 (19,4), tacles 41,2 (42,2), buts 2,95 (2,78), tous dans le bruit.

**Lecture.** La part de dépossession vient de la proportion de pertes subies avec un adversaire à moins de 1,5 m, non d'un réglage. Ce que devient la touche trop longue (reprise par le porteur, par l'adversaire, par un coéquipier) n'est pas tracé ici : il est regardé au 04c. Les volumes de conduite (réserve A1 du 04a) restent à examiner au 04c ; ils ne sont pas une référence de réalisme.

**Déterminisme.** Deux exécutions de `measure_v2 2` à graine fixée donnent des sorties identiques, à la ligne de temps de calcul près.


## 18. Conduite : risque annoncé, probabilité calculée, résultat observé (ticket v2-realisme/04c, 50 matchs, 08/11/2026)

**Ce que mesure l'indicateur.** À chaque tirage de perte de conduite (un par intervalle de décision de 0,5 s, `decision.dribble_lost`), le banc note le risque évalué à cet instant (`dribble_loss_probability`, la fonction que lit l'évaluation de l'option) et la perte tirée, rangés par tranche de gêne du porteur (`pressure`) et par tranche de Dribbling (`CARRY_PRESSURE_BINS`, `CARRY_DRIBBLING_BINS`, `scripts/v2_indicators.py`). Écart = perte tirée − risque évalué, en points. Deuxième colonne : la perte « avec tacle gagné » compte aussi le tacle gagné sur ce porteur avant sa décision suivante (le tacle est tiré à part, 04a). Mesure seule : le jeu n'est pas modifié.

**Résultat (50 matchs, graine d'audit 20260923), par tranche de gêne.**

| Gêne | Intervalles par match | Risque évalué | Perte tirée | Écart (points) | Perte avec tacle | Écart avec tacle |
|---|---|---|---|---|---|---|
| [0 ; 0,1[ | 136,0 | 0,62 % | 0,63 % | +0,01 | 0,63 % | +0,01 |
| [0,1 ; 0,3[ | 92,9 | 1,62 % | 1,76 % | +0,15 | 1,76 % | +0,15 |
| [0,3 ; 0,5[ | 197,9 | 2,66 % | 2,47 % | −0,19 | 2,48 % | −0,18 |
| [0,5 ; 0,7[ | 597,4 | 3,72 % | 3,54 % | −0,19 | 3,59 % | −0,13 |
| [0,7 ; 0,9[ | 1 208,7 | 4,71 % | 4,76 % | +0,05 | 5,04 % | +0,33 |
| [0,9 ; +[ | 8,3 | 5,35 % | 5,76 % | +0,40 | 5,76 % | +0,40 |

Par Dribbling : [0 ; 40[ 36,7 intervalles, écart −0,18 ; [40 ; 55[ 349,0, −0,24 ; [55 ; 70[ 1 221,0, +0,03 ; [70 ; +[ 634,6, −0,02 (risque évalué 4,5 % → 3,5 % de la tranche basse à la haute).

**Lecture.**
- **Critère tenu** : écart maximal 0,40 point (sous 3 points) sur toutes les tranches de gêne, 0,24 sur celles de Dribbling. Le plus grand écart tombe sur la tranche la plus vide (8 intervalles par match, 417 sur la série, erreur type environ 1,1 point) : il est dans le bruit. Les autres écarts sont de 0 à 1,7 erreur type.
- **Ce que la mesure prouve et ne prouve pas.** L'évaluation et le tirage lisent la même fonction (04a) : l'accord est attendu, et l'indicateur sert de garde-fou si l'un des deux dérive (test synthétique : un moteur qui perdrait deux fois plus donne un écart égal au risque évalué). Il ne dit pas que le niveau de risque est réaliste : 3,86 % par intervalle de 0,5 s, soit 86,5 pertes de conduite par match ; chiffre de référence réel : non trouvé (voir la section 16).
- **Le tacle n'ajoute pas de perte cachée** : 3,8 tacles gagnés par match tombent dans un intervalle de conduite ouvert (sur 2 241 intervalles), soit +0,0 à +0,3 point selon la tranche. Les 42,1 tacles par match tombent donc pour l'essentiel hors d'un intervalle de conduite ouvert (porteur qui vient de recevoir, de passer ou de tirer) ; cette répartition n'est pas analysée ici.
- **Limite de la colonne « avec tacle »** (réserve A1 de l'expert) : un tacle gagné n'est compté que s'il tombe aux ticks +0,1 à +0,4 s après le tirage ; le tick +0,5 s, où le moteur résout le tacle juste avant la décision suivante, est exclu (`< DECISION_INTERVAL_S`). Environ un tacle sur cinq de ceux qui tombent dans un intervalle ouvert (3,8 par match) est donc manqué, soit au plus 0,8 par match et environ +0,1 point sur la tranche concernée. Le critère des 3 points (colonne « perte tirée ») n'est pas touché. Correctif d'une ligne si la colonne devient une mesure : `<= DECISION_INTERVAL_S + 1e-9`, avec un test à 0,5 s compté.
- **Dribbling pèse peu par intervalle** (3,5 à 4,5 % de la tranche haute à la basse) : l'effet est réel mais faible sur 0,5 s ; sur la durée de référence de 1,5 s il se cumule (section 16).

**À refaire** après les tickets 04e, 07 et 11 (`python -m scripts.measure_v2 50`, clés `calibration conduite, …`).

**Réserves du 04b non traitées ici** (le ticket 04c est une validation, sans changement de moteur) : A1, la dépossession ne reprend pas les garde-fous du tacle (`engaged`, `tackle_ban_until_s`, `offside_out_until`) ; A3, le porteur écarté 0,5 s dépasse le ballon libre. Le banc ne voit pas ces états depuis `lost_carry_outcome` : à traiter dans un ticket dédié si le propriétaire le décide.

## 19. Tir : occasion, exécution, gardien, par attribut (ticket v2-realisme/06b, 50 matchs et profils forcés, 09/11/2026)

**Ce que mesurent les indicateurs.** Chaque tir hors penalty (clés `décomposition du tir, …`, `scripts/v2_indicators.py`) est rangé, au moment de la frappe, dans la tranche de la note qui joue sur lui (`SHOT_NOTE_BINS`, mêmes bornes que Dribbling au 04c) : Finishing dans la surface ou Long Shots dehors (`shooting.shooting_note`), Composure si le tireur est pressé (`shot_pressure` > 0), Reflexes du gardien adverse. Par tranche :
- **occasion** : xG neutre moyen par tir (tireur et gardien moyens, section 06a), contrés compris ;
- **exécution** : xG après frappe moins xG neutre, par tir non contré (ce que la frappe ajoute ou retire à l'occasion) ;
- **gardien** : xG après frappe moins buts, par tir non contré (buts évités par le gardien par rapport à un gardien moyen ; positif : il en évite).
- **calibration de l'xG après frappe** (réserve A1 du 06a) : xG après frappe moins buts sur les tirs cadrés jugés par le gardien, par match, recalculé pour plusieurs étalements (`PSXG_SPREADS_M`) à partir de l'écart et du temps tracés.

**Calibration (50 matchs, graine d'audit, 10 lots de 5, jeu identique au 06a).** xG après frappe moins buts, par match : étalement 0,05 m −0,12 ± 0,07 ; 0,10 m −0,06 ± 0,08 ; **0,15 m +0,02 ± 0,09** ; 0,20 m +0,12 ± 0,11 ; 0,30 m (valeur du 06a) +0,33 ± 0,12. `shooting.PSXG_SPREAD_M` passe à 0,15 m (critère : écart sous 2 erreurs types, tenu).

**Par attribut : profils forcés (note 99 contre 11, 20 matchs par profil, 5 lots appariés de 4 matchs, étalement 0,15 m).** La copie neutre du tireur et du gardien (`shooting.NEUTRAL_ATTRIBUTES`, même valeur par défaut que `attributes=None`) n'est pas forcée (`measure_v2._force_attribute`, réserve A1 de l'expert : la première série avait un xG neutre qui recevait la note forcée). Écart 99 − 11 : moyenne des écarts par lot apparié (même graine, rôles inversés) ± erreur type.

| Profil | Tranche | Tirs (non contrés) | Occasion (xG neutre) | Exécution, par tir | Gardien, par tir |
|---|---|---|---|---|---|
| Finishing (surface) | 11 | 104 (79) | 0,221 | −0,027 | −0,018 |
| Finishing (surface) | 99 | 147 (114) | 0,146 | +0,117 | +0,003 |
| Finishing, écart 99 − 11 | | | −0,060 ± 0,034 | **+0,139 ± 0,036** | +0,021 ± 0,013 |
| Long Shots (dehors) | 11 | 189 (160) | 0,019 | −0,005 | −0,005 |
| Long Shots (dehors) | 99 | 369 (290) | 0,021 | +0,023 | +0,011 |
| Long Shots, écart 99 − 11 | | | +0,003 ± 0,001 | **+0,030 ± 0,008** | +0,015 ± 0,003 |

**Lecture.**
- **Exécution** : le gain croît avec la note, de 3,9 erreurs types pour Finishing dans la surface et de 4,0 pour Long Shots dehors. Une note de 11 retire de l'occasion (−0,03 et −0,005 par tir), une note de 99 en ajoute.
- **Occasion** : avec Finishing 99, l'équipe tire plus (147 tirs contre 104) depuis de moins bonnes positions (xG neutre 0,146 contre 0,221, 1,8 erreur type) : la décision de tirer lit `shot_probability`, qui contient la note. Effet de décision, pas un double comptage de l'exécution. Pour Long Shots, l'écart d'occasion (+0,003) est négligeable.
- **Gardien** : les notes du gardien n'agissent pas encore sur l'arrêt physique (portée neutre du 05b ; `v2-attributs-restants/03b`). Sur la série de 50 matchs, le gain du gardien vaut +0,009 par tir pour Reflexes 55-70 comme pour 70 et plus. Le résidu qui dépend du tireur (+0,015 ± 0,003 pour Long Shots, +0,021 ± 0,013 pour Finishing) ne vient pas du gardien : l'issue est déterministe (but si l'écart dépasse la portée) alors que l'xG après frappe est lissé (étalement 0,15 m). Un tir arrêté de peu compte donc un peu de gain, et un but de peu en retire un peu. Le solde dépend de la répartition des écarts autour de la portée, qui change avec le tireur. C'est l'explication probable ; elle n'a pas été mesurée tranche par tranche. À reprendre au 06c.
- **Niveau absolu** : l'exécution est biaisée vers le haut, d'environ xG × p_contre / (1 − p_contre), parce que l'xG neutre (`occasion_quality`) compte le contre alors que l'xG après frappe ne porte que sur les tirs non contrés (réserve A2 de l'expert). Le 06c comparera l'xG après frappe à la chance neutre non contrée. Ici, seules les différences entre tranches d'occasion proche comptent.
- **Composure sous pression** : tranches de 73 à 1 172 tirs sur la série, gain d'exécution +0,05 à +0,06 sans ordre net (étalement 0,3 m) ; pas de profil forcé dans ce ticket.

**À refaire** après 06c et `v2-attributs-restants/03b` (`python -m scripts.measure_v2 50`, puis `--profil Finishing` et `--profil "Long Shots"`).

## 20. Calibration de l'xG neutre : courbe et étages de l'écart (ticket v2-realisme/06c, 500 matchs, 09/11/2026)

**Ce que mesurent les indicateurs.** Clés `calibration xG neutre, …` et `gardien par écart à la portée, …` (`scripts/v2_indicators.py`, `xg_calibration`). Tirs hors penalty rangés par tranche d'xG neutre (`XG_BINS`), pour tous les tireurs et pour les tireurs moyens (note de tir dans [55 ; 70[, `AVERAGE_NOTE`, autour de la note neutre 60) : effectif, xG moyen, taux de buts et son intervalle de Wilson à 95 %, buts moins xG par match. L'écart est découpé tir par tir en trois étages dont la somme est exactement buts moins xG :
- **contre** : chance neutre hors contre (xG / (1 − chance de contre prévue, `shooting.block_probability`, lue à la frappe)) pour un tir non contré, buts pour un tir contré, moins l'xG ; négatif : plus de contres réels que prévu ;
- **exécution** : xG après frappe moins chance neutre hors contre, sur les tirs non contrés (corrige le biais du contre du §19, réserve A1 de l'expert au 06b) ;
- **gardien** : buts moins xG après frappe, sur les tirs non contrés.

Série : matchs 1000 à 1499 (indépendants des 50 matchs du 06b), banc 01e, 7 processus, 440 min machine (estimation affichée 240 min, à recaler) ; fichiers `.scratch/v2-realisme/mesures/06c-serie.*`. Intervalles à 95 % : Wilson sur le taux agrégé, banc 01e sur les valeurs par match (`…, par match` vaut 0 dans un match sans tir de la tranche).

**Courbe, tireurs moyens (11 128 tirs).** Étages en buts par match.

| Tranche d'xG | Tirs | xG moyen | Taux de buts [IC95] | Buts − xG par match [IC95] | Contre | Exécution | Gardien |
|---|---|---|---|---|---|---|---|
| [0 ; 0,03[ | 7 556 | 0,017 | 0,023 [0,020 ; 0,026] | +0,086 [+0,038 ; +0,134] | +0,007 | +0,095 | −0,015 |
| [0,03 ; 0,06[ | 2 177 | 0,041 | 0,088 [0,077 ; 0,101] | +0,206 [+0,149 ; +0,263] | −0,006 | +0,225 | −0,013 |
| [0,06 ; 0,1[ | 585 | 0,076 | 0,178 [0,149 ; 0,211] | +0,119 [+0,082 ; +0,156] | −0,001 | +0,131 | −0,010 |
| [0,1 ; 0,2[ | 392 | 0,140 | 0,250 [0,210 ; 0,295] | +0,086 [+0,053 ; +0,119] | +0,002 | +0,096 | −0,012 |
| [0,2 ; 0,35[ | 185 | 0,259 | 0,276 [0,216 ; 0,344] | +0,006 [−0,020 ; +0,032] | −0,001 | +0,012 | −0,004 |
| [0,35 ; 0,5[ | 45 | 0,424 | 0,111 [0,048 ; 0,235] | −0,028 [−0,040 ; −0,016] | +0,000 | −0,023 | −0,006 |
| 0,5 et plus | 188 | 0,777 | 0,378 [0,312 ; 0,449] | −0,150 [−0,187 ; −0,113] | −0,054 | −0,132 | +0,036 |
| **toutes** | **11 128** | **0,048** | **0,062 [0,058 ; 0,067]** | **+0,325 [+0,225 ; +0,426]** | **−0,053** | **+0,404** | **−0,025** |

**Tous les tireurs (23 340 tirs)** : taux de buts par tranche 0,021 ; 0,093 ; 0,198 ; 0,269 ; 0,240 ; 0,219 ; 0,383 pour des xG moyens 0,017 ; 0,042 ; 0,076 ; 0,140 ; 0,260 ; 0,412 ; 0,778. Au total, buts 3,88 et xG neutre 3,04 par match, écart +0,83 [+0,66 ; +0,99] : contre −0,17 [−0,21 ; −0,13], exécution +0,93 [+0,79 ; +1,08], gardien +0,07 [−0,00 ; +0,13]. L'écart de plus que chez les tireurs moyens est attendu : l'xG neutre ignore les notes, l'exécution des bons tireurs s'y ajoute (§19).

**Lecture.**
- **Courbe trop plate.** Une seule tranche est calibrée (0,2 à 0,35). En dessous de 0,2, le taux réel vaut 1,3 à 2,3 fois l'xG ; au-dessus de 0,35, il en vaut la moitié environ (0,38 pour un xG moyen de 0,78). L'xG neutre sous-estime les petites occasions et surestime les grosses.
- **L'écart vient de l'exécution.** Chez les tireurs moyens, l'étage exécution fait +0,40 des +0,33 buts par match d'écart ; le contre −0,05, le gardien −0,03. La résolution physique (trajectoire avec erreur de visée, portée du gardien) ne suit pas la formule analytique (`_XG_LOGIT` et facteurs de `shot_probability`) : une frappe de loin cadrée bat plus souvent le gardien que la formule ne le dit, une frappe de près sur une grosse occasion le bat moins souvent. C'est exactement l'objet du 05e (recaler la formule d'évaluation sur la résolution) : ce tableau lui sert de point de départ.
- **Contre.** Prévu juste pour les tranches sous 0,5 ; au-dessus, il y a plus de contres réels que prévu (−0,05 chez les moyens, −0,16 pour tous) : de près, le contre physique (05c) touche plus que le cône de la décision.
- **Gardien.** Proche de 0 au total (lissage seul, voir ci-dessous) ; +0,04 au-dessus de 0,5 : sur ces tirs, le ballon passe le plus souvent juste au-delà de la portée, là où l'xG après frappe lissé reste sous 1.

**Gain du gardien par écart à sa portée (réserve A2 de l'expert au 06b ; tirs cadrés jugés).** Écart = distance du ballon au gardien quand il passe, moins la portée du gardien moyen à cet instant (`keeper_reach_m`).

| Écart (m) | Tirs | xG après frappe moyen | Taux de buts | xG après frappe − buts, par match |
|---|---|---|---|---|
| moins de −0,3 | 4 346 | 0,015 | 0 | +0,129 |
| [−0,3 ; −0,15[ | 407 | 0,186 | 0 | +0,151 |
| [−0,15 ; 0[ | 404 | 0,375 | 0 | +0,303 |
| [0 ; 0,15[ | 344 | 0,614 | 1 | −0,266 |
| [0,15 ; 0,3[ | 302 | 0,815 | 1 | −0,112 |
| 0,3 et plus | 1 176 | 0,977 | 1 | −0,054 |

L'arrêt est déterministe (aucun but en deçà de la portée, aucun arrêt au-delà) alors que l'xG après frappe est lissé : tout le « gain du gardien » vient de ce lissage et de la répartition des écarts, qui change avec le tireur (Long Shots : écarts surtout très négatifs). Explication du résidu du §19 confirmée. Aucun gardien ne se juge sur cet indicateur tant que l'arrêt ne dépend pas des notes (`v2-attributs-restants/03b`).

**Étalement de l'xG après frappe, revérifié sur ces 500 matchs indépendants.** xG après frappe moins buts des tirs cadrés jugés, par match : 0,05 m −0,20 [−0,26 ; −0,15] ; 0,10 m −0,15 [−0,21 ; −0,09] ; **0,15 m −0,066 [−0,132 ; −0,001]** ; 0,20 m +0,039 [−0,032 ; +0,111] ; 0,30 m +0,28 [+0,20 ; +0,36]. La valeur en vigueur (0,15 m) sous-estime de peu, à la limite de l'intervalle (−0,07 sur 3,8 buts par match, 2 %) ; le zéro tombe vers 0,18 m. Aucun réglage dans ce ticket (constante de mesure, sans effet sur le jeu) : à proposer au propriétaire avec le 05e.

**Profils forcés relancés avec l'exécution corrigée (réserve A1 du 06b ; 20 matchs par profil, mêmes matchs, mêmes tirs que le §19).** Gain d'exécution par tir non contré, contre la chance hors contre : Finishing (surface) 11 : −0,055, 99 : +0,101, écart 99 − 11 **+0,148 ± 0,039** (3,8 erreurs types) ; Long Shots (dehors) 11 : −0,010, 99 : +0,020, écart **+0,032 ± 0,007** (4,4 erreurs types). Les deux niveaux baissent d'environ 0,02 (biais du contre retiré), l'écart entre notes ne change pas. Fichiers `06c-fin*`, `06c-ls*`.

**Déterminisme.** Deux exécutions de 10 matchs (1000 à 1004 : `06c-det1`, `06c-det2`, 784 indicateurs ; 1005 à 1009 : `06c-det1b`, `06c-det2b`, 797 indicateurs) : tout est identique, seul le temps de calcul diffère.

**À refaire** après le 05e (même commande : `uv run python -m scripts.bench_series 500 --debut 1000 --processus 7`) : la courbe des tireurs moyens doit alors passer par la diagonale, tranche par tranche.

## 21. Valeur du tir dans la décision : chance évaluée contre résolution physique (ticket v2-realisme/05e, scènes et 2 x 120 matchs, 10/11/2026)

Commande : `scripts/shot_calibration.py` (`scenes`, `relever`, `verifier`). Fichiers `.scratch/v2-realisme/mesures/05e-*`.

**Avant (formule analytique et cône ; 120 matchs, graines 2000 à 2119, 5 680 tirs).** Aucune tranche de chance évaluée calibrée, et l'ordre est faux : sous 8 m de distance, chance 0,40, buts 0,20 ; de 8 à 12 m, chance 0,12, buts 0,28. Contres : 0,2 % prévus pour 9,9 % observés sous 0,05 de chance prévue, 60 % pour 40 % au-dessus de 0,5. Scène à 11 m face au but : 15 % évalué, 33 % réels ; à 6 m : 37 % évalué, 22 % réels.

**Après (`shooting._flight_shares` : écart du ballon gaussien, cadre, portée du gardien coupée par la ligne au temps de vol, portée de chaque défenseur à sa place à l'arrivée du ballon, but et contre jugés ensemble, écart par écart ; aucune constante nouvelle).**

* Scènes, 2 000 tirs par position, tireur et gardien neutres : 20 positions sur 20 sans défenseur dans l'intervalle à 95 % du taux de buts (écart maximal 1,2 point, `05e-scenes.txt`) ; contres, 7 scènes sur 7 (défenseur dans l'axe, deux qui se cachent, au contact, en course, à 2 m du tireur) ; but avec défenseurs, 6 sur 7 (défenseur à 2 m : 11,2 % contre 13,1 %).
* Matchs (120, graines 2200 à 2319, 5 804 tirs) : chance évaluée moyenne 0,090, buts 0,093. Par tranche de chance évaluée, les 7 tranches calibrées : [0 ; 0,03[ 0,016 / 0,021 ; [0,03 ; 0,06[ 0,043 / 0,052 ; [0,06 ; 0,1[ 0,077 / 0,084 ; [0,1 ; 0,2[ 0,140 / 0,152 ; [0,2 ; 0,35[ 0,256 / 0,231 ; [0,35 ; 0,5[ 0,429 / 0,371 (89 tirs) ; [0,5 ; 1[ 0,758 / 0,712. Distance : 5 tranches sur 6 (12 à 16 m : 0,191 contre 0,146 [0,117 ; 0,180]). Angle : 3 sur 4 (15 à 25° : 0,062 contre 0,071 [0,063 ; 0,080]). Contres : 4 tranches sur 5 (sous 0,05 : 1,5 % prévus, 4,1 % observés).
* Jeu : 48,4 tirs et 4,52 buts par match (avant 47,3 et 4,26), 20,2 % de tirs contrés (18,5 %), distance moyenne 21,4 m (20,8 m). Le tir vaut désormais ce que donne la physique du moteur, plus généreuse que le réel (environ 23 % à 15 m), face aux passes valorisées sur la grille réelle (xT) : réglage du volume et de la conversion au 22c, aucun ici. Temps de calcul inchangé (86,7 min pour 120 matchs sur 7 processus, 88,1 avant).
* Déterminisme : 3 matchs (2200 à 2202) joués deux fois, mêmes 136 tirs, même empreinte (`72d464c777a8`), identiques aux mêmes matchs de la série.

**Reste à faire.** Courbe du 06c sur 500 matchs (§20) non relancée dans ce ticket (environ 7 h de machine) ; le contrôle sur 120 matchs ci-dessus porte sur la même chance (l'xG neutre en est la version à notes neutres).

## 22. Validation des tirs : trajectoire, cadrage, contres, arrêts (ticket v2-realisme/05g, 50 matchs et scènes, 10/11/2026)

Commande : `scripts/shot_calibration.py rapport` sur 50 matchs (graines 2400 à 2449, 2 383 tirs, moteur avec la réserve A1 du 05d). Fichiers `.scratch/v2-realisme/mesures/05g-*`. Aucun réglage.

**Issues par distance (part des tirs).**

| Distance | Tirs | But | Arrêté | À côté | Au-dessus | Dévissé | Contré |
|---|---|---|---|---|---|---|---|
| 0 à 8 m | 92 | 0,337 | 0,130 | 0,163 | 0,022 | 0,000 | 0,348 |
| 8 à 12 m | 108 | 0,231 | 0,241 | 0,102 | 0,176 | 0,009 | 0,241 |
| 12 à 16 m | 232 | 0,207 | 0,211 | 0,228 | 0,151 | 0,017 | 0,185 |
| 16 à 20 m | 337 | 0,107 | 0,187 | 0,344 | 0,139 | 0,021 | 0,202 |
| 20 à 25 m | 830 | 0,049 | 0,193 | 0,398 | 0,139 | 0,027 | 0,195 |
| 25 à 30 m | 784 | 0,031 | 0,168 | 0,422 | 0,128 | 0,042 | 0,209 |

Conversion décroissante avec la distance, sans exception. Par angle sous lequel le tireur voit le but : buts 0,035 (sous 15°), 0,061 (15 à 25°), 0,242 (25 à 40°), 0,325 (au-delà), croissants.

**Cadrage par note (tirs non contrés ni dévissés).** En match, l'effet de la note est noyé : Finishing (surface) 0,667 [0,53 ; 0,78] sous 55 (54 tirs), 0,439 [0,36 ; 0,52] de 55 à 70, 0,500 [0,44 ; 0,56] à 70 et plus ; Long Shots (dehors) 0,302, 0,296, 0,319. Distance, angle et pression moyens identiques d'une tranche à l'autre ; le cadrage prévu tir par tir (écart du ballon, géométrie, pression) ne varie que de 0,521 à 0,547 dans la surface et de 0,314 à 0,333 dehors : environ 3 points entre tranches, sous le bruit de 50 matchs. **Scène de référence** (position fixe, 2 000 tirs, gardien neutre, `05g-scenes-note.txt`) : à 14 m face au but, 0,398 (note 25), 0,563 (60), 0,694 (95) ; à 24 m, 0,243, 0,344, 0,432, intervalles disjoints. Le mécanisme agit ; son poids en match est faible : `duel_probability` cubique et exposant 0,5 de l'exécution (28a) donnent un coefficient de 0,979 à la note 45 et 1,049 à 80, soit ± 3,5 % sur l'écart du ballon (calcul de l'expert). **Critère du ticket non tenu en match**, écart consigné. L'inversion entre [40 ; 55[ (0,681, 47 tirs) et [55 ; 70[ (0,439, 139 tirs), z ≈ 2,9, dépasse l'effet prévu : fluctuation probable, à revérifier sur un échantillon plus grand. Sensibilité des attributs de tir (constante produit) à décider avec le propriétaire au 22c.

**Contres selon les défenseurs dans le cône au départ.** 0 : 0,076 [0,060 ; 0,095] (909 tirs : défenseurs qui entrent dans la trajectoire) ; 1 : 0,280 ; 2 : 0,388 ; 3 et plus : 0,50 (10 tirs). Croissant.

**Arrêts des tirs cadrés selon la vitesse au gardien.** Sous 20 m/s : 0,911 ; 20 à 24 : 0,816 ; 24 à 27 : 0,527 ; 27 et plus : 0,370. Décroissant.

**Écarts au réel (repères du 01c), listés sans réglage (22c).** 23,8 tirs par équipe (repère 8 à 15) ; conversion 8,6 % (10 à 11 %) ; 27,2 % de cadrés (environ 33 %) ; 68,3 % des cadrés arrêtés (environ 70 %) ; 20,8 % de contrés (20 à 28 %) ; 2,8 % de dévissés ; 6,3 corners par match (environ 10) ; 4,1 buts par match.

**Corners et contres (réserve A2 du 05d).** Suite directe d'un tir contré (remise en jeu dans les 5 s, dernier toucheur défenseur) : corner 25,9 %, touche 13,3 %, sortie de but 0,4 %, en jeu 60,4 %. Corners par match : 6,3, dont 2,56 après un contre et 0,94 après un tir claqué. Selon l'angle de sortie du contre : vers l'avant (moins de 30°), 71 % de corners ; de 30 à 90°, 43 % ; renvoyé vers le tireur (plus de 90°, 53 % des contres), 7 % de corners et 85 % en jeu. **Cause** : la déviation à plat (`possession.deflect`, 05d) renvoie la moitié des contres vers le tireur ; ni le ballon contré qui monte au-dessus de la barre (hauteur, `v2-hauteur-ballon/02a`) ni l'orientation de la jambe et du corps (`v2-realisme/07a`) n'existent. Traitement à ces tickets, aucun recalage compensatoire.

**Biais de 12 à 16 m (réserve A1 du 05e).** Par distance : contre prévu contre observé, chance hors contre contre buts des non contrés, écart moyen au gardien :

| Distance | Contre prévu | Contrés | Chance hors contre | Buts des non contrés | Écart au gardien (m) |
|---|---|---|---|---|---|
| 0 à 8 m | 0,190 | 0,348 | 0,528 | 0,517 | 1,81 |
| 8 à 12 m | 0,176 | 0,241 | 0,327 | 0,305 | 1,23 |
| 12 à 16 m | 0,162 | 0,185 | 0,227 | 0,254 | 1,23 |
| 16 à 20 m | 0,194 | 0,202 | 0,126 | 0,134 | 1,38 |
| 20 à 25 m | 0,198 | 0,195 | 0,064 | 0,061 | 1,24 |
| 25 à 30 m | 0,182 | 0,209 | 0,028 | 0,039 | 1,33 |

Sur ces 50 matchs, la tranche de 12 à 16 m n'est plus surévaluée (chance de but évaluée environ 0,19, buts 0,207) : l'écart du 05e (0,191 contre 0,146 sur 494 tirs) n'est pas reproduit, il relevait de l'échantillon. L'étage le plus faux est le contre près du but : 0,19 prévu contre 0,35 observé sous 8 m (défenseurs qui arrivent au contact, gardien et défenseurs en mouvement autour du tireur) ; le tir non contré reste juste à toutes les distances (écart au plus 0,03).

**Scènes de référence rejouées.** Grille du 05e, 2 000 tirs par position (`05g-scenes.txt`) : 20 positions sur 20 dans l'intervalle à 95 %.

**Réserve A1 du 05d.** Contre : point de contact et déviation pris à la place du défenseur au contact (`match._blocked`) ; défenseur qui traverse l'axe à 5 m/s : ballon dévié du côté du décalage au contact (test, au moins 36 cas sur 40 ; échoue sans la correction).

**Déterminisme.** 3 matchs (2400 à 2402) joués deux fois : mêmes 130 tirs, empreinte `664a9a991c15`, identiques à la série.

## 23. Rendement selon la minute : ce que la fatigue change aujourd'hui (ticket v2-realisme/19d, 50 matchs et scène A/B, 10/11/2026)

Commande : `scripts/bench_series.py 50 --processus 7` (graines de `measure_v2`, matchs 0 à 49), clé « rendement par tranche de 15 min » ; module `scripts/v2_tranches.py`. Fichiers `.scratch/v2-realisme/mesures/19d-det1.*` et `19d-det2.*`. Mesure seule, aucun réglage.

**Définitions.** Tranches de 15 minutes de **temps de jeu écoulé** (horloge du moteur) : 0-15 à 75-90, puis « 90 et plus » (temps additionnel de la seconde période). Le temps additionnel de la première période tombe dans la tranche 45-60. **Correctif du 11/11/2026 (réserve A1 de l'expert)** : l'horloge du moteur n'est pas le temps joué ; avec 2 à 3 minutes de temps additionnel en première période, la tranche « 75-90 » couvre environ les minutes jouées 72,5 à 87,5 et « 90 et plus » commence vers la 87e minute jouée : la baisse de fin de match est un peu sous-estimée. Découpage au temps joué : fait au ticket 19f, chiffres de la section 23 ter, qui remplacent ceux de cette section et de la 23 bis pour toute comparaison au réel. Course : joueurs de champ, distance par joueur et par minute (m/min, ce qui neutralise la durée inégale des tranches), part de la distance au-dessus de 19,8 et de 25 km/h, sprints (au moins 1 s au-dessus de 25 km/h, comptés dans la tranche où ils commencent) par joueur et par 15 min. Technique : passes reçues par le receveur visé, contrôles ratés (`contrôle raté` du journal 19b) pour 100 passes, tirs cadrés (but, capté, repoussé, claqué) parmi les tirs non contrés. Duels : tacles gagnés sur tacles tentés. Hauteur du bloc sans ballon (même mesure que la section 1). Comparaison de la première et de la dernière tranche réglementaire (0-15 et 75-90) par poste et par tranche de Stamina (0-40, 40-55, 55-70, 70 et plus).

**Par tranche (50 matchs).**

| Tranche | m/min | > 19,8 km/h | > 25 km/h | Sprints / 15 min | Passes réussies | Contrôles ratés / 100 passes | Cadrés | Tacles gagnés | Bloc (m) | Tirs / match | Buts / match |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0-15 | 139,0 | 0,379 | 0,170 | 20,1 | 0,710 | 6,5 | 0,311 | 0,250 | 31,3 | 7,46 | 0,74 |
| 15-30 | 143,5 | 0,388 | 0,175 | 21,1 | 0,708 | 6,5 | 0,361 | 0,283 | 31,8 | 7,42 | 0,74 |
| 30-45 | 138,3 | 0,374 | 0,167 | 19,7 | 0,716 | 6,7 | 0,348 | 0,267 | 32,0 | 7,04 | 0,66 |
| 45-60 | 143,2 | 0,386 | 0,175 | 21,3 | 0,707 | 6,2 | 0,340 | 0,236 | 31,4 | 7,60 | 0,68 |
| 60-75 | 142,5 | 0,379 | 0,166 | 20,1 | 0,708 | 6,8 | 0,331 | 0,273 | 31,7 | 6,84 | 0,62 |
| 75-90 | 138,4 | 0,348 | 0,123 | 14,6 | 0,700 | 6,8 | 0,374 | 0,252 | 31,9 | 6,80 | 0,84 |
| 90 et plus | 131,4 | 0,309 | 0,076 | 8,7 | 0,722 | 7,5 | 0,357 | 0,306 | 31,9 | 5,38 | 0,52 |

**Par Stamina (0-15 contre 75-90).**

| Stamina | m/min 0-15 | m/min 75-90 | Rapport | > 19,8 km/h 0-15 (m/min) | > 19,8 km/h 75-90 (m/min) | Rapport |
|---|---|---|---|---|---|---|
| 0-40 | 111,3 | 112,0 | 1,01 | 36,9 | 27,1 | 0,73 |
| 40-55 | 133,7 | 133,2 | 1,00 | 45,5 | 35,6 | 0,78 |
| 55-70 | 137,1 | 136,2 | 0,99 | 52,3 | 46,3 | 0,89 |
| 70 et plus | 141,0 | 140,7 | 1,00 | 53,5 | 50,5 | 0,94 |

Par poste, la distance totale de la tranche 75-90 vaut 0,98 à 1,01 fois celle de la tranche 0-15 ; la course au-dessus de 19,8 km/h vaut 0,87 (MOC, AG) à 0,95 (MDC). Tous les autres indicateurs par poste, par Stamina et par joueur : section 23 bis.

**Constat : ce que la fatigue change.** Seule la course rapide baisse, et seulement en fin de match : de la tranche 0-15 à la tranche 75-90, la part au-dessus de 25 km/h passe de 0,170 à 0,123 (− 28 %) et les sprints de 20,1 à 14,6 par joueur et par 15 min (− 27 %), la part au-dessus de 19,8 km/h de 0,379 à 0,348 (− 8 %). La baisse suit la note de Stamina (course au-dessus de 19,8 km/h × 0,73 sous 40, × 0,94 à 70 et plus) : c'est le seul effet de `movement.stamina_factor`, qui abaisse la vitesse maximale à partir d'une minute qui dépend de Stamina. Les quatre premières tranches sont plates (aucune baisse avant la 75e).

**Ce qu'elle ne change pas.** La distance totale par minute est plate à toutes les notes (rapport 0,99 à 1,01) : le joueur fatigué ne court pas moins, il court moins vite, la course rapide perdue devient de la course modérée. La technique et les décisions sont plates : passes réussies 0,700 à 0,722, contrôles ratés 6,2 à 7,5 pour 100 passes, cadrage 0,31 à 0,37 et tacles gagnés 0,24 à 0,31 sans tendance (écarts dans le bruit de 50 matchs, environ 300 tirs non contrés par tranche), hauteur du bloc 31,3 à 32,0 m. Les buts n'augmentent pas en fin de match de façon nette (0,84 contre 0,62 à 0,74, dans le bruit). Hypothèse de l'audit confirmée : seules les grandeurs de course baissent.

**Scène A/B** (`tests/test_v2_tranches.py`, graine 19) : le même milieu balle au pied, sans adversaire devant lui, parcourt 18,8 m en 4 s à la 15e minute quel que soit son Stamina ; à la 85e, 15,2 m (Stamina 20), 15,6 m (60), 18,3 m (99). Sa probabilité de passe vers le même coéquipier est identique aux deux minutes (0,720) : `pass_success_probability` ne lit ni la minute ni la condition (`condition.effective_rating` rend la note intrinsèque, 19a).

**Suites.** Fatigue de la technique (20a), de la lucidité (20b), récupération (20c), intensité selon le rôle (12d), réserve d'énergie (12e) : ce tableau sert de point de départ ; validation fatigue et remplacements au 20d. Écarts au réel à confronter aux repères du 01c au 18a, sans réglage ici.

**Déterminisme.** Série de 50 matchs jouée deux fois : 1 918 valeurs identiques, seul le temps de calcul par match diffère. Jeu inchangé : aucun fichier du moteur (`v2engine/`) modifié, le banc ne fait que lire.

### 23 bis. Par poste, par Stamina et par joueur : tous les indicateurs (11/11/2026, reprise après le refus du contrôle qualité)

Le premier passage ne découpait par poste et par Stamina que la course ; passes, contrôles, cadrage, duels, sprints, position sans ballon et buts n'étaient que globaux, rien n'était donné par joueur, et les buts marqués et encaissés étaient confondus. Chaque événement est désormais attribué à son auteur, donc à son poste, à sa tranche de Stamina et à lui-même : passe au passeur, contrôle raté et passe visée au receveur, tir au tireur, tacle au tacleur, but personnel au buteur du journal (19b). Commande : `scripts/bench_series.py 50 --processus 6`, clés « rendement par tranche de 15 min » (postes et Stamina, toutes les tranches) et « rendement par joueur (tranches de 15 min) » (chaque joueur, chaque tranche, puis la synthèse). Fichiers `.scratch/v2-realisme/mesures/19d-v2-det1.*` (50 matchs) et `19d-v2-det2.*` (10 matchs).

**Définitions ajoutées.** Contrôles ratés pour 100 **passes visées** (le receveur est l'auteur, au lieu de 100 passes de tous). Tirs, buts personnels, buts **marqués** et **encaissés** par l'équipe du joueur **pendant qu'il est sur le terrain** : pour 90 minutes jouées par le groupe (temps cumulé de ses joueurs). Pour « tous », un but compte une fois par match, comme avant. **Position sans ballon** : distance moyenne du joueur à son propre but quand son équipe n'a pas le ballon. C'est la mesure individuelle qui remplace la hauteur du bloc, une grandeur d'équipe qui n'a pas de sens par joueur ni par poste et reste donnée par tranche pour l'équipe. Par joueur : les 180 joueurs des 50 matchs ont tous joué au moins 5 minutes dans chacune des deux tranches comparées et entrent dans la synthèse, qui donne les déciles de leurs écarts. Deux joueurs de même nom dans deux clubs seraient confondus : aucun cas dans ces 50 matchs (180 noms pour 180 joueurs).

**Par poste, 0-15 → 75-90 (50 matchs).**

| Poste | Passes réussies | Contrôles ratés / 100 visées | Cadrés | Tacles gagnés | Position sans ballon (m) | Sprints / 15 min | > 25 km/h (m/min) | Buts marqués / 90 | Buts encaissés / 90 |
|---|---|---|---|---|---|---|---|---|---|
| DC | 0,80 → 0,77 | 16,2 → 23,5 | — | 0,24 → 0,30 | 32,0 → 32,1 | 27,1 → 19,9 | 29,8 → 21,6 | 2,35 → 2,64 | 2,04 → 2,35 |
| LB | 0,73 → 0,73 | 7,4 → 6,8 | 0,17 → 0,33 | 0,20 → 0,20 | 36,4 → 37,5 | 13,7 → 10,3 | 16,7 → 12,3 | 2,30 → 2,55 | 2,23 → 2,62 |
| RB | 0,77 → 0,79 | 6,3 → 5,0 | 0,33 → 0 | 0,32 → 0,50 | 36,4 → 37,2 | 16,1 → 12,0 | 19,7 → 14,1 | 2,08 → 2,40 | 2,27 → 2,53 |
| MDC | 0,80 → 0,75 | 14,5 → 10,5 | 0,25 → 0,50 | 0,36 → 0,33 | 41,0 → 41,0 | 22,9 → 18,6 | 27,0 → 22,0 | 3,00 → 2,54 | 2,00 → 2,23 |
| MC | 0,74 → 0,75 | 6,3 → 6,4 | 0,62 → 0,60 | 0,39 → 0,23 | 42,6 → 43,6 | 19,2 → 13,9 | 22,5 → 16,1 | 1,72 → 2,45 | 2,79 → 2,90 |
| MOC | 0,68 → 0,69 | 4,9 → 5,1 | 0,16 → 0,30 | 0,26 → 0,31 | 53,8 → 53,7 | 17,3 → 11,4 | 20,4 → 13,5 | 2,18 → 2,27 | 1,91 → 2,45 |
| AG | 0,64 → 0,60 | 2,9 → 6,0 | 0,47 → 0,29 | 0,16 → 0,32 | 54,4 → 54,8 | 16,3 → 10,5 | 20,3 → 12,9 | 2,22 → 2,49 | 1,96 → 2,36 |
| AD | 0,61 → 0,62 | 6,2 → 6,3 | 0,11 → 0,47 | 0,13 → 0,27 | 53,9 → 53,9 | 16,4 → 11,3 | 20,0 → 13,7 | 2,32 → 2,80 | 2,05 → 2,66 |
| BU | 0,64 → 0,64 | 3,9 → 2,4 | 0,31 → 0,37 | 0,22 → 0,17 | 63,0 → 63,7 | 21,6 → 15,7 | 27,3 → 19,5 | 2,09 → 2,38 | 2,43 → 2,49 |

Effectifs par poste : DC 41 joueurs, MC 28, BU 19, LB 17, RB 17, AG 16, AD 16, MDC 14, MOC 12. Les buts sont des buts d'équipe pour 90 minutes jouées : chaque poste en voit autant, à l'aléa près (environ 0,7 but par match et par tranche).

**Par Stamina, 0-15 → 75-90.** Effectifs : 102 joueurs à 70 et plus, 71 de 55 à 70, 6 de 40 à 55 et **un seul sous 40** (sa ligne est un cas, pas une moyenne).

| Stamina | Passes réussies | Contrôles ratés / 100 visées | Tacles gagnés | Position sans ballon (m) | Sprints, 75-90 / 0-15 | > 25 km/h, 75-90 / 0-15 |
|---|---|---|---|---|---|---|
| 0-40 (1 joueur) | 0,64 → 0,50 | 33 → 59 | 0 → 0,33 | 40,6 → 42,5 | 0,16 | 0,21 |
| 40-55 (6) | 0,63 → 0,63 | 27 → 30 | 0,50 → 0,13 | 45,9 → 46,4 | 0,42 | 0,38 |
| 55-70 (71) | 0,70 → 0,67 | 8,2 → 7,4 | 0,24 → 0,21 | 42,5 → 43,5 | 0,64 | 0,64 |
| 70 et plus (102) | 0,71 → 0,71 | 3,9 → 4,2 | 0,24 → 0,28 | 44,8 → 44,8 | 0,81 | 0,80 |

**Par joueur (180 joueurs, déciles de l'écart entre 0-15 et 75-90).** Sprints : rapport médian 0,73 (1er décile 0,45, 9e décile 0,95) ; course au-dessus de 25 km/h : 0,73 (0,46 ; 0,92) ; au-dessus de 19,8 km/h : 0,92 (0,79 ; 1,04) ; distance totale : 0,995 (0,94 ; 1,06). La baisse des sprints suit Stamina (corrélation 0,67 sur 180 joueurs). Passes réussies : écart médian − 0,007 (− 0,20 ; + 0,13) ; contrôles ratés pour 100 passes visées : 0 (− 11 ; + 13) ; position sans ballon : + 1,6 m (− 5,6 ; + 5,0) ; tirs pour 90 min : 0 (− 2,4 ; + 1,2). Tacles gagnés et cadrage n'ont un écart que pour 95 et 46 joueurs (les autres n'ont ni tacle ni tir non contré dans l'une des deux tranches), centré sur 0.

**Constat (inchangé, maintenant par poste et par joueur).** À chaque poste et pour la médiane des joueurs, seule la course rapide baisse en fin de match : sprints de − 19 % (MDC) à − 36 % (AG), avec une baisse d'autant plus forte que Stamina est bas. La technique, les duels et la position sans ballon n'ont pas de tendance commune : les écarts par poste partent dans les deux sens (cadrage des AD 0,11 → 0,47, des RB 0,33 → 0), sur de petits nombres (une dizaine de tirs non contrés par poste et par tranche), et la médiane des joueurs est à 0. Les contrôles ratés des DC (16 → 24 pour 100 passes visées) sont le plus grand écart de technique, mais la même mesure baisse chez les MDC (15 → 11) et les RB (6,3 → 5,0), signe de bruit plutôt que de fatigue, puisque le moteur ne relie pas la technique à la minute (scène A/B). **Réserve A2 de l'expert (11/11/2026)** : le numérateur compte tout contact raté, interceptions manquées comprises, et le dénominateur les seules passes de son équipe qui visent le joueur ; le niveau des défenseurs (DC 16, contre 3,9 pour les BU) vient de leurs tentatives d'interception, pas d'un contrôle quatre fois moins bon. Seule la comparaison d'une tranche à l'autre dans un même groupe vaut. Dénominateur par tentative de contrôle : ticket 19f. Les buts marqués et encaissés montent un peu en fin de match à tous les postes (environ + 0,3 pour 90 min), dans le bruit de la tranche (0,84 contre 0,62 à 0,74 but par match). Les chiffres « tous joueurs » du tableau précédent sont identiques au premier passage : le jeu n'a pas changé.

**Déterminisme.** Les 10 premiers matchs rejoués à part (`19d-v2-det2.json`) : 21 730 valeurs par match identiques à celles de la série de 50 matchs. Les 77 chiffres « tous joueurs » du premier passage (`19d-det1.json`) sont identiques ; les autres clés ont été renommées (par groupe et par tranche).

### 23 ter. Au temps joué, contrôles par passe visée (ticket v2-realisme/19f, 50 matchs, 11/11/2026)

Réserves de l'expert sur le 19d et le 19e, acceptées par le propriétaire. Commande et graines inchangées (`scripts/bench_series.py 50 --processus 6`) ; fichiers `.scratch/v2-realisme/mesures/19f-det1.*` (50 matchs) et `19f-det2.*` (10 matchs). Lecture seule : aucun fichier `v2engine/` modifié.

**Ce qui change dans la mesure.**
- **Temps joué.** Les tranches suivent `played_minute` (`v2engine/added_time.py`), comme la fatigue : la seconde période commence au début de la tranche 45-60 quelle que soit la durée du temps additionnel de la première, qui a sa propre tranche « 45 et plus ». « 75-90 » couvre les minutes jouées 75 à 90 et « 90 et plus » le seul temps additionnel de la seconde période. La hauteur du bloc suit le même découpage (elle était découpée à part, à l'horloge).
- **Contrôles.** Un contrôle raté n'est compté comme tel que sur une passe ou une remise de son équipe qui vise le joueur (« contrôles ratés pour 100 passes visées », par groupe ; « pour 100 passes », tous joueurs). Tout autre contact raté (interception manquée, ballon libre, passe qui visait un coéquipier) est compté à part : « autres contacts ratés » pour 90 minutes (par groupe) ou par match (tous joueurs).
- **Buts personnels.** Un but contre son camp n'est plus le but personnel du dernier toucheur adverse.

**Par tranche, tous joueurs (50 matchs).**

| Tranche | m/min | > 19,8 km/h | > 25 km/h | Sprints / 15 min | Passes réussies | Contrôles ratés / 100 passes | Autres contacts ratés / match | Cadrés | Tacles gagnés | Bloc (m) | Tirs / match | Buts / match |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0-15 | 139,0 | 0,379 | 0,170 | 20,1 | 0,710 | 3,1 | 4,2 | 0,311 | 0,250 | 31,3 | 7,46 | 0,74 |
| 15-30 | 143,5 | 0,388 | 0,175 | 21,1 | 0,708 | 3,4 | 4,0 | 0,361 | 0,283 | 31,8 | 7,42 | 0,74 |
| 30-45 | 138,3 | 0,374 | 0,167 | 19,7 | 0,716 | 3,2 | 4,4 | 0,348 | 0,267 | 32,0 | 7,04 | 0,66 |
| 45 et plus | 140,5 | 0,382 | 0,172 | 20,5 | 0,713 | 4,2 | 1,0 | 0,302 | 0,254 | 31,9 | 2,16 | 0,12 |
| 45-60 | 143,8 | 0,384 | 0,173 | 21,3 | 0,706 | 2,8 | 4,4 | 0,354 | 0,229 | 31,3 | 7,08 | 0,76 |
| 60-75 | 141,8 | 0,376 | 0,161 | 19,3 | 0,705 | 3,1 | 4,5 | 0,331 | 0,292 | 32,1 | 6,88 | 0,56 |
| 75-90 | 137,1 | 0,336 | 0,107 | 12,8 | 0,702 | 3,5 | 4,5 | 0,387 | 0,262 | 31,6 | 6,98 | 0,92 |
| 90 et plus | 129,2 | 0,304 | 0,071 | 7,8 | 0,732 | 3,7 | 1,9 | 0,336 | 0,284 | 32,1 | 3,52 | 0,30 |

Les tranches « 45 et plus » et « 90 et plus » sont courtes : leurs tirs et buts par match ne se comparent pas aux autres (les grandeurs par minute ou en part, oui).

**Horloge contre temps joué : la baisse de fin de match était sous-estimée.** De 0-15 à 75-90, les sprints passent de 20,1 à 12,8 par joueur et par 15 min (− 36 %, contre − 27 % à l'horloge) et la part au-dessus de 25 km/h de 0,170 à 0,107 (− 37 %, contre − 28 %) ; la part au-dessus de 19,8 km/h baisse de 11 % (contre 8 %). La distance totale par minute baisse à peine (139,0 → 137,1). Les tranches 0-15 à 30-45 sont identiques aux chiffres de l'horloge (seule la seconde période change de découpage).

**Par poste, 0-15 → 75-90.**

| Poste | Sprints, 75-90 / 0-15 | Contrôles ratés / 100 passes visées | Autres contacts ratés / 90 min |
|---|---|---|---|
| DC | 0,63 | 4,2 → 6,7 | 1,4 → 1,7 |
| LB | 0,65 | 4,1 → 3,3 | 0,6 → 0,8 |
| RB | 0,65 | 2,0 → 3,1 | 0,7 → 0,3 |
| MDC | 0,73 | 5,7 → 4,7 | 2,2 → 1,5 |
| MC | 0,64 | 4,0 → 4,0 | 1,0 → 1,5 |
| MOC | 0,57 | 1,7 → 3,6 | 2,4 → 2,0 |
| AG | 0,57 | 2,0 → 3,7 | 0,4 → 1,3 |
| AD | 0,60 | 3,9 → 3,5 | 1,1 → 1,6 |
| BU | 0,64 | 1,9 → 1,3 | 1,7 → 0,9 |

Séparés des contacts sur ballon adverse, les contrôles ratés des défenseurs reviennent au niveau des autres postes (DC 4,2 pour 100 passes visées en 0-15, contre 16,2 avec les interceptions manquées) : la réserve A2 est levée. Les écarts d'une tranche à l'autre restent sans tendance commune (DC et AG montent, MDC, LB et BU baissent), dans le bruit de quelques dizaines de ratés par poste et par tranche.

**Par Stamina, 75-90 / 0-15.** Sprints : 0,09 sous 40 (un joueur), 0,28 de 40 à 55 (6), 0,53 de 55 à 70 (71), 0,73 à 70 et plus (102) ; course au-dessus de 19,8 km/h : 0,67, 0,70, 0,84, 0,91 ; distance totale : 0,98 à 1,01.

**Par joueur (180 joueurs).** Sprints : rapport médian 0,65 (1er décile 0,36, 9e décile 0,86), contre 0,73 à l'horloge ; au-dessus de 19,8 km/h : 0,88 (0,75 ; 1,00) ; distance totale : 0,98 (0,93 ; 1,06). Contrôles ratés pour 100 passes visées et autres contacts ratés : écart médian 0.

**Constat (inchangé dans sa forme, plus net).** Seule la course rapide baisse, à partir de la 75e minute jouée, d'autant plus que Stamina est bas ; technique, duels, position sans ballon et bloc restent plats. Ce sont ces chiffres que le 18a et le 20d comparent au réel.

**Déterminisme.** Les 10 premiers matchs rejoués à part (`19f-det2.json`) : les 2 467 clés par match communes aux deux fichiers ont des valeurs identiques sur ces 10 matchs (les 29 clés de plus de la série de 50 sont des groupes rares absents des 10 premiers matchs).

## 24. Origine des buts : lecture de la chaîne (ticket v2-realisme/19e, 20 matchs, 11/11/2026)

Commande : `uv run python -m scripts.v2_chain 20` (parts par origine) ; `uv run python -m scripts.v2_chain --match 7 --but 0` (chaîne d'un but, exemple dans `.scratch/v2-realisme/mesures/19e-chaine-match7.txt`). Matchs : graines et affiches du banc (`measure_v2`), sans collecteur. Fichiers `.scratch/v2-realisme/mesures/19e-avant.jsonl` et `19e-apres.jsonl`. Lecture seule du journal (19b).

**Définitions.** En remontant la chaîne depuis le but, l'origine est le premier événement qui **donne le ballon** à l'équipe qui marque : remise en jeu de cette équipe, hors-jeu adverse (coup franc indirect, sans événement de remise), perte adverse (tacle, interception, conduite perdue au contact, contrôle raté, touche trop longue), arrêt ou contre de cette équipe sur un tir adverse. Les arrêts et contres adverses (rebond) et la faute adverse laissée en avantage ne rendent pas le ballon : l'attaque continue. Familles : **coup de pied arrêté** (corner, coup franc, coup franc de hors-jeu, penalty), **touche** (à part, pour l'ajouter selon la définition du repère), **jeu placé** (engagement, sortie de but, ou coup de pied arrêté et touche à plus de **15 s** du but, `SET_PIECE_WINDOW_S`), **erreur adverse** (contrôle raté, touche trop longue), **récupération** (interception, conduite perdue, tacle, arrêt, contre), **inclassable** (expliqué). Constantes recommandées et retenues par délégation du propriétaire (11/11/2026).

**Par origine (20 matchs, 108 buts).**

| Famille | Buts | Part | Détail |
|---|---|---|---|
| Récupération | 87 | 80,6 % | interception 52, conduite perdue 28, tacle 6, contre 1 |
| Erreur adverse | 16 | 14,8 % | contrôle raté 10, touche trop longue 6 |
| Jeu placé | 3 | 2,8 % | engagement 2, après touche 1 |
| Touche | 1 | 0,9 % | |
| Coup de pied arrêté | 1 | 0,9 % | corner 1 |
| Inclassable | 0 | 0 % | |

Délai médian entre l'événement d'origine et le but : 3,3 s.

**Repère réel.** Opta Analyst : 23,5 % des buts de Premier League sur toute son histoire viennent de coups de pied arrêtés, **hors penalties** ; la part récente est plus haute (environ 27 % en 2025-2026, selon les définitions). Part des penalties, des touches, des récupérations et du jeu placé : non trouvé (aucune source primaire lue dans ce ticket).

**Constat.** Le moteur produit presque tous ses buts en transition : 95 % viennent d'un ballon gagné à l'adversaire (récupération ou erreur), à 3 s du but en médiane. Les coups de pied arrêtés ne donnent presque rien (1 but sur 108, contre environ 1 sur 4 dans le réel), le jeu placé très peu (3 sur 108). Écart majeur, à attribuer au 18a : corners et coups francs peu dangereux (jeu aérien, 15f et `v2-attributs-restants/01`), attaque placée qui ne finit pas, et pertes de balle très nombreuses (« interception » compte aussi une passe ratée reprise par l'adversaire). Aucun réglage ici.

**Journal corrigé (réserve A1 de l'expert sur le 19b).** La faute laissée en avantage est écrite quand l'avantage est accordé (`match._foul`), plus au règlement ; si l'arbitre revient à la faute, la décision est écrite à sa minute (« coup franc, après avantage »). Sur 20 matchs : minutes du journal croissantes dans 20 matchs (11 avant la correction), aucune faute causée par un but, empreintes du jeu (ticks, buts, tirs, fautes, remises) identiques dans 20 matchs sur 20 : le jeu n'a pas changé. Origines des buts identiques sur les deux exécutions.

**Reprise au 19f (11/11/2026).** La remontée s'arrête aussi sur une perte ou un hors-jeu de l'équipe qui marque (le ballon est alors à l'adversaire ; but inclassable si sa reprise n'est pas écrite) ; `--but` hors limites donne une erreur claire. Sur les mêmes 20 matchs (`.scratch/v2-realisme/mesures/19f-chaine.json`) : 108 buts, parts identiques, aucun inclassable. Invariant du journal (minutes croissantes, aucune faute causée par un but) gardé par un test sur un match court à graine fixée.

## 25. Point d'étape après les fondations P0 (ticket v2-realisme/18a, 50 matchs, 11/11/2026)

Série exploratoire, **aucun réglage**. Moteur à `681d9e0` (dernier changement du jeu : 19e, journal seulement ; jeu identique depuis le 19b). Commande : `scripts/bench_series.py 50 --processus 6` (graine d'audit 20260923, matchs 0 à 49), fichiers `.scratch/v2-realisme/mesures/19f-det1.*` ; déterminisme : les 10 premiers matchs rejoués (`19f-det2.*`) donnent les mêmes valeurs (2 467 clés par match). Origine des buts : `scripts/v2_chain.py 20` (`19f-chaine.json`). Mesure précédente comparable : section 6 (`a9a74f9`, 20 matchs).

**Lecture des attributions.** *Mécanisme* : le moteur ne contient pas encore ce qui produit le comportement réel (une règle manque ou agit à tort) ; une constante ne suffirait pas sans fausser autre chose. *Calibration* : le mécanisme existe et va dans le bon sens, l'écart tient à des constantes (ticket de calibration provisoire 18d ou 18e). Une conséquence d'un autre écart est rattachée à sa cause.

### 25.1 Repères de calibration (section 6)

| # | Repère (réel) | Banc, 50 matchs | Section 6 (20 matchs) | Écart | Attribution |
|---|---|---|---|---|---|
| R1 | Tirs tracés par équipe : 8 à 15 (≈ 13,1) | 24,3 | 37,7 | × 1,85 | **Mixte, volume des transitions** (réserve A2 de l'expert sur le 18a). Sur 48,5 tirs par match, 33,2 partent dans les 15 s d'une récupération dans le camp adverse et 2,7 d'une récupération dans son camp ; 24 % des tirs viennent directement d'une récupération et 56 % d'un dribble. Le porteur choisit la conduite 73 % du temps (passe 26 %), perd le ballon haut, l'adversaire le perd aussi vite : le match est une suite de transitions courtes (2,55 passes par possession, cible 3 à 5). Ce n'est pas d'abord le seuil de tir (xG moyen par tir 0,094, proche du réel) : c'est le nombre de ballons gagnés près du but. Côté calibration : poids de la conduite contre la passe dans le choix du porteur et rythme de décision (18d), puis seuil de tir (18e) ; côté mécanisme : passes en profondeur et longues absentes (`v2-collectif/32a`, 32b). |
| R2 | Conversion : 10 à 12 % | 9,9 % | 5,4 % | − 0,1 point | **Calibration**, presque dans la fourchette depuis les tickets 03 et 05 (gardien, trajectoire, arrêt). xG neutre moyen 0,094 par tir, xG après frappe 0,118 par tir non contré : le tir et le gardien sont cohérents entre eux (06c). Ticket : 18e, sans urgence. |
| R3 | Buts dans la surface : 88 à 89 % | 61 % | 48 % | − 27 points | **Calibration de la valeur du tir dans la décision** (05e) **et de l'exécution de loin** (35b) : 390 des 656 tirs cadrés jugés partent de plus de 18 m (253 de 18 à 25 m, 137 au-delà), 173 de 11 à 18 m et 93 de moins de 11 m. Le mécanisme (chance évaluée alignée sur la résolution, 05e) existe ; la part des tirs de loin reste trop haute. Ticket : 18e. |
| R4 | Distance par joueur de champ : 10 à 12 km, MC en tête | 14,0 km (LB 12,4 à BU 16,6) | 17,4 km | + 2 à + 4,5 km ; ordre des postes faux | **Mécanisme** : hors presseur et repli, chaque intention vise l'intensité 1,0 (vitesse maximale) ; aucun rôle ne trotte. L'avant-centre court le plus (16,6 km, contre 10,3 au réel) parce qu'il enchaîne les appels. Tickets : 12d (intensité selon le rôle), puis 18d. |
| R5 | Appels par joueur et par 90 min : 5 à 20 (15,1) | 41,4 (DC 18 à BU 89) | 22 à 102 | × 2,7 | **Mécanisme** (même cause que R4 : appels au sprint, sans coût) et **définition** (le banc juge l'option par la réception, la source par la chance d'être choisi ; indicatif). L'ordre des postes est le bon (DC bas, BU et MOC hauts). Tickets : 12d, 12e, puis 18d. |
| R6 | Distance au-dessus de 19,8 km/h : 6 à 10 % | 36,9 % (au-dessus de 25 km/h : 15,4 %) | 17,2 % du temps | × 4 | **Mécanisme** (même cause que R4) : la course rapide est le régime par défaut. 4,2 à 6,2 km par joueur au-dessus de 19,8 km/h (réel 0,6 à 1,1 km) ; 123 sprints par joueur et par match. Tickets : 12d, 12e, 18d. |
| R7 | Passes par match : 890 à 940 ; par minute de jeu effectif : 15 à 17 | 844 ; 11,9 | 990 ; 14,9 | − 6 % ; − 25 % | **Mixte** : calibration du choix du porteur (conduite 73 %, 18d) et temps de jeu effectif trop haut (70,8 %, réel 53 à 56 % avec fautes et remplacements, que la V2 n'a pas encore : peu de fautes, aucun remplacement). La réussite est juste (72,7 % de passes réussies, cible 70 à 90 %), les passes longues absentes (1,5 %, cible 10 à 19 %). Tickets : 18d (choix du porteur, rythme de décision) ; mécanisme des passes en profondeur et longues : `v2-collectif/32a` (passes en retrait et en profondeur) et 32b (passe lobée), 14a pour la portée physique du ballon (réserve A1 de l'expert sur le 18a). |

**Lecture d'ensemble.** Les repères de **tir et de gardien** (R2, et en partie R3) sont désormais dans l'ordre de grandeur : les fondations P0 (03, 05, 06) ont fait leur effet (conversion 5,4 → 9,9 %, buts dans la surface 48 → 61 %). Les repères de **course** (R4, R5, R6) sont loin pour une seule raison de mécanisme, l'intensité par défaut, qui relève du 12d avant toute calibration. Le **volume de tirs** (R1) et les **passes** (R7) ont une cause commune : le porteur conduit trop et perd le ballon haut, ce qui fabrique des transitions.

### 25.2 Autres indicateurs (section 1)

| Indicateur | Cible | Banc | Attribution |
|---|---|---|---|
| Buts par match | 2 à 3,5 | 4,8 | Conséquence de R1 (volume de tirs) avec une conversion juste. |
| Tacles par match | 30 à 40 | 43,9 | Conséquence de R1 et R7 (conduites nombreuses, duels nombreux). |
| Fautes par match | 21 à 26,4 | 14,1 | **Calibration** (probabilité de faute par duel du `v2-collectif/30`, livré ; réglage au 18d ou au 18e) ; à revoir après 18d, qui changera le nombre de duels. |
| Penaltys par match | environ 0,34 | 0,02 | **Mécanisme** : presque aucune faute dans la surface (les duels y sont rares, les tirs partent de loin, R3). À relire après 18e. |
| Hors-jeu par match | 3,2 à 3,5 | 0,72 | **Mécanisme** : la passe en profondeur est presque absente (0,4 % des passes) alors que 21,7 appels dans le dos sont faits par match ; le hors-jeu se joue sur la passe, pas sur l'appel. Tickets : `v2-collectif/32a` et 32b (décision de la passe en profondeur et lobée), 18d. |
| Touches ; corners par match | ≈ 42 ; ≈ 10 | 23,7 ; 6,7 | Conséquence de R7 (peu de jeu long, peu de ballons qui sortent). |
| Possession d'équipe ; temps par possession de joueur | 11 à 16 s ; 2 à 3 s | 17,6 s ; 2,9 s | Possession d'équipe au-dessus de la fourchette, temps par joueur dans l'ordre de grandeur ; la possession d'équipe longue vient des conduites (R7). |
| Passes chez l'adversaire | ≤ 25 % | 24,7 % | À la limite. |
| Passes visées vers les défenseurs centraux | non sourcé (ordre de grandeur couramment cité : 40 à 60 passes reçues par match) | environ 2 par DC et par 15 min (216 en 0-15 sur 50 matchs, environ 113 créneaux DC ; constat de l'expert sur le 19f), soit environ 12 par match | **Mécanisme** : la relance passe peu par les DC, cohérent avec la conduite à 73 % (R7) et la possession courte. À relire au 18d avec le choix du porteur ; si l'écart reste, ticket de relance à créer à ce moment. |
| Hauteur du bloc sans ballon | suivi (section 2) | 31,7 m (porteur pressé 37,2 m, libre 43,0 m) | Suivi, sans repère chiffré. |

### 25.3 Condition physique (19d, 19f)

Ce que la fatigue change aujourd'hui (section 23 ter, temps joué) : la seule course rapide, à partir de la 75e minute jouée (sprints − 36 %, distance au-dessus de 25 km/h − 37 % de 0-15 à 75-90 ; rapport médian des sprints par joueur 0,65), d'autant plus que Stamina est bas (sprints × 0,28 de 40 à 55, × 0,73 à 70 et plus). Ce qu'elle ne change pas : la distance totale (rapport 0,98), la technique (passes, contrôles, cadrage), les duels, la position sans ballon et le bloc ; elle ne dépend ni des efforts fournis ni du rôle. Repère de la section 1 (« baisse de fin de match » de la course au-dessus de 19,8 km/h : 10 à 30 %) : − 11 %, dans la fourchette mais pour une mauvaise raison (la baisse suit l'horloge, `movement.stamina_factor`, pas l'énergie dépensée). **Mécanisme** : tickets 12e (réserve d'énergie, qui remplace la baisse par la minute), puis 20a à 20c (technique, lucidité, récupération) ; validation au 20d. Ordre de grandeur à revoir après 12d : avec 37 % de la distance au-dessus de 19,8 km/h, toute réserve d'énergie se viderait trop vite.

### 25.4 Garde probabiliste (19c)

Le test transversal (`tests/test_v2engine_garde_probabiliste.py`) garde 9 résolutions : ni infaillible (plancher 1 %, deux exceptions assumées) ni incapable, hiérarchie des notes respectée. Hors garde, avec leur ticket : arrêt sans note du gardien (03b, la portée physique décide seule), contre sans note du défenseur (17b, Bravery), dosage de la passe et passe ratée (23a, erreur d'exécution continue). Constat à suivre : le contrôle d'un 99 ne sent plus la difficulté (18d). Aucun de ces trous ne cause un écart de la section 25.1 ; ils comptent pour le réalisme d'une action, pas pour les volumes.

### 25.5 Causalité : origine des buts (19e, 19f)

108 buts sur 20 matchs : récupération 81 % (interception 48 %, conduite perdue 26 %, tacle 6 %), erreur adverse 15 %, jeu placé 3 %, coup de pied arrêté 1 %, touche 1 %, aucun inclassable ; 3,3 s en médiane entre l'origine et le but. Repère réel (Opta Analyst, source et définition en section 24) : environ 23,5 % des buts sur coup de pied arrêté hors penalties (Opta, Premier League). **Mécanisme** : le moteur ne travaille pas les coups de pied arrêtés (corners joués long à 91 %, mais aucun duel aérien ni placement offensif sur corner ; aucun coup franc du dernier tiers frappé au but ; 0,02 penalty par match). C'est cohérent avec R1 : tout le danger vient des transitions. Tickets existants : 15b à 15f (jeu aérien), 16a à 16i (coups de pied arrêtés), 16g (validation) ; ils sont P2 et ne changent pas l'ordre ci-dessous, mais la part des buts sur coup de pied arrêté doit entrer dans les critères du 16g (repère : environ 23,5 %).

### 25.6 Tickets à avancer ou à créer, et ordre confirmé

- **Ordre confirmé : 12d → 12e → 18d → 18e.** La plus grande famille d'écarts (R4, R5, R6) a une cause de mécanisme unique, l'intensité par défaut : le 12d la traite ; le 12e ne se règle qu'avec des intensités réalistes ; le 18d (course, rythme, passes) ne se calibre qu'après les deux ; le 18e (tirs, gardien) après le 18d, qui changera le nombre de transitions donc de tirs.
- **À inclure au 18d** : le choix du porteur (part des conduites, 73 %) et le rythme de décision, cause commune de R1 et R7 ; relire tacles, fautes et possession après réglage.
- **À inclure au 18e** : part des tirs de loin (R3) ; penaltys (0,02 par match) relus après 18d.
- **À rapprocher** : `v2-collectif/32a` et 32b (passes en profondeur et lobées : passes longues 1,5 %, passes en profondeur 0,4 %, hors-jeu 0,72 par match), après 18d ; 14a pour la portée physique.
- **À compléter** : critère du 16g (part des buts sur coup de pied arrêté, repère environ 23,5 %).
- **Aucun ticket nouveau aujourd'hui** : chaque écart a un ticket qui le traite ; seule la relance par les DC pourrait en demander un, après le 18d.

## 26. Intensité de course selon le rôle (ticket v2-realisme/12d, 50 matchs, 11/11/2026)

Commande : `scripts/bench_series.py 50 --processus 6`, fichiers `.scratch/v2-realisme/mesures/12d-det1.*` (après) contre `19f-det1.*` (avant, mêmes graines). Constantes recommandées et retenues par délégation du propriétaire (ticket 12d) : rejoindre sa place en possession au trot (0,40 de la vitesse max, Work Rate 0,32 → 0,48), sans ballon en course (0,55, Work Rate 0,45 → 0,65) ; appel vers un espace libre en course rapide (0,75, Off the Ball 0,65 → 0,85) ; appel dans la profondeur ou de contre-attaque au sprint ; pressing, repli, réception, interception, ballon libre et marquage inchangés. Code : `defense.replacement_intensity`, `off_ball.run_intensity`, appelés par `cerveau.decide`.

| Indicateur | Avant | Après | Repère |
|---|---|---|---|
| Distance par joueur de champ (km) | 14,0 | 12,5 | 10 à 12 (R4) |
| Distance au-dessus de 19,8 km/h (part) | 36,9 % | 15,6 % | 6 à 10 % (R6) |
| Distance au-dessus de 25 km/h (part) | 15,4 % | 5,4 % | suivi |
| Sprints par joueur et par match | 122,9 | 38,6 | suivi |
| Appels par joueur et par 90 min | 41,4 | 24,0 | 5 à 20, 15,1 en moyenne (R5, indicatif) |
| Passes par match ; par minute de jeu effectif | 844 ; 11,9 | 894 ; 12,4 | 890 à 940 ; 15 à 17 (R7) |
| Tirs tracés par équipe | 24,3 | 23,3 | 8 à 15 (R1) |
| Buts par match | 4,8 | 3,6 | 2 à 3,5 |
| Conversion ; buts dans la surface | 9,9 % ; 61 % | 7,8 % ; 64 % | 10 à 12 % ; 88 à 89 % |
| xG neutre moyen par tir | 0,094 | 0,083 | environ 0,10 |
| Tacles ; fautes par match | 43,9 ; 14,1 | 46,5 ; 14,9 | 30 à 40 ; 21 à 26 |
| Hauteur du bloc sans ballon (m) ; défense-milieu ; milieu-attaque | 31,7 ; 15,4 ; 16,1 | 31,5 ; 15,5 ; 16,0 | suivi |

**Par poste (km ; m au-dessus de 19,8 km/h ; appels par 90 min après).** DC 13,5 → 11,3 ; 5 529 → 890 ; 3,2. LB 12,4 → 10,9 ; 4 164 → 1 127 ; 7,7. RB 12,4 → 10,9 ; 4 358 → 1 115 ; 7,0. MDC 14,4 → 12,5 ; 5 572 → 1 753 ; 8,3. MC 13,9 → 12,4 ; 5 134 → 1 947 ; 20,3. MOC 15,2 → 14,0 ; 5 243 → 2 949 ; 53,5. AG 14,4 → 13,4 ; 4 971 → 2 719 ; 36,6. AD 14,5 → 13,5 ; 4 953 → 2 849 ; 36,6. BU 16,6 → 15,5 ; 6 187 → 3 907 ; 75,8. Repère réel au-dessus de 19,8 km/h : 586 à 1 113 m par poste (section 6, R6).

**Constat.** Le régime par défaut n'est plus le sprint : la course rapide est divisée par 2,4, les sprints par 3,2, les défenseurs reviennent dans l'ordre de grandeur réel (DC 890 m au-dessus de 19,8 km/h, latéraux 1 100 m). Le bloc garde sa compacité (distances entre lignes inchangées), les passes se rapprochent du repère (894 par match) et les buts reviennent dans la fourchette haute (3,6). Restent hors repère : la course rapide des joueurs offensifs (MOC, ailiers, avant-centre : 2,7 à 3,9 km au-dessus de 19,8 km/h), portée par les appels (BU 76, MOC 54 par 90 min) et par les rôles laissés à pleine intensité (réception, ballon libre, interception, marquage, pressing) ; l'ordre des postes en distance totale reste inversé (BU en tête, MC au réel). C'est la matière de la calibration provisoire 18d (volume d'appels, intensités dans leurs fourchettes), pas un mécanisme manquant. La conversion baisse (7,8 %, xG moyen 0,083) : moins de transitions au sprint, occasions un peu moins franches ; à relire au 18e.

**Fin de match (temps joué, tous joueurs).** Distance au-dessus de 19,8 km/h : 0,163 (0-15) → 0,131 (75-90), − 20 % (repère 10 à 30 %) ; sprints 6,3 → 3,6 par 15 min ; rapport médian par joueur de la course au-dessus de 19,8 km/h 0,76 (1er décile 0,55, 9e décile 1,01) ; par Stamina 0,49 (40 à 55), 0,68 (55 à 70), 0,83 (70 et plus). La baisse vient toujours de `movement.stamina_factor` (la minute), pas de l'effort : ticket 12e.

**Scène A/B du 19d (section 23), adaptée.** Le milieu balle au pied passe vers 2,5 s ; après sa passe il court à l'intensité de son nouveau rôle, que la scène ne compare pas. La mesure porte désormais sur 2 s de conduite : 7,6 m à la 15e, 5,3 m à la 85e pour Stamina 20, 7,4 m pour Stamina 99, probabilité de passe identique (0,72).

**Déterminisme.** Les 10 premiers matchs rejoués (`12d-det2.json`) : 2 444 clés par match communes, valeurs identiques. Rayon des attributs : Work Rate lu dans `defense.py`, Off the Ball dans `off_ball.py`, comme avant (`tests/test_v2engine_rayon_attributs.py` inchangé et vert) ; `docs/CARTE_ATTRIBUTS_V2.md` mis à jour.

## 27. Réserve d'énergie (ticket v2-realisme/12e, 50 matchs, 11/11/2026)

Commande : `scripts/bench_series.py 50 --processus 6`, fichiers `.scratch/v2-realisme/mesures/12e-det1.*` (après) contre `12d-det1.*` (avant, mêmes graines) ; premier réglage écarté : `12e-r1-det1.*`. Modèle et constantes : ticket 12e (`movement.spend_energy`, `energy_factor`, `PlayerCondition.energy`) ; la réserve se vide par la course au-dessus de 14,4 km/h et se recharge en dessous, Stamina règle sa taille et sa recharge, la vitesse max baisse sous 80 % de réserve (jusqu'à 0,6 réserve vide). La minute ne fatigue plus. Réserve tracée par joueur (`PlayerSnapshot.energy`).

**Course par tranche de temps joué, tous joueurs de champ (distance au-dessus de 19,8 km/h, part ; sprints par joueur et par 15 min ; m/min).**

| Tranche | 12d (fatigue par la minute) | 12e (réserve) |
|---|---|---|
| 0-15 | 0,163 ; 6,3 ; 126 | 0,164 ; 6,3 ; 127 |
| 15-30 | 0,169 ; 7,0 ; 129 | 0,160 ; 6,2 ; 126 |
| 30-45 | 0,163 ; 6,5 ; 127 | 0,152 ; 5,6 ; 126 |
| 45-60 | 0,165 ; 6,6 ; 128 | 0,140 ; 4,9 ; 129 |
| 60-75 | 0,162 ; 6,3 ; 129 | 0,129 ; 4,3 ; 125 |
| 75-90 | 0,131 ; 3,6 ; 120 | 0,126 ; 4,1 ; 127 |
| 90 et plus | 0,114 ; 2,3 ; 114 | 0,124 ; 4,0 ; 127 |

**Baisse de fin de match** (course au-dessus de 19,8 km/h, 75-90 contre 0-15) : − 23 % pour tous (repère 10 à 30 % ; − 20 % au 12d, mais concentrée après la 75e minute) ; par Stamina, rapport 0,62 (40 à 55), 0,71 (55 à 70), 0,82 (70 et plus) ; par joueur, rapport médian 0,91 (1er décile 0,46, 9e décile 1,29) ; sprints : rapport médian 0,84. La distance totale reste plate (126 à 129 m/min).

**Constat.** La fatigue suit maintenant l'effort : la course rapide baisse peu à peu dès le deuxième quart d'heure, au lieu d'une chute à partir de la 75e minute ; un joueur qui court beaucoup s'épuise plus tôt (1er décile 0,46) qu'un joueur économe (9e décile au-dessus de 1). Stamina garde son rôle (0,62 à 0,82). Le premier réglage, avec une recharge deux fois plus lente (`12e-r1-det1`), donnait − 38 % pour tous et − 36 % aux Stamina de 70 et plus : au-delà du repère, il a été écarté (ticket 12e, table des constantes).

**Autres indicateurs (12d → 12e).** Distance au-dessus de 19,8 km/h 15,6 % → 14,4 % (repère 6 à 10 %) ; km par joueur 12,5 → 12,6 ; sprints 38,6 → 34,2 par match ; appels 24,0 → 22,9 par 90 min ; tirs tracés 23,3 → 21,4 par équipe ; buts 3,6 → 3,5 ; conversion 7,8 → 8,2 % ; buts dans la surface 64 → 60 % ; passes 894 → 911 ; bloc inchangé (31,7 m, lignes à 15,4 et 15,9 m). Aucun écart au repère ne s'aggrave nettement ; volumes et tirs restent au 18d et au 18e.

**Déterminisme.** Les 10 premiers matchs rejoués (`12e-det2.json`) : 2 450 clés par match communes, valeurs identiques. Suite complète : 2 751 passés, 14 désélectionnés.

**Scène A/B du 19d, revue.** La minute ne fatigue plus : la scène compare le même joueur réserve pleine et réserve à 0,2 (5,3 m de conduite en 2 s contre 7,6 m), et un joueur réserve pleine à la 85e conduit autant qu'à la 15e ; probabilité de passe identique.

## 28. Calibration provisoire des volumes de course (ticket v2-realisme/18d, 500 matchs, 11/11/2026)

Commande : `scripts/bench_series.py 500 --processus 7`, fichiers `.scratch/v2-realisme/mesures/18d-500.*` ; série de réglage sur 50 matchs `18d-a.*` contre `12e-det1.*` (avant, mêmes graines) ; essais écartés : `18d-b.*` (marge de rattrapage 0,20). Constante **provisoire** retenue par délégation du propriétaire : le défenseur qui marque ou couvre suit l'allure de l'adversaire suivi plus `FOLLOW_CATCH_UP` = 0,10 de sa vitesse max, jamais sous sa course sans ballon (`defense.follow_intensity`, appelé par `cerveau.decide`). Avant : marquage et couverture au sprint quelle que soit l'allure de l'adversaire.

**Diagnostic avant réglage (12e, 6 matchs, distance au-dessus de 19,8 km/h par intention).** Marquage : 32 à 38 % de la course rapide des défenseurs et des milieux ; ballon libre : 27 à 52 % (sprint réaliste, gardé) ; appels : 33 à 44 % de celle des attaquants.

| Indicateur | 12e (50) | 18d (50) | 18d (500) | Repère |
|---|---|---|---|---|
| Distance au-dessus de 19,8 km/h (part) | 14,4 % | 9,8 % | 9,9 % [9,8 ; 9,9] | 6 à 10 % (R6) |
| Distance au-dessus de 25 km/h (part) | 4,8 % | 2,7 % | 2,7 % | suivi |
| Distance par joueur de champ (km) | 12,6 | 12,1 | 12,1 | 10 à 12 (R4) |
| Sprints par joueur et par match | 34,2 | 18,7 | 18,6 | suivi |
| Appels par joueur et par 90 min | 22,9 | 23,6 | 23,9 | 15,1 en moyenne (R5, indicatif) |
| Passes par match ; par minute de jeu effectif | 911 ; 12,5 | 912 ; 12,5 | 916 ; 12,6 | 890 à 940 ; 15 à 17 (R7) |
| Passes par possession | 2,58 | 2,70 | 2,70 | 3 à 5 |
| Tirs tracés par équipe | 21,4 | 21,6 | 21,9 | 8 à 15 (R1) |
| Buts par match ; conversion | 3,5 ; 8,2 % | 3,8 ; 8,8 % | 3,5 ; 8,1 % | 2 à 3,5 ; 10 à 12 % |
| Tacles ; fautes par match | 47,2 ; 14,8 | 46,5 ; 14,9 | 47,1 ; 14,6 | 30 à 40 ; 21 à 26 |
| Possession d'équipe (s) | 16,4 | 17,2 | 17,1 | suivi |
| Hauteur du bloc sans ballon (m) | 31,7 | 31,8 | 31,9 | suivi |

**Par poste, 500 matchs (km ; m au-dessus de 19,8 km/h, avant → après ; appels par 90 min).** DC 11,1 ; 956 → 433 ; 3,4. LB 10,6 ; 1 169 → 607 ; 8,2. RB 10,6 ; 1 185 → 602 ; 6,9. MDC 12,1 ; 1 849 → 881 ; 9,7. MC 12,0 ; 2 007 → 1 009 ; 21,2. MOC 13,4 ; 2 677 → 1 971 ; 55,0. AG 12,9 ; 2 471 → 1 987 ; 37,8. AD 13,0 ; 2 535 → 2 090 ; 37,4. BU 14,7 ; 2 687 → 2 478 ; 68,9. Repère réel au-dessus de 19,8 km/h (section 6, R6) : DC 586 à 716 m, MC 857 à 1 001 m, attaquants 811 à 1 113 m.

**Constat.** La course rapide globale entre dans le repère (9,9 %) ; les milieux y sont (MC 1 009 m, MDC 881 m) ; le bloc, les passes, les tirs, les tacles et les fautes ne bougent pas au-delà du bruit. Fin de match (500 matchs) : course au-dessus de 19,8 km/h 0,112 (0-15) → 0,087 (75-90), − 22 % (repère 10 à 30 %).

**Écarts restants, attribués.**
- Attaquants environ deux fois au-dessus du réel (MOC, ailiers, BU : 2,0 à 2,5 km au-dessus de 19,8 km/h ; appels BU 69, MOC 55 par 90 min) et ordre des postes en distance totale inversé (BU en tête) : **mécanisme**, pas de récupération entre deux efforts, un appel suit l'autre sans pause (ticket 12f, explosivité). **Non résolu par le 12f (14/11/2026)** : sa réserve rapide ne se vide qu'au-dessus de 25 km/h et passe sous son genou sur 2,1 % des ticks de sprint seulement ; aucun écart significatif en match (sprints − 0,37 par joueur, IC − 0,97 ; + 0,24 ; réserve A3 de l'expert). La répétition des efforts n'est pas réglée en match : à reprendre (vidange par la puissance métabolique, accélérations comprises ; 12g, 20d, calibration finale). Essai écarté : `off_ball.RUN_INTERVAL_S` 1,0 → 2,5 s, sans effet mesurable (l'appel poursuit un espace qui bouge, le délai ne coupe pas la course).
- Défenseurs sous le réel (DC 433 m contre 586 à 716 m) : **mécanisme**, presque aucune passe en profondeur (0,4 % des passes), donc peu de replis au sprint (`v2-collectif/32a`, 32b). Essai écarté : marge de rattrapage 0,20, sans effet sur les défenseurs (DC 434 → 464 m sur 50 matchs) et course rapide globale 10,1 %.
- Passes par minute de jeu effectif sous 15 à 17 : temps de jeu effectif trop haut (73 %), sans remplacements ni assez de fautes ; **calibration finale** et tickets de règles.
- Passes par possession (2,7 contre 3 à 5) et volume de tirs (R1) : choix du porteur (conduite 72 % des décisions), découpé au **18f**, puis tir et gardien au 18e.
- Intensité des appels vers un espace libre gardée à 0,75 de la vitesse max (course réelle d'appel entre 19,8 et 25 km/h, test du 12d).

**Attributs.** Work Rate garde son sens dans le marquage : il fixe le plancher de `follow_intensity` (Work Rate 5 / 50 / 99, adversaire arrêté : 0,45 / 0,55 / 0,65 ; adversaire à 0,8 de la vitesse max : 0,90 pour tous). Off the Ball et Stamina ne sont pas touchés.

**Déterminisme.** Les 10 premiers matchs rejoués (`18d-det2.json`) contre les 10 premiers de la série de 500 : 2 432 clés communes, valeurs identiques.

## 29. Choix du porteur : diagnostic et couloir de passe (ticket v2-realisme/18f, 50 matchs, 11/11/2026)

Commande : `scripts/bench_series.py 50 --processus 7`, fichiers `.scratch/v2-realisme/mesures/18f-det1.*` (après) contre les 50 premiers matchs de `18d-500.*` (avant, mêmes graines) ; essais : `18f-cone12.*` (12 matchs) et `18f-cone50.*` (50 matchs), cône seul, sans la portée de jambe. Aucune constante existante modifiée : la cause est un mécanisme (pression comptée deux fois dans la difficulté de passe), corrigé par une règle géométrique (cône de pente 1, soit 45°, près du passeur) et une constante de modèle nouvelle, `possession._LANE_REACH_M` = 1,0 m (portée de jambe, même valeur que `shooting.BLOCK_WIDTH_M`), retenues par délégation du propriétaire.

**Diagnostic (état 18d, 12 matchs, 37 440 décisions ; script de diagnostic du ticket 18f).**
- La conduite est le meilleur choix **réel** dans 80 % des décisions (passe 19 %, tir 1 %) ; 5,7 % seulement des conduites choisies laissaient une passe meilleure : la perception (Decisions, Composure, Anticipation) n'est pas la cause.
- La conduite est évaluée juste : garde évaluée sur 1,5 s contre ballon gardé 1,5 s après, par tranche de gêne du porteur : 0,98 / 0,98 (gêne 0), 0,91 / 0,93 (0,4), 0,88 / 0,89 (0,6), 0,86 / 0,84 (0,8). 84 % des conduites se jouent avec un adversaire à moins de 2,5 m.
- La meilleure passe offerte à un porteur pressé ne réussit qu'à 0,60 (Passing moyen 57) : difficulté 10 + distance 13,2 + pression 8,3 + **couloir 12,0** + receveur marqué 0,2. Le presseur au contact (1 à 2 m) comptait deux fois : dans la pression du passeur et comme adversaire dans le couloir de **toute** passe jouée de son côté (à moins de 2 m de toute trajectoire qui part vers lui), même à côté de lui.
- Correction (`possession._lane_opponents`) : près du passeur, un adversaire n'est dans le couloir que s'il est à moins de son avancée le long de la trajectoire (cône de 45°) ou à portée de jambe tendue (1 m, même portée que le contre d'un tir, `shooting.BLOCK_WIDTH_M`) ; au-delà de 2 m d'avancée, couloir de 2 m inchangé. Le cône seul (essai `18f-cone50`) laissait passer à côté d'un presseur à 1,2 m une passe qui frôle sa jambe (0,93 m) : le pressing coordonné ne fermait plus que 0,3 solution au lieu de 1,8 (`test_v2engine_pressing.py`) ; avec la portée de jambe, 1,7.
- Second écart, hors de ce ticket : la chance de passe évaluée (0,82 en moyenne pour les passes choisies) dépasse la passe reçue par le receveur visé (0,72) ; la coupe en vol et le contrôle du receveur ne sont pas dans l'évaluation, et l'adversaire du couloir pèse deux fois à la résolution (difficulté puis coupe en vol) : **mécanisme**, ticket `v2-realisme/18g`.

| Indicateur (moyenne par match, 50 matchs) | 18d | 18f, cône seul | 18f | Repère |
|---|---|---|---|---|
| Choix : conduite / passe / tir (part des décisions) | 70,8 / 27,8 / 1,4 % | 66,9 / 31,6 / 1,5 % | 68,3 / 30,2 / 1,4 % | suivi |
| Passes par possession | 2,71 | 2,88 | 2,82 [2,75 ; 2,88] | 3 à 5 |
| Passes par match ; par minute de jeu effectif | 912 ; 12,5 | 970 ; 13,1 | 945 [923 ; 968] ; 12,9 | 890 à 940 ; 15 à 17 (R7) |
| Passes réussies ; chez l'adversaire | 74,2 ; 23,6 % | 75,4 ; 22,7 % | 74,9 ; 23,1 % | 70 à 90 % ; 15 à 20 % |
| Solutions de passe ouvertes (nombre) | 1,93 | 2,24 | 2,11 | suivi |
| Pertes en conduite ; pertes de balle (agrégé) par match | 89,6 ; 333 | 80,2 ; 331 | 83,5 ; 331 | suivi |
| Tirs tracés par équipe | 21,6 | 21,4 | 21,3 | 8 à 15 (R1) |
| Buts par match ; conversion | 3,8 ; 8,8 % | 4,1 ; 9,5 % | 2,96 [2,46 ; 3,46] ; 6,8 % | 2 à 3,5 ; 10 à 12 % |
| Buts dans la surface (agrégé) | 59,0 % | 59,5 % | 64,9 % | 88 à 89 % (R3) |
| Tacles ; fautes par match | 46,5 ; 14,9 | 45,6 ; 14,6 | 46,3 ; 14,7 | 30 à 40 ; 21 à 26 |
| Possession d'équipe ; temps par possession de joueur (s) | 17,3 ; 2,88 | 17,3 ; 2,73 | 17,3 ; 2,79 | 11 à 16 ; 2 à 3 |
| Distance au-dessus de 19,8 km/h (part) | 9,8 % | 9,9 % | 9,9 % | 6 à 10 % (R6) |

Buts et conversion : 4,1 buts avec le cône seul, 2,96 avec la portée de jambe, pour deux règles presque identiques et des tirs inchangés ; la série de 500 matchs du 18d donnait 3,54 [3,37 ; 3,70]. Lu comme du bruit de 50 matchs (trajectoires de match divergentes), à relire sur 500 matchs au 18e.

**Écarts restants, attribués.**
- Passes par possession 2,82, sous 3 à 5 : les pertes de balle ne baissent pas (331 par match) ; une passe sur quatre finit chez l'adversaire, dont environ 10 points par la coupe en vol absente de l'évaluation : **mécanisme** (18g), puis réussite des passes à la calibration finale (`v2-collectif/22a`).
- Passes par match 945, à la limite haute de 890 à 940 (intervalle [923 ; 968]), alors que les passes par minute de jeu effectif (12,9) restent sous 15 à 17 : le temps de jeu effectif est trop haut (74 %, réel 53 à 56 %, sans remplacements ni assez de fautes) ; à temps effectif réel, le même rythme donnerait environ 730 passes. **Calibration finale** et tickets de règles, pas de réglage ici (il éloignerait le rythme par minute effective).
- Tirs tracés (R1) inchangés : les tirs viennent des récupérations hautes et des conduites (57 % après un dribble), pas du choix de la passe ; seuil et valeur du tir au **18e**.
- Passes visées vers les DC : non relues séparément ; la conduite reste majoritaire chez tous les postes, relance au 18g puis au 22a.

**Attributs.** Le cône ne lit aucune note. Scènes A/B (`18f-ab.txt`, 400 scènes de porteur pressé, 99 contre 11, règle d'avant contre d'après) : meilleure passe, Passing + 0,53 → + 0,51, Composure + 0,075 → + 0,072 ; part des passes choisies, Passing + 0,62 → + 0,62, Vision + 0,10 → + 0,11, Dribbling − 0,13 → − 0,15, Decisions − 0,30 → − 0,26 : aucun effet inversé ni annulé. Tests de garde (`test_v2engine_garde_probabiliste.py`, `test_v2engine_rayon_attributs.py`) verts dans la suite complète.

**Déterminisme.** Les 10 premiers matchs rejoués (`18f-det2.json`) contre les 10 premiers de `18f-det1.json` : 2 437 clés communes, valeurs identiques. Suite complète : 2 754 passés, 14 désélectionnés (`18f-suite.txt`).

**Série de 500 matchs (demande de l'expert, 12/11/2026).** `18f-500.*` (496 min de machine), comparaison appariée avec `18d-500` (`18f-comparaison.txt`, mêmes 500 matchs, après − avant) : passes par possession 2,70 → 2,81 (+ 0,12 [+ 0,10 ; + 0,13]) ; conduite − 2,3 points des décisions ; passes par match 916 → 948 (+ 32 [+ 28 ; + 36]), intervalle [941 ; 955], **0,8 au-dessus de la borne de 940** ; passes par minute de jeu effectif 12,6 → 12,9 ; temps par possession de joueur − 0,09 s. Sans écart significatif : buts (3,47 par match, écart − 0,07 [− 0,29 ; + 0,15]), conversion (8,1 %), buts dans la surface (58,8 %), tacles (46,9), fautes (14,7). La baisse des buts lue sur 50 matchs était du bruit.


## 30. Passe : même risque à l'évaluation et en vol (ticket v2-realisme/18g, 50 matchs, 12/11/2026)

Commande : `scripts/measure_v2.py` en 4 lots (`--debut 0, 13, 26, 39`), fichiers `.scratch/v2-realisme/mesures/18g-50-lot*.*`, synthèse `18g-50-synthese.txt` ; référence : `18f-det1.*` (18f livré, mêmes graines). Diagnostic et ajustement de la table : scripts hors dépôt (12 puis 50 matchs, 44 308 passes de jeu), résumés dans le ticket.

**Ce qui change.** La chance de passe que lit la décision (`possession.pass_success_probability`) devient la chance que la passe ne soit **pas perdue** (aucun adversaire ne touche le ballon le premier) : produit des (1 − coupe) de chaque adversaire, selon sa distance à la trajectoire (table mesurée, près du passeur ou sur le trajet), × [précise × (1 − 0,05) + imprécise × part non perdue selon la longueur (0,83 / 0,77 / 0,62)]. La précision (Passing contre difficulté, sans terme de couloir) reste tirée à la résolution par la même fonction (`pass_accuracy_probability`). Le terme de couloir (+ 12 de difficulté par adversaire) est supprimé : il sous-comptait la coupe (évaluée 0,96, reçue 0,56 avec un adversaire dans le couloir).

**Indicateur.** À chaque passe de jeu (remises exclues), le banc note la chance évaluée au lancement et l'issue au premier contact : perdue si un adversaire touche le ballon le premier ; reçue par le receveur visé, pour information. Par tranche de chance évaluée (`PASS_CHANCE_BINS`).

| Chance évaluée | Passes par match | Évaluée | Non perdue | Écart (points) | Reçue par le visé |
|---|---|---|---|---|---|
| [0 ; 0,1[ | 0,2 | 0,049 | 0,083 | − 3,4 | 0,083 |
| [0,1 ; 0,2[ | 2,5 | 0,168 | 0,113 | + 5,5 | 0,105 |
| [0,2 ; 0,3[ | 2,7 | 0,219 | 0,182 | + 3,7 | 0,182 |
| [0,3 ; 0,4[ | 0,2 | 0,369 | 0,500 | − 13,1 | 0,500 |
| [0,4 ; 0,5[ | 2,5 | 0,464 | 0,421 | + 4,4 | 0,357 |
| [0,5 ; 0,6[ | 14,6 | 0,561 | 0,528 | + 3,2 | 0,465 |
| [0,6 ; 0,7[ | 36,8 | 0,653 | 0,642 | + 1,1 | 0,557 |
| [0,7 ; 0,8[ | 137,1 | 0,756 | 0,775 | − 1,9 | 0,694 |
| [0,8 ; 0,9[ | 372,8 | 0,858 | 0,881 | − 2,3 | 0,771 |
| [0,9 ; +[ | 360,9 | 0,932 | 0,944 | − 1,2 | 0,866 |
| toutes | 930,5 | 0,854 | 0,869 | − 1,6 | 0,778 |

**Lecture.**
- **Critère (moins de 5 points par tranche)** : tenu sur les tranches qui portent 99 % des passes. Hors critère : [0,1 ; 0,2[ (+ 5,5 sur 125 passes, erreur type environ 2,8 points) et [0,3 ; 0,4[ (10 passes) ; dans le bruit.
- **Avant** (18f, même diagnostic) : évaluée 0,831, reçue 0,705 ; écart de 16 points sur [0,9 ; 1], de 40 points avec un adversaire dans le couloir.
- **Ce que la mesure prouve et ne prouve pas.** La table décrit le moteur, pas le football réel (chiffres réels : non trouvés) ; elle est à remesurer si le mouvement des joueurs change, et cet indicateur le signalera. La part reçue par le receveur visé reste plus basse (0,778) : passes touchées par un coéquipier, mortes, et contrôles ratés, qui ne sont pas des pertes.

**Effets sur le jeu (50 matchs, 18f → 18g ; repère).** Passes réussies 74,9 → 81,9 % (70 à 90 %) ; chez l'adversaire 23,1 → 14,9 % (15 à 20 %) ; passes par possession 2,81 → 4,35 (3 à 5) ; buts 2,96 → 2,50 (2 à 3,5) ; conduites 2 054 → 1 197 intervalles par match, pertes en conduite 83,5 → 46,3 ; **possession d'équipe 17,2 → 25,6 s (11 à 16, désormais au-dessus)** ; **passes par match 945 → 985 (890 à 940, plus au-dessus)** ; fautes 14,7 → 12,2 (21 à 26) ; solutions de passe ouvertes 2,1 → 4,8.

**Scènes A/B** (`18g-ab-script.py`, 400 scènes du 18f ; `18g-ab-avant.txt`, `18g-ab.txt`). Aucun effet inversé ni annulé. Effets réduits : meilleure passe Passing 99 contre 11 + 0,514 → + 0,086, Composure + 0,072 → + 0,012 ; part de passes choisies, Passing + 0,620 → + 0,143. Vision + 0,108 → + 0,182, Dribbling − 0,148 → − 0,203, Decisions − 0,262 → − 0,222. Cause : dans le moteur, une passe ratée ne dévie que de 10 à 25 % de sa longueur et n'est perdue que 2 fois sur 10 environ ; Passing pèse peu sur l'issue réelle, et l'évaluation le reflète désormais. Ticket 18h.

## 31. Passe ratée : déviation et perte de balle (ticket v2-realisme/18h, 50 matchs, 12/11/2026)

Commande : `scripts/measure_v2.py` en 4 lots, fichiers `.scratch/v2-realisme/mesures/18h-50-lot*.*`, synthèse `18h-50-synthese.txt` ; référence : 18g (`18g-50-lot*.*`) et 18f livré (`18f-det1.*`), mêmes graines. Diagnostics hors dépôt (12 et 50 matchs), résumés dans le ticket.

**Ce qui change.** Une passe ratée (tirage de précision perdu) dévie de 25 à 50 % de sa longueur, au lieu de 10 à 25 %. Une passe est désormais « perdue » si un adversaire touche le ballon le premier **ou** si le ballon sort ou est sifflé avec remise pour l'adversaire (réserve A3 du 18g) ; la table « passe imprécise non perdue » de l'évaluation est remesurée sur cette définition : 0,78 sous 10 m, 0,64 au-delà (coupe imprévue inchangée, 0,05).

**Réel indicatif** (Premier League 2024-25, Total Football Analysis d'après les catégories FBref ; Opta, passes de plus de 35 yards : 47,3 %) : courte (moins de 13,7 m) 89,4 %, moyenne (13,7 à 27,4 m) 87,1 %, longue (plus de 27,4 m) 51,7 %. Moteur (réussie = reçue par un coéquipier au premier contact) : avant 84,9 / 79,5 / 75,8 % ; après 82,9 / 76,3 / 71,2 %. Passe imprécise reçue par le receveur visé : 61,7 → 50,2 %. Le profil réel n'est pas atteint : une passe précise est coupée environ 15 % du temps quelle que soit sa longueur (ticket 18i).

**Calibration de la passe** (indicateur du 18g, définition du 18h).

| Chance évaluée | Passes par match | Évaluée | Non perdue | Écart (points) |
|---|---|---|---|---|
| [0,5 ; 0,6[ | 21,2 | 0,559 | 0,561 | − 0,3 |
| [0,6 ; 0,7[ | 65,7 | 0,664 | 0,653 | + 1,1 |
| [0,7 ; 0,8[ | 180,6 | 0,767 | 0,733 | + 3,4 |
| [0,8 ; 0,9[ | 260,8 | 0,845 | 0,817 | + 2,7 |
| [0,9 ; +[ | 333,9 | 0,932 | 0,917 | + 1,5 |
| toutes | 873,7 | 0,834 | 0,813 | + 2,2 |

Tranches basses (moins de 0,5 ; 11,5 passes par match en tout) : − 10,5 (0,4 passe par match), + 3,7, + 2,1, + 5,3 (0,8 passe par match), − 2,1. Sous 5 points sur toutes les tranches d'au moins 100 passes sauf [0,3 ; 0,4[ (40 passes, + 5,3).

**Effets sur le jeu (18f → 18g → 18h ; repère).** Passes par match 945 → 985 → **933** (890 à 940, de nouveau dans le repère) ; passes réussies 74,9 → 81,9 → 79,7 % (70 à 90 %) ; chez l'adversaire 23,1 → 14,9 → 16,6 % (15 à 20 %) ; passes par possession 2,81 → 4,35 → 3,84 (3 à 5) ; **possession d'équipe 17,2 → 25,6 → 23,8 s (11 à 16, toujours au-dessus)** ; buts 2,96 → 2,50 → 2,08 (2 à 3,5) ; pertes en conduite 83,5 → 46,3 → 56,3 ; une-deux par équipe 2,05 → 0,97 → 1,47.

**Scènes A/B** (`18g-ab-script.py`, 400 scènes ; `18g-ab.txt` avant, `18h-ab.txt` après). Aucun effet inversé ni annulé. Passing regagne du poids : meilleure passe + 0,086 → + 0,142, part de passes choisies + 0,143 → + 0,230 ; Composure + 0,012 → + 0,021 ; Dribbling − 0,203 → − 0,182 ; Vision + 0,182 → + 0,165 ; Decisions − 0,222 → − 0,257.

## 32. Passe précise coupée : portée du receveur et table remesurée (ticket v2-realisme/18i, 50 matchs, 12/11/2026)

Commande : `scripts/measure_v2.py` en 4 lots, fichiers `.scratch/v2-realisme/mesures/18i-50-lot*.*` (portée et table) et `18i-portee-50-lot*.*` (portée seule), synthèse `18i-50-synthese.txt` (`18i-synthese.py`) ; référence : 18h (`18h-50-lot*.*`), mêmes graines. Diagnostic : `18i-diag-script.py` (enveloppes de lecture seule ; 12 puis 50 matchs), ajustement de la table : `18i-ajustement.py`, sortie `18i-ajustement.txt`.

**Cause trouvée.** Le contact au ballon se faisait à `CONTROL_RADIUS_M` (0,41 m) pour tout le monde, receveur visé compris : le ballon lui passait à côté (0,5 à 0,85 m) dans 8,6 % des passes courtes précises, puis un défenseur le ramassait plus loin, ballon presque mort (2,6 m/s). 57 % des coupes de passes courtes précises avaient lieu dans les 3 derniers mètres, 82 % d'entre elles au-delà du point visé.

**Ce qui change.** Le receveur visé d'une passe touche le ballon à `match.RECEIVER_REACH_M` = 1,0 m (jambe tendue plus ballon, la valeur de `shooting.BLOCK_WIDTH_M` reprise ; donnée réelle non trouvée) ; tout autre joueur garde 0,41 m. Table de l'évaluation remesurée sur 50 matchs : coupe par adversaire du 18g inchangée (écarts dans le bruit) ; coupe imprévue d'une passe précise 0,05 → 0,01 (mesurée 0,007 à 0,009 : l'ancien terme comptait le ballon passé à côté du receveur) ; passe imprécise non perdue 0,78 / 0,64 → 0,85 / 0,68.

**Réussite par longueur** (réussie = reçue par un coéquipier au premier contact ; diagnostic de 50 matchs avec la portée seule, 48 520 passes) : 82,9 / 76,3 / 71,2 % (18h) → 92,0 / 85,3 / 76,6 % ; réel indicatif 89,4 / 87,1 / 51,7 %. Passe précise : environ 85 % quelle que soit la longueur → 93,2 / 93,5 / 90,0 %. La passe longue reste trop réussie (mécanisme distinct, hors de ce ticket).

**Calibration de la passe** (indicateur du 18g, définition du 18h).

| Chance évaluée | Passes par match | Évaluée | Non perdue | Écart 18i (points) | Écart 18h | Portée seule |
|---|---|---|---|---|---|---|
| [0,4 ; 0,5[ | 4,5 | 0,471 | 0,540 | − 6,9 | − 2,1 | − 9,7 |
| [0,5 ; 0,6[ | 18,3 | 0,564 | 0,623 | − 5,9 | − 0,3 | − 6,6 |
| [0,6 ; 0,7[ | 49,2 | 0,662 | 0,690 | − 2,8 | + 1,1 | − 5,7 |
| [0,7 ; 0,8[ | 128,1 | 0,753 | 0,794 | − 4,2 | + 3,4 | − 6,2 |
| [0,8 ; 0,9[ | 342,2 | 0,847 | 0,874 | − 2,7 | + 2,7 | − 6,0 |
| [0,9 ; +[ | 443,5 | 0,959 | 0,970 | − 1,1 | + 1,5 | − 4,9 |

Sous 5 points sur les tranches de 0,6 à 1 (97,8 % des passes) ; au-delà sur [0,4 ; 0,5[ et [0,5 ; 0,6[ (2,2 % des passes, chance sous-évaluée) : écart accepté par le propriétaire le 12/11/2026 (option 1), à reprendre à `v2-collectif/22a`. Le contrôle hors ligne de la table (précision tirée, et non chance de précision évaluée) prévoyait moins de 2 points partout : il ne mesurait pas la même chose que le banc.

**Effets sur le jeu (18h → portée seule → 18i ; repère).** Passes par match 933 → 1 001 → **1 043** (890 à 940, au-dessus) ; passes réussies 79,7 → 86,1 → 86,2 % (70 à 90 %) ; chez l'adversaire 16,6 → 11,7 → 11,6 % (15 à 20 %, en dessous) ; passes par possession 3,84 → 4,67 → 5,11 (3 à 5) ; **possession d'équipe 23,8 → 27,0 → 28,3 s (11 à 16, plus loin encore)** ; buts 2,08 → 2,26 → 2,64 (2 à 3,5) ; pertes en conduite 56,3 → 66,2 → 54,6 ; une-deux par équipe 1,47 → 1,78 → 1,44 ; corners 6,5 → 5,6 → 7,2.

**Scènes A/B** (`18g-ab-script.py`, 400 scènes ; `18i-ab.txt`). Aucun effet inversé ni annulé : Passing + 0,139 (meilleure passe), + 0,227 (part de passes choisies) ; Composure + 0,021 ; Dribbling − 0,185 ; Vision + 0,198 ; Decisions − 0,185.

## 33. Portée du défenseur qui lit la passe et table remesurée (ticket v2-realisme/18j, 50 matchs, 12/11/2026)

Commande : `scripts/measure_v2.py` en 4 lots (`PYTHONPATH=.`), fichiers `.scratch/v2-realisme/mesures/18j-50-lot*.*`, synthèse `18j-50-synthese.txt` (`18j-synthese.py`) ; référence : 18i (`18i-50-lot*.*`), mêmes graines. Essai de portée sur 12 matchs : `18j-variante.py`, `18j-var-*`. Diagnostic : `18i-diag-script.py` (portée seule : `18j-diag/` ; moteur final : `18j-diag-final/`), ajustement `18j-ajustement.py` (`18j-ajustement.txt`), longueurs `18j-longueurs.py` (`18j-longueurs.txt`).

**Ce qui change.** Le défenseur qui a lu la passe (`anticipation.pass_readers`) touche le ballon à `match.READER_REACH_M` = 1,0 m, comme le receveur visé (18i) ; les autres joueurs gardent 0,41 m. Sans délai : la lecture exige déjà qu'il atteigne la trajectoire avant le ballon. Donnée réelle : non trouvée. Essai sur 12 matchs, passes chez l'adversaire : 11,7 % (0,41 m), 13,3 % (0,7 m), 14,9 % (1,0 m). Table de coupe de l'évaluation remesurée : près du passeur 0,82 / 0,21 / 0,02 ; trajet 0,43 / 0,25 / 0,12 / 0,07 / 0,03 / 0,02 ; coupe imprévue 0,01 ; passe imprécise non perdue 0,85 / 0,69.

**Calibration de la passe** (indicateur du 18g, définition du 18h).

| Chance évaluée | Passes par match | Évaluée | Non perdue | Écart 18j (points) | Écart 18i |
|---|---|---|---|---|---|
| [0,3 ; 0,4[ | 3,0 | 0,369 | 0,439 | − 7,0 | − 20,5 (0,6 par match) |
| [0,4 ; 0,5[ | 10,7 | 0,462 | 0,489 | − 2,7 | − 6,9 |
| [0,5 ; 0,6[ | 20,5 | 0,553 | 0,572 | − 1,9 | − 5,9 |
| [0,6 ; 0,7[ | 59,3 | 0,656 | 0,702 | − 4,6 | − 2,8 |
| [0,7 ; 0,8[ | 116,0 | 0,756 | 0,759 | − 0,3 | − 4,2 |
| [0,8 ; 0,9[ | 289,3 | 0,852 | 0,877 | − 2,5 | − 2,7 |
| [0,9 ; +[ | 442,0 | 0,958 | 0,963 | − 0,5 | − 1,1 |

Sous 5 points sur toutes les tranches d'au moins 100 passes sauf [0,3 ; 0,4[ (0,3 % des passes).

**Réussite par longueur** (reçue par un coéquipier au premier contact ; 48 367 passes) : 92,0 / 85,3 / 76,6 % (18i) → 90,6 / 84,6 / 75,0 % ; réel indicatif 89,4 / 87,1 / 51,7 %.

**Effets sur le jeu (18i → 18j ; repère).** Passes par match 1 043 → 998 (890 à 940) ; passes réussies 86,2 → 85,2 % ; chez l'adversaire 11,6 → 12,5 % (15 à 20, en dessous) ; passes par possession 5,11 → 4,63 (3 à 5) ; possession d'équipe 28,3 → 26,9 s (11 à 16) ; buts 2,64 → 2,62 ; pertes en conduite 54,6 → 61,5 ; face-à-face 9,0 → 10,3 par match. Scènes A/B (`18j-ab.txt`) : aucun effet inversé ni annulé. Déterminisme : deux exécutions identiques hors temps de calcul.

## 34. Calibration provisoire 2 : tirs, conversion et gardien (ticket v2-realisme/18e, 50 matchs, 12/11/2026)

Commandes : état de départ, série du 18j (`.scratch/v2-realisme/mesures/18j-50-lot*.*`) ; tirs par zone, `18e-zones.py` (50 matchs, mêmes graines ; lecture seule), synthèse `18e-zones-synthese.py`, sortie `18e-zones-avant.txt` ; essai de contre, `18e-variante.py` (`BLOCK_CHANCE` 0,75, `18e-b075-lot*.*`) ; scène du contre, `18e-contre-scene.txt`.

**Aucune constante modifiée.** Les écarts aux repères viennent de mécanismes ; les régler ici les masquerait (règle des calibrations provisoires).

**Tirs par zone** (hors penaltys).

| Zone | Tirs par équipe | Conversion | Contrés | Cadrés | xG neutre moyen | Réel |
|---|---|---|---|---|---|---|
| Surface | 3,85 | 17,7 % | 17,4 % | 38,7 % | 0,187 | 14,7 % (penaltys compris) |
| Hors surface | 14,13 | 4,4 % | 17,6 % | 23,5 % | 0,041 | 4,2 % |
| [25 ; 30[ m | 6,93 | 2,3 % | 17,3 % | — | 0,021 | — |
| Ensemble | 17,98 | 7,2 % | 17,6 % | 26,8 % | 0,073 | 10 à 12 % |

Part des tirs dans la surface 21,4 % (réel 68,3 %). Avec le mélange réel, les taux par zone donneraient environ 33,8 % de cadrés et 13,5 % de conversion (0,683 × 17,7 + 0,317 × 4,4) : **l'exécution et le gardien sont dans l'ordre de grandeur, le mélange ne l'est pas.** Une fois le mélange corrigé, la conversion dépasserait le repère R2 (10 à 12 %) : la conversion dans la surface (17,7 % hors penaltys, erreur type environ 1,9 point, contre 14,7 % réel penaltys compris) est à surveiller au 18k et à revoir au `v2-collectif/22c`. Cause : un tir manqué ne coûte rien dans la décision (réserve A2 du `v2-collectif/28a`), le porteur tire de 25 à 30 m à 0,021 d'xG. Ticket `v2-realisme/18k`.

**Contrés.** 17,6 % (repère 22,5 %). `BLOCK_CHANCE` 0,75 donne 22,4 % sur 50 matchs (conversion 7,2 %, buts inchangés), mais l'estimateur de la décision (05e) place mal l'angle couvert par un défenseur en course (le test de cohérence échoue ; écart déjà présent à 0,6). Gardée à 0,6 ; ticket `v2-realisme/05j`.

**Gardien.** Taux d'arrêt des cadrés environ 73 % (repère environ 70 %) : 36 % sous 11 m, 62 % de 11 à 18 m, 77 % de 18 à 25 m, 89 % au-delà. Aucun réglage.

**Penaltys.** 0,04 par match (réel environ 0,34) : fautes dans la surface absentes (`21b`, `21c`).

## 35. Le tir manqué coûte le ballon dans la décision (ticket v2-realisme/18k, 50 + 50 matchs, 13/11/2026)

Commandes : tirs par zone, `.scratch/v2-realisme/mesures/18e-zones.py` (graines 0 à 49 : `18k-zones/`, sortie `18k-zones-apres.txt` ; graines 50 à 99 : `18k-zones-b/`, `18k-zones-b-apres.txt`) ; buts contre xG par zone, `18k-buts-xg.py` (`18k-buts-xg.txt`) ; indicateurs généraux, `scripts/measure_v2.py` en 4 lots (`18k-50-lot*.*`, synthèse `18k-50-synthese.txt`) ; référence : 18e (`18e-zones-avant.txt`) et 18j (`18j-50-lot*.*`), mêmes graines.

**Ce qui change.** Valeur du tir dans la décision (`decision.shot_value`) : chance de but moins le coût d'un tir non marqué, dans la monnaie des autres options (`loss_cost`, pondéré par la transition) : contré, ballon perdu à la place du tireur ; à côté, au-dessus, dévissé ou arrêté, rendu à l'adversaire à son but. Aucune constante nouvelle.

| Mesure (50 matchs) | 18e | 18k | Repère |
|---|---|---|---|
| Tirs tracés par équipe | 18,0 | 16,0 | 8 à 15 |
| dont hors surface | 14,1 | 11,6 | environ 4,2 |
| dont de 25 à 30 m | 6,9 | 3,7 | — |
| dont dans la surface | 3,85 | 4,39 | environ 9 |
| Part des tirs dans la surface | 21,4 % | 27,4 % | 68,3 % |
| Conversion | 7,3 % | 8,1 % | 10 à 12 % |
| xG neutre moyen par tir | 0,073 | 0,087 | — |
| Buts dans la surface | 51,8 % | 48,7 % | 88 à 89 % |
| Buts par match | 2,62 | 2,58 | 2 à 3,5 |

**Conversion par zone** (100 matchs pour le 18k) : surface 17,7 → 16,1 %, dehors 4,4 → 5,3 %, buts conformes à l'xG neutre (graines 0 à 49 : surface − 2,3 σ ; graines 50 à 99 : + 0,8 σ). La résolution du tir est inchangée.

**Lecture.** Le choix de tirer est corrigé (moitié moins de tirs de 25 à 30 m), mais le mélange reste loin du réel : l'équipe entre peu dans la surface, ce qui relève de la pénétration (occupation, passes en profondeur, surcharges), pas de la décision de tirer.

## 36. Validation de la perception (ticket v2-realisme/08f, 50 + 50 matchs, 13/11/2026)

Commandes : `scripts/measure_v2.py` en 4 lots (13, 13, 12, 12 matchs, graines 0 à 49), avec la perception (`08f-50-lot*.*`, synthèse `08f-50-synthese.txt`) et avec `--sans-perception-defense` (`08f-sans-lot*.*`, comparaison `08f-ab-synthese.txt`, `.scratch/v2-realisme/mesures/08f-synthese.py`) ; courbe du meilleur choix, `scripts/measure_v2_meilleur_choix.py 8` (`08f-choix.txt`). Les branchements du banc ne changent pas le jeu : la série avec perception est identique à celle du 08e sur 852 indicateurs (`08f-identique-au-08e.txt`) ; deux exécutions de 2 matchs donnent 877 indicateurs identiques (`08f-det1.json`, `08f-det2.json`). Seuils de mesure seulement (aucun effet sur le jeu, aucune constante produit) : écarts de ligne de 0,1, 0,5, 1 et 2 m, saut de ligne de 0,5 m, changement de sens de 0,1 m, erreur de marquage de 2 m.

**Ce que le porteur voit (08a, 08b).**

| Indicateur (50 matchs) | Valeur |
|---|---|
| Adversaires à 5 m au plus du porteur, par décision | 1,85 |
| dont non vus à la décision (part) | **57,0 %** (44,4 % si les adversaires étaient répartis au hasard autour de lui : le cône cache 160° sur 360°) |
| Décisions avec au moins un adversaire proche non vu | 74,9 % |
| Âge de la dernière vue des adversaires non vus | 1,44 s |
| Erreur de position perçue de ces adversaires | 2,52 m |
| Adversaires perçus avec plus de 4 s de retard et plus de 10 m d'erreur (« fantômes ») | 0,126 par décision |

Les adversaires proches sont donc plus souvent hors du cône que le hasard ne le donnerait. Cause non établie (hypothèse : le pressing vient par derrière et le porteur regarde le but) ; à regarder avec les scans du porteur, qui ne font que 1,3 % des scans (le porteur scanne peu).

**Pertes de balle au contact (tacle, conduite, rotation) sur un adversaire que le porteur ne voyait pas.**

| 50 matchs | Par match | Sur adversaire non vu |
|---|---|---|
| Toutes les pertes au contact | 45,3 | **43,9 %** |
| Tacle | 11,5 | 44,2 % |
| Conduite | 31,1 | 43,2 % |
| Rotation avant la passe ou le tir | 2,8 | 50,0 % |

**Voir ou ne pas voir l'adversaire n'a aucun effet sur le risque de perdre le ballon, parce que le code des duels ne lit pas la perception** : le tacle (`resolve_tackle`), la perte en conduite (`dribble_lost`, `lost_carry_outcome`) et la rotation ne reçoivent pas la mémoire (08d : seule la décision la lit). Ce n'est pas une conclusion tirée des pourcentages : ils ne sont **pas comparables** à la part des adversaires proches non vus (57,0 %), car les deux « non vu » diffèrent (cône seul à la décision, cône ou scan au tick de la perte) et les deux populations aussi (un adversaire au contact contre tout adversaire à 5 m). C'est un écart au réel (un joueur surpris par-derrière perd plus souvent le ballon), noté ici sans le corriger : hors périmètre, décision du propriétaire. Passes interceptées exclues (le porteur n'est plus au contact).

**Scans par minute et par joueur, par poste** (50 matchs, temps réellement sur le terrain, temps additionnel compris ; durée moyenne d'un match 98,9 min). L'indicateur total hérité du 08c (18,0) divise par 90 minutes nominales ; sur la durée réelle il vaut **16,4**, la même base que les postes (indicateur ajouté, `08f-profondeur.txt`). Par poste : MDC 18,8, AG 18,2, MC 18,1, AD 17,3, MOC 17,0, LB 16,6, RB 16,2, DC 15,0, GK 14,5, BU 14,0. Les milieux scannent le plus ; les attaquants centraux (14,0), le gardien (14,5) et les défenseurs centraux (15,0) le moins. Repère réel : Jordet (2013, 2020), cité au 08c (0,3 à 0,6 scan par seconde avant la réception chez les milieux de haut niveau) ; ce chiffre est avant réception, le nôtre est sur tout le temps de jeu : pas de comparaison directe.

**La ligne perçue contre la ligne sur vraies positions (réserve A1 du 08e).** La hauteur de ligne est recalculée à chaque tick sur les vraies positions (ombre) : l'écart est l'effet exact du 08e sur la ligne, sans A/B bruité.

| 50 matchs, l'adversaire a le ballon | Valeur |
|---|---|
| Écart absolu perçue / réelle, moyenne | **0,127 m** |
| Écart signé (négatif = ligne plus basse) | − 0,051 m |
| Ticks avec un écart de plus de 0,1 / 0,5 / 1 / 2 m | 21,5 % / 3,2 % / 2,2 % / 1,4 % |
| 95e centile, maximum | 0,38 m, 18,5 m |

Effet total du 08e sur la ligne : de l'ordre de 13 cm en moyenne, trop petit pour apparaître dans un A/B de matchs. Il comprend aussi l'extrapolation d'un tick de retard (la ligne est calculée avant la mise à jour de la mémoire : même un adversaire vu est perçu avec 0,1 s d'âge) ; l'effet de l'angle mort lui-même se lit dans la queue : 2,2 % des ticks au-dessus d'un mètre, maximum 18,5 m.

**Oscillation de la ligne (réserve A4 du 08e).** Variation d'un tick à l'autre : perçue 0,257 m en moyenne (0,447 m efficace), sur vraies positions 0,247 m (0,367 m). Sauts de plus de 0,5 m par match : 3 925 contre 3 855 (+ 1,8 %). Changements de sens : 1 085 contre 1 043 (+ 4,1 %). La ligne oscille déjà beaucoup avec les vraies positions (elle suit le ballon et la pression) ; la perception y ajoute peu, surtout quelques sauts rares (variation efficace + 22 %).

**Le marquage perçu.**

| 50 matchs | Valeur |
|---|---|
| Attaquant non vu par son marqueur (part des marqueur-ticks) | 22,1 % |
| Erreur de place, tous les marquages | 0,42 m |
| Erreur de place quand l'attaquant n'est pas vu | 1,26 m |
| Erreurs de plus de 2 m (part des marqueur-ticks) | 4,6 % |
| Marqueur choisi différent de celui des vraies positions (part des choix) | 2,7 % |

**A/B de 50 matchs, avec et sans perception de la défense (mêmes graines).** Effectifs cumulés sur les 50 matchs, reconstruits en pleine précision depuis les JSON des lots (`08f-profondeur.py`, sortie `08f-profondeur.txt`) ; la moyenne des parts par lot, rapportée au 08e, donne 40,2 % et 48,0 % (la synthèse arrondit les parts à trois décimales).

| | Avec | Sans | Écart |
|---|---|---|---|
| Hors-jeu sifflés (total sur 50 matchs) | 42 (0,84 par match) | 39 (0,78) | 0,3 σ (Poisson) |
| Passes en profondeur réussies | 70 / 167 = 41,9 % | 91 / 184 = 49,5 % | 1,4 σ |
| Buts par match | 3,20 | 3,16 | bruit |
| Passes chez l'adversaire | 18,0 % | 18,1 % | bruit |
| Tirs par équipe | 17,4 | 17,3 | bruit |

Aucun effet démontrable sur le jeu, en accord avec la mesure exacte de la ligne (13 cm) et du marquage (marqueur différent dans 2,7 % des choix). **Le niveau de hors-jeu est très bas : 0,84 par match, contre 3,2 à 3,5 en réel (Ligue 1)**, avec ou sans perception (0,78 sans) : l'écart ne vient pas du 08e ; il date d'avant (0,86 au 08d) et relève de la calibration (appels dans le dos, ligne, passes en profondeur : 3 par match seulement). Le plafond de confiance sur la mémoire très vieille (réserve A2 du 08d) : les « fantômes » sont 12,6 % par décision, mais l'A/B ne montre aucun effet sur les passes ni les pertes ; pas de plafond proposé.

**Courbe du meilleur choix (réserve A1 du 08d, 8 matchs).** Le recalage de l'erreur propre de Decisions, prévu « avec la calibration provisoire 18d », n'a **pas** été fait : le 18d (11/11) précède le 08d (13/11).

| Decisions | Décisions | Meilleur choix suivi | Courbe validée | Écart (points) |
|---|---|---|---|---|
| 0-40 | 223 | 58,3 % | 67,5 % | − 9,2 |
| 40-55 | 1 324 | 61,0 % | 69,9 % | − 8,9 |
| 55-65 | 4 196 | 66,6 % | 70,1 % | − 3,5 |
| 65-75 | 9 048 | 66,3 % | 70,9 % | − 4,6 |
| 75-100 | 4 925 | 75,1 % | 74,0 % | + 1,1 |

Critère du ticket (écart sous environ 2 points par tranche) : **non tenu** sur quatre tranches sur cinq. Cause probable, non isolée par une mesure : la décision lit maintenant un monde perçu (08d) qui ajoute son erreur à l'erreur propre de Decisions (`decision._ERROR_POINTS`), réglée en 04/11/2026 sur un monde exact ; le ticket de recalage doit le démontrer (dont la corrélation avec les 57 % d'adversaires proches non vus). Suite proposée au propriétaire (constante produit, non codée) : réduire l'erreur propre d'environ 15 à 30 % entre Decisions 11 et 75, inchangée à 99, puis mesurer (8 matchs par essai, environ 12 min). À faire dans un ticket à part ou avec la calibration provisoire suivante.

**Temps de calcul.** 120 s par match avec les mesures de ligne et de marquage (112 s sans perception de la défense ; séries sous charge, non comparables aux 97 s du 08e).

## 37. Validation de l'orientation et dérive des buts (ticket v2-realisme/07g, 3 x 60 matchs, 14/11/2026)

Commandes : `scripts/bench_series.py 60 --debut 50 --processus 4` (graines 50 à 109, jamais utilisées par les tickets 07b à 07d, mesurés sur 0 à 49), à `f3c2b1d` (07b, arbre de travail séparé) et sur l'état du 07d (`b5d3419`) avec les indicateurs du 07g ; comparaisons appariées `--comparer` ; ablation à l'exécution hors dépôt (`.scratch/v2-realisme/mesures/07g-ablation.py`). Sorties : `07g-serie-07b.txt`, `07g-serie-07d.txt`, `07g-comparaison-07b-07d.txt`, `07g-comparaison-07d-sans31b.txt`.

**Dérive des buts (reprise A2 de l'expert au 07d).** Aux graines 0 à 49, buts 3,12 (07b) → 3,62 (07d). Aux graines 50 à 109 :

| 60 matchs appariés | 07b | 07d | Écart apparié (IC 95 %) |
|---|---|---|---|
| Buts par match | 3,48 | 3,68 | + 0,20 (− 0,51 ; + 0,91), non significatif |
| xG neutre par match | 3,31 | 3,84 | **+ 0,53 (+ 0,17 ; + 0,88)** |
| Tirs par équipe | 17,4 | 18,9 | **+ 1,4 (+ 0,3 ; + 2,6)** |
| Tirs de près (16 m) par équipe | | | **+ 0,63 (+ 0,23 ; + 1,02)** |
| Tirs de contre (récupération dans son camp) par match | | | **+ 0,88 (+ 0,19 ; + 1,58)** |
| Conversion des tirs | | | − 0,3 point, non significatif |
| Face-à-face : tirs par match | 15,1 | 15,8 | + 0,65 (− 0,88 ; + 2,18), non significatif |
| Temps par possession de joueur | 2,60 s | 2,43 s | **− 0,16 s (− 0,18 ; − 0,15)** |
| Passes par match | 1 059 | 1 091 | **+ 32** |

Le 3,12 du 07b aux graines 0 à 49 était bas par hasard (3,48 ici) : la dérive des **buts** n'est pas établie (écart-type par match 2,4 : il faudrait environ 500 matchs pour trancher un écart de 0,3). La dérive des **occasions** l'est : + 16 % d'xG neutre, plus de tirs, surtout de près et en contre, à conversion égale. Elle accompagne un jeu plus rapide (− 0,16 s par possession).

**Cause isolée par ablation.** Sur l'état du 07d, même graines, le temps de contrôle bimodal du contrôle orienté (31b : x 0,6 orienté, x 1,4 sinon) ramené à x 1 / x 1 (types du 07d gardés) : xG neutre **− 0,50 (− 0,83 ; − 0,16)**, tirs de près − 0,69 par équipe (− 1,18 ; − 0,21), qualité moyenne de l'occasion − 0,010, grosses occasions − 2,3, pertes de balle + 8,4 ; buts − 0,10, non significatif ; temps par possession + 0,07 s seulement. Presque toute la hausse d'xG depuis le 07b vient donc de la **forme** de la distribution, pas de sa moyenne : un contrôle orienté rapide (1,4 s au lieu de 2,3 s) près du but donne un tir avant que la défense ne ferme, et le contrôle lent ne le compense pas (effet convexe). Ablation de la part du 07d (facteurs par type de réception) : lancée, perdue au redémarrage du conteneur, non mesurée. Le mécanisme 31b est réaliste (le contrôle orienté existe et fait gagner du temps) ; aucune constante changée ici. Recommandation : ne pas désaccorder le 31b, traiter le volume de tirs (déjà 17 à 19 par équipe avant ces tickets, repère 8 à 15) dans la calibration finale (22c), et voir si la défense de la surface (10f, 10g) ferme plus vite sur un receveur orienté.

**Face-à-face (reprise A1 du passage 2 du 07b).** Aucune hausse significative du 07b au 07d (+ 0,65, ci-dessus). La hausse 13,9 → 15,7 notée au 07b concerne le 07b lui-même (avant / après), non remesurée sur graines nouvelles ici ; les pistes du 07b (pas chassés, vitesse de cible) restent ouvertes, sans constante changée.

**Indicateurs d'orientation (n° 28), 07d, 60 matchs (graines 50 à 109).**

| Indicateur | Valeur |
|---|---|
| Réceptions de face / de profil / dos au jeu, avant-centre (BU) | 47 % / 32 % / 21 % |
| idem, ailiers (AD, AG) | 66 % / 17 % / 17 % |
| idem, milieux (MC, MDC, MOC) | 60 / 61 / 57 % de face ; 18 à 23 % de profil ; 19 à 22 % dos au jeu |
| idem, défenseurs (DC, LB, RB) | 66 à 70 % de face ; 14 à 15 % de profil ; 16 à 18 % dos au jeu |
| idem, gardien | 90 % de face |
| Délai moyen de rotation avant une passe (rotations nulles comprises) | 0,056 s (0,114 s quand il y en a une, une passe sur deux) |
| Délai moyen de rotation avant un tir | 0,009 s (0,054 s quand il y en a une, un tir sur six) |
| Défenseurs (DC, LB, RB) : temps en mouvement passé à reculons | 11,7 % |
| Vitesse moyenne à reculons ; maximum par match, moyenne des 60 matchs (le maximum fusionné de la série, `bench_series`, est le plus grand des 60) | 2,32 m/s ; 6,0 m/s |
| Distance à reculons par défenseur et par 90 min | 866 m |
| Contrôles à l'aveugle d'un joueur dont le corps est tourné vers sa course | 11,9 % des contrôles à l'aveugle (10,3 % de tous les contrôles ont le corps vers la course) |
| Choix course / ballon du cap : changements par joueur et par minute | 8,7 (DC) à 14,4 (BU) |
| dont défaits en moins de 0,5 s | 11 % (latéraux) à 16 % (MOC) |

Lecture. L'avant-centre reçoit le plus souvent de profil ou dos au jeu, comme attendu ; les défenseurs reçoivent surtout de face (relances vers l'avant). Contrôle à l'aveugle (facultatif A1 de l'expert au 07d) : la part des contrôles à l'aveugle corps vers la course (11,9 %) est faible, aucune proposition de changer la règle. Cap qui tremble (facultatif A2 au 07b) : environ 1,5 aller-retour du choix course / ballon par joueur et par minute ; la vitesse de rotation du corps (07f) lisse l'effet visible, mais c'est à regarder à l'écran et, si besoin, à traiter par une bande d'hystérésis en temps (ticket à créer sur décision du propriétaire). Vitesse à reculons : 2,3 m/s en moyenne, maximum 6,0 m/s (65 % d'une vitesse de pointe de 9 m/s) ; chiffre réel par match non trouvé.

**Défaut corrigé au passage** : `bench_series` ne fusionnait pas les maxima (`Collector.peak`) ; ils valaient 0 dans l'agrégé d'une série (vitesse maximale à reculons ici, erreur maximale de mémoire du 08b avant). Fusion par le maximum, testée.


## 38. Données de suivi réelles : sources et couverture (ticket v2-realisme/27a, 14/11/2026)

Commandes : `uv run python -m scripts.suivi_reel telecharger` (1,9 Go dans `data/externe/`, ignoré par git ; 11 s quand tout est déjà là), puis `uv run python -m scripts.suivi_reel resume`.

**Sources (choix du propriétaire, 14/11/2026).**
- **SkillCorner open data**, licence MIT (citer SkillCorner) : **20 matchs** du championnat d'Australie 2024/25 (le README en annonce 10 ; `matches.json` en liste 20, tous téléchargés), suivi tiré de la vidéo de diffusion, 10 images/s, phases de jeu étiquetées (`build_up`, `create`, `finish`, `direct`, `quick_break`, `transition`, `chaotic`, `set_play`). Empreintes sha256 vérifiées sur les pointeurs Git LFS publiés.
- **Metrica Sports, échantillon**, sans licence formelle (« usage responsable, citer la source ») : matchs 1 et 2, anonymes, terrain entier, 25 images/s, tous les joueurs suivis. Empreintes relevées au premier téléchargement et figées (`METRICA_SHA256`). Le match 3 (format EPTS FIFA) n'est pas lu.
- Écarté : images « 360 » de StatsBomb (positions au moment des événements seulement : ni vitesses ni sprints).

**Repère.** Celui du moteur : origine dans un coin, y croissant vers le bas de l'écran (la gauche d'une équipe qui attaque vers les x croissants est en y petit, `v2engine/formation.py`), l'équipe à domicile attaque vers les x croissants dans les deux périodes (rotation de 180° à la mi-temps) ; temps compté depuis le début de chaque période. Contrôle des côtés sur données réelles (y médians, matchs 2017461, 1925299, 2006229, deux périodes) : latéral gauche à domicile entre 12,6 et 16,7 m, latéral droit entre 46,5 et 54,7 m ; à l'extérieur, l'inverse (latéral gauche 44,1 à 50,9 m, droit 14,7 à 21,8 m). Contrôle de la profondeur : gardien à domicile en moyenne à x = 12,8 et 14,7 m (périodes 1 et 2), gardien extérieur à 90,5 et 92,5 m (SkillCorner 2017461) ; joueur le plus reculé de chaque équipe à 12,5 / 8,8 m et 94,4 / 92,7 m (Metrica 1, médianes). Mètres réels gardés : **10 terrains SkillCorner sur 20 ne font pas 105 × 68 m** (104 × 68 : 4 ; 106 × 68 : 6), signalés par `Match.standard`.

**Couverture par match** (images en jeu ; « 22 joueurs » : positions des 22 présentes, détectées ou estimées ; « 20 détectés » : au moins 20 joueurs réellement dans le champ de la caméra).

| Source | Matchs | Images par match | 22 joueurs | 20 détectés | Ballon connu | Phase connue | Lecture par match |
|---|---|---|---|---|---|---|---|
| SkillCorner | 20 | 56 792 à 61 282 | 65,8 à 81,0 % | 0,7 à 11,2 % | 65,8 à 81,0 % | 45,1 à 63,1 % | 2,0 à 2,9 s |
| Metrica | 2 | 145 006 et 141 156 | 100 % | 100 % | 60,9 et 59,0 % | — | 6,4 et 5,9 s |

**Limites pour 27b et 27c.**
- SkillCorner : presque tous les joueurs hors du champ de la caméra ont une position **estimée**. Une mesure de vitesse ou de distance ne s'y fait que sur les joueurs détectés ; une mesure de forme d'équipe (largeur, profondeur, écarts entre lignes) doit être comparée sur les images où les joueurs concernés sont détectés, et l'écart à la forme complète (positions estimées comprises) rapporté.
- Championnat d'Australie et échantillon Metrica anonyme : repères **indicatifs**, pas des cibles pour la Ligue 1.
- 20 + 2 matchs : beaucoup d'images, peu d'équipes ; distributions robustes, comparaisons entre équipes fragiles.
- Metrica : ni équipe en possession ni phase (fichiers d'événements non lus, contrôle des vitesses seulement) ; SkillCorner : phases de jeu lues, événements dynamiques non lus. Une mesure de 27b qui a besoin de la possession sur Metrica devra lire ses fichiers d'événements.

## 39. Distributions de référence du suivi réel (ticket v2-realisme/27b, 20 + 2 matchs, 14/11/2026)

Commande : `uv run python -m scripts.suivi_distributions --sortie <fichier.json>` (environ 1 min 10 s sur 4 processus, après `scripts.suivi_reel telecharger`). Deux exécutions : même empreinte sha256 (`95a8e952…`). Chaque case donne **médiane (Q1–Q3)** ; n = nombre d'images d'équipe (forme), d'images avec porteur, de réceptions ou d'échantillons de vitesse. Les images successives sont très corrélées (10 ou 25 images/s) : n mesure le volume, pas un nombre d'observations indépendantes (20 + 2 matchs, 42 équipes).

**Mêmes fonctions que le moteur** (`scripts/v2_indicators.py`) : `length_width`, `line_gaps`, `block_height` pour la forme ; nouvelles fonctions partagées `nearest_distance` (réception, soutien, presseur), `speed_shares` (seuils `HIGH_INTENSITY_MPS` et `SPRINT_MPS`), `quartiles`, et la table `POSTE_FAMILY` (familles de postes du moteur). Le 27c les appellera côté moteur.

**Définitions (validées par le propriétaire le 14/11/2026) et écarts au moteur.**
- Forme : joueurs de champ (gardien exclu, 10 exigés : une équipe réduite à 9 n'est pas mesurée). Avec ou sans ballon : équipe en possession de SkillCorner ; le moteur dit « avec ballon » pour l'équipe qui a le ballon au sens de son tracker. L'équipe extérieure est mesurée après une rotation de 180° du terrain réel : la hauteur est exacte sur les terrains de 104 et 106 m (`progress` suppose 105 m ; sans la rotation, 1 m d'erreur).
- Porteur : joueur en possession donné par SkillCorner (`possession.player_id`, ajouté à `Frame.holder`), détecté par la caméra. Soutien : coéquipier le plus proche, gardien compris. Presseur : adversaire de champ le plus proche (comme `Collector._pressing`), part sous `PRESS_RADIUS_M` (3 m).
- Réception : le porteur change et le nouveau est de la même équipe que le précédent porteur connu, dans la même période (remises en jeu comprises) ; receveur détecté ; adversaire le plus proche, gardien compris, à la première image. Le moteur n'a pas encore cet indicateur (27c).
- Vitesse : déplacement sur une fenêtre centrée de ±0,2 s (`SPEED_HALF_WINDOW_S`), joueur détecté sur toute la fenêtre, images contiguës, valeurs au-dessus de 12 m/s écartées (`SPEED_MAX_MPS`) ; le moteur lit sa vitesse instantanée. Familles : rôles SkillCorner ramenés aux postes du moteur (`SKILLCORNER_POSTE` ; LM et RM : milieux ; remplaçants entrés en jeu, rôle `SUB`, exclus) ; Metrica sans postes : tous les joueurs de champ, gardien = joueur de position médiane la plus proche de son but.

**Forme des équipes.** SC = SkillCorner ; « toutes positions » : positions estimées hors caméra comprises ; « équipe détectée » : les 10 joueurs de champ dans le champ de la caméra ; Metrica : tous les joueurs suivis, sans possession (temps mort compris).

| Indicateur | SC toutes positions, avec ballon | SC toutes positions, sans ballon | SC équipe détectée, avec ballon | SC équipe détectée, sans ballon | Metrica, toutes images |
|---|---|---|---|---|---|
| largeur (m) | 45,3 (36,1–55,0) | 35,6 (31,1–39,7) | 43,4 (32,0–56,6) | 34,4 (29,6–38,5) | 39,0 (32,9–47,1) |
| longueur (m) | 33,9 (30,1–38,0) | 29,1 (23,4–35,3) | 28,0 (24,0–31,5) | 22,5 (18,9–26,0) | 31,9 (26,1–37,3) |
| écart défense-milieu (m) | 13,7 (11,1–16,6) | 12,3 (9,7–15,7) | 11,2 (8,9–13,7) | 10,0 (7,9–12,1) | 12,9 (10,0–16,4) |
| écart milieu-attaque (m) | 14,3 (11,5–17,2) | 11,7 (9,0–15,0) | 11,6 (8,9–14,2) | 9,2 (7,2–11,2) | 13,1 (10,0–16,6) |
| hauteur de la ligne défensive (m) | 39,7 (26,5–52,1) | 35,8 (23,3–47,4) | 37,6 (28,0–46,2) | 28,3 (19,4–37,8) | 37,5 (23,9–49,9) |
| n (images d'équipe) | 626 198 | 626 198 | 53 353 | 99 109 | 572 314 |

**Constat : la variante « équipe détectée » est biaisée par sa sélection.** La caméra ne voit les 10 joueurs que quand l'équipe est resserrée (8,5 % et 15,8 % des images d'équipe avec et sans ballon) : longueur médiane 28,0 / 22,5 m contre 33,9 / 29,1 m en toutes positions, et 31,9 m chez Metrica, où tout le monde est suivi. Les positions estimées de SkillCorner donnent une forme plus proche de Metrica (longueur, écarts entre lignes, hauteur) ; la largeur SkillCorner avec ballon (45,3 m) dépasse Metrica toutes phases confondues (39,0 m), cohérent avec un bloc qui s'écarte en possession et se resserre sans ballon (35,6 m). **Repère retenu pour le 27c : « toutes positions »**, la variante détectée restant un contrôle de la sensibilité. Les données de diffusion ne permettent pas de dire si les positions estimées sont justes joueur par joueur.

**Forme par phase de jeu SkillCorner** (toutes positions). Le bloc « respire » : sans ballon, la largeur médiane va de 26,8 m (coup de pied arrêté adverse) à 37,5 m (relance adverse), la hauteur de la ligne défensive de 12,2 m à 50,4 m ; avec ballon, la largeur passe de 52,8 m à la relance à 35,0 m en jeu désordonné.

| avec ballon, phase de l'équipe (SC, toutes positions) | n | largeur (m) | longueur (m) | écart défense-milieu (m) | écart milieu-attaque (m) | hauteur de la ligne défensive (m) |
|---|---|---|---|---|---|---|
| build_up | 98 126 | 52,8 (41,3–58,9) | 38,9 (35,1–42,5) | 15,3 (12,6–18,4) | 16,5 (12,8–19,7) | 21,4 (15,6–27,9) |
| create | 240 921 | 52,2 (42,9–58,0) | 33,3 (30,2–36,4) | 13,6 (11,1–16,1) | 14,2 (11,7–16,7) | 37,9 (31,2–44,5) |
| finish | 135 193 | 41,9 (35,3–49,1) | 32,8 (29,4–36,9) | 13,2 (10,4–16,1) | 14,1 (11,7–16,7) | 55,1 (49,6–59,7) |
| direct | 22 287 | 43,8 (30,3–53,3) | 36,3 (28,9–41,0) | 13,9 (10,9–17,7) | 13,9 (10,6–18,0) | 35,3 (24,8–44,4) |
| quick_break | 9 651 | 37,0 (32,7–42,3) | 35,4 (31,5–39,3) | 14,2 (11,5–17,3) | 14,7 (11,9–17,9) | 51,2 (29,7–56,2) |
| transition | 21 766 | 36,2 (31,4–40,6) | 35,3 (31,0–40,3) | 14,6 (11,6–18,0) | 14,1 (10,7–18,1) | 38,0 (26,7–49,5) |
| chaotic | 54 712 | 35,0 (30,1–41,3) | 32,0 (28,0–36,5) | 13,3 (10,7–16,2) | 13,1 (10,3–16,1) | 40,2 (25,9–52,0) |
| set_play | 22 690 | 35,3 (28,7–39,6) | 29,8 (23,2–34,0) | 11,4 (8,1–15,1) | 12,6 (9,3–15,6) | 64,1 (55,6–70,1) |

| sans ballon, phase de l'adversaire (SC, toutes positions) | n | largeur (m) | longueur (m) | écart défense-milieu (m) | écart milieu-attaque (m) | hauteur de la ligne défensive (m) |
|---|---|---|---|---|---|---|
| build_up | 98 126 | 37,5 (34,3–41,0) | 35,1 (30,5–39,9) | 15,1 (12,1–18,6) | 13,9 (11,4–17,0) | 50,4 (45,6–53,9) |
| create | 240 921 | 37,1 (33,7–40,7) | 26,5 (22,8–31,4) | 11,9 (9,8–14,3) | 10,8 (8,8–13,3) | 37,1 (31,2–43,1) |
| finish | 135 193 | 33,1 (29,1–37,1) | 26,2 (19,6–34,0) | 10,7 (8,1–14,5) | 10,7 (7,7–14,9) | 20,0 (15,1–24,9) |
| direct | 22 287 | 35,0 (28,4–39,3) | 35,4 (27,6–41,0) | 14,4 (11,2–18,8) | 13,2 (10,3–16,7) | 41,3 (33,1–49,1) |
| quick_break | 9 651 | 35,2 (30,1–41,6) | 34,6 (29,8–39,0) | 14,4 (11,3–17,7) | 13,6 (10,3–17,3) | 23,4 (16,0–43,7) |
| transition | 21 766 | 33,5 (29,2–38,2) | 36,2 (31,1–41,6) | 14,9 (11,8–19,0) | 14,5 (11,1–18,2) | 36,8 (23,5–48,4) |
| chaotic | 54 712 | 32,3 (27,4–37,9) | 31,1 (26,9–35,8) | 13,0 (10,5–16,1) | 12,6 (9,6–15,6) | 38,2 (23,8–50,5) |
| set_play | 22 690 | 26,8 (20,3–32,5) | 18,3 (12,3–27,1) | 7,3 (4,8–10,7) | 8,0 (5,0–12,5) | 12,2 (6,8–20,3) |

**Autour du porteur** (SkillCorner, porteur détecté).

| Phase (SC, porteur détecté) | n | Soutien le plus proche (m) | Distance presseur-porteur (m) | Presseur à moins de 3 m |
|---|---|---|---|---|
| toutes | 206 656 | 10,9 (8,1–13,7) | 7,1 (4,5–10,4) | 11,6 % |
| build_up | 39 145 | 12,3 (9,7–14,6) | 8,5 (5,8–11,9) | 6,1 % |
| create | 97 028 | 11,5 (8,9–14,1) | 8,3 (5,5–11,5) | 7,3 % |
| finish | 45 554 | 9,3 (7,2–11,9) | 5,3 (3,5–7,6) | 18,9 % |
| direct | 601 | 10,3 (7,6–13,9) | 4,9 (3,1–7,6) | 23,5 % |
| quick_break | 2 661 | 9,0 (6,6–11,9) | 4,4 (2,9–6,3) | 26,2 % |
| transition | 6 768 | 9,7 (6,7–13,0) | 4,9 (3,1–6,8) | 23,2 % |
| chaotic | 7 609 | 7,5 (5,5–10,1) | 4,3 (2,6–6,3) | 30,0 % |
| set_play | 3 904 | 9,2 (6,6–12,7) | 5,3 (3,3–7,8) | 20,5 % |

**Réception** (SkillCorner) : adversaire le plus proche du receveur, **8,2 m (5,3–11,7)**, n = 9 834 réceptions (environ 490 par match : les contrôles trop brefs pour l'échantillonnage à 10 images/s et les receveurs hors caméra manquent).

**Vitesses.**

| Famille | Source | n (échantillons de 0,1 s ou 0,04 s) | Vitesse (m/s) | Temps > 19,8 km/h | Temps > 25 km/h |
|---|---|---|---|---|---|
| défenseur central | SkillCorner | 1 771 737 | 1,8 (1,1–3,0) | 3,1 % | 0,62 % |
| latéral | SkillCorner | 1 944 380 | 1,9 (1,1–3,2) | 4,7 % | 1,06 % |
| milieu | SkillCorner | 2 911 822 | 2,3 (1,3–3,5) | 3,6 % | 0,54 % |
| ailier | SkillCorner | 1 955 083 | 2,1 (1,2–3,4) | 5,1 % | 1,10 % |
| attaquant | SkillCorner | 1 711 564 | 2,1 (1,2–3,4) | 4,7 % | 0,94 % |
| joueurs de champ | Metrica | 5 721 592 | 1,4 (0,9–2,6) | 2,0 % | 0,42 % |

Lecture : les parts SkillCorner (3,1 à 5,1 % du temps au-dessus de 19,8 km/h) dépassent nettement Metrica (2,0 %) : SkillCorner ne mesure que les joueurs détectés, donc près du ballon, là où l'on court le plus ; Metrica couvre tout le terrain et tout le match, temps morts compris. **Repère de vitesse globale pour le 27c : Metrica** ; SkillCorner sert à l'ordre entre postes (latéraux et ailiers devant, défenseurs centraux et milieux derrière au-dessus de 25 km/h).

**Limites.** Championnat d'Australie et échantillon Metrica anonyme : repères indicatifs, pas des cibles Ligue 1 ; peu d'équipes (42) ; positions estimées SkillCorner invérifiables ; phases SkillCorner sans équivalent exact dans le moteur (situations du `SituationTracker`) : le 27c devra rapprocher les deux découpages ou s'en tenir à « avec / sans ballon ».

## 40. Écarts entre notes proches : banc 80 contre 70 et courbe en S (ticket v2-realisme/24, 14 x 20 + 50 matchs, 14/11/2026)

Commandes : table des courbes `uv run python -m scripts.attribute_curves` (vraies fonctions du moteur, 45 mécanismes) ; banc `scripts/measure_v2.py 20 --profil <Attribut> --niveaux 80 70` pour 14 attributs (`.scratch/v2-realisme/24-mesures/banc.sh`, agrégé par `agreger_bancs.py`) à `fc49ac9` (courbe cubique) puis sur la courbe retenue ; série appariée `scripts/bench_series.py 50 --processus 4` à `fc49ac9` et sur la courbe retenue, `--comparer`. Sorties : `.scratch/v2-realisme/24-mesures/` (`courbes_avant|A|B.md`, `banc_80_70_avant.json`, `banc_80_70_B.json`, `synthese.md`, `serie_comparaison.txt`).

**Courbe retenue : variante B, forme en S** (`attributes._s_curve`, `tanh(k·t) / tanh(k)`), centre 62 (médiane réelle des notes), demi-étendues 37 au-dessus et 51 en dessous (extrêmes 99 et 11 inchangés), pente k = 2 pour une action seule, k = 1 en duel. La variante A (cubique recentrée, exposant 1,5) est écartée sur la table des courbes, sans banc en match (décision du propriétaire du 14/11/2026) : elle rate l'objectif révisé.

**Table des courbes** (médiane des mécanismes probabilistes, part de l'écart 50 → 99) :

| | 60 → 70 | 70 → 80 | Duel, 10 points d'écart |
|---|---|---|---|
| Avant (cubique, centre 55) | 4 % | 14 % | 50,6 % |
| Variante A | 10 % | 21 % | 55 % |
| **Variante B (retenue)** | **35 %** | **24 %** | **62,9 %** (74,3 % à 20 points) |
| Objectif révisé (validé le 14/11/2026) | ≥ 25 % | ≥ 20 % | ≥ 58 % |

Exemples (B) : passe précise à 35 m 0,58 / 0,72 / 0,84 à 60 / 70 / 80 (avant 0,50 / 0,53 / 0,62) ; tacle gagné contre un porteur à 60 : 0,50 / 0,63 / 0,74 (avant 0,50 / 0,51 / 0,55) ; meilleur choix (Decisions) 0,68 / 0,81 / 0,89 (avant 0,70 / 0,71 / 0,75). Mécanismes hors objectif, transmis à la calibration `v2-collectif/22a` : les actions déjà au plafond de l'action (contrôle facile, passe courte : 0,97 dès 70, avant comme après), Strength et Balance au tacle subi (22 % / 21 %, jugés au critère du duel), Teamwork « suit son vis-à-vis » (17 % entre 70 et 80) et Work Rate « repos » (8 %), qui butent sur les bornes de l'action. Courbes physiques (Pace, Acceleration, contrôle orienté) : linéaires, gardées (ancrées sur des repères réels ; aucune source trouvée pour les raidir entre 60 et 90).

**Banc 80 contre 70 en match** (20 matchs par attribut, affiche jouée deux fois, rôles inversés ; écart haut - bas par match, IC 95 % Student apparié ; ✔ significatif) :

| Attribut | Indicateur principal | Avant (cubique) | Après (B) |
|---|---|---|---|
| Passing | passes réussies (part) | + 0,007 (− 0,006 ; + 0,021) | + 0,008 (− 0,008 ; + 0,024) |
| First Touch | contrôles ratés | − 1,0 (− 4,1 ; + 2,1) | + 2,2 (− 1,1 ; + 5,4) |
| Technique | contrôles ratés | + 0,5 (− 14,2 ; + 15,1) | + 2,2 (− 2,1 ; + 6,4) |
| Dribbling | pertes en conduite | − 1,5 (− 4,5 ; + 1,5) | **− 3,7 (− 5,6 ; − 1,7) ✔** |
| Tackling | tacles gagnés | − 0,4 (− 2,0 ; + 1,3) | + 1,7 (− 0,8 ; + 4,2) |
| Finishing | buts sur tir | + 0,2 (− 0,5 ; + 0,8) | − 0,4 (− 1,8 ; + 1,1) |
| Decisions | écart au meilleur choix | **− 0,072 (− 0,117 ; − 0,028) ✔** | **− 0,068 (− 0,132 ; − 0,005) ✔** |
| Composure | passes réussies (part) | + 0,009 (− 0,010 ; + 0,028) | − 0,001 (− 0,018 ; + 0,016) |
| Anticipation | interceptions | + 3,6 (− 0,3 ; + 7,4) | + 2,4 (− 1,4 ; + 6,2) |
| Positioning | interceptions | + 1,1 (− 3,3 ; + 5,5) | − 0,9 (− 6,0 ; + 4,2) |
| Pace | course intense par joueur (m) | + 111 (sans IC) | + 194 (sans IC) |
| Acceleration | course intense par joueur (m) | + 36 (sans IC) | + 35 (sans IC) |
| Agility | pertes en conduite | + 1,2 (− 2,7 ; + 5,1) | − 1,4 (− 4,3 ; + 1,6) |
| Strength | ballons perdus sur tacle | + 0,3 (− 1,2 ; + 1,7) | − 0,2 (− 1,2 ; + 0,8) |

Indicateurs secondaires et détail : `.scratch/v2-realisme/24-mesures/synthese.md`. **Significatifs : 2 attributs sur 14 après (Decisions, Dribbling), 1 sur 14 avant (Decisions).** Passing ne change que le volume (+ 58 passes par match, significatif, + 74 avant), pas la réussite.

**Attributs dont l'écart 70 / 80 n'est pas significatif en match** (indicateur principal, 20 matchs) : Passing, First Touch, Technique, Tackling, Finishing, Composure, Anticipation, Positioning, Agility, Strength ; Pace, Acceleration et Agility (course intense) sans intervalle (indicateur agrégé, non apparié). Lecture : la table des courbes montre l'écart voulu action par action, mais 20 matchs n'ont pas la puissance de le voir sur des compteurs bruités (ex. Tackling : + 1,7 tacle gagné par match, IC ± 2,5), et une part des actions courantes est au plafond de l'action (contrôle facile, passe courte : 0,97 dès 70). Pistes pour `22a` : plafonds `max_prob` des actions faciles, banc plus long (100 matchs) sur les 3 ou 4 attributs prioritaires.

**Banc, niveau global des deux équipes à 80 / 70** : buts par match (moyenne des 14 bancs) 3,8 avant → 4,5 après : avec la forme en S, une équipe entière à 70 ou 80 réussit nettement plus qu'avec la cubique (passe à 35 m : 0,72 au lieu de 0,53 à 70).

**Série appariée, 50 matchs, effectifs réels (avant `fc49ac9` / après) :**

| 50 matchs appariés | Avant | Après | Écart apparié (IC 95 %) |
|---|---|---|---|
| Buts par match | 3,98 | 4,12 | + 0,14 (− 0,53 ; + 0,81), non significatif |
| xG neutre par match | | | + 0,20 (− 0,22 ; + 0,62), non significatif |
| Tirs par équipe | 19,4 | 19,3 | − 0,1 (− 1,2 ; + 1,0), non significatif |
| Conversion des tirs | 10,2 % | 10,7 % | + 0,8 point (− 0,8 ; + 2,4), non significatif |
| Passes par match | 1 086 | 1 144 | **+ 58 (+ 42 ; + 74)** |
| Passes réussies | 81,0 % | 82,7 % | **+ 1,7 point (+ 1,3 ; + 2,2)** |
| Pertes de balle par match | 268 | 255 | **− 13 (− 19 ; − 7)**, dont au contact − 7,1 (conduite − 5,8, tacle − 1,9) |
| Tacles par match | 42,0 | 40,5 | **− 1,5 (− 2,9 ; − 0,05)** |
| Fautes par match | 13,4 | 14,7 | **+ 1,3 (+ 0,4 ; + 2,2)** |
| Possession d'équipe | 21,2 s | 22,2 s | **+ 1,1 s (+ 0,6 ; + 1,5)** |
| km par joueur de champ | 12,21 | 12,69 | **+ 0,48** (attaquants + 0,6 à + 0,7, défenseurs centraux + 0,1) |
| Distance au-dessus de 19,8 km/h (part) | 9,7 % | 9,9 % | **+ 0,2 point** |

Lecture : à effectifs réels (notes centrées vers 60 à 75), la courbe en S rend les joueurs plus sûrs techniquement (passes réussies, conduite gardée) et plus actifs sans ballon (km et course rapide en hausse, surtout en attaque), sans changement significatif des buts, de l'xG ni des tirs. Écarts transmis à la calibration `v2-collectif/22a`, **aucun recalage de niveau ici** (règle du ticket) : passes par match (1 144, repère 890 à 940, déjà haut avant), km par joueur (12,7, dans le repère 9-14 mais au-dessus de 10,2 à 12,0 par poste, avant-centres à 15,5), fautes (+ 1,3), buts (4,1, au-dessus du repère 2-3,5 avant comme après) et leur niveau sur le banc 80 / 70 (4,5). Sortie filtrée : `.scratch/v2-realisme/24-mesures/serie_comparaison.txt`.

## 41. Protocole de validation indépendante (ticket v2-realisme/18b, 14/11/2026)

Protocole validé par le propriétaire le 14/11/2026, **figé avant toute série de validation** : il ne se modifie plus qu'en ouvrant un ticket, jamais après avoir vu un résultat. Il s'applique au ticket `18c` (validation après la calibration finale `v2-collectif/22a` à `22c`).

**Pourquoi.** Jusqu'ici, calibration et contrôle jouent les mêmes matchs (graine d'audit 20260923 + indice du match, indices 0 à environ 2 120 déjà utilisés). Un réglage peut donc tomber juste sur ces matchs sans être réaliste en général. La validation se fait sur des matchs que la calibration n'a jamais vus.

**1. Graines réservées.** Indices **100 000 à 199 999** (graines 20 360 923 à 20 460 922), découpés en blocs de **2 000** : un bloc par passage de validation, consommé même en cas d'échec, jamais réutilisé (premier passage : 100 000 à 101 999 ; après correction, 102 000 à 103 999, et ainsi de suite). Garde du banc (`scripts/graines_validation.py`, appelée par `measure_v2.run` et `bench_series.run_series`) : une série qui touche la réserve est refusée sans `--validation` ; avec `--validation`, une série qui en sort est refusée. Avec `--profil`, la garde porte sur les graines réellement jouées (match `i`, graine `i // 2`). Limite : les scripts qui tirent eux-mêmes leurs graines (`shot_calibration`, `measure_v2_decisions`, `measure_v2_meilleur_choix`, `measure_roles_v2`, `v2_chain`) ne passent pas par la garde ; leurs plages par défaut (0 à environ 2 120) sont loin de la réserve, et aucun ne doit être lancé sur elle.

**2. Taille.** **1 000 matchs** (`uv run python -m scripts.bench_series 1000 --debut 100000 --validation --processus 7 --json validation.json`, environ 8 h de machine), portés à **2 000** (même bloc, `--debut 101000` pour les 1 000 suivants, environ 8 h de plus) pour les seuls indicateurs « à confirmer ».

**3. Critères figés.** Les repères de la section 6 dans leur définition corrigée au 01d (section 7) : **bloquants** R1 (tirs tracés par équipe, 8 à 15), R2 (conversion, 10 à 12 %), R3 (buts dans la surface, 80 à 90 %), R6 (part de la distance au-dessus de 19,8 km/h, 6 à 10 %), R7 (passes par match, 890 à 940 ; par minute de jeu effectif, 15 à 17) ; **indicatifs** R4 (km par joueur de champ, 10 à 12, ordre des postes) et R5 (appels par joueur et par 90 min, ordre de grandeur et ordre des postes). Les cibles ajoutées par la calibration finale (22a à 22c) s'inscrivent ici, avec leur plage et leur statut, **avant** le lancement du 18c ; une cible ajoutée après avoir vu la série n'est pas recevable.

**4. Règle de décision.** Pour chaque indicateur, intervalle de confiance à 95 % de la moyenne par match (`bench_series`, approximation normale) comparé à la plage réelle :

| Intervalle | Verdict | Suite |
|---|---|---|
| entièrement dans la plage | **conforme** | — |
| à cheval sur une borne | **à confirmer** | série portée à 2 000 matchs pour cet indicateur ; s'il reste à cheval, il est rapporté « à confirmer » et ne valide pas un repère bloquant |
| entièrement hors de la plage | **écart** | un ticket, jamais un réglage dans le 18c |

Le moteur est **validé** si tous les repères bloquants sont conformes. Les indicatifs sont rapportés, sans effet sur le verdict.

**5. Conduite de la série.** Moteur figé sur un commit cité avant le lancement (préfixe lu dans `git log`) ; série lancée une seule fois sur le bloc ; résultat publié tel quel, intervalles compris, même défavorable. Toute relance après correction prend le bloc suivant.

## 42. Duel d'épaule à la course (ticket v2-realisme/11c, 50 matchs appariés, 15/11/2026)

Commandes : `uv run python -m scripts.bench_series 50 --processus 3 --json avant.json` sur le moteur d'avant (`83cba91`, arbre séparé), même commande sur le moteur du 11c, puis `--comparer avant.json apres.json` (graine d'audit 20260923, matchs 0 à 49). Sorties : `.scratch/v2-realisme/mesures/11c-avant.txt`, `11c-apres.txt`, `11c-comparaison.txt`.

**Mécanisme.** Deux adversaires au contact (somme des rayons + 0,3 m), côte à côte (axe à au moins 60° de la course), tous deux à 3 m/s ou plus, courses à moins de 45° l'une de l'autre, vers le même ballon libre à moins de 20 m devant eux (30° au plus) : duel d'épaule, au plus un par paire toutes les 1,0 s. Gagnant tiré sur la courbe de duel partagée, Strength seule ; perdant décalé de 0,5 m à l'opposé du gagnant, réparti sur 3 pas (0,3 s ; réserve A2 de l'expert, décision du propriétaire), puis contact perdu (12c : Balance) ; faute de charge du gagnant avec 0,15 fois la probabilité de faute d'un tacle (Aggression), sifflée tout de suite, coup franc pour l'équipe du perdant. Constantes validées par le propriétaire le 15/11/2026 ; fréquence réelle des duels d'épaule : non trouvée.

**Nouveaux indicateurs (après, décalage lissé).** Duels d'épaule : **36,4 par match** [34,5 ; 38,2] ; gagnés par le plus fort quand les notes diffèrent : **69 %** [67 ; 71] ; fautes de charge : **1,42 par match** [1,10 ; 1,74]. Premier passage, décalage en un pas : 35,6 duels, 68 %, 1,76 faute de charge (mêmes conclusions).

**Avant / après (écart moyen par match, IC 95 %).** Fautes **+ 1,24** [+ 0,30 ; + 2,18] et coups francs **+ 1,3** [+ 0,35 ; + 2,25] : ce sont les fautes de charge. Sans écart significatif : buts − 0,30 [− 1,16 ; + 0,56], tirs tracés par équipe − 0,62 [− 1,73 ; + 0,49], passes − 3,4 [− 19,2 ; + 12,4], passes réussies + 0,3 point, tacles + 0,5, pertes de balle − 1,8, temps de jeu effectif − 0,1 point. Les autres indicateurs marqués significatifs (160 sur environ 2 670 lignes comparées) sont de l'ordre de ce que le hasard donne à 95 % ; aucun volume principal n'en fait partie.

**Effet de Strength (scène du ticket, `tests/test_v2engine_duel_epaule.py`).** Deux joueurs lancés côte à côte vers un ballon arrêté à 12 m, côtés alternés, 60 graines, un duel par course : à force égale (65 contre 65) le joueur « Rouge » atteint le ballon 27 fois sur 60 ; à 90 contre 40, le plus fort l'atteint 54 fois sur 60.

**Limites.** Le ballon libre comprend la passe en vol (le receveur et son marqueur peuvent se disputer l'épaule avant le contrôle) ; le duel du porteur qui protège son ballon est au ticket 04i, le duel aérien au 15b. Les fautes restent sous le repère réel (21 à 26 par match, réserve renvoyée au 22a).

## 43. Tacle selon l'angle d'approche et la vitesse (ticket v2-realisme/11d, 50 matchs appariés, 15/11/2026)

Commandes : `python -m scripts.bench_series 50 --processus 3 --json avant.json` sur le moteur d'avant (`4c1cdcb`, arbre séparé), même commande sur le moteur du 11d, puis `--comparer avant.json apres.json` (graine d'audit 20260923, matchs 0 à 49). Sorties : `.scratch/v2-realisme/mesures/11d-avant.txt` (identique à `11c-apres.txt` hors durée machine : série reproductible), `11d-apres.txt`, `11d-comparaison.txt`.

**Mécanisme.** Réussite et faute d'un tacle tenté multipliées par deux facteurs sans attribut (`duel.tackle_approach_factors`) : angle entre le cap du corps du porteur et la direction d'où vient le tacleur (de face 0° : x 1,00 et x 1,0 ; de côté 90° : x 0,90 et x 1,3 ; par derrière 180° : x 0,60 et x 2,0 ; linéaire entre ces repères) ; vitesse de rapprochement au-delà de 2 m/s (faute + 10 % par m/s, au plus x 1,5 ; réussite − 3 % par m/s, au plus x 0,85). Faute plafonnée à 0,90. Constantes validées par le propriétaire le 15/11/2026 ; chiffre réel : non trouvé.

**Scène (`tests/test_v2engine_tacle_approche.py`).** Tacleur et porteur moyens (62), porteur arrêté : faute 30 % de face, 39 % de côté, 60 % par derrière ; 4 000 tacles tirés de chaque côté : écart conforme.

**Avant / après (écart moyen par match, IC 95 %).** Fautes **15,8 → 20,9** (+ 5,1 [+ 3,9 ; + 6,3]), au bas du repère réel (21 à 26) ; coups francs + 3,1 [+ 2,1 ; + 4,1] ; tacles tentés − 1,6 [− 2,8 ; − 0,3] (moins de temps de jeu effectif ; part des tacles gagnés en baisse de 8 à 20 points selon le quart d'heure, `11d-comparaison.txt` ; libellé corrigé au ticket 11e, remarque A1 de l'expert) ; pertes de balle au contact − 5,5 [− 7,5 ; − 3,5]. Conséquence des arrêts de jeu : temps de jeu effectif − 1,8 point [− 2,6 ; − 1,0], passes − 18 [− 32 ; − 5], km par joueur de champ − 0,20 [− 0,31 ; − 0,09]. Sans écart significatif : buts + 0,32 [− 0,33 ; + 0,97], tirs par équipe − 0,4, passes réussies − 0,1 point, part des fautes inconsidérées. 336 lignes significatives sur 2 682 (12,5 %, 5 % attendus par le hasard) : surtout des volumes liés au temps de jeu effectif (tranches de 15 min, km par poste).

**Limites.** La gravité de la faute ne dépend pas de l'angle (cartons : ticket 09a). Les tentatives de tacle ne tiennent pas encore compte de l'angle (le défenseur ne renonce pas à un tacle par derrière) : timing au ticket `04j`.

## 44. Validation des contacts physiques (ticket v2-realisme/11e, 50 matchs, 15/11/2026)

Commande : `python -m scripts.bench_series 50 --processus 3` sur le moteur du 11d (`9c59a2e`, graine d'audit 20260923, matchs 0 à 49). Sortie : `.scratch/v2-realisme/mesures/11e-serie.txt`. Le banc observe sans changer le jeu : hors lignes nouvelles, la sortie est identique à `11d-apres.txt` (durée machine exceptée). Collecte : `Collector.on_collision`, `on_shoulder_duel`, `on_unsettle`, `on_tackle_approach` (`scripts/v2_indicators.py`), branchés sur `match.contact_share`, `match._unsettle`, `match.resolve_shoulder_duel` et `match.resolve_tackle` (`scripts/measure_v2.py`), rapport `contact_report`. Parts ci-dessous : valeur groupée sur les 50 matchs (la moyenne par match compte 0 pour un match sans cas).

**Collisions (11a, 11b).** Chevauchements corrigés : 6 544 pas par match. Contacts francs (plus de 2 m/s de rapprochement) : **997 par match** [971 ; 1 022], dont **337 entre coéquipiers** [323 ; 350]. Part du contact gardée par le plus fort, par écart de Strength : 0-9 points **0,534** ; 10-19 **0,604** ; 20-39 **0,691** ; 40 et plus **0,750** (plafond) : conforme à la courbe validée au 11b (50/50, 58/42 à 10 points, 65/35 à 20, 75/25 à 40).

**Duels d'épaule (11c), gagnés par le plus fort selon l'écart de Strength.** 0-9 : **56 %** (9,2 duels par match) ; 10-19 : **67 %** (11,7) ; 20-39 : **83 %** (12,1) ; 40 et plus : **86 %** (1,2, petit effectif). Croissant avec l'écart. **Règle R1** : à Strength quasi égale (moins de 5 points) et Balance différente, le meilleur en Balance gagne **47 %** des 252 duels (IC 95 % groupé environ 41 à 53 %) : Balance ne décide pas le duel.

**Contact perdu (12c), par tranche de Balance.** Contacts perdus : **1 099 par match**, dont 164 par le porteur. Vitesse perdue moyenne : moins de 50 **33 %**, 50-64 **23 %**, 65-79 **15 %**, 80 et plus **7 %** ; délai avant d'agir : 0,50 / 0,35 / 0,23 / 0,13 s. Décroissants avec Balance. Porteur bousculé dont l'équipe a encore le ballon 1 s après : **95,6 % / 95,6 % / 96,2 % / 94,8 %** : plat, Balance ne se voit pas sur la conservation du ballon à 1 s (la perte de balle au contact passe par le tacle et la conduite, pas par le déséquilibre).

**Tacles par angle d'approche (11d).** Tentatives : de face **34 %**, de côté **33 %**, par derrière **33 %**. Gagnés : 20,9 % / 17,4 % / 12,0 % ; fautes : **38,1 % / 48,0 % / 64,8 %**. Faute croissante et réussite décroissante de la face vers l'arrière, comme voulu ; les écarts au repère de scène (30 / 39 / 60 %) viennent de la vitesse de rapprochement et de l'Aggression des tacleurs.

**Constats à traiter (hors 11e).** (1) Contacts francs nombreux : environ 660 entre adversaires et 337 entre coéquipiers par match, soit 1 099 déséquilibres par match ; des coéquipiers qui se percutent à plus de 2 m/s plus de 300 fois par match ne sont pas réalistes (évitement entre coéquipiers à créer). (2) Un tiers des tacles tentés par derrière : le défenseur ne renonce pas (ticket `04j`). (3) Balance sans effet visible sur la conservation du ballon après un contact.

## 45. Évitement entre coéquipiers (ticket v2-realisme/11f, 2 matchs, 15/11/2026)

Commande : `python -m scripts.measure_v2 2` sur le moteur d'avant (`c84f77e`, arbre séparé) puis sur celui du 11f, seuls sur la machine (graine d'audit 20260923). Sorties : `.scratch/v2-realisme/mesures/11f-avant-2matchs.txt`, `11f-det1.txt` (et `11f-det2.txt`, identique hors temps de calcul).

**Mécanisme.** `evitement.avoid_teammates`, avant `movement.step` : regard sur 0,8 s de course ; couloir à la somme des rayons + 0,3 m ; inflexion de 35° au plus, côté opposé au coéquipier (pile en face : à droite), tenue 0,2 s ; sinon ralentir vers la vitesse du coéquipier, 50 % au plus ; le porteur n'évite personne ; adversaires non évités. Constantes validées par le propriétaire le 15/11/2026.

**Effet (2 matchs, indicatif ; série de 50 matchs au 11k).** Avec la priorité au joueur qui va au ballon (receveur visé, désigné sur ballon libre, gardien dont l'action va au ballon et qui passe alors avant le désigné de champ ; réserve A1 de l'expert) : contacts francs entre coéquipiers **356 → 242 par match** (− 32 %) ; tous contacts francs 1 024 → 842 ; contacts perdus (12c) 1 143 → 959. Passes, temps de jeu effectif, buts et fautes dans le bruit de 2 matchs. Sorties du gardien : 1 réussie sur 12 avant, 0 sur 8 après : **non interprétable** sur 2 matchs (3 à 6 sorties par match), à juger sur 50 matchs au 11k. Coût : 119,7 → 121,2 à 121,7 s par match (+ 1 à + 2 %).

**Contacts restants (diagnostic sur 30 min de jeu, 81 cas).** Conflit vu dans 81 cas, course modifiée dans 80 : restent surtout deux coéquipiers qui visent presque la même place (cible à moins de 2 m : 51 cas) ou pressent le même adversaire (41 cas). Décision du propriétaire (option b, agir sur la décision) : tickets 11g (une seule décision par ballon) et 11j (cibles écartées), validation au 11k.

## 46. Une seule décision par ballon (ticket v2-realisme/11g, 2 matchs, 15/11/2026)

Commande : `python -m scripts.measure_v2 2` sur le moteur d'avant (`28103fb`, arbre séparé ; sortie identique à `11f-det1.txt` hors temps de calcul) puis sur celui du 11g. Sorties : `.scratch/v2-realisme/mesures/11g-avant-2matchs.txt`, `11g-det1.txt`, `11g-det2.txt` ; diagnostic par paires de rôles sur 30 min de jeu (graine 20260923) : `11g-diag-roles.txt`.

**Décision (option b du propriétaire, 15/11/2026).** Ballon libre : un seul chasseur par équipe (le plus proche), les autres se replacent. Porteur adverse : un seul presseur ; le joueur sorti du bloc (Teamwork) couvre à 3 m derrière le presseur affecté, sur l'axe porteur → son but.

**Effet (2 matchs, indicatif).** Chasseur de champ désigné parmi les seuls joueurs de champ (rejet A1 de l'expert : un gardien proche qui ne sortait pas laissait le ballon libre sans défenseur ; premier passage : ballons libres à portée laissés par le gardien 23 → 39,5 par match, tirs de près 4,5 → 7,5 par équipe). Après correction : contacts francs entre coéquipiers **241,5 → 100 par match** (356 avant le 11f) ; tous contacts francs 842 → 565 ; contacts perdus (12c) 959 → 648 ; ballons libres à portée laissés par le gardien 23 → 24,5 ; tirs de près 4,5 → 5,5 par équipe ; buts 4,0 → 2,5 ; passes 1 114 → 1 087 ; pertes de balle 224 → 202 (2 matchs : indicatif). Coût inchangé. Diagnostic par paires de rôles : 85 → 39 contacts sur 30 min ; « ballon libre + ballon libre » 13 → 0, « ballon libre + presseur » 6 → 0 ; restent des cibles de placement voisines (ticket 11j). Validation sur 50 matchs au 11k (récupération sur ballon libre, stabilité du chasseur désigné).

**Pressings (réserve A2 de l'expert, acceptée par le propriétaire, reportée au 11j).** Après correction : pressings 791,5 → 783,5 par match ; pressings suivis d'une récupération en 5 s 0,193 → 0,175 (≈ 1,3 σ, dans le bruit sur 2 matchs ; à confirmer au 11k).

**Cibles de placement (ticket 11j, sans objet).** Diagnostic refait sur le moteur du 11g (`.scratch/v2-realisme/mesures/11j-diag-roles.py`, 30 min de jeu, graine 20260923) : 39 contacts francs entre coéquipiers, aucun à cibles d'intention à moins de 1 m (écart des cibles : 1 à 2 m 7, 2 à 5 m 10, au-delà 22 ; l'un des deux à moins de 2 m de sa cible 23 ; cible mobile 19). Les cibles confondues relevées au 11f ont disparu avec le 11g ; le 11j (écart de 0,9 m) a été essayé sans gain (100 → 110,5 contacts par match sur 2 matchs, `11j-det1.txt`) puis abandonné par le propriétaire.

## 47. Validation de l'évitement et de la décision par ballon (ticket v2-realisme/11k, 50 matchs, 15/11/2026)

Commande : `python -m scripts.bench_series 50 --processus 2` sur le moteur d'avant le 11f (`c84f77e`, arbre séparé, banc du 11k copié) et sur celui du 11g (`a89be07`), graine d'audit 20260923, matchs 0 à 49 ; comparaison appariée `--comparer`. Sorties : `.scratch/v2-realisme/mesures/11k-avant-serie.txt|json`, `11k-apres-serie.txt|json`, `11k-comparaison.txt`. La série « avant » redonne les chiffres de `11e-serie.txt` (même moteur, mêmes graines). Deux séries en parallèle dépassent la mémoire du conteneur (15 Go : un processus tué, série « avant » relancée seule sur 3 processus, 32 min).

**Nouveaux indicateurs (ballon libre, réserve A1 du 11g).** `Collector.on_free_ball_role` (branché sur `match.think`) et `_free_ball_chase` : chasseurs de champ (`BALLON_LIBRE`) de chaque équipe à chaque pas, changement de chasseur (et en moins de 1 s après la désignation du précédent, `CHASER_SWITCH_S`, seuil de mesure) ; épisode disputé, de la première désignation à la prise du ballon (par l'équipe qui l'avait, ou par l'adversaire) ou à l'arrêt du jeu ; rapport `free_ball_report`. Avant le 11g, plusieurs chasseurs par équipe : le chasseur retenu est le premier par le nom, ses changements ne sont pas comparables ; seuls les chiffres « après » valent pour la stabilité.

**Effet (écart apparié par match, intervalle à 95 %).** Contacts francs entre coéquipiers **336,5 → 106,5** (− 230 ± 12 ; cible de 30 **non atteinte**) ; tous contacts francs − 381,5 ± 22 ; entre adversaires 660 → 509 (moins de duels d'épaule, − 20 ± 2) ; contacts perdus (12c) **− 420 ± 24** (critère : − 300 au moins). Sans écart significatif : buts (− 0,04 ± 0,73), tirs (+ 1,4 ± 1,4 par équipe), appels (− 8 ± 15), temps de jeu effectif (− 0,007 ± 0,010), sorties du gardien (+ 0,5 ± 0,8) et sorties réussies (+ 0,035 ± 0,075). Écarts significatifs : passes réussies + 1,9 point et receveur visé + 2,3 points ; passes − 18 ± 17 par match ; pressings déclenchés − 29 ± 17, pressings − 25 ± 13, pressings suivis d'une récupération en 5 s **0,215 → 0,194** (un seul presseur par porteur, 11g) ; km par joueur de champ − 0,4 à − 0,6 selon le poste (environ − 4 % : moins de courses vers le même ballon ou le même porteur) ; compacité autour du ballon + 0,8 m ; appels dans le dos − 3 ± 2,7. Ballon libre : épisodes disputés − 590 par match, délai avant la prise + 0,41 ± 0,02 s, repris par l'équipe qui l'avait − 4,8 points : **définitions d'épisode non comparables avant le 11g** (réserve A2 de l'expert : avant le 11g, le rôle « ballon libre » dépendait d'un rayon de 15 m, `CHASE_RADIUS_M`, et des épisodes se fragmentaient vraisemblablement ; hypothèse non vérifiée). La dégradation de la récupération sur ballon libre n'est ni démontrée ni écartée ; référence pour le 11l : la série « après » du 11k (485,8 épisodes par match, délai 1,55 s, repris 0,751).

**Stabilité du chasseur (après, 50 matchs).** 618 désignations et 139 changements de chasseur par match ; **21 % des désignations changent de joueur en moins de 1 s** ; aucun pas avec deux chasseurs dans une équipe. Notable : ticket 11l (désignation par le temps d'arrivée avec maintien, plan accepté au 11g), à mesurer contre la série « après » du 11k.

**Décisions du propriétaire (15/11/2026).** « Clore, suite en ticket » : cible de 30 non atteinte, contacts restants confiés au 11m (diagnostic d'abord). « Ticket chasseur stable » : 11l ; recul du pressing et des km documenté comme effet attendu du 11g, à suivre.

## 48. Conservation du ballon après un contact perdu (ticket v2-realisme/11i, 50 matchs, 15/11/2026)

Commande : `python -m scripts.bench_series 50 --processus 3` sur le moteur du 11g (banc du 11i), graine d'audit 20260923, matchs 0 à 49. Sortie : `.scratch/v2-realisme/mesures/11i-serie.txt|json`. Hors lignes nouvelles et temps de calcul, identique à `11k-apres-serie.txt` (le banc observe sans changer le jeu).

**Indicateurs (banc seul).** Porteur bousculé (contact perdu, 12c) suivi 3 s : perte de balle sans faute (un adversaire prend le ballon, ou remise en jeu adverse) ; une remise pour son équipe (faute subie) clôt sans perte ; délai avant la perte ; délai jusqu'à sa prochaine décision (passe, tir, conduite) si moins de 3 s. Indicateur à 1 s du 11e conservé. L'instant du contact est celui du pas précédent du banc : délais majorés de 0,1 s au plus.

**Résultat (valeurs groupées, intervalle à 95 % d'une proportion).** Porteurs bousculés par match : 8,1 (Balance moins de 50), 31,7 (50-64), 70,6 (65-79), 8,4 (80+). Perte sans faute en 3 s : **16,6 % ± 3,6** (moins de 50), **14,4 % ± 1,7**, **12,4 % ± 1,1**, **17,1 % ± 3,6** (80+) : **aucun effet de Balance** sur la conservation (extrêmes égaux). Délai avant la perte 1,55 à 1,9 s. Action dans les 3 s : 93 à 94 % dans toutes les tranches ; délai avant l'action 1,15 s (moins de 50), 1,12, 1,02, 0,80 s (80+) : l'effet de Balance du 12c (vitesse et délai) est visible, mais ne se traduit pas en ballons gardés. Ballon gardé à 1 s : 94 à 97 % (plat, comme au 11e).

**Lecture du code.** `match._unsettle` ne touche jamais au ballon du porteur : un contact perdu le ralentit et repousse sa décision, il ne peut pas lui faire perdre le ballon. **Décision du propriétaire (15/11/2026)** : « Créer un ticket moteur » : ticket 11n (ballon échappé au contact perdu, probabilité selon Balance, constantes à proposer avant le code).

## 49. Tacle par derrière en dernier recours (ticket v2-realisme/11h, 50 matchs appariés, 16/11/2026)

Commande : `python -m scripts.bench_series 50 --processus 2` (après) ; la série « avant » applique le même banc avec le facteur de tentative forcé à 1,0 (le facteur ne consomme aucun tirage : séries appariées) ; reproductible depuis le 11q par `--neutraliser 11h` (vérifié sur les matchs 0 et 1 : 2 523 indicateurs identiques), comparaison `--comparer`. Sorties : `.scratch/v2-realisme/mesures/11h-avant-serie.txt|json`, `11h-apres-serie.txt|json`, `11h-comparaison.txt`.

**Indicateurs ajoutés au banc.** Contexte de chaque tirage de tentative (urgence, porteur dans la surface du tacleur) ; tacles en urgence ou hors urgence, par angle ; tacles et fautes dans sa surface ; **renoncement** : tacle que le défenseur aurait tenté au taux de base, sur le même nombre aléatoire (flux DUEL relu puis restauré), et que le facteur 11h a évité, un épisode par couple (tacleur, porteur) clos après 2 s ; buts encaissés dans les 15 s qui suivent un renoncement.

**Résultat (avant → après ; écart apparié, intervalle à 95 %).** Tacles par match 37,3 → 22,1 (− 15,2 ± 1,2). Part des tacles par derrière hors urgence 31 % → **15 %** des tacles hors urgence (− 16 points ± 3) ; parts des tacles tentés : de face 34 → 52 %, de côté 34 → 32 %, par derrière 32 → 16 %. Fautes par match **19,8 → 10,9** (− 8,9 ± 1,2 ; repère réel 21-26). Tacles dans sa surface 0,54 → 0,18 par match, penalties qui en découlent 0,28 → 0,10 ; penalties sifflés au total 0,12 → 0,08 (non significatif). Tacles en urgence : 2,1 → 2,4 % des tacles. Buts par match 4,40 → 4,92 (+ 0,52 ± 0,93) et tirs par équipe 20,4 → 20,7 (+ 0,26 ± 1,1) : non significatifs. Tacles évités par le 11h : 16,7 par match, dont 8,4 par derrière ; buts encaissés dans les 15 s qui suivent : 0,28 par match. Taux de réussite et de faute par angle inchangés (le 11h agit sur la décision, pas sur l'issue du 11d).

**Lecture.** La cible indicative de 10 % n'est pas atteinte : le facteur décroît de 0,6 (90°) à 0,15 (180°), un tacle à 135°, déjà classé « par derrière », garde environ 0,38. **Décisions du propriétaire (16/11/2026)** : 15 % accepté ; baisse des fautes acceptée, le ticket `21c` (fautes hors tacle, fautes du gardien en sortie, prudence de surface) porte le retour vers 21-26 fautes par match. Tacles par match sous le repère réel 30-40 : réserve A1 de l'expert acceptée, ticket `11p` (le tacleur le mieux placé tente, pas seulement le plus proche).

## 50. Le tacleur le mieux placé tente (ticket v2-realisme/11p, 50 matchs appariés, 16/11/2026)

Commande : `python -m scripts.bench_series 50 --processus 2 --neutraliser 11p --json avant.json` (avant : le plus proche à portée tente, règle d'avant) puis sans option (après) ; comparaison `--comparer`. Sorties : `.scratch/v2-realisme/mesures/11p-avant-serie.txt|json`, `11p-apres-serie.txt|json`, `11p-comparaison.txt`. La série « avant » reproduit la série « après » du 11h (tacles 22,08, fautes 10,88 par match).

**Règle.** Parmi les défenseurs à portée de tacle, seul celui au meilleur angle d'approche tente (0° = de face) ; deux angles à moins de 10° l'un de l'autre : le plus proche (`duel.best_placed_tackler`, `TACKLER_ANGLE_TIE_DEG`). Un seul tirage par pas.

**Résultat (avant → après ; écart apparié, intervalle à 95 %).** Tacles par match 22,08 → 22,52 (+ 0,44 ± 0,46, **non significatif** ; repère réel 30-40). Parts des tacles tentés : de face 52,4 → 55,4 % (+ 3,0 points ± 2,5, significatif), par derrière 15,6 → 13,4 % (− 2,2 ± 2,1, significatif), de côté 31,3 → 31,2 % ; part des tacles par derrière hors urgence 15,2 → 12,7 % (− 2,5 ± 2,1). Fautes par match 10,88 → 10,38 (− 0,5 ± 0,49, significatif). Buts par match 4,92 → 4,76 (− 0,16 ± 0,41) et tirs par équipe 20,70 → 20,65 (− 0,05 ± 0,48) : non significatifs. Penalties − 0,02 ± 0,04. Réussite et faute par angle inchangées.

**Lecture.** L'hypothèse du ticket est réfutée : le tirage réservé au plus proche ne bridait pas le volume des tacles ; la règle déplace des tentatives du dos vers la face (qualité), pas leur nombre. **Décision du propriétaire (16/11/2026)** : règle gardée pour ce gain, volume des tacles confié au ticket `11r` (diagnostic d'abord).

## 51. Diagnostic du volume de tacles (ticket v2-realisme/11r, 50 matchs, 16/11/2026)

Commande : `python -m scripts.diagnostic_tacles 50 --processus 4 --json 11r-diagnostic.json` (graines et affiches du banc, indices 0 à 49 ; lecture seule, moteur non modifié). Sorties : `.scratch/v2-realisme/mesures/11r-diagnostic.txt|json`. Tacles tentés 22,52 par match : le chiffre de la série « après » du 11p, mêmes matchs.

**Exposition.** Ballon tenu 2 847 s par match ; au moins un adversaire à moins de 3 m : 2 050 s ; à portée de tacle (1,5 m) : 1 234 s (43 % du ballon tenu), dont à deux défenseurs 5,8 % et à trois ou plus 0,2 %. Temps-défenseur à portée : tirage 90,5 % ; non retenu par le 11p (un autre au meilleur angle) 6,3 % ; déséquilibré (12c) 2,5 % ; relève après tacle raté 0,7 % ; déjà engagé et hors jeu : nuls.

**Confrontations** (défenseur à portée du même porteur sans interruption). 1 239 par match ; durée médiane 0,8 s, moyenne 1,05 s (moins de 0,3 s : 12,9 % ; 0,3 à 1 s : 47,3 % ; 1 à 3 s : 35,8 % ; 3 s et plus : 4,1 %). Issue : tacle tenté 1,7 %, porteur qui joue ou perd le ballon 50,6 %, séparation 47,6 %, arrêt de jeu 0,1 %.

**Taux.** 0,018 tacle par seconde d'exposition = taux de base des tireurs 0,031/s (Aggression) × facteur 11h moyen 0,61. Par contexte (part du temps de tirage, facteur moyen, tacles par match, attendus au taux de base) : hors urgence de face 37,4 %, 0,87, 12,4 (13,6) ; de côté 32,9 %, 0,58, 6,7 (12,5) ; par derrière 27,1 %, 0,29, 2,7 (11,3) ; dans sa surface 1,5 %, 0,23, 0,14 (0,71) ; en urgence 1,1 %, 1,0, 0,58 (0,51).

**Lecture.** Le volume ne se perd ni par l'exposition (fréquente, rarement multiple) ni par les règles de blocage (3,4 % du temps à portée) : au taux de base, 38,6 tacles seraient attendus, dans le repère 30-40. Le taux de base (0,03/s) a été calibré sur ce repère avant le 11h, dont le facteur retire 16,1 tacles par match (par derrière 8,6, voulu ; de côté 5,8 ; de face 1,2 ; surface 0,6). **Décision du propriétaire (16/11/2026)** : recalibrer la base, 0,03 → 0,047/s (amplitude 0,021 → 0,033), ticket `11s`.

## 52. Taux de tentative de tacle recalibré après le 11h (ticket v2-realisme/11s, 50 matchs appariés, 16/11/2026)

Commande : `python -m scripts.bench_series 50 --processus 3 --json 11s-apres-serie.json` ; série « avant » : `11p-apres-serie.json` (moteur inchangé depuis, mêmes matchs 0 à 49) ; comparaison `--comparer`. Sorties : `.scratch/v2-realisme/mesures/11s-apres-serie.txt|json`, `11s-comparaison.txt`.

**Changement.** `duel._ATTEMPT_BASELINE` 0,03 → 0,047/s et `_ATTEMPT_AMPLITUDE` 0,021 → 0,033 (les deux × 1,567, diagnostic de la section 51). Taux par note d'Aggression : 11 → 0,014/s, 55 → 0,038/s, 62 → 0,047/s, 99 → 0,080/s ; rapport 99 / 11 : 5,67 → 5,71 (inchangé, à l'arrondi près).

**Résultat (avant → après ; écart apparié, intervalle à 95 %).** Tacles par match 22,52 → 34,32 (+ 11,8 ± 1,3), **dans le repère réel 30-40**. Part des tacles par derrière hors urgence 12,5 → 13,3 % (+ 0,7 ± 2,4 points, non significatif) ; parts des tacles tentés : de face 55,9 → 51,2 % (− 4,3 ± 4,0 points, significatif), de côté 30,9 → 34,7 % (+ 3,5 ± 3,5, significatif), par derrière 13,2 → 14,1 % (non significatif). Fautes par match 10,38 → 16,68 (+ 6,3 ± 0,9) et coups francs 8,6 → 13,4 (+ 4,8 ± 0,9) ; penaltys 0,06 → 0,12 (+ 0,06 ± 0,10, non significatif). Buts par match 4,76 → 4,72 (− 0,04 ± 0,78) et tirs par équipe 20,65 → 20,63 (− 0,02 ± 0,98) : non significatifs. Pertes de balle − 7,4 ± 5,3 par match, durée de possession d'équipe + 0,8 ± 0,5 s (plus de fautes sifflées, ballon rendu à l'équipe fautée).

**Lecture.** Le volume prévu au premier ordre (35,3) est presque atteint (34,3) : la rétroaction (plus de tacles, moins d'exposition) est faible. Le glissement de la face vers le côté est un effet attendu du taux plus haut, mais son mécanisme n'est pas mesuré : hypothèse, le défenseur qui arrive de côté tente plus souvent avant d'être face au porteur. Fautes : 16,7 par match, toujours sous le réel 21-26 (complément au ticket `21c`).

## 53. Prudence de surface commune, appliquée à la charge du duel d'épaule (ticket v2-realisme/21c1, 50 matchs appariés, 16/11/2026)

Commandes : `python -m scripts.bench_series 50 --processus 3 --neutraliser 21c1 --json 21c1-avant-serie.json`, puis la même sans `--neutraliser` (`21c1-apres-serie.json`) ; comparaison `--comparer`. Sorties : `.scratch/v2-realisme/mesures/21c1-avant-serie.json`, `21c1-apres-serie.json`, `21c1-comparaison.txt`. La série « avant » reproduit au chiffre près la série « après » du 11s (section 52 : fautes 16,68, tacles 34,32, penaltys 0,12 par match) : la neutralisation rend bien le moteur d'avant.

**Changement.** `duel.box_prudence` (courbe du 11h, Decisions 99 -> 0,35, 55 -> 0,5, 11 -> 0,75) multiplie la probabilité de faute de la charge du duel d'épaule quand le joueur chargé est dans la surface que défend le chargeur ; le tacle l'utilise aussi, valeurs inchangées. Aucun tirage ajouté.

**Résultat (avant → après ; écart apparié, intervalle à 95 %).** Fautes de charge par match 0,92 → 0,88 (− 0,04 ± 0,08, non significatif) ; penaltys 0,12 → 0,08 (− 0,04 ± 0,05, non significatif ; 6 → 4 sur 50 matchs) ; fautes par match 16,68 → 16,70 (+ 0,02 ± 0,14) ; duels d'épaule 17,36 → 17,32 ; tacles 34,32 → 34,30 ; buts par match 4,72 → 4,72 (0 ± 0,11) ; tirs par équipe 20,63 → 20,73 (+ 0,10 ± 0,14) : aucun écart significatif.

**Lecture.** Effet attendu et petit : la charge fautive est rare (moins d'une par match) et l'est encore plus dans une surface. Le banc ne sépare pas les fautes de charge dans et hors de la surface ; l'effet par lieu est établi en scène contrôlée (6 000 duels, `tests/test_v2engine_prudence_surface.py` : rapport dans / hors surface 0,5 ± 0,15 à Decisions 55, jamais nul). Penaltys par match en Ligue 1 : chiffre réel à sourcer (décision du propriétaire, aucun chiffre avancé de mémoire). Fautes : 16,7 par match, toujours sous le réel 21-26 (sources nouvelles : 21c2 à 21c4).

## 54. Passes reçues en zone 14 et essai d'un écran devant la défense (ticket v2-realisme/10d, 100 matchs appariés, 19/11/2026)

Commandes : `uv run python .scratch/v2-realisme/mesures/10d-ecran.py MODE DEBUT FIN SORTIE.json` (mode `avant` : écran neutralisé ; script écrit pour le moteur de l'essai, correctif dans `10d-ecran-retire.patch`), puis `10d-comparaison.py`. Sorties : `.scratch/v2-realisme/mesures/10d-{avant,apres}-{0,50}.json`, `10d-comparaison.txt`.

**Indicateur (livré).** Passes reçues en zone 14 : réceptions d'une passe d'un coéquipier (passe au sol, en profondeur, en retrait, centre) à 16,5-30 m du but adverse et 11 m ou moins de l'axe ; place du receveur tracée (`ReceptionEvent.x`, `.y`) ; `scripts/measure_v2.py` : « passes reçues en zone 14 par match » et « (part des passes reçues) ». Valeur : **29,5 par match, 2,84 % des passes reçues**. Chiffre réel : non trouvé (définition seulement chez The Analyst ; Opta payant).

**Essai (retiré).** Un milieu axial se plaçait, sans ballon, sur la droite ballon-centre du but, 8 m devant sa dernière ligne, quand le ballon était à plus de 6 m de l'axe. Résultat (avant → après ; écart apparié, IC à 95 %) : zone 14 29,57 → 29,53 (− 0,1 % [− 5,7 ; + 5,5]) ; buts 5,04 → 4,96 (− 1,6 %) ; tirs 41,02 → 41,42 (+ 1,0 %) ; passes en profondeur réussies 9,84 → 10,22 (+ 3,9 %) ; hors-jeu 3,70 → 4,10 (+ 10,8 % [− 2,8 ; + 24,5]) : aucun écart significatif.

**Lecture (diagnostic de 20 matchs, 582 passes reçues en zone 14).** 89 % arrivent en défense placée ; l'écran était à 5,8 m de l'axe (médiane) mais entre le receveur et son but dans 20 % des cas seulement : le ballon est reçu derrière lui (9 m en médiane), dans la poche entre le milieu et la dernière ligne ou au niveau de la ligne (passes en profondeur, 23 %). Il tenait un rôle défensif (marquage, presseur, couverture) dans 47 % des cas. Fermer l'axe demande un rôle qui prend en charge l'adversaire qui décroche : ticket `10d2`, en attente d'une référence réelle.

## 55. Engagement autour du ballon : référence réelle et diagnostic par rôle (ticket v2-realisme/28a, 50 matchs + 20 + 2 matchs réels, 21/11/2026)

Commandes : `uv run python -m scripts.bench_series 50 --processus 4 --json <fichier>` (moteur, graines 0 à 49, environ 30 min sur 4 processus) et `uv run python -m scripts.suivi_distributions --sortie <fichier>` (suivi réel, 49 s). Fichiers : `.scratch/v2-realisme/mesures/28a-moteur-50.json`, `28a-reel.json`. Mêmes fonctions des deux côtés (`scripts/v2_indicators.py` : `players_within`, `mean_nearest_teammate`, `NEAR_BALL_RADII_M`, `zone`). Une image par seconde. Ballon en jeu : côté moteur, hors ballon mort (`ball.restart`) ; SkillCorner, ballon et possession connus ; Metrica, ballon suivi (arrêts de jeu où le ballon reste suivi comptés). Avec / sans ballon : équipe en possession au sens du tracker du banc (moteur) ou de SkillCorner ; le moteur garde l'équipe qui avait le ballon pendant un ballon libre, SkillCorner écarte ces images (possession inconnue). Joueurs de champ seulement. **Zones vues de chaque équipe** : pour l'équipe qui défend, « tiers défensif » = ballon près de son propre but, « tiers offensif » = ballon chez l'adversaire (son pressing haut). Moteur : moyenne regroupée des images ; réel : moyenne regroupée aussi (colonne « moyenne » du rapport), dispersion = quartiles des moyennes par match.

Déterminisme : moteur, 82 indicateurs d'engagement identiques sur deux exécutions des matchs 0 et 1 (empreinte `c0fbfdda…`) ; réel, empreinte `e8122f3f…` identique sur deux exécutions. Jeu inchangé : 2 519 indicateurs sur 2 519 identiques sur les matchs 0 et 1, code d'avant contre code d'après (buts 2 et 5, passes 1 399 et 1 327).

| Indicateur | Moteur, 50 matchs (Q1–Q3 des matchs) | SkillCorner, 20 matchs (Q1–Q3 des matchs) | Metrica, 2 matchs |
|---|---|---|---|
| joueurs de champ à moins de 10 m du ballon | **4,50** (4,43–4,57) | 3,83 (3,76–3,99) | 3,54 |
| à moins de 15 m | **7,31** (7,17–7,44) | 6,54 (6,42–6,76) | 6,19 |
| à moins de 20 m | 10,38 | 9,36 | 8,98 |
| équipe avec ballon, à moins de 10 m | 1,99 | 1,91 | — |
| équipe sans ballon, à moins de 10 m | **2,52** | 1,93 | — |
| équipe sans ballon, à moins de 15 m | **4,01** | 3,32 | — |
| distance au coéquipier le plus proche, avec / sans ballon (m) | 10,60 / 8,87 | 10,85 / 9,11 (médianes des matchs) | — |

**Par zone, à moins de 10 m du ballon (zone vue de l'équipe).**

| Équipe, zone vue de cette équipe | Moteur (Q1–Q3 des matchs) | SkillCorner (Q1–Q3 des matchs) | Écart |
|---|---|---|---|
| sans ballon, tiers défensif (près de son but) | 2,83 (2,73–2,94) | 2,77 (2,67–2,85) | + 2 %, conforme |
| sans ballon, tiers médian | **2,58** (2,51–2,65) | 1,85 (1,75–1,95) | **+ 40 %** |
| sans ballon, tiers offensif (pressing haut) | **1,68** (1,61–1,74) | 1,31 (1,22–1,44) | **+ 28 %** |
| avec ballon, tiers défensif (relance) | 2,25 (2,17–2,34) | 1,73 (1,64–1,81) | + 30 % |
| avec ballon, tiers médian | 2,07 (2,04–2,11) | 1,92 (1,81–1,98) | + 8 % |
| avec ballon, tiers offensif | **1,57** (1,48–1,64) | 2,11 (2,06–2,18) | **− 26 %** |

À 15 m, même lecture : sans ballon, tiers défensif 4,28 contre 4,41, tiers médian 4,20 contre 3,29, tiers offensif 2,48 contre 2,36 ; avec ballon, tiers offensif 2,37 contre 3,37.

**Lecture.** L'excès global (+ 18 % à 10 m, + 12 % à 15 m contre SkillCorner ; l'audit sur Metrica annonçait + 35 %) vient de **l'équipe qui défend au milieu du terrain** (+ 40 %) et, moins, de son pressing haut (+ 28 %). Près de son propre but, la densité défensive est conforme : ni la couverture ni le marquage n'y sont en excès. À l'inverse, **l'équipe qui attaque manque de monde près du ballon dans le dernier tiers** (1,57 contre 2,11 à 10 m, − 26 % ; 2,37 contre 3,37 à 15 m), et en a trop à la relance (+ 30 %).

**Diagnostic par rôle, équipe sans ballon, joueurs à moins de 15 m par échantillon** (le rôle « presseur » du moteur est ventilé par l'action de l'intention, `engagement_role`) :

| Rôle | Tous tiers | Tiers défensif | Tiers médian | Tiers offensif (pressing haut) |
|---|---|---|---|---|
| marquage | 1,04 | 0,71 | **1,19** | 0,75 |
| replacement (cible ailleurs dans 36 % des cas) | 1,01 | 1,31 | **1,02** | 0,47 |
| presseur attribué | 0,87 | 0,82 | 0,90 | 0,82 |
| couverture attribuée (`defense.COVER_DEPTH_M`, 6 m, moitié défensive seulement) | 0,47 | 0,80 | 0,46 | — |
| couverture derrière le presseur attribué (11g, `cerveau.COVER_BEHIND_PRESSER_M`) | 0,07 | 0,08 | 0,07 | — |
| sortie de bloc vers le ballon sans presseur attribué | < 0,01 | | | |
| repli | 0,16 | 0,13 | 0,19 | 0,08 |
| lecture de passe | 0,13 | 0,13 | 0,14 | 0,05 |
| ballon libre | 0,09 | 0,12 | 0,08 | 0,08 |

**Recommandation pour le 28b (à valider par le propriétaire).** Viser l'équipe qui défend **au tiers médian** (à 10 m, de 2,58 vers 1,85 ; à 15 m, de 4,20 vers 3,29) et, en second, son pressing haut (1,68 vers 1,31). Ne rien plafonner près de son propre but (conforme). Leviers au tiers médian, par ordre : (1) le **marquage** qui suit son homme jusque dans la zone du ballon (1,19) ; (2) le **replacement** qui traverse la zone du ballon (1,02, cible ailleurs dans 36 % des cas) ; (3) la **couverture attribuée** (0,46). La couverture du 11g (0,07) et la sortie de bloc par Teamwork (< 0,01) pèsent peu ; le chasseur de ballon libre aussi (0,09) : la dépendance du 28b au `11l` peut être levée (à trancher). L'équipe en possession n'a pas à être plafonnée ; son manque de monde près du ballon dans le dernier tiers (− 26 %) relève du jeu sans ballon (`25c` soutien, `25e`, `09f`) et du dernier tiers, pas du 28b.

Limites : SkillCorner écarte les images sans possession (duels, ballons en l'air), le moteur les compte avec l'équipe qui avait le ballon ; les rôles du moteur n'ont pas d'équivalent réel (le diagnostic dit qui est près du ballon dans le moteur, pas qui devrait y être) ; les zones réelles sont lues sur 105 m (terrains réels de 104 à 106 m).

## 56. Origine des buts en trop (ticket v2-realisme/18l, 50 matchs, 21/11/2026)

Commande : `PYTHONPATH=. PYTHONHASHSEED=0 uv run python .scratch/v2-realisme/mesures/18l-diag.py 50 4 <sortie.json>` (lecture seule des traces : tirs de `MatchTrace.shots`, origine des buts par `scripts.v2_chain.goal_origin` ; mêmes graines et affiches que le banc), synthèse `python3 .scratch/v2-realisme/mesures/18l-diag-synthese.py` → `18l-diag-50-synthese.txt`. Totaux identiques à la série du 28a (section 55) aux mêmes graines (20,55 tirs par équipe, 5,06 buts par match) ; match 0 identique sur deux exécutions. Surface : 16,5 m de profondeur, 20,16 m de part et d'autre de l'axe ; distance au centre du but visé. Repères : R1 à R3 (Opta, Premier League 2024-25 : 31,7 % des tirs hors surface, conversion 14,7 % dans la surface et 4,2 % hors surface, 11,7 % des buts hors surface).

| Par équipe et par match (sauf mention) | Moteur | Réel |
|---|---|---|
| Tirs | 20,55 | environ 13,1 (R1) |
| Tirs hors surface (part) | **12,86 (62,6 %)** | environ 4,1 (31,7 %) |
| Conversion hors surface | 7,5 % (xG neutre moyen 0,076) | 4,2 % |
| Buts hors surface, par match | **1,92** (38 % des buts) | environ 0,3 (11,7 %) |
| Tirs dans la surface | 7,69 | environ 8,9 |
| Conversion dans la surface | **20,4 %** (xG neutre moyen 0,190) | 14,7 % |
| Buts dans la surface, par match | 3,14 | environ 2,4 |

Par distance (tirs par équipe ; conversion) : moins de 11 m 1,46 ; 28,8 % · 11 à 16,5 m 3,79 ; 22,7 % · **16,5 à 25 m 13,23 ; 8,9 % (2,36 buts par match)** · 25 m et plus 2,07 ; 3,4 % (distance au centre du but : la tranche 16,5-25 m contient aussi des tirs en angle pris dans la surface, environ 0,58 but par match ; les frappes de loin se lisent sur la ligne « hors surface », réserve A1 de l'expert). Origine du ballon du tireur : **conduite 12,82 tirs par équipe (62 %)**, passe au sol 2,80, récupération 1,48, passe en retrait 1,48, passe en profondeur 1,41, rebond 0,31, coup franc 0,21, **centre 0,04**. Origine des buts (19e) : récupération 63,6 % (interception 54,2 %), jeu placé 15,4 %, erreur adverse 10,3 %, coup de pied arrêté 5,9 %, touche 1,2 % ; délai de l'origine au but médian 20,1 s, moins de 15 s dans 33,6 % des cas.

**Lecture.**
- **Les frappes de loin font l'essentiel de l'excès** : environ + 1,6 but par match sur les + 2,3 au-dessus du repère moyen. Les joueurs conduisent jusqu'à 17-20 m dans l'axe et frappent. Le modèle de chance de but est conforme à la table réelle par distance (`shooting.base_chance` : 37 % à 6 m, 15 % à 11 m, 6 % à 20 m, 3,5 % à 25 m) ; ce sont les **situations** qui sont trop favorables et trop fréquentes. Dans la décision, au centre à 20 m, un tir vaut 0,059 (chance de base) contre 0,051 pour garder le ballon (`danger.danger`) : la frappe l'emporte de peu, d'autant que les passes vers la surface sont peu envisagées (portée de Vision, constat du `30a`).
- **La conversion dans la surface est trop haute** (20,4 % contre 14,7 %, xG moyen 0,19) : défense de la surface absente (`10f`, `10g`).
- **Le jeu est axial** (constat du propriétaire à l'écran, le 21/11/2026 : « les joueurs s'obstinaient dans l'axe alors que des solutions existaient sur les côtés ; très peu de centres, de dédoublements de latéraux ») : 0,04 tir par équipe sur centre (réel : quelques-uns par match, chiffre à sourcer) ; aucun dédoublement dans le moteur.
- **À l'arrivée des centres et des coups de pied arrêtés** (5,9 % des buts ; réel nettement plus, à sourcer), les buts remonteront : la cible du jeu courant est donc plus basse que 2-3,5, environ 2 buts par match.
- **Datation** : l'excès de frappes de loin était déjà relevé avant le 09j (repère R3, ticket 18e : 390 des 656 tirs cadrés jugés partaient de plus de 18 m) ; le saut principal du nombre de buts vient du `09j` (ligne haute avec ballon : 4,35 → 6,8 buts sur 20 matchs, section du ticket) ; 3,62 au 07d (13/11), 4,72 au 21c1 (16/11), 5,06 au 28a (21/11).

**Correction validée par le propriétaire le 21/11/2026 (« ok avec tes propositions »)** : (1) nouveau ticket `v2-realisme/18m`, sélection des frappes de loin (cibles indicatives : au plus 5 tirs hors surface par équipe, au plus 15 % des buts hors surface) ; (2) `10f` et `10g` avancés (défense de la surface) plutôt qu'une baisse du modèle de chance ; (3) ce ticket clos comme diagnostic, aucune constante changée. S'y ajoute, à la suite de la remarque du propriétaire sur le jeu axial, le ticket `v2-realisme/25i` (dédoublement du latéral), orphelin depuis le `v2-collectif/14`.

## 57. Sélection des frappes de loin (ticket v2-realisme/18m, 50 matchs appariés, 21/11/2026)

Règle : hors de la surface et hors coup de pied arrêté, la frappe doit valoir, aux yeux du porteur, au moins `decision.LONG_SHOT_MARGIN` de plus que la meilleure option pour continuer (monnaie commune, points de chance de but) ; le meilleur choix factuel (`best`, `gap`) se juge avec la même règle. Mesure préalable (`.scratch/v2-realisme/mesures/18m-marges.py`, 8 matchs, `18m-marges-8.json`) : frappe hors surface choisie à une valeur médiane de 0,059 contre 0,040 pour la meilleure autre option, 27 % des frappes choisies alors qu'une autre option valait plus (perception). Série : `PYTHONPATH=. PYTHONHASHSEED=0 uv run python .scratch/v2-realisme/mesures/18m-serie.py 50 4 <avant|après> <sortie.json>` (mêmes graines et affiches que le banc ; « avant » = marge nulle, identique au moteur d'avant le ticket : 20,55 tirs par équipe, 5,06 buts, 12,86 tirs hors surface, comme la section 56), synthèse `18m-synthese.py` → `18m-serie-50-synthese-003.txt` (premier essai à 0,03) et `-005.txt` (valeur retenue, 0,05, choix du propriétaire). Écarts appariés : moyenne ± demi-intervalle à 95 %.

| Par équipe (tirs) ou par match | Avant | 0,03 | **0,05** | Écart à 0,05 | Réel (R1 à R3) |
|---|---|---|---|---|---|
| Tirs hors surface | 12,86 | 7,04 | **4,59** | − 8,27 ± 0,87 | environ 4,1 |
| Part des tirs hors surface | 62,6 % | 40,6 % | **28,9 %** | | 31,7 % |
| Tirs dans la surface | 7,69 | 10,31 | 11,28 | + 3,59 ± 0,91 | environ 8,9 |
| Tirs | 20,55 | 17,35 | 15,87 | − 4,68 ± 1,15 | environ 13,1 |
| Conversion hors surface | 7,5 % | 9,7 % | **13,3 %** | | 4,2 % |
| Conversion dans la surface | 20,4 % | 18,5 % | 16,1 % | | 14,7 % |
| Buts hors surface, par match (part) | 1,92 (37,9 %) | 1,36 (26,3 %) | **1,22 (25,1 %)** | − 0,70 ± 0,61 | environ 0,3 (11,7 %) |
| Buts, par match | 5,06 | 5,18 | **4,86** | − 0,20 ± 0,96 | environ 2,7 |
| xG neutre, par match (hors surface) | 4,88 (1,95) | 5,07 (1,52) | 5,17 (1,22) | + 0,29 ± 0,40 | |
| Passes, par match | 1 227 | 1 277 | 1 297 | + 70 ± 22 | |
| Pertes de balle, par match | 218 | 229 | 230 | + 12 ± 7 | |
| Buts sur récupération en 15 s au plus, par match | 0,90 | 1,04 | 1,00 | | |

Profil Long Shots (part des tirs hors surface ; conversion), avant → 0,05 : 70 et plus 22,2 % ; 7,0 % → 35,5 % ; 11,0 % · 55-69 63,1 % ; 7,9 % → 55,8 % ; 13,7 % · 40-54 13,5 % ; 6,9 % → 8,3 % ; 21,1 % (0,38 tir par équipe, effectif faible) · moins de 40 1,2 % → 0,4 %. Origine des buts à 0,05 : récupération 66,3 %, erreur adverse 11,5 %, coup de pied arrêté 8,6 %, jeu placé 8,2 %.

**Lecture.**
- **Volume et part des frappes de loin au niveau réel** (4,59 par équipe, 28,9 %) : cible du ticket atteinte (au plus 5).
- **Part des buts hors surface encore haute (25 %, cible 15 %)** : les frappes gardées sont les meilleures (ligne libre, peu de gêne) et convertissent à 13,3 %, plus de trois fois le réel (4,2 %). La décision n'est plus en cause ; ce sont les situations de frappe trop faciles hors surface (personne ne ferme la ligne de tir ni ne presse le tireur à 20 m) : relève de la défense de la surface et de ses abords (`10f`, `10g`).
- **Les buts ne baissent pas** (− 0,20 ± 0,96) : les frappes perdues deviennent des tirs dans la surface (+ 3,6 par équipe), toujours convertis au-dessus du réel (16,1 % contre 14,7 %). L'excès de buts (environ + 2 par match) relève maintenant de la défense de la surface (`10f`, `10g`) et de la défense préventive (`09g`).
- **Un peu plus de passes et de pertes** (+ 70 et + 12 par match) : le jeu continue au lieu de finir sur une frappe ; buts sur récupération rapide stables (1,00 contre 0,90, dans le bruit). Réserve de l'expert au 18l (transitions) : pas de hausse mesurable ici, `09g` toujours à faire.
- **Profil Long Shots dans le bon sens** : les meilleurs frappeurs prennent une plus grande part des frappes de loin (22 % → 36 %).

## 58. Zones de la surface (ticket v2-realisme/10f, 50 matchs appariés, 21/11/2026)

Règle : ballon (ou point de réception) dans un couloir extérieur du dernier tiers défendu (35 m ou moins de la ligne, hors largeur de surface) : les défenseurs libres de leur camp, après presseur, couverture, marqueurs et compensations, tiennent premier poteau (4 m, 3 m côté ballon), point de penalty (11 m), second poteau (5 m, 4 m côté opposé), retrait (13 m, 6 m côté ballon), dans cet ordre (`defense.BOX_ZONES`, rôle `zone de surface`) ; les poteaux seulement ballon à 20 m ou moins (`POST_ZONES_MAX_M`, réserve A1 de l'expert) ; une zone active le reste jusqu'à 2 m au-delà de ses seuils (`ZONE_HOLD_MARGIN_M`, réserve A2). Diagnostic préalable (4 matchs, avant le code) : ballon dans cette situation 3,0 % du temps de possession, 1 tir sur 116 dans les 10 s qui suivent, 0,49 défenseur de champ dans la surface. Série : `PYTHONPATH=. PYTHONHASHSEED=0 uv run python .scratch/v2-realisme/mesures/10f-serie.py 50 4 <avant|après> <sortie.json>` (« avant » : `BOX_ZONES` vide, identique au moteur du 18m : 15,87 tirs par équipe, 4,86 buts, comme la section 57), synthèse `10f-synthese.py` → `10f-serie-50-synthese.txt`. Zone tenue : défenseur de champ à 3 m ou moins de son point, aux instants où la règle la demande. Historique : premier essai, zones avant les compensations (retirait le milieu défensif du couloir d'un latéral monté, test `test_a_pressed_holder_still_threatens_the_empty_place`) ; second, zones après les compensations, poteaux jusqu'à 35 m (ligne de hors-jeu tirée à 4 m, réserve A1) ; version livrée ci-dessous.

| Ballon sur l'aile du dernier tiers | Avant | Après |
|---|---|---|
| Défenseurs de champ dans la surface | 0,50 | **1,43** |
| Profondeur de l'avant-dernier défenseur (ligne de hors-jeu) | 21,2 m | 16,5 m |
| Premier poteau tenu (ballon à 20 m ou moins) | 4,2 % | 43,8 % |
| Point de penalty tenu | 2,8 % | 33,0 % |
| Second poteau tenu (ballon à 20 m ou moins) | 4,9 % | 19,2 % |
| Retrait tenu | 5,3 % | 26,0 % |

| Par match (tirs : par équipe) | Avant | Après | Écart apparié |
|---|---|---|---|
| Instants de possession sur l'aile du dernier tiers | 121 | 111 | − 10 ± 9 |
| Tirs / buts dans les 10 s après un passage sur l'aile | 0,28 / 0,04 | 0,34 / 0,04 | + 0,06 ± 0,16 / 0,00 ± 0,08 |
| Tirs | 15,87 | 16,59 | + 0,72 ± 0,97 |
| Tirs dans / hors surface | 11,28 / 4,59 | 12,05 / 4,54 | + 0,77 ± 0,89 / − 0,05 ± 0,57 |
| Buts | 4,86 | 5,42 | + 0,56 ± 0,89 |
| Buts dans la surface | 3,64 | 4,24 | + 0,60 ± 0,76 |
| Buts moins xG neutre | | | + 0,27 ± 0,77 |
| xG neutre | 5,17 | 5,46 | + 0,29 ± 0,44 |
| Hors-jeu | 4,42 | 3,82 | − 0,60 ± 0,77 |
| Passes / pertes | 1 297 / 230 | 1 293 / 232 | − 4 ± 16 / + 2 ± 6 |
| Conversion dans / hors surface | 16,1 % / 13,3 % | 17,6 % / 13,0 % | |

**Lecture.**
- **Les zones sont tenues** : la surface passe de 0,5 à 1,43 défenseur quand le ballon est sur l'aile ; chaque zone l'est 19 à 44 % des instants où la règle la demande (les passages sur l'aile sont brefs, les défenseurs y arrivent en courant). La ligne de hors-jeu à ces instants descend de 21,2 à 16,5 m, dans l'ordre de grandeur d'une ligne réelle avant un centre (12 à 18 m, estimation de l'expert), et non plus aux poteaux.
- **Aucun effet significatif sur les buts, les tirs ni les hors-jeu** : la situation reste rare (3 % du temps de possession ; 0,04 but par match dans les 10 s après un passage, avant comme après). Les buts montent dans les trois versions essayées (+ 0,54, + 0,82, + 0,56, intervalles qui touchent zéro ; versions non indépendantes, mêmes graines), avec des tirs dans la surface en légère hausse et une qualité moyenne de tir dans la surface inchangée (0,186 → 0,183) : à surveiller. Cause possible non démontrée : défenseurs aspirés dans la surface, hors de leur place quand le ballon revient dans l'axe. À mesurer au `10g` et au `10k`.
- L'effet attendu viendra avec le jeu sur les côtés (`25i`, dédoublement ; centres `v2-attributs-restants/01`) et le marquage dans la surface (`10g`).

## 59. Ligne de tir fermée par le presseur (ticket v2-realisme/10k, 20 matchs de diagnostic et 50 matchs appariés, 22/11/2026)

Règle : porteur à `defense.SHOT_LANE_RANGE_M` = 25 m ou moins du centre du but défendu, le presseur qui lit bien (Anticipation, courbe existante de la ligne de passe : 99 → 85 %, 55 → 65 %, 11 → 40 % ; un tirage par presseur et porteur, oublié à chaque changement de porteur) tourne vers la ligne de tir au lieu de la ligne de passe, sur le même arc (`SHADOW_M` = 1,5 m de corde au plus depuis son approche directe), à sa distance d'arrêt (Aggression). Sinon il garde sa lecture de passe. Aucune courbe nouvelle (pas de double comptage) ; une constante, 25 m (portée des frappes de loin gardées au 18m).

**Diagnostic avant le code** (`PYTHONPATH=. PYTHONHASHSEED=0 uv run python .scratch/v2-realisme/mesures/10k-diag.py 20 4 10k-diag-20.json`, état exact du moteur à chaque tir lu sur la pile d'appel, rien ne change au jeu ; synthèse `10k-diag-synthese.py` → `10k-diag-20-synthese.txt`). Tirs de jeu à 16-25 m hors surface : 3,98 par équipe, 97 % dans l'axe, conversion 11,9 %, xG neutre 0,128. Presseur à 5 m ou moins dans 90 % des tirs (médiane 1,53 m) : **le tireur n'est pas libre**. Mais la ligne tireur-centre du but n'est couverte (défenseur à 1 m ou moins) que dans 21 % des tirs, le triangle tireur-poteaux est vide dans 89 %, 9 % de contrés : `press_point` tournait toujours vers une ligne de passe.

**Série appariée** (`PYTHONPATH=. PYTHONHASHSEED=0 uv run python .scratch/v2-realisme/mesures/10k-serie.py 50 4 <avant|après> <sortie.json>` ; « avant » : `SHOT_LANE_RANGE_M` négatif, aucun tirage, identique au moteur du 10f : 5,42 buts, 16,59 tirs par équipe, comme la section 58 ; synthèse `10k-synthese.py` → `10k-serie-50-synthese.txt`). Écart apparié : moyenne [intervalle à 95 %].

| Par match (tirs : par équipe) | Avant | Après | Écart apparié |
|---|---|---|---|
| Buts | 5,42 | **4,34** | − 1,08 [− 1,81 ; − 0,35] |
| Buts dans / hors surface | 4,24 / 1,10 | 3,54 / 0,78 | − 0,70 [− 1,36 ; − 0,04] / − 0,32 [− 0,67 ; + 0,03] |
| Tirs | 16,59 | 15,20 | − 1,39 [− 2,23 ; − 0,55] |
| Tirs dans / hors surface | 12,05 / 4,28 | 11,69 / 3,32 | − 0,36 [− 1,18 ; + 0,46] / − 0,96 [− 1,43 ; − 0,49] |
| Contrés, dans / hors surface (poolé) | 16,9 % / 6,3 % | **28,4 % / 9,6 %** | + 11,6 [+ 8,1 ; + 15,1] / + 5,4 [+ 0,8 ; + 10,0] points (moyenne par match) |
| Ligne de tir couverte, tirs à 16-25 m / dans la surface | 20,9 % / 42,5 % | 30,6 % / 63,4 % | + 9,7 [+ 3,4 ; + 16,0] / + 20,8 [+ 16,5 ; + 25,2] points |
| Conversion dans / hors surface (poolé) | 17,6 % / 12,9 % | 15,1 % / 11,7 % | dans le bruit par match |
| xG neutre moyen des tirs à 16-25 m | 0,128 | 0,126 | − 0,002 [− 0,011 ; + 0,008] |
| Passes / pertes | 1 293 / 232 | 1 301 / 228 | + 8 [− 7 ; + 24] / − 4 [− 10 ; + 3] |

Déterminisme : matchs 0 et 1 rejoués, mêmes scores, mêmes tirs, mêmes passes.

**Lecture.**
- **Les buts baissent nettement** (− 1,08) par les contres : 14,0 % des tirs contrés au total → 24,2 %, dans le repère réel (20 à 28 %, section 22). Moins de tirs hors surface (3,32 par équipe, repère environ 4,1 : désormais un peu en dessous) : un tir dont la ligne est fermée vaut moins pour le porteur, qui joue autrement (passes stables).
- **La conversion d'un tir non contré reste trop haute** : 11,7 % hors surface (réel 4,2 %), 15,1 % dans la surface (réel 14,7 % penaltys compris). Cause hors placement : tireur et gardien neutres, gardien bien placé, sans défenseur, la résolution physique donne 0,336 à 11 m, 0,204 à 16 m, 0,118 à 20 m, 0,059 à 25 m face au but contre 0,155, 0,088, 0,059, 0,035 dans la table cible (`shooting._XG_LOGIT`) ; cadrage plausible (44 % à 20 m), gardien trop court (52 % des cadrés arrêtés à 11 m, 73 % à 20 m). Ticket `v2-realisme/05l`.
- Buts encore au-dessus du réel (4,34 contre environ 2,7).

## 60. Estimateur du contre pour un défenseur en course (ticket v2-realisme/05j, scènes, 22/11/2026)

Scène du ticket (`scripts/shot_calibration.py`, tir à 16 m dans l'axe, défenseur à 7 m de la ligne, 2 m de l'axe, 4 m/s en travers ; 1 500 tirs par graine, intervalle de Wilson à 95 %).

**Cause de l'écart relevé au 18e : le banc, pas l'estimateur.** La scène avance les défenseurs d'un pas (0,1 s) avant de résoudre le tir, mais évaluait la chance avec leur place de départ : le défenseur était jugé 0,4 m plus haut qu'au moment de la frappe. Évalué à l'instant de la frappe, l'estimateur existant (`shooting._block_covers`, place à l'arrivée du ballon, portée prise sur la ligne joueur-tireur) tombe dans l'intervalle de l'observé pour les graines 5 à 9, contre et but, à `BLOCK_CHANCE` 0,6 (contre évalué 0,268, observé 0,260 à 0,289) et 0,75 (0,335, observé 0,321 à 0,349).

**Couverture en mouvement relatif essayée puis écartée.** Bords de l'angle couvert calculés dans le repère du défenseur (vitesse relative du ballon V·u(θ) − v, dichotomie) : sur cinq scènes plus dures (défenseur à 3 à 10 m du tireur, 4 à 7 m/s, trois graines), elle et l'estimateur existant sont tous deux dans l'intervalle, à 0,007 au plus l'un de l'autre. Gain non mesurable, calcul en plus à chaque décision : non retenue.

**Moteur inchangé** (seul le banc de scènes change) : aucun effet sur les matchs ni sur le temps de calcul. `BLOCK_CHANCE` gardée à 0,6 : après le `10k`, 24,2 % des tirs sont contrés, dans le repère (20 à 28 %) ; le déséquilibre restant (28,4 % dans la surface, 9,6 % hors surface, contre environ 36 % hors surface dans le réel, échantillon de 372 tirs de Premier League relevé par ESPN) est une question de placement, qu'une hausse uniforme de `BLOCK_CHANCE` aggraverait dans la surface.

## 61. Chance d'un tir propre, plongeon du gardien et visée (ticket v2-realisme/05l, 20 matchs capturés, scènes et 5 séries de 50 matchs appariés, 22/11/2026)

Repères réels : part des cadrés arrêtés environ 60 % dans la surface et 85 % hors surface (soccerment, indicatif) ; hors surface, environ 28 % de cadrés et 36 % de contrés (ESPN, 372 tirs de Premier League) ; conversion 14,7 % dans la surface (penaltys compris), 4,2 % hors surface (Opta, 2024-25).

**Diagnostic.** Tireur et gardien neutres, gardien bien placé, sans défenseur : 0,336 à 11 m, 0,204 à 16 m, 0,118 à 20 m face au but, contre 0,155, 0,088, 0,059 dans la table cible (`shooting._XG_LOGIT`). Rejeu des 596 tirs de 20 matchs du banc (état complet capturé à chaque tir, `.scratch/v2-realisme/mesures/05l-capture.py`, lois de la résolution, `05l-rejeu.py`) : cadrage juste (43,5 % des tirs non contrés cadrés hors surface, réel environ 44 %), gardien juste dans la surface (57 % d'arrêts), trop faible de loin (64 %, repère 85 %). Seule la vitesse du plongeon joue ; ni la portée maximale (2,8 m) ni la réaction (0,30 s).

**Mécanisme manquant révélé : la visée.** Plongeon seul à 6 m/s : le tireur visant toujours le centre, un tireur précis tirait davantage sur le gardien (Finishing 95 < 60 face au but). Trois versions mesurées :
- visée choisie parmi centre et intérieur des poteaux selon la place du gardien (information parfaite) : sur 50 matchs, 5,02 buts (+ 0,54), gardien à 49 % d'arrêts dans la surface et 33 % hors surface : le porteur ne frappe que lorsqu'il exploite un gardien mal placé (effet de sélection invisible au rejeu hors ligne). Écartée ;
- **retenue** : un côté du but tiré à pile ou face, `AIM_INSIDE_POST_M` = 2,5 m à l'intérieur du poteau (1,16 m du centre), le tireur ne lit pas le gardien (lecture réservée au 03l) ; décision et xG prennent l'espérance des deux côtés. Grille (distance au poteau 1 à 2,5 m x plongeon 3 à 6 m/s, `05l-grille-cote.py`) : note toujours croissante (6 positions), 2,5 m et 6 m/s donnent 61,6 % et 82,6 % d'arrêts hors ligne.

**Marge des frappes de loin (18m).** Avec une frappe à sa vraie valeur, la marge de 0,05 étouffe les frappes de loin. Séries de 50 matchs appariés avec le moteur final : marge 0,05 → 0,55 tir hors surface par équipe ; 0,02 → 1,17 ; **0 → 2,64** (repère environ 4,1). Marge ramenée à 0.

**Série appariée retenue** (`PYTHONPATH=. PYTHONHASHSEED=0 uv run python .scratch/v2-realisme/mesures/05l-serie.py 50 4 <avant|après> <sortie.json> [marge]` ; avant : plongeon 3 m/s, visée au centre, marge 0,05 = moteur du 05j ; après : moteur final ; synthèse `05l-serie-50-synthese.txt`).

| Par match (tirs : par équipe) | Avant | Après | Écart apparié |
|---|---|---|---|
| Buts | 4,48 | 4,20 | − 0,28 [− 1,09 ; + 0,53] |
| Buts hors / dans la surface | 0,82 / 3,64 | **0,40** / 3,74 | − 0,42 [− 0,71 ; − 0,13] / + 0,10 [− 0,65 ; + 0,85] |
| Tirs / hors surface | 15,33 / 3,32 | 14,63 / 2,64 | − 0,70 [− 1,58 ; + 0,18] / − 0,68 [− 1,15 ; − 0,22] |
| Conversion hors / dans la surface (poolé) | 12,3 % / 15,4 % | **7,6 %** / 15,9 % | |
| Cadrés hors / dans la surface | 36,7 % / 34,4 % | 28,4 % / 37,8 % | (réel 28 % / environ 38 %) |
| Cadrés arrêtés hors / dans la surface | 66,4 % / 55,3 % | 73,3 % / 58,1 % | (repères 85 % / 60 %) |
| Contrés hors / dans la surface (poolé) | 9,9 % / 28,6 % | 15,9 % / 25,5 % | |
| Passes / pertes | 1 302 / 229 | 1 305 / 232 | + 3 [− 18 ; + 25] / + 3 [− 3 ; + 9] |

Scènes neutres (`05l-scenes-finales.txt`) : 16 m 0,095 (table 0,088), 20 m 0,061 (0,059) face au but ; 11 m 0,311 (0,155) et 25-30 m 0,05 (0,02 à 0,035) restent au-dessus (portée plafonnée à 2,8 m de loin ; de près, gardien à 1 m de sa ligne dans la scène). Estimateur contre trajectoire : à 5 % près (tolérance des tests, `tests/test_v2engine_chance_tir.py`). Déterminisme : matchs 0 et 1 rejoués, mêmes empreintes.

**Lecture.** Hors surface, la conversion baisse de 12,3 à 7,6 % et les buts de loin de moitié (− 0,42, significatif) ; cadrage par zone au niveau réel. Les buts au total ne baissent pas significativement (4,20, réel environ 2,7) : l'excès est désormais **dans la surface**, par le volume (11,8 tirs par équipe, réel environ 8,5) plus que par la conversion (15,9 %, réel environ 13 % hors penaltys). Pistes : volume de tirs dans la surface (défense de surface `10g`, `22c`), gardien de près (`03l`, `03f`).

## 62. Marquage dans la surface : homme ou zone (ticket v2-realisme/10g, 8 matchs, 22/11/2026)

Commande : `PYTHONPATH=. PYTHONHASHSEED=0 uv run python .scratch/v2-realisme/mesures/10g-diag.py 8 4 10g-diag-8.json` (à chaque passe de jeu décidée vers un receveur dans la surface adverse, état de la défense lu sur la pile d'appel ; rien ne change au jeu), synthèse `10g-diag-8-synthese.txt`. Moteur du 05l.

| À la passe vers la surface (143 passes, 8,9 par équipe et par match) | Valeur |
|---|---|
| Receveur marqué (rôle `marquage` sur lui) | 99 % |
| Attaquants dans la surface / dont marqués | 1,45 / 100 % |
| Attaquants à 2 m ou moins d'un défenseur | 31 % |
| Plus proche défenseur du receveur | médiane 2,98 m ; 2 m ou moins 29 % ; plus de 4 m 29 % |
| Défenseurs de champ dans la surface | 4,00 (marquage 1,42 ; aucun rôle 0,96 ; couverture 0,59 ; zone 0,57 ; presseur 0,41) |

**Lecture.** Aucun attaquant n'est laissé libre : le marqueur est choisi à chaque pas, le libre le plus proche de l'attaquant, avant les zones de la surface (10f) ; un défenseur de zone prend donc déjà l'attaquant qui entre dans sa zone et le rend quand il en sort (comportement figé par `tests/test_v2engine_marquage_surface.py`). Rien à construire au 10g. L'écart à regarder n'est pas l'attribution mais la distance : le marqueur se tient à sa distance de marquage (Marking : 99 → 1 m, 55 → 2,5 m, 11 → 4 m, courbe validée au `v2-collectif/07`), à 3 m en médiane au moment de la passe ; l'excès de tirs dans la surface (12,1 par équipe sur ces matchs, réel environ 8,5) est à chercher au `v2-collectif/22c` (volume de passes dans la surface, distance de marquage près du but), sans toucher la courbe ici.


## 63. Distribution des résultats selon l'écart de niveau (ticket v2-realisme/27d, 3 × 100 matchs, 22/11/2026)

Commande : `PYTHONHASHSEED=0 uv run python -m scripts.v2_resultats 100 --niveaux egal --processus 4 --json .scratch/v2-realisme/mesures/27d-egal.json` (puis `moyen`, `gros`) ; repères du marché : `uv run python -m scripts.v2_resultats --cotes .scratch/v2-realisme/mesures/27d-cotes-F1-2627.csv`. Moteur du 10g (`335e8a3`), aucun code moteur modifié. **Mesure seulement, aucun réglage : les écarts vont au `v2-collectif/22c`.**

**Plan d'expérience (validé par le propriétaire le 22/11/2026).** Note d'équipe : moyenne de la note du joueur (« Moyenne FM ») sur le onze de `pick_best_formation` ; hypothèse du propriétaire : ces notes reflètent la valeur réelle des équipes. Clubs de Ligue 1 (84,0 pour Paris SG à 58,8 pour Le Mans). Niveaux d'écart : égal (moins de 1,5 ; 23 affiches), moyen (4 à 7 ; 29), gros (10 et plus ; 38). Le match k d'un niveau joue l'affiche k // 2, camps inversés quand k est impair ; graine `20260923 + 30 000 / 31 000 / 32 000 + k` (hors de la réserve de validation du 18b). Le V2 ne modélise pas d'avantage du terrain (« home » ne fixe que le camp défendu, coup d'envoi tiré au sort) : les repères l'excluent. Intervalles de Wilson à 95 % (± 8 à 10 points sur 100 matchs).

**Repères réels (indicateurs, pas objectifs).** Marché : cotes de clôture moyennes (AvgC) de la Ligue 1 2026/27 (football-data.co.uk, 90 matchs du 21/08 au 08/11/2026, mêmes 18 clubs), marge retirée par normalisation, moyennes calculées à part favori à domicile et favori à l'extérieur puis à poids égaux (avantage du terrain neutralisé). Nuls à terrain neutre, équipes égales : 27,1 % (modèle Glicko calé sur la Premier League, arXiv 2611.15378, table 10) ; tous matchs : 25 à 27 % (10 saisons, 10 ligues). Équipe menée d'un but à la 70e qui ne perd pas : **non trouvé** (le plus proche : 17 % des équipes ayant mené d'un but, à n'importe quel moment, perdent ; Premier League, Sky Sports).

| Niveau (écart moyen de note : moteur / marché) | Favori gagne | Nul | Outsider gagne | Buts par match (favori / outsider) | Nuls attendus par Poisson au nombre de buts mesuré |
|---|---|---|---|---|---|
| Égal (0,7 / 0,7), moteur | 41 % [32 ; 51] | 21 % [14 ; 30] | 38 % [29 ; 48] | 3,94 (2,04 / 1,90) | 20,8 % |
| Égal, marché (13 matchs) | 35 % | 27 % | 39 % | — | — |
| Moyen (5,3 / 5,4), moteur | 58 % [48 ; 67] | 17 % [11 ; 26] | 25 % [18 ; 34] | 4,15 (2,57 / 1,58) | 18,3 % |
| Moyen, marché (17 matchs) | 50 % | 25 % | 26 % | — | — |
| Gros (13,8 / 14,9), moteur | **81 % [72 ; 88]** | **7 % [3 ; 14]** | 12 % [7 ; 20] | 5,34 (4,17 / 1,17) | 7,8 % |
| Gros, marché (20 matchs) | 62 % | 20 % | 17 % | — | — |

Résultats réels de ces 50 matchs (indicatifs, échantillon court ; favori, nul, outsider) : égal 7 / 2 / 4, moyen 11 / 3 / 3, gros 13 / 7 / 0.

| Équipe menée d'un but à la 70e qui ne perd pas | Moteur |
|---|---|
| Égal | 21 % (7 sur 33) [11 ; 38] |
| Moyen | 22 % (7 sur 32) [11 ; 39] |
| Gros | 15 % (4 sur 26) [6 ; 34] |

Écart de buts favori moins outsider, gros écart : 3 buts ou plus dans 56 matchs sur 100 (dont 6 buts ou plus dans 21). Équipes égales : 3 buts ou plus d'écart, dans un sens ou l'autre, dans 25 matchs sur 100.

**Lecture.**
- Le niveau compte, dans le bon ordre : le favori passe de 41 % à 58 % puis 81 %, l'outsider de 38 % à 25 % puis 12 %. Pas de défaut « les écarts de niveau ne comptent pas ».
- Équipes égales et écart moyen : aucun écart significatif au marché (ses parts tombent dans les intervalles du moteur).
- **Gros écart : trop peu d'incertitude.** Le favori gagne 81 % des matchs contre 62 % au marché et les nuls tombent à 7 % contre 20 %, deux écarts hors de l'intervalle. Le marché porte pourtant sur un écart de note plus grand (14,9 contre 13,8) : l'écart n'est pas un effet de composition. Le favori marque 4,17 buts par match.
- Les nuls suivent partout le tirage de Poisson au nombre de buts mesuré (20,8 / 18,3 / 7,8 % attendus, 21 / 17 / 7 % mesurés) : le déficit de nuls vient du volume de buts (3,9 à 5,3 par match, réel environ 2,7, où Poisson donne 25,8 %), pas d'un défaut propre à l'issue. Au gros écart s'ajoute l'écrasement de l'outsider (buts du favori 3,6 fois ceux de l'outsider).
- Retour d'une équipe menée d'un but à la 70e : 15 à 22 %, sans repère réel ; à remesurer au 22c.

**Pour le `v2-collectif/22c`.** Ramener les buts vers 2-3,5 par match devrait relever les nuls d'eux-mêmes ; vérifier ensuite que le favori du gros écart redescend vers 62 % (marché) sans que l'écart moyen perde son gradient. Relancer cette série (3 × 100 matchs, environ 3 h machine sur 4 processus) juste avant et après la calibration : les chiffres ci-dessus ne servent pas de base au 22c.

**Mémoire.** Un processus neuf par match (`max_tasks_per_child=1`) : le cache sans borne de `v2engine.movement._lerp` grossit d'environ 200 Mo par match dans un même processus (336 836 entrées en 30 min de jeu ; 449, 599 puis 872 Mo de pic après 1, 2, 3 matchs). Une première série de 25 matchs par processus a été tuée par manque de mémoire (3,5 Go). Correction du moteur hors de ce ticket (tâche proposée au propriétaire). `scripts/bench_series.py` enchaîne les matchs dans les mêmes processus : à surveiller sur les longues séries.

Temps machine : 114 s par match sur 4 processus, environ 55 min par niveau. Déterminisme : deux matchs rejoués identiques à la série (empreintes égal `cd181bad…`, moyen `b56ce8e7…`, gros `3923929f…`).

## Sections 64 à 81 : mesures de la branche fusionnée (29/11/2026)

Les sections 64 à 81 ont été écrites sur la branche `claude/festive-bohr-1khrhb` (22-24/11/2026 : gardien, centre, jeu aérien, modèle de hauteur abandonné). À la fusion (`fusion-sur-main/01a`), la base a gardé son propre modèle ; ces sections sont conservées dans `.scratch/fusion-sur-main/branche-carte-et-indicateurs.patch` et seront reprises, remesurées sur la base, par les tickets de report `fusion-sur-main/02` à `04`. Les tickets de la branche qui citent « § 64 » à « § 81 » renvoient à ce patch. **La numérotation des nouvelles sections reprend à 82.**

## 82. Arrêt du gardien reporté sur la base : élan, Reflexes, One on Ones, Handling (ticket fusion-sur-main/02a, 50 matchs appariés, 29/11/2026)

Report des tickets `v2-realisme/03f`, `v2-attributs-restants/03b1` et `03b2` (mécanismes et mesures d'origine : sections 64, 65 et 66 du patch `.scratch/fusion-sur-main/branche-carte-et-indicateurs.patch`) sur le moteur de la base, qui a depuis la hauteur des tirs et les mains du gardien (`v2-hauteur-ballon/02a2`, `03b`) et la loi de freinage (`v2-realisme/14a1` à `14a2b`). Un seul calcul de l'arrêt : l'écart pris depuis les appuis du gardien à la frappe et son élan (03f), sa réaction selon Reflexes et sa portée debout en face-à-face selon One on Ones (03b1), le plafond de ses mains (base), puis la part captée selon Handling et la prise relâchée (03b2). Constantes de la branche inchangées.

**Série appariée** (`PYTHONHASHSEED=0 uv run python -m scripts.bench_series 50 --processus 4`, comparaison `--comparer` ; avant : base `4178d8c` ; après : base + report).

| Par match | Avant | Après | Écart apparié |
|---|---|---|---|
| Buts | 4,58 | 4,72 | + 0,14 [− 0,66 ; + 0,94] |
| Tirs par équipe | 14,51 | 14,69 | + 0,18 [− 0,88 ; + 1,24] |
| Arrêts | 6,36 | 5,96 | − 0,40 [− 1,34 ; + 0,54] |
| Arrêts captés / repoussés / claqués | 61,6 / 23,9 / 14,5 % | 53,7 / 29,9 / 16,4 % | captés − 9,0 pts [− 17,5 ; − 0,6], repoussés + 6,7 pts [+ 0,3 ; + 13,0] |
| Corners | 4,04 | 4,36 | + 0,32 [− 0,42 ; + 1,06] |
| xG après frappe moins buts (cadrés jugés) | − 0,01 | − 0,54 | − 0,52 [− 0,83 ; − 0,21] |

**Lecture.** La répartition des arrêts suit Handling (gardiens de la base autour de 60), les prises relâchées, comptées « repoussées », et, pour une part notable (environ 5 points sur 9, calcul de l'expert à la clôture), la difficulté de l'arrêt qui monte avec la chance du tir depuis que les notes du gardien n'y entrent plus (retrait de la dérogation A8 de `shot_probability`) : même sens qu'au `03b2` sur la branche (captés 53,0 → 49,1 %, repoussés 32,1 → 32,6 % dont relâchés). Buts, tirs, arrêts et corners restent dans le bruit. **Écart nouveau, visible sur la base seulement** (l'indicateur n'existait pas sur la branche) : l'xG après frappe, calé sur le gardien moyen (Reflexes et One on Ones à 75, médiane des gardiens de Ligue 1), sous-estime les buts de 0,54 par match ; les gardiens réels ont une moyenne plus basse (71,6 au relevé du `03b1`) et l'effet n'est pas symétrique. Décision du propriétaire à prendre (calibration `v2-collectif/22c` ou note de référence du gardien moyen). Ballon relâché : avec la loi de freinage de la base, il s'arrête à 0,3 à 1,6 m du gardien (1 à 2 m/s), au lieu de 1 à 3 m visés au `03b2` ; `FUMBLE_SPEED_MPS` relevé à 1,6 à 2,7 m/s au `fusion-sur-main/02b` (décision du propriétaire du 29/11/2026) : arrêt à 1,04 à 2,83 m.

## 83. Sorties et relances du gardien reportées sur la base : Rushing Out, Eccentricity, Kicking, Throwing (ticket fusion-sur-main/02b, 50 matchs appariés, 29/11/2026)

Report des tickets `v2-attributs-restants/03b3a`, `03b3b`, `03c1` et `03c2` (mécanismes et mesures d'origine, séries forcées comprises : sections 67 à 70 du patch `.scratch/fusion-sur-main/branche-carte-et-indicateurs.patch`) sur la base après le `fusion-sur-main/02a`. Constantes de la branche inchangées. Kicking : la vitesse de frappe plafond reste celle de la branche (30 m/s à 60, 0,1 m/s par point, 26,5 à 34 m/s) ; la portée suit la loi de freinage de la base : 72 m à 35, 77,5 m à 60, 82 m à 80, 86 m à 99 (52,9 à 65,4 m sous le frottement de la branche). Ballon relâché (réserve A2 du `02a`, décision du propriétaire) : `FUMBLE_SPEED_MPS` relevé de 1 à 2 m/s à 1,6 à 2,7 m/s, arrêt à 1,04 à 2,83 m du gardien.

**Série appariée** (`bench_series 50 --processus 4`, `--comparer` ; avant : série après le `02a`).

| Par match | Avant | Après | Écart apparié |
|---|---|---|---|
| Buts | 4,72 | 4,02 | − 0,70 [− 1,54 ; + 0,14] |
| Tirs par équipe | 14,69 | 14,10 | − 0,59 [− 1,85 ; + 0,67] |
| Arrêts | 5,96 | 6,18 | + 0,22 [− 0,71 ; + 1,15] |
| Sorties du gardien | 2,40 | 3,32 | + 0,92 [+ 0,13 ; + 1,71] |
| Distance moyenne du gardien à son but | | | + 0,48 m [+ 0,30 ; + 0,65] |
| Sorties de but jouées long | 62,5 % | 58,8 % | − 5,4 pts [− 11,1 ; + 0,3] |

**Lecture.** Le gardien sort plus souvent et se tient plus haut (Rushing Out, Eccentricity), même sens que sur la branche (sorties + 46 % de Rushing Out 25 à 90, § 67 du patch). La baisse des buts reste dans le bruit (l'intervalle contient 0) ; sur la branche, les séries réelles des quatre tickets montraient au contraire de légères hausses (+ 0,10 à + 0,20) : à surveiller au `22c`. Les séries forcées de la branche (notes fixées à 25 / 55 / 90, etc.) ne sont pas rejouées : l'effet de chaque note reste prouvé par les scènes de test reprises ; la série appariée vérifie l'équilibre du match.

**Mesures en match complémentaires** (demandées par l'expert à la clôture du `02b`, reportées au `fusion-sur-main/03`, réserve A3 acceptée ; scripts de la branche `03b3b-serie.py` et `03c-serie.py`, 50 matchs, état du `02b`, mêmes matchs que la série « après » : 4,02 buts par match).

| Indicateur (par gardien et par match) | Base, après le `02b` | Branche (§ 68 à 70 du patch) |
|---|---|---|
| Sorties inattendues (Eccentricity) | 0,120 ; 0 sous 41, 0,286 de 41 à 59, 0,148 à 60 et plus ; 1 ballon gagné sur 12, 1 but encaissé dans les 15 s | 0,18 ; 1 sur 18 ; 2 buts |
| Lancers à la main (Throwing) | 1,27 ; 10,8 m (90e centile 16,5) ; 95,2 % gardés | 1,22 ; 10,5 m (17,0) ; 97,5 % |
| Longs ballons au pied (Kicking) | 4,28 ; 31,0 m (90e centile 46,8) ; 81,0 % gardés | 4,36 ; 41,4 m (53,9) ; 85,8 % |
| Sorties de but jouées long | 55,2 % | 57,7 % |

Les quatre attributs agissent en match sur la base. Les longs ballons du gardien y sont plus courts que sur la branche (réserve A2 du `02b`, acceptée : cause probable le modèle de hauteur de la base, non démontrée ; mesure « avant » sur `ec6cc03` prévue au `v2-realisme/15e` ou au `v2-collectif/22c`).

## 84. Le centre reporté sur la base : Crossing (ticket fusion-sur-main/03, 50 matchs appariés, 29/11/2026)

Report du ticket `v2-attributs-restants/01` (mécanisme et mesures d'origine : section 75 du patch `.scratch/fusion-sur-main/branche-carte-et-indicateurs.patch`) sur la base après le `fusion-sur-main/02b`. Mécanisme et constantes de la branche inchangés : centre envisagé dans la zone de centre vers chaque coéquipier de champ dans la surface, passe en l'air dont Crossing règle la précision et le dosage. Sur la base : vitesse et point visé par la loi de freinage (`possession.pass_launch`), vol par `_launch_aerial` (hauteur du `v2-hauteur-ballon/02a1`) ; le centre retombe sur le point visé, la relance longue garde son vol vers le receveur.

**Série appariée** (`bench_series 50 --processus 4`, `--comparer` ; avant : série après le `02b`).

| Indicateur | Avant | Après | Branche (§ 75 du patch) |
|---|---|---|---|
| Centres par équipe et par match | 0 | 1,50 | 1,54 |
| Centres réussis | | 51,3 % | 46,8 % (gardés par l'équipe du centreur) |
| Tirs nés d'un centre | 1,0 % | 2,2 % | 1,3 → 2,0 % |
| Réceptions contrôlées sur centre, par match | 13,4 | 15,7 | |
| Buts par match | 4,02 | 4,74 | 5,18 → 4,32 |
| Tirs par équipe | 14,10 | 14,61 | 15,6 → 14,6 |
| Passes réussies | 82,4 % | 82,4 % | 84,0 → 83,8 % |

Écarts appariés : réceptions sur centre + 2,3 [+ 0,9 ; + 3,7] (significatif) ; buts + 0,72 [− 0,11 ; + 1,55], tirs + 0,51 [− 0,63 ; + 1,65], possession − 0,15 s [− 0,63 ; + 0,34] : dans le bruit. 177 indicateurs significatifs sur 2 941 (environ 147 attendus par hasard).

**Lecture.** Le centre agit sur la base comme sur la branche : même fréquence (rare : 1,5 par équipe contre 15 à 20 en réalité, les attaquants n'attaquant pas la surface, chantier `v2-realisme/43`), réussite et part des tirs nés d'un centre du même ordre. Les buts remontent de 0,72 après la baisse de 0,70 du `02b` : deux écarts de signe opposé dans le bruit, à suivre au `22c`.

## 85. Qui attaque un ballon aérien : sélection au lancement (ticket fusion-sur-main/04a2, le 15a2 de main, 50 matchs appariés, 29/11/2026)

Règle de main (décision du propriétaire du 29/11/2026 ; constantes du 15a validées le 27/11/2026) : au lancement d'un ballon en l'air, au plus deux joueurs de champ éligibles par équipe au point d'attaque du 15a1 (sous la tête), marge 0 s, départage par le nom, receveur éligible toujours retenu, gardien et passeur exclus (le passeur, « à temps » à marge nulle au lancement, se figeait sur place : réserve A1 de l'expert, passage 1, corrigée) ; sélection tenue jusqu'au premier contact. Coéquipier retenu : rôle « ballon aérien » vers son point ; défenseur retenu : rôle « lecture » vers son point (sans devenir lecteur de passe). Le receveur garde sa tête si le ballon est disputé ou sur un centre dans la surface (centre du jeu compris, réserve A1 du `fusion-sur-main/03`). Mécanisme de la branche (recalcul à chaque instant, `v2-realisme/15a`, `15a4`, `15a3`, § 76 à 78 du patch) non repris.

**Séries appariées** (`bench_series 50 --processus 4`, `--comparer`). Matchs 0 à 49 : avant = série après le `fusion-sur-main/03`. Matchs 50 à 99 (`--debut 50`, vérification V1 de l'expert au passage 2) : avant = worktree de `826ffd3`. Les colonnes Avant / Après sont celles des matchs 0 à 49 ; pour les lignes touches, corners, buts et passes longues, l'écart est donné sur chaque série puis regroupé sur 100 matchs (moyenne des deux écarts, erreur type de chaque série = demi-largeur de l'intervalle / 1,96).

| Indicateur | Avant (0–49) | Après (0–49) | Écart apparié |
|---|---|---|---|
| Ballons aériens lancés par match | | 21,3 | |
| dont sorties de but / relances longues / corners / engagements / centres | | 7,3 / 5,5 / 3,2 / 2,9 / 2,4 | |
| Disputés (un défenseur au moins retenu) | | 87 % (engagements 10 %, autres 99 à 100 %) | |
| Joueurs retenus, équipe qui passe / qui défend (moyenne) ; receveur retenu | | 1,90 / 1,69 ; 99,3 % | |
| Passes longues réussies (plus de 32 m ; repère réel environ 50 %, § 04a1) | 69,2 % | 65,1 % | 0–49 : − 4,8 pts [− 7,6 ; − 2,1] ; 50–99 : − 3,8 pts [− 6,7 ; − 0,8] ; 100 matchs : − 4,3 ± 2,0 pts |
| Réceptions de la tête, par match | 1,9 | 14,1 | + 12,2 [+ 10,6 ; + 13,8] |
| Réceptions aériennes contrôlées (« centre »), par match | 15,7 | 12,3 | − 3,4 [− 4,6 ; − 2,2] |
| Centres réussis | 51,3 % | 35,0 % | − 7,8 pts [− 20,1 ; + 4,5] |
| Touches par match (repère réel ≈ 42) | 12,24 | 10,96 | 0–49 : − 1,28 [− 2,52 ; − 0,04] ; 50–99 : − 0,78 [− 1,93 ; + 0,37] ; **100 matchs : − 1,03 [− 1,87 ; − 0,19]** |
| Corners par match | 4,20 | 3,46 | 0–49 : − 0,74 [− 1,35 ; − 0,13] ; 50–99 : + 0,62 [− 0,11 ; + 1,35] ; 100 matchs : − 0,06 ± 0,48, bruit |
| Sorties de but par match | 10,90 | 11,96 | + 1,06 [− 0,05 ; + 2,17] |
| Buts par match | 4,74 | 4,04 | 0–49 : − 0,70 [− 1,58 ; + 0,18] ; 50–99 : − 0,60 [− 1,50 ; + 0,30] ; 100 matchs : − 0,65 [− 1,28 ; − 0,02] |
| Tirs par équipe | 14,61 | 14,49 | − 0,12 [− 0,99 ; + 0,75] |
| Passes réussies | 82,4 % | 82,4 % | + 0,04 pt [− 0,4 ; + 0,5] |

Indicateurs significatifs : 220 sur 2 919 (matchs 0 à 49) puis 149 sur 2 929 (matchs 50 à 99), environ 146 attendus par hasard : l'excès de la première série ne se reproduit pas ; hors indicateurs aériens, le changement n'agit pas au-delà du bruit.

**Touches par cause et réceptions aériennes** (réserves A1 du `04a1` et A3 du `15a1` ; script `.scratch/fusion-sur-main/mesures/04a1-touches.py`, instantané enregistré le plus proche de la réception (réserve A3 de l'expert au 04a2, passage 1), mêmes 12 matchs, avant `826ffd3` / après ; sorties `04a2-touches-avant.txt`, `04a2-touches-apres.txt`) : touches 12,42 → 9,50, après une passe 9,17 → 7,17, après un contre 1,17 → 0,58 ; réceptions aériennes contrôlées 15,6 → 12,3 par match ; adversaire le plus proche à la réception aérienne : médiane 1,68 → 1,71 m, moyenne 5,28 → 6,09 m, à moins de 2 m 58 → 53 %.

**Origine de la baisse des touches** (vérification V2 de l'expert au passage 2 ; script hors dépôt sur le modèle de `04a1-touches.py`, mêmes 12 matchs, avant `826ffd3` / après) : passes au sol (événements « passe » sans détail) 1 304 → 1 296 par match (écart-type par match environ 55), inchangées ; taux de sortie en touche par passe au sol 7,03 → 5,58 ‰ (écart-type par match environ 1,9 ; environ 1,9 erreur type, limite), surtout au tiers médian du passeur (6,58 → 5,33 par match ; défensif 0,83 → 0,50, offensif 1,75 → 1,33) ; touches liées à un ballon aérien : 0,17 de cause aérienne avant, 0 de cause aérienne et 0,50 dans les 4 s d'une sélection après ; corners : 5,00 → 3,33 sur ces 12 matchs, surtout après un contre (3,42 → 1,50), baisse que la série des matchs 50 à 99 ne reproduit pas.

**Lecture.** Le ballon aérien est disputé : deux joueurs par équipe environ, le receveur l'attaque de la tête (réceptions de la tête × 7). Le moteur se rapproche du réel sur les passes longues (− 4,3 points sur 100 matchs, vers 50 %) et sur les centres réussis (vers 20 à 25 %). Corners : bruit (− 0,74 puis + 0,62). Touches : baisse d'environ 1 par match sur 100 matchs (− 1,03 [− 1,87 ; − 0,19], environ − 8 %), qui éloigne le moteur du repère réel d'environ 42. Mécanisme : passes au sol en nombre inchangé (1 304 → 1 296), taux de sortie en touche par passe au sol 7,0 → 5,6 ‰ (limite), surtout au tiers médian (6,6 → 5,3) ; touches liées aux ballons aériens au plus 0,5 par match : l'hypothèse des défenseurs qui touchent les ballons aériens avant leur sortie est écartée ; cause indirecte non identifiée (piste non mesurée : placement après les phases aériennes), à reprendre au `22a` ou au `04b`. Écart accepté par le propriétaire le 30/11/2026 (« J'accepte, enquête au 22a/04b » ; réserve A1 du `04a1`, réserve A2 de l'expert au 04a2, passage 2). Buts : − 0,65 [− 1,28 ; − 0,02] sur 100 matchs, limite, vers le réel (environ 2,7) ; à suivre. La distance au défenseur à la réception aérienne bouge peu. Décomposition par origine livrée ici ; tranche touchée par cas et interceptions des ballons aériens : reportées au `04b` (duel aérien), réserve A2 de l'expert au passage 1.

## 86. Duel aérien loyal et retombée reportés sur la base (ticket fusion-sur-main/04b1, le 15b1 de la branche, 2 × 50 matchs appariés, 30/11/2026)

Mécanisme du § 79 de la branche (`v2-realisme/15b1`), réécrit sur `portee` (`v2engine/duel_aerien.py`) : quand le ballon en vol arrive à la tête d'un joueur et qu'un adversaire de champ à moins de 1 m l'atteint aussi (son plafond `portee.player_ceiling_m`), les deux se le disputent ; hauteur effective = taille + détente (85 % sans élan) ± 6 cm de placement au contact (Strength) ; gagnant tiré sur une courbe en S (0,18 m, de 10 à 90 %) ; retombée de 0,2 s pour le perdant et tout sauteur, contact perdu (12c, Balance) pour le perdant du contact. Constantes de la branche (24/11/2026) reprises ; règle de comptage : « Règle de la branche » (propriétaire, 30/11/2026), la détente de `portee` entre dans la hauteur effective sans bonus. Détente de la base (0,35 à 0,75 m) : le repère « 1,70 m (Jumping Reach 99) contre 1,95 m (50) » passe de 36 % (branche) à 43 %.

**Séries appariées** (`bench_series 50 --processus 4`, `--comparer`). Matchs 0 à 49 : avant = série après le `04a2` (`04a2-apres.json`). Matchs 50 à 99 (`--debut 50`) : avant = worktree de `0235fd5`. Écart regroupé sur 100 matchs : moyenne des deux écarts, erreur type de chaque série = demi-largeur de l'intervalle / 1,96 (méthode de l'expert au § 85).

| Indicateur | Matchs 0–49 | Matchs 50–99 | 100 matchs regroupés |
|---|---|---|---|
| Duels aériens par match (après) | 2,28 | 2,94 | 2,61 (branche : 7,56) |
| Gagnés par le plus grand (tailles différentes) | 67,3 % | 67,9 % | environ 68 % (branche : 68 %) |
| Gagnés par le joueur que le ballon atteignait le premier | 32,5 % | 37,4 % | environ 35 % (branche : 53 %) |
| Buts par match | + 0,74 [+ 0,07 ; + 1,41] (4,04 → 4,78) | + 0,10 [− 0,47 ; + 0,67] (4,48 → 4,58) | + 0,42 [− 0,02 ; + 0,86], limite |
| Tirs par équipe | − 0,22 [− 0,95 ; + 0,51] | − 0,14 [− 0,93 ; + 0,65] | bruit |
| Tirs cadrés (part) | + 3,5 pts [+ 1,2 ; + 5,8] | − 0,6 pt [− 3,3 ; + 2,1] | + 1,5 ± 1,8 pt, bruit |
| Penaltys par match | + 0,10 [+ 0,02 ; + 0,18] | + 0,02 [− 0,07 ; + 0,11] | + 0,06 [− 0,00 ; + 0,12], limite |
| Centres réussis | − 9,8 pts [− 18,9 ; − 0,8] | − 3,4 pts [− 12,3 ; + 5,5] | − 6,6 ± 6,3 pts, limite |
| Fautes par match | + 0,18 [− 0,79 ; + 1,15] | + 0,52 [− 0,48 ; + 1,52] | bruit |
| Touches par match | + 0,18 [− 0,88 ; + 1,24] | − 0,88 [− 1,67 ; − 0,09] | − 0,35 ± 0,66, bruit |
| Corners par match | + 0,12 [− 0,49 ; + 0,73] | − 0,40 [− 1,03 ; + 0,23] | bruit |
| Sorties de but par match | − 0,58 [− 1,35 ; + 0,19] | + 0,22 [− 0,71 ; + 1,15] | bruit |
| Passes longues réussies | − 2,1 pts [− 4,3 ; + 0,2] | + 0,2 pt [− 2,1 ; + 2,4] | bruit |
| Réceptions de la tête par match | + 0,20 [− 0,90 ; + 1,30] | − 0,46 [− 1,74 ; + 0,81] | bruit |

Indicateurs significatifs : 224 sur 2 977 (matchs 0 à 49, dont 163 dans les tranches de 15 min) puis 154 sur 2 974 (50 à 99, dont 94 dans les tranches), environ 149 attendus par hasard : l'excès de la première série ne se reproduit pas.

**Mesures reportées du `04a2`** (réserves A2 du passage 1 et A1 du passage 3 ; script `.scratch/fusion-sur-main/mesures/04b1-mesures.py`, matchs 0 à 11, à `826ffd3`, `0235fd5` et après le 04b1 ; sorties `04b1-mesures-*.txt`). Première réception contrôlée dans les 6 s d'un ballon aérien, après le 04a2 → après le 04b1 : tête 89 → 96 % sur les sorties de but, 55 → 64 % sur les relances longues, 95 → 82 % sur les corners, 55 → 54 % sur les centres ; interceptions (réception par l'équipe qui défend) : sorties de but 17 → 38 %, relances longues 64 → 64 %, corners 33 → 53 %, centres 50 → 79 % (24 centres) ; engagements : corps 67 %, sans interception. Touches après une passe au sol : dans les 10 s qui suivent une passe en l'air du journal (relance longue, centre), 13 à 16 passes au sol par match et 0 à 0,08 touche ; hors de ces fenêtres, taux 7,05 ‰ (`826ffd3`) → 5,64 ‰ (`0235fd5`) → 7,44 ‰ (04b1) : la baisse du `04a2` ne se loge pas juste après les passes en l'air (fenêtres tirées du journal seul : les remises en jeu aériennes, sorties de but et corners, n'y sont pas).

**Lecture.** Le duel fonctionne : le plus grand gagne environ 68 % des duels, comme sur la branche. Les duels sont trois fois moins nombreux que sur la branche (2,6 contre 7,6 par match) : avec la sélection de main (un point d'attaque par joueur, tenu jusqu'au contact), défenseur et attaquant se trouvent rarement à moins de 1 m au contact ; le joueur que le ballon atteint le premier ne gagne qu'environ 35 % des duels (53 % sur la branche) : le défenseur retenu arrive souvent second mais plus haut. Le duel fait passer des ballons à l'équipe qui défend (interceptions des sorties de but et des corners en hausse sur 12 matchs). Résultat sportif : la hausse des buts de la première série (+ 0,74) ne se reproduit pas (+ 0,10) ; regroupée, + 0,42 [− 0,02 ; + 0,86], limite, sans mécanisme identifié (tirs inchangés ; le duel ne siffle aucune faute avant le `04b2`) ; à suivre au `04b2`. Centres réussis en baisse limite (− 6,6 points), cohérente avec des centres plus souvent disputés et perdus.

## 87. Fautes du duel aérien reportées sur la base (ticket fusion-sur-main/04b2, le 15b2 de la branche, 50 matchs appariés, 30/11/2026)

Mécanisme du § 80 de la branche (`v2-realisme/15b2`), réécrit sur `portee` (`duel_aerien.challenge`, `under`, `foul_chance`, `match._aerial_foul`) : épaule contre épaule (fautif possible : le gagnant de la part du contact, Strength), facteur 0,10 ; par derrière (plus de 120° du cap de la victime), 0,50 ; bascule (adversaire collé au sauteur dont le plafond n'atteint pas le ballon), 0,80, sans faute le sauteur joue le ballon. Chance = facteur × faute d'un tacle (Aggression seule) × prudence de surface (Decisions) ; coup franc ou penalty tout de suite, sans avantage ; gravité propre (20 % inconsidérées, 1 % excès d'engagement). Constantes du 24/11/2026 reprises sans changement.

**Série** (`bench_series 50 --processus 4`, avant : série après le `04b1`, matchs 0 à 49 ; comparaison `series/04b2-comparaison.txt`) : 1,28 faute aérienne par match (± 0,31 ; branche 0,78). Contacts jugés par match : épaule contre épaule 1,58, par derrière 0,84, bascule 5,64 (branche : 5,52 / 2,04 / 1,02) ; part sifflée : 1,3 %, 21,4 %, 19,2 % (branche : 2,5 %, 20,6 %, 21,6 %). Gravité : 75 % imprudentes, 25 % inconsidérées, aucune d'excès d'engagement. Fautes par match 21,00 → 21,16 (+ 0,16 [− 0,87 ; + 1,19]) ; buts − 0,40 [− 1,19 ; + 0,39] (4,78 → 4,38) ; tirs par équipe + 0,12 [− 0,78 ; + 1,02] ; penaltys − 0,06 [− 0,18 ; + 0,06] ; coups francs + 0,62 [− 0,39 ; + 1,63] ; duels aériens 2,28 → 2,22 (− 0,06 [− 0,58 ; + 0,46]). 197 indicateurs significatifs sur 2 963 (dont 129 dans les tranches de 15 min ; environ 148 attendus par hasard).

**Réserve A1 du `04b1`** (acceptée par le propriétaire, mesure au 04b2 ; script `.scratch/fusion-sur-main/mesures/04b2-buts.py`, matchs 0 à 11, à `0235fd5`, `e8245ac` et après le 04b2 ; sorties `04b2-buts-*.txt`) : buts 4,50 / 4,00 / 3,92 par match ; buts dans les 10 s qui suivent un duel aérien : 1 sur 27 duels (04b1), 1 sur 26 (04b2) ; ballons aériens repris par l'équipe qui défend 6,75 / 9,17 / 8,42 par match, buts de l'équipe qui les reprend dans les 10 s : 7 / 4 / 2 au total sur les 12 matchs. Le duel et les interceptions aériennes ne produisent presque pas de buts : la hausse des buts de la première série du `04b1` (+ 0,74, non reproduite sur les matchs 50 à 99) ne passe pas par eux.

**Lecture.** Les fautes aériennes existent et suivent leurs facteurs (contact de côté le moins sifflé ; par derrière et bascule autour de 20 %), sans effet mesurable sur le total des fautes, les buts ou les penaltys. La répartition des contacts est inversée par rapport à la branche : la bascule domine (5,6 par match contre 1,0) et le contact de côté recule (1,6 contre 5,5). C'est la règle de déclenchement du `04b1` (réserve A2, ticket `04b3`) : l'adversaire est jugé à la hauteur du contact du premier joueur ; s'il ne l'atteint pas, il est « sous » le sauteur (bascule) au lieu de disputer le ballon. D'où 1,28 faute aérienne par match au lieu de 0,78. Le `04b3` devrait rééquilibrer (plus de duels de côté, moins de bascules) ; à remesurer alors (§ 88). Part réelle des fautes nées des duels aériens : non trouvée.

## 88. Déclenchement du duel aérien à l'instant de contact de chacun (ticket fusion-sur-main/04b3, réserve A2 de l'expert au 04b1, 50 matchs appariés, 01/12/2026, PC)

Règle : l'adversaire n'est plus jugé à la hauteur du contact du premier joueur atteint, mais à son propre instant d'atteinte pendant le pas, ballon à `DUEL_RADIUS_M` de lui (`match._reaches_after`, paramètre `reaches` de `duel_aerien.rival` et `under`). Aucune constante nouvelle ; principe validé par le propriétaire le 01/12/2026.

**Scène** (cloud) : attaquant de 1,95 m premier atteint par un ballon qui descend, défenseur de 1,80 m à 0,6 m : avant 0 duel / 400 bascules, après 400 duels / 400 contacts épaule contre épaule ; le défenseur gagne 29 % (courbe validée : 30,3 % à 15 cm d'écart).

**Série** (PC, `bench_series 50`, graines 0 à 49 ; avant `9b9d2c8`, après avec le 04b3 ; comparaison `.scratch/fusion-sur-main/mesures/04b3-comparaison.txt`). Par match, avant → après (z) : duels aériens 2,28 → 6,48 (9,1 ; branche 7,6) ; contacts épaule contre épaule 1,60 → 4,12, par derrière 0,94 → 2,84, bascule 5,48 → 0,84 (branche 5,52 / 2,04 / 1,02) ; fautes aériennes 1,20 → 0,66 (− 3,1 ; branche 0,78) ; duels gagnés par le premier au ballon 31,4 → 64,0 % (5,5), par le plus grand 54,6 → 60,9 % (0,9) ; duels sur corner 1,36 → 2,30 (3,1). Fautes aériennes inconsidérées (jaune) 15 → 8 sur 50 matchs, excès d'engagement (rouge) 0 → 1. Buts 4,96 → 4,76 (− 0,20 [− 0,97 ; + 0,57]) ; tirs par équipe + 0,18 [− 0,62 ; + 0,98] ; fautes 21,44 → 20,92 (− 0,52 [− 1,55 ; + 0,51]) ; coups francs − 0,50 [− 1,58 ; + 0,58] ; centres réussis 23,0 → 25,0 % ; penaltys − 0,14 [− 0,28 ; − 0,003], significatif de justesse. 157 indicateurs significatifs sur 2 967 (dont 83 dans les tranches de 15 min ; environ 148 attendus par hasard).

**Lecture.** La bascule cesse d'être la situation majoritaire et le duel aérien redevient fréquent, proche de la branche ; le premier au ballon le gagne majoritairement. Bascules et fautes aériennes atteignent la cible de la réserve A1 du 04b2 ; contacts de côté encore en dessous de la branche (4,1 contre 5,5), par derrière au-dessus (2,8 contre 2,0). La baisse des penaltys suit celle des fautes aériennes, dont une partie était sifflée dans la surface ; aucun effet mesurable sur buts, tirs, centres et total des fautes. (Penaltys revenus à 0,16 au § 89 sans changement des fautes : la série d'après le 04b3 était probablement basse par hasard.)

## 89. Choix du geste de la tête reporté sur la base (ticket fusion-sur-main/04c, le 15c1 de la branche, 50 matchs appariés, 01/12/2026, PC)

Mécanisme du § 81 de la branche (`v2-realisme/15c1`), réécrit sur `portee` : au contact de la tête (joueur de champ, ballon en l'air dans la tranche de la tête), le joueur choisit en une touche remise de la tête (passe de première à 20 m au plus), tir de la tête (à 16 m au plus du but), dégagement (dans sa moitié, 30 m droit devant, valeur : 40 % de récupération au point visé) ou amorti (contrôle ; valeur des options au pied pondérée par la chance de contrôle). Choix par `decision.choose_action` (Decisions, Vision), exécution provisoire aux notes du geste neutres (50). Constantes du 24/11/2026 reprises sans changement. Spécifique à la base : le dégagement de la tête est un ballon aérien dont les joueurs qui l'attaquent sont retenus au départ (règle du 15a2 de main), sans receveur visé, origine « dégagement de la tête » (décision du propriétaire du 01/12/2026).

**Série** (PC, `bench_series 50`, graines 0 à 49 ; avant : série d'après le 04b3, même code moteur que `51b8ace` ; comparaison `.scratch/fusion-sur-main/mesures/04c-comparaison.txt`) : 14,08 têtes par match (704 sur 50 matchs) ; parts globales (sur l'ensemble des têtes de la série) : amorti 71,2 %, remise 23,0 %, dégagement 4,3 %, tir 1,6 % (branche, § 81 : 15,7 par match ; 76,6 / 19,3 / 3,1 / 1,0 %). Dégagements de la tête : 0,60 ballon aérien par match (30 sur 50 matchs ; 14,08 × 4,3 % = 0,60, chaque dégagement lance bien un ballon aérien), disputés à 80 % (global). Contrôles réussis dans la tranche de la tête 13,66 → 9,58 par match (z = − 4,3), par définition (une tête jouée n'est plus un contrôle). Buts 4,76 → 4,60 (− 0,16 [− 0,95 ; + 0,63]) ; tirs par équipe − 0,57 [− 1,43 ; + 0,29] ; tirs cadrés + 1,7 point ; fautes + 0,70 [− 0,33 ; + 1,73] ; passes réussies − 0,3 point [− 0,7 ; + 0,1] ; centres réussis 25,0 → 21,9 % ; duels aériens 6,48 → 6,48 ; penaltys 0,02 → 0,16 (+ 0,14 [+ 0,01 ; + 0,27]), significatif. 133 indicateurs significatifs sur 2 975 (dont 69 dans les tranches de 15 min ; environ 149 attendus par hasard).

**Lecture.** Les gestes se répartissent comme sur la branche, un peu plus de remises et de dégagements, un peu moins d'amortis ; têtes au but rares (0,22 par match), à revoir avec les `15c2` à `15c4` ; l'amorti reste dominant parce que la loi du contrôle réussit presque toujours à hauteur de tête (constat de la branche, difficulté de l'amorti aérien au `15c2`). Pas d'effet mesurable sur buts, tirs, fautes et passes. Les penaltys reviennent au niveau d'avant le 04b3 (0,16 sur la série de `9b9d2c8`) : la série d'après le 04b3 (0,02) était probablement basse par hasard ; à surveiller sur les séries suivantes.

## 90. Relevé des centres et mesure par attaquant sur la base (ticket fusion-sur-main/05a, report des 31a et 31b0 de la branche, `43a` et `43b0` de la base, 10 matchs, 01/12/2026, PC)

Script `scripts/mesure_centres.py` repris de la branche sans changement (moteur inchangé, empreintes identiques avec et sans relevé) ; 10 matchs du banc, graines `AUDIT_SEED + 0..9`, 10 processus, 2,7 min ; sortie `.scratch/fusion-sur-main/mesures/05a-releve.txt` et `.json`. Comparaison aux § 82 et § 83 de la branche (cloud, avant le report du jeu aérien sur la base), base (PC, après le `04c`) entre parenthèses quand elle diffère :

- Entrées dans la zone de centre : 34,1 par équipe et par match (34,15) ; temps dans la zone 52,1 s (47,3).
- À l'entrée : coéquipiers dans la surface 0,23 (0,26), à la lisière 0,33 (0,38) ; attaquants à 40 m ou moins de la ligne de but 3,5 (3,7) ; écart à la ligne du hors-jeu par attaquant 3,1 / 7,7 / 15,7 m (3,2 / 7,8 / 16,0, quartiles) ; au-delà de la ligne 8,3 % (8,0), bloqués à la ligne 8,6 % (7,8), en jeu et en retrait 81,5 % (82,5).
- La défense recule : ligne du hors-jeu (médiane) 21,5 m à l'entrée (20,8), 16,7 à 1 s (15,7), 12,2 à 2 s (12,0), 10,9 à 3 s (10,8), 10,0 au départ du centre (10,5) ; coéquipiers dans la surface 0,28 / 0,33 / 0,51 à 1, 2 et 3 s (0,29 / 0,30 / 0,47) : l'espace s'ouvre, personne n'y entre.
- Issue de la présence dans la zone : passe au sol 57,2 % (61,2), sortie en conduite 36,4 % (33,4), centre 4,4 % (3,7), perte 1,8 % (1,6).
- Centres : 1,50 par équipe et par match (1,25), au départ 1,33 coéquipier dans la surface (1,24) ; réussis 23,3 % (40,0) ; suivis d'un tir en 5 s 3,3 % (12,0) ; 25 centres seulement sur 10 matchs : parts très bruitées.

**Lecture.** Les mêmes conclusions que sur la branche valent sur la base : la défense recule jusqu'à 10 à 11 m de sa ligne de but dans les 3 s qui suivent l'entrée dans la zone de centre, et les attaquants ne suivent pas (0,26 coéquipier dans la surface à l'entrée, 0,47 à 3 s) ; le centre n'a presque jamais de cible. Le report du jeu aérien (lot 04) ne change pas ce diagnostic, qui fonde la règle du `05b` (`31b1` de la branche).

## 91. Attaque de la surface reportée sur la base (ticket fusion-sur-main/05b, report des 31b1 et 31b2 de la branche, `43b1` et `43b2` de la base, 50 matchs appariés et 10 matchs de relevé, 01/12/2026, PC)

**Mesure** (série « avant » : celle d'après le `04c`, `04c-apres.json`, moteur inchangé au `05a` ; « après » `05b-apres.json` ; comparaison `.scratch/fusion-sur-main/mesures/05b-comparaison.txt`, valeurs absolues `05b-avant-agrege.json` et `05b-apres-agrege.json` (indicateurs agrégés de chaque série) ; relevé `05b-releve.txt` sur les mêmes 10 matchs qu'au § 90). Entre parenthèses, la branche (§ 84, cloud). Centres par équipe 1,26 → 2,41 (+ 1,15 [+ 0,79 ; + 1,51], significatif ; branche 1,50 → 2,52) ; centres réussis 26 % (inchangé ; 23 %) ; ballons aériens lancés par match 22,0 → 24,9 (significatif), dont centres + 2,4 ; têtes par match 14,1 → 15,6 (dans le bruit ; 15,7 → 18,8) ; tirs par équipe 13,8 → 15,1 (+ 1,3 [+ 0,26 ; + 2,34], significatif ; dans le bruit sur la branche) ; buts par match 4,60 → 5,14 (+ 0,54 [− 0,53 ; + 1,61], dans le bruit ; 4,86 → 5,68) ; hors-jeu par équipe 1,88 → 1,70 et tirs de contre (0,54 → 0,76 ; 8,88 → 9,42) dans le bruit ; « 4 joueurs ou plus derrière le ballon 1 s après la perte » 84,8 → 84,9 %. Appelants simultanés en dernier tiers − 0,39 (significatif, attendu : désignés comptés à part ; − 0,39 sur la branche). Rôle « attaque de la surface » : 346 épisodes par match (354), 2,8 s en moyenne (2,8), 21,4 % terminés en moins de 1,5 s (21,7) ; 0,58 attaquant de surface en moyenne en dernier tiers (0,58), au moins un 29,7 % des instants (29,7). 252 indicateurs significatifs sur environ 2 970 (267 sur 2 856). Relevé de 10 matchs : coéquipiers dans la surface à l'entrée dans la zone 0,26 → 0,42 (0,23 → 0,43), à 1 s 0,29 → 0,62, à 2 s 0,30 → 0,84, à 3 s 0,47 → 1,46 (0,51 → 1,11), au départ du centre 1,24 → 1,95 (1,33 → 2,0) ; centres 1,25 → 2,80 par équipe sur ces 10 matchs (56 centres), suivis d'un tir en 5 s 12 → 14 %.

**Lecture.** Même effet que sur la branche, à l'écart de bruit près : la surface se remplit et les centres doublent presque, sans hausse mesurable des hors-jeu ni des contres. Une adaptation au report : le point de réception d'une passe en cours, qui décide du déclenchement « passe vers un receveur dans la zone », est lu par `anticipation.receiving_point` (le calcul du rôle de receveur sur la base) au lieu du point de la sélection aérienne de la branche. Suite : `05c` (garde derrière le ballon).

## 92. Garde derrière le ballon pendant l'attaque de la surface, reportée sur la base (ticket fusion-sur-main/05c, report du 31e de la branche, `43e` de la base, 50 matchs appariés, 01/12/2026, PC)

**Mesure** (série « avant » rejouée dans un worktree de la révision `30433c6` (`05b`) avec le banc de ce ticket, qui ajoute les indicateurs ; elle retrouve les valeurs du § 91 : centres 2,41, buts 5,14 ; comparaison `.scratch/fusion-sur-main/mesures/05c-comparaison.txt`, valeurs absolues `05c-avant-agrege.json` et `05c-apres-agrege.json`). Entre parenthèses, la branche (§ 85, cloud). Pendant l'attaque de la surface : joueurs de champ côté but de l'adversaire le plus avancé 1,60 → 2,14 (+ 0,54 [+ 0,48 ; + 0,61] ; 1,64 → 2,16) ; instants avec moins de 2 d'entre eux 54,7 → 30,2 % (− 24,4 points [− 26,1 ; − 22,6] ; 53,9 → 29,6) ; joueurs derrière le ballon 6,84 → 6,88, moins de 3 derrière le ballon 0,6 → 0,5 % des instants. Transitions : buts en transition (15 s ou moins après la récupération) 1,80 → 1,80 par match (2,14 → 2,06) ; tirs et buts encaissés dans les 15 s après un centre : 0 dans les deux séries, comme sur la branche ; tirs de contre après une récupération dans son camp 0,76 → 1,36 (+ 0,60 [+ 0,18 ; + 1,02], significatif ; 1,10 → 1,08 sur la branche ; environ 40 à 70 tirs par série), dans le camp adverse 9,42 → 9,94 (dans le bruit) ; « 4 joueurs ou plus derrière le ballon 1 s après la perte » 84,9 → 85,3 %. Jeu : centres par équipe 2,41 → 2,48, buts par match 5,14 → 5,22, tirs par équipe 15,1 → 15,8, hors-jeu 1,70 → 1,69 : dans le bruit ; appelants simultanés en dernier tiers − 0,03 (significatif, faible : les gardés ne font pas d'appel). 192 indicateurs significatifs sur environ 2 970 (environ 148 attendus par hasard).

**Lecture.** Même effet que sur la branche : la garde couvre l'attaquant adverse resté haut sans retirer de monde à l'attaque. Seul écart à la branche : les tirs de contre après une récupération dans son camp, en hausse significative sur la base, sur de petits nombres (l'équipe qui garde récupère plus souvent dans son camp et relance) ; à surveiller au `05d` et au `43f`. Suite : `05d` (cibles de course).

## 93. Cibles de course dans la surface reportées sur la base (ticket fusion-sur-main/05d, report du 31c de la branche, `43c` de la base, 50 matchs appariés et 10 matchs de relevé, 01/12/2026, PC)

**Mesure** (série « avant » : la série « après » du § 92, `05c-apres.json`, banc inchangé ; « après » `05d-apres.json` ; comparaison `.scratch/fusion-sur-main/mesures/05d-comparaison.txt`, valeurs absolues `05c-apres-agrege.json` et `05d-apres-agrege.json` ; relevé `05d-releve.txt` sur les mêmes 10 matchs qu'aux § 90 et 91, relevé « avant » `05d-releve-avant.txt` joué dans un worktree de `3af1f4f` avec le script de ce ticket et, dans le moteur, les seuls noms et points des zones ajoutés pour la mesure, sans changer le jeu). Entre parenthèses, la branche (§ 86, cloud). Centres par équipe 2,48 → 2,99 (+ 0,51 [+ 0,10 ; + 0,92], significatif ; 2,70 → 3,89) ; centres réussis 23,0 → 15,1 % (− 8,1 points [− 15,7 ; − 0,4], significatif ; 24,4 → 21,8, dans le bruit) ; têtes par match 16,3 → 17,4 (dans le bruit ; + 2,3) ; buts par match 5,22 → 5,58 (+ 0,36 [− 0,54 ; + 1,26], dans le bruit ; 5,70 → 6,80, significatif) ; tirs par équipe 15,8 → 15,6 (dans le bruit) ; hors-jeu par équipe 1,69 → 2,13 (+ 0,44 [+ 0,02 ; + 0,86], significatif de peu ; dans le bruit sur la branche) ; buts en transition 1,80 → 2,44 (+ 0,64 [+ 0,11 ; + 1,17], significatif) ; tirs de contre après récupération dans son camp 1,36 → 1,12 (dans le bruit : la hausse du § 92 ne se confirme pas). 325 indicateurs significatifs sur environ 2 970 (environ 148 attendus par hasard). Relevé (43 puis 53 centres) : zones occupées au départ du centre 0,42 → 0,94 (0,38 → 0,66) ; premier poteau 0 → 28 % des centres (0 → 15), second poteau 0 → 32 % (0 → 11), point de penalty 2 → 26 % (3 → 28), retrait 40 → 8 % (35 → 12) ; buts sur centre 4,9 → 3,6 % des buts (1,6 → 5,0).

**Lecture.** Comme sur la branche, les attaquants occupent les zones que la défense tient et les centres augmentent. Écarts à la branche : la part de centres réussis baisse nettement (les zones sont tenues par la défense, le centre trouve plus souvent un défenseur) et les buts ne montent pas ; hors-jeu et buts en transition en hausse significative, de peu, au milieu de 325 écarts significatifs (le changement touche tout le dernier tiers). À suivre au `05e` (timing des appels, Anticipation) et au `43f`.

## 94. Appels dans la surface nourris par les attributs, reportés sur la base (ticket fusion-sur-main/05e, report du 31d de la branche, `43d` de la base, 50 matchs appariés et 10 matchs de relevé, 01/12/2026, PC)

**Mesure** (série « avant » : la série « après » du § 93, `05d-apres.json`, banc inchangé ; comparaison `.scratch/fusion-sur-main/mesures/05e-comparaison.txt`, valeurs absolues `05d-apres-agrege.json` et `05e-apres-agrege.json` ; relevés `05e-releve.txt` et, avec le script de ce ticket dans un worktree de `c11a3fa`, `05e-releve-avant.txt`, mêmes 10 matchs qu'aux § 90 à 93). Entre parenthèses, la branche (§ 87, cloud). Centres par équipe 2,99 → 3,57 (+ 0,58 [+ 0,03 ; + 1,13], significatif ; 3,89 → 3,34, en baisse) ; centres réussis 15,1 → 21,8 % (+ 9,4 points [+ 1,8 ; + 17,1], significatif ; 22,6 → 21,0) ; têtes par match 17,4 → 18,5, buts par match 5,58 → 5,62, tirs par équipe 15,6 → 15,5 : dans le bruit ; hors-jeu par équipe 2,13 → 1,72 (− 0,41 [− 0,78 ; − 0,04]) et buts en transition 2,44 → 1,96 (− 0,48 [− 0,95 ; − 0,01]) : retour au niveau d'avant le § 93 ; attaque de la surface : 337 → 330 épisodes par match, 21,4 → 22,5 % terminés en moins de 1,5 s. 150 indicateurs significatifs sur environ 2 970 (environ 148 attendus par hasard). Relevé (53 puis 52 centres) : vitesse des attaquants de surface au départ du centre 2,34 → 3,67 m/s (3,56 → 3,81), à l'arrivée 3,87 → 3,94 (3,81 → 4,32) ; zones occupées au départ du centre 0,94 → 0,77 (0,66 → 0,75) ; centres réussis 17 → 25 % (15 → 27).

**Lecture.** Comme sur la branche, les attaquants règlent leur course et arrivent lancés au départ du centre, et la part de centres réussis remonte au repère réel (environ 20 à 25 %) ; la baisse du § 93 est corrigée, avec hors-jeu et buts en transition. Écart à la branche : le volume de centres monte au lieu de baisser (cause non établie : sur la branche, le coureur qui règle sa course n'était pas encore une cible quand le porteur décidait ; à examiner au `43g`). Fin du lot `05` ; suite : `43f` (validation) et `43g` (valeur du centre pour les coureurs qui arrivent), après la fusion.

## 95. Transitions : resserrement à la perte, contre-pressing, joueurs projetés, contre-attaques concédées (lot `v2-realisme/L03`, tickets `10m2` et `10n`, 04/12/2026, PC)

**Définitions** (banc seulement, `scripts/v2_indicators.py`, seuils de mesure proposés par Claude et retenus par délégation du propriétaire, 04/12/2026) :
- **Perte dans le jeu** : le porteur change d'équipe sans arrêt de jeu entre les deux, nouveau porteur hors gardien (même règle que `bloc._track_losses` et le contre-pressing du moteur). Tiers de la perte : vu de l'équipe qui perd (`zone`).
- **Contre-pressing** : après une perte dans le jeu, un joueur de champ de l'équipe qui perd passe à 3 m ou moins du ballon (`PRESS_RADIUS_M`, porteur ou ballon libre) dans la première seconde (`COUNTER_PRESS_START_S`). Sinon : « perte dans le jeu sans contre-pressing ». Fin : récupération ; fin de la pression, quand plus personne n'est à 3 m depuis 1 s (`COUNTER_PRESS_RELEASE_S` ; l'abandon et le repli ne se distinguent pas de l'extérieur, la fin est datée à la dernière pression) ; arrêt du jeu ; fin de la fenêtre de transition du moteur (8 s). Durée : de la perte à la fin (au bout de la fenêtre : 8,0 s ; un contre-pressing ouvert au coup de sifflet est clos « fin du match »). Part des contre-pressings qui récupèrent en moins de 5 s, en tout et par tiers de la perte. **Limite (réserve A1 de l'expert)** : le joueur qui vient de perdre le ballon suffit souvent à remplir la condition de proximité ; la variante **collective** exige qu'un autre joueur que le dépossédé soit à 3 m dans la première seconde, plus proche du pressing d'équipe du moteur (defense._counter_press). Une calibration (L80, L81) lit la variante collective, ou les deux.
- **Joueurs projetés** : joueurs de champ de l'équipe qui vient de récupérer (perte adverse dans le jeu), plus près du but adverse que le ballon, à 0, 3 et 6 s, tant qu'elle garde le ballon sans arrêt de jeu. **Échantillon conditionnel (réserve A2 de l'expert)** : à 3 et 6 s, seules les récupérations encore en possession sont comptées (biais de survie : les possessions qui durent sont celles qui se projettent) ; l'effectif de chaque marque est publié (« joueurs projetés : récupérations suivies à … s »).
- **Contre-attaque** (`counter_attack`, définition partagée avec `v2-mise-en-scene/01b` et le ticket `41`) : tir, grosse occasion (au pic de danger) ou but de l'équipe qui a récupéré, 15 s ou moins après la perte adverse, sans arrêt de jeu ni autre perte entre les deux. Comptés par match et par tiers de la perte.
- **Origine des buts** (19e, `scripts/v2_chain.goal_origin`) relevée dans la série du banc : parts par famille, buts après un ballon gagné (récupération et erreur adverse), délai médian origine-but.

**Repères réels** : part des possessions adverses sous pression dans les 5 s après une perte, 0,47 (StatsBomb, Premier League, 177 matchs d'une saison ; fenêtre et rayon différents, non comparable à la part mesurée ici) ; récupérations en moins de 5 s : seulement un exemple d'équipe (2,5 par match, StatsBomb), pas de part de ligue : **non trouvé** ; joueurs projetés après une récupération : **non trouvé** ; buts, tirs et grosses occasions concédés dans les 15 s d'une perte : **non trouvé** ; part des buts après un ballon gagné : **non trouvé** (§ 24).

**Resserrement à la perte (`10m2`), relevé de lancement** (19 matchs, `.scratch/v2-realisme/mesures/L03-10m2-lancement.py` et `.log`) : largeur de l'équipe qui perd, 43,8 m à la perte, 39,1 m à 3 s (écart apparié − 4,68 ± 0,07 m, 3 991 pertes), 34,7 m à 6 s ; défense placée 33,3 m. Le coulissement du `10e` vaut déjà en transition défensive (`bloc._WITHOUT_BALL`) : la place de référence se resserre dès la perte et ne saute pas au passage en défense placée (même place). Pas de code moteur.

**Série** (100 matchs, graines 0 à 99, 518 buts, `.scratch/v2-realisme/mesures/L03-transitions-100.json` et `.log`, banc après les réserves de l'expert, moteur de `main` à `4f171d1` inchangé) ; ± : demi-largeur de l'intervalle à 95 % de la moyenne par match :
- pertes dans le jeu : 221,7 par match (tiers défensif 12,3 ; médian 140,0 ; offensif 69,5), dont 184,9 suivies d'un contre-pressing (83 %) ;
- contre-pressing : durée moyenne 2,89 ± 0,03 s ; fin par la fin de la pression 142,8 par match (2,34 s), récupération 24,2 (3,52 s), fin de la transition 13,0 (8,0 s), arrêt du jeu 4,9, fin du match 0,08 ; récupération en moins de 5 s : 10,1 % ± 0,5 (perte dans son tiers défensif 17,5 %, médian 11,7 %, offensif 5,5 %) ; variante collective : 111,4 par match (60,3 % des contre-pressings), durée 3,14 s, récupération en moins de 5 s 11,2 % ± 0,6 ;
- joueurs projetés au-delà du ballon : 3,89 à la récupération, 3,56 à 3 s, 4,00 à 6 s ; récupérations suivies 221,7, 202,3 (91 %) et 172,7 (78 %) par match ;
- dans les 15 s d'une perte, par match : tirs de l'adversaire 7,10 ± 0,51 (perte dans son tiers défensif 4,53, médian 2,48, offensif 0,09) ; grosses occasions 33,1 (10,6, 21,5, 1,0) ; buts 1,33 ± 0,23 (1,11, 0,22, 0), soit 26 % des buts ;
- origine des buts : récupération 64,1 %, erreur adverse 12,9 %, soit **77,0 % après un ballon gagné** (399 sur 518 ; intervalle de Wald à 95 % [73,4 ; 80,7]) ; jeu placé 8,7 %, coup de pied arrêté 8,3 %, touche 1,7 %, inclassable 4,2 % ; délai médian origine-but 20,4 s ;
- rappel des indicateurs existants : repli, latence 1,81 s, vitesse de recul 1,16 m/s, bloc reformé en 3,38 s ; pertes en transition 13,6 % des récupérations ; tirs de contre 0,77 (récupération dans son camp) et 7,31 (dans le camp adverse) par match ; buts en transition 1,44 par match.

**Lecture.** Critère du `10n` sur l'origine des buts : avant (19e, cloud, 108 buts en 20 matchs) 95,4 % = 80,6 + 14,8, délai médian 3,3 s ; maintenant 77,0 % = 64,1 + 12,9, borne haute 80,7 % : sous 85 % et sous 90 %, aucun ticket n'est ouvert. Les buts gagnés sur l'adversaire viennent désormais surtout de possessions longues (délai médian 20 s) : la part des buts en contre-attaque directe (26 %) et le volume de buts (5,18 par match, réel environ 2,7) restent les écarts à traiter, renvoyés à la calibration (`L80`, `L81`, qui lisent ces indicateurs) ; aucun réglage ici. Comparaison Linux / PC : les valeurs du 19e viennent du cloud ; la définition est la même fonction.

## 96. Couloirs et largeur en possession (lot `v2-realisme/L04`, tickets `09a` et `09b`, 04/12/2026, PC)

**Définition (`09a`, `v2engine/couloirs.py`).** Cinq couloirs sur toute la longueur, limités par les lignes prolongées de la surface de réparation (13,84 m de chaque touche) et de la surface de but (24,84 m) : extérieur gauche, demi-espace gauche, axe (18,32 m), demi-espace droit, extérieur droit. Gauche et droite vus depuis le but de l'équipe. Convention courante du jeu de position, retenue par délégation du propriétaire. Échantillon : chaque seconde de jeu, joueurs de champ, par équipe et par situation de jeu perçue par l'équipe (`SituationTracker`).

**Indicateurs.** `couloirs, <situation> : joueurs de champ, <couloir>` (moyenne) ; `<couloir extérieur> occupé (part)` ; `deux couloirs extérieurs occupés (part)` ; `joueurs du couloir le plus chargé`.

**Référence avant le `09b`** (100 matchs, graines 0 à 99, moteur de `main` à `a989c3d`, `.scratch/v2-realisme/mesures/L04-avant-100.json` et `.log`) ; ± : demi-largeur de l'intervalle à 95 % de la moyenne par match :

| Situation | Deux couloirs extérieurs occupés | Extérieur gauche / droit occupé | Joueurs : ext. G, demi G, axe, demi D, ext. D | Couloir le plus chargé |
|---|---|---|---|---|
| possession installée | 49,9 % ± 1,0 | 75,8 % / 72,1 % | 1,18 ; 1,69 ; 4,26 ; 1,73 ; 1,14 | 4,38 |
| dernier tiers | 29,3 % | 63,7 % / 62,0 % | 0,98 ; 1,84 ; 4,38 ; 1,81 ; 0,98 | 4,57 |
| transition offensive | 18,7 % | 51,1 % / 50,1 % | 0,73 ; 1,89 ; 4,75 ; 1,92 ; 0,71 | 4,89 |
| transition défensive | 14,7 % | 48,9 % / 44,7 % | 0,68 ; 1,97 ; 4,77 ; 1,95 ; 0,62 | 4,93 |
| défense placée | 7,4 % | 40,2 % / 39,1 % | 0,69 ; 1,80 ; 5,03 ; 1,81 ; 0,66 | 5,18 |

Repère réel : non trouvé (pas de part d'occupation des couloirs publiée ; les principes du jeu de position demandent la largeur des deux côtés en attaque placée).

**Largeur tenue (`09b`).** Avec ballon (possession installée et dernier tiers), le joueur de champ le plus large de la forme avec ballon, de chaque côté (`Bloc.wide`), garde sa place de référence à 23 m au moins de l'axe (11 m de la touche, demi-largeur de la forme avec ballon : le bloc calibré n'est pas élargi ballon au centre). La correction est entière tant que le ballon est à moins de 70 m du but de l'équipe et s'efface linéairement jusqu'à 80 m (`WIDTH_FADE_M`, réserve A1 de l'expert : elle suit le ballon, pas la situation perçue, pour que la place ne saute pas au passage au dernier tiers). En possession installée, quand il appelle, il choisit un espace dans son couloir s'il en trouve un, et un appelant écarte les espaces d'un couloir qui compte déjà 4 coéquipiers de champ (`off_ball.LANE_LIMIT`), sauf s'il n'en reste aucun. Série après (100 matchs, mêmes graines, `mesures/L04-09b-apres-fondu-100.json`, comparaison appariée `L04-09b-fondu-comparaison.log` ; première version, sans fondu et limitée à la possession installée : `L04-09b-apres-100.json`, 82,1 %) :

| Mesure | Avant | Après | Écart apparié |
|---|---|---|---|
| Possession installée : deux couloirs extérieurs occupés | 49,9 % | 83,0 % | + 33,1 pts ± 0,9 |
| Possession installée : extérieur gauche / droit occupé | 75,8 % / 72,1 % | 91,5 % / 90,7 % | |
| Possession installée : couloir le plus chargé | 4,38 | 4,34 | − 0,05 ± 0,02 |
| Dernier tiers : deux couloirs extérieurs occupés | 29,3 % | 42,6 % | + 13,4 pts ± 1,1 |
| Largeur avec ballon | 42,9 m | 44,6 m | + 1,61 m ± 0,06 |
| Buts par match | 5,18 | 4,98 | − 0,20 ± 0,59 (bruit) |
| Tirs par équipe | 15,0 | 14,5 | − 0,49 ± 0,71 (bruit) |
| Passes réussies | 83,7 % | 83,9 % | + 0,20 pt ± 0,23 (bruit) |

Autres écarts significatifs, faibles : contacts francs − 13 par match, appels des ailiers droits (AD) − 2,3 par match (AG − 0,6, bruit), contre-pressings − 4,2 par match. 209 indicateurs significatifs sur plusieurs centaines comparés (284 sans le fondu) : une partie relève des comparaisons multiples.

## 97. Demi-espaces selon le rôle et formations asymétriques (lot `v2-realisme/L05`, tickets `09c` et `09d`, 04/12/2026, PC)

**Indicateurs (banc).** `possession installée : part du temps dans son demi-espace, rôle : <rôle>` (échantillon de la géométrie, chaque seconde, avec ballon en possession installée ; demi-espace du côté de la place de départ, l'un ou l'autre pour un joueur parti dans l'axe à 1 m ou moins) ; `place moyenne <avec|sans> ballon, poste et rôle : <poste> <rôle> : profondeur (m)` et `: côté (m, négatif = gauche)` ; `passes reçues, couloir : <couloir> (part des passes reçues)`.

**Demi-espaces (`09c`).** À l'appel, en possession installée et au dernier tiers, le milieu relayeur, la mezzala, le meneur et l'ailier intérieur (`off_ball.HALF_SPACE_ROLES`) cherchent leur espace depuis leur demi-espace (`couloirs.half_space`, point de recherche ramené dans le demi-espace, `couloirs.into_lane`) et écartent les espaces hors de leur demi-espace s'il en reste un dedans. Le joueur qui tient la largeur (`09b`) garde son couloir extérieur. La place de référence du bloc ne change pas. Constantes retenues par délégation du propriétaire ; repère réel : non trouvé (le demi-espace, entre les lignes, est la zone que le jeu de position confie aux relayeurs et aux ailiers intérieurs).

Série avant/après (100 matchs, graines 0 à 99, avant `.scratch/v2-realisme/mesures/L05-avant-100.json` sur le moteur du `L04`, après `L05-09c-apres-ancre-100.json`, comparaison appariée `L05-09c-ancre-comparaison.log`) ; ± : demi-largeur de l'intervalle à 95 % :

| Mesure | Avant | Après | Écart apparié |
|---|---|---|---|
| Temps dans son demi-espace : ailier intérieur | 64,4 % | 76,4 % | + 12,0 pts ± 1,2 |
| meneur | 17,8 % | 25,9 % | + 8,1 pts ± 1,6 |
| mezzala | 61,2 % | 67,1 % | + 5,9 pts ± 2,7 |
| milieu relayeur | 40,2 % | 42,0 % | + 1,8 pt ± 0,8 |
| Passes reçues dans les deux demi-espaces | 38,2 % | 38,9 % | + 0,73 pt ± 0,37 |
| Possession installée : deux couloirs extérieurs occupés | 83,0 % | 82,5 % | − 0,5 pt ± 0,5 |
| Buts par match | 4,98 | 5,36 | + 0,38 ± 0,65 (bruit) |
| Tirs par équipe | 14,5 | 15,0 | + 0,5 ± 0,75 (bruit) |
| Passes réussies | 83,9 % | 84,1 % | + 0,2 pt ± 0,25 (bruit) |
| Centres par équipe | 6,21 | 5,73 | − 0,48 ± 0,46 (− 7,7 %, significatif ; réserve A1 de l'expert) |

**Centres en baisse (réserve A1 de l'expert, point à surveiller).** − 7,7 % (première version : 5,96), dans le sens du « jeu axial » signalé par le propriétaire (section du jeu axial, « très peu de centres »). Cause d'abord supposée : au dernier tiers, la largeur tenue du `09b` ne s'applique pas à l'appel. Essai de correction après le passage 2 de l'expert (largeur tenue étendue à l'appel au dernier tiers, série `L05-09c-apres-largeur-100.json`, comparaison `L05-09c-largeur-comparaison.log`) : centres 5,76 (− 0,45 ± 0,45), deux couloirs extérieurs occupés au dernier tiers inchangés (+ 0,2 pt ± 1,2) ; sans effet, retiré (le code revu est celui de la série retenue). La baisse tient donc aux rôles eux-mêmes plutôt qu'à un couloir laissé vide : l'ailier intérieur, qui centrait depuis son couloir, joue davantage dans le demi-espace. Le centre revient au latéral, qui ne monte pas toujours. À reprendre avec la largeur au dernier tiers (dédoublement, `L48` ; rôles par formation, `13h`, lot `L07`) ; un correctif moteur (latéral qui double l'ailier intérieur, `L48`) serait un ticket à part, avec sa série avant/après.

Première version, filtre seul sans ramener le point de recherche (`L05-09c-apres-100.json`) : + 4,6 points en moyenne des quatre rôles, sous le critère de + 5 : un relayeur placé dans l'axe n'avait souvent aucun espace candidat dans son demi-espace. 240 indicateurs significatifs sur plusieurs centaines comparés, surtout des strates de rendement par tranche de 15 minutes à faible effectif : comparaisons multiples.

**Formations asymétriques (`09d`, sans code moteur).** Le rôle vient de la catégorie de chaque joueur (`roles.role_of`, 02c) et les places avec et sans ballon suivent le rôle (02d, 02e) : 12 compositions sur 18 de `pick_best_formation` sont asymétriques (piston d'un côté, latéral de l'autre ; ailier intérieur d'un côté, ailier de couloir de l'autre). Places moyennes de référence (série avant, profondeur depuis son but) :

| Poste et rôle | Avec ballon : profondeur / côté | Sans ballon : profondeur / côté | Matchs |
|---|---|---|---|
| LB piston | 51,6 m / − 20,4 m | 37,0 m / − 16,1 m | 55 |
| LB latéral | 45,7 m / − 18,5 m | 35,0 m / − 15,7 m | 89 |
| RB latéral | 47,9 m / + 18,8 m | 37,1 m / + 15,4 m | 89 |
| RB piston | 51,0 m / + 19,9 m | 37,0 m / + 16,0 m | 34 |
| LB latéral défensif | 54,2 m / − 15,5 m | 47,6 m / − 13,6 m | 11 |

Le latéral défensif (une seule équipe) est plus haut que le piston, avec et sans ballon, à l'inverse de son intention : échantillon d'un club, à relire avec les rôles par formation (`13h`, lot `L07`).

## 98. Défense préventive et appels en arc (lot `v2-realisme/L06`, tickets `09g` et `09i`, 05/12/2026, PC)

**Indicateurs (banc).** En possession installée et au dernier tiers, échantillon de la géométrie (chaque seconde) : `défense préventive, <phase> : joueurs derrière le ballon` (joueurs de champ de l'équipe en possession plus près de leur but que le ballon), `: attaquants adverses restés haut` (`defense.high_attackers` : joueurs de champ adverses dans notre moitié et plus près de notre but que le ballon ; l'ancienne définition, « adversaires derrière le ballon », comptait tout le bloc adverse au dernier tiers, 6,8 en moyenne), `: un de plus que les attaquants restés haut (part)`, et la même part ballon dans la moitié adverse. Compteurs : `appels en arc par match` (entrées dans l'arc) et `appels en arc : plongées (part des appels en arc)` (arc suivi d'une plongée).

**Défense préventive (`09g`).** En possession installée et au dernier tiers, les joueurs les plus reculés (porteur exclu) gardés derrière le ballon sont au nombre de `defense.rest_defense_count` : attaquants restés haut plus un, au moins `REST_DEFENDERS` = 2, au plus `REST_DEFENDERS_MAX` = 4 (avant : 2, en possession installée seule). Teamwork garde son rôle (`stays_behind`, ticket 07).

**Appels en arc (`09i`).** Le coureur d'un appel dans le dos (16) qui règle sa course (un tirage par appel sur `attaque_surface.timing_probability(Off the Ball)`, courbe du 31d) longe la ligne `off_ball.ARC_BACK_M` = 3 m en retrait de son point d'appel, à l'allure d'un appel, tant que le porteur n'est pas prêt (`off_ball.holder_ready` : il a le ballon, hors réception et hors demi-tour, son cap à `READY_ANGLE_DEG` = 90 degrés au plus de la direction de l'appel), puis plonge au sprint.

Séries (100 matchs, graines 0 à 99 ; `09g` : `.scratch/v2-realisme/mesures/L06-09g-avant-100.json` sur le moteur du `L05` contre `L06-09g-apres-100.json` ; `09i` : `L06-09g-apres-100.json` contre `L06-09i-apres-100.json`) ; ± : demi-largeur de l'intervalle à 95 % de l'écart apparié :

| Mesure | Référence | Après `09g` | Après `09i` | Écart `09g` | Écart `09i` |
|---|---|---|---|---|---|
| Possession installée : « un de plus » tenu | 88,8 % | 88,7 % | 88,5 % | − 0,1 pt ± 0,4 | − 0,2 pt ± 0,5 |
| idem, ballon dans la moitié adverse | — | — | 98,6 % | — | — |
| Dernier tiers : « un de plus » tenu | 100 % | 100 % | 100 % | 0 | 0 |
| Possession installée : derrière le ballon / restés haut | 4,54 / 1,47 | 4,54 / 1,46 | 4,53 / 1,47 | — | — |
| Buts par match | 5,36 | 5,39 | 5,16 | + 0,03 ± 0,59 | − 0,23 ± 0,65 |
| Hors-jeu par match | 4,08 | 3,55 | 3,67 | − 0,53 ± 0,46 (significatif) | + 0,12 ± 0,49 |
| Appels dans le dos par match | 139,3 | 140,5 | 129,2 | + 1,3 ± 2,9 | − 11,3 ± 3,2 (significatif) |
| Appels en arc par match / plongées | — | — | 459 / 14,6 % | — | — |

**Lecture.** Les instants sans « un de plus » viennent de la relance (ballon à moins de 35 m de son but : 40,5 % des instants ; au-delà de 52,5 m : 1,4 % puis 0 %) : les « restés haut » y sont les adversaires qui pressent, et il n'y a pas de joueur à retenir. La part moyenne ne bouge donc pas ; l'effet visible du `09g` est la baisse des hors-jeu. Les arcs sont brefs (médiane environ 0,9 s) et finissent le plus souvent par une passe déjà partie ; le coureur qui attend ne relance pas d'appel, d'où la baisse des appels dans le dos. Le hors-jeu par appel selon le profil Off the Ball n'est pas mesuré (le banc n'enregistre pas les hors-jeu par équipe).

## 99. Appels en arc : passe vers un autre, plongée sans retour, arc de côté ; hors-jeu par profil (lot `v2-realisme/L06b`, 05/12/2026, PC)

**Indicateurs (banc).** Avec `--profil` : `profil <haut|bas> : hors-jeu par équipe` (hors-jeu sifflés à l'équipe au profil haut ou bas, par match) et `profil <haut|bas> : hors-jeu pour 100 appels dans le dos` (mêmes hors-jeu rapportés aux appels dans le dos de l'équipe, ticket 16).

**Moteur.** Le coureur d'un appel en arc (section 98) garde son point d'attente pendant une passe vers un autre coéquipier ; une fois plongé, il ne revient plus en arc pour cet appel. Le point d'attente (`off_ball.arc_point`) est aussi décalé de `ARC_SIDE_M` = 4 m le long de la ligne, à l'opposé du ballon (côté fixé au lancement de l'appel, `arc_side`, 5e terme de la mémoire des appels), à `ARC_TOUCH_MARGIN_M` = 1 m au moins de la touche ; le coureur déjà plus avancé que ce point garde sa hauteur.

Séries (100 matchs, graines 0 à 99 ; ± : demi-largeur de l'intervalle à 95 % de l'écart apparié ; fichiers `.scratch/v2-realisme/mesures/L06b-*`) :

| Mesure | `L06` | Après le lot | Écart |
|---|---|---|---|
| Buts par match | 5,16 | 5,07 | − 0,09 ± 0,59 |
| Tirs par équipe | 15,3 | 15,0 | − 0,24 ± 0,71 |
| Hors-jeu par match | 3,67 | 3,75 | + 0,08 ± 0,50 |
| Appels en arc par match / plongées | 459 / 14,6 % | 329 / 19,9 % | − 130 ± 12 / + 5,3 pts ± 0,5 |

Allers-retours (20 matchs, graines 0 à 19 ; script `l06b_allers_retours.py`, un appel suivi de son lancement à sa fin, type au tirage initial) : appels réglés avec au moins un aller-retour 28,9 % → 0,55 % ; demi-tours par appel réglé 1,00 → 0,83 fois ceux des appels non réglés ; tous les appels dans le dos, demi-tours − 12 %.

Profils Off the Ball (50 matchs, une équipe à 99, l'autre à 11) : hors-jeu pour 100 appels dans le dos, profil haut 2,41 contre profil bas 4,52 (− 2,11 ± 1,21, significatif), déjà − 2,11 ± 1,03 sur le moteur du `L06`.
## 100. Consignes par phase et rôles selon la formation (lot `v2-realisme/L07`, tickets `13j` et `13h`, 05/12/2026, PC)

**Moteur.** `13j` : les consignes d'équipe sont réparties en quatre phases (possession, transition offensive, défense placée, transition défensive), avec budget (moyenne des styles actifs par levier, bornée à ± 0,15) et arbitrage des couples contradictoires (moitié de l'écart, couple compté pour ses deux styles) ; sans effet sur le jeu (table des écarts vide jusqu'aux tickets des styles). `13h` : en défense à trois avec trois centraux, latéraux sans catégorie en pistons ; en défense à quatre, au plus un latéral piston. L'ailier intérieur par défaut en défense à trois, essayé puis retiré après la revue de l'expert, est au ticket `L07b`.

Série (100 matchs, graines 0 à 99 ; ± : demi-largeur de l'intervalle à 95 % de l'écart apparié ; fichiers `.scratch/v2-realisme/mesures/L07-13h-*`, état livré `-apres2-100.json`) :

| Mesure | `L06b` | Après le lot | Écart |
|---|---|---|---|
| Buts par match | 5,07 | 5,27 | + 0,20 ± 0,40 |
| Tirs par équipe | 15,0 | 14,9 | − 0,18 ± 0,44 |
| xG neutre par match | — | — | + 0,01 ± 0,22 |
| Hors-jeu par match | 3,75 | 3,83 | + 0,08 ± 0,44 |
| Durée d'une possession (s) | 23,8 | 23,4 | − 0,39 ± 0,32 |

Matchs sans équipe touchée (44) identiques au bit près. Placement (30 demi-matchs) : latéraux des équipes touchées 46,1 → 42,7 m de leur but sans ballon (ligne de cinq), 53,7 → 53,7 m avec ballon (hauteur bornée par la ligne du bloc).

**Essai retiré (ailiers intérieurs par défaut en défense à trois)** : buts + 0,52 ± 0,36, équipes touchées + 0,95 ± 0,57 but marqué pour − 0,02 encaissé, xG neutre + 0,10 ± 0,23 (bruit) mais xG après frappe + 0,50 ± 0,39 : le gain venait de l'exécution des frappes, pas du lieu de tir (fichiers `-apres-100.json`, `-scores-*.json`).

## 101. Gardien : course au contact et placement fin (lot `v2-realisme/L35`, tickets `03m` et `03n`, 06/12/2026, PC)

Indicateurs ajoutés au banc (`scripts/v2_indicators.py`, lecture seule) : « gardien au tir, en placement : vitesse (m/s) » et « posé (part) » (sous 1,5 m/s, hors face-à-face) ; « tirs cadrés jugés, excentré / axe : buts (part) » (tir à 8 m ou plus de l'axe du but : seuil de mesure) ; « tirs cadrés jugés : gardien à contre-pied (part) » (élan qui l'éloigne du ballon à plus de 1 m/s) ; « gardien au tir, Positioning [tranche] : écart à la bissectrice (m) » (pour le `L35c`).

Séries de 100 matchs appariées (PC, `--processus 19`), relevés `.scratch/v2-realisme/mesures/L35-*-100.json` :

| Mesure | `main` | `03m` | `03n` | Lot livré |
|---|---|---|---|---|
| Sorties du gardien par match | 4,66 | 4,14 | 4,08 | 3,99 |
| Sorties disputées gagnées (part) | 11,5 % | 13,0 % | 17,2 % | 16,8 % |
| Ballon à 3 s à l'adversaire après une sortie (part) | 16,8 % | 19,0 % | 18,5 % | 17,6 % |
| Tir adverse dans les 5 s après une sortie (part) | 18,4 % | 18,3 % | 15,2 % | 16,4 % |
| Gardien posé au tir, en placement (part) | — | 73,9 % | 82,2 % | 83,1 % |
| Tirs par équipe | 16,0 | 16,0 | 16,1 | 16,4 |
| Buts par match | 5,75 | 5,72 | 5,45 | 5,83 |

Lot livré contre `main` (apparié) : sorties − 0,67 par match (significatif), sorties disputées gagnées + 3,9 points (bruit), buts + 0,08, tirs + 0,4 par équipe, passes − 5, sorties de but + 0,45 (bruit). Essais mesurés et retirés : marge de 0,5 s au point de contact (sorties disputées gagnées 14 % → 7 %, demi-tours probables), justesse selon Positioning (tirs + 1,9 par équipe, sorties de but + 2,5 : le tireur lit la place exacte du gardien), reportés aux `L35b` et `L35c`. Sonde des sorties : `.scratch/v2-realisme/mesures/L35-sonde-sorties.py`.

## 102. Gardien : sortie engagée (ticket `v2-realisme/L35b`, 06/12/2026, PC)

Indicateur ajouté au banc (`scripts/v2_indicators.py`, lecture seule) : « gardien : demi-tours en sortie » (passage de `sortie` à « placement, ballon libre laissé » : le ballon est encore libre à sa portée, il y renonce), par match et en part des sorties.

Séries de 100 matchs appariées (PC, `--processus 19`), relevés `.scratch/v2-realisme/mesures/L35b-*-100.json` :

| Mesure | `main` | Sortie engagée (livré) | + course au point de contact (retiré) |
|---|---|---|---|
| Demi-tours en sortie (part des sorties) | 29,1 % | 3,7 % | 2,3 % |
| Sorties du gardien par match | 3,99 | 4,10 | 3,91 |
| Sorties disputées gagnées (part) | 16,8 % | 26,2 % | 20,9 % |
| Sorties réussies (part) | 17,5 % | 27,6 % | 22,5 % |
| Ballon à 3 s à l'adversaire après une sortie (part) | 17,7 % | 13,9 % | — (+ 3,1 points apparié) |
| Tir adverse dans les 5 s après une sortie (part) | 16,4 % | 15,7 % | — (+ 1,7 point apparié) |
| Buts par match | 5,83 | 5,72 | 5,87 |

Sortie engagée contre `main` (apparié) : demi-tours − 27,5 points, sorties disputées gagnées + 9,1 points (IC [3,4 ; 14,7]), sorties réussies + 10,5 points (significatifs) ; ballon à l'adversaire − 3,1 points, buts − 0,11, tirs + 0,17 par équipe (bruit). La course vers le point de contact, mesurée ensuite, va dans le mauvais sens sur tous les indicateurs des sorties (bruit) : retirée.

## 103. Gardien : justesse du placement selon Positioning (ticket `v2-realisme/L35c`, 06/12/2026, PC)

Aucun indicateur nouveau : « gardien au tir, Positioning [tranche] : écart à la bissectrice » (section 101) sert ici. Séries de 100 matchs appariées (avant : `L35b-c1-apres-100.json` ; après : `L35c-apres-100.json`).

| Mesure | Écart apparié |
|---|---|
| Tirs par équipe (16,43 → 16,95) | + 0,51 (bruit) |
| Sorties de but par match | + 0,27 (bruit) |
| Écart à la bissectrice au tir | + 0,07 m (significatif) |
| Gardien posé au tir | − 1,1 point (bruit) |
| Buts par match | + 0,35 (bruit) |

Essai A/B (Positioning des seuls gardiens forcé, `L35c-ab-100.json`) : écart à la bissectrice au tir 0,73 m à 25, 0,58 m à 80 (intervalles disjoints). Le changement 3 du `L35` (tireur lisant la place exacte) donnait + 1,9 tir par équipe et + 2,5 sorties de but ; un tireur qui décide sans voir l'erreur les ramène dans le bruit.

## 104. Gardien : tir masqué et départ anticipé (lot `v2-realisme/L36`, tickets `05k` et `03l`, 06/12/2026, PC)

Indicateurs nouveaux (`scripts/v2_indicators.py`, tirs cadrés jugés par le gardien) : « masqués (part) », « masqués : buts (part) », « non masqués : buts (part) », « masqués : retard du gardien (s) » ; « gardien plongeon / pas / figé / contre-pied (part) » (réaction tracée, `ShotEvent.keeper_reaction`) ; « départ anticipé du gardien (part) » et conversion selon le côté lu (« bon côté », « contre-pied ») ; « buts sur tir cadré jugé : sans plongeon (part) ».

| Mesure | Avant | Après `05k` | Après `03l` |
|---|---|---|---|
| Buts par match | 6,07 | 5,30 | 5,46 |
| Tirs cadrés (part) | 38,4 % | 35,3 % | 35,0 % |
| Cadrés jugés masqués (part) | 6,8 % | 8,3 % | 9,2 % |
| Conversion masqués / non masqués | 48,9 / 45,6 % | 60,4 / 40,8 % | 55,1 / 44,1 % |
| Départ anticipé / contre-pied (part des cadrés jugés) | — | — | 10,7 / 4,0 % |

Séries de 100 matchs appariées (`L36-05k-avant-100.json`, `L36-05k-apres-100.json`, `L36-03l-apres-100.json`). Le tir masqué baisse les buts (− 0,77, significatif) : le tireur tire davantage dans des situations encombrées (part cadrée − 3,3 points, contres + 1,5 point) ; à surveiller.

## 105. Gardien : détente et garde-fous de la frappe (lot `v2-attributs-restants/L37`, tickets `03d` et `v2-realisme/32`, 06/12/2026, PC)

Indicateurs nouveaux (`scripts/v2_indicators.py`, lignes « garde-fous » du rapport de `measure_v2`), à rapporter avant et après par chaque ticket du chantier de la frappe : tirs au-delà de 25 et 30 m ; « tir-passe » (tir au-delà de 25 m alors qu'un partenaire non hors-jeu avait une occasion au moins double et 0,10 de plus, passe sûre à 0,8) ; suites de tirs lointains en moins de 20 s ; occasions franches (10 m ou moins, angle de 25° ou plus, personne au contact ni sur la ligne de tir), tirées ou refusées et leur suite (passe, perte) ; cohérence chance estimée au tir / buts par zone (surface, hors surface à 25 m ou moins, au-delà) ; buts par tir cadré ; arrêts relâchés ; buts sur second ballon (10 s après un arrêt repoussé).

| Garde-fou (100 matchs, `L37-garde-fous-100.json`) | Valeur |
|---|---|
| Tirs au-delà de 25 m / 30 m, par match | 1,93 / 0 |
| Tir-passe, par match (part des tirs au-delà de 25 m) | 0,25 (13 %) |
| Occasions franches par match ; refusées (part) | 1,35 ; 18,5 % |
| Cohérence chance estimée / buts : surface, hors surface (25 m ou moins), au-delà | 19,7 / 19,9 % ; 8,3 / 7,2 % ; 5,1 / 4,1 % |
| Buts par tir cadré ; arrêts relâchés ; buts sur second ballon par match | 44,7 % ; 2,0 % ; 0,08 |

Détente (Agility, vitesse du plongeon) : effet global nul sur 100 matchs appariés (buts − 0,02, bruit ; `L37-comparaison.txt`), les gardiens de Ligue 1 étant proches de la référence (65) ; chance de but estimée d'un tireur seul dans la surface 24,7 % face à Agility 25, 21,3 % face à 85 (`L37-grille-agility.txt`).

## 106. Passe : loi d'écart continue (lot `v2-realisme/L38a`, ticket `23a`, 06/12/2026, PC)

Le tirage tout ou rien de la passe (précise ou ratée, avec une erreur uniforme de dosage) devient un écart continu au point visé : angle et longueur tirés selon la note de l'exécution et la pression ; la chance évaluée lit la même loi (part dans la zone du receveur). Série appariée de 100 matchs, avant `L37-garde-fous-100.json` (même moteur que `main`), après `L38a-apres-100.json`, comparaison `L38a-comparaison.txt` :

| Indicateur | Avant | Après |
|---|---|---|
| Passes réussies (part) | 84,1 % | 84,9 % |
| Passes longues réussies (part) | 58,7 % | 66,0 % |
| Passes par match ; de première | 1 293 ; 176 | 1 346 ; 198 |
| Chance évaluée / non perdue (toutes les passes) | 86,1 / 86,3 % | 86,0 / 87,2 % |
| Longs ballons du gardien gardés, en jeu | 44,1 % | 36,4 % |
| Buts par match | 5,44 | 5,41 |

Critère du lot tenu (passes réussies à ± 3 points : + 0,8). Passes longues mieux réussies (+ 7,3 points) : la distance n'ajoute plus de difficulté au-delà de l'écart angulaire ; la chance évaluée sous-estime désormais la passe non perdue d'environ 1,2 point (tables de coupe et passe ratée non perdue provisoires) : les deux sont repris au `L38b` (remesure des tables, calibration par tranche). Longs ballons moins nombreux et moins gardés (réserve A3 de l'expert) : relances longues − 1,3 par match, longs ballons du gardien gardés en jeu 44,1 → 36,4 % (bruit à 100 matchs, ± 10 points), part des longs ballons du défenseur sous pressing 45,5 → 31,4 % ; ils retombent désormais sur le point tiré et non sur le receveur, et la précision en l'air baisse (k = 0,44 aurait gardé l'ancien niveau en l'air, 0,75 retenu) ; valeurs plausibles (35 à 45 % de longs ballons du gardien gardés), réexaminées au `L38b`. Jeu de première + 21 passes par match (réserve A2 : la pénalité divise l'écart et pèse peu à courte distance), à suivre au `L38b` ou au `36a`.

## 107. Physique du ballon : effet, rotation, relevé (lot `v2-realisme/L29`, tickets `14b`, `14c`, `14d`, 07/12/2026, PC)

Enroulé (Magnus, `v2engine/effet.py`) livré sans geste qui le choisit (premier usage au `L39`) ; rétro de 6 tr/s sur les frappes aériennes du pied, qui réduit la vitesse gardée au premier rebond. Série appariée de 100 matchs (`L29-avant-100.json`, `L29-apres-100.json`, `L29-comparaison.txt`) : buts 5,41 → 5,17 (bruit), passes réussies 84,87 → 84,88 %. Relevé de 50 matchs (`scripts/mesure_ballon.py`, `L29-ballon-50.json`) :

| Type | Par match | Distance moy. / p90 (m) | Durée moy. (s) | Vitesse départ / arrivée (m/s) | Écart latéral max |
|---|---|---|---|---|---|
| Passe au sol | 1 251 | 11,5 / 19,5 | 1,15 | 11,9 / 7,8 | 0 |
| Passe aérienne | 28,7 | 33,4 / 49,2 | 2,67 | 18,0 / 9,0 | 0 |
| Tir | 28,5 | 12,6 / 21,2 | 0,47 | 30,0 / 25,4 | 0 |
| Autre (dévié, raté, renvoi) | 67,9 | 7,2 / 17,9 | 1,76 | 5,9 / 2,8 | 2,45 m |

Premier rebond des passes aériennes : vitesse gardée 0,807 en moyenne (165 rebonds ; 0,85 avant le lot). Passes au sol nombreuses (réel : environ 900 par match pour les deux équipes), à suivre au `L38b`.

## 108. Passe : remesure des tables et calibration de la chance évaluée (lot `v2-realisme/L38b`, ticket `23a`, 07/12/2026, PC)

Tables de coupe, coupe imprévue et passe ratée non perdue remesurées sur la loi d'écart continue du `L38a` (sonde de 100 matchs, 129 349 passes au sol), par maximum de vraisemblance sur l'issue de la passe ; ombre de 0,8 entre adversaires (un seul touche le premier) ; tranche près du receveur (adversaire dans son dos, 4,8 % sous 1 m). Calibration sur 7 tranches de chance évaluée, contrôle sur 100 autres matchs (indices 200 à 299), passes au sol :

| Chance évaluée | Passes | Évaluée | Non perdue [IC 95 %] |
|---|---|---|---|
| [0 ; 0,5[ | 2 545 | 0,350 | 0,387 [0,369 ; 0,407] (hors) |
| [0,5 ; 0,7[ | 12 046 | 0,624 | 0,630 [0,621 ; 0,639] |
| [0,7 ; 0,8[ | 15 904 | 0,740 | 0,747 [0,740 ; 0,753] |
| [0,8 ; 0,85[ | 10 000 | 0,826 | 0,828 [0,820 ; 0,835] |
| [0,85 ; 0,9[ | 13 121 | 0,881 | 0,878 [0,872 ; 0,883] |
| [0,9 ; 0,95[ | 22 912 | 0,922 | 0,924 [0,920 ; 0,927] |
| [0,95 ; 1] | 53 786 | 0,980 | 0,979 [0,978 ; 0,980] |

Avant le lot : les 7 tranches hors de l'intervalle (chance trop basse). Série appariée de 100 matchs (avant `L29-apres-100.json`, après `L38b-apres-100.json`, `L38b-comparaison.txt`) : passes réussies 84,88 → 84,99 % ; écart évaluée / non perdue de l'indicateur − 1,21 → − 0,39 point ; passes longues réussies 66,3 → 66,2 % (repère réel 50 à 60 % : l'exécution les réussit, la chance les décrit juste) ; passes de première 195 → 189 par match ; longs ballons du gardien en jeu 2,1 → 3,6 par match, gardés 39,0 → 43,1 % ; buts 5,17 → 5,52 (bruit, ± 0,62). Ballons en l'air hors de la calibration : évalués sans la retombée disputée (`decision.LONG_BALL_WON`), centres évalués 0,975 et gardés 0,574.

## 109. Joueur libre : options offensives évidentes ignorées (lot `v2-realisme/L42a`, ticket `30a`, 08/12/2026, PC)

Mesure seule (`v2engine/joueur_libre.py`, `Collector.on_free_player`, `measure_v2.free_player_report`) ; jeu inchangé (50 matchs : les 3 722 indicateurs existants identiques à `main`, match par match). Option évidente : coéquipier de champ libre (`bloc.FREE_M`, 9 m), plus près du but ou dans un couloir extérieur, passe au sol réussie à `OPEN_LANE_PROBABILITY` au moins, pas hors-jeu ; lue sur le monde réel à chaque décision (deux par seconde balle au pied : une même option est comptée à chaque décision où elle reste évidente). 50 matchs (`L42a-apres-50.json`) :

| Indicateur | Valeur [IC 95 %] |
|---|---|
| Décisions avec une option évidente | 50,5 % [49,2 ; 51,9] |
| Option évidente jouée, quand il y en a une | 20,4 % [19,8 ; 21,1] |
| Cause : envisagée, moins bien notée (écart moyen 0,36) | 41,8 % des ignorées |
| Cause : hors portée de Vision | 34,9 % |
| Cause : mieux notée, perdue à l'erreur de perception (Decisions) | 18,2 % |
| Cause : perception des adversaires (08) ; relance longue seulement ; passe clé non repérée ; contre-attaque ; hors-jeu perçu | 2,6 ; 1,2 ; 1,0 ; 0,2 ; 0 % |
| Joué à la place : conduite ; passe en retrait ; latérale ; vers l'avant | 35,5 ; 22,4 ; 18,6 ; 18,6 % |
| Perdues dans les 5 s : option ignorée ; option jouée ; sans option | 25,8 ; 16,7 ; 26,5 % |
| 3 adversaires ou plus à 9 m du point visé : perdues dans les 5 s ; autres | 35,8 ; 27,9 % |
| Passes de plus de 30 m, Vision 46 à 64 ; 65 et plus | 0,8 ; 10,4 % |
| Changements de côté, Vision 46 à 64 ; 65 et plus | 1,2 ; 8,1 % |

Banc de profils Vision 75 / 40 (50 matchs, `L42a-profil-vision-75-40-50.json`), écart haut − bas par match : passes de plus de 30 m + 12,9 points [12,1 ; 13,6] (13,5 contre 0,7 %), changements de côté + 9,2 [8,7 ; 9,8], passes progressives + 10,1 [9,3 ; 10,8], passes entre les lignes − 9,4 [− 11,5 ; − 7,3], options évidentes ignorées par décision + 0,05 [− 0,02 ; 0,11] (aucune différence). Vision × Flair : à Vision 75, Flair ne change ni les passes longues ni les changements de côté (13,9 à 15,3 % ; 9,1 à 10,0 %).

## 110. Joueur libre : espace devant le receveur et repérage hors portée (lot `v2-realisme/L42b`, ticket `30b`, 08/12/2026, PC)

Deux changements : 1) une passe au sol (pas en profondeur) vers un receveur plus avancé que le porteur compte la moitié du gain jusqu'au dernier point libre devant lui (`decision.SPACE_SHARE`), les adversaires ayant l'avance du trajet du ballon (`possession.pass_travel_s`) ; 2) un coéquipier de champ libre au-delà de la portée de Vision, à portée de passe, est repéré avec une chance croissante avec Vision (`decision._FREE_SPOT` : 40 → 7 %, 55 → 18 %, 75 → 41 %). 100 matchs appariés : `L42b-avant-100`, `L42b-1c-apres-100` (changement 1, première version, sans le trajet du ballon), `L42b-2c-apres-100` (les deux, première version, rejetée au passage 1 de l'expert), `L42b-3-apres-100` (version finale). Parts agrégées.

| Indicateur | Avant | Première version | Finale |
|---|---|---|---|
| Option évidente jouée, quand il y en a une | 20,5 % | 22,0 % | 21,5 % |
| Cause : envisagée, moins bien notée ; hors portée de Vision (part des ignorées) | 42,3 ; 34,4 % | 46,7 ; 28,6 % | 46,6 ; 28,4 % |
| Perdues dans les 5 s : option jouée ; ignorée | 16,8 ; 25,4 % | 17,6 ; 26,0 % | 17,3 ; 25,2 % |
| Passes de plus de 30 m, Vision 46 à 64 ; 65 et plus | 0,8 ; 10,2 % | 3,3 ; 10,9 % | 3,1 ; 10,5 % |
| Changements de côté, Vision 46 à 64 | 1,2 % | 3,2 % | 3,1 % |
| Passes en retrait (part des passes) | 41,4 % | 39,6 % | 41,7 % |
| Passes longues (part des passes) | 5,1 % | 6,2 % | 6,0 % |
| Passes réussies | 84,8 % | 84,1 % | 84,6 % |
| Pertes de balle par match | 240 | 249 | 242 |
| Buts ; grosses occasions par match | 6,1 ; 170 | 6,3 ; 173 | 5,9 ; 175 |

Version finale contre l'avant : option évidente jouée + 1,0 point [0,6 ; 1,4] ; passes réussies, pertes de balle, perdues dans les 5 s, buts : intervalles contenant 0. Le repérage porte l'essentiel du gain ; l'espace devant le receveur, une fois le trajet du ballon compté, ne coûte plus rien et rapporte peu.

Banc de profils Vision 75 / 40, version finale (50 matchs, `L42b-3-profil-vision-75-40-50.json`), écart haut − bas par match : passes de plus de 30 m + 12,3 points [11,6 ; 13,0], changements de côté + 8,5 [8,0 ; 9,0], passes progressives + 10,0 [9,3 ; 10,7], entre les lignes − 9,3 [− 10,8 ; − 7,8], options évidentes ignorées par décision + 0,07 [0,01 ; 0,13] (Vision 75 en voit davantage, et en ignore un peu plus). Cibles du `L42a` non atteintes (30 % d'options jouées, 4 % de passes longues à Vision 46 à 64, écart de 0,15) : reportées au `L43` (décision du propriétaire du 08/12/2026).

## Alignement de la dernière ligne (`L54a`, 23/12/2026)

Sonde `scripts/sonde_alignement_ligne.py`, lecture seule, 100 matchs (graines 0 à 99, PC). Écart en profondeur entre la médiane des défenseurs de métier et le plus reculé d'entre eux, ballon en jeu tenu par un adversaire, relevé toutes les 0,5 s ; ligne 18 de la porte 2 (rouge si hausse hors de + 5 %).

| Indicateur | Porte 1 (`236986c`) | Porte 2 (`256fb3e7`) |
|---|---|---|
| Alignement, ballon tenu par l'adversaire à plus de 25 m du but | 2,91 m | 2,83 m |
| Alignement, ballon à 25 m ou moins du but | 4,51 m | 4,10 m |
| Passes adverses avec un attaquant gardé en jeu par le plus reculé seul | 25,7 % | 26,4 % |

Aucun repère réel n'est inscrit pour ces trois valeurs : elles servent à la comparaison entre portes.

## Rapport défensif comparé au réel (`L54b1`, 24/12/2026)

Script `scripts/rapport_defensif.py`, lecture seule, 100 matchs (graines 0 à 99, PC, moteur du `L195`) ; réel : 20 matchs SkillCorner, 2 Metrica (contrôle), 1 517 StatsBomb (2015/16, quatre championnats). Le même code lit le moteur et le réel.

**Relevé** : toutes les 0,5 s, ballon tenu par un joueur de champ adverse, hors coups de pied arrêtés ; distances au but défendu ; ligne : défenseurs de métier (centraux, latéraux, pistons), quatre au moins. **Issue** : écart relatif, matchs rééchantillonnés, intervalle à 95 % : entièrement au-delà de ± 20 %, écart signalé ; en deçà, ordre de grandeur ; sinon non tranché (convention d'instrument, DEC-267).

| Indicateur | Définition | Moteur | Réel | Écart | Issue |
|---|---|---|---|---|---|
| Trou dans la ligne | plus de 18 m en largeur entre deux voisins, ballon à 25-40 m | 17,5 % | 7,2 % | + 142 % [+ 98 ; + 211] | écart signalé |
| Défenseur en retard | plus de 3 m derrière la médiane, ballon à 25-40 m | 50,0 % | 13,0 % | + 285 % [+ 223 ; + 359] | écart signalé |
| Attaquant gardé en jeu | par le défenseur le plus reculé seul, au départ d'une passe | 26,7 % | 17,3 % | + 54 % [+ 42 ; + 69] | écart signalé |
| Attaquant libre dans la surface | en jeu, à plus de 3 m, ballon à 25 m ou moins | 33,8 % | 41,9 % | − 19 % [− 25 ; − 12] | non tranché, fragile |
| Axe vide | aucun joueur de champ à 16,5-30 m, 11 m de part et d'autre, ballon à 25-40 m | 35,4 % | 3,1 % | × 11 | écart signalé |
| Largeur | ballon dans l'axe, à 40-70 m | 36,5 m | 36,7 m | − 1 % [− 3 ; + 2] | ordre de grandeur |
| Fautes près de son but | à 35 m ou moins, surface comprise, part des fautes | 25,8 % | 20,1 % | + 28 % [+ 19 ; + 39] | non tranché |
| Hors-jeu | sifflés, par match | 4,44 | 4,47 | − 1 % [− 11 ; + 10] | ordre de grandeur |
| Relances | passes du jeu courant des défenseurs réussies | 89,1 % | 78,9 % | + 13 % [+ 12 ; + 13] | ordre de grandeur |
| Ballons perdus | dans le jeu, repris à 35 m ou moins de son but, par match | 8,2 | 10,9 | − 25 % [− 30 ; − 19] | non tranché |
| Tir après une perte | tir adverse dans les 10 s de ces pertes | 36,8 % | 16,7 % | + 120 % [+ 97 ; + 144] | écart signalé |
| Buts sur coup de pied arrêté | 15 s ou moins, ou penalty, part des buts | 6,9 % | 31,2 % | − 78 % [− 84 ; − 71] | écart signalé |
| Buts en contre | 15 s ou moins après la reprise du ballon | 26,3 % | 29,5 % | − 11 % [− 23 ; + 1] | non tranché |
| D-57 | ballon au ras de la ligne : attaquant libre à 3 m dans la zone 9-20 m | 38,1 % | 70,7 % | − 46 % [− 59 ; − 26] | écart signalé (non contrôlé) |
| D-59 | réception dans l'axe devant la surface, personne à 5 m | 17,2 % | 54,2 % | − 68 % [− 73 ; − 61] | écart signalé (non contrôlé) |
| D-74 | attaquant sans ballon à 25-40 m, libre à 5 m | 45,6 % | 47,5 % | − 4 % [− 8 ; + 1] | ordre de grandeur |

**Moteur seul** : 0,5 sortie en chaîne de deux centraux et 7,0 avec un latéral par match ; défenseur attiré hors de sa zone sans presser 49 fois par match (92 s) ; attaquant à la limite de la ligne au départ de la passe : 10,1 % des passes de 0 à 0,3 m, 6,1 % de 0,3 à 0,5 m ; buts : 15,5 % en face-à-face, 8,7 % sur passe dans le dos.

**Lecture d'après série, non déclarée** (`L54b1-hauteur-ligne.log`, 18 matchs) : ballon à 30-35 m, ligne à 29,5 m de son but contre 21,1 m au réel ; à 50-55 m, 37,9 contre 34,2 m.

**Limites** : positions estimées hors de l'image (SkillCorner), autres championnats et saisons que le moteur ; une part élevée cache l'écart sur son complément (relances ratées : 10,9 % contre 21,1 %, deux fois moins qu'au réel).

## Hauteur de la ligne près du but (`L196`, 24/12/2026)

Sonde `scripts/sonde_ligne_reelle.py`, lecture seule, 36 matchs (graines 100 à 135, PC, moteur du `L195`) contre 20 matchs SkillCorner et 2 Metrica. Mêmes instants que le rapport défensif du `L54b1` ; écart = moyenne au moteur moins moyenne au réel, trois tranches de 5 m du ballon (25 à 40 m) à poids égal, matchs rééchantillonnés, intervalle à 95 %.

| Indicateur | Moteur moins réel |
|---|---|
| Défenseurs de métier, SkillCorner | + 6,09 m [5,39 ; 6,69] |
| Quatre derniers joueurs, SkillCorner | + 5,38 m [4,68 ; 5,99] |
| Metrica, deux matchs | + 6,22 et + 6,31 m |
| Effet de la pression sur la hauteur | + 0,38 m [- 0,14 ; 0,92] (non établi) |
| Part du ballon suivie, ballon de 10 à 70 m | 0,49 contre 0,63 : - 0,13 [- 0,17 ; - 0,11] |
| Axe vide devant la surface | 28,6 % contre 2,8 % |

**Essai à blanc** (part du ballon à 0,63, mêmes graines, moteur non modifié) : descente 0,71 m [0,47 ; 0,93], axe vide 0,82 fois la base [0,79 ; 0,86] ; insuffisant, rien n'est codé (DEC-270).

**Limites** : l'axe vide n'est pas celui du `L54b1` (35,4 %) : tranches de ballon à poids égal et autres graines ; place voulue par un joueur réel inobservable ; au-delà de 75 m, les deux sources réelles se contredisent.

## Dernière ligne : défenseur qui traîne, trous, recul (`L54b2a`, 24/12/2026)

Sonde `scripts/sonde_derniere_ligne.py`, lecture seule, 100 matchs (graines 0 à 99, PC, moteur du `L195`) contre 20 matchs SkillCorner et 2 Metrica ; instants du `L54b1`, quatre défenseurs de métier au moins. Position de chaque défenseur partagée exactement en termes (cibles recalculées : 1,05 million, écart 0,0 m). Intervalles à 95 %, matchs rééchantillonnés.

| Ballon à 25-40 m | Moteur | Réel | Cause principale (m, part de l'excès) |
| --- | --- | --- | --- |
| Retard du plus reculé sur la médiane | 3,58 m | 1,67 m | marquer, 1,18 (61,8 % [57,4 ; 67,0]) |
| Plus grand écart entre voisins | 14,71 m | 12,46 m | place dans la forme, 1,47 (65,7 % [56,9 ; 72,2]) |
| Écart à la place, « il la rejoint, elle descend » | 0,75 m [0,74 ; 0,77] | sans objet | sous le seuil de 0,8 m |
| Part du recul à 3 s déjà faite (moyenne à 1 et 2 s) | 35,6 % | 45,4 % | écart - 9,8 points [- 10,8 ; - 8,7] ; Metrica - 10,5 |
| Même part, pour le ballon | 66,4 % | 58,1 % | + 8,3 points [7,4 ; 9,1] : notre ballon avance plus tôt, l'écart des défenseurs n'est pas à eux seuls |

**À 40-70 m** (sans décider) : retard 2,85 contre 1,84 m, course vers la place 0,85 m, Positioning 0,63 ; écart entre voisins 15,79 contre 13,47 m, aucune cause nommée.

**Lectures ajoutées après la série, sans décider** : recul 3 s après une avance du ballon, à strates égales : 3,2 m pour 15,9 m de ballon contre 8,7 m pour 18,4 au réel ; en moyennes brutes du moteur, place 4,2 m, joueurs 3,5 m, ballon 14,5 m ; écarts par paire de postes (`L54b2a-ecartements.log`, joueurs du moteur sur 18 matchs de 45 min, sans intervalle ; ballon dans l'axe 48 % des instants contre 16 % au réel) : deux centraux 11,0 m contre 8,6, central-latéral 8,6 contre 9,3, largeur 27,5 contre 27,2, et 28,1 contre 23,0 ballon dans l'axe. Mouvement de la place inconnu (2,2 % des relevés) : - 0,01 m, sans effet sur la troisième ligne.

**Limites** : le retard réel n'est pas partageable, il est retiré de la seule place dans la forme : les autres parts dépassent 100 % ensemble ; places à ne pas comparer à des joueurs (places de deux centraux : 14,9 m ; joueurs : 9,2 m, ballon dans l'axe).

## Coulissement, largeur selon la place du ballon, demi-tours (`L54b2b`, 24/12/2026)

Sondes `scripts/sonde_coulissement.py` et `scripts/suivi_lateral.py` ; relevé `L54b2b-lecture.log` (100 matchs, graines 0 à 99, PC, moteur `9a55a608` ; 20 matchs SkillCorner, 2 Metrica).

| Grandeur | Moteur | Réel (SkillCorner) | Écart |
|---|---|---|---|
| Part du déplacement latéral du ballon suivie en 5 s, côté faible, joueurs à l'image | 0,28 | 0,32 | - 14,6 % [- 17,6 ; - 11,8] |
| idem, positions estimées comprises | 0,28 | 0,30 | - 8,0 % [- 10,7 ; - 5,3] |
| Côté fort, joueurs à l'image | 0,17 | 0,26 | - 34,4 % [- 36,8 ; - 32,0] |
| Largeur de l'équipe qui défend, ballon à 25-40 m, défense placée, axe | 34,4 m | 30,3 m | + 4,1 m [3,1 ; 4,9] |
| idem, demi-couloir | 32,2 m | 32,8 m | - 0,6 m [- 1,6 ; 0,4] |
| idem, couloir extérieur | 31,5 m | 35,7 m | - 4,2 m [- 4,8 ; - 3,6] |
| Demi-tours par joueur et par 90 min de ballon en jeu | 754 | 220 (Metrica 110, moteur 729) | + 242 % [229 ; 256] |

- **Côté faible** : le joueur part du côté opposé à celui où le ballon finit ; fenêtres hors arrêts, ballon déplacé de 8 m ou plus, poids du réel. Ce n'est pas la ligne 6 de la porte 2 (côté d'arrivée, arrêts compris : 0,2539 et 0,2252), relevée à part pour le contrôle.
- **Demi-tour** : 1 m ou plus en ligne droite dans la seconde avant et dans la seconde après, plus de 90°, positions lissées sur 0,5 s ; un seul cas par seconde. Le lissage des fournisseurs avant publication, inconnu, peut effacer de vrais demi-tours.
- **Déplacement du bloc de l'axe au couloir** : la vraie équipe s'étire (+ 5,4 m), la nôtre se tasse (- 2,9 m).

## Niveaux et profils de défenseurs (`L54c`, 25/12/2026)

Sonde `scripts/sonde_profils.py` (contrat : DEC-277). Tous les centraux, ou tous les latéraux, d'une équipe reçoivent les notes d'un niveau ou d'un profil après la composition ; les autres défenseurs des deux équipes sont à la médiane de leur poste. Notes : dixième centile, médiane et neuvième décile des titulaires de Ligue 1. Seuils d'instrument, jamais des cibles.

| Indicateur | Définition | Bras neutre (PC, 36 matchs) |
|---|---|---|
| Tacles tentés | debout ou glissés, par 30 min de ballon tenu par un joueur de champ adverse | 5,2 |
| Duels gagnés | tacle gagné (ballon contré compris), contournement ou crochet arrêté, même unité | 3,1 |
| Fautes par tacle | tacles sifflés / tacles tentés | 0,55 |
| Part des duels gagnés | duels gagnés / duels disputés (tacle tenté, contournement ou crochet subi) | 0,43 |
| Passes coupées | premier toucher d'un défenseur sur une passe adverse, remises exclues, pour 100 passes adverses | 1,9 |
| Passes qui cassent une ligne | 10 m gagnés, 3 adversaires dépassés, reçues, pour 100 passes du groupe | 13,9 |
| Passes vers l'avant | 10 m gagnés ou plus, reçues, pour 100 passes du groupe | 18,4 |
| Pertes sous pression | conduites avec un adversaire à 3 m ou moins, ballon perdu par l'équipe en 5 s | 0,17 |
| Distance à la place | à `Bloc.reference`, défense placée, joueurs qui tiennent ou rejoignent leur place (proxy) | 3,7 m |
| Couloir tenu | réceptions adverses dans le couloir du latéral, à 35 m ou moins du but, lui à 3 m ou moins | 0,15 |
| Axe libre (sans vote) | réceptions adverses à 20,16 m ou moins de l'axe, à 35 m ou moins du but, sans central ni latéral à 3 m ou moins ; un milieu proche n'est pas vu | 0,71 |

Comparaison : écart / moyenne des deux bras, graines rééchantillonnées ensemble, intervalle par affiche à côté. `scripts/mesure_duels.py` ne se lit plus depuis le tacle glissé (`L19`, 07/12/2026) : il ferme toutes les confrontations à chaque pas.

## Fidélité aux attributs, défense (`ATT-02a`, 25/12/2026)

Sonde `scripts/sonde_fidelite.py` (contrat : DEC-278) ; niveaux au pilote, vraies notes, 36 matchs, PC. Verdicts : `docs/ATTRIBUTS_VISIBLES.md`, tableau 5. Seuils d'instrument, jamais des cibles.

| Indicateur | Définition | Vraies notes |
|---|---|---|
| Duels gagnés, équipe | duels gagnés / duels disputés (définition du `L54c`), dix joueurs de champ | 30,8 % |
| Distance de marquage | marqueur côté but à son attaquant, celui-ci à 25 m ou moins du but ; suiveurs du pressing écartés | 4,16 m |
| Distance à la place, équipe | à `Bloc.reference`, défense placée | 5,00 m |
| Retard du plus reculé | défenseur le plus reculé sur la médiane de la ligne, ballon à plus de 25 m du but | 2,90 m |
| Passes coupées ; lues | premier toucher d'un joueur de champ sur une passe adverse, pour 100 ; dont le joueur l'avait lue (`ball.readers`) | 10,6 ; 5,0 |
| Vitesse du presseur | presseur désigné, à plus de 3 m du porteur | 4,53 m/s |
| Départs du bloc | intentions « quitte le bloc », deux à moins d'une seconde n'en font qu'une, par 30 min de ballon adverse | 153 |
| Fautes | sifflées ou laissées à l'avantage, par 30 min de ballon adverse | 17,4 |

## Fidélité aux attributs, gardien (`ATT-02b`, 25/12/2026)

Rejeu des gestes réels du gardien avec sa note à 60 puis à 85 (`scripts/sonde_gardien.py`, 108 matchs, graines 2900 à 3007), contrôle en match sans vote (108 matchs, graines 3010 à 3063, sept notes ensemble) ; PC. Rejeu à la vraie note identique au match sur 1 429 tirs, 1 889 relances et 7 218 ballons libres. Définitions et formules : fiche `ATT-02b` ; valeurs : `docs/ATTRIBUTS_VISIBLES.md`, tableau 6. Visibles : One on Ones, Handling, Rushing Out, Eccentricity ; Reflexes établi sur le même tir, juste sous le seuil, non retrouvé en match (+ 3,1 % [− 6,4 ; + 12,8] ; 595 tirs cadrés subis à 85, 741 à 60) ; Kicking non tranché en match ; Throwing suspendu (DEC-279).

Face-à-face contre le réel, lecture seule : la règle du moteur (`shooting.one_on_one`) appliquée à 1 517 vrais matchs (StatsBomb, 2015/16) donne 1,65 tir par match, dont 1,02 cadré ; moteur 3,04 (série du `L54a2`) et 1,6 (pilote d'`ATT-02b`). Part des tirs cadrés 12 % contre 13 % : le surplus suit celui des tirs (`mesures/ATT-02b-face-a-face-reel.txt`). Jamais une cible avant `L80`.

## Fidélité aux attributs, Throwing seul en match (`ATT-02e`, 25/12/2026)

216 matchs (108 graines, 3220 à 3327, deux sens), PC, `scripts/sonde_gardien.py lancer` ; seule la note de Throwing des deux gardiens change. Relances à la main encore à l'équipe 5 s après : 94,7 % à 85 (22 pertes sur 418), 96,3 % à 60 (16 sur 428), − 1,6 % [− 4,3 ; + 1,1]. Suspension levée par la règle écrite avant la série, à 0,1 point du seuil (DEC-282) ; une petite baisse n'est pas exclue, et la série ne montre pas que Throwing aide. Partenaire à 12,6 et 12,7 m, son adversaire le plus proche à 10,0 et 9,7 m : l'hypothèse du partenaire plus risqué n'est pas appuyée.

## Coût du virage dans les choix de la défense (`L164c1`, 25/12/2026)

100 matchs, graines 0 à 99, PC, 30 711 décisions rejugées par un temps d'arrivée exact (`l164c_instrument.py`). Décisions changées : chasseur de ballon libre 5,1 % [4,3 ; 5,8], lecteur de passe 4,0 % [3,3 ; 4,6], presseur (vrais choix) 2,3 % [1,7 ; 3,1], autres familles de 1,2 à 1,8 %. Demi-tour dans la seconde après une prise de rôle : presseur 33,5 %, couverture 29,7 %, marquage 29,6 %, compensation 19,6 % (base du `L164c2`). DEC-285.

## Freinage compté dans le temps d'arrivée (`L164c2`, 25/12/2026)

PC, 100 matchs appariés (graines 0 à 99), rejeu des alertes sur les graines 100 à 199. Choix de la défense en désaccord avec le temps exact 2,35 → 0,54 %. Chasseur d'un ballon libre qui court à contresens 9,00 → 6,08 % (rejeu 8,85 → 6,09 ; 82 % des cas à 2 m ou moins du ballon ; vitesse du ballon comprise, il ne s'éloigne guère moins : 33,2 → 32,4 %). Lecteurs par passe au sol 0,336 → 0,263 ; part des passes au sol à travers un adversaire du couloir qui passent (D-21) 0,641 → 0,697. Demi-tour dans la seconde du presseur 33,5 → 28,0 %, couverture 29,7 → 23,6 %, compensation 19,6 → 13,6 %, marquage inchangé. Grappes 7,61 → 7,24 %. Relais réels du presseur 305 → 366 par match (rejeu), chasseur sur ballon libre 18,1 → 23,2 (rejeu 18,7 → 25,5). Pressings suivis d'une récupération 0,171 → 0,156 (rejeu 0,171 → 0,157). Course rapide des centraux 382 → 421 m (rejeu 378 → 421). Grosses occasions par match 164,7 → 174,2 à formule égale ; l'instrument `occasion.py` lit la nouvelle loi et affiche désormais 180,1. DEC-286, DEC-287.

## Presseur en place face à un porteur en mouvement (`L164d`, 26/12/2026)

PC, 100 matchs appariés (graines 0 à 99), par match, avant → après. Presseur délogé à 2 m ou moins alors qu'il s'éloigne de la place du porteur 64,0 → 5,5 ; relais réels du presseur 370 → 315, dont repos après effort 140 → 153 ; reprises en 2 s ou moins 24,1 → 20,0, dont nées d'une passe en vol 11,3 → 13,2 ; relais du couvreur 222 → 223 (dans la bande). Part des pas, ballon tenu : presseur dépassé alors qu'un partenaire côté but est plus près d'au moins 2 m 3,0 → 2,5 %. Course rapide des centraux par rôle, moteur du `L195` → `L164c2` : compensation 81,1 → 111,7 m sur 39,1 m de hausse. DEC-288.

## Gêne lue à la distance ou au temps d'arrivée (`L187a`, 26/12/2026, mesure seule)

PC, 100 matchs (graines 0 à 99), issues calculées par les lois du moteur, à jeu inchangé. Hausse entre un adversaire qui se rapproche vite et un adversaire qui se rapproche lentement, à distance égale (1 à 5 m), loi actuelle → loi en temps d'arrivée : écart de direction de la passe + 0,2 → + 16,4 % ; contrôle raté − 6,8 → + 6,2 % ; perte en conduite + 0,2 → + 62,1 % ; délai de réception − 1,6 → − 20,7 %. Vrais matchs (SkillCorner, 14 258 passes) : réussite − 1,1 point [− 2,9 ; + 1,0]. Récupérations dans les 5 s d'un pressing, moteur d'avant le `L164c2` → `L164c2`, par match : lecteur de passe 50,7 → 27,5, autre passe 55,2 → 65,4, tacle 11,5 → 11,0, contrôle raté 5,7 → 6,1, reste 20,6 → 19,3. Joueurs admis à la lecture d'une passe : 770 → 607 ; 1 162 si le ballon à portée de jambe suffisait. Grappes 7,12 %. DEC-290 à DEC-292.

## Gêne en temps d'arrivée codée puis retirée (`L187b`, 26/12/2026)

PC, moteur du `L164d` contre moteur modifié, graines 0 à 99 puis 100 à 199 (code retiré, DEC-293). Écarts calculés par la loi (non constatés sur les tirages de la passe : + 2,3 puis + 3,4 %) : hausse nette de l'écart de direction de la passe devant un adversaire lancé + 17,1 % puis + 16,7 ; contrôle raté + 16,3 % puis + 15,4. Face-à-face par match 17,82 -> 20,52, puis 17,53 -> 21,50 ; tirs adverses dans les 15 s d'une perte 7,46 -> 8,77, puis 7,21 -> 8,89 ; course rapide par central 428,2 -> 447,6 m, puis 418,8 -> 444,3 ; inversions d'allure du porteur 16,0 -> 17,1 par minute, puis 17,0 -> 17,2 ; grappes 7,12 -> 6,37 % (graines 0 à 99). Conduites à gêne de 0 à 0,1 : 27 -> 100 par match, perte réelle 0,59 -> 1,74 % pour 0,54 % évalués.

## Lecteur de passe à portée de jambe, essai sans code (`L199`, 26/12/2026)

PC, 100 matchs, graines 2 300 à 2 399, moteur du `L164d` contre une copie. Passes au sol touchées d'abord par un adversaire de champ : 9,27 % [9,08 ; 9,44] -> 24,31 % [23,67 ; 24,89] ; par distance au départ, base : 0 à 0,5 m 5,6 par match, 0,5 à 1 m 8,3, 1 à 3 m 20,8, 3 à 10 m 38,3, au-delà 40,4. Règle refusée (DEC-294). Sonde : `.scratch/v2-realisme/mesures/l199_sonde.py`.

## Ballon tenu qui franchit une ligne (`L201`, 26/12/2026)

PC, 200 matchs par moteur, graines 4 200 à 4 399, moteur du `L101` contre moteur modifié. Ballon tenu resté dehors 0,5 s ou plus 3,73 -> 0 par match ; buts 5,50 -> 6,43, dont 1,58 **balle au pied** (événement « but », détail « balle au pied », sans tir) ; touches 7,9 -> 9,0, corners 4,3 -> 3,7, sorties de but 13,4 -> 14,5. À savoir pour comparer avec une série antérieure : un but balle au pied n'est pas un tir (« buts par tir » se lit avec et sans) ; « occasions franches refusées » compte les entrées dans le but (39 -> 63 %) ; les tirs et les buts venus après un ballon déjà sorti (0,72 but par match) n'existent plus. Sonde : `.scratch/v2-realisme/mesures/l201_avant_apres.py`.

## Gardien loin de sa place en face-à-face (`L100b`, 27/12/2026)

Cloud (GitHub), 300 matchs par moteur, graines 5 600 à 5 899. Vitesse du gardien debout à plus de 1,5 m de sa place, en face-à-face : 1,71 -> 3,15 m/s ; arrêté (moins de 1,5 m/s) au tir 95 -> 67 % ; chance de but au tir en face-à-face 0,292 -> 0,242 (- 0,049 [- 0,072 ; - 0,027]) ; tirs par équipe 16,0 -> 15,9, buts 5,90 -> 5,98 (dans la bande). À savoir pour comparer avec une série antérieure : la part de gardiens arrêtés au tir (`03e`) baisse par construction ; le porteur en face-à-face lit le gardien sans son erreur de placement. Sonde : `.scratch/v2-realisme/mesures/l100b_apres.py`.

## Côté visé par le tireur (`L100c`, 27/12/2026)

Cloud (GitHub), 300 matchs par moteur, graines 6 200 à 6 499. Tirs à côtés inégaux (écart de chance d'au moins 0,15 ; 2,7 par match) : bon côté visé 49 -> 95 % ; ballons partis du côté nettement moins bon 1,35 -> 0,62 par match ; tirs par équipe 16,2 -> 17,6, hausse entièrement hors de la surface (10,2 -> 13,4 par match ; dans la surface 22,1 -> 21,9) ; buts 6,05 -> 5,98, dont balle au pied sans tir 1,22 -> 0,87 ; sur les 500 matchs par moteur joués (graines 0 à 199 ajoutées) : buts 5,85 -> 6,08, + 0,22 [- 0,08 ; + 0,53]. À savoir pour comparer avec une série antérieure : l'xG d'un tir est la moyenne de ses deux côtés pondérée par la part visée, et non plus leur moyenne simple ; le tireur lit la vraie place du gardien, gardien au sol compris. Sonde : `.scratch/v2-realisme/mesures/l100c_apres.py`.

## Ballon libre qui entre dans le but (`L205`, 29/12/2026)

Cloud (GitHub), 200 matchs par moteur, graines 0 à 199. Ballons entrés sous la barre sans compter (claqués au sol compris) 317 -> 0 ; ballons au sol sortis devant un joueur à portée 61 -> 0 ; buts 5,93 -> 6,83 par match, dont 0,68 sur ballon libre ; contre son camp 0,07 -> 0,43 ; corners 4,03 -> 3,41. À savoir pour comparer avec une série antérieure : un tir cadré contré qui entre porte maintenant l'issue « but » (0,3 par match), il quitte donc les tirs contrés et entre dans les buts par tir cadré ; lecteurs qui trient sur l'issue « contré » et le rangent désormais avec les non contrés : `shot_calibration.py`, `mesure_tirs_par_distance.py`, `lecture_face_a_face.py` (un contre se reconnaît à `block_x`) ; les corners venus de ballons entrés dans le but disparaissent. Passes au gardien : 0,7 % jamais touchées, 5,9 % de contrôles ratés. Sonde : `.scratch/v2-realisme/mesures/l205_libres.py`.

## Du temps et de l'espace pour le joueur qui reçoit (`L206` et `L207`, 30/12/2026, remis au `L208`)

Cloud (GitHub), 200 matchs par moteur, graines 0 à 199. Adversaire à 2 m ou moins 1 s après la réception 66 -> 34 % (réel 16) ; possession après une passe 2,00 -> 1,65 s (réel 1,62) ; passes 1 305 -> 1 504 ; tirs 36,4 -> 40,2 ; buts 6,83 -> 7,12 ; face-à-face 15,4 -> 21,8 ; hors-jeu 4,3 -> 5,4 ; tacles 48 -> 25 (graines 0 à 99). Avec la marge prise côté but (`L207`) : serrés 43 %, passes 1 520, buts 5,95, face-à-face 16,4, hors-jeu 5,3. Retirés le 30/12 (DEC-361), **remis le 31/12/2026** (DEC-364) : c'est le moteur actuel. Au réel, même définition : 12,6 face-à-face par match, 2,4 attaquants vraiment seuls (nous 6,7). Bilan : `docs/DISTANCE_AU_REEL.md`. Sonde : `scripts/sonde_pression_porteur.py`.
