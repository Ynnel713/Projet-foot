# L204: Le receveur va là où il touchera vraiment le ballon

**Status:** livré (28/12/2026), validé expert + QC

**Origine :** issue positive du `L203` (DEC-325, validée par le propriétaire le 28/12/2026 : « Oui, fais le contrôle court puis ouvre la phase 4 »). Dette D-126. Seul correctif permis par la DEC-325.

**Le défaut :** dans la dernière demi-seconde d'une passe, l'endroit où le moteur attend le receveur se trompe de 0,91 m (0,43 m avant le `L164c2`). Sur toute la passe, il saute de plus de 1 m 0,46 fois en moyenne (0,09 avant). Les défenseurs qui pressent se règlent sur cet endroit : ils prennent un receveur, le lâchent, le reprennent.

**Ce que fera le joueur :** le receveur court vers l'endroit où il touchera le ballon au passage, sans se croire en retard au dernier moment ; les défenseurs qui pressent autour de lui changent moins souvent d'avis.

**Cause (lue dans le code) :** `anticipation.meeting_point` demande au receveur de passer par un point précis, à 1 m du ballon sur la ligne qui les joint (`_in_reach_by`). Un joueur lancé touche le ballon dès qu'il passe à sa portée, où que ce soit autour de lui. L'ancienne loi, qui ne comptait pas l'élan de côté, cachait cette demande trop stricte ; la loi du `L164c2`, juste, la révèle.

**Correction (DEC-326, Fred, niveau 2) :** ballon au sol ou déjà retombé, `receiving_point` lit le premier contact écrit pour le gardien au `L101` (`first_touch` sur `ball_track` : rebonds, hauteur, portée du match), pour tous ses lecteurs ; `meeting_point` et `_in_reach_by` disparaissent. Sans contact possible : dernier point du vol sur le terrain. Aucune constante nouvelle. Premier vol d'un ballon en l'air inchangé : même défaut, noté au `L167`.

**Interdits (DEC-325) :** l'ancienne loi pour un seul lecteur, une marge sur les 15 m, une durée minimale de rôle.

**Classification :** systémique (receveur, pressing pendant une passe, bloc de surface, gardien). Fusion avec la phase 3, jamais avant une porte verte.

**Critère d'arrêt :** un seul correctif. Ligne 2 de la porte 3 au-dessus de + 5 % contre `d26dc1aa` (2,65 par minute, graines 0 à 99, confirmé sur 100 à 199), ou batterie hors de sa bande, confirmée : retrait, D-126 au lot « aller au bout de sa course ».

## Critères (écrits avant le code et la série)

Moteur corrigé contre moteur actuel (`e564b1ac`), chacun dans son propre jeu, graines 0 à 99, cloud, apparié par graine, sonde du `L203`. Bande : max(5 % ; 1,96 x erreur type). Un critère manqué se rejoue sur 100 à 199 ; confirmé (il manque encore et son intervalle à 95 % exclut 0) : arrêt et propriétaire, pas de seconde version. **C1 et C1 bis** comparent un niveau à une limite, pas un écart à 0 : confirmés si la borne haute est encore à la limite ou au-dessus sur 100 à 199 ; un intervalle qui chevauche la limite compte donc comme manqué, « pas mieux que l'ancienne loi ».

| | Critère | Tenu si |
|---|---|---|
| C1 | erreur dans la dernière demi-seconde | borne haute à 95 % sous 0,43 m (ancienne loi, `L203`) |
| C1 bis | erreur moyenne des pas | borne haute à 95 % sous 0,45 m (ancienne loi dans son propre jeu, `L203`) |
| C2 | erreur au départ ; erreur avant la dernière demi-seconde | pas de hausse hors de la bande |
| C3 | part des passes suivies qui finissent sans contact du receveur | pas de hausse hors de la bande |
| C4 | ligne 2 de la porte 3 contre `d26dc1aa` (2,527 sur 0 à 99 ; 2,515 sur 100 à 199) | écart moyen à + 5 % au plus ; au-dessus et confirmé : retrait (DEC-325) |
| C5 | batterie de 12 lignes et 8 lignes de défense, contre le moteur actuel | aucune hors de sa bande confirmée ; sinon retrait (DEC-325) |
| C6 | gardes des dettes, gardien G1 et G2, hors-jeu, « 99 contre 11 », suite complète | tenus |

- **Lecture de C5** : contre le moteur d'avant le ticket (`docs/agents/portes.md`). La dérive contre la porte 1 est rejouée et publiée ; sa ligne 4 (D-82) y est déjà rouge, elle ne décide pas du retrait. Dit au propriétaire avant la série.
- **Rapportés sans seuil** : écran (`ECRAN-01`), buts, tirs, face-à-face, chemin et sauts du point, passages des 15 m, passes en l'air à part, justesse à jeu inchangé dans les deux sens.
- **Puissance** (erreur type 1 point sur la ligne 2) : un vrai écart de + 3 % sort rouge 2 fois sur 100 ; + 5 %, une fois sur deux ; + 6 %, 84 fois ; + 7 %, 98 fois. « Tenu » ne prouve pas un vrai écart sous + 5 % : l'intervalle est publié.
- **Portée de C3** (relevés du `L203`) : 13,7 % des passes suivies finissent sans contact du receveur ; la bande de 5 % vaut 0,7 point, environ 9 passes de plus par match. Une vraie hausse de 3 % sort 2 fois sur 100, de 5 % une fois sur deux, de 7 % 98 fois. « Tenu » veut dire « pas de forte perte de passes », jamais « aucune passe perdue » : la passe perdue du test plus bas (0,04 point) n'y est pas visible. Intervalle publié, avec ce que devient la passe (adversaire, partenaire, personne). C1, C1 bis et C2 : demi-intervalles de 0,007, 0,005 et 0,013 m, un écart utile s'y voit.
- **C5** : les 8 lignes de défense se lisent avec la correction de Holm (`scripts/porte.py`, porte 3), la batterie sans elle.
- **Tests** : point rendu égal à celui de `first_touch`, au sol et après rebond ; décision du gardien de sortir ou non (`gardien.race`) inchangée à état égal (sa place pendant une passe d'approche, `gardien.approach_anchor`, suit le point corrigé) ; scènes jouées pas à pas, le contact n'arrive pas plus tard qu'avant et aucun ballon touché avant n'est manqué ; scènes du `L195` gardées, vérification assouplie (voir plus bas) ; ballon qui sort, qui rebondit au-dessus de lui, arrêté. Un couple attribut et décision non déclaré à la carte : arrêt et propriétaire.
- **Déterminisme** : deux exécutions, mêmes empreintes.

## Révision d'un test (28/12/2026, après constat, avant toute série)

Le test écrit avant le code, « le contact n'arrive pas plus tard qu'avant et aucun ballon touché avant n'est manqué », **n'est pas tenu**. Receveur seul, rejoué pas à pas, sans adversaire :

| Départs | Touchés avant / corrigé | Perdus / gagnés | Contact moyen (s) | Plus tard / plus tôt de 0,3 s | Sauts de plus de 1 m |
|---|---|---|---|---|---|
| 2 414 vraies passes au sol (4 mi-temps, graines 300 à 303) | 2 406 / 2 408 | 1 / 3 | 1,331 / 1,311 | 25 / 18 | 1 065 / 47 |
| 1 500 passes au hasard, receveur lancé dans tous les sens | 1 423 / 1 416 | 11 / 4 | + 0,06 | 131 / 36 | 1 234 / 348 |

**Cause** : le premier contact suppose un joueur qui passe lancé et compense son élan de côté ; le receveur court droit au point et freine en y arrivant.
**Écarté par Fred** : le lancer sans freiner (contact à 5,7 m/s, alors que la réussite d'un contrôle ne lit pas cette vitesse : gain en partie gratuit) ; compenser l'élan de côté (second changement, interdit par la DEC-325 ; en dette).

**Test révisé, écrit avant d'ouvrir les nouveaux départs** : 4 mi-temps neuves du moteur actuel, graines 304 à 307, 2 583 passes au sol. Tenu si les trois sont vrais : touchés au moins aussi nombreux qu'avant ; contact moyen pas plus tard ; « plus tard de 0,3 s » pas significativement plus nombreux que « plus tôt » (test des signes, 5 %). Manqué : arrêt et propriétaire. Scènes au hasard : témoin, état connu figé ; le test échoue s'il empire. C1 à C6 inchangés ; C3 reste le juge, avec adversaires, dans sa portée écrite plus haut. Relevés sans seuil ajoutés : vitesse au contact, contrôles ratés pour 100 passes visées, part des contrôles à l'aveugle.

**Accord** : recommandation de Fred de niveau 3, appliquée sous la délégation du propriétaire (DEC-312 : « niveau 3 compris, appliquées et rapportées »), signalée au rapport.

**Résultat sur les départs neufs (28/12/2026, aucune série envoyée) : manqué d'une passe.** 2 583 passes : touchées 2 580 avant, **2 579** corrigé (2 perdues, 1 gagnée) ; contact moyen 1,336 s, puis 1,304 (tenu) ; plus tard de 0,3 s : 20, plus tôt : 23 (tenu) ; sauts 1 169, puis 48. Les deux passes perdues ont la même cause : receveur lancé de travers, son élan le déporte, il passe à 20 à 50 cm du contact. Les deux échantillons ensemble (4 997 passes) : 4 986 touchées avant, 4 987 corrigé. Règle écrite : arrêt et propriétaire. **Question posée au propriétaire** : envoyer quand même la série de 100 matchs, où C3 compte les passes sans contact avec de vrais adversaires, ou retirer le correctif. **Réponse (28/12/2026)** : « Oui, lance la série de 100 matchs ». C1 à C6 décident, inchangés. **Trouvé après sa réponse, au contrôle de sonde du même jour** : C3 ne voit qu'une forte perte (« Portée de C3 ») ; dit au propriétaire à l'envoi.

**Limite trouvée dans `movement.first_within_s` (écrit au `L101`), à noter en dette** : un joueur qui freine encore est cru hors d'atteinte d'un ballon qui lui arrive dans les pieds ; le point saute alors pendant le tout dernier pas (0,1 s) avant le contact. Le correctif toucherait la sortie du gardien et le presseur : pas ici. **Même famille, trouvé à la revue** : receveur arrêté, ballon qui passe dans le pas même à moins d'un millimètre de la limite de sa jambe (1,0 m) ; ce frôlement n'est pas vu, le point part au loin. 4 départs sur les 1 320 de la scène du `L195` à 1,0 m, 0 à 0,995 m ; joués pas à pas, le ballon est touché dans ce même pas, comme avant (15 à 30 m/s) : aucun effet dans le jeu. Cette scène avait été retirée du test sans être déclarée ; elle est remise, l'état connu est figé (4 au plus).

**Vérification du `L195` assouplie** : avant, le point visé n'était jamais au-delà du passage du ballon au plus près du joueur. Il peut l'être désormais dans trois cas, chacun rejoué avec le point d'avant : `emporté`, son élan l'emmène et il ne touche pas le ballon plus tôt (sans plafond : c'est le mouvement juste) ; `dernier pas` (28 au plus) ; `frôlé` (4 au plus). Receveur arrêté : aucun autre cas admis. Le second test du fichier (huit directions) admet les mêmes cas sans les compter.

## Série (GitHub, cloud)

| Série | Moteur | Graines | Sondes | Sert à |
|---|---|---|---|---|
| `avant` | `e564b1ac` | 0 à 99 | point204, trace, ligne, alignement, banc, ecran | base de C1 à C3 et C5 |
| `apres` | corrigé | 0 à 99 | les mêmes, plus l101 | C1 à C6, G2 |
| `face` | corrigé | 7 500 à 7 799 | face | G1 |
| `apres-rejeu` | corrigé | 100 à 199 | celles d'`apres` | rejeu des alertes de C5, dérive, ligne 2 |
| `apres-lignes` | corrigé | 0 à 99 | trace, ligne, alignement | lignes 4 et 17, après le défaut d'instrument |
| `rejeu` | corrigé | 0 à 3 | trace seule | déterminisme et sondes neutres ensemble : 4 empreintes sur 4 identiques à celles d'`apres` (fichiers `-empreintes.json`), sur une autre machine |

Outils : `l204_point.py` (relevé), `l204_lire.py` (C1 à C4), `l106_releves.py`, `scripts/porte.py` et `l106_g2.py` tels qu'à la porte 3. Contrôle : `L204-sonde-controle.log`, un match entier de chaque moteur, identique avec et sans `point204` et `trace` ; toutes les sondes de la série ensemble, moteur corrigé, sur 6 minutes de jeu seulement ; `l204_lire.py` exige aussi que la série `avant` redonne les 100 empreintes déjà jouées à la porte 3 (`L106-cand-0-99-trace.json`) : sondes neutres toutes ensemble. Contrôles à l'aveugle : relevé du banc. Contrôle de sonde du 28/12/2026 : `À CORRIGER` (portée de C3, confirmation de C1), corrigé ici ; second passage : `SÉRIE POSSIBLE`. Déjà vu avant la série, graine 300, hors série : 0,933 m en fin de passe avant, 0,144 m corrigé (un match, aucune conclusion). La sonde refuse un match où elle ne calcule pas le point que le moteur vise (`points_etrangers`).

**Défaut d'instrument trouvé à la lecture (28/12/2026)** : dans les séries `avant`, `apres` et leur rejeu, le banc était branché après `trace` et `ligne`. Il rejoue le calcul du bloc une seconde fois sur une copie, et ces deux sondes l'ont compté : **lignes 4 et 17 de la porte 3 faussées, des deux côtés**. Trouvé parce que la ligne 17 sortait à + 24,5 % contre `d26dc1aa` alors que la correction ne la bougeait pas (− 0,6 %). Portée vérifiée champ par champ, même moteur et mêmes 100 matchs que la porte 3 : `banc`, `ecran`, `alignement` et les autres champs de `trace` (dont la ligne 2) et de `ligne` identiques. `l106_releves.py` refuse désormais cet ordre (testé). Lignes 4 et 17 relues sur une série de plus, `apres-lignes` : moteur corrigé, graines 0 à 99, sondes `trace,ligne,alignement` comme à la porte 3 ; mêmes critères (C5, porte 3) ; refusée si ses 100 empreintes ne sont pas celles d'`apres`. En cas de rouge, rejeu sur 100 à 199 par de nouvelles séries (celles d'`apres-rejeu` ont le même défaut). Dans `L204-defense-faussee.log`, première lecture, les lignes 4 et 17 sont nulles, « vert » compris. Contrôle de sonde de cette série : `SÉRIE POSSIBLE` ; il reconnaît ne pas avoir vu l'ordre différent entre le contrôle de 6 minutes et la série. À garder : lancer `controler` avec la liste exacte de la série, dans le même ordre.

## Résultat (28/12/2026, cloud, GitHub) : tous les critères tenus, correctif gardé

| | Avant (`e564b1ac`) | Corrigé | Verdict |
|---|---|---|---|
| C1, erreur en fin de passe | 0,908 m | 0,149 m [0,147 ; 0,151] | tenu (sous 0,43) |
| C1 bis, erreur moyenne | 0,627 m | 0,272 m [0,267 ; 0,277] | tenu (sous 0,45) |
| C2, erreur au départ | 0,563 m | 0,544 m, − 3,5 % [− 6,0 ; − 1,0] | tenu |
| C2, avant la dernière demi-seconde | 0,405 m | 0,325 m, − 19,6 % [− 21,1 ; − 18,2] | tenu |
| C3, passes sans contact du receveur | 13,48 % | 13,44 %, − 0,3 % [− 2,2 ; + 1,6] | tenu, dans sa portée |
| C4, ligne 2, contre `d26dc1aa` | + 8,9 % [+ 7,1 ; + 10,6] | **- 1,4 % [− 3,0 ; + 0,3]** ; graines 100 à 199 : + 7,7 % puis + 0,7 % [− 1,1 ; + 2,5] | tenu |
| C5, batterie | | deux alertes sur 0 à 99 : tirs par équipe + 6,0 % (bande 5,0), face-à-face + 10,2 % (bande 7,5) ; **non confirmées** sur 100 à 199 : + 0,4 % et + 0,3 % | tenu |
| C5, défense, 8 lignes | | aucune hors bande ; ligne 4 − 1,3 %, ligne 17 + 0,8 % (série `apres-lignes`) | tenu |
| C6, dettes | | ballons libres 126,8 (126,2), centraux 413,7 m (422,6), milieux défensifs 669,4 m (694,2) | tenus |
| C6, gardien | | G1 68,9 % [65,2 ; 72,5] (72,3 avant) ; G2 : K1 68,6 % [55,0 ; 80,9], K3 92,1 % [82,4 ; 100] ; G3 tenu | tenus |
| C6, hors-jeu | 4,30 ; 4,03 | 4,01 ; 4,22 par match (entre 3 et 5) | tenu |

- **Porte 3, parties A, B, D, G1, G2 rejouées** : A, 8 lignes contre `d26dc1aa`, 0 rouge (ligne 4 + 1,7 %, ligne 17 − 0,4 %). B, un seul rouge confirmé, **D-82** (pressings suivis d'une récupération, − 21,3 % et − 23,5 % contre la porte 1), que ce ticket ne touche pas (− 0,1 % et − 0,4 % contre le moteur d'avant) ; hors-jeu en alerte sur une seule série. D, G1 et G2 tenues ; contrôle complet « attribut 99 contre 11 » : 2 passés (`L204-attribut-99-11.txt`).
- **Sans seuil** : chemin du point par passe 3,21 → 0,79 m ; sauts de plus de 1 m 0,465 → 0,036 ; partenaires qui entrent ou sortent des 15 m 1,05 → 0,57. Passes en l'air au départ, inchangées par construction (`L167`) : 0,88 → 0,84 m. **Vitesse du receveur au contact 2,50 → 3,29 m/s**, sans que le contrôle en pâtisse (ratés pour 100 passes visées 3,11 → 3,16) : gain en partie gratuit, dette D-128. Passe jouée avant le receveur : adversaire 10,32 → 10,20 %, partenaire 2,49 → 2,53 %, personne 0,68 → 0,70 %.
- **À jeu inchangé** : le point corrigé est plus juste en moyenne (0,35 contre 0,63 m) et en fin de passe (0,17 contre 0,91), **moins juste au départ** (0,68 contre 0,56) ; dans son propre jeu, il ne l'est plus (0,54). Le receveur obéit au point : une partie du gain vient de là.
- **Écran** (`ECRAN-01`), contre le moteur d'avant : course inutile après une passe 1 498 → 1 488 m, attaquant laissé seul 20,1 → 19,8 % : dans la bande. **Passes arrivées : baisse établie, sous la bande**, 1 086,9 → 1 070,4 par match, − 16,5 [− 28,1 ; − 5,0], soit − 1,5 % (bande 5 %) ; surtout du volume : les passes suivies baissent aussi, 1 305 → 1 290, et leur rapport passe de 83,3 à 83,0 %. **Volumes, les 200 matchs réunis (témoins, calcul fait après coup ; `L204-volumes.log`)** : tirs par équipe 17,7 → 18,3, + 3,1 % [+ 0,4 ; + 5,9] ; face-à-face 14,9 → 15,7, + 5,1 % [+ 0,1 ; + 10,2] ; buts 6,21 → 5,93, − 4,6 % [− 12,5 ; + 3,3]. Une petite hausse des tirs et des face-à-face est donc probable, sous la bande : à relire à la porte 4. Sur les 300 matchs du gardien : tirs + 1,9 % [− 0,5 ; + 4,4], face-à-face 14,97 → 15,39.
- **Validité** : série `avant` aux 100 mêmes empreintes que la porte 3 ; 4 empreintes sur 4 retrouvées dans `rejeu`, sur une autre machine ; `points_etrangers` nul sur les 300 matchs lus. Deux lots bloqués au téléchargement du code, relancés, sans effet.
- **Ce qui reste incertain** : la petite perte du test (3 perdues, 4 gagnées sur 4 997) n'est ni confirmée ni démentie (portée de C3). Relevés : `L204-lecture.log`, `L204-ligne2.log` (relu par `l204_ligne2.py` sur `L204-0-99-trace.json` et `L204-100-199-trace.json`, base de la garde de la phase 4), `L204-batterie.log`, `L204-batterie-rejeu.log`, `L204-porte-3.log`, `L204-defense.log`, `L204-derive.log`, `L204-gardes.log`, `L204-g2.log`, `L204-face-300.log`, `L204-ecran.log`.
- **Suite de tests** (cloud, 26 min 43) : 5 469 passés et un échec attendu, la série courante des gardes ; il passe avec la nouvelle série, deux tests ajoutés depuis (ordre du banc, sortie du gardien), fichiers touchés rejoués, moteur inchangé : **5 472 passés, 0 ignoré**. Trois tests appuyés sur une scène précise ont une nouvelle scène (`test_faux_effet_connu_ecarte`, sonde des figés, sonde de la ligne).
- **À l'œil** : le receveur qui reste lancé vers le ballon au lieu de s'ajuster au dernier moment ; un défenseur qui garde son receveur pendant la passe.

## Décisions de Fred

- **DEC-326 (niveau 2, appliquée)** : un seul calcul du premier contact ; premier vol laissé au `L167` ; justesse lue dans le propre jeu de chaque moteur ; + 5 % lu sur la moyenne.

**Blocked by :** `L203`. **Bloque :** l'ouverture de la phase 4.

## Estimation

Analyse 25 min, développement 45 min, tests 40 min, vérifications et clôture 70 min : **3 h**. Confiance : moyenne. Machine à part : environ 3 h de séries sur GitHub, suite complète 25 min.

**Réel** : environ 3 h 25 (+ 14 %), déduit de l'horloge : test révisé après constat et ordre des sondes à reprendre. Machine : séries environ 1 h 25, deux suites de 27 min.

## Comments

- 28/12/2026, repris des revues du `L203`, à faire ici : écrire la puissance avant la série et dire si le + 5 % se lit sur la moyenne ou sur l'intervalle ; la justesse au départ de la passe (0,59 m) ne doit pas se dégrader ; il restait + 3,0 % sans groupe désigné, ne pas attendre un retour complet. Outil : tester le contenu des variantes de `l203_lecteurs.py` ; sa garde vérifie qu'un nom existe, pas que la fonction le lit : si `meeting_point` ne lit plus `_in_reach_by`, la loi « ancienne » deviendrait en silence la loi corrigée.
- 28/12/2026, contrôle qualité, passage 1 : REFUSÉ. (1) La scène à 1,0 m du `L195` avait été retirée sans le dire ; (2) test annoncé de la sortie du gardien absent. Corrigé : scène remise, cause trouvée (frôlement, 4 départs sur 1 320), test écrit.
- 28/12/2026, contrôle qualité, passage 2 : VALIDÉ. Remarques : cas `emporté` sans plafond, second test du `L195` sans plafond, joueur non désigné sur un ballon déjà retombé non testé.
- 28/12/2026, expert, passage 1 : APPROVED_WITH_RESERVATIONS, empreinte `a6a5f2c8`. Trois réserves, toutes corrigées avant le commit : A1 (fond) relevés de référence de la ligne 2 non archivés → `L204-0-99-trace.json`, `L204-100-199-trace.json`, `l204_ligne2.py` et `L204-ligne2.log`, qui redonnent 2,493 et 2,533 ; A2 (rédaction) baisse des passes arrivées écrite au résultat ; A3 (rédaction) assouplissement du test du `L195` décrit. Facultatifs A4 et A5 repris (tableau des séries, D-129).
- 28/12/2026, clôture VALIDÉ. Réserves acceptées sous la délégation du propriétaire (DEC-312 : « Je valide automatiquement les avis d'experts donc ne me sollicite pas »).
