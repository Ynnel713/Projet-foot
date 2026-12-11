# L117: Marge du titulaire sans constante de temps (0,3 s remplacé)

**Origine :** `L115`, condition (b) du GO du propriétaire (10/12/2026) : « la marge 0,3 s lue à 7 endroits (6 défense + 1 chasseur) : remplacer par le principe L113 (marge = glissement pendant le vol) ou par une valeur dérivée d'attribut. Pas de nouvelle constante. Ticket court dédié. »

**Constat :** `HOLD_MARGIN_S` = 0,3 s (`defense.py:154`), lue pour le presseur, la couverture et la zone (`_keep`, `:593`), le central qui couvre (`:687`), la bande du central (`:838`) et la compensation (`:928`) ; `CHASER_HOLD_MARGIN_S` = 0,3 s (`cerveau.py:57`, chasseur de ballon libre, copie). Ajoutées chacune après une revue qui voyait un rôle « changer de main puis revenir » ; ni attribut, ni repère. Le propriétaire a refusé 0,3 s au `L113` (« pas une constante acceptable »).

**What to build :** une seule règle pour les 7 lectures, sans constante nouvelle, choisie sur mesure parmi :
- **A (recommandée), principe du `L113`** : le titulaire est comparé aux autres sur le point où le rôle lui a été donné (point d'ancrage) tant que ce point glisse ; la marge est le glissement du point lui-même ;
- **B** : marge = délai de réaction du titulaire (`reaction_delay_s`, Anticipation, 0,4 à 1,0 s).
Hors périmètre : le changement de porteur (`L118a`, diagnostic ; `L118b` s'il est créé).

**Blocked by :** `L116` (livré le 10/12/2026). **Bloque :** `L118a`.

**Recalage après le `L116` (point 0 de la roadmap, 10/12/2026)** : le `L116` ne touche pas les attributions (changements de rôle − 0,4 %, rôle quitté en défense 8,38 → 8,32 par minute, presseur et couverture inchangés) : hypothèse et critères inchangés. Base de mesure = sonde après `L116` (`.scratch/v2-realisme/mesures/L116-apres-sonde-analyse.log`). La hausse « tenir sa place → se replacer » (3,66 → 3,94 par minute, + 8 %, A2 de l'expert du `L116`) vient de la tolérance de Teamwork face à une place qui glisse : elle relève du `L119`, pas de la marge du titulaire ; ici, lecture de garde seulement.

## Modèle retenu : B unifié (décision du propriétaire, 10/12/2026)

« GO pour B unifié, pas A. Aligné avec l'émergence : aucune constante nouvelle, on étend un délai de réaction déjà existant (Anticipation) au lieu d'une marge fixe de 0,3 s. A est effectivement inadapté aux porteurs longs et au seuil du central. »

**Règle** : le titulaire d'un rôle est déjà engagé ; celui qui veut le lui prendre doit d'abord s'en rendre compte et paie son propre délai de réaction (`reaction_delay_s`, Anticipation, 0,4 à 1,0 s) ; le titulaire ne le paie pas. C'est déjà la règle des compensations (`defense.py:932` et `:854` : le candidat paie son délai, le titulaire en route non) ; elle est étendue aux sept lectures, la marge fixe disparaît.

**Mapping des 7 lectures (avant code)**

| # | Lecture (code) | Titulaire | Qui paie le délai | Remplace 0,3 s par |
|---|---|---|---|---|
| 1 | Presseur (`_keep`, `defense.py:593`, appelé `:655`) | presseur du tick précédent pour ce porteur | le plus rapide (`best`) qui le déloge | `reaction_delay_s(best)` : le titulaire garde le rôle si `t(titulaire) ≤ t(best) + délai(best)` (règle retenue ; variante temporelle essayée puis écartée, voir plus bas) |
| 2 | Zone de surface (`_keep`, `:729`) ; le presseur resté candidat hors de sa zone (`:651-655`) passe par la même lecture 1 | titulaire de la zone du tick précédent | le premier arrivé à la zone qui le déloge | `reaction_delay_s(best)` (même fonction) |
| 3 | Couverture (`_keep`, `:689`) | couvreur du tick précédent pour ce porteur | le plus rapide au point de couverture | `reaction_delay_s(best)` |
| 4 | Central déjà couvreur (`margin_s`, `:687` → `:854`) | le central titulaire de la couverture | personne : le compensateur ne paie pas son délai (le trou existe déjà, la situation n'est pas nouvelle pour lui) | la condition `t(p) + délai(p) ≤ échéance + 0,3` devient `t(p) ≤ échéance` ; marge effective = `délai(p)` du compensateur |
| 5 | Seuil de sortie du central non titulaire (`band`, `:838`) | le central titulaire (perd le rôle aux seuils de `line_exit`) | le central non titulaire | `band = délai(player) × vitesse max(player)` (distance parcourue pendant son propre délai) |
| 6 | Compensation, titulaire en route (`:928`) | compensateur du tick précédent | les autres candidats, comme aujourd'hui (`:932`) | `t(titulaire) ≤ échéance` (le titulaire ne paie rien, + 0 au lieu de + 0,3) ; l'hystérésis reste le délai que paie le nouveau (`:932`) |
| 7 | Chasseur du ballon libre (`cerveau.py:169`) | chasseur désigné en place | le plus rapide qui le déloge | `reaction_delay_s(best)` |

`HOLD_MARGIN_S` et `CHASER_HOLD_MARGIN_S` sont retirées.

**Anticipation lue une seule fois par décision (vérifié avant code)** :
- `arrival_time_s` (`defense.py:256`) ne lit que Pace, Acceleration et l'énergie : pas de délai de réaction dedans, donc pas de double comptage dans les lectures 1, 2, 3 et 7.
- Lectures 4 et 6 : le délai du candidat est déjà lu (`:854`, `:932`) ; le titulaire en est dispensé : une lecture au plus par candidat, jamais deux.
- Lecture 5 : `_leaves_uncovered` lit le délai des compensateurs (`:854`), jamais celui du central lui-même : sa bande est sa seule lecture.
- Autres lectures d'Anticipation, sur d'autres décisions : situation perçue après un changement de possession (`situation.py:94`), lecture de passe et menace de repli (`defense.py:362-365`), ligne de passe et de tir du presseur (`good_lane_probability`, *où* presser, pas *qui* presse), avance sur le ballon libre (`loose_ball_lead`, *où* courir), attaque de la surface (`cerveau.py:231`). Aucune ne choisit le titulaire d'un rôle. Au changement de porteur, aucun titulaire n'existe (clés par porteur), donc le délai de situation et celui-ci ne se cumulent pas (le changement de porteur est le `L118a`).

**Contrat d'acceptation (avant code)**
- **Effet attendu** : marge moyenne d'environ 0,3 s à environ 0,5-0,7 s (Anticipation des joueurs de champ) : les rôles changent moins souvent de main. Attendu : « attribution : presseur / couverture gagné-perdu » et allers-retours en 2 s du presseur (2,05/min), de la couverture (2,76/min), de la compensation (3,09/min) et du ballon libre (1,85/min) en baisse ou stables ; changements de chasseur par match en baisse ou stables. Compensation (lectures 4 et 6 : + 0,3 s retirés au titulaire) : rôle quitté possiblement en légère hausse, lu en bande.
- **Charge par poste** (distance au-dessus de 19,8 km/h par joueur, 9 postes, et part de distance au-dessus de 19,8 km/h) : dans ± 5 % (critère d'arrêt).
- **Qualité du pressing et de la couverture** : couverture du presseur, pressings suivis d'une récupération en 5 s, ballon libre pris par l'adversaire : pas de dégradation significative.
- **Risque principal, surveillé à part** (demande du propriétaire) : « le titulaire garde un pressing qu'un autre ferait mieux ». Sonde dédiée (script de mesure hors dépôt) : à chaque pas où le titulaire garde le presseur alors qu'un autre arrive avant lui, écart d'arrivée `t(titulaire) − t(best)` ; part des pas du presseur où cet écart dépasse 0,3 s (impossible avant), écart moyen et 95e centile. Critère : la part des pas gardés à plus de 0,3 s reste sous 5 % des pas du presseur, et les indicateurs de qualité ci-dessus ne bougent pas ; sinon arrêt et retour au propriétaire.
- **Critères déclarés au banc, avant la série** (`--criteres`, testés seuls à 95 %) : `couverture du presseur (part);pressings suivis d'une récupération en 5 s (part);ballon libre : pris par l'adversaire (part);distance au-dessus de 19,8 km/h (part)`.

## Première version mesurée : critère d'arrêt franchi, diagnostic (10-11/12/2026)

Première version (règle B en marge d'arrivée, toutes lectures), 100 matchs, graines 0 à 99, PC, base `50b077c` (`.scratch/v2-realisme/mesures/L117-avant-*`, `L117-apres-*`, `L117-comparaison.log`) :
- rôles stabilisés : allers-retours en 2 s du presseur 2,05 → 1,71 par minute, de la couverture 2,76 → 1,74, du ballon libre 1,85 → 1,51 ; changements de chasseur − 32,5 par match ; compensation 3,09 → 3,43 (+ 11 %) ;
- qualité stable (couverture du presseur, récupération en 5 s, ballon libre pris par l'adversaire) ; titulaire gardé à plus de 0,3 s du meilleur : 1,8 % des pas du presseur (sous 5 %) ;
- **critère d'arrêt franchi** : course au-dessus de 19,8 km/h MDC + 7,8 %, MC + 5,5 %, MOC + 5,1 % (tous postes + 2,0 %, significatif).

Diagnostic par isolement (GO du propriétaire, 10/12/2026 ; trois variantes, une lecture remise à 0,3 s chacune, `L117-diag-*`) :

| Variante (le reste en règle B) | Tous postes | MDC | MC | MOC |
|---|---|---|---|---|
| Règle B partout | + 2,0 % | + 7,8 % | + 5,5 % | + 5,1 % |
| Chasseur à 0,3 s | + 0,1 % | + 3,8 % | + 3,1 % | + 2,6 % |
| Presseur, couverture, zone à 0,3 s | + 1,7 % | + 3,5 % | + 2,6 % | + 2,2 % |
| Central et compensation à 0,3 s | + 2,4 % | + 5,4 % | + 5,8 % | + 3,7 % |

Cause : le délai de réaction (une durée) servait d'avance à battre sur le temps d'arrivée ; un titulaire plus loin gardait sa course tant que l'écart restait sous 0,4 à 1,0 s, et courait à la place d'un coéquipier mieux placé. Le chasseur et le presseur se partagent l'excès ; le central et la compensation ne coûtent rien en charge.

## Variante temporelle : essayée, écartée (11/12/2026)

Décision du propriétaire (« variante B ») : lectures 1, 2, 3 et 7, celui qui arrive avant le titulaire prend le rôle quand il l'est depuis au moins son propre délai de réaction ; central et compensation en règle B. Mesurée sur 100 matchs (graines 0 à 99, `L117-apres2-*`) :
- charge toujours hors de la bande : MOC + 5,8 % (significatif), MDC + 5,9 %, MC + 4,0 %, tous postes + 1,2 % (significatif) ;
- chasseur instable : changements + 33 par match (− 32,5 en règle B), relais en moins de 1 s en hausse ; ballon libre pris par l'adversaire − 0,56 point (critère déclaré, significatif) ;
- titulaire gardé jusqu'à 4,6 s, à plus de 0,5 s du meilleur dans 2,5 % des pas du presseur (0,4 % en règle B) : le compte à rebours repartait de zéro à chaque changement du premier arrivé ; le chasseur oscillait (relais au centième près, puis reprise après le délai de l'ancien).
Écartée, code retiré (variante conservée hors dépôt). Leçon ajoutée à `docs/agents/revision-feuille-de-route.md`, section 9.

## Rejeu de l'alerte sur les graines 100 à 199 et décision (11/12/2026)

Règle B (première version), 100 matchs, graines 100 à 199, PC (`L117-avant-g100-199.*`, `L117-apres-g100-199.*`, `L117-comparaison-g100-199.log`) :

| Poste (course > 19,8 km/h) | Graines 0-99 | Graines 100-199 | Sur 200 matchs |
|---|---|---|---|
| MDC | + 7,8 % | + 3,2 % [− 0,9 ; + 7,3] | ≈ + 5,5 % |
| MC | + 5,5 % | + 4,8 % [+ 1,9 ; + 7,6] | ≈ + 5,1 % |
| MOC | + 5,1 % | + 1,6 % [− 1,3 ; + 4,5] | ≈ + 3,4 % |
| DC | + 3,6 % | + 4,1 % | ≈ + 3,9 % |
| Tous postes (part) | + 2,0 % | + 1,9 % | ≈ + 1,9 % (significatif les deux fois) |

Qualité stable sur les deux jeux (couverture du presseur − 0,35 point, non significatif ; récupération en 5 s ; ballon libre pris par l'adversaire) ; changements de chasseur − 30 par match. L'alerte n'est pas confirmée comme dépassement net : MDC et MC au bord de la bande sur 200 matchs.

**Décision du propriétaire (11/12/2026)** : « GO option 1, accepte la règle B et lance la clôture » : milieux un peu plus engagés (+ 2 % de course rapide au total) acceptés en échange de rôles stables, de la qualité inchangée et de la dernière constante de temps retirée.

**Réestimation (11/12/2026)** : **6 h 30** au lieu de 4 h 15 = travail 4 h 10 (première version 2 h 15, diagnostic 25 min, variante temporelle 1 h 30) + 1 clôture 80 min. Cause : critère d'arrêt franchi par la première version, diagnostic par isolement, seconde version écartée, rejeu.

**Status:** livré (11/12/2026), validé expert + QC

## Estimation

| Poste | Durée |
|---|---|
| Analyse (7 lectures) et choix A/B | 30 min |
| Développement | 40 min |
| Tests de scène | 30 min |
| Mesures et lecture | 45 min |
| Intégration | 20 min |
| **Total** | **2 h 45** |

**Réestimation avant la chaîne (10/12/2026, décision du propriétaire)** : **4 h 15** = travail 2 h 55 (analyse des 7 lectures et choix A/B soumis au propriétaire 45 min, développement 45, tests 35, mesures et lecture 50) + 1 clôture 80 min. Au-delà de 4 h, examiné pour découpage : non, un seul mécanisme (une règle pour les 7 lectures). Règle : travail + **80 min par clôture** (intégration × 1,5 du registre, environ 30 min, plus la clôture expert + QC, environ 50 min ; réel des `L113` et `L114` : 100 et 65 min). Contrat compris : classification et critère d'arrêt relus, modèle soumis au propriétaire, critères déclarés au comparateur (`--criteres`) avant la série.

Confiance : moyenne. Temps machine à part : sonde et banc avant/après (environ 30 min par état, PC), suite complète.

## Acceptance criteria

- **Classification** : **systémique** (décision du propriétaire du 10/12/2026) : cause systémique (attributions défensives sans mémoire, cause de fond au `L118`), donc attend la porte A, quel que soit le nombre de fichiers touchés (une règle commune remplace 7 lectures).
- **Critère d'arrêt** : **charge par poste** (course au-dessus de 19,8 km/h, km ; critères déclarés du comparateur) hors de la bande de garde, ou pressing et couverture dégradés : arrêt (la première version du `L113`, à marge plus large, a fait monter la charge de 3 à 4 %).
- [x] `HOLD_MARGIN_S` et `CHASER_HOLD_MARGIN_S` retirées ; aucune constante nouvelle (délai de réaction existant, Anticipation)
- [x] Allers-retours de presseur, couverture et chasseur dans les 2 s : pas en hausse (sonde `L112b`) : presseur 2,05 → 1,71 par minute, couverture 2,76 → 1,74, ballon libre 1,85 → 1,51 ; changements de chasseur − 32,5 et − 30 par match (graines 0-99, 100-199) ; compensation 3,09 → 3,43 (+ 11 %, attendu au contrat, lu en bande)
- [x] Pressing, couverture, ballons libres dans le bruit (critères déclarés, deux jeux de graines) ; titulaire gardé à plus de 0,3 s du meilleur : 1,8 % des pas du presseur (seuil 5 %)
- [x] Charge : course rapide + 1,9 à + 2,0 % au total (significatif), MDC et MC au bord de la bande sur 200 matchs : alerte rejouée sur les graines 100 à 199, **acceptée par le propriétaire** (« GO option 1, accepte la règle B et lance la clôture », 11/12/2026)
- [x] Tests de scène : 6 nouveaux (relais selon l'Anticipation de celui qui déloge, presseur et chasseur ; compensateur en route sans délai), 9 adaptés aux nouveaux seuils (bande du central 3,7 m à Pace 60 et Anticipation par défaut) ; déterminisme : 5 matchs rejoués, mêmes empreintes (PC) ; suite complète (PC, en parallèle) : **4 410 passés, 5 ignorés** (NLG)

## Comments

- **11/12/2026, passage 1** (base `50b077c`, empreinte `4d1aa66b…`) : expert `APPROVED_WITH_RESERVATIONS`, QC `VALIDÉ` ; clôture VALIDÉ avec réserves acceptées.
  - A1 (réserve) : charge de course rapide hors de la bande pour les milieux (+ 2 % au total). Acceptée par le propriétaire : « J'accepte A1 et A2, lance la clôture » (11/12/2026), après « GO option 1, accepte la règle B ». À relire à la porte A, cumulée avec `L118a` et `L119`.
  - A2 (réserve) : allers-retours de la compensation 3,09 → 3,43 par minute (+ 11 %), au-delà du contrat (titulaire en route qui perd la place dès qu'il arrive après l'attaquant). Acceptée par le propriétaire, même message. À relire à la porte A ; correctif local possible (titulaire gardé tant qu'aucun autre candidat n'est à temps) non appliqué.
  - Facultatifs non traités : A3 (seul le plus rapide est comparé au titulaire), A4 (bande du central au-delà de `HOLE_AWAY_M` pour Pace 99 et Anticipation 11 : lire qui couvre par poste à la porte A), A5 (`docs/CARTE_ATTRIBUTS_V2.md`, ligne Anticipation, à compléter).
  - QC, réserves non bloquantes : MDC et MC au bord de la bande ; ligne de docstring coupée (cosmétique).
- **Durée** : estimé 4 h 15 (réestimé 6 h 30 en cours), réel environ 4 h 40 de travail (analyse et mapping 50 min, code et tests des deux versions 2 h, mesures, diagnostic et rejeu 1 h 20, clôture 30 min) ; temps machine à part environ 4 h (9 séries de 100 matchs, 4 sondes, 2 suites). Écart + 10 % sur l'estimation initiale, sous 30 %.
- **Fusion** : systémique, attend la porte A (`L121`) verte.
