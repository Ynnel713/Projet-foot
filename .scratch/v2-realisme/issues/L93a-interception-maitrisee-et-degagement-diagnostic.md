# L93a: Interception maîtrisée et dégagement absent (diagnostic, base mesurée d'abord)

**Status:** livré (22/12/2026), validé expert + QC ; clos en mesure seule (aucun fichier de `v2engine/` ni de `tests/`) ; H1 positive (correctif `L93b` créé, DEC-108), H2 négative et situation rare (dette D-61) ; phase 2 (défense), rang du `L93`.

**Origine :** découpage du `L93` au lancement, DEC-223 (décision du propriétaire du 22/12/2026 : « Oui, lance L93a avec la partie 3 en dette ») : `L93a` (ce ticket, diagnostic, mesure seule) ; parties 1 et 2 du `L93` (interception déviée, dégagement du pied) : correctif créé à la reprise seulement si une issue est positive (DEC-108, au plus deux tickets conditionnels) ; partie 3 (Passing 99 / 11 sur la passe en profondeur) : dette D-60, phase 4. Le défaut « le ballon sort trop peu » vient de plusieurs couches (interceptions, passes ratées, contres, dégagements) : systémique, diagnostic sans code moteur d'abord (méthode du `L115`).

**Blocked by :** aucun (`L22` livré le 08/12/2026). **Bloque :** la porte 2 (`L54`).

**Ce que le ticket doit établir (effets à l'écran, DEC-187) :**
- H1 : un défenseur qui coupe une passe appuyée en extension, lancé ou de côté, la garde-t-il au pied aussi proprement qu'une passe lente prise de face ? Indicateur décisif I1.
- H2 : un défenseur pressé près de son but, sans passe sûre, perd-il le ballon au lieu de dégager ? Indicateurs décisifs I2a et I2b.

**Constats du code (22/12/2026, moteur `fb274824`, inchangé depuis ; établis par lecture, pas par la mesure) :**
- Toute prise au sol sans geste de la tête passe par `possession.attempt_control` (`v2engine/match.py:1688`), interception comprise. La difficulté (`possession.control_difficulty`, `v2engine/possession.py:337-339`) ne lit que l'écart de vitesse du ballon à 6 m/s, la pression et Composure, puis First Touch et `off_balance` : ni l'écart au contact (bout de la portée), ni la vitesse du joueur, ni l'angle, ni la lecture de la passe n'y entrent. La mesure n'a pas à découvrir cette absence : elle en mesure l'ampleur et les conséquences.
- La déviation existe déjà : un contrôle raté appelle `missed_control_velocity` (`possession.py:376`) : ballon libre, dévié de 20° à 60°, à 50 % de sa vitesse. Un futur correctif passerait par ce chemin (probabilité de contrôle), jamais par une seconde loi de déviation (`possession.deflect`), qui ferait une couche de plus.
- Le dégagement au pied existe (`decision.foot_clearance_options`, `v2engine/decision.py:1214`, lot `v2-collectif/L43b`) : joueur de champ pressé dans ses 35 m. Son point (`decision.clearance_point`, `:1206-1211`), partagé avec la tête (`:1224`, `:1268`), vise 30 m droit devant, même largeur : **le dégagement en touche est impossible par construction**. Ce n'est pas mesuré ici ; la direction relève du `L57` (« dégager vers l'extérieur et loin », ticket `15d` fusionné), à corriger une seule fois pour la tête et le pied.

## Contrat (écrit avant la série)

Contrat : DEC-224 (avis de Fred, niveau 1, 22/12/2026), écrit avant la série. Seuils d'instrument, aucun n'est une constante produit ; **aucun repère réel** pour la part d'interceptions maîtrisées (recherche du 22/12/2026 : aucune répartition publiée des issues d'interception ; calculable sur les données ouvertes StatsBomb, facultatif, jamais un seuil) ; 30 % et 10 points repris des DEC-218 et DEC-222 par cohérence ; 75 et 60 % sans repère. Seuils repris du moteur : joueur lancé à `movement.FACING_RUN_SPEED_MPS` (5,5 m/s) ; angle par `match._ball_facing_deg` ; 35 m (`bloc.BUILD_UP_ZONE_M`) et rayon de pression (`possession.PRESSURE_RADIUS_M`, 5 m) comme `foot_clearance_options`. Sonde : `.scratch/v2-realisme/mesures/l93a_sonde.py`.

- **Classification :** diagnostic, mesure seule (aucun fichier de `v2engine/` ni de `tests/`). Correctifs éventuels créés à la reprise, avec leur propre contrat et un nouvel avis de Fred (niveau 3 probable : constante nouvelle, choix de l'attribut, risque de double comptage avec Anticipation, déjà lue par la lecture de passe et la portée du lecteur). **Critère d'arrêt :** une seule série de sonde, graines 0 à 99, PC, 18 processus ; graines 100 à 199 seulement si une issue est ambiguë ou la puissance insuffisante ; aucune seconde version de la sonde après lecture ; toute correction d'instrument écrite ici avant une nouvelle série (DEC-185, point 4).
- **Volumes :** touches, corners, sorties de but et nombre de dégagements ne sont jamais un indicateur ni une cible (règle d'or) ; rapportés comme contexte. Témoins : buts et tirs par match.

### H1 — interception au sol

- **Situation S1 :** premier contact au sol (ballon au sol au début du pas, hors geste de la tête) d'un joueur de champ adverse avec une passe en vol de l'autre équipe (dernier événement du ballon : passe ou remise de l'équipe adverse), en jeu courant (passeur sans coup de pied arrêté ni remise en jeu en cours). Le gardien est rapporté à part, hors I1.
- **Strates, lues au contact :** vitesse du ballon (< 8, 8 à 14, ≥ 14 m/s) ; au bout de sa portée : écart au plus près / portée utilisée pour ce joueur (`match._reach_radius` : `READER_REACH_M` pour un lecteur, `CONTROL_RADIUS_M` sinon) ≥ 0,7 ; lancé : vitesse du joueur ≥ 5,5 m/s ; angle entre son cap et la provenance du ballon : de face (≤ 45°), latéral (45 à 90°), dans le dos (> 90°) ; lecteur de la passe (`ball.readers`) ou non.
- **Groupes :** **Sd, interception difficile (décisive)** : ballon ≥ 14 m/s ET (au bout OU lancé OU latéral ou dans le dos) ; **Sf, interception facile (témoin)** : ballon < 8 m/s, de face, écart / portée < 0,5, joueur non lancé.
- **I1 (décisif) :** part des interceptions Sd contrôlées proprement (le joueur devient porteur).
- **Rapportés :** part contrôlée par case de la grille ; Sd − Sf ; effort contre facile dans la même tranche de vitesse (8 à 14 m/s), attendu proche de 0 par le code (vérification, pas critère) ; réceptions visées à vitesse égale ; après un raté, premier événement en 5 s au plus : coéquipier de l'intercepteur (ou lui-même), adversaire, encore libre, touche, corner, sortie de but ; interceptions par match ; part des interceptions dans les pertes ; gardien à part.
- **Issues H1 :**
  - **Positive :** I1 ≥ 75 % avec borne basse > 70 % → ticket correctif créé à la reprise (loi du contrôle à l'interception : terme d'effort dans la difficulté, déviation par le chemin du raté existant), nouvel avis de Fred, constantes et attribut au propriétaire.
  - **Négative :** borne haute < 60 % → pas de correctif ; dette nommée « effort absent de la loi du contrôle » (constat de code, effet mesuré faible), porteur `L124` (match complet).
  - **Ambiguë :** l'intervalle chevauche 60 ou 75 % → graines 100 à 199, puis le propriétaire tranche.

### H2 — défenseur pressé dans ses 35 m

- **Situation S2 :** décision au pied d'un porteur de champ (ni jeu à une touche, ni tête, ni coup de pied arrêté, ni remise en jeu), à 35 m ou moins de sa ligne de but, pressé (un adversaire à 5 m ou moins, pression > 0) : exactement la condition de `foot_clearance_options`, donc toujours en droit de dégager.
- **Unité : l'épisode**, première décision S2 d'une possession du porteur (du moment où il devient porteur jusqu'à ce qu'il cesse de l'être) ; strate lue à cette décision. Comptage par décision rapporté en sensibilité.
- **Strates :** **S2s, sans solution sûre (décisive)** : aucune passe au sol vers un coéquipier avec `possession.pass_success_probability` ≥ 0,7, calculée sans tirage sur les vraies positions (proxy de l'insécurité, déclaré comme tel ; sensibilités à 0,6 et 0,8) ; **S2t (témoin)** : au moins une passe sûre.
- **I2a :** part des épisodes S2s qui finissent en dégagement (le porteur choisit un dégagement pendant l'épisode ; au pied, la tête n'ouvrant pas d'épisode).
- **I2b (décisif, effet à l'écran) :** part des épisodes S2s sans dégagement qui finissent en perte dans son tiers : un adversaire devient porteur dans les 5 s qui suivent la décision d'ouverture, à 35 m ou moins de la ligne de but de l'équipe qui défend.
- **Rapportés :** choix fait (passe, conduite, dribble, dégagement, tir) ; tir adverse en 10 s et buts (volumes) ; point d'arrivée des dégagements (dans le terrain, touche, ligne de but) ; position latérale des épisodes (part à moins de 10 m d'une ligne de touche) ; comptage par décision ; sensibilités 0,6 et 0,8.
- **Cause, sans tirage, à la décision d'ouverture S2s :** valeur réelle de l'option de dégagement (`foot_clearance_options` : `option_value`, `danger`, purs) comparée à la valeur réelle de l'action choisie (`Action.value`) : **Cv** le dégagement vaut moins (cause dans la monnaie commune : `CLEARANCE_KEEP_SHARE`, `danger(point)`, `loss_cost`) ; **Cp** il vaut autant ou plus mais n'est pas choisi (bruit de perception) ; **Ce** option absente (attendu 0 par construction : contrôle de l'instrument). Épisode clos en dégagement : hors du classement.
- **Issues H2 :**
  - **Positive :** I2a avec borne haute < 15 % ET I2b ≥ 30 % avec borne basse > 25 % ET (S2s − S2t) sur la perte ≥ 10 points, intervalle excluant 0, ET Cv ≥ 50 % des épisodes S2s sans dégagement → correctif créé à la reprise sur la valeur ou la condition du dégagement, nouvel avis de Fred ; la direction vers la touche reste au `L57` (point partagé, une seule couche).
  - **Défaut, cause ailleurs :** conditions sur I2a et I2b remplies, Cp dominante → dette nommée (bruit de perception sur les options du porteur), porteur à nommer à la porte 2 ; pas de correctif dans ce lot.
  - **Négative :** I2a avec borne basse ≥ 15 %, ou I2b avec borne haute < 30 % → pas de correctif ; dette pour la lecture résiduelle si utile.
  - **Ambiguë :** sinon (intervalle qui chevauche un seuil) → graines 100 à 199, puis le propriétaire tranche.

### H3 — origine des sorties (lecture seule, sans issue)

Pour chaque touche, corner et sortie de but : dernier geste du ballon avant la sortie (journal du moteur) : passe (non touchée), contrôle raté (interception ou réception visée, séparés), dégagement (tête ou pied), tacle, contre, tir, conduite, gardien, autre. Alimente la question des touches, portée par `L124` et `L80` ; aucune décision n'en découle.

### Puissance, intervalles, validation

- **Puissance :** au moins 300 cas en Sd, Sf, S2s et S2t ; demi-largeur de l'IC à 95 % au plus 5 points pour I1 et I2b, 7,5 points pour I2a ; sinon graines 100 à 199 ; si elle reste insuffisante ou moins d'un cas par match : la rareté est le résultat (fréquence rapportée, dette « situation rare », propriétaire). **IC :** bootstrap par match, 2 000 rééchantillonnages, graine 20261222.
- **Validation de la sonde (DEC-185), avant la série :** empreintes identiques à `L188-l99-sonde-100.json` sur l'essai de 2 matchs ; contrôle de l'instrument : par strate, part contrôlée observée égale à la moyenne de `control_probability` calculée au contact, à l'IC près ; Ce = 0 ; aucun appel aux flux `PASSE` ni `PERCEPTION`, aucune fonction de choix rejouée ; autotest en scène pour chaque strate ; 10 cas vérifiés à la main par catégorie ; atteignabilité sur les graines 100 à 109 sans fixer de seuil (Sd non vide en particulier). Point 5 : l'option de dégagement recalculée existe dans le moteur, la sonde ne simule aucun comportement absent.

## Validation de la sonde (DEC-185), avant la série

- **Neutralité :** essai de 2 matchs (graines 0 et 1) : empreintes identiques à `L188-l99-sonde-100.json`, 2 sur 2.
- **Contrôle de l'instrument :** sur l'essai, part contrôlée observée des interceptions retenues 0,968 contre chance prévue moyenne 0,961 (`control_probability` au contact) ; par case de la grille, écarts dans le bruit d'effectifs de 1 à 74 cas ; Ce = 0 (option de dégagement toujours présente en S2, par construction).
- **Autotest :** règles des groupes Sd, Sf, autre (au bout, lancé, latéral, dos, cas limites 0,5 et 0,7), tranches de vitesse et d'angle, cause Cv, Cp, Ce, règles d'issue H1 et H2, catégories H3 ; scène H2 (défenseur dans ses 35 m, pressé, meilleure passe 0,359, dégagement présent ; absent hors des 35 m) ; scène H1 (chance de contrôle 0,970 à 6 m/s, 0,942 à 20 m/s, First Touch par défaut). OK.
- **Atteignabilité** (graines 100 à 109, hors série, aucun seuil tiré) : interceptions retenues Sd 54, Sf 85, autre 1 135 ; épisodes S2s 5, S2t 1 149 ; causes des S2s sans dégagement : Cv 4 ; toutes les catégories atteintes ; S2s rare (0,5 par match).
- **Cas vérifiés à la main :** exemples imprimés (`.scratch/v2-realisme/mesures/L93a-validation-exemples-100-109.log`), recalculés hors de la sonde, sans le moteur, par `.scratch/v2-realisme/mesures/l93a_verif_main.py` (vitesse, angle, course, écart / portée et groupe pour H1 ; distance à sa ligne, pression à 5 m, distance à la touche et strate pour H2) : 82 sur 82 identiques (10 par catégorie quand elle en compte autant : Sd contrôlé 10, Sd raté 1, Sf contrôlé 10, Sf raté 3, autre 20 ; S2s 5, S2t 33).
- **Essai vu avant la série (DEC-185, point 3) :** l'essai de neutralité (graines 0 et 1, dans la série) a imprimé l'analyse complète (Sd 8,5 cas par match, tous contrôlés ; S2s 1 épisode en 2 matchs) ; le contrat était écrit avant ; aucun seuil ni aucune définition n'en vient. Corrections d'instrument faites avant la série, sans effet sur la mesure : lecture du fichier d'empreintes (format `{"matchs": [...]}`) et constructeur des joueurs de l'autotest.
- **Précision d'instrument (écrite avant la série) :** dans H2, l'adversaire qui devient porteur dans les 5 s compte comme perte quel que soit le chemin (interception, tacle, remise en jeu après une sortie) ; le gardien compte comme coéquipier pour la passe sûre (une passe en retrait au gardien est une solution).
- **Empreinte de la sonde :** sha256 `f8934cad57ec…` (vérification à la main : `25eb4bc24467…`), code figé pour la série.

## Résultat de la base (22/12/2026)

Données `.scratch/v2-realisme/mesures/L93a-base-100.json`, journal `L93a-base-100.log` (100 matchs, graines 0 à 99, PC, 18 processus, 18,0 cœurs effectifs au contrôle, 15,0 min ; sonde `f8934cad57ec…`). **Validité :** empreintes identiques à `L188-l99-sonde-100.json` 100 sur 100 ; contrôle de l'instrument : part contrôlée observée égale à la chance prévue dans chacune des 36 cases de la grille (aucune hors de l'IC à 95 %) ; Ce = 0.

### H1 — interceptions au sol

| Indicateur | Sd (difficile, décisive) | Sf (facile, témoin) | Autres |
|---|---|---|---|
| Interceptions (par match) | 661 (6,61) | 968 (9,68) | 11 193 (111,93) |
| **Contrôlées proprement** | **95,0 % [93,1 ; 96,7]** | 96,1 % [94,9 ; 97,2] | 95,9 % [95,6 ; 96,3] |
| Chance prévue moyenne (`control_probability`) | 93,8 % | 96,1 % | 96,0 % |

Sd − Sf : − 1,1 point [− 3,4 ; + 1,0]. Interceptions retenues : 12 822 (128,2 par match), contrôlées 95,9 % ; elles font 78,0 % des pertes du journal (142,8 « passe interceptée » sur 183,1 pertes par match). Vérification à 8 à 14 m/s : avec effort (au bout, lancé, latéral ou dos) 96,1 % (4 278), sans effort 96,7 % (3 171), comme attendu par le code. Lecteurs de la passe 96,3 % (6 403), non lecteurs 95,5 %. À vitesse égale, réceptions visées et interceptions se contrôlent pareil (< 8 m/s : 96,3 contre 95,7 % ; 8 à 14 : 96,2 contre 96,3 % ; ≥ 14 : 93,5 contre 94,1 %). Après un raté (525), premier événement en 5 s : adversaire de l'intercepteur 304, coéquipier ou lui-même 217, encore libre 3, **touche 1** ; en Sd (33 ratés) : adversaire 20, coéquipier 12, libre 1. Gardien, à part : 52 contacts, contrôlés 92,3 %.

**Issue H1 (règle du contrat) : positive.** I1 = 95,0 % ≥ 75 %, borne basse 93,1 % > 70 % ; puissance tenue (661 et 968 cas, au-dessus de 300 ; demi-largeur 1,8 point ≤ 5). À l'écran : un défenseur qui coupe une passe à 14 m/s ou plus, au bout de sa portée, lancé ou de côté, la garde au pied 19 fois sur 20, aussi souvent qu'une passe lente prise de face. Et quand il la rate, le ballon reste près de lui (moitié de sa vitesse, 20 à 60° d'écart) : une seule touche en 100 matchs vient d'une interception manquée. **Suite (DEC-108) :** correctif créé, `L93b` (loi du contrôle à l'interception : l'effort dans la difficulté, par le chemin du contrôle raté existant), avec son propre contrat, un nouvel avis de Fred (niveau 3 probable) et les constantes au propriétaire ; aucun repère réel trouvé pour la part d'interceptions maîtrisées (dit tel quel).

### H2 — défenseur pressé dans ses 35 m

| Indicateur (par épisode) | S2s (sans passe sûre, décisive) | S2t (au moins une passe sûre, témoin) |
|---|---|---|
| Épisodes (par match) | 42 (0,42) | 11 317 (113,17) |
| **I2a dégagement** | **2,4 % [0,0 ; 8,1]** | 1,4 % |
| **I2b perte dans son tiers en 5 s (sans dégagement)** | **9,8 % [2,1 ; 20,0]** | 4,9 % [4,4 ; 5,3] |
| Choix | conduite 36, crochet 2, passe 2, dégagement 1, contournement 1 | passe 9 040, conduite 1 987, dégagement 117, contournement 96, crochet 77 |

S2s − S2t (perte) : + 4,9 points [− 2,8 ; + 14,6]. Cause des 41 épisodes S2s sans dégagement : Cv 40 (97,6 % : le dégagement vaut moins que l'action choisie, écart médian 0,0051, quartiles 0,0038 et 0,0067), Cp 1, Ce 0. Sensibilités : seuil 0,6 : 12 épisodes, I2a 0 %, I2b 8,3 % ; seuil 0,8 : 280 épisodes, I2a 5,0 %, I2b 8,3 %. Par décision : 14 037 décisions S2, dont 62 S2s (dégagement 1,6 %). S2s : aucun tir adverse en 10 s ; 35,7 % à moins de 10 m d'une touche ; latéraux 22, centraux 13. Dégagements au pied joués en épisode (157) : repris par l'adversaire 131 (83 %), par son équipe 26 (17 %), contre `CLEARANCE_KEEP_SHARE` = 0,4 supposé par la valeur.

**Issue H2 (règle du contrat) : négative**, et **situation rare.** Borne haute de I2b (20,0 %) sous 30 % ; 0,42 épisode S2s par match (moins d'un par match : la rareté est le résultat, extension aux graines 100 à 199 sans objet). À l'écran : un défenseur pressé près de son but a presque toujours, selon la loi du moteur, une passe au sol à 70 % de réussite ou plus (99,6 % des épisodes) ; il la joue (80 % de passes en S2t), dégage dans 1,4 % des épisodes et perd le ballon dans son tiers dans 4,9 %. Le défaut décrit par le `L93` (« il garde le ballon et le perd au lieu de dégager ») n'est pas observé. **Suite (DEC-108) :** pas de correctif ; dette D-61 (situation rare, et lecture résiduelle : dégagement presque jamais choisi, valeur à 40 % de reprise contre 17 % observé ; lien avec D-50, chance des passes surestimée), porteur proposé `L57` (dégager vers l'extérieur et loin, même point de dégagement, tête et pied), à confirmer par le propriétaire.

### H3 — origine des sorties (lecture seule)

| Sortie (par match) | Origine (part) |
|---|---|
| Touches 6,06 | passe 55,0 %, contre 19,5 %, duel d'épaule 8,9 %, tir 7,4 %, contrôle raté d'une réception visée 5,3 %, tacle 2,5 %, interception manquée 0,2 % |
| Corners 4,61 | contre 53,8 %, gardien 23,4 %, passe 8,0 %, duel d'épaule 5,4 %, tir 4,6 % |
| Sorties de but 14,56 | tir 84,1 %, passe 9,9 %, conduite 2,3 %, dégagement de la tête 1,9 % |

Aucun dégagement au pied ne finit en touche ni en sortie (point droit devant, constat de code). Témoins : buts 5,97, tirs 35,46 par match (moteur d'aujourd'hui, inchangé). Volumes rapportés comme contexte, jamais une cible (règle d'or).

Seuils d'instrument sans repère réel (dit tel quel).

**Points à vérifier à l'écran :** aucun changement de jeu ; à l'occasion d'un visionnage, une passe appuyée coupée en extension et gardée au pied (H1, `L93b`).

## Estimation

| Poste | Durée |
|---|---|
| Analyse et contrat (avis de Fred) | 45 min |
| Sonde et validation (DEC-185) | 1 h 15 |
| Lecture de la base, rapport, documentation | 30 min |
| Clôture (expert + QC) | 15 min |
| **Total (travail effectif)** | **2 h 45** |

Durée réelle : 3 h 00 contre 2 h 45 estimées (+ 9 %, dans la marge) : contrat 50 min, sonde et validation 80, lecture et documentation 35, clôture 15. Temps machine : essai de 2 matchs, exemples de 10 matchs, série de 100 matchs (15,0 min), suite complète.

Confiance : moyenne. Hypothèses : sonde reprise de la structure du `L52b` (enveloppes de fonctions du moteur, sans tirage) ; trois hypothèses dans une seule série. Temps machine, non compté : essai de 2 matchs, exemples de 10 matchs, série de 100 matchs (environ 10 à 16 min), suite complète (environ 8 min).

## Acceptance criteria

- [x] Contrat écrit avant la série : classification, critère d'arrêt, hypothèses et issues (DEC-108, DEC-224)
- [x] Sonde validée avant la série (DEC-185) : empreintes identiques au moteur d'aujourd'hui, contrôle de l'instrument, autotest en scène, 82 cas vérifiés hors de la sonde, atteignabilité
- [x] Base mesurée sur 100 matchs (PC, graines 0 à 99) : H1 positive, H2 négative et situation rare ; H3 rapportée
- [x] Suite selon les issues : correctif `L93b` créé (H1) ; dette D-61 (H2) ; un seul ticket conditionnel actif
- [x] Suite complète passée : PC, 22/12/2026, en parallèle (`-n 18`), 7 min 35 : 4 570 passés, 5 ignorés (tests NLG), égal à l'attendu après le `L188`
- [x] Durée réelle relevée : 3 h 00 contre 2 h 45 (+ 9 %), `docs/agents/suivi-estimations.md`

## Comments

- 22/12/2026, passage 1 : expert APPROVED (A1 et A2 FACULTATIF : archiver la sortie de `l93a_verif_main.py` aux prochaines validations ; dater les épisodes par l'instant du pas si la sonde sert au `L93b`) ; QC VALIDÉ (points non bloquants : sonde non relancée par le QC ; H2 lue sur 42 épisodes, rareté couverte par le contrat ; le contrat du `L93b` devra justifier son effet attendu autrement que par l'écart Sd − Sf) ; clôture VALIDÉ (`cloture.py decision`, base `8790e70c`, empreinte `c9ab083d…`). Points à surveiller au lancement du `L93b` (expert) : repère réel avant toute constante d'effort ; 128 interceptions par match, 78 % des pertes : batterie de non-dégradation ; attribut contre la lecture de passe d'Anticipation ; porteur de D-61 (`L57`) à confirmer par le propriétaire.
- 22/12/2026, après la clôture : porteur de D-61 confirmé par le propriétaire (« Oui, L57 porte D-61 ») ; suivi documentaire seul.
