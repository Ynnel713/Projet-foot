# L100e: Face-à-face : le duel avec le gardien

**Lot créé le 27/12/2026**, à la clôture du `L100c` (réserve A2 de l'expert), sur décision du propriétaire : « Oui, fais le duel avec le gardien avant la porte 3 » (DEC-311). Phase 3, avant le `L106`.

**Status:** livré (28/12/2026), validé expert + QC ; loi codée puis retirée, clos sans code gardé (DEC-316)

**Blocked by:** `L100c`. **Bloque :** plus rien ; le `L106` attend la réponse du propriétaire (DEC-316).

**À l'écran :** seul face au gardien, l'attaquant peut l'éliminer d'un dribble ou d'une feinte ; il tient compte du plongeon dans ses pieds avant d'avancer.

**Constat (code du 27/12/2026) :**
- `duel.take_on_defender` ne retient que les adversaires de champ : aucun geste contre le gardien ;
- le porteur évalue sa course et son entrée dans le but (`decision.goal_entry`) sans le plongeon que `match._dive_contact` lui oppose ensuite (dette D-110).

**Piste de Fred (27/12/2026, niveau 3) :** un seul duel, dont le plongeon est l'issue ; aucun second tirage ; le prix du plongeon entre dans l'évaluation du porteur par la même loi que son exécution.

## Avant tout code

1. Base mesurée, jeu inchangé : décisions du porteur près du gardien, part où le prix du plongeon changerait son choix, situations où un geste serait possible. Seuils écrits avant la série, contrôle de sonde.
2. Suites écrites d'avance : **positif**, contrat du correctif ; **négatif** (cas trop rares), dette avec porteur et retour au propriétaire ; **ambigu**, série étendue une fois.
3. Attributs : Dribbling et One on Ones décident déjà du plongeon ; Agility et Flair pour la feinte à vérifier dans `docs/CARTE_ATTRIBUTS_V2.md` (double comptage).
4. Critères repris du `L100c` (09/12/2026), à chiffrer au contrat. Scène : angle fermé et coéquipier démarqué, passe ou feinte préférées au tir ; angle ouvert, tir ; coéquipier devant, latéral ou derrière, les trois passes possibles. En match : les 8 métriques du `L106`, passes en retrait, latérales et en avant toutes non nulles.
5. Avis de Fred sur la loi, puis accord du propriétaire ; toute constante lui est soumise.

**Classification :** systémique (choix du porteur et issue du face-à-face). **Critère d'arrêt :** chiffré au contrat, avant la série ; un critère de comportement manqué : retrait.

**Hors de ce lot :** fixer le gardien et frapper tôt (phase 4, après diagnostic, à soumettre) ; lob (`L100d`) ; faute du gardien (`L100a2`).

## Délégation du propriétaire (27/12/2026, DEC-312)

« Finis ce ticket puis enchaîne automatiquement avec les tickets suivant. Je valide automatiquement les recommandations des experts donc enchaine sans me solliciter jusqu'à indication contraire ». Les questions de Fred prévues « au propriétaire » sont donc tranchées selon ses recommandations, chiffres en main, et rapportées à la clôture.

## Analyse avant tout code (27/12/2026, moteur `e4d0bf4948f0d48e`)

- **Il croit la voie fermée** : `decision.free_point` et `goal_entry` comptent le gardien comme un coureur de plus. Éliminer le gardien n'a donc aucune valeur aux yeux du porteur ; il y va « quand même au duel, sans gain ».
- **Il ignore le plongeon** quand il conduit à portée du gardien (D-110).
- **Gardien au sol, voie encore fermée** (Fred) : `decision.arrival_s` ignore le temps au sol ; seul le tir le lit.

### Loi candidate (Fred, niveau 3 : à soumettre au propriétaire après la série)

- **Loi 2, duel** : dans chaque direction, le meilleur entre s'arrêter avant le gardien, comme aujourd'hui avec le prix du plongeon, et passer : perdu avec la chance q du plongeon (One on Ones contre Dribbling, même fonction qu'à l'exécution) ; sinon le gardien est au sol (`gardien.ground_time_s`) et la conduite vaut ce qu'elle atteint, but compris. Aucun tirage, aucune constante, aucune action de plus.
- **Rejetés** : loi 1 seule, prix sans gain (il fuirait le gardien) ; geste distinct (second tirage, seconde couche) ; baisser 0,50, plafonner les tentatives ou ajouter une marge (rustines).
- **Attributs** : Agility écartée (déjà dans le plongeon et le temps au sol) ; Flair par le contexte existant « goût du risque », en variante d'ombre seulement ; Dribbling : cumul à mesurer.
- **Calcul hors match** (`mesures/l100e_controle.py`), seul à 9 m, gardien à 5 m de sa ligne, notes 70 : tout droit 0,17 aujourd'hui, 0,48 avec la loi 2. Risque : tentatives trop fréquentes.

### Diagnostic : protocole et seuils, écrits avant l'essai et la série (27/12/2026)

*Révisé après l'essai de 4 matchs, avant toute série : là où il diffère, le « Protocole révisé » ci-dessous fait foi.*

- **Classification** (si correctif) : systémique ; fusion après la porte 3, sur GO du propriétaire.
- **Effet attendu à l'écran** : l'attaquant passe le gardien, ou renonce à avancer dans ses pieds. Indicateur direct : possessions où il irait au contact du gardien (Q2).
- **Série** : jeu inchangé, 300 matchs, graines 6 500 à 6 799 (neuves), GitHub. Sonde `mesures/l100e_sonde.py`, cas à la main `mesures/l100e_controle.py`. Intervalles à 95 % par tirage des matchs (4 000). Essai : 4 matchs, graines 9 304 à 9 307, exclus.
- **Valide seulement si** : 8 empreintes sur 8 égales avec et sans sonde ; valeur des conduites égale à celle du moteur (écart sous 1e-9) ; ombre de la loi actuelle égale au jeu à 0,01 près (choix au contact, tirs), valeur centrale. Contact prévu contre plongeons réels : affiché avec son intervalle ; moins de la moitié des plongeons réels prévus : la portée de la sonde est fausse, sonde refusée.
- **Dénominateur de Q1 et Q2** : le match ; au plus un cas par possession, avec un compte haut (décisions indépendantes) et un compte bas (la plus grande part de la possession). Un verdict ne vaut que si les deux le donnent ; sinon ambigu.
- **Q1, prix du plongeon** : possessions où il changerait au moins un choix. Tout au-dessus de 0,5 par match : positif ; tout sous 0,2 : négatif ; sinon ambigu.
- **Q2, éliminer le gardien** : possessions où il irait au contact alors qu'il ne le ferait pas aujourd'hui. Tout au-dessus de 0,2 : positif ; tout sous 0,05 : négatif ; sinon ambigu. Le seuil provisoire de 1,0 de Fred est remplacé par le plafond de M1, ci-dessous.
- **Trop fréquent, avec un repère réel** (M1, si le propriétaire autorise le téléchargement) : possessions au contact sous la loi 2 pour un tir seul face au gardien, bas de l'intervalle au-dessus de 2 fois le haut du même rapport au réel. Il remplace alors le seuil de 1,0. Plafond de refus, jamais une cible.
- **M2, suite d'un plongeon raté** : chance de marquer prévue moins buts de son équipe dans les 3 s, quand la loi prévoit l'entrée dans le but. Tout au-dessus de 0,10 : manqué ; tout en dessous : tenu ; sinon ambigu.
- **Dribbling, 60 à 85** : buts balle au pied en plus, part due au choix contre part due à la réussite. Si le choix n'est pas établi plus petit : propriétaire.

| Résultat | Suite |
|---|---|
| Q1 et Q2 positifs, pas trop fréquent | contrat de la loi 2, soumis au propriétaire |
| Q1 positif, Q2 négatif | propriétaire : loi 1 seule, ou dette |
| Trop fréquent | aucun code ; cause cherchée (suite du plongeon raté, puis retour des défenseurs, puis valeur du tir) ; propriétaire |
| Q1 négatif, Q2 positif | loi 2 soumise au propriétaire, D-110 dite rare |
| Les deux négatifs | D-110 gardée avec sa fréquence ; propriétaire |
| Ambigu | propriétaire, sans seconde série (protocole révisé) |

- **Limites déclarées** : gardien immobile et ballon au pied dans le calcul du contact ; le jeu ne réagit pas aux choix changés ; premières touches et coups francs hors du relevé ; entrée dans le but vue à 10 m ou moins seulement, et tir dans le but vide après l'élimination non compté (Q2 lue aussi de chaque côté de 10 m).
- Seuils de lecture de Fred, pas des repères réels. Repère réel de la fréquence du dribble contre le gardien : non trouvé dans les publications.

### M1, repère réel : règle de comptage, écrite avant le téléchargement des événements (27/12/2026)

- **Accord du propriétaire** (27/12/2026) : « oui, télécharge les données StatsBomb ». Ligue 1 2015/16, 377 matchs, 1,14 Go, `data/externe/statsbomb` (hors git). Script `mesures/l100e_statsbomb.py`.
- **Duel balle au pied avec le gardien (T)** : gardien qui prend ou tente de prendre le ballon dans les pieds (« Smother », toute issue), ou gardien dribblé (« Dribbled Past ») ; au plus un par possession et par gardien. Tout « Smother » n'est pas une tentative de dribble : T est un **majorant**, ce qui convient à un plafond de refus.
- **Gagné par le gardien** : « Smother » dont l'issue n'est pas « Lost » ; dribblé : perdu.
- **Tir seul face au gardien** : `shooting.one_on_one`, sur la photo des joueurs au tir (hors penalty et coup franc direct) ; à côté, le drapeau « one_on_one » de StatsBomb.
- **R = T / tirs seul face au gardien**, intervalle à 95 % par tirage des matchs. « Trop fréquent » : bas de l'intervalle du moteur, loi 2, au-dessus de 2 fois le haut de R. T par match est affiché à côté des plongeons du moteur, sans verdict.

**Résultat (27/12/2026, `L100e-statsbomb.log`, 377 matchs)**

| Mesure | Réel [95 %] | Moteur |
|---|---|---|
| T, duels balle au pied avec le gardien, par match | 0,186 [0,143 ; 0,231] (70 cas) | 3,62 plongeons (`L100a1`, 200 matchs) |
| Gagnés par le gardien | 31 % [21 ; 43] (22 sur 70) ; **51 % (36 sur 70)** en comptant gagnés les 14 « Lost In Play / Lost Out » (ballon touché, puis repris ou sorti), ce que le moteur appelle « repoussé » | environ 50 % |
| Tirs seul face au gardien, par match | 1,67 [1,53 ; 1,81] | 2,1 (`L100b`) |
| Marqués | 29 % [25,5 ; 32,7] | 24 % (`L100b`) |
| R | 0,111 [0,085 ; 0,139] | environ 1,7 (3,62 / 2,1), à mesurer dans la série |

- **Plafond de refus** : 2 x 0,139 = **0,278** contact pour un tir seul face au gardien. Il remplace le seuil provisoire de 1,0, comme écrit avant la mesure.
- **Le moteur d'aujourd'hui, jeu inchangé, semble déjà très au-dessus** : environ 3,6 plongeons par match contre 0,2 au réel. La loi 2 n'en serait pas la cause ; à confirmer dans la série (ligne « plongeons joués aujourd'hui »).
- **Lecture après coup** (`l100e_statsbomb_sensibilite.py`, écrite une fois R lu) : compte large, avec toute sortie, récupération ou tacle du gardien sur un ballon au pied à 3 m et 1,5 s au plus : 0,252 par match [0,202 ; 0,305]. T n'est donc pas un majorant strict, contrairement à la règle écrite, mais l'écart avec le moteur reste d'un facteur 14.
- **Limites** : codage humain de StatsBomb, un seul championnat et une seule saison ; un duel où le gardien n'a rien touché et n'a pas été dribblé n'y figure pas.

### Essai de la sonde : la question change (27/12/2026, série de 300 matchs non lancée)

- **Essai** (4 matchs, graines 9 304 à 9 307, cloud, sans verdict) : empreintes égales, valeurs du moteur retrouvées ; mais **sonde refusée par sa propre règle** : aucun des plongeons qui suivent une conduite n'est prévu. Cause lue sur les cas : le gardien est supposé immobile, alors qu'il s'avance (5,8 m puis 1,7 m).
- **D'où viennent les plongeons** (`l100e_plongeons.py`, même essai, 17 plongeons, 4,25 par match) :
  - **14 sur 17 pendant le contrôle du ballon** (`ball.receiving`), avant toute nouvelle décision de l'attaquant : ni la loi 1 ni la loi 2 n'agirait ;
  - 3 sur 17 après une décision de conduite (0,75 par match), seul terrain des lois 1 et 2 ;
  - 7 des 14 : le gardien est à 1,6 m ou moins quand l'attaquant prend le ballon ; dont des passes ou relances du gardien interceptées à côté de lui ;
  - d'autres : l'attaquant prend le ballon à 2 à 8,5 m du gardien et reste « en contrôle » 1,1 à 2,4 s, jusqu'à 4,7 m du but, sans pouvoir tirer ; trois avaient choisi le tir de première et ont dû contrôler (`one_touch` : seule une passe se joue de première).
- **Limite** : 17 cas, 4 matchs. Description, pas une preuve.
- **Comparaison au réel corrigée** : T (0,186) ne compte que le ballon au pied. En ajoutant toute réception à 3 m du gardien et 1,5 s au plus : 0,854 par match [0,756 ; 0,958] (322 cas) ; mais 216 des 227 cas ajoutés sont des réceptions **manquées** (l'attaquant n'a jamais eu le ballon ; relecture du contrôleur de sonde). C'est une borne extrême, pas un repère : un ballon vraiment pris est déjà dans le compte large (0,252 ; 0,263 avec les 4 réceptions réussies). Le rapport moteur sur réel est donc d'environ 11 à 14 (2,9 à 3,6 plongeons). **Le plafond de 0,278 n'est comparable qu'aux plongeons sur conduite**, pas au total.

- **Part gagnée, correction de Fred** : 31 % n'est pas comparable aux 50 % du moteur (voir le tableau) ; à définition égale, aucun écart visible. Lecture après coup.

### Protocole révisé (Fred, second avis, 27/12/2026 ; écrit avant la série, après l'essai de 4 matchs)

- **Ce que devient le ticket** : la loi 2 est gardée pour la seule conduite décidée. Le contrôle sans choix près du gardien relève de la dette D-105 (porteur proposé par Fred : `L27`, phase 4 ; `docs/DETTES.md` propose encore le `L100c`, livré : à trancher par le propriétaire), le tir de première du `L30` (phase 4). Rejetés comme rustines : interdire le plongeon pendant le contrôle, raccourcir le contrôle près du but.
- **Série unique** : 300 matchs, jeu inchangé, graines 6 500 à 6 799, GitHub. Sonde `l100e_sonde.py`, deux parties à validité séparée. Résultat ambigu : propriétaire, sans seconde série (remplace l'extension prévue).
- **Contact prévu avec un gardien qui bouge** : place et allure que le moteur lui donne, pas à pas ; ballon poussé devant le porteur. Son erreur de placement future et la ligne de sa défense sont ignorées.
- **Validité générale** : 8 empreintes sur 8 égales ; écart de valeur sous 1e-9 ; **chaque choix du match refait avec les tirages mêmes du moteur : tous retrouvés, sans exception** (contrôle exact). Il remplace la comparaison « ombre moins jeu », bruitée : elle avait refusé la sonde à l'essai 1 (part de tirs 0,059 [0,003 ; 0,148], règle « 0 dans l'intervalle ») et à l'essai 2 (0,039 [- 0,010 ; 0,090], règle « centre à 0,03 au plus », 68 décisions) ; elle reste affichée pour information.
- **Validité de la partie loi 2** (valeur centrale) : la moitié au moins des plongeons de classe D prévus à la décision, et la moitié au moins des contacts prévus dans les 0,5 s suivis d'un plongeon. Sinon Q1, Q2, fréquence et suite ne se lisent pas : propriétaire.
- **Classes**, premier plongeon de chaque possession ; seconds plongeons, rotations et autres à part. Limite de 0,5 s : `DECISION_INTERVAL_S`.

| Classe | Repère réel (StatsBomb, par match) | Lecture (intervalle entier) |
|---|---|---|
| A, contrôle tenu plus de 0,5 s (approximation de D-105 : tout plongeon pendant un contrôle long, même si c'est le gardien qui vient) | aucun propre | au-dessus de 0,305 : excès en contrôle ; en dessous : dette inchangée ; sinon rapportée |
| A / (A + B + D) | | au-dessus de 50 % : cause principale ; en dessous : non ; sinon non tranché |
| A, part qui avait choisi le tir de première | | au-dessus de 50 % : porteur `L30` ; en dessous : `L27` ; sinon les deux |
| B, ballon tenu 0,5 s au plus | aucun propre | rapportée, sans verdict |
| D, conduite décidée | T : 0,186 [0,143 ; 0,231] | terrain de la loi 2 |
| A + D, ballon au pied | compte large : 0,252 [0,202 ; 0,305] | au-dessus de 0,305 : excès établi |
| A + B + D, tout ballon vraiment pris | 0,263 ; haut 0,305 ; borne extrême 0,958 | au-dessus de 0,305 : excès établi ; au-dessus de 0,958 : quel que soit le classement |

- **Q1, Q2, Dribbling 60 à 85** : seuils inchangés. Q2 compte aussi la même direction, arrêtée avant le gardien aujourd'hui et passée en force sous la loi 2.
- **M2 : description, sans verdict** (retirée du tableau des suites) : le jeu actuel garde la voie fermée après un plongeon raté, l'écart mesurerait surtout l'absence de la loi 2. Vérification après le code (critère d'arrêt 1).
- **Refus de la loi 2** : au-dessus du plafond de 0,278 aux deux comptes **et** pas **établi** moins de contacts choisis que la loi actuelle (l'intervalle de la différence touche ou dépasse 0).
- **Puissance attendue** : A à ± 0,13, D à ± 0,10 par match (Fred). Projection depuis l'essai 1 (contrôleur) : Q1 vers 0,33 à 0,43 ± 0,06, Q2 vers 0,07 ± 0,015 : « ambigu » semblait alors l'issue la plus probable. Projection depuis l'essai 2, avec la prévision corrigée : Q1 = 1,16 [0,78 ; 1,49], Q2 = 0,022 [0 ; 0,066] : **« Q1 positif, Q2 négatif » devient l'issue la plus probable** (ligne « loi 1 seule, ou dette »). Seuils inchangés.
- **Si ambigu**, question au propriétaire, chiffres en main : coder la loi 2 en sachant que la scène restera rare (moins d'une fois par match), ou la laisser en dette (D-110) avec sa fréquence.
- **Limites** : le moteur compte la tenue de balle d'un joueur, StatsBomb la possession de l'équipe (léger biais vers l'excès) ; la fréquence compare des contacts choisis à des duels joués (biais vers « trop fréquent »).
- **Contrôle de sonde** (DEC-260, 27/12/2026), premier passage : `À CORRIGER`, cinq points (repère de B, libellé de A, M2, compte de Q2, puissance et refus à écrire), tous corrigés ici. Deuxième passage : un seul défaut, la sonde confondait deux passes vers le même joueur (4 choix sur 535 scènes tirées au hasard) ; expression du contrôleur appliquée telle quelle (0 échec sur 1 218 choix), cas ajouté à `l100e_controle.py` : série possible sans troisième passage. Le contrôle exact prouve la loi actuelle ; il ne prouve ni les lois 1 et 2, ni la prévision du contact, jugée sur les plongeons D.
- **Essai technique 1** (10 matchs, graines 9 308 à 9 317, exclus, `L100e-essai2.log`) : 8 empreintes sur 8 égales ; 2 contacts prévus, 2 plongeons ; mais 2 plongeons D prévus sur 6. Les 4 manqués, rejoués pas à pas : la prévision s'arrêtait au bout de la course annoncée (2 m, 0,2 s), alors qu'il ne redécide qu'à 0,5 s, et elle le lançait d'emblée à pleine allure. Corrigé avec les règles du moteur (`movement.step`, `DECISION_INTERVAL_S`), sans constante : les 4 sont prévus à 0,1 s près. L'ombre reprend aussi l'erreur réelle du joueur sur chaque direction, gardée pendant sa possession (tirée à neuf, elle faussait la part de tirs).
- **Essai technique 2** : 10 matchs neufs, graines 9 318 à 9 327, exclus : confirmer la prévision hors des cas qui ont servi à la corriger. Seules les lignes de validité comptent. Moins de la moitié : série non lancée, propriétaire. **Résultat** (`L100e-essai3.log`, relu avec la lecture corrigée) : 8 empreintes sur 8 ; **7 plongeons D prévus sur 9** ; 7 contacts prévus sur 10 suivis d'un plongeon ; partie loi 2 lisible. Contrôle exact ajouté ensuite et vérifié sur 4 de ces matchs (9 318, 9 321, 9 323, 9 327) : 34 choix refaits sur 34, mêmes empreintes, mêmes plongeons.

### Résultats du diagnostic (300 matchs, cloud GitHub, 27/12/2026 ; `L100e-diag.log`, `L100e-diag.json`)

- **Valide** : 8 empreintes sur 8 ; 1 674 choix refaits sur 1 674 ; plongeons D prévus 210 sur 271 ; contacts prévus suivis d'un plongeon 242 sur 330. Égalité GitHub / poste : 4 matchs sur 4 (9 318 à 9 321), empreintes et plongeons.

| Mesure, par match | Valeur | Lecture écrite avant |
|---|---|---|
| A, contrôle de plus de 0,5 s | 1,30 [1,16 ; 1,45] | excès en contrôle ; 45 % [42 ; 49] des premiers plongeons : pas la cause principale ; porteur `L27` |
| B, ballon à peine pris | 0,67 [0,58 ; 0,76] | rapportée ; 64 % après un ballon perdu par l'équipe du gardien |
| D, conduite décidée | 0,90 [0,79 ; 1,02] | réel 0,19 |
| A + D ; A + B + D | 2,21 ; 2,87 [2,65 ; 3,09] | excès établi, quel que soit le classement (borne extrême du réel : 0,96) |
| Q1, prix du plongeon | 1,06 à 1,08 [0,96 ; 1,19] | **positif** |
| Q2, éliminer le gardien | 0,16 [0,12 ; 0,21] | **ambigu** (seuils 0,05 et 0,2) |
| Choix au contact, seul face au gardien | 0,56 aujourd'hui, 0,23 [0,19 ; 0,27] avec la loi 2 | sous le plafond de 0,278 ; moins qu'aujourd'hui : loi 2 **non refusée** (réel : duels joués 0,11) |
| Dribbling 85 moins 60, part due au choix moins part due à la réussite | + 0,022 [- 0,000 ; 0,044] | propriétaire (délégation : Fred) |

- Avec la loi 2, choix au contact près du gardien : 22 % → 9 % ; Dribbling 60 et 85 : 5 % et 12 % ; One on Ones 60 et 85 : 12 % et 4 %. Tirs inchangés (- 0,01 par match). Avec la loi 1 : 4 %.

## Contrat du correctif (27/12/2026, avant le code ; Fred, niveau 3, délégation DEC-312 ; DEC-313)

- **Classification** : systémique ; fusion après la porte 3, sur GO du propriétaire. **Critère d'arrêt** : tableau ci-dessous.
- **À dire à la clôture** : la règle écrite rendait « ambigu : propriétaire » sur Q2 ; Fred, auteur de la loi et des seuils, recommande de coder ; appliqué sous la délégation DEC-312.
- **Correction de lecture** : 0,56, 0,23 et 0,11 sont rapportés à un tir seul face au gardien. Par match, les possessions avec un choix au contact passent de 1,08 à 0,445.
- **Loi** : la loi 2 telle que mesurée. Par direction, le meilleur entre s'arrêter avant le gardien, prix du plongeon compris, et passer : perdu avec la chance du plongeon ; sinon le gardien est au sol et la conduite vaut ce qu'elle atteint, but compris. Contournements et crochets : prix seulement. Même loi pour la première touche et la tête. Aucun goût du risque ajouté.
- **Une seule loi** : `gardien.dive_win_probability` et `gardien.dive_reaches`, lues par la décision et par `match._keeper_dive` / `_dive_contact` ; place et allure du gardien partagées avec `cerveau`. Prévision du contact pas à pas dans `gardien.py`.
- **Gardien au sol** : `decision.arrival_s` lit `down_s` (temps au sol ajouté, élan nul) ; transmis pour le gardien et à `dribble_options` seulement.
- **Deux étapes** : extraction seule, empreintes de match identiques ; puis la loi, comparée à la sonde sur 10 matchs (égalité à 1e-9, chaque écart expliqué ; plus de 1 % de directions différentes : arrêt).
- **Attributs** : Dribbling lu au choix et à l'issue, par la même fonction, comme au contournement ; One on Ones de même ; aucune autre lecture. Effet cumulé (choix × 2,5, réussite × 1,9 entre 60 et 85) relu à la porte 4 (`ATT-02c`).
- **Constantes produit** : aucune. Pas de calcul (0,1 s, égal à `match.TICK_SECONDS`) et borne de sécurité (10 s, jamais atteinte), vérifiés par test.
- **Interdits** (Fred) : baisser 0,50, plafonner les tentatives, ajouter une marge, retoucher la loi après la série, compter le tir dans le but vide (non mesuré).

### Critères d'arrêt après le code (Fred, révisés le 27/12/2026 avant le code)

300 matchs avant, 300 après, mêmes graines neuves (6 800 à 7 099), GitHub, intervalles à 95 % par tirage des matchs. **Un critère 1 à 5 manqué : retrait, sans seconde version.**

| # | Mesure | Manqué si | Attendu, puissance |
|---|---|---|---|
| 1a | Part de plongeons gagnés moins q moyen, tous les plongeons | écart central au-dessus de 0,05, dans un sens ou dans l'autre (28/12) | environ 800 cas, ± 0,035 |
| 1b | Plongeons D prévus ; contacts prévus à 0,5 s suivis d'un plongeon | l'une des deux parts sous 50 % | environ 100 cas chacune, ± 0,09 |
| 1c | Entrée dans le but prévue moins buts observés en 3 s | intervalle entier au-dessus de + 0,10 | sous 30 cas : rapporté, sans verdict |
| 2a | Possessions avec un choix au contact, après moins avant | baisse non établie | 1,08 → 0,445 par match |
| 2b | Les mêmes, pour un tir seul face au gardien | intervalle entier au-dessus de 0,278 | 0,23 ± 0,04 |
| 2c | Éliminations choisies : possession où il choisit de passer le gardien, contact prévu, alors que la loi d'avant, mêmes tirages, n'y allait pas | borne basse à 0,05 par match ou moins | 0,16 ± 0,05 |
| 3 | Choix au contact, rejoués : Dribbling 85 moins 60 ; One on Ones 85 moins 60 | l'un des intervalles pas entièrement du bon côté de 0 (au-dessus ; en dessous) | + 7 et − 8 points |
| 4 | Possessions « y va, renonce, y retourne », par match | hausse établie | base 0,020 par match [0,007 ; 0,037] (300 matchs du diagnostic, avec l'ancien compte, sans les choix loin du gardien) ; écart détectable environ 0,03 : « tenu » veut dire « pas de forte hausse » |
| 5 | Après un plongeon raté, toutes classes : possessions finies par un tir ou une entrée | baisse établie | environ 400 cas, ± 0,07 ; classe D seule rapportée |
| 6 | Buts, tirs, batterie, `ECRAN-01`, gardes des dettes (graines 0 à 99) | hors bande : alerte, rejeu 100 à 199, propriétaire ; buts entièrement au-dessus de + 1,0 : arrêt et diagnostic ; une issue de plongeon au-dessus de 80 % : arrêt | |

Rapportés sans verdict : classes A et B, part du choix contre part de la réussite, premières touches changées, temps de calcul.

Scènes : angle fermé et partenaire démarqué, passe ou élimination préférée au tir ; angle ouvert, tir ; coéquipier devant, latéral ou derrière, les trois passes possibles ; gardien au sol, il finit ; défenseur qui revient, il y va moins ; fort dribbleur contre faible gardien, il y va ; l'inverse, il n'y va pas.

### Vérifications avant la série (28/12/2026, cloud)

- **Extraction seule** : 4 matchs identiques sur 4 (graines 9318 à 9321).
- **Loi codée contre loi mesurée**, 10 matchs (9318 à 9327), 2 946 calculs, 14 730 directions : meilleure direction différente 0 (arrêt au-dessus de 1 %) ; valeurs différentes 18 (0,12 %), en 6 situations, toutes expliquées : 1, contact compté par la sonde au-delà de la ligne, ballon déjà dans le but (le moteur ne le compte pas) ; 5, gardien au sol tout près : le moteur vérifie chaque pas du chemin, comme pour tout adversaire, la sonde seulement son bout.
- **Temps de calcul** : conduites 3 s par match, environ 2 % d'un match.
- **Critère 5, règle de comptage écrite avant la série** : possession de l'équipe ; « finie par un tir ou une entrée » = son équipe tire ou marque avant une perte, une touche longue prise par l'adversaire, un geste de l'adversaire (passe, tir, dégagement), un plongeon gagné, un hors-jeu, une faute ou une remise.
- **Critère 4** : au contact, puis sans contact, puis au contact, choix joués de la même possession ; tous ses choix comptent, même loin du gardien.

- **Contrôle de sonde, premier passage (28/12/2026) : À CORRIGER**, cœur de la mesure jugé sain ; six points, tous appliqués avant la série :
  1. 1c : verdict rendu à partir de 30 cas (il était toujours « rapporté »).
  2. Validité, amendement écrit après avoir vu l'essai de 4 matchs (3 valeurs différentes sur 375, sonde refusée à 1e-9) : ancien moteur, aucun écart ; nouveau moteur, 1 % au plus de **meilleures directions** différentes, comme au contrat. Les valeurs différentes sont affichées seulement : leurs six situations sont expliquées ci-dessus. Sonde refusée : série non lue, sonde corrigée, série archivée ; ce n'est pas un retrait.
  3. Critère 4 : les choix sans aucun contact possible, non relevés, comptent aussi.
  4. Critère 4 : base et puissance ajoutées au tableau.
  5. 1a : les deux sens.
  6. Buts : l'arrêt « + 1,0 » se lit sur les 300 matchs (6 800 à 7 099) ; la batterie, l'effet écran et les gardes sur les graines 0 à 99.
- **Limite** : « contact joué » et « passe » se lisent sur les valeurs réelles, alors qu'il choisit sur ce qu'il perçoit ; 5 et 3 désaccords sur 500 scènes tirées au hasard, sans biais visible (contrôleur).
- **Contrôle du lecteur** : relevés fabriqués, un défaut à la fois ; chaque critère est manqué seul (`l100e_apres_controle.py`).

### Garde permanente en échec : deux mesures avant la série (Fred, niveau 3, 28/12/2026 ; DEC-314)

- **Constat** (suite complète, 28/12/2026, cloud, 25 min 55 : 5 364 passés, 5 échecs) : `test_alone_at_eight_metres_he_shoots` échoue. À 8 m dans l'axe, notes neutres, gardien à 1 m de sa ligne : tir 0,401, conduite 0,489. La scène « angle ouvert, tir » du contrat n'est donc **pas tenue à notes égales** : mon test ne la tient qu'avec Dribbling 50 contre One on Ones 80. Le test de Decisions (`test_high_decisions_picks_best_option_more_often_than_low`, 0,907 pour 0,95) échoue pour la même raison. Trois échecs de forme : carte des attributs (Pace, `gardien.dive_ahead`), garde des dettes (série à rejouer), scène du journal (portée du gardien neutralisée dans un seul module).
- **Fred, auteur de la loi, ne réécrit pas la garde sur son seul avis.** Les deux tests restent rouges jusqu'au résultat. Règles écrites avant les mesures :
  - **M1, la loi dit-elle vrai dans cette scène ?** Porteur arrêté à 8 m dans l'axe, notes neutres, gardien à 1 m puis 2 m de sa ligne ; premier choix forcé, puis jeu libre 4 s ; mêmes 1 000 graines par bras : (a) tir ; (b) conduite droit au but ; (c) comme (b), sans choc avec le gardien au sol. **Manqué si**, à l'une des deux places, la chance prévue moins les buts en (b) a son intervalle à 95 % entier au-dessus de + 0,10, ou si les buts (b) moins (a) ont le leur entier sous 0.
  - **M2, va-t-il trop souvent au duel, seul et à 10 m du but ou moins ?** Moteur (`L100e-diag.json`) : possessions au contact sur possessions avec un tir, loi 2, compte haut et compte bas. Réel (StatsBomb) : duels balle au pied à 10 m ou moins sur tirs seul face au gardien à 10 m ou moins, hors première touche et tête. **Refus si** le bas de l'intervalle du moteur dépasse 2 fois le haut du réel aux deux comptes, et si aucune baisse des contacts contre la loi actuelle n'est établie dans la même bande.
- **Suite** : M1 tenu et M2 sans refus : garde réécrite avec les scènes de Fred, critère 2d ajouté (le même rapport, sur le nouveau moteur), série. M2 refusé : **retrait de la loi 2**, garde d'origine. M1 seul manqué : une correction, une seule (contourner le corps du gardien au sol, rayons existants), si le bras (c) ramène l'écart sous le seuil et n'est pas sous (a), avec diagnostic refait ; sinon retrait.
- **Règles révisées au contrôle de sonde, avant toute lecture des mesures** (28/12/2026 ; premier passage : À CORRIGER, huit points, tous appliqués ; seuls un essai de M1 à 40 graines et les parts de la bande 6 à 9 m étaient connus). Elles remplacent les deux lignes M1 et M2 ci-dessus ; les seuils (0,10 et 2 fois le haut du réel) ne bougent pas.
  - **M1.** Forcer le seul premier choix ne mettait pas la loi à l'épreuve : deux fois sur trois il tirait avant tout plongeon. La conduite droit au but est maintenant **tenue jusqu'au premier plongeon**, puis jeu libre ; l'ancienne version reste en ligne d'information. Trois issues par place : prévu moins buts, manqué si l'intervalle est entier au-dessus de + 0,10, tenu s'il est entier en dessous ; buts moins ceux du tir, manqué si l'intervalle est entier sous 0, tenu s'il est entier au-dessus de - 0,10 ; sinon ambigu. Précision à 1 000 graines : environ ± 0,03 et ± 0,04 ; quatre lectures, donc jusqu'à 10 % de fausse alarme.
  - **Correction du corps au sol** : permise seulement si, en plus, les buts (c) moins (b) sont entiers au-dessus de 0 là où (b) est manqué.
  - **M2, même chose des deux côtés**, à 10 m ou moins : **tous** les duels ou contacts (le réel ne dit pas s'il était seul), pour un tir seul face au gardien, au pied, après contrôle, d'où une conduite pouvait mener au contact. La baisse se lit sur les seuls contacts **seul face au gardien** (point ajouté par la session : tous contacts confondus, elle est acquise d'avance et M2 n'aurait jamais pu refuser). Refus si les deux comptes sont entiers au-dessus du seuil et qu'aucun n'a de baisse établie ; pas de refus si les deux sont entiers en dessous, ou si la baisse est établie aux deux ; sinon ambigu.
  - **Biais de M2 déclarés** : contacts choisis contre duels joués (vers le refus ; ligne de sensibilité au taux mesuré) ; lieu du duel contre lieu de la décision (sensibilité à 13 m) ; compte large des duels réels 0,252 par match contre 0,186 ; photo du tir sans vitesses, ni crochets, ni contournements ; ancien moteur, loi 2 en ombre.
  - **Ambigu.** M1 : une seule extension, à 4 000 graines ; encore ambigu : ni tenu ni manqué, rapporté tel quel au propriétaire, et le critère 1c juge en match. M2 : pas de retrait ; le critère 2d, sur 300 autres matchs du moteur qui joue la loi, tranche seul.
  - **Critère 2d** (série) : possessions avec un choix joué au contact à 10 m ou moins, pour une possession avec un tir seul joué à 10 m ou moins, nouveau moteur. **Manqué si** l'intervalle est entier au-dessus de 2 fois le haut du réel de M2 : retrait.
- **Règle de suite définitive (Fred, niveau 3, DEC-315 ; inscrite le 28/12/2026 avant la lecture de M1, déjà lancée, sortie non lue).** Elle remplace les lignes « Suite », « M2 », « Ambigu » et « Critère 2d » ci-dessus. Second contrôle de sonde : M1 bonne ; **M2 ne peut pas juger** (28 tirs réels comparables en 377 matchs, duels « seul » non identifiables ; selon le dénominateur, le refus est impossible ou acquis d'avance) : elle devient une description sans verdict. Connus avant cette règle : au contrôle, 80 graines hors mesure, gardien à 1 m puis 2 m, buts au tir 38 et 34, en conduite 32 et 36, sans choc 36 et 36 ; ancien moteur, 300 matchs, à 10 m ou moins : 288 possessions au contact dont 30 seul, 93 avec un tir seul, plongeons D 22 seul et 189 pas seul.
  - **M1 tenue** : la loi reste, série lancée ; la garde reste rouge pendant la série et n'est réécrite que si 1 à 5 et 2d sont tenus, sans arrêt au 6. **Ambiguë** : extension unique à 4 000 graines ; encore ambiguë : **retrait** (c'est à la loi de prouver qu'elle mérite de changer une garde). **Manquée** : si la correction est permise, une seule fois, le corps du gardien au sol à contourner, avec comparaison à la sonde, diagnostic de 300 matchs et M1 refaits, M1 alors tenue ; sinon **retrait**.
  - **Critère 2d** : possessions où le porteur décide seul face au gardien, à 10 m ou moins, parmi les décisions relevées ; une fois par possession, à la première. Issue : but de son équipe dans les 4 s, avant que l'adversaire joue le ballon ou qu'il sorte. Après moins avant, mêmes graines. **Manqué si** l'intervalle est entier sous 0 : retrait. Moins de 30 possessions d'un côté : rapporté sans verdict. Puissance : environ 120 possessions par moteur, soit ± 0,12 ; « tenu » veut dire « pas de forte baisse ».
  - **Rapporté sans verdict** : possessions avec un choix joué au contact, seul et à 10 m ou moins, par match (base 0,10 ; hausse attendue).
  - M1 dit que le moteur est cohérent avec lui-même, pas qu'un vrai attaquant ferait ce choix : la garde réécrite le dira, et le propriétaire juge avant toute fusion dans `main`.
- **Résultat de M1 : TENUE aux deux places** (28/12/2026, cloud, 1 000 graines par bras, `mesures/L100e-garde-m1.log`).

| Gardien à | Buts, tir (a) | Buts, conduite tenue (b) | (b) moins (a) | Prévu moins buts (b) |
|---|---|---|---|---|
| 1 m de sa ligne | 0,403 | 0,448 | + 0,045 [+ 0,003 ; + 0,087] | + 0,045 [+ 0,014 ; + 0,075] |
| 2 m de sa ligne | 0,344 | 0,469 | + 0,125 [+ 0,085 ; + 0,166] | + 0,024 [- 0,006 ; + 0,054] |

  - Le choc avec le gardien au sol est réel mais petit : sans lui, + 0,029 [+ 0,018 ; + 0,042] et + 0,023 [+ 0,012 ; + 0,035] de buts. La correction n'est pas permise (b n'est pas manqué) : dette.
  - Pour information, conduite au seul premier choix puis jeu libre : 0,416 et 0,393 ; l'écart avec la prévision (+ 0,077 et + 0,100) vient surtout de ce qu'il tire ensuite sans aller au duel.
- **Description M2** (`mesures/L100e-garde-m2.log`) : à 10 m ou moins, 12 duels réels pour 28 tirs seul, soit 0,43 [0,19 ; 0,79] ; loi 2 en ombre, 1,60 [1,28 ; 2,02] contacts choisis pour un tir seul, environ 1,25 ramenés aux duels joués. **Le moteur y va donc plus souvent que le réel, d'un facteur 3 à 4 au centre, sans que ce repère permette un verdict.** L'ancienne règle (entier au-dessus de 1,58) aurait donné « ambigu », pas « refus ».
- **Déclaré avant la lecture de la série** (contrôle final : SÉRIE POSSIBLE, 28/12/2026) :
  - 2d : la loi change aussi les choix faits avant d'arriver à 10 m, donc la population peut changer par le jeu. À lire à côté, sans verdict, avant et après : possessions par match, buts par match issus d'elles, distance au but et avance du gardien à cette décision.
  - 2d : deux coéquipiers qui décident seuls coup sur coup peuvent compter le même but deux fois (même chose des deux côtés). Base exacte sur les 300 matchs du diagnostic : 165 possessions, et non environ 120 ; précision attendue environ ± 0,10.
  - Batterie et effet écran : `L100c-banc-100.json` et `L100c-ecran-100.json` ne portent pas d'empreinte de moteur ; leur moteur (`e4d0bf4948f0d48e`) vient du récit du `L100c` et de `L100c-apres.json`.
- **Sans objet depuis le retrait** (28/12/2026) ; à poser au propriétaire à la clôture si la loi reste : gardez-vous un attaquant qui, seul à 8 m et à notes égales, essaie aussi de passer le gardien ?

### Résultat de la série : critère 1b manqué, loi retirée (28/12/2026)

300 matchs par moteur, graines 6 800 à 7 099, GitHub (exécution 52203421050), ancien moteur `e4d0bf4948f0d48e`, nouveau `60317e72672880b8`, sonde valide des deux côtés (nouveau moteur : 1 meilleure direction différente sur 3 844, mais 262 valeurs de conduite différentes sur 28 830, écart maximal 0,31, cause non examinée ; ancien moteur : aucune) ; 4 matchs de contrôle identiques à ceux joués ici. Relevé : `mesures/L100e-serie-lecture.log`.

| N° | Résultat | Verdict |
|---|---|---|
| 1a | + 0,009 [- 0,021 ; + 0,038] | tenu |
| **1b** | **plongeons D prévus 63 sur 143, 0,441 [0,362 ; 0,521]** ; contacts prévus suivis d'un plongeon 81 sur 102, 0,794 | **manqué** (0,50 exigé) |
| 1c | - 0,020, 16 cas | rapporté, sans verdict (moins de 30 cas) |
| 2a | possessions au contact 1,130 → 0,403 par match, - 0,727 [- 0,857 ; - 0,600] | tenu |
| 2b | 0,201 [0,164 ; 0,239] | tenu |
| 2c | 0,113 [0,077 ; 0,153] | tenu |
| 2d | 0,442 → 0,389, - 0,053 [- 0,131 ; + 0,030] | tenu |
| 3 | Dribbling + 0,086 [+ 0,073 ; + 0,099] ; One on Ones - 0,081 [- 0,095 ; - 0,069] | tenu |
| 4 | - 0,037 [- 0,063 ; - 0,013] | tenu |
| 5 | - 0,012 [- 0,063 ; + 0,037] | tenu |
| 6 | une issue : 0,50 au plus ; buts + 0,143 [- 0,107 ; + 0,390] | pas d'arrêt |

- **Règle écrite avant la série** : « Un critère 1 à 5 manqué : retrait, sans seconde version. » Appliquée : `v2engine/`, tests, carte, registres des couches et des constantes revenus à l'état d'avant. Le code retiré est gardé dans `mesures/L100e-loi2-retiree.patch`.
- **Batterie, effet écran et gardes** (graines 0 à 99, jouées dans la même série) : non lus, sans objet après le retrait ; le moteur livré est celui d'avant le ticket.
- **Pourquoi 1b est manqué** (lecture après coup, description seule, `mesures/l100e_1b_lecture.py`, `L100e-1b-lecture.log`), plongeons D par match, avant → après : prévus dans la conduite jouée 0,730 → 0,210 ; choix jugé sans contact, plongeon quand même 0,070 → 0,143 (21 → 43 cas) ; aucune conduite à portée relevée 0,117 → 0,123. Une part est mécanique : la loi évite les plongeons qu'elle voit, et le critère se mesure sur ceux qui restent ; à plongeons non prévus constants, il tombait déjà vers 0,53. L'autre part n'est **pas établie** (relecture de clôture, réserve A1) : conduites jouées jugées sans contact 537 → 890 (+ 66 %), suivies d'un plongeon 21 → 43, soit 3,9 → 4,8 % (écart 0,9 point, erreur type environ 1,1). Il choisit plus souvent une conduite jugée sûre ; environ 14 des 22 cas de plus viennent de là, les 8 autres ne se distinguent pas du hasard. À prévision aussi bonne qu'avant, 1b aurait valu environ 63 / (63 + 35 + 37) = 0,47 : le critère, tel qu'écrit, avait plus de chances d'être manqué que tenu (environ une chance sur cinq de le tenir). Leçon : `docs/agents/revision-feuille-de-route.md`, section 9.
- **Ce que la loi changeait aussi** : buts balle au pied - 0,113 par match [- 0,210 ; - 0,020] ; tirs + 0,62 [+ 0,01 ; + 1,21].
- **Suite** (Fred, niveau 3, DEC-316) : D-110 passe au `L25` (phase 4), rendez-vous porte 4 ; D-118 inchangée ; D-119 et D-120 réécrites sur le moteur actuel ; aucun ticket créé. La loi peut être rouverte par le propriétaire seul, avec de nouveaux critères et des graines neuves ; Fred ne le recommandait pas avant de connaître la cause des 43 cas ; la relecture de clôture montre qu'ils ne prouvent pas une prévision moins bonne.

- **Suite complète** sur le moteur revenu à son état d'avant (28/12/2026, cloud, 20 min 47) : 5 352 passés, 0 ignoré, comme après le `L100c`. La documentation a été écrite pendant qu'elle tournait : les tests qui la lisent rejoués ensuite, 147 passés.

### Décisions de Fred (toutes de niveau 3, délégation DEC-312 ; rapportées au propriétaire)

- DEC-313 (loi 2), DEC-314 (garde non réécrite sans mesure), DEC-315 (M1 seule décide), DEC-316 (retrait et suite). Fred est l'auteur de la loi, de ses seuils et de ses règles ; la DEC-316, point 3, est hors délégation : réponse du propriétaire attendue avant la série du `L106`.

## Estimation

| Poste | Durée |
|---|---|
| Analyse et base | 1 h |
| Développement | 1 h |
| Tests | 40 min |
| Intégration et vérifications | 50 min |
| **Total (travail effectif)** | **3 h 30** |

Confiance : faible, à reprendre après la base. Temps machine à part : base 35 min, série avant/après 1 h 10, suite 25 min.

**Durée réelle : environ 4 h** (déduite de l'horloge, très approchée ; + 14 %). Machine à part : suites 26 et 21 min, diagnostic 35 min, série 1 h 10, mesures de la garde environ 20 min.

## Comments
- 28/12/2026, premier passage de clôture : contrôle qualité **VALIDÉ** ; expert **APPROVED_WITH_RESERVATIONS**. A1 (FOND) : l'explication du 1b manqué oubliait que l'attaquant choisit plus souvent une conduite jugée sûre. Réserve acceptée par délégation du propriétaire (DEC-312 : « Je valide automatiquement les recommandations des experts », 27/12/2026) et corrigée ici, au `L25`, dans la leçon, la DEC-316 et D-110. A2 (écart de la sonde), A3 (`L106`, plongeons comparés au réel), A4 (durées) : RÉDACTION, corrigées.
- 28/12/2026, second passage : contrôle qualité **VALIDÉ** ; expert **APPROVED_WITH_RESERVATIONS**, A1 à A4 corrigées, une seule réserve de RÉDACTION (A6, « presque impossible à tenir » trop fort), corrigée.
- 28/12/2026, troisième passage : expert **APPROVED**, sans réserve ; clôture **VALIDÉ**.
- 28/12/2026, Claude : le duel demandé par le propriétaire avant la porte 3 (DEC-311) **n'est pas livré** ; à dire tel quel au rapport.
