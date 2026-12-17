# PER-01 — Audit de la perception en défense collective

Lot `methode/PER-01`, 17/12/2026. Lecture du code seule (aucune sonde exécutée, aucun fichier de `v2engine/` modifié). Code lu sur `claude/v2-realisme-staging` (`f3fd491`). Spécification : `docs/PERCEPTION.md`.

**Classes** (`docs/PERCEPTION.md`, section 5) :
- `perçu direct` : le joueur la voit à l'instant ;
- `perçu avec délai` : vue après son temps de réaction, ou à son dernier regard (mémoire de perception) ;
- `variable d'équipe non perçue` : calculée pour l'équipe, donnée au joueur sans canal de communication ;
- `omniscient` : grandeur que le joueur ne peut pas voir (point de réception futur exact, intention adverse, joueur dans son dos non scanné, attribut adverse).

**Mention « sans test de champ »** : le ballon et le porteur adverse sont lus à leur vraie place par tous les joueurs, sans vérifier qu'ils sont dans le champ de vision. Le code le dit (`defense.py:611`, « le ballon et son porteur restent connus de tous »). Classés `perçu direct` avec cette mention : un défenseur qui tourne le dos au ballon le « voit » quand même.

## 1. Bloc (place de chacun dans le bloc)

| Variable lue | Fichier et ligne | Classe | Exemple concret |
|---|---|---|---|
| Position du ballon (centre du bloc) | `bloc.py:773-774` | perçu direct, sans test de champ | le bloc glisse avec le ballon même pour l'ailier qui lui tourne le dos |
| Hauteur de sa dernière ligne | `bloc.py:775`, lue par `_line_for` `bloc.py:736-753` | perçu avec délai, canal voix (consigne du défenseur le plus bas), retard de Teamwork (`line_lag_s` `bloc.py:385`) ; DEC-114 | il suit l'ordre de monter de son défenseur le plus bas, avec 0 à 1,5 s de retard |
| Forme de départ, places de départ (`home_target`) | `bloc.py:764-768` | connu (consigne de l'entraîneur) | la place d'un latéral dans le 4-4-2 |
| Erreur de Positioning | `bloc.py:833-845` | précision (voir `docs/PERCEPTION.md`, section 3) | il se place à 0,5 à 4 m de sa place idéale |
| Ligne de passe la plus proche (receveurs, porteur) | `bloc.py:663-685`, `lane_point` `bloc.py:329` | omniscient partiel : receveurs à leur vraie place, sans test de champ ; tirage par Anticipation (`lane_read_probability`) | il ferme la ligne vers un receveur placé dans son dos qu'il n'a pas regardé |
| Coulissement côté opposé : axe tenu à 1 m | `bloc.py:799-802` (`_SLIDE_AXIS_M`) | position forcée (pas une lecture) ; dette D-16 | le latéral opposé ne rentre jamais à moins de 1 m de l'axe |

## 2. Hauteur de la ligne (calculée une fois par équipe)

| Variable lue | Fichier et ligne | Classe | Exemple concret |
|---|---|---|---|
| Hauteur de base selon le ballon | `bloc.py:614` | perçu direct, sans test de champ | la ligne monte quand le ballon remonte |
| Pression sur le porteur : distance du coéquipier le plus proche | `bloc.py:617-621` | variable d'équipe non perçue (minimum sur toute l'équipe, positions réelles) | le central monte parce qu'un milieu, qu'il ne voit pas, est au contact du porteur |
| Passe adverse en vol | `bloc.py:616` | perçu direct (la passe part d'un adversaire) ; le receveur visé ne sert qu'à reconnaître l'équipe | pendant le vol, la ligne garde la lecture faite sur le passeur (`L51b`) |
| Attaquant le plus avancé et sa place | `bloc.py:629-632` | perçu avec délai par **un** joueur (le défenseur le plus bas, mémoire de perception), appliqué à toute la ligne : variable d'équipe non perçue pour les autres | le latéral gauche recule parce que le central droit a vu l'avant-centre partir |
| Vitesse atteignable du plus lent de la dernière ligne | `bloc.py:636` | variable d'équipe non perçue | la ligne recule d'un coup parce qu'un défenseur fatigué en fait partie |
| Vitesse atteignable de l'attaquant le plus avancé | `bloc.py:637` | omniscient (attribut Pace et énergie de l'adversaire, lus sans observation) | la ligne connaît la pointe de vitesse de l'attaquant avant qu'il ne sprinte |
| Piège du hors-jeu : 5 m au-dessus de l'attaquant | `bloc.py:641` (`TRAP_DEPTH_M`, `offside.py:60`) | paramètre de loi (continu, DEC-106) | — |
| Couvreur de la profondeur : le plus éloigné du ballon en largeur | `bloc.py:650-658` | variable d'équipe non perçue (désignation sur positions réelles) ; tirage individuel (`depth_read_probability`, contexte « couverture de la profondeur ») | le latéral opposé est désigné couvreur sans qu'on le lui dise |

## 3. Pressing (presseur, suiveurs, contre-pressing)

| Variable lue | Fichier et ligne | Classe | Exemple concret |
|---|---|---|---|
| Choix du presseur : temps d'arrivée de chaque défenseur au porteur | `defense.py:651-654`, `_press_pool` `defense.py:585-593` | variable d'équipe non perçue (comparaison des temps d'arrivée de tous, positions réelles) | le plus rapide à arriver part, les autres le savent sans se parler |
| Porteur adverse (position, vitesse) | `defense.py:615`, `press_point` `defense.py:403-421` | perçu direct, sans test de champ | — |
| Ligne de passe fermée par le presseur : receveurs à 40 m du porteur (`OPTION_RANGE_M`), triés par distance au but | `defense.py:561-575` | omniscient partiel : receveurs à leur vraie place, sans test de champ ; tirage par Anticipation (`good_lane_probability`) | le presseur coupe la ligne vers un receveur dans son dos |
| Déclencheurs du pressing d'équipe (passe en retrait, réception en reculant, contrôle raté) | `defense.py:534-559` | perçu direct ; **déclenché pour toute l'équipe au même instant** : variable d'équipe sans délai | sur une passe en retrait, les 10 joueurs de champ savent au même pas qu'on presse |
| Suivre le pressing | `start_team_press` `defense.py:517-523` | tirage individuel (Teamwork, `follow_probability`) | — |
| Durée du pressing d'équipe | `defense.py:199` (`TRIGGER_S` 5 s) | constante de réglage ; dette D-19 | le pressing s'arrête au bout de 5 s quoi qu'il arrive |
| Receveurs proches suivis | `defense.py:745-750` (`FOLLOW_M` 15 m) | variable d'équipe non perçue (positions réelles, tri par liberté) ; seuil tout ou rien, dette D-17 | — |
| Place du suiveur sur son receveur | `defense.py:766-767` (`_seen_at`) | perçu avec délai (mémoire de perception) | il marque le receveur là où il l'a vu en dernier |
| Contre-pressing : situation de l'équipe (perte) | `defense.py:551-554` (`situations.current`) | variable d'équipe sans délai (la situation réelle, pas la situation perçue `situation.py:82`) | à la perte, le contre-pressing part au même pas pour tous, alors que chacun ne « voit » la perte qu'après son délai |
| Contre-pressing : joueurs loin du ballon et derniers défenseurs exclus | `defense.py:525-532` (`FOLLOW_M`, `REST_DEFENDERS` 2) | seuil tout ou rien (D-17) et effectif fixe (D-19), positions réelles | — |

## 4. Couverture (de la profondeur, du presseur, du central qui sort)

| Variable lue | Fichier et ligne | Classe | Exemple concret |
|---|---|---|---|
| Point de couverture derrière le porteur | `defense.py:683` | perçu direct (porteur), sans test de champ ; erreur de Positioning (`defense.py:698`) | — |
| Choix du couvreur : temps d'arrivée | `defense.py:694-695` | variable d'équipe non perçue | — |
| Le central sort-il sans couverture : attaquant le plus proche de sa place | `defense.py:835-838` | omniscient partiel : attaquant à sa vraie place, même dans le dos du central | le central reste dans sa ligne parce qu'un attaquant qu'il n'a pas vu menace sa place |
| Arrivée du couvreur avant l'attaquant | `defense.py:839-847` | perçu avec délai pour le couvreur (`reaction_delay_s`, L117) ; temps d'arrivée de l'attaquant exact (omniscient) | — |
| Accepter de couvrir | `_covers` `defense.py:850-861` | tirage individuel (Teamwork) | — |

## 5. Marquage

| Variable lue | Fichier et ligne | Classe | Exemple concret |
|---|---|---|---|
| Attaquants dangereux (à 25 m du but, `DANGER_M`) | `defense.py:703-705` | variable d'équipe non perçue (le code le dit : « le plan de l'équipe [...] reste sur les vraies positions », `defense.py:611-612`) | l'équipe sait qu'un attaquant est entré dans la zone de danger même si personne ne l'a vu |
| Choix du marqueur : le plus proche de l'attaquant tel que chacun le perçoit | `defense.py:715`, `_closest_to` `defense.py:872-878` | perçu avec délai (mémoire de chacun) | — |
| Place du marqueur : attaquant perçu, côté but | `defense.py:716-717`, `_seen_at` `defense.py:863-869` | perçu avec délai (dernière vue extrapolée par Anticipation) | il marque l'attaquant à l'endroit où il l'a vu, prolongé de son élan |
| Pendant une passe adverse en vol : rôles recalculés sur le receveur à son point de réception | `defense.py:620-628` (`receiving_point`, `anticipation.py:158`) | **omniscient** : point de réception futur exact (trajectoire réelle freinée, `meeting_point` `anticipation.py:83`) | dès le départ de la passe, la défense s'organise autour de l'endroit exact où le receveur contrôlera |

## 6. Retour à sa place (rôle « replacement », « tenir sa place »)

| Variable lue | Fichier et ligne | Classe | Exemple concret |
|---|---|---|---|
| Situation de l'équipe (défense placée, transition, possession) | `match.py:2015` (`situations.perceived`, `situation.py:82-90`) | perçu avec délai (`reaction_delay_s`, Anticipation, 0,4 à 1,0 s) | après la perte, il continue 0,7 s comme si son équipe avait le ballon |
| Sa place (`bloc.replacement`) | `cerveau.py:521`, `cerveau.py:567` ; `bloc.py:859-869` | variable d'équipe non perçue (place calculée pour lui ; ligne lue avec délai) | — |
| Allure : distance à sa place | `return_share` `bloc.py:357-366` | perçu direct (sa propre position et celle de sa place) ; la **vitesse** de sa place n'est pas lue (option (a) du `L132` retirée) | — |
| Étiquette « tenir sa place » | `holds_place` `bloc.py:379-382` | étiquette seule (Teamwork), sans effet sur le jeu | — |
| Urgence : course contre la menace | `retreat_urgent` `defense.py:340-377` | voir section 7 | — |

## 7. Repli (transition défensive)

| Variable lue | Fichier et ligne | Classe | Exemple concret |
|---|---|---|---|
| Situation « transition défensive » | `cerveau.py:550-551` (situation perçue) | perçu avec délai (Anticipation) | — |
| Devant ou derrière le ballon | `cerveau.py:551` | perçu direct, sans test de champ | — |
| Menace : porteur (position, vitesse) | `defense.py:362-364` | perçu direct, sans test de champ | il sait à quelle vitesse le porteur remonte, dans son dos |
| Menace : receveur d'une passe, après son délai de réaction | `defense.py:368-370` | perçu avec délai (Anticipation) ; mais l'identité du receveur est l'**intention du passeur** (`ball.receiver`) : omniscient partiel | — |
| Erreur de jugement de la menace | `defense.py:355`, `perception_error` `decision.py:1090` | précision (Decisions) | — |
| Sa propre vitesse de retour (Pace, Work Rate) | `defense.py:373-375` | connu de lui-même | — |

## 8. Exemples tranchés

- **`L51b`** (la dernière ligne pendant une passe adverse : point de réception ou ballon ?). **Ni l'un ni l'autre pour la hauteur de ligne** : elle garde la pression lue sur le passeur au dernier pas où il avait le ballon (`bloc.py:617-623`) et l'attaquant le plus avancé tel que l'ancre le perçoit (`bloc.py:629-632`) ; le couvreur de la profondeur reste (`bloc.py:650-651`). C'est une lecture `perçu avec délai`, conforme. **Mais les rôles** (presseur, couvreur, marqueurs, compensation) se recalculent à chaque pas sur le receveur placé à son **point de réception exact** (`defense.py:625` et `defense.py:891`) : `omniscient`.
- **`L53b`** (le défenseur de trois-quarts : position de l'attaquant ou trajectoire ?). **Position perçue** : `posture.watched_attacker` (`posture.py:54-66`) lit la mémoire de perception (dernière vue, prolongée de l'élan vu selon Anticipation, horizon 2 s). Pas la trajectoire réelle : `perçu avec délai`, conforme. Seul le choix de l'attaquant surveillé passe par la liste réelle des adversaires (chacun pris à sa place perçue).
- **`L135`** (le joueur qui tient sa place lit-il la vitesse de sa place ?). **Non** : `return_share` (`bloc.py:357-366`) ne lit que la distance à sa place ; la vitesse de la place a été essayée au `L132` (option (a)) puis retirée. La place elle-même est une `variable d'équipe non perçue` (calculée par le bloc), dont la cause des changements de sens (environ 12 par minute, `L135`) reste la hauteur de ligne et le ballon.

## 9. Synthèse

| Classe | Occurrences relevées | Comportements |
|---|---|---|
| `perçu direct` (dont « sans test de champ ») | ballon, porteur, passe adverse en vol, sa propre place | tous |
| `perçu avec délai` | situation (Anticipation), hauteur de ligne (canal voix, Teamwork, DEC-114), attaquant marqué ou surveillé (mémoire), receveur d'une passe dans le repli | bloc, marquage, posture, retour, repli |
| `variable d'équipe non perçue` | pression sur le porteur, plus lent de la ligne, couvreur désigné, presseur et couvreur choisis sur les temps d'arrivée, attaquants dangereux, déclencheurs du pressing d'équipe, contre-pressing sur la situation réelle | bloc, ligne, pressing, couverture, marquage |
| `omniscient` | point de réception exact pendant une passe adverse (rôles), lecture de passe sur la cible visée au départ (`anticipation.pass_readers`, `match.py:1469` : `aimed.position`), vitesse atteignable de l'attaquant, receveurs et attaquants dans le dos (lignes de passe, sortie du central), identité du receveur dans le repli | ligne, pressing, couverture, marquage, repli |

**Propositions de tickets** (aucune créée : juste-à-temps, DEC-108 ; chacune devient une dette nommée, `docs/DETTES.md`, D-20 à D-23) :
1. Rôles défensifs pendant une passe adverse recalculés sur le point de réception exact (D-20, phase 2, à reprendre avec `L164`, temps d'arrivée commun).
2. Lecture de passe au départ sur la cible visée (intention) au lieu de la direction du ballon (D-21, phase 2, avec `L164`).
3. Déclencheurs du pressing d'équipe et contre-pressing instantanés pour toute l'équipe (D-22, phase 1, à reprendre avec `L169` et `L08b-d`).
4. Joueurs dans le dos lus sans test de champ (lignes de passe, sortie du central, ballon et porteur) (D-23, phase 2, à reprendre avec `L54`).

Les dettes D-13, D-16, D-17 et D-19, portées par PER-01, sont relues dans `docs/PERCEPTION.md`, section 6.
