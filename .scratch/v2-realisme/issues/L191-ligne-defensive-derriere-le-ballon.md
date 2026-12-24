# L191: La ligne défensive reste derrière le ballon près du but

**Status:** livré (22/12/2026), validé expert + QC ; borne gardée, défaut restant en dette D-68 portée par le `L192` (DEC-236) ; phase 2 (défense), **en tête de la phase**, avant `L93b`, `L55c` et `L57`, puis `L148` et `L192` ; dérogation du propriétaire du 22/12/2026 (règle 3 du `L136`, DEC-233 : « Votre ordre, avec dérogation »), valable pour ce seul ticket. Ordre demandé : `L191` → `L148` → `L192`.

**Origine :** constat du propriétaire du 22/12/2026 : « placement incohérents ou hasardeux, trous béants dans la défense, attaquants laissés totalement seuls par moment, passivité inquiétante [...] avec des défenseurs de haut niveau en plus ». Ticket écrit d'abord sous le numéro `10k` dans une ancienne copie du projet (moteur `fc8b8e7`), puis remesuré sur `2b83ca6b` et renuméroté : `10k` est déjà pris ici. Original : `.scratch/v2-realisme/apports-22-12-2026/originaux/`.

**Ce que verra le spectateur (aujourd'hui) :** quand l'adversaire approche du but, la place prévue des défenseurs peut être plus haute que le ballon : ils visent une ligne déjà dépassée.

**Cause supposée :** dans `bloc.Bloc.update`, la hauteur sans ballon (`LINE_HEIGHT_M` + 0,5 x décalage du ballon, plus ou moins la pression) n'est jamais bornée par la place du ballon. Ballon à 20 m du but : ligne prévue vers 19 m, plus jusqu'à 5 m si le porteur est pressé. Le plafond suit l'attaquant le plus avancé plus `TRAP_DEPTH_M`, pas le ballon.

## Mesure de départ (22/12/2026, moteur `2b83ca6b`)

6 extraits de 20 min, instants où le ballon est à moins de 25 m du but défendu :

| | Aujourd'hui | Essai |
|---|---|---|
| Ligne prévue devant le ballon | 61 % (45 à 71 selon l'extrait) | 8 % |
| Joueurs de champ derrière le ballon | 2,8 | 3,9 |
| Tirs à moins de 30 m avec 0 ou 1 défenseur devant le but | 56 % (48 tirs) | 41 % (37 tirs) |

Essai (instrument de mesure seulement, pas la voie du correctif) : ligne au moins 8 m derrière le ballon, jamais au-dessus de l'attaquant le plus avancé, plancher existant de 5 m (`_DEPTH_MARGIN_M`). Rappel de l'ancien moteur : 89 %, 1,9 et 62 %. Le défaut a donc diminué, il n'a pas disparu.

**Limites :** petit échantillon, instants voisins corrélés, pas d'intervalle de confiance, mesuré sur un autre poste que le PC. Effet sur les buts et les hors-jeu non établi. À rejouer sur 100 matchs avant tout code.

## What to build

1. **Base (mesure seule)** : les trois mesures ci-dessus sur 100 matchs, avec leur intervalle ; part due à la hauteur de ligne, au retard du joueur sur elle, et à la pression.
2. **Correctif**, seulement si la base confirme : la hauteur sans ballon tient compte de la place du ballon près du but, dans la même couche (`Bloc.update`), sans rustine.

**Hypothèse actionnable (DEC-108) :** la place prévue est fausse près du but. Positif : ligne devant le ballon dans au moins 30 % des instants (borne basse) : correctif. Négatif (borne haute sous 15 %) : clore en dette. Ambigu : graines 100 à 199. Seuils proposés, à fixer au contrat.

**Écart au ballon, au contrat avant le code :** tout écart entre la ligne et le ballon est classé au contrat (loi, constante physique ou constante de réglage, DEC-148). Une marge fixe sans attribut ni repère réel est refusée (DEC-113), même validée par le propriétaire : les 8 m de l'essai ne sont pas un candidat. Piste : une distance qui découle de la loi existante (vitesse atteignable de la dernière ligne contre celle du porteur, comme `gain` dans `Bloc.update`) ou d'un repère réel sourcé. Plancher existant de 5 m (`_DEPTH_MARGIN_M`) inchangé. Sort du piège du hors-jeu près du but : à décider au contrat. Test de légitimité : `docs/AUTHORED_RULES.md`. (Réserve A1 de l'expert à la clôture de `projet/apports-22-12-2026`, acceptée par le propriétaire le 22/12/2026 : « Oui, accepter A1 ».)

**À lire avant :** `10m1` (abandonné : le recul de la ligne à la perte dégradait le jeu), `L51c` (plafond de l'attaquant le plus avancé), `L140c` et `L150` (retour derrière le ballon), D-57. Garde des hors-jeu : 3 à 5 par match (D-08).

**Attributs :** aucun nouveau. **Classification :** systémique attendue.
**Blocked by:** rien (`L191b` retiré, DEC-235). **Bloque:** `L192`, `L54`.

## Base (22/12/2026, mesure seule, moteur `3eefd3f3`, PC, 100 matchs, graines 0 à 99)

Sonde `scripts/sonde_ligne_ballon.py` (lecture seule, `Bloc.update` enveloppé, décomposition par `scripts.sonde_hauteur_ligne.components`) ; relevé `.scratch/v2-realisme/mesures/L191-base-100.json`, `L191-base-100.log` ; 18 processus, 13 min. Instants toutes les 0,5 s, porteur adverse de champ à moins de 25 m du but défendu (dans la longueur) : 42 945. Intervalles à 95 % par match (± 1,96 SE entre matchs).

| Mesure | Base |
|---|---|
| 1. Ligne prévue devant le ballon | **69,0 % [67,1 ; 71,0]** ; écart moyen quand devant 2,9 m |
| 2. Joueurs de champ derrière le ballon | **2,42 [2,35 ; 2,49]** ; 0 ou 1 derrière : 34,5 % des instants |
| 3. Tirs à moins de 30 m avec 0 ou 1 défenseur de champ devant le but | **47,6 % [46,0 ; 49,3]** (3 450 tirs) |
| Témoins par match | buts 5,49, tirs 34,5, hors-jeu 4,17 |

Parts (instants où la ligne est devant le ballon) :
- **hauteur de la ligne** : terme du ballon + pression devant le ballon dans 100 % des cas ; terme du ballon seul devant dans 57 % ; la pression (+ 5 m, porteur pressé, moyenne 4,7 m) fait passer le reste devant ;
- le plafond de l'attaquant le plus avancé (`TRAP_DEPTH_M` − gain) est actif dans 80 % des instants : il abaisse la ligne, sans la ramener sous le ballon (il vaut l'attaquant + 5 m, souvent le porteur lui-même) ;
- **retard des joueurs** (ligne derrière le ballon, défenseur le plus bas devant) : 1,4 % des instants seulement.

Lecture (DEC-108) : **positive**, borne basse 67,1 % au-dessus de 30 % : correctif. La cause est la place prévue (`Bloc.update`), pas le suivi des joueurs.

## Contrat (22/12/2026, avant le code)

**Modèle (Fred, niveau 2, DEC-234)** : option A. La dernière ligne sans ballon ne se tient jamais plus loin de son but que le ballon : `hauteur = min(terme du ballon + pression, attaquant le plus avancé perçu + TRAP_DEPTH_M − gain, progression du ballon)`, puis le plancher de 5 m (`_DEPTH_MARGIN_M`) inchangé. Même couche (`bloc.Bloc.update`), aucune couche ni lecture d'attribut nouvelle.

**Écart au ballon, classé (DEC-148)** : écart **nul**, pas de constante. Ce n'est ni une marge ni une constante de réglage : c'est la définition géométrique de « côté but ». Repère réel : loi 11 de l'IFAB (un attaquant n'est hors-jeu que s'il est plus près de la ligne de but adverse que le ballon et que l'avant-dernier adversaire) : une ligne tenue devant le ballon ne piège personne et ouvre l'espace dans son dos. Test de légitimité (`docs/AUTHORED_RULES.md`) : aucune constante ni séquence nouvelle ; la borne n'agit que lorsque le ballon est plus près du but que la ligne calculée (à moins de 17,5 m environ, porteur ni pressé ni libre ; 27,5 m environ, porteur pressé), sans seuil « près du but » inventé. Les 8 m de l'essai restent refusés (DEC-113, réserve A1).

**Sort du piège du hors-jeu près du but** : conservé tel quel (plafond de l'attaquant, `TRAP_DEPTH_M` − `gain`, `L51c`) ; il ne peut plus porter la ligne au-dessus du ballon, là où il ne prend personne.

**Distinction avec `10m1`** (abandonné) : `10m1` faisait reculer la ligne à chaque perte, partout ; ici seule la place prévue est bornée, quand le ballon est déjà plus près du but qu'elle.

**Alternatives écartées (Fred)** : B (écart tiré de la loi du `gain` appliquée au porteur : presque toujours nul en conduite, une lecture de plus ; repli si A échoue) ; C (temps de réaction × vitesse du porteur : double comptage du délai d'Anticipation, R1) ; D (seuil « près du but » ou constantes validées retouchées).

**Classification :** systémique (cause : la place prévue de tout le bloc près du but ; effets sur le gardien, `cerveau.py:664`, la couverture de la profondeur et les transitions). Fusion après la porte de la phase 2 (`L54`).

**Critères, déclarés avant la série** (seuils validés par le propriétaire le 22/12/2026 : « Seuils de Fred ») ; 100 matchs, graines 0 à 99, PC, même sonde et même fenêtre que la base ; banc contre `L55b-apres-100.json` (moteur `2b83ca6b`, identique à `3eefd3f3` dans `v2engine/`) :
- **C1** (contrôle de la cause) : ligne prévue devant le ballon ≤ 1 % des instants, ballon à 5 m ou plus du but (base 65,2 %). Un échec signale une erreur de code, pas une seconde version.
- **C2** : joueurs de champ derrière le ballon, moyenne ≥ 3,5 (base 2,42 [2,35 ; 2,49]), avec son intervalle.
- **C3** : tirs à moins de 30 m avec 0 ou 1 défenseur de champ plus près du but que le tireur ≤ 35 % (base 47,6 %).
- **C4** : hors-jeu par match dans 3 à 5 (D-08 ; base 4,17).
- **C5** : batterie des 12 indicateurs sans alerte non prédite, gardes des dettes dans leur bande (DEC-155). Prédiction de Fred : hors-jeu de 0 à − 10 % ; buts, tirs et face-à-face en baisse (témoins, règle 4).

**Critère d'arrêt :** si C2, C3, C4 ou C5 échoue (alerte rejouée sur les graines 100 à 199), le ticket s'arrête et la question remonte au propriétaire ; aucun écart ajouté, aucune seconde version sans lui. Défense trop basse et passive (alertes de la batterie, leçon `10m1`) : retrait de la ligne de code, défaut d'origine documenté.

## Correctif et série après (22/12/2026, PC, graines 0 à 99, 18 processus)

**Code** : `v2engine/bloc.py`, `Bloc.update` : `height = min(height, plafond de l'attaquant, _progress(team, ball.position.x))` (une ligne, plus la docstring du module) ; tests `tests/test_v2engine_ligne_ballon.py` (6 tests : porteur pressé à 18 m, plancher à 3 m, inchangé à 40 m, piège conservé sous le ballon, continuité de 0 à 40 m, place du défenseur le plus bas qui suit un porteur lancé, Teamwork 11 en retard) ; 5 échouent sans le correctif, 6 passent avec.

**Relevés** : banc `L191-apres-100.json` / `.log` ; batterie `L191-batterie.log` (contre `L55b-apres-100.json`) ; sonde `L191-sonde-apres-100.json` / `.log` ; contrôles hors série (2 et 4 matchs, scripts du bloc-notes de session, non versionnés).

| Critère | Base | Après | Verdict |
|---|---|---|---|
| C1 ligne prévue devant le ballon (ballon à 5 m ou plus) | 65,2 % | 10,9 % mesuré contre le **porteur** ; **0 %** contre le **ballon** (contrôle sur 2 matchs, 192 instants) | tenu (voir note) |
| C2 joueurs de champ derrière le ballon (≥ 3,5) | 2,42 [2,35 ; 2,49] | **2,48 [2,41 ; 2,55]** | **non tenu** |
| C3 tirs à moins de 30 m avec 0 ou 1 défenseur (≤ 35 %) | 47,6 % [46,0 ; 49,3] | **49,7 % [47,9 ; 51,5]** | **non tenu** |
| C4 hors-jeu par match (3 à 5) | 4,17 | 4,38 (+ 5,0 %, bande ± 12,9 %) | tenu |
| C5 batterie (12 indicateurs) et gardes | — | 0 alerte ; gardes : ballons libres − 2,0 %, DC − 0,8 %, MDC − 0,2 % (bande ± 5 %) | tenu |

Témoins (règle 4) : buts 5,49 → 5,34 (− 2,7 %), tirs par équipe 17,13 → 16,43 (− 4,1 %), face-à-face 18,97 → 18,64 (− 1,7 %).

**Note sur C1** : la sonde compare la ligne à la position du porteur ; le moteur la borne par la position du ballon, qui est derrière le pied du porteur dans 14 % des instants (médiane − 0,3 m, ballon devant le porteur). Contre le ballon, la ligne prévue n'est jamais devant lui : le code fait ce que dit le modèle.

**Lecture** : la place prévue est corrigée (cause du ticket), mais les joueurs ne vont pas plus nombreux derrière le ballon. La part « ligne derrière le ballon, défenseur le plus bas devant » passe de 1,4 % à 9,3 % des instants : le défaut se déplace de la place prévue vers le suivi. Contrôle sur 4 matchs (700 instants, ballon à moins de 25 m) : devant le ballon, par instant, environ 1,0 défenseur (DC, LB, RB) en « replacement » (il suit la place du bloc), 0,37 DC presseur, 0,56 défenseur au marquage. Sources possibles du retard, non départagées : allure du retour (`defense.replacement_intensity` × `bloc.return_share`), retard de Teamwork sur la ligne (`line_lag_s`, jusqu'à 1,5 s, soit 9 m à 6 m/s), erreur de Positioning (jusqu'à 4 m). L'essai du ticket (marge de 8 m, 3,9 joueurs derrière) compensait ce retard par une marge : c'est la rustine refusée (DEC-113).

**Critère d'arrêt atteint** (C2 et C3) : ticket arrêté, question au propriétaire (22/12/2026). Aucune seconde version, aucun écart ajouté.

**Décision du propriétaire** (22/12/2026, réponse citée : « Garder, diagnostiquer » ; options rédigées par Claude : garder la borne et diagnostiquer dans ce ticket pourquoi les défenseurs ne rejoignent pas leur place près du but, ou retirer la ligne de code et clore en dette) : la borne reste, diagnostic dans ce ticket (il le bloque ; mesure seule, aucun nouveau ticket, DEC-108).

## Diagnostic du suivi (22/12/2026, mesure seule, moteur `3eefd3f3` + borne du L191, avant la série)

**Estimation révisée** (annoncée le 22/12/2026) : diagnostic + 1 h 30 (hypothèse 15 min, sonde 40 min, lecture 20 min, rapport 15 min) ; total du ticket 5 h, confiance faible. Temps machine : une sonde de 100 matchs, environ 14 min.

**Question** : quand le ballon adverse est à moins de 25 m, pourquoi un défenseur reste-t-il devant le ballon alors que sa place prévue est derrière lui ?

**Mesure** (sonde `scripts/sonde_suivi_ligne.py`, lecture seule, mêmes instants que la sonde de la base) : pour chaque joueur de champ de l'équipe qui défend, plus loin de son but que le ballon, son rôle (`Intention.role`). Pour les joueurs en « replacement » : R0 s'il perçoit encore la situation avec ballon ; sinon, son avance sur le ballon (dans la longueur) se décompose en quatre termes qui s'additionnent, et la cause de l'instant est le plus grand :
- **R1 place du bloc** : sa place sans retard (référence, ligne du moment) moins le ballon (joueur hors de la dernière ligne, décalage de rôle ; à peu près nul pour la dernière ligne depuis la borne) ;
- **R2 retard de Teamwork** : sa place avec le retard de ligne (`line_lag_s`) moins sa place sans retard ;
- **R3 cible décalée** : sa cible (erreur de Positioning, ligne de passe lue) moins sa place ;
- **R4 en route** : lui moins sa cible, le chemin qui reste à faire ; relevés : allure demandée (part de sa vitesse max), vitesse, distance à la cible, vitesse du porteur.
Population principale : défenseurs (DC, LB, RB, LWB, RWB) ; rapport aussi pour les autres joueurs de champ. Intervalles à 95 % par match ; moyennes des quatre termes en mètres.

Mise au point de l'instrument sur un match de 20 min, avant la série (22/12/2026) : un premier découpage par ordre de priorité (place, puis retard, puis cible, puis en route) classait en R1 tout défenseur dont la place dépassait le ballon de quelques centimètres, alors que le joueur était 4 à 6 m devant (place devant de 0,3 à 0,8 m en médiane, joueur de 3,7 à 6,4 m) : remplacé par la décomposition ci-dessus. Les seuils de l'hypothèse ne changent pas.

**Hypothèse actionnable (DEC-108)**, écrite avant le lancement :
- **H (positive)** : parmi les défenseurs en « replacement » devant le ballon, une cause pèse au moins 50 % (borne basse ≥ 40 %) ; attendu : R4 (allure du retour de 45 à 65 % de la vitesse max, `defense._REPLACE_INTENSITY`, contre un porteur à environ 85 % de la sienne). Suite : contrat du correctif dans la couche de cette cause (avis de Fred, puis le propriétaire), dans ce ticket si la couche est `Bloc`, sinon sous-ticket `L191b` (règle 2, il bloque le `L191`).
- **Négative** : les défenseurs en « replacement » font moins de 30 % des défenseurs devant le ballon (borne haute), car le marquage, le pressing et la couverture dominent. Suite : le défaut n'est pas dans le suivi de la ligne ; question au propriétaire : clore le `L191` avec la borne (place prévue corrigée), C2 et C3 en dette portée par le `L192` (marqueurs en retard).
- **Ambiguë** (aucune cause ≥ 50 %, ou part du « replacement » entre 30 et 50 %) : décomposition rapportée, graines 100 à 199 si un intervalle chevauche un seuil, puis le propriétaire tranche (regrouper les causes ou étendre la série).

**Résultat** (22/12/2026, PC, 100 matchs, graines 0 à 99, 18 processus, 13 min ; `L191-suivi-100.json` / `.log` ; 43 061 instants) :
- défenseurs devant le ballon : **2,31 par instant** ; rôles : replacement 1,04, presseur 0,42, marquage 0,41, repli 0,17, couverture 0,16, zone de surface 0,06 ;
- part du replacement parmi les défenseurs devant : **44,8 % [43,4 ; 46,3]** ;
- causes chez les défenseurs en replacement devant : **R4 en route 54,5 % [52,6 ; 56,5]**, R1 place du bloc 19,5 % [16,6 ; 22,3], R3 cible décalée 13,5 % [12,6 ; 14,4], R2 retard de Teamwork 11,4 % [9,6 ; 13,1], R0 1,1 % ;
- avance moyenne sur le ballon de ces défenseurs : 5,16 m = R1 1,35 + R2 0,62 + R3 0,29 + R4 2,90 ;
- défenseurs R4 : allure demandée médiane 0,59 de la vitesse max ; vitesse 3,54 m/s (atteignable 8,89) ; distance à la cible 5,0 m ; porteur 3,16 m/s ; plus lents que le porteur dans 44 % des instants ;
- autres joueurs de champ devant le ballon : 5,23 par instant, dont 96 % ont leur place devant (milieux et attaquants : voulu).

**Lecture contre l'hypothèse** : **ambiguë**. R4 pèse plus de 50 % dans le replacement (borne basse 52,6 % ≥ 40 %), mais le replacement ne fait que 44,8 % des défenseurs devant le ballon (zone de 30 à 50 %). Aucun intervalle ne chevauche un seuil : pas de rejeu sur les graines 100 à 199. Suite selon l'hypothèse : décomposition rapportée, le propriétaire tranche (avis de Fred demandé d'abord).

## Décisions de Fred

- **Niveau 2** (22/12/2026, DEC-234) : option A ci-dessus, avec son critère d'arrêt (C1 à C5). Confiance élevée sur la règle, moyenne à faible sur l'atteinte de C2 (l'erreur de Positioning place une partie de la défense de part et d'autre de la hauteur du ballon ; plafond possible vers 3,0 à 3,4).
- **Niveau 3** (22/12/2026, suite du diagnostic du suivi) : sous-ticket `L191b`, qui bloque le `L191` (règle 2 du `L136`). Constat vérifié dans le code : en replacement, l'urgence (`defense.retreat_urgent`, presque toujours vraie ballon à moins de 35 m du but : `threat_time_s` vaut 0) n'élève l'allure qu'à la course (`_REPLACE_INTENSITY`, 0,45 à 0,65, `defense.py:301`), alors qu'en repli la même urgence donne le sprint (`retreat_intensity`, `_PRESS_INTENSITY` 0,55 à 1,0, `defense.py:292`). Modèle : en replacement, urgent, plus loin de son but que le ballon et place côté but du ballon, il prend l'allure du repli urgent (Work Rate) ; sortie par le mécanisme existant (`read.sprinting` s'arrête une fois revenu derrière le ballon ou à sa place) ; aucune constante ni distance nouvelle, la cible ne change pas (différence avec R10, `L140c`). C2 relu : il compte tous les joueurs de champ, dont 5,23 par instant sont devant le ballon parce que leur place y est (voulu) ; plafond d'environ 2,48 + 1,04 ≈ 3,5, seuil hors d'atteinte par la cause, mal posé ; proposition C2' = défenseurs en replacement devant le ballon ≤ 0,5 par instant (base 1,04), C2 gardé en témoin, C3 laissé au `L192`. Presseurs (0,42) et marqueurs (0,41) devant le ballon : défaut non prouvé, renvoyés au `L192`. Critère d'arrêt proposé du `L191b` : C2' ≤ 0,5 et part de R4 divisée par deux au moins ; C1 à 0 %, hors-jeu 3 à 5, batterie sans alerte non prédite (hausse de la course rapide des DC et latéraux prédite, dans leur bande) ; échec : retrait et retour au propriétaire. Niveau 3 : change l'usage d'une allure validée au `L108b`, ouvre un sous-ticket bloquant, touche un seuil validé. Soumis au propriétaire le 22/12/2026.

## Estimation

Analyse et contrat 30 min ; base et lecture 40 min ; développement 40 min ; tests 40 min ; mesures et clôture 1 h. **Total 3 h 30**, confiance faible. Temps machine à part : deux séries de 100 matchs, suite complète.

## Acceptance criteria

- [x] Base de 100 matchs rapportée avec intervalles, avant tout code (22/12/2026, positive)
- [x] Constantes validées par le propriétaire avant le code (aucune constante nouvelle : écart nul, DEC-234)
- [ ] (non tenu, dette D-68, DEC-236) Ballon à moins de 25 m : au moins 3,5 joueurs de champ derrière lui ; au plus 35 % de tirs avec 0 ou 1 défenseur (seuils validés par le propriétaire le 22/12/2026 : « Seuils de Fred ») ; relu le 22/12/2026 (DEC-235, « Oui, critère de Fred ») : C2' défenseurs en replacement devant le ballon ≤ 0,5 par instant, mesuré au `L191b` ; C2 en témoin ; C3 porté par le `L192`
- [x] Hors-jeu dans leur garde ; buts et tirs rapportés en témoins (4,17 -> 4,38 ; buts - 2,7 %, tirs - 4,1 %, face-à-face - 1,7 %)
- [x] Déterminisme à graine fixée (deux exécutions, 2 matchs de 20 min, graines 0 et 1, mêmes empreintes `75af51303f36`, `5f77f7f03eac` et mêmes relevés) ; suite complète passée (PC, en parallèle, 6 min 14 : **4 603 passés, 5 ignorés**, `mesures/L191-suite.txt` ; 4 597 + 6 nouveaux tests)

## Clôture (22/12/2026)

**Décision du propriétaire** (22/12/2026, après l'échec du `L191b` et le troisième avis de Fred, niveau 3 ; réponse citée : « Clore, dette au L192 » ; libellé de l'option rédigé par Claude : clôturer le L191 avec la correction ; le défaut restant devient une dette portée par le L192, qui testera d'abord le retard de Teamwork à la montée seulement) : DEC-236 ; dette **D-68** (`docs/DETTES.md`) ; mention dans le `L192`.

**Bilan des critères** : C1 tenu (ligne prévue devant le ballon 65,2 % -> 0 %, contrôle contre le ballon) ; C4 tenu (hors-jeu 4,38) ; C5 tenu (batterie 0 alerte, gardes dans la bande, registre `docs/agents/gardes-dettes.json` passé à `L191-apres-100.json`) ; C2 et C3 non tenus (témoins), relus en C2' (DEC-235), non tenu (1,04), en dette D-68.

**Ce qui change à l'écran** : quand l'adversaire porte le ballon près du but, la place visée par la dernière ligne n'est plus devant le ballon (elle suit le ballon vers le but au lieu de rester sur une ligne déjà dépassée). Encore absent : les défenseurs ne sont pas plus nombreux derrière le ballon (environ un par instant reste devant lui en revenant) ; les tirs mal défendus ne baissent pas.

**Fichiers** : `v2engine/bloc.py` (une ligne de code, docstring du module) ; `tests/test_v2engine_ligne_ballon.py` (6 tests) ; `scripts/sonde_ligne_ballon.py`, `scripts/sonde_suivi_ligne.py` (sondes, lecture seule) ; `docs/agents/gardes-dettes.json` (série courante) ; documentation (DEC-234 à DEC-236, D-68, registre des couches, leçons de la feuille de route, PLAN_V2, NEXT_ACTIONS, suivi des estimations, `L191b`, `L192`).

**Temps** : estimé 3 h 30 (révisé à 5 h au diagnostic, plus 2 h 40 pour le `L191b`) ; réel environ 7 h (420 min) ; écart + 100 % contre l'estimation initiale, expliqué par deux élargissements annoncés (diagnostic du suivi, sous-ticket `L191b`) et deux critères d'arrêt atteints.

## Comments

- 22/12/2026, passage 1 : expert APPROVED (A1 facultatif : la clé C1 de `sonde_ligne_ballon` compare au porteur, pas au ballon ; A2 facultatif : garde exécutable de D-68 sur C2' à déclarer au `L192`) ; QC VALIDÉ (réserve de portée : tests non relancés, fins de ligne de `bloc.py` à contrôler : 874 lignes CRLF, aucune LF seule, vérifié) ; clôture VALIDÉ. Aucune réserve à accepter.
