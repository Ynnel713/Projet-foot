# L112b: Audit sans ballon, suite : cause du marquage, équipe en possession, doubles comptages, invariants (diagnostic)

**Origine :** `L112` (10/12/2026), réserve A2 de l'expert : l'inventaire du `L112` ne couvre que l'équipe qui défend ; il manque l'équipe en possession hors porteur, l'analyse des doubles comptages d'attributs (Teamwork lu par trois couches : sortie du bloc, retard de lecture de la ligne, tolérance de retour à la place), les constantes de l'allure et de la course, et une trace pas à pas complète (place de référence, erreur de Positioning, point tenu, évitement, vitesse de cible).

**What to build (diagnostic seul, moteur inchangé) :**

0. **Cause exacte du clignotement du marquage (réserve A1 du `L112`)** : pour chaque pas où un attaquant des 25 m reste sans marqueur, la raison : plus aucun joueur libre, tous les libres réservés à une couverture (`_reserve_coverer`), tous écartés par `_leaves_uncovered`, ou autre ; par poste et par situation, 100 matchs.

1. Inventaire des couches du déplacement sans ballon de l'équipe en possession (appels, soutien, tenir sa place, largeur, construction), sur le modèle de celui du `L112`, avec une colonne « constante ».
2. Doubles comptages : pour chaque attribut lu par plusieurs couches (Teamwork d'abord), rayon de chaque lecture et respect des règles R1 à R5 de `docs/CARTE_ATTRIBUTS_V2.md`.
3. Trace pas à pas complétée (`scripts/sonde_trace_sans_ballon.py`) : place de référence, erreur, point tenu, évitement, vitesse de cible ; causes attribuées sur l'état du pas précédent ; **invariants en m/s hors mouvement du ballon, par rôle** (réserve A3 du `L112`) ; lecture commentée de quelques séquences.
4. Rapport : couches classées, propositions au propriétaire, sans code.

**Blocked by :** aucun lot ouvert. **Bloque P1 (`L113`)** : décision du propriétaire du 10/12/2026, « Décision : accepte A1, A2, A3 comme réserves bloquantes. Clôture L112 en diagnostic seulement et commite la sonde L98c + rapport, sans correctif moteur. P1 est bloqué jusqu’à : (A1) mesure exacte de la cause du clignotement de marquage ; (A2) ouverture de L112b avec équipe en possession, double comptage Teamwork et trace complète ; (A3) invariants en m/s hors mouvement du ballon, par rôle. Ensuite P1→P4 séquentiels, une correction par ticket, mesure avant/après et effets secondaires (pressing, couverture, compacité, fatigue, transitions, attaquant). Si P1 dégrade couverture/pressing, stop et retour diagnostic. »

**Lien :** `L112`, `L98b`, `L45` à `L48` (appels sans ballon).

**Status:** livré (10/12/2026), validé expert + QC

## Estimation

| Poste | Durée |
|---|---|
| Cause du marquage (A1) | 45 min |
| Analyse et inventaire (équipe en possession) | 1 h |
| Doubles comptages | 45 min |
| Trace complétée et son test | 45 min |
| Lecture et rapport | 45 min |
| Intégration | 15 min |
| **Total** | **4 h 15** |

Confiance : faible. Temps machine à part : une série de 100 matchs (environ 20 min, PC), suite complète.

## Acceptance criteria

- [x] Cause exacte du clignotement du marquage ventilée par raison (A1), 100 matchs, PC
- [x] Inventaire de l'équipe en possession, avec ticket d'origine, attribut, constante et rôle
- [x] Doubles comptages analysés (Teamwork au moins), au regard de `docs/CARTE_ATTRIBUTS_V2.md`
- [x] Trace complétée, causes sur l'état du pas précédent ; invariants en m/s hors mouvement du ballon, par rôle (A3) ; moteur inchangé (empreinte), test
- [x] Rapport et propositions au propriétaire, sans modification du moteur ; suite complète passée

## Comments

*Passage 2 de la revue (10/12/2026)* : expert APPROVED (`L112b-expert-2.md`), QC VALIDÉ, clôture journalisée VALIDÉ (base `08e58b8`). Facultatifs : intention gardée pendant un scan comptée comme discontinuité fictive (surtout au palier de 2 m/s, hors tableau) ; place de la trace lue avec l'instant courant (un pas). À surveiller : le diagnostic de P1 mesure « sorti du rayon » depuis le point de réception du moteur ; P1 à P4 citent les paliers de 5 et 10 m/s, même sonde, PC.

*Passage 1 de la revue (10/12/2026)* : expert REJECTED (`L112b-expert-1.md`). A1 bloquant : le mouvement légitime retirait le déplacement entier du ballon pour les rôles dont la cible ne le suit pas (tenir sa place, repli, garde, appel) ; corrigé (`_legit` selon le rôle et l'action), test de scène ajouté, série relancée, tableau remplacé. A2 (réserve) : « sorti du rayon » ventilé par phase du ballon. A3 (réserve) : lecture commentée de la trace ajoutée. A4 : durée annoncée corrigée (`SECONDS_PER_MATCH`). A5 : garde de l'attaque de la surface précisée dans l'inventaire.

### Rapport (10/12/2026, diagnostic seul, moteur inchangé)

Sonde `scripts/sonde_trace_sans_ballon.py` étendue (A1 : raisons relevées pendant `DefensiveRoles.update` lui-même, par enveloppes de `_leaves_uncovered`, `_covers`, `_compensate` ; A3 : causes sur l'état lu par l'intention, invariants par rôle des deux équipes ; trace complétée : place de référence, erreur, point tenu, cible après évitement, vitesse de cible, discontinuité). Empreinte identique avec et sans sonde (test). Séries : 100 matchs, 19 processus, PC, 20 min chacune : `mesures/L112b-trace-100.log` (premier passage) et `mesures/L112b-trace-100b.log` (après correction du mouvement légitime, réserve A1 de l'expert ; seuls les invariants et la ventilation par phase changent, les autres chiffres sont identiques).

**A1, cause exacte du clignotement du marquage : ce n'est pas le marquage des 25 m.**
- Sur 1 147 454 pas-attaquant à 25 m ou moins du but, **6** pas sans marqueur (« plus aucun joueur libre », pendant une passe). La règle du central (`_leaves_uncovered`) et les réservations ne laissent jamais un attaquant des 25 m sans marqueur. **La lecture du `L112` (« attaquant resté dans les 25 m, (non) marqué ») était fausse** : sa catégorie, construite par élimination (réserve A1 de l'expert), comptait en réalité le **suivi du pressing d'équipe** (`DefensiveRoles.update`, fin : les partenaires dont le tirage de Teamwork suit prennent en marquage un receveur proche du porteur, hors des 25 m).
- Suivi du pressing : 2,02 changements de rôle par joueur et par minute (12,9 %), **23 % des allers-retours en 2 s** (0,75 par minute), première cause d'allers-retours.
- Pourquoi un receveur suivi cesse de l'être (630 000 événements) : **sorti du rayon de suivi de 15 m autour du porteur (`FOLLOW_M`) : 28,7 % des bascules, 57 % des lâchers** ; pressing d'équipe terminé (`TRIGGER_S`, 5 s) : 7,7 % ; devenu porteur ou receveur : 5,7 % ; aucun suiveur disponible : 5,0 % ; règle du central : 0,3 %. Le seuil de 15 m est net, sans marge pour le suiveur en place, alors que le presseur, la couverture et la zone en ont une (`_keep`, `HOLD_MARGIN_S`).
- Le suiveur lâché ne prend aucun rôle attribué dans 41 % des cas (retour au replacement), un marquage dans 13 %.
- Reprise du même receveur après un lâcher : 7,6 % au pas suivant, 7,9 % en 2 à 3 pas, 17,1 % en 4 à 10, 67,4 % après plus d'une seconde. Le clignotement pur (≤ 0,3 s) n'est qu'une part ; le reste est un va-et-vient du receveur autour du rayon.
- **Limite (réserve A2 de l'expert, ventilée)** : pendant une passe, le moteur mesure `FOLLOW_M` depuis le point de réception du receveur, la sonde depuis sa position. Les lâchers « sorti du rayon » ont lieu pour 68 % pendant une passe (123 540, zone d'approximation) et pour 32 % ballon tenu (57 515, sûrs, 18 % de tous les lâchers). La part de 57 % est donc un plafond ; le diagnostic de P1 refera la mesure depuis le point de réception du moteur.

**Changements de rôle, causes recalées (A3).** Avec les causes lues sur l'état qu'a vu l'intention, la phase du ballon prend la tête : porteur nouveau (« ballon : tenu ») 28,5 %, départ d'une passe 23,0 %, ballon libre 4,0 %, soit 55 % des changements de rôle (8,7 par minute) : les rôles sont réattribués à chaque début et fin de passe (marquage ↔ replacement, presseur → marquage) ; c'est en partie le jeu (nouveau porteur, nouveau presseur), en partie le même va-et-vient (21 % des allers-retours, passe, et 22 %, porteur).

**Invariants par rôle (A3, en m/s, hors mouvement légitime)** — critères permanents des tickets du déplacement sans ballon, à ne pas faire monter (référence, PC, 100 matchs, `L112b-trace-100b.log`) :

| Équipe, rôle | min-joueur | rôle quitté /min | allers-retours /min | arrêts /min | cible ≥ 5 m/s /min | cible ≥ 10 m/s /min (part des pas) |
|---|---|---|---|---|---|---|
| défense, replacement | 64 462 | 8,49 | 2,67 | 9,99 | 64,5 | 36,0 (6,1 %) |
| défense, marquage | 12 952 | 30,97 | 7,30 | 4,35 | 27,2 | 16,5 (2,9 %) |
| défense, presseur | 7 347 | 24,12 | 2,11 | 3,40 | 118,7 | 46,6 (8,0 %) |
| défense, couverture | 3 926 | 30,66 | 2,93 | 3,28 | 126,1 | 44,0 (7,7 %) |
| défense, repli | 5 899 | 26,24 | 4,24 | 2,96 | 119,2 | 40,3 (6,9 %) |
| possession, tenir sa place | 47 166 | 7,77 | 1,53 | 10,84 | 53,4 | 23,1 (3,9 %) |
| possession, replacement | 27 571 | 3,58 | 0,17 | 3,67 | 10,4 | 4,7 (0,8 %) |
| possession, garde derrière le ballon | 2 220 | 16,22 | 1,62 | 9,27 | 60,8 | 22,9 (4,0 %) |
| possession, appel | 13 591 | 12,63 | 3,24 | 4,49 | hors invariants | hors invariants |

Mouvement légitime retiré (corrigé après la réserve A1 de l'expert, test de scène à l'appui) : action « tenir sa place » (cible = position du joueur) : son propre déplacement ; rôle attribué ou couverture : déplacement de l'adversaire visé ; cible sur la place du bloc (replacement, tenir sa place qui se replace, repli, garde) : différence de `Bloc.reference` (la place ne suit qu'une part du ballon) ; appel, attaque de la surface, lecture de passe, receveur, ballon libre, ballon aérien, zone de surface : hors invariants (espace ou point d'interception, décision et non défaut ; le journal affiche 0 pour eux). Le premier passage retirait le déplacement entier du ballon pour tous les rôles hors attribués et replacement : « tenir sa place » en possession y montait à 10,9 % des pas au-delà de 10 m/s, au lieu de 3,9 %. Reste compté comme discontinuité, à dessein : le passage de « tenir sa place » (cible = position) à « se replacer » (cible = place), c'est-à-dire le cycle de la tolérance ; le saut de la ligne, le nouveau tirage de Positioning, le point tenu ré-ancré.

**Équipe en possession** (inventaire ci-dessous) : le même cycle tenir / se replacer y joue (10,8 arrêts par minute en « tenir sa place », autant que le replacement sans ballon) ; les bascules dominantes sont tenir ↔ appel (135 550 et 99 392), porteur → tenir (113 143) et tenir ↔ replacement (94 101 et 75 822, situation perçue qui change).

**Lecture commentée de la trace** (match 0, 600 à 780 s, quatre joueurs ; colonnes : instant, rôle, action, cible, position, vitesse, place, erreur, point tenu, cible après évitement, vitesse de cible, discontinuité ; réserve A3 de l'expert) :
- *Cycle tenir / se replacer, point tenu (Salisu, défense placée, 603,3 à 605,9 s)* : immobile (0,05 à 0,8 m/s), il alterne « tenir sa place » et « se replacer » vers un point tenu à 1 à 2 m de lui, quatre bascules en 2,6 s ; à chaque bascule la cible saute de 1 à 2 m (discontinuité 12 à 18 m/s) : la place glisse avec le bloc, il la laisse partir jusqu'au seuil, fait un ou deux pas, s'arrête. Même motif de 612 à 618 s (huit bascules en 6 s, 0,2 à 2 m/s). C'est le cycle de la tolérance que vise P4, vu de près : de petites saccades, pas de grands allers-retours.
- *Suivi du pressing qui arrive et repart (Golovin, 690 à 697 s)* : presseur jusqu'à 690,9 s, puis porteur nouveau : replacement vers (58, 30) ; à 693,6 s, un suivi du pressing lui est attribué, sa cible saute à (48, 36), 13 m dans l'autre direction ; il y court 2,5 s (3 à 4 m/s), puis à 696,1 s, porteur nouveau : presseur vers (51, 26), 11 m encore ailleurs. Trois cibles opposées en 5 s, la troisième sans qu'il ait atteint la deuxième : c'est le va-et-vient du suivi et de la réattribution à chaque passe (P1 révisé, P1 bis).

**Constat sur le `L112`.** Son classement est corrigé : (1) phase du ballon (réattribution à chaque passe) ; (2) suivi du pressing d'équipe, seuil de 15 m sans marge ; (3) cycle de la tolérance (défense et possession) ; (4) hauteur de ligne ; (5) erreur de Positioning retirée toutes les 5 s. Le marquage des 25 m n'est pas en cause.

**Propositions au propriétaire (sans code) :**
- **P1 révisé, suivi du pressing stable** (`L113` à réécrire) : le suiveur en place garde son receveur au-delà de `FOLLOW_M` d'une marge (la distance qu'il parcourt en `HOLD_MARGIN_S`, comme l'hystérésis du central, sans constante nouvelle), et un receveur repris garde son suiveur. Effet plafond : 2,0 changements de rôle et 0,75 aller-retour par joueur et par minute, dont la part « sorti du rayon » (57 % des lâchers). À mesurer : pressing (récupérations, PPDA), couverture, compacité, fatigue, transitions, attaquants.
- **P1 bis, à instruire** : réattribution des rôles à chaque début et fin de passe (55 % des changements de rôle) ; diagnostic à part avant tout code : quelle part est le jeu (nouveau porteur), quelle part un va-et-vient (marquage ↔ replacement entre le porteur et le receveur).
- P2 (hauteur de ligne continue), P3 (erreur de Positioning qui dérive), P4 (retour progressif à la place, défense et possession) : inchangés.
- Doubles comptages : tolérance et retard de ligne de Teamwork portent sur le même effet visible (écart à sa place) : décision du propriétaire (ci-dessous).
- Durée réelle : environ 3 h 30 pour 4 h 15 estimées (correction du premier passage comprise).

### Inventaire, équipe en possession hors porteur (A2, lecture du code, base `08e58b8`)

Rôle donné par `cerveau.interpret` puis `_runs_or_holds` ; cible et allure par `cerveau.decide`.

| Couche | Ticket d'origine | Attribut | Constantes | Rôle dans le déplacement |
|---|---|---|---|---|
| Qui appelle (`_runs_or_holds`, `_call_rank`) | `v2-realisme/02f`, `02g` | Off the Ball (délai d'appel 0,3 à 1,0 s) | `CALLER_CAP` 2 ou 3 par situation, `CALLER_MEMORY_S` 1 s, `CALLER_BEHIND_M` 3 m | au plus 2 ou 3 appelants devant le ballon ; les autres tiennent leur place ; un appelant choisi le reste 1 s après avoir cessé d'être éligible |
| Appel vers un espace (`off_ball.choose_space`) | `v2-collectif/06`, `09b`, `09c` | Off the Ball (rayon 2 à 15 m), Decisions (meilleur espace) | `SPACE_REACHED_M` 2 m, `SPACE_HOLD_MAX_S` 3 s, `RUN_INTERVAL_S` 1 s | nouvel espace toutes les 1 à 3 s ; largeur et demi-espace |
| Appel dans le dos, en arc (`depth_run`, `arc_point`) | `v2-collectif/16`, `09i`, `L06b` | Off the Ball (timing), Vision du porteur | idem | course tenue tant qu'elle reste possible |
| Hors-jeu (`clamp_to_onside`) | `v2-collectif/23` | Off the Ball (respecter la ligne) | — | cible ramenée en deçà de la ligne |
| Équilibre derrière le ballon (`stays_behind`) | `v2-collectif/06`, `v2-realisme/09g` | **Teamwork** (`_STAYS`, 65 à 100 %) | `rest_defense_count` 2 à 4 | appel annulé pour les plus reculés |
| Contre-attaque | `v2-collectif/11` | Anticipation (délai de réaction) | `COUNTER_RUN_DEPTH_M` 15 m | appel en profondeur à la récupération |
| Plan de passe (`ball.plan`) | `v2-collectif/14` | **Teamwork** (adopter le plan, `_ADOPT_PLAN`) | — | relance l'appel du receveur prévu |
| Tenir sa place (`TENIR`) | `v2-realisme/02f` | **Teamwork** (tolérance 2 à 9 m, la même que sans ballon), Positioning (erreur, la même) | `ARRIVAL_M` 1 m, `POSITIONING_REDRAW_S` 5 s | même cycle tenir / se replacer que sans ballon |
| Allure (`run_intensity`, `replacement_intensity` en possession) | `v2-realisme/12d`, `L108a` | Work Rate pour le trot (0,32 à 0,48) ; appel sans attribut | `SUPPORT_RUN_INTENSITY` 0,55, sprint et attente d'appel | part de la vitesse max |
| Attaque de la surface (`ATTAQUE_SURFACE`) | `v2-realisme/31b1`, `31c`, `31d` | Anticipation (délai), Off the Ball (timing, hors-jeu) | zones de surface | cible recalculée à chaque pas |
| Garde derrière le ballon (`GARDE`) | `v2-realisme/31e`, `43e` | **Teamwork** (rester dans la garde : `attaque_surface.select_box_guard`, un tirage de `defense.leave_probability` par nouvelle désignation, courbe `_STAYS` de l'équilibre ; l'indiscipliné monte quand même) ; Work Rate (allure de couverture) | — | place du bloc, ou couverture d'un attaquant resté haut |
| Évitement des coéquipiers (`evitement.avoid_teammates`) | `v2-realisme` (évitement) | — | côté gardé jusqu'à `side_until_s` | infléchit la cible ; ne change ni le rôle ni la place |

### Teamwork lu par plusieurs couches (A2, doubles comptages, au regard de `docs/CARTE_ATTRIBUTS_V2.md`)

Lectures de Teamwork dans le moteur (`grep "Teamwork" v2engine`) :

| Lecture | Fonction | Effet | Défense / possession |
|---|---|---|---|
| tolérance avant de se replacer | `bloc.teamwork_tolerance_m` (2 à 9 m) | écart laissé avant de revenir à sa place | les deux |
| retard de lecture de la ligne | `bloc.line_lag_s` (0 à 1,5 s) | la place elle-même suit la ligne en retard | les deux (forme sans ballon surtout) |
| sortir du bloc vers le ballon | `defense.leave_probability` (`_STAYS`) | quitte sa place pour presser sans rôle | défense |
| rester derrière le ballon, rester dans la garde | `cerveau.stays_behind` (même courbe) | appel annulé | possession |
| suivre le pressing d'équipe, le contre-pressing | `defense.follow_probability` (`_FOLLOWS`) | prend un receveur proche | défense |
| combler la place d'un partenaire parti | `defense._covers` (même courbe) | compensation, sortie du central autorisée | défense |
| adopter le plan de passe | `decision.adopt_plan_probability` | relance d'appel | possession |
| contextes | « repli après la perte » (0,3), « lire l'intention du passeur » (0,2) | allure du repli ; lecture de la passe d'anticipation | les deux |

Lecture (R1 : un effet, un calcul ; R2 : un attribut, plusieurs contextes permis) :
- Les effets « sortir du bloc », « rester derrière le ballon », « suivre le pressing », « combler une place », « adopter le plan » sont des décisions distinctes, chacune tirée une fois : conformes (la carte les déclare, ligne Teamwork).
- **Tolérance et retard de ligne portent sur le même effet visible : l'écart du joueur à sa place.** Le retard décale la place que le joueur vise (jusqu'à 1,5 s de ligne), la tolérance le laisse ensuite à 9 m de cette place avant de revenir ; un Teamwork faible cumule les deux, et l'erreur de Positioning (0,5 à 4 m) s'y ajoute. La carte le justifie comme deux effets (« suivre la montée de la ligne » contre « tenir sa place ») ; la frontière est mince : **double comptage possible au sens de R1**, à trancher par le propriétaire (garder les deux, ou rapporter l'un à l'autre). Effet sur le déplacement : la tolérance seule fait le cycle arrêt et départ (74 % des arrêts au `L112`) ; le retard de ligne n'en fait aucun (il glisse la place, sans saut).
- Le repli après la perte lit Teamwork (0,3) dans son contexte, sans la tolérance (la carte le dit) : conforme.
