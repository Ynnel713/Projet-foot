# Registre « une couche par comportement » (moteur V2)

Ticket d'origine : `v2-realisme/L137` (13/12/2026), garde-fou du `L136`. Point de départ : inventaires du `L112` (équipe qui défend) et du `L112b` (équipe en possession, doubles comptages de Teamwork), relus sur le code de `main` (`bf503b4`).

## 1. Règle

- Pour chaque comportement d'un joueur, **une seule couche décide** de sa cible (où il court) et de son allure (à quelle part de sa vitesse max). Une fonction qui relaie une décision prise ailleurs (elle recopie la cible ou l'allure reçue) est inscrite comme **relais**. Elle ne compte pas comme une seconde couche, à condition de ne rien recalculer.
- **Consigne de déplacement** : toute classe de données de `v2engine/` qui porte à la fois une cible (`target`) et une allure (`intensity`). Aujourd'hui : `cerveau.Intention`, `defense.Assignment`, `evitement.Avoidance`. Une consigne est **posée** quand l'une d'elles est construite, quand `dataclasses.replace` en change la cible, l'allure ou la vitesse de cible, ou quand l'un de ces champs est réaffecté.
- **Test** : `tests/test_registre_couches_v2.py` relève ces sites par lecture du code (analyse statique, aucun match joué) et rattache chacun à son rôle. Il échoue dans six cas :
  1. une fonction absente de la ligne d'un rôle pose une consigne pour ce rôle ;
  2. un rôle posé dans le code n'est inscrit nulle part ;
  3. un site sans rôle lisible n'est ni un ajustement transversal (section 3), ni un site résolu (section 4), ni un site écarté (section 7) ;
  4. une entrée du registre ne correspond plus au code (fonction disparue, couche inscrite qui ne pose plus rien pour ses rôles) ;
  5. un nom cité entre accents graves (fonction, rôle) n'existe plus dans `v2engine/` ;
  6. pour une couche et un rôle, le nombre de sites ou leurs actions diffèrent de la section 8 (réserve A1 de l'expert au `L137`) : une seconde branche ajoutée **dans** une couche déjà inscrite, même avec une action connue, fait échouer le test tant que la section 8 n'est pas mise à jour ; l'ajout devient visible dans le diff du registre, où l'expert le juge (refus 2).
- **Règle d'usage** : tout ticket qui change un comportement (sa cible, son allure, ou la couche qui en décide) met ce registre à jour dans le même diff. L'expert le vérifie : une seconde couche sur un comportement déjà inscrit est un refus automatique (`.claude/agents/expert.md`, refus 2). Une ligne qu'on ajoute à la section 2 ou à la section 3 se justifie dans le ticket qui l'ajoute.
- **Limites du relevé** : il voit qui pose une consigne, pas les lois qui calculent la cible ou l'allure en amont (`bloc.Bloc.replacement`, `defense.press_point`…) ; une seconde correction glissée dans une loi déjà inscrite ne se voit qu'à la revue, contre les colonnes « Cible » et « Allure ». Il voit les constructions, `dataclasses.replace`, les réaffectations (simples, augmentées, annotées) et `setattr` ; il ne reconnaît une consigne que si sa classe porte un champ `target` et un champ `intensity` (une allure sous un autre nom lui échapperait).
- **Hors du test** : l'exécution de la course (`movement.step` : loi d'arrivée, montée en vitesse, virage, fatigue ; `freinage`) transforme la consigne en vitesse sans la décider. Elle est inscrite à la section 3, pour mémoire. Les décisions sans déplacement (passer, tirer, duel) sont inscrites à la section 5 ; le test ne vérifie que l'existence de leurs fonctions.

## 2. Comportements avec déplacement

Colonne « Couches inscrites » : les seules fonctions autorisées à poser une consigne pour ces rôles. Lue par le test.

| Comportement | Rôles | Couches inscrites | Cible (loi) | Allure (loi) | Tickets d'origine | Attributs lus |
|---|---|---|---|---|---|---|
| Revenir à sa place, sans ballon | `REPLACEMENT` | `cerveau.decide` (décide) ; `cerveau.think` (ballon mort seulement : place de départ ou place dans le bloc, au trot) | `bloc.Bloc.replacement` (place du bloc, `bloc.Bloc.reference`, décalée de l'erreur `bloc.Bloc.placement_error` ; ligne de passe lue en défense placée) | `defense.replacement_intensity` × `bloc.return_share` ; urgence `defense.retreat_urgent` | v2-collectif/04, 02d, 02e, 04b, 09b, 10c, 12d, 25b, L108b, L114, L116, L119, L128 ; L51b (pendant le vol d'une passe adverse, la hauteur de ligne garde la lecture de la pression faite sur le passeur et le couvreur de la profondeur reste désigné ; même référence, aucune couche ni lecture d'attribut nouvelle) ; L191 (la hauteur de la dernière ligne sans ballon ne dépasse jamais le ballon, DEC-234 ; même référence, aucune couche ni lecture d'attribut nouvelle) ; 29 (ballon mort) | Work Rate (allure), Positioning (erreur), Teamwork (retard de ligne `bloc.line_lag_s`, étiquette `bloc.holds_place`), Pace (urgence) |
| Tenir sa place, en possession | `TENIR` | `cerveau.decide` | `bloc.Bloc.replacement`, même loi que sans ballon | `defense.replacement_intensity` (trot de possession) × `bloc.return_share` | v2-realisme/02f, 12d, L119, L128 | Work Rate, Teamwork (étiquette, retard de ligne) |
| Presser | `PRESSEUR` | `defense.DefensiveRoles.update` (décide cible et allure du presseur attribué) ; `cerveau.decide` (relais ; décide seul le presseur sans attribution : indiscipline ou sans rôles d'équipe, section 4 ; pendant une passe adverse en vol, le joueur sans rôle suit la même branche, avec pour porteur le receveur à son point de réception, porteur virtuel exposé par la mise à jour des rôles de la défense, source unique, lu par le cerveau, `L188`, DEC-213) | `defense.press_point` (ligne de passe ou de tir fermée) ; sans attribution : le ballon (pendant une passe adverse en vol : le point de réception du receveur, jamais le ballon), ou derrière le presseur affecté | `defense.press_intensity` ; sans attribution : pleine allure | v2-collectif/07, 08, 10a, 10k, 11g, v2-realisme/L188 | Work Rate (allure, repos `defense.press_rest_s`), Teamwork (sortir du bloc, `defense.leave_probability`), Anticipation (situation perçue) |
| Marquer | `MARQUAGE` | `defense.DefensiveRoles.update` (cible : marquage des 25 m et suivi du pressing) ; `cerveau.decide` (allure) | côté but de l'attaquant (`defense.marking_distance_m`), ou côté ballon du receveur suivi | `defense.follow_intensity` (vitesse de l'attaquant suivi) | v2-collectif/07, 10b, 10f, 18d ; L112b (suivi du pressing) ; L140b (marge du suiveur pendant la passe, `pass_anchor` du `L113`, retirée : `FOLLOW_M` strict autour du point de réception courant ; engagement du suiveur et du marqueur : diagnostic `L149`) | Marking (distance), Teamwork (suivre le pressing, `defense.follow_probability`), Pace (allure suivie) |
| Couvrir | `COUVERTURE` | `defense.DefensiveRoles.update` (cible) ; `cerveau.decide` (allure) | côté but du porteur, décalée de l'erreur `bloc.Bloc.placement_error` | `defense.follow_intensity` | v2-collectif/07, 10b, 10b2, 18d | Positioning (erreur), Pace (allure suivie) |
| Compenser | `COMPENSATION` | `defense.DefensiveRoles._compensate` (cible) ; `cerveau.decide` (relais, allure par défaut) | place laissée par le partenaire sorti | pleine allure (aucune loi : constat 6.2) | v2-collectif/09 | Teamwork (combler la place, `defense.DefensiveRoles._covers`) |
| Tenir une zone de la surface | `ZONE_SURFACE` | `defense.DefensiveRoles.update` (cible) ; `cerveau.decide` (relais, allure par défaut) | zone de la surface tenue quand le ballon est sur l'aile | pleine allure (aucune loi : constat 6.2) | v2-realisme/10f | aucun |
| Se replier | `REPLI` | `cerveau.decide` | `bloc.Bloc.target` (sans attendre l'écart toléré) ; la marge de 3 m derrière le ballon après une perte dans son camp (10m3) est retirée au `L140c` (rustine R10 ; place côté but selon la menace : diagnostic `L150`) | `defense.retreat_intensity` (Work Rate seul) ; urgence `defense.retreat_urgent` | v2-collectif/10, v2-attributs-contextes/03, v2-realisme/10m3, L108b, L138b | Work Rate (Teamwork retiré de l'allure au L138b, DEC-035 ; il agit par le retard de ligne), Pace (urgence) |
| Appeler | `APPEL` | `cerveau.decide` | `off_ball.choose_space` ou `off_ball.depth_run` (en arc : `off_ball.arc_point`) ; ramenée en deçà du hors-jeu (`offside.clamp_to_onside`) ; équilibre (`cerveau.stays_behind`) | `off_ball.run_intensity` (urgence : contre-attaque, porteur prêt) | v2-collectif/06, 09b, 09c, 09i, 11, 14, 16, 23 ; v2-realisme/02f, 02g, 09g, L06b, L108a | Off the Ball (délai, rayon, timing, hors-jeu), Decisions (meilleur espace), Teamwork (équilibre, plan de passe), Anticipation (contre-attaque) |
| Attaquer la surface | `ATTAQUE_SURFACE` | `cerveau.decide` | `attaque_surface.zone_spot` ; en attente : `attaque_surface.staging_spot` ; hors-jeu | `off_ball.run_intensity` | v2-realisme/31b1, 31c, 31d | Off the Ball (timing, hors-jeu), Anticipation (délai) |
| Garder derrière le ballon | `GARDE` | `cerveau.decide` | `attaque_surface.guard_place`, sinon `bloc.Bloc.replacement` | couverture : `defense.follow_intensity` ; place : `defense.replacement_intensity` × `bloc.return_share` | v2-realisme/31e, 43e, L119 | Teamwork (rester dans la garde), Work Rate, Pace |
| Soutenir | `SOUTIEN` | `cerveau.decide` | le ballon (porteur coéquipier) | pleine allure | v2-collectif/02 | aucun |
| Porter le ballon | `PORTEUR` | `cerveau.decide` | direction de conduite choisie (`decision.choose_action`), rendez-vous de la touche (`conduite.meeting_point`) | `decision.dribble_speed_factor` (gêne comprise) ; réception : pas de contrôle | v2-socle/06, v2-collectif/33, v2-realisme/04d, 04d2, 04f, 07e, L17b | Dribbling, Pace |
| Recevoir une passe | `RECEVEUR` | `cerveau.decide` | `anticipation.receiving_point` | pleine allure | v2-collectif/02, L40a, L40b ; v2-realisme/15a1 | Anticipation |
| Attaquer un ballon aérien de son équipe | `BALLON_AERIEN` | `cerveau.decide` | point d'attaque retenu (`jeu_aerien`) ; ballon laissé descendre, offert seulement si le ballon arrive à la poitrine avant de sortir de la portée (`match._chest_instant`, L57a) : `anticipation.receiving_point` | pleine allure | v2-realisme/15a2, 43i, L57a | (choix du point : `jeu_aerien`) |
| Couper une passe lue | `LECTURE` | `cerveau.decide` | point d'interception lu (`cerveau.perceive`) | pleine allure | v2-collectif/02, 08 | Anticipation |
| Aller au ballon libre | `BALLON_LIBRE` | `cerveau.decide` (ballon sans porteur ni receveur, ou passe de son équipe ; plus pendant une passe adverse en vol avec receveur, qui relève de « Presser » depuis le `L188`) | `anticipation.loose_ball_target` | pleine allure | v2-collectif/02, 11g, v2-realisme/L188 | Anticipation |
| Gardien | `GARDIEN` | `cerveau._keeper` (placement, face-à-face, tir en vol) ; hors placement, la branche de champ du geste (porteur, receveur, passe lue, ballon libre : lignes de ces rôles), rebaptisée « gardien » (constat 6.4) | `gardien.placement` + `gardien.placement_error` ; `gardien.bisector_point` | pleine allure ; `gardien.face_intensity` ; appuis : `gardien.SET_INTENSITY` | v2-realisme/03a à 03n, 05h, L35b, L35c | Positioning, Rushing Out, One on Ones, Eccentricity (voir `docs/CARTE_ATTRIBUTS_V2.md`) |
| Jouer une remise en jeu | `REMISE` | `cerveau.think` | point de remise | trot de replacement | v2-collectif/29 | aucun |
| Reculer après un hors-jeu sifflé | `HORS_JEU` | `cerveau.think` | place de départ | allure d'hésitation | v2-collectif/23 | aucun |

## 3. Ajustements transversaux et exécution

Ils modifient la consigne de n'importe quel rôle, à des moments précis, sans décider du comportement. Le test les autorise **seulement** pour les sites sans rôle (`dataclasses.replace` d'une consigne déjà décidée, ou consigne d'évitement). Colonne « Couche » lue par le test.

| Couche | Ce qu'elle change | Quand | Tickets |
|---|---|---|---|
| `cerveau.think` | allure plafonnée à l'hésitation | le défenseur a vu le drapeau (« play the whistle ») | v2-collectif/23 |
| `match._step_player` | cible dans le prolongement de sa course, allure gardée ; ou freinage sur place | battu (`BEATEN_RUN_M`) ; au sol après un glissé raté | v2-realisme/04r, 04j |
| `evitement.avoid_teammates` | cible infléchie ou allure réduite, côté tenu | coéquipier sur sa route ; le prioritaire passe (porteur, receveur, gardien qui sort, chasseur du ballon libre) | v2-realisme/11f, 15a2 |

Pour mémoire, hors du test : `cerveau.think` rend aussi l'intention précédente telle quelle (tête tournée, 08e ; perte pas encore perçue, 10), sans la modifier ; `movement.step` exécute la consigne (Pace, Acceleration, Agility, fatigue) ; arrivé à moins de 0,1 m d'une cible qui bouge, il vise la vitesse de cette cible reçue avec la consigne, plafonnée comme hors de la zone, au lieu de s'arrêter (v2-realisme/L134, DEC-027) : exécution de la consigne, aucune décision ni lecture d'attribut nouvelle.

## 4. Sites sans rôle lisible, résolus

Une consigne posée avec le rôle en variable, hors d'une branche `if role == …`, est résolue ici par ses actions. Colonnes « Couche », « Actions » et « Rôles » lues par le test.

| Couche | Actions | Rôles | Pourquoi |
|---|---|---|---|
| `cerveau.decide` | « couvrir » | `PRESSEUR` | sortie du bloc sans attribution alors qu'un presseur est déjà affecté : il couvre derrière lui (11g) |
| `cerveau.decide` | « aller au ballon » | `PRESSEUR` | sortie du bloc sans attribution (indiscipline, Teamwork, 07), ou presseur sans rôles d'équipe (tests) |

## 5. Décisions sans déplacement

| Comportement | Couche qui décide | Ce qui en dépend | Tickets d'origine | Attributs lus |
|---|---|---|---|---|
| Passer, tirer, conduire (choix du porteur) | `decision.choose_action` (options : `decision.evaluate_options`) ; prix d'une perte : `danger.loss_cost` à la place du porteur, pour tout porteur, dans la transition de son équipe (exceptions par poste du `L94`, gardien « but vide » et dernier défenseur en conservation, retirées au `L140a`) ; à la fin d'une rotation, le geste décidé part (renoncement à la ligne fermée et sa marge de 0,3 retirés au `L156`, repli (B) : aucune autre couche ne fait renoncer ; redécision sur ce qu'il voit à reprendre en phase 4) | exécution de la passe et du tir dans `match` | v2-collectif/02 et suivants, v2-realisme/04d, L94, L140a, L156 | voir `docs/CARTE_ATTRIBUTS_V2.md` (Passing, Vision, Decisions, Finishing, Long Shots…) |
| Orientation du corps sans ballon (cap) | `match._step_player` choisit le point regardé (ballon ; receveur visé : `reception.open_facing`, sauf s'il est pris dans le dos, `reception.pinned_from_behind` : il regarde alors le ballon ; lue au départ de la passe et à ses tours de tête, puis relue entre deux tours sur ce qu'il perçoit, à sens unique, L20a1 ; geste en cours) ; défenseur de la dernière ligne sans ballon, rôle de placement : `posture.defender_facing` (de trois-quarts, rotation max(0, θ − 90°) vers l'attaquant surveillé à sa position perçue, L53b, DEC-065) ; exécution : `movement.desired_facing` et `movement.turn_toward` (le choix « se retourner vers sa course », `movement.faces_run`, garde le ballon) | perception (`vision.seen_by`, mémoire `perception_memory`), vitesse selon le cap (`movement.direction_speed_factor`), type de réception (`reception.reception_type`) | v2-realisme/07a, 07b, 07c, 07e, 07f, L53b, L20a1 | Agility (rotation) ; aucun pour la posture (qualité par Vision, Anticipation, Marking déjà lus ailleurs) |
| Timing du saut et instant de prise de la tête | `match._draw_timing` (un tirage par joueur et par vol, flux DUEL) ; perte de hauteur : `portee.effective_ceiling_m`, seul calcul ; instant : `match._head_instant` (au front, sauf si un adversaire peut jouer le ballon avant, `match._opponent_instant`, ou s'il sort de sa portée) | atteinte du ballon en vol (`match._step_loose_ball`, `match._reaches_after`), duel aérien (`duel_aerien.effective_height_m`), part du fouet du cou (`tete.neck_share`, posée sur le double `decision.header_twin`, lue par `tete.head_speed_mps`) ; anticipations, contres, tirs et mains du gardien : plafond ordinaire (`portee.player_ceiling_m`) | v2-realisme/L55c | Heading (timing) ; Jumping Reach et taille (hauteur maximale) |
| Remise de la tête : vitesse, départ, précision | `tete.header_max_speed_mps` (plafond du choc tête contre ballon : ballon reçu, corps, élan) ; `possession.pass_launch` avec ce plafond et la note `possession.header_pass_note` (loi d'écart `possession.pass_error_sigmas`, sans `possession.one_touch_precision` ; état au contact, L55b : × (1 + `off_balance`), direction × `possession.header_spread`, sensibilité `tete.sensitivity` / `tete.S_REF`) ; départ à la hauteur du contact (`match._launch_from_head`) | choix du geste (`decision.evaluate_options` : même plafond, même note) ; joueurs qui attaquent la retombée (`match._select_aerial`) | v2-realisme/15c1, L55a, L55b | Heading (vitesse de la tête) ; contexte remise de la tête (Heading, Passing) ; Passing (dosage) ; Composure (pression) ; contexte geste en déséquilibre (Balance, Technique : `off_balance`, posé par le contact perdu, une seule couche) |
| Dégagement : force, départ, précision, contre | tête : `possession.header_clearance_reach` (vitesse totale du choc `tete.header_max_speed_mps`, à `hauteur.MAX_LAUNCH_ANGLE_DEG`, depuis la hauteur du contact ; la distance en découle ; vitesse 0 : direction impossible, pas de dégagement, remise de dernier recours ou ballon non touché, `decision.header_options`, DEC-250), écart `possession.header_clearance_launch` (loi `possession.pass_error_sigmas` de la remise de la tête, note : Heading seul) ; pied : `match._launch_clearance` (30 m, `decision.CLEARANCE_DISTANCE_M`), contre au départ `decision.launch_blocked` ; direction, tête et pied : `decision.clearance_direction` (droit devant, dette D-80) | valeur du dégagement (`decision.header_options`, même portée que l'exécution ; `decision.foot_clearance_options`, contre compté) ; joueurs qui attaquent la retombée (`match._select_aerial`) | v2-realisme/15c1, v2-collectif/L43b, v2-realisme/L57b | Heading (vitesse de la tête, précision) ; Composure (pression) ; contexte geste en déséquilibre (Balance, Technique : `off_balance`, une seule couche) ; aucun au pied |
| Tirer : issue | `shooting.shot_probability`, `shooting.classify_unscored` | arrêt du gardien (`shooting.keeper_reach_m`) | v2-socle, v2-realisme/05 | Finishing, Composure, Long Shots |
| Face-à-face (le porteur est-il seul face au gardien ?) | `shooting.one_on_one` : 25 m ou moins, ligne de tir libre (`shooting.block_probability` nulle) et pression au tir nulle (`shooting.shot_pressure`, même règle que la frappe ; L153, DEC-047) | profil du gardien à l'arrêt et au jugement du tireur (`shooting.keeper_profile`), avance du gardien (`gardien.face_to_face`) | v2-realisme/03e, 03b1, L153 | aucun (géométrie) ; en dépend One on Ones du gardien |
| Duel : tenter un tacle, son issue | `duel.should_attempt_tackle`, `duel.tackle_attempt_factor`, `duel.resolve_tackle` | faute (`duel.foul_probability`, puis selon l'issue du tirage de réussite : `duel.tackle_foul_given_outcome`, une seule couche dans `duel.resolve_tackle`, ticket v2-realisme/L152), ballon dévié | v2-realisme/04 (lot du duel), v2-realisme/L152 | Tackling, Aggression, Balance, Strength |
| Ballon pris au contact du porteur (seul calcul, DEC-045) | tacle gagné (`duel.resolve_tackle`) ou contournement et crochet ratés (`duel.gesture_outcome`, tiré une fois avec le duel) ; issue commune `match._ball_won_at_contact` (maîtrisé ou contré, part `duel.clean_tackle_share`) | perte en conduite : touche lâchée sans attribution (`conduite.LOOSE_TOUCH_STRETCH`), jouée sur le terrain (`match._touch_intercepted`, contrôle par First Touch) ; rotation : touche longue (`decision.long_touch_velocity`) | v2-realisme/11u, L145, L151 | Tackling, Dribbling (et attributs du duel) ; aucun pour l'attribution |
| Estimer le temps pour atteindre un point (grandeur partagée par les décisions qui comparent des temps d'arrivée) | `movement.time_to_reach_s` (élan contraire au point freiné d'abord par `movement.decel_max_mps2`, élan vers le point et de côté compté par `movement.first_pass_s` depuis le `L164c2`, montée en vitesse exacte de `step` par `movement.time_to_cover_s`, vitesse atteignable `movement.reachable_speed_mps` ; délai éventuel passé par l'appelant) ; cible en mouvement : `movement.time_to_meet_s` (même modèle, premier instant où le joueur peut être là où elle sera, `L164d`, DEC-288), lu seulement par `defense.DefensiveRoles._keep` pour le presseur ; lu par `defense.arrival_time_s`, `reception.pinned_from_behind`, la lecture de passe (`anticipation.reading_point`, appelée par `pass_readers` ; côté ballon, trajectoire freinée au sol `freinage.travel_time_s`, DEC-210), le point de rencontre (`anticipation.meeting_point`, jusqu'à la portée de contact `portee.LEG_REACH_M` depuis le `L195`), le point d'attaque aérien (`anticipation.aerial_attack`) et l'instrument des grosses occasions (`occasion._arrival_s`, lecture seule) depuis le `L164b` | choix du presseur et titulaire (`defense.DefensiveRoles._press_pool`, `_keep`), couverture, zone de surface, compensations, premier au ballon libre (`cerveau`), sortie du gardien (`gardien`), lecteurs d'une passe au sol et leur course de coupe, point de réception (receveur, marqueur, gardien, attaque de surface, `anticipation.receiving_point`), attaquants aériens éligibles (`jeu_aerien.select_attackers`) ; le délai de réaction (Anticipation) reste une couche à part, ajoutée par l'appelant (aucun dans la lecture de passe, qui lit Anticipation par son tirage : DEC-207, R1 ; délai unifié de la défense abandonné, DEC-285). Encore hors de cette grandeur, à y passer dans leur phase : `movement.reach_in_m`, `decision.race_arrival_s` (qui partage déjà `time_to_cover_s`) et `decision.arrival_s` au `L165` | v2-collectif/25, v2-realisme/L08a, L163 (DEC-076), L164b (DEC-210), L164c2 (DEC-285), L164d (DEC-288) | Pace, Acceleration, Agility (freinage de l'élan contraire, `L164c2`), Stamina (par la réserve d'énergie) |

## 6. Constats à la création (lecture, aucun correctif ; à ranger par le propriétaire)

1. **Marquer et couvrir : cible et allure dans deux fonctions.** `defense.DefensiveRoles.update` décide de la cible, `cerveau.decide` de l'allure (`defense.follow_intensity`), alors que le presseur reçoit les deux de `update` (`defense.press_intensity`). Une seule couche par dimension, conforme ; à garder en tête si l'allure du marquage change.
2. **Compenser et tenir une zone : pleine allure, sans loi ni attribut.** L'intention prend l'allure par défaut (1,0). Ce n'est pas une seconde couche, c'est une loi absente : à signaler à l'audit 2 (`L139`).
3. **Revenir à sa place : deux couches pour un même rôle, dans deux contextes disjoints.** `cerveau.think` au ballon mort, `cerveau.decide` en jeu. Elles ne se recouvrent pas (le ballon mort sort de `think` avant `decide`).
4. **Le gardien passe par les branches de champ** pour le porteur, le receveur, la passe lue et le ballon libre (`cerveau._keeper` → `cerveau.decide`, puis rôle `GARDIEN`) : une couche, la même que pour le joueur de champ.
5. **Teamwork, double comptage déjà tranché** : la tolérance ne règle plus l'allure (`L128`, `bloc.return_share`) ; elle garde l'étiquette « tenir sa place » et le retard de ligne (`L114`). Le registre l'enregistre tel quel.

## 7. Sites écartés (pas une consigne de déplacement)

`dataclasses.replace` qui change un champ `target` d'un objet qui n'est pas une consigne. Colonnes « Couche » et « Objet » lues par le test ; l'écart ne vaut que pour cet objet dans cette fonction.

| Couche | Objet | Pourquoi |
|---|---|---|
| `decision.evaluate_options` | `option` | option de passe : `target` est le receveur visé |
| `match._step_ball` | `action` | passe en cours : receveur relu à sa position du pas |

## 8. Sites par couche et par rôle

Relevé exact, comparé à l'égalité par le test : nombre de sites où la couche pose une consigne pour le rôle, et actions de ces sites (« — » : consigne sans action, `Assignment` ou ajustement). Un site qui sert deux rôles compte pour chacun. Rôle « tous » : ajustement transversal (section 3). Toute ligne qui change ici se justifie dans le ticket qui la change.

| Couche | Rôle | Sites | Actions |
|---|---|---|---|
| `cerveau._keeper` | `GARDIEN` | 3 | « fermer l'angle », « se replacer » |
| `cerveau.decide` | `APPEL` | 1 | « se démarquer » |
| `cerveau.decide` | `ATTAQUE_SURFACE` | 1 | « attaquer la surface » |
| `cerveau.decide` | `BALLON_AERIEN` | 2 | « attaquer le ballon », « laisser descendre le ballon » |
| `cerveau.decide` | `BALLON_LIBRE` | 1 | « aller au ballon » |
| `cerveau.decide` | `COMPENSATION` | 1 | « compenser » |
| `cerveau.decide` | `COUVERTURE` | 1 | « couvrir », « marquer » |
| `cerveau.decide` | `GARDE` | 3 | « couvrir », « se replacer », « tenir sa place » |
| `cerveau.decide` | `LECTURE` | 1 | « couper la passe » |
| `cerveau.decide` | `MARQUAGE` | 1 | « couvrir », « marquer » |
| `cerveau.decide` | `PORTEUR` | 6 | « conduire », « contrôler », « se retourner » |
| `cerveau.decide` | `PRESSEUR` | 4 | « aller au ballon », « couvrir », « presser » |
| `cerveau.decide` | `RECEVEUR` | 3 | « attendre le ballon dans les pieds », « venir au ballon » |
| `cerveau.decide` | `REPLACEMENT` | 2 | « se replacer », « tenir sa place » |
| `cerveau.decide` | `REPLI` | 1 | « se replier » (`L140c` : l'action de retour derrière le ballon du `10m3` est retirée) |
| `cerveau.decide` | `SOUTIEN` | 1 | « aller au ballon » |
| `cerveau.decide` | `TENIR` | 2 | « se replacer », « tenir sa place » |
| `cerveau.decide` | `ZONE_SURFACE` | 1 | « tenir sa zone » |
| `cerveau.think` | tous | 1 | — |
| `cerveau.think` | `HORS_JEU` | 1 | « reculer » |
| `cerveau.think` | `REMISE` | 1 | « aller tirer la remise » |
| `cerveau.think` | `REPLACEMENT` | 1 | « se replacer » |
| `defense.DefensiveRoles._compensate` | `COMPENSATION` | 1 | — |
| `defense.DefensiveRoles.update` | `COUVERTURE` | 1 | — |
| `defense.DefensiveRoles.update` | `MARQUAGE` | 2 | — |
| `defense.DefensiveRoles.update` | `PRESSEUR` | 1 | — |
| `defense.DefensiveRoles.update` | `ZONE_SURFACE` | 1 | — |
| `evitement.avoid_teammates` | tous | 3 | — |
| `match._step_player` | tous | 2 | — |
