# Perception du joueur — spécification (PER-01)

Créé le 17/12/2026 (DEC-091), lot `methode/PER-01` (4 h), section « Outillage et méthode ». **Statut : spécification à compléter par le lot** (audit en lecture seule, aucun code moteur). Les correctifs déclenchés par l'audit viennent en partie 3 de la revue de la feuille de route, chacun dans sa phase.

**Pourquoi :** la perception est citée dans les tickets sans être spécifiée. Au `L53c`, « les défenseurs qui traînent derrière la ligne ne sont pas dus à cette montée mais à celle d'avant la passe » ; au `L51c`, « la ligne ne voit que par ses yeux ; partager la vue de toute la ligne la rendrait omnisciente ». Sans une définition écrite de ce que voit chaque joueur, toute correction de ligne, de bloc ou de pressing risque d'être une rustine (`CLAUDE.md`, « Aucune rustine »).

**Règle visée :** un comportement ne lit que ce que son joueur perçoit, avec le délai et la précision de ses attributs ; une grandeur d'équipe n'est lue que si elle est communiquée (et la communication est un attribut : Communication du gardien, Leadership, Teamwork), jamais par omniscience.

## 1. Ce que chaque joueur perçoit

État lu dans le code le 17/12/2026 (`claude/v2-realisme-staging`, `f3fd491`), lot `PER-01`. Détail par comportement : `.scratch/v2-realisme/mesures/per-01-audit.md`.

| Objet | Grandeurs | Ce que le code fait |
|---|---|---|
| Ballon | position, vitesse | **connu de tous, sans test de champ** : aucun module ne vérifie que le ballon est dans le cône du joueur (`defense.py:611`, « le ballon et son porteur restent connus de tous »). |
| Ballon en vol | point de réception | le **receveur** vise le point exact de la trajectoire réelle freinée (`anticipation.receiving_point`, `anticipation.py:238` ; `first_touch`, `anticipation.py:127`, depuis le `L204`) ; **la défense lit le même point** pendant une passe adverse (`defense.py:632`, `defense.py:891`) : omniscient. Le lecteur de passe vise un point de la ligne du passeur vers la **cible visée** (`anticipation.pass_readers`, `anticipation.py:50` ; `match.py:1469`, `aimed.position`). |
| Porteur adverse | position, vitesse | connu de tous, sans test de champ (comme le ballon). |
| Coéquipiers et adversaires | position, vitesse | **mémoire de perception** par joueur (`perception_memory.py`, ticket 08b) : vraie position s'il les voit (cône, scan), sinon dernière vue prolongée de l'élan vu (part selon Anticipation, 30 à 100 %, horizon 2 s, `perceived_position` `perception_memory.py:97`). Lue par le marquage (`defense.py:715-717`, `defense.py:766`), la posture de trois-quarts (`posture.py:54`), l'attaquant le plus avancé vu par l'ancre de la ligne (`bloc.py:629-632`) et la décision du porteur (`match.py:1150`). **Non lue** par : le choix du presseur, du couvreur, des attaquants dangereux, des receveurs suivis, des lignes de passe fermées, la sortie du central (positions réelles). |
| Adversaires au contact | position | « senti » à 2 m (`SENSED_RADIUS_M`, `perception_memory.py`) : porteur seulement. |
| Attributs adverses | vitesse atteignable | lue sans observation par la ligne (`bloc.py:637`) et par les temps d'arrivée comparés (`defense.arrival_time_s`) : omniscient. |
| Places | place de bloc, ligne de hors-jeu | **variables d'équipe** calculées par le bloc (`Bloc.update`, `bloc.py:594` ; `Bloc.reference`, `bloc.py:755`) et données au joueur ; la ligne est lue avec le retard de Teamwork (`_line_for`, `bloc.py:736`). |
| Situation de l'équipe | défense placée, transition, possession | **perçue avec délai** pour le rôle de chacun (`SituationTracker.perceived`, `situation.py:82`, lu par `match.py:2015`) ; mais le contre-pressing lit la situation réelle (`defense.py:551-554`). |
| Match | score, temps, consignes | connus de tous (acceptable : affichés et communiqués). |

## 2. Avec quel délai

| Délai | Formule | Fichier et ligne | Qui le lit |
|---|---|---|---|
| Réaction à un changement de situation | `reaction_delay_s` = Anticipation, 99 -> 0,4 s, 55 -> 0,7 s, 11 -> 1,0 s (courbe `_REACTION_S` = (0,7 ; 0,3 ; 0,4 ; 1,0), inversée) | `anticipation.py:36` | situation perçue (`situation.py:82-97`) ; lecture du receveur dans le repli (`defense.py:369`) ; délogement du titulaire d'un rôle (`_keep`, `L117`) ; couvreur du central (`defense.py:845`) ; compensation |
| Retard sur la montée de la ligne | `line_lag_s` = écart toléré (Teamwork) ramené à 0 – 1,5 s : 99 -> 0 s, 55 -> 0,88 s, 11 -> 1,5 s | `bloc.py:385`, `LINE_LAG_MAX_S` `bloc.py:157` | place de chacun dans le bloc (`_line_for`, `bloc.py:736`) |
| Âge de la dernière vue | temps depuis que le joueur a vu l'autre (cône ou scan) ; scans de 0,3 s, 0,1 à 0,6 par seconde (Vision), moins sous pression et en course | `perception_memory.py:71`, `scan.py:57` | tout ce qui lit la mémoire (section 1) |
| Médiane observée à la perte | 0,7 s, premier pas dans une fenêtre de 0,9 s (`L105`) | — | mesure, pas une formule |

**Comportements qui ne lisent aucun délai (réaction instantanée) :** choix du presseur et du couvreur (temps d'arrivée comparés au pas même, `defense.py:651-654`, `defense.py:694`) ; déclencheurs du pressing d'équipe, lancés pour toute l'équipe au même pas (`defense.py:534-559`) ; contre-pressing, sur la situation réelle (`defense.py:551-554`) ; liste des attaquants dangereux (`defense.py:703`) ; lecture de passe, tirée au départ de la passe (`match.py:1469`) ; chasseur d'un ballon libre (`cerveau.designate_chasers`) ; hauteur de la ligne (calcul de l'équipe ; le retard n'est appliqué qu'à sa lecture) ; ballon et porteur.

## 3. Avec quelle précision

| Erreur | Formule | Fichier et ligne | Où elle agit |
|---|---|---|---|
| Placement (Positioning) | rayon tiré uniformément entre 0 et 2 × l'erreur moyenne, direction quelconque ; erreur moyenne `_inverse(Positioning, (2,5 ; 2,0 ; 0,5 ; 4,0))`, de 0,5 m (Positioning haut) à 4 m (bas) ; nouveau tirage toutes les 5 s, glissé du précédent (`L116`) | `bloc.py:297`, `bloc.py:301`, `bloc.py:833`, `POSITIONING_REDRAW_S` `bloc.py:139` | place dans le bloc (`target`), couverture (`defense.py:698`), zones de la surface ; écart moyen à sa place 5,8 m (`L116`) |
| Jugement de la menace (Decisions, Composure sous pression) | écart-type `perception_error` en part du temps de menace, tiré une fois par épisode | `decision.py:1090`, `defense.py:355` | urgence du repli et du replacement (`retreat_urgent`) |
| Position perçue d'un joueur non vu | dernière vue prolongée de l'élan (Anticipation), sans bruit ajouté ; l'erreur vient du jeu (changement de direction) | `perception_memory.py:97` | marquage, posture, attaquant le plus avancé |
| Lecture de la ligne par le passeur (Vision) | 0,05 m (Vision 99) à 0,25 m (Vision 0) | `offside.py` (`perceived_defence_line`, `_LINE_READ_ERROR_M`) | attaque seulement : le passeur et le hors-jeu |
| Tirages de lecture | ligne de passe (`lane_read_probability`), couverture de la profondeur (`depth_read_probability`), bonne ligne du presseur et ligne de tir (`good_lane_probability`), lecture de passe (`read_pass_probability`) : chance de lire, pas d'erreur de grandeur | `bloc.py:314-326`, `defense.py:391`, `anticipation.py:42` | ligne de passe, profondeur, pressing, interception |

**Grandeurs perçues sans erreur :** ballon (position, vitesse, point de réception), porteur, hauteur de la ligne (seulement retardée), places de bloc (hors erreur de Positioning), temps d'arrivée des joueurs, vitesses atteignables, position des joueurs vus.

## 4. Avec quel champ

- **Cône** de ± 100° autour du cap du corps (`vision.FIELD_OF_VIEW_HALF_DEG`, `vision.py:18`), 200° au total.
- **Scan** : 0,3 s de vue complète (`scan.SCAN_DURATION_S`) ; fréquence par Vision (0,1 à 0,6 par seconde), réduite de moitié au plus sous pression et à pleine vitesse (`scan.py:57`) ; un défenseur qui scanne ne suit plus le ballon le temps du scan (`cerveau.think`).
- **Mise à jour** : chaque pas, pour les 22 joueurs (`match.py:2264`).
- **Angle mort dans le dos** : 28,3 % au `L51c` pour l'attaquant le plus avancé.
- **Ce que le champ ne filtre pas** : le ballon, le porteur adverse, et toutes les lectures sur positions réelles de la section 1 (choix du presseur, couvreur, attaquants dangereux, receveurs suivis, lignes de passe, sortie du central).
- **Posture de trois-quarts** (`L53b`, `posture.py`) : le défenseur de la dernière ligne tourne le corps pour garder l'attaquant surveillé dans son demi-plan avant ; elle agit sur le cône, donc sur la mémoire.

**Question ouverte (à trancher par le propriétaire) :** le défenseur de la dernière ligne connaît-il la hauteur de sa ligne (la ligne de hors-jeu qu'il tient) comme une consigne d'équipe, ou seulement par ce qu'il voit de ses partenaires ?

- **Code lu.** Une hauteur par équipe (`Bloc.update`, `bloc.py:614-642`) : ballon ; pression sur le porteur, positions réelles (`bloc.py:618`) ; plafond à 5 m au-dessus de l'attaquant le plus avancé tel que le défenseur le plus bas (l'« ancre ») le perçoit (`bloc.py:629-632`) ; gain de vitesse sur les vitesses atteignables réelles (`bloc.py:636-637`). Chacun la lit avec le retard de Teamwork (`_line_for`, `bloc.py:736-753`, 0 à 1,5 s), sans condition de vue.
- **Lecture A (consigne à la voix, état actuel).** L'ancre, qui voit l'attaquant, donne l'ordre ; chacun suit avec un retard selon sa discipline (Teamwork). À l'écran : la ligne monte d'un bloc ; l'indiscipliné reste 2 à 4 m en retrait et couvre l'attaquant. Classe : `perçu avec délai`, canal voix, Teamwork.
- **Lecture B (regard).** Chacun ne monte que d'après la position perçue de ses partenaires (cône, scans de 0,1 à 0,6 par seconde selon Vision). À l'écran : un défenseur qui fixe le ballon reste en retrait jusqu'à son prochain coup d'œil (jusqu'à 10 s à Vision faible) ; plus de défenseurs qui traînent ; une ligne qui saute davantage (D-10, dette n° 21 de `portes.md`).
- **Lecture C (mixte).** L'ordre de monter à la voix, l'alignement fin au regard : deux sources sur la hauteur du défenseur, donc une seconde couche (`docs/REGISTRE_COUCHES_V2.md`).
- **Avis de Fred (niveau 3, confiance moyenne) : A.** Sur un terrain, la ligne monte sur ordre et les voisins d'une ligne à plat sont dans la vision latérale ; B donnerait une ligne périmée et des sauts par joueur ; « suivre la ligne qui bouge » appartient à Teamwork (`docs/CARTE_ATTRIBUTS_V2.md`) : y ajouter Vision ferait traîner deux fois le même joueur. Restes omniscients de A, à inscrire en dette sans correctif : pression sur le porteur en positions réelles, gain de vitesse sur vitesses réelles, émetteur (l'ancre) sans attribut (D-24). **Si Fred se trompe :** les lignes paraîtront trop disciplinées côté opposé (moins de hors-jeu ratés que dans la réalité), visible au visionnage ; le passage à C resterait possible, A étant l'état actuel. Critère d'arrêt de A : le visionnage montre des défenseurs alignés au mètre près alors que leur voisin est hors de leur champ depuis plus de 2 s.
- **Position du lot : A**, avec Fred.
- **Décision du propriétaire (17/12/2026, DEC-114) : A**, « À la voix, comme Fred ». La hauteur de ligne se classe `perçu avec délai` (canal voix, Teamwork) ; aucun changement du moteur.

## 5. Audit (sonde en lecture seule)

Pour chaque comportement de défense collective — bloc, hauteur de ligne, pressing (presseur, suiveurs, contre-pressing), couverture de la profondeur, marquage, retour à sa place, repli — lister les variables lues et classer chacune :

- `perçu direct` : le joueur la voit à l'instant, dans son champ ;
- `perçu avec délai` : vue après son temps de réaction ou à son dernier regard ;
- `variable d'équipe non perçue` : calculée pour l'équipe et donnée au joueur sans canal de communication ;
- `omniscient` : grandeur que le joueur ne peut pas voir (point de réception futur exact, position d'un joueur dans son dos non scanné, intention adverse).

Exemples à trancher en premier : `L51b` (la dernière ligne pendant une passe : lit-elle le point de réception ou le ballon ?) ; `L53b` (le trois-quarts lit-il la position de l'attaquant ou sa trajectoire ?) ; `L135` (le joueur qui tient sa place lit-il la vitesse de sa place ?).

Sortie : `.scratch/v2-realisme/mesures/per-01-audit.md`, un tableau par comportement à quatre colonnes (variable lue, fichier et ligne, classe, exemple concret). La sonde est un script de `scripts/` en lecture seule (inspection du code ou trace d'un match court), jamais un changement de `v2engine/`.

## 6. Dettes portées par PER-01

| Dette | Ce que l'audit en dit |
|---|---|
| D-13 (la ligne monte pendant le vol d'une passe) | La hauteur garde pendant le vol la pression lue sur le passeur (`bloc.py:617-623`) et le plafond de l'attaquant perçu par l'ancre : la montée vient de la hauteur d'équipe, indépendante du canal (A ou B). Elle reste ouverte. |
| D-16 (axe tenu à 1 m) | Position forcée (`bloc.py:799-802`), pas une lecture : hors du champ de la perception. Elle reste ouverte ; son correctif (biais continu, DEC-105) n'a pas besoin de PER-01. |
| D-17 (21 seuils binaires défensifs) | Plusieurs seuils s'appliquent à des positions réelles (`FOLLOW_M` sur les receveurs suivis, `defense.py:747`, et au contre-pressing, `defense.py:531` ; `DANGER_M`, `defense.py:703`) : seuil tout ou rien **et** lecture non perçue. À reprendre ensemble. |
| D-19a et D-19b (durées et effectif fixes ; scindées le 18/12/2026, DEC-149) | `TRIGGER_S` et `REST_DEFENDERS` s'appliquent à des déclencheurs d'équipe sans délai (D-22) ; `HESITATION_S` et `OFFSIDE_OUT_S` ne lisent rien de perçu. À reprendre avec D-22 (D-19a par `L176`, D-19b par `PER-01`). |

Dettes nouvelles (juste-à-temps, DEC-108 ; `docs/DETTES.md`) : D-20 (rôles sur le point de réception exact), D-21 (lecture de passe sur la cible visée), D-22 (pressing d'équipe et contre-pressing instantanés pour tous), D-23 (joueurs dans le dos lus sans test de champ, ballon et porteur compris), D-24 (restes omniscients de la hauteur de ligne et émetteur sans attribut).

## 7. Ce que PER-01 ne fait pas

- Aucun correctif : chaque `omniscient` ou `variable d'équipe non perçue` devient au plus une proposition de ticket, rangée dans sa phase (partie 3).
- Aucune nouvelle couche (registre `docs/REGISTRE_COUCHES_V2.md` inchangé par ce lot).
