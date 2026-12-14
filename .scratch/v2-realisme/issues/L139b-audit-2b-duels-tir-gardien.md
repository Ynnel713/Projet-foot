# L139b: Audit 2b : duels, tir et gardien (diagnostic, moteur inchangé)

**Status:** livré (14/12/2026), validé expert + QC ; phase 0, ordre 7 (`L136`), seconde moitié du `L139` découpé, après le `L139a`.

**Origine :** `L139`, découpé au lancement sur décision du propriétaire du 14/12/2026 (« Découper en L139a/L139b »). Ce ticket couvre les duels (tacle, faute, duel aérien), le tir (probabilité, issue) et le gardien (placement, face-à-face, arrêt).

**Classification :** systémique (méthode) ; mesure seule, aucun fichier de `v2engine/` (clôture allégée). **Critère d'arrêt :** tout correctif moteur est hors de ce ticket : un ticket par correctif, en phase 0 (règle 2 du `L136`).

**What to build :** sur le modèle du `L112` et du `L139a` : inventaire par comportement (fichier, fonction, ticket d'origine, attribut lu, constante, ce qu'elle corrigeait à l'époque) pour `duel.py`, `duel_aerien.py`, `shooting.py`, `gardien.py`, `cerveau._keeper` ; doublons, contradictions, doubles comptages (R1 à R5) ; rustines au sens du `L115` ; mesure en match si une couche le demande (critères déclarés avant la série) ; rapport classé par poids, propositions au propriétaire.

**Blocked by :** `L139a` (même méthode, même sonde si utile). **Bloque :** `L141`.

## Estimation

Inventaire 1 h 15 ; mesure 30 min ; rapport 40 min ; clôture allégée 40 min. **Total 3 h 05**, confiance moyenne. Temps machine à part : une série de 100 matchs (environ 10 à 20 min, PC), suite complète.

## Acceptance criteria

- [x] Inventaire des duels, du tir et du gardien, avec ticket d'origine, attribut, constante et rôle
- [x] Doubles comptages analysés au regard de `docs/CARTE_ATTRIBUTS_V2.md` (R1 à R5) ; rustines et calibrations précoces au sens du `L115`
- [x] Mesure en match, PC, critères déclarés avant la série ; moteur inchangé (empreintes identiques avec et sans sonde) ; alerte rejouée sur les graines 100 à 199
- [x] Rapport classé et propositions au propriétaire, sans modification de `v2engine/` ; suite complète passée

## Comments
- 14/12/2026, création par découpage du `L139` (décision du propriétaire du 14/12/2026).
- 14/12/2026, lancement (« Lance l139b ») ; estimation inchangée (3 h 05).
- 14/12/2026, avis de Fred demandé sur chaque proposition (demande du propriétaire : « Pense a donner la recommandation de Fred pour chaque question ») : niveau 3 sur l'ensemble, reporté sous Q1 à Q8.
- 14/12/2026, suite complète (PC, en parallèle) : un échec au premier passage, `test_analyse_estimations` (ligne du `L139a` du registre `docs/agents/suivi-estimations.md` à 8 colonnes au lieu de 10, défaut présent sur `main` depuis `c0a07dc`) ; ligne complétée (confiance, temps machine, lus dans ce ticket-là) ; second passage : **4 469 passés, 5 ignorés** (6 min 26).
- 14/12/2026, passage 1 : expert APPROVED (`L139b-expert-1.md`, empreinte `b24756da`) ; QC VALIDÉ (réserve non bloquante : rattachement du face-à-face au tir par l'ordre des appels, T1 témoin ; l'expert l'a vérifié correct) ; clôture journalisée VALIDÉ (base `1fa7420`). Facultatifs de l'expert : A1 (Q1 : les 74 % reposent sur le compteur des 24,25 dépossessions, à vérifier en tête du diagnostic, comme le demande Fred), A2 (gradient des captés par tiers de la chance du 28a en partie tautologique, l'issue étant tirée sur cette variable ; décider Q4 sur le gradient par tiers de marge écart / portée).
- Durée réelle hors clôture : environ 2 h 05 (inventaire 1 h 20, sonde et mesure 25 min, rapport et avis de Fred 20 min) ; temps machine à part : sonde 2 × 100 matchs (environ 18 min chacune), suite complète 2 × 6 min 30.

### Mesure : critères déclarés avant la série (14/12/2026)

Base : `main` à `1fa7420` (moteur identique à `d24861c`, base du `L139a` : `git diff d24861c 1fa7420 -- v2engine` vide ; dernier changement de `v2engine/` : `df42ca3`, `L133`). PC, graines 0 à 99. Sonde hors moteur `mesures/L139b-sonde.py` : elle enveloppe `match.post_shot_xg`, `match.save_outcome`, `match.one_on_one` et `match.occasion_quality` sans tirage ; les variantes du gardien sont calculées sur des copies (`occasion_quality` ne tire rien). Contrôle : empreintes des matchs 0 à 2 identiques à celles du `L139a` (`3ea531f6b11d08b2`, `a2519f64fb4b7662`, `19d6311ddc138b56`). Aucun réglage de volume n'en découle (règle d'or).

| Critère | Ce qu'il dit | Seuil (« la couche tient ») |
|---|---|---|
| K1 : issue de l'arrêt (capté, repoussé, claqué) | elle lit la chance d'avant la frappe du modèle analytique du `28a` (`flight.chance` = `shot_probability`), pas ce que le gardien a eu à arrêter ; accord avec l'xG après frappe (`post_shot_xg`) du même arrêt, rang de Spearman | ρ ≥ 0,5 |
| K2 : Eccentricity reste une tendance (« jamais une qualité ») | chance de but du tir (`occasion_quality`) avec le vrai gardien à Eccentricity 99 contre 25 (Anticipation inchangée), rapportée à la référence 40, moyenne sur les tirs | écart relatif moyen ≤ 2 % en valeur absolue |
| Témoin T1 (lu, pas de seuil) : poids de One on Ones | part des tirs jugés en face-à-face par le moteur (`one_on_one`) et écart de chance de but entre One on Ones 25 et 90 sur ces tirs | — |

Constats tirés des données existantes, lus pendant l'inventaire (série « après » du `L133`, `mesures/L133-apres-100.json`, même moteur) : ce ne sont pas des critères testés, ils ont été lus avant d'être posés ; ils fondent des propositions de mesure, pas des verdicts.

### Inventaire (lecture du code, base `1fa7420`)

**1. Tacle (initiative du défenseur)** : `match._step_ball` (porteur à moins de 1,5 m) → `duel`.

| Couche | Où | Ticket | Attribut | Constante | Rôle, ce qu'elle corrigeait |
|---|---|---|---|---|---|
| Fréquence | `attempt_tackle_probability`, `should_attempt_tackle` | socle/06, 11s | Aggression | `_ATTEMPT_BASELINE` 0,047, `_ATTEMPT_AMPLITUDE` 0,033 | taux par seconde de contact ; **calé sur un volume** (30 à 40 tacles par match), puis multiplié par 1,567 quand le facteur du 11h l'a fait tomber à 22,5 |
| Qui tente | `best_placed_tackler` | 11p | — | `TACKLE_RADIUS_M` 1,5 m, `TACKLER_ANGLE_TIE_DEG` 10° | un seul tacleur par pas, le mieux placé |
| Quand tenter | `tackle_attempt_factor`, `defensive_urgency`, `box_prudence` | 11h, 04a, 21c1 | contexte « choix défensif » (Decisions, Anticipation) ; Decisions (surface) | angle 1 / 0,6 / 0,15 ; par derrière 0,40 / 0,15 / 0,05 ; plongé 1,3 / 1 / 0,5 ; surface 0,75 / 0,5 / 0,35 ; urgence 20 m et 45° | discernement : pas de tacle par derrière ni plongé hors urgence, prudence dans sa surface |
| Réussite | `tackle_success_probability` × `tackle_approach_factors` | collectif/18 (A1), 12c, 11d | Tackling contre Strength | angle 1 / 0,9 / 0,6 ; − 3 % par m/s au-delà de 2 m/s (≥ 0,85) | A1 a retiré Aggression de la réussite (double comptage) |
| Faute | `foul_probability` × approche | collectif/30, 11d | Aggression | **`_FOUL_BASELINE` 0,30** (« environ 30 % des tacles, une dizaine de fautes par match »), angle 1 / 1,3 / 2,0, + 10 % par m/s (≤ 1,5), plafond 0,9 | une faute annule le gain du ballon ; les facteurs du 11d multiplient la base sans la recaler |
| Propreté | `clean_tackle_share` | 11u | (même tirage que la réussite) | `SLIDE_CLEAN_FACTOR` 0,5 | gagné net ou contré (déviation 05d) |
| Glissé | `slide_candidates`, `tackle_probabilities(sliding)` | 04j | idem | 2,5 m ; fréquence × 0,5 ; réussite × 1,0 à 0,6 ; faute × 1,5 ; au sol 2 s | dernier recours sur un porteur qui s'échappe |
| Après le tacle | `match` | socle/03 | — | `FAILED_TACKLE_RECOVERY_S` 1,5 s, `CONFRONTATION_END_M` 3 m | une tentative par confrontation |
| Contact perdu | `after_contact_*`, `loose_touch_probability`, `off_balance_penalty` | 12c, attributs-contextes/06 | Balance ; contextes « garder le ballon » (Balance, Dribbling), « geste en déséquilibre » (Balance, Technique) | 5 à 40 % de vitesse, 0,1 à 0,6 s ; touche lâchée 3 à 27 % ; pénalité 0 à 0,30 pendant 1 s | interdiction puis gêne (R1 traité au 06) |

**2. Dépossession en conduite** (inventoriée au `L139a`, relue ici pour le duel) : `decision.dribble_lost` puis `lost_carry_outcome` (04a, 04b). La perte se tire sur `keep_ball_probability` (Dribbling du porteur et gêne seulement) ; le ballon va à l'adversaire le plus proche à moins de `DISPOSSESSION_RADIUS_M` avec la probabilité de la gêne. **Aucun attribut du défenseur** (ni Tackling, ni Aggression) ; la Strength du porteur n'y résiste pas.

**3. Contournement et crochet** (initiative du porteur)

| Couche | Où | Ticket | Attribut | Constante | Rôle |
|---|---|---|---|---|---|
| Chance du geste | `take_on_probability`, `hook_probability` | 04g, 04h | Dribbling contre Tackling | **`TAKE_ON_BASELINE` 0,45** (essai à 0,30 refusé au `L18b`, recalage renvoyé au `L76` et au `L80`), `HOOK_BASELINE` 0,50, vitesse relative ± 6 % / ± 8 % par m/s | dé pondéré, même fonction à la décision et à la résolution |
| Vulnérabilité du défenseur | `take_on_vulnerability` | 04r | contexte « lire le geste » (Anticipation, Decisions) ; Aggression par la distance d'arrêt du presseur | distance, appuis, orientation, lecture ; produit 0,6 à 1,4 | état réel du défenseur au moment du geste |
| Rotation du défenseur (crochet) | `hook_turn_s` | 04h | Agility | neutre à 0,25 s, + 8 % par 0,1 s (0,85 à 1,2) | Agility compte dans la chance du crochet, puis dans le retour du battu (physique) : « même qualité, en réaction puis en récupération » |
| Battu | `match._take_on`, `beaten_direction` | 04r | — | `TAKE_ON_BEATEN_S` 0,5 s, `BEATEN_RUN_M`, `BEATEN_LEAN_INTENSITY` 0,3 | ni tacle ni contact jusqu'au passage du porteur ; la suite est physique |

**4. Contacts sans le ballon** : collision asymétrique `contact_share` (11b, Strength, 25 à 75 %) ; duel d'épaule `shoulder_contact`, `resolve_shoulder_duel` (11c : Strength décide, faute du gagnant × 0,15 de celle d'un tacle, Aggression ; surface : Decisions ; perdant : Balance, 12c ; décalage 0,5 m en 3 pas).

**5. Duel aérien** (`duel_aerien.py`, 15b1 et 15b2 reportés aux `fusion-sur-main/04b1` à `04b3`) : hauteur effective = taille + détente (Jumping Reach, 85 % sans élan à moins de 3 m/s) + placement ± 6 cm (Strength, part du contact) ; gagnant tiré sur une courbe en S (`DUEL_SCALE_M` 0,18 m, 10 à 90 %) ; fautes selon la situation (épaule 0,10, par derrière 0,50, bascule 0,80 × la faute d'un tacle, Aggression ; surface : Decisions ; gravité propre 20 % et 1 %) ; `LANDING_S` 0,2 s. **Heading et Bravery ne sont lus nulle part** (carte : « à créer », `15c`, `17b`) : la qualité de la tête et le courage au contact n'existent pas encore.

**6. Tir**

| Couche | Où | Ticket | Attribut | Constante | Rôle, ce qu'elle corrigeait |
|---|---|---|---|---|---|
| Décider de tirer | `decision.shot_value` → `shooting.shot_outcome_shares` | 33, 05e, 18k | (lois de la résolution) | `SHOOTING_RANGE_M` 30 m | chance de but et de contre par les lois physiques du tir (05e) |
| Gardien lu par le tireur | `gardien.as_read_by_shooter`, `on_the_ground` | L35c, L37b | — | — | il ne voit pas l'erreur de placement de moins d'un mètre ; il voit le gardien au sol |
| Précision | `shot_error_sigma` | 35b, 28a, attributs-contextes/06 | Finishing (surface) ou Long Shots ; pression (paliers StatsBomb) amortie par Composure (R3) ; déséquilibre | **`SHOT_ERROR_SIGMA_RAD` 0,18** (calé sur 30 à 35 % de tirs cadrés), `SHOT_AIM_HEIGHT_M` 1 m, `SHOOTER_SKILL_EXPONENT` 0,5 | écart gaussien en largeur et en hauteur |
| Visée | `aim_angles`, `draw_shot_error` | 05l | — | **`AIM_INSIDE_POST_M` 2,5 m** (choisi sur la part d'arrêts 58,5 / 81 %) | côté tiré à pile ou face ; le tireur ne lit pas le gardien |
| Dévissé | `_shank_share` | 35b | (par l'écart) | `SHANK_SHARE` 0,04 × (écart relatif)² | |
| Vitesse de frappe | `match.SHOT_SPEED_MPS` = `MAX_PASS_MPS` | 05a | — | — | la même pour tous : la puissance n'existe pas (35a) |
| Contre | `match._blocked`, `_block_covers` | 05c, 05d, hauteur/03a | — | `BLOCK_CHANCE` 0,6, `BLOCK_BODY_M` 0,41, **`BLOCK_REACTION_S` 0,10** (« recalé hors ligne vers le repère de 22,5 % » de tirs contrés) | contre physique ; Bravery non lue |
| Cône analytique | `block_probability` | 33, 28a | — | `BLOCK_WIDTH_M` 1 m | n'est plus la règle du contre ; **sert encore à définir le face-à-face** (`one_on_one` : aucun défenseur dans ce cône) |
| Modèle analytique du 28a | `shot_probability`, `keeper_position_factor`, `shot_pressure` | 28a | Finishing / Long Shots, Composure | `_XG_LOGIT`, `KEEPER_REACH_M` 1,5 m (« ponytail »), `KEEPER_COVER_MAX` 0,8, `KEEPER_OPEN_GOAL_MAX` 2,5 | n'est plus la chance de but (remplacé par les lois physiques au 05e) ; **survit dans `ShotFlight.chance`, lue par l'issue de l'arrêt** (`save_shares`) |
| Code sans effet | `attempt_shot`, `classify_unscored` ; `neutral_open_chance` | 28a, 35b ; 06c | — | — | appelés seulement par des tests et des scripts de mesure |

**7. Gardien**

| Couche | Où | Ticket | Attribut | Constante | Rôle |
|---|---|---|---|---|---|
| Placement | `placement`, `depth_for_ball`, `near_post_shift_m`, `approach_anchor`, `sets_for_the_shot` | 03b, 03c, 03n | Rushing Out (hauteur, ballon loin) | `DEPTH_M` 1,5 / 8 m, `LINE_RATIO` 0,4, premier poteau 0,5 m, `APPROACH_SHARE` 0,7, petits pas | bissectrice, hauteur selon la ligne, premier poteau, se poser |
| Justesse | `placement_error` | L35c | Positioning | 0,15 à 0,95 m, nouveau tirage toutes les 3 s | erreur gardée tant que le porteur arme ; invisible pour le tireur |
| Face-à-face | `face_to_face` = `shooting.one_on_one` | 03e, 03b1 | One on Ones (portée debout 0,6 à 1,25 m, à l'arrêt seulement) | `ONE_ON_ONE_RANGE_M` 25 m ; avancée 25 % (≤ 6 m), petits pas à 16 m | définition : porteur à 25 m ou moins, aucun défenseur de champ dans le cône de 1 m du tir |
| Sortie | `race`, `contact` | 03d, 03m, L35b, 03b3a | Rushing Out (marge, distance) ; Pace et Acceleration (temps d'arrivée, R5) | `RUSH_MARGIN_S` 0,5 s, 35 m, **`ABANDON_LEAD_S` 0,3 s** | hystérésis posée contre les demi-tours (L35b) : même famille que R1 du `L115` |
| Sortie inattendue | `whim` | 03b3b | Eccentricity | 0,008 par point au-dessus de 40 (≤ 0,4), `WHIM_LATE_S` 0,1 s | réglée sur un comportement (sorties suicidaires), pas sur un volume |
| Portée sur un tir | `keeper_reach_m`, `keeper_profile`, `_keeper_cover`, `match._keeper_reaches` | 05b, 05h, 05l, 03f, 03b1, 03d, hauteur/03b, L37b | Reflexes (réaction), One on Ones (portée debout en face-à-face), Agility (plongeon) | **`KEEPER_REACTION_S` 0,30** (recalé vers 70 % d'arrêts), **`KEEPER_DIVE_MPS` 6** (recalé vers 60 et 85 % d'arrêts), `KEEPER_DIVE_REACH_M` 2,8 m | même loi à l'évaluation et à l'arrêt ; immobile pendant le vol (élan de la frappe seulement, `cerveau._keeper`) |
| Tir masqué, départ anticipé | `screen_delay_s`, `keeper_lean_odds` | 05k, 03l | Eccentricity (partir tôt), Anticipation (bon côté) | retard ≤ 0,3 s ; élan 3 m/s ; vol ≤ 0,5 s | Eccentricity « tendance, jamais une qualité » (K2) |
| Au sol | `ground_time_s` | L37b | Agility (second rôle) | 0,5 à 1,3 s | |
| Issue de l'arrêt | `save_shares`, `fumbles` | 28b, 03b2 | Handling | `SAVE_DIFFICULTY_REF` 0,30, parts captées 0,70 → 0,25, claquées 0,25 → 0,60, relâchées 0,5 à 10 % | **difficulté lue sur la chance du 28a d'avant la frappe** (K1), pas sur ce que le gardien a eu à arrêter |

### Constats sur les données existantes (série « après » du `L133`, 100 matchs, PC, même moteur)

| Constat | Chiffres (par match) | Lecture |
|---|---|---|
| Ballons pris au porteur par un défenseur au contact | dépossessions en conduite 24,25 ; tacles gagnés 8,37 | 74 % des ballons pris au contact passent par la dépossession, où le défenseur n'a aucun attribut |
| Fautes au tacle | 43,14 tacles tentés ; en faute : 44,5 % des tacles debout (de face 39 %, de côté 50 %, par derrière 68 %), 69 % des glissés ; 19 % des tacles gagnés (8,37 sur 43,14) | environ 20 des 23,7 fautes par match viennent des tacles (85 %) ; le ticket 30 en prévoyait une dizaine, le reste venant des contacts ; charges d'épaule 1,99, duels aériens environ 1,7 |
| Face-à-face | état « face-à-face » du gardien 61,4 ; tirs jugés en face-à-face 13,7 sur 39,4 (35 %) | One on Ones s'applique à un tir sur trois (T1) |
| Contournements | 6,76 par équipe, 73 % réussis ; crochets 8,63, 68 % | réussite haute connue (`TAKE_ON_BASELINE`, recalage au `L76` et au `L80`) |
| Balance après un contact perdu | porteur bousculé qui perd le ballon sans faute dans les 3 s : 20 % (Balance < 50), 16 %, 16 %, 20 % (80 et plus) | pas d'effet visible de Balance (effet de sélection possible) : observation, hors périmètre |
| Témoins (règle 4, lus sans cible) | buts 6,44 ; tirs 39,2 ; conversion 16,4 % ; cadrés 35,7 % ; contrés 20,2 % ; arrêts 7,6 (captés 54 %) | — |

### Mesure (14/12/2026, PC, graines 0 à 99, base `1fa7420`, moteur inchangé)

Fichiers : `mesures/L139b-sonde.py`, `L139b-sonde-100.json` et `.log` (empreintes de chaque match), `L139b-analyse.py`, `L139b-analyse.txt`. Sonde sans effet : empreintes des matchs 0 à 2 identiques à celles du `L139a` (`3ea531f6b11d08b2`, `a2519f64fb4b7662`, `19d6311ddc138b56`). 753 arrêts, 3 918 tirs relevés.

| Critère | Mesure | Verdict |
|---|---|---|
| K1 : issue de l'arrêt contre xG après frappe | ρ = 0,491 ; captés par tiers de la chance du 28a : 63,7 / 61,4 / 43,4 % ; par tiers d'xG après frappe : 62,2 / 55,8 / 50,6 % ; chance du 28a moyenne 0,115, xG après frappe 0,063 | **manqué** de peu (seuil 0,5) : alerte, rejouée sur les graines 100 à 199 (ci-dessous) |
| K2 : Eccentricity 99 contre 25 | − 0,50 % par tir, − 1,22 % sur les sommes (2 117 tirs sur 3 918 concernés) | **tenu** : le départ anticipé reste une tendance |
| T1 : One on Ones | 1 329 tirs sur 3 802 jugés en face-à-face (35,0 %) ; chance de but 0,284 à One on Ones 25, 0,186 à 90 (− 34 %) ; distance médiane 15,9 m (quartiles 12,3 et 18,8 m) | témoin |

**Rejeu de l'alerte K1** (graines 100 à 199, `L139b-sonde-100b.json` et `.log`, `L139b-analyse-b.txt` ; 755 arrêts, 3 914 tirs) : ρ = 0,484, **manqué** confirmé ; captés par tiers de la chance du 28a 62,2 / 61,5 / 50,8 %, par tiers d'xG après frappe 65,3 / 56,0 / 53,2 %. K2 tenu de nouveau (− 0,25 % par tir, − 1,19 % sur les sommes). T1 : 35,6 % des tirs en face-à-face, One on Ones 25 contre 90 : − 33 %. Le propriétaire tranche (`docs/agents/portes.md`).

### Rapport : couches classées par poids (lecture de Claude, à trancher par le propriétaire)

Poids : nombre d'actions par match que la couche touche (série du `L133` et sonde).

1. **Deux calculs pour « le défenseur au contact prend le ballon »** (32,6 ballons par match). La dépossession en conduite (`decision.dribble_lost`, 04a, 04b) donne le ballon à l'adversaire le plus proche sur un tirage qui ne lit que le Dribbling du porteur et la gêne ; le tacle (`duel`) le lui donne sur Tackling contre Strength. Même effet, deux calculs : **double modèle (R1)**. 74 % des ballons pris au contact (24,3 sur 32,6) ignorent le Tackling du défenseur et la Strength du porteur. À l'écran : un défenseur médiocre collé au porteur récupère autant qu'un bon, et un porteur puissant ne protège pas mieux son ballon. **Proposition Q1 : diagnostic (mesure seule)** : ballons pris au contact selon le Tackling du défenseur le plus proche et la Strength du porteur, par canal ; puis décision (un seul calcul du ballon pris au contact) ; avis de Fred d'abord. Classé systémique (deux couches, conduite et duel). — *Avis de Fred (niveau 3 pour l'inscription, 1 pour la mesure)* : d'accord sur le diagnostic, prémisse à resserrer : la perte elle-même (erreur du porteur sous gêne, Dribbling) est légitime ; le doublon porte sur l'**attribution** du ballon au défenseur (`decision.py:984-986`, probabilité = gêne, distance seule), plus le cumul de deux risques dans le même rayon de 1,5 m (perte en conduite et taux de tacle). Le diagnostic doit séparer perte et attribution, et vérifier ce que compte le chiffre de 24,25. Critère de lecture : la part prise au contact varie-t-elle avec le Tackling du plus proche dans chaque canal (tranches extrêmes, IC). S'il se trompe : on fusionnerait deux phénomènes réels et le porteur ne perdrait plus de ballons seul ; d'où la séparation avant toute décision. Rejette l'ajout immédiat de Tackling dans la dépossession (correctif sans diagnostic).
2. **Une faute sur deux au tacle** (43 tacles tentés par match, 20 fautes). La base de faute (30 %, ticket 30, calée sur « une dizaine de fautes par match ») est multipliée par les facteurs d'angle et de vitesse du `11d`, sans recalage : 44 % des tacles debout sont des fautes, 39 % même de face ; une faute annule le gain, d'où 19 % de tacles gagnés. Deux couches posées l'une sur l'autre, la seconde a déplacé la première (même famille que R3 et R4 du `L115`). À l'écran : un défenseur sur deux qui tacle est sifflé. **Proposition Q2 : diagnostic (mesure seule)** : part de faute par vitesse de rapprochement et par angle, contribution de chaque facteur ; ni cible de volume de fautes (règle d'or) ni recalage avant le diagnostic. — *Avis de Fred (niveau 3)* : d'accord ; le total (23,7 fautes) est dans la fourchette réelle citée par le code (21 à 26) : c'est un défaut de comportement, pas de volume. Point de structure manqué par le rapport, vérifié dans le code (`duel.py:365-369`) : la faute est tirée indépendamment de la réussite puis annule le gain ; un tacle propre et réussi est sifflé aussi souvent qu'un tacle raté, ce qui explique une grande part des 19 %. Le diagnostic mesure donc aussi la faute parmi les tacles réussis et ratés. Lier la faute à l'échec ferait entrer Tackling dans la faute, ce que le ticket 30 exclut : décision antérieure, au propriétaire. Baisser la base : calibration de volume, renvoi au `L80`.
3. **Face-à-face défini trop large** (13,7 tirs par match, 61 états « face-à-face » du gardien). La définition (porteur à 25 m ou moins, aucun défenseur dans le cône de 1 m du tir, héritée du cône du 28a) range un tir sur trois en face-à-face, à 15,9 m en médiane. Conséquences : One on Ones change la chance de but de 34 % sur ces tirs et devient une note d'arrêt générale des tirs de près, alors que la carte la réserve à l'occasion franche ; le gardien avance (`FACE_ADVANCE_SHARE`) dans des situations qui n'en sont pas. **Proposition Q3 : diagnostic de la définition (mesure seule)** : qui est vraiment seul (défenseurs à portée de contre ou de retour, et pas seulement dans le cône), puis décision. — *Avis de Fred (niveau 1 pour la mesure, 3 pour la décision)* : d'accord ; One on Ones sort de son rayon. Comparer la définition actuelle (cône de 1 m) à une définition par temps d'arrivée (un défenseur peut-il intervenir avant la frappe, `decision.arrival_s` existe), sans seuil nouveau sans attribut ; donner la part de tirs selon chaque définition avant tout choix. S'il se trompe (définition trop stricte) : One on Ones devient presque inerte. Le cône `block_probability` (ex-Q7) se traite ici.
4. **Issue de l'arrêt lue sur un modèle périmé** (7,6 arrêts par match ; captés, repoussés, claqués, donc corners et seconds ballons). `save_shares` lit `ShotFlight.chance`, la chance d'avant la frappe du modèle analytique du 28a (avec `KEEPER_COVER_MAX`, `KEEPER_OPEN_GOAL_MAX`, `KEEPER_REACH_M` « ponytail »), remplacé partout ailleurs par les lois physiques (05e). Le moteur connaît pourtant ce que le gardien a eu à arrêter (écart, temps de vol, portée : xG après frappe). Deux modèles de la même difficulté : **contradiction (R1)**. K1 : voir le rejeu. **Proposition Q4 : réécrire la difficulté de l'arrêt sur ce que le gardien a eu à arrêter**, classé local (un seul consommateur, `save_shares`). — *Avis de Fred (niveau 3)* : même recommandation quel que soit le rejeu, de préférence sur la marge entre l'écart du ballon et la portée du gardien (déjà calculée par `post_shot_xg`) ; ρ = 0,491 contre 0,5 est dans le bruit (IC d'environ ± 0,06). Rejeu qui tient K1 : la règle déclarée s'applique, dette « modèle périmé encore lu », réécriture avec la porte gardien (`L106`) ; rejeu qui le manque : inscription au `L141`, non ouverte. **Le rejeu manque K1 : inscription au `L141`, non ouverte**, selon cet avis. Dans les deux cas, l'échelle `SAVE_DIFFICULTY_REF` (calée sur le 28a, moyenne 0,115 contre 0,063) est à redéfinir : constante au propriétaire ; simple substitution sans échelle rejetée (recalage déguisé). À l'écran : un tir en pleine lucarne arrêté du bout des doigts serait moins souvent capté qu'un tir lent sur le gardien. Critère d'arrêt futur : captés décroissants par tiers de marge, IC des tiers extrêmes disjoints ; garde ± 5 % sur arrêts et corners. S'il se trompe : gradient du capté plus plat (62 contre 51 % au lieu de 64 contre 43 %).
5. **Calibrations précoces sur des volumes** (au sens du `L115`) : `_ATTEMPT_BASELINE` (30 à 40 tacles), `SHOT_ERROR_SIGMA_RAD` (30 à 35 % de cadrés), `BLOCK_REACTION_S` (22,5 % de contrés), `KEEPER_REACTION_S` et `KEEPER_DIVE_MPS` (70 %, puis 60 et 85 % d'arrêts), `AIM_INSIDE_POST_M` (part d'arrêts), `TAKE_ON_BASELINE` (déjà renvoyé au `L76` et au `L80`). **Proposition Q5 : renvoyer à `L80` à `L82`**, sans action avant (règle d'or). — *Avis de Fred (niveau 3)* : d'accord, comme P7 ; `_ATTEMPT_BASELINE` et le taux de faute se calibrent après Q1 et Q2 ; `SAVE_DIFFICULTY_REF` (Q4) entre dans la liste.
6. **Hystérésis de la sortie** `ABANDON_LEAD_S` (0,3 s, `L35b` ; 0,24 demi-tour par match) : même famille que R1 du `L115` (une marge par rôle contre le clignotement), poids faible. **Proposition Q6 : inscrire en dette**, à reprendre avec la cause commune (`S1`) si elle la couvre ; pas de ticket. — *Avis de Fred (niveau 3)* : d'accord ; à la reprise, la remplacer par une grandeur déjà dérivée d'un attribut (délai de réaction du gardien) plutôt que rechiffrer la marge.
7. **Code sans effet** : `attempt_shot`, `classify_unscored` (remplacés par le tir en vol, 05a et 05e ; appelés par des tests) ; `neutral_open_chance` (scripts de mesure) ; Poids nul, cause connue (05a, 05e). **Proposition Q7 : inscrire en dette « règle sans effet »**, comme le P8 du `L139a`. — *Avis de Fred (niveau 3)* : d'accord, cohérent avec P8 ; correction : le cône `block_probability` n'est pas sans effet (il définit le face-à-face, `shooting.py:383`) : sorti de Q7, traité avec Q3.
8. **Eccentricity** (K2 tenu) : le départ anticipé reste une tendance (− 0,5 % de chance de but entre 25 et 99). **Garder.** — *Avis de Fred (niveau 3)* : d'accord ; « garder » vaut pour l'effet mesuré (départ anticipé) ; les sorties inattendues (`whim`) n'ont pas été mesurées, à la porte gardien (`L106`).

Doubles comptages (R1 à R5 de la carte) : un établi (Q1) et une contradiction (Q4). Aggression lit trois effets distincts (fréquence des tacles, faute, distance d'arrêt du presseur) ; Strength est une capacité de contact (tacle, collision, épaule, placement aérien : R5) ; Decisions règle la prudence de surface par une seule courbe pour toutes les fautes ; Agility du défenseur compte dans la chance du crochet puis dans son retour physique (point mince, même schéma qu'au `L139a` : un modèle statistique d'un effet que la physique joue ensuite ; non établi) ; Agility du gardien règle le plongeon et le temps au sol (effets distincts).

Absences (pas des rustines ; lots d'attaque et de gardien, phases 3 et 4) : Heading et Bravery ne sont lus nulle part (qualité de la tête, courage au contact, contre) ; vitesse de frappe identique pour tous ; moment de la sortie en face-à-face (One on Ones, « à créer »). Observation : Balance sans effet visible sur la perte du ballon après un contact (20 / 16 / 16 / 20 % par tranche) ; à lire par le test du `L138`.

**Synthèse :** pas de rustine lourde dans le tir et le gardien, mais un modèle périmé encore lu (Q4) ; dans les duels, un double modèle du ballon pris au contact (Q1) et deux couches de faute empilées (Q2) ; une définition trop large qui change le rôle d'un attribut (Q3). Q1 à Q4 : diagnostics de la phase 0 sur décision du propriétaire ; Q5 renvoyée à la calibration ; Q6 et Q7 en dette. Avis de Fred : niveau 3 sur l'ensemble (inscriptions, dettes, une constante, une décision antérieure du ticket 30) ; chaque question est soumise au propriétaire, GO / NO GO / autre.
- 14/12/2026, Décisions du propriétaire sur Q1 à Q8, soumises une par une avec l'avis de Fred et la position de Claude : **Q1** « GO pour Q1 » : diagnostic ouvert, `L145` ; **Q2** « GO pour Q2 » : diagnostic ouvert, `L146` ; **Q3** « GO pour Q3 » : diagnostic ouvert, `L147` (avec le cône `block_probability`) ; **Q4** « GO pour Q4 » : inscrit au `L141`, non ouvert ; **Q5** « GO pour Q5 » : inscrit au `L80` ; **Q6** « GO pour Q6 » : dette n° 15 (`docs/agents/portes.md`) ; **Q7** « GO pour Q7 » : dette n° 16, sans le cône `block_probability` ; **Q8** « GO pour Q8 » : Eccentricity gardée, sorties inattendues (`whim`) à mesurer au `L106`. Suivi documentaire seul.
