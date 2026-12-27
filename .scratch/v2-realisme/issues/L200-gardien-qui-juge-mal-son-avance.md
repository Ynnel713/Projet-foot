# L200: Gardien qui juge mal s'il arrivera le premier

**Status:** livré (27/12/2026), validé expert + QC ; clos sans code, question en dette D-112 (DEC-306)

**Origine :** second changement annoncé au `L101`. Propriétaire, 26/12/2026 : « Il y a aussi les fameux cas où le gardien sort mais l'attaquant le devancé d'extrême justesse puis s'empale sur le gardien ce qui provoque un penalty ou coup franc plus rouge » ; « Donc le gardien peut mal apprécier sa capacité à arriver en avance » ; « Son anticipation doit jouer ». Préparation demandée le 26/12/2026 (« Oui », à « Est-ce que je prépare maintenant cette erreur de jugement ? »).

**Le défaut :** depuis le `L101`, le gardien calcule presque sans erreur qui touchera le ballon le premier, quel que soit son niveau : 0,13 sortie perdue par match (`L101-serie-200.log`).

**Ce que fera le joueur :** parfois il sort et l'attaquant pousse le ballon juste avant lui ; parfois il reste alors qu'il l'aurait eu. Plus rare chez un gardien qui décide bien.

**Classification :** systémique (sorties du gardien, face-à-face) ; fusion après la porte 3 (`L106`).

**Critère d'arrêt :** M1 non tenu : pas de code, dette (D-103 n'est pas concernée). Après le code : une condition de retrait remplie, retrait, pas de second réglage.

**Blocked by :** `L101` (livré).

## Première règle essayée sur le papier, écartée

Lire une part de l'élan de l'attaquant selon Anticipation (`decision.anticipation_share`, proposition de Fred au `L101`). Rejouée jeu inchangé sur 18 matchs (PC, graines 9 100 à 9 117, `l200_ombre.py`) ; départs réels 3,67 par match ; départs en plus, par match :

| Anticipation | premier quand même, sans sa marge | devancé de 0 à 0,3 s | devancé de plus de 0,3 s | renoncement à tort |
|---|---|---|---|---|
| 11 | 1,33 | 0,17 | 0,44 | 0 |
| 40 | 1,28 | 0,06 | 0,39 | 0 |
| 55 | 1,11 | 0 | 0,28 | 0 |
| 70 | 0,78 | 0 | 0,11 | 0 |
| 85 | 0,22 | 0 | 0 | 0 |
| la sienne (55 / 65 / 75 aux 10e, 50e, 90e centiles) | 1,06 | 0 | 0,17 | 0 |

Un mauvais lecteur sortirait plus, le plus souvent à raison ; la scène demandée n'apparaît presque pas ; il n'hésite jamais à tort. Petit échantillon : 0,06 = 1 cas ; l'issue des départs en plus n'est pas simulée.

## Règle proposée (Fred, niveau 3 ; attribut validé par le propriétaire, constante à valider après M1)

- Il se trompe sur le temps d'arrivée de **l'attaquant** seulement : temps vu = temps réel × exp(k × z), z tiré une fois par ballon libre (loi normale, flux à part), retiré si quelqu'un touche le ballon. Dans les deux sens. L'erreur est une part du temps restant : elle fond à l'approche.
- Départ et poursuite lisent ce même temps vu. Marge de Rushing Out et abandon à 0,3 s inchangés. Son propre temps, ses partenaires, le vol du ballon et le contact réel restent justes.
- Chercher l'attaquant jusqu'à (`keeper_s` + marge) / exp(k × z) : sinon il n'hésiterait jamais à tort.
- **k = 0,13 à Decisions 55** (constante produit, non validée), pente de `decision.perception_error` : 0,15 à 40, 0,07 à 85. Repère : Baurès, Oberfeld et Hecht, 2010 (dispersion d'environ 0,10 / 0,13 / 0,19 s pour 0,5 / 1 / 1,5 s à prévoir, lecture de figure par Fred, 12 étudiants, aucun gardien) ; confiance faible, peut être trop fort.
- **Quel attribut : Decisions** (propriétaire, 26/12/2026 : « Decisions, lance la mesure sur 100 matchs »), proposition de Fred. Anticipation règle déjà le moment du départ (1,0 s à 11, 0,44 s à 85) ; porter aussi l'erreur pénaliserait deux fois le même gardien sur la même sortie.

## Mesure M1, avant tout code (seuils à figer avant le lancement)

100 matchs, jeu inchangé, graines 2 800 à 2 899, 200 tirages locaux par ballon, Decisions 40 / 55 / 70 / 85, k = 0,13 (0,22 donné à côté, jamais pour choisir) ; contrôle de sonde avant (DEC-260). Code seulement si tout est vrai :
- à 55, au moins 5 % des sorties changent ;
- parmi les départs battus, au moins la moitié le sont de 0,3 s ou moins ;
- au moins 20 % des erreurs sont des renoncements à tort ;
- erreurs à 85 : au plus 60 % de celles à 40.

### Précisions écrites avant tout résultat (26/12/2026)

Sonde `l200_sonde.py`, contrôles `l200_controle.py`. Les 200 tirages sont les 200 quantiles de la loi normale : même espérance par ballon, sans bruit de tirage. Un ballon va de la première question du gardien au prochain contact.

- **Battu** : l'ombre part, le vrai jamais, l'attaquant est vraiment devant à cet instant. **Hardi** : même chose, mais le gardien est vraiment premier, sans sa marge. **Renonce** : le vrai part, l'ombre n'est pas partie avant le contact ; elle attend arrêtée là où le vrai est parti. **Perdu** (compte strict) : et, de sa place au dernier instant, un attaquant y serait avant elle et avant tout partenaire, alors que le vrai gardien y est premier. Un simple décalage dans le temps n'est pas une erreur ; il est donné à côté.
- **C1** = (battus + hardis + renoncements) / vrais départs, 5 % au moins. **C2** = battus de 0,3 s ou moins / battus, 50 % au moins. **C3** = renoncements / (battus + renoncements), 20 % au moins ; version stricte avec « perdu » à côté : si elle dit autre chose, C3 est incertain. **C4** = (battus + renoncements) à 85 / à 40, 60 % au plus.
- **Lecture** : intervalle à 95 % (rééchantillonnage par match, 4 000 tirages). Tenu si tout l'intervalle est du bon côté, manqué si tout est du mauvais, incertain sinon. Un critère manqué : pas de code, dette. Un incertain sans manqué : au propriétaire, avec les chiffres. Aucun match ajouté sans son accord. k = 0,22 ne décide de rien.
- **Donné à côté** : les mêmes comptes selon l'origine du ballon (passe adverse, ballon que le gardien vient de relâcher, autre) : sur 12 matchs d'essai, beaucoup de renoncements portent sur un ballon à ses pieds après un arrêt, que la scène demandée ne vise pas, mais avec une chance faible (12 % du total) ; part des hardis dans C1 (une règle qui ne ferait que des sorties hardies retomberait dans le défaut de la première), erreurs par match, profil « la sienne ».
- **Essai de l'outil** (12 matchs, graines 9 210 à 9 221, `L200-pilote.log`) : règle l'outil, exclu de la mesure ; ses chiffres étaient connus avant les corrections ci-dessous ; aucun seuil ni critère changé.
- **Limites** : le jeu ne réagit pas aux décisions de l'ombre ; l'issue d'une sortie battue n'est pas simulée ; la poursuite de la sortie (il s'aperçoit qu'il est battu) n'est pas mesurée ici.

### Contrôle de sonde (26/12/2026), premier passage : À CORRIGER, corrigé avant la série

- **Sorties par caprice** (Eccentricity) comptées comme erreurs : un seul ballon faisait 31 % des battus de l'essai. Exclues et comptées (0,17 par match à l'essai).
- **« Intervention »** (passe lue ou pour lui) : il va au ballon quoi que dise la course. Ces instants ne comptent ni pour le vrai ni pour l'ombre (à l'essai, 1 ballon en 12 matchs ; le compteur imprimé additionne des instants, pas des départs).
- **« Perdu »** : premier attaquant recherché même si l'ombre n'atteint plus le ballon, et le vrai gardien doit y être premier.
- **Exclus aussi** : ballon qui commence alors qu'il est déjà dehors (0,58 par match).
- **Cas relus** par le contrôleur, pas à pas : graines 9 213 et 9 218, 13 vrais départs (`L200-cas-relus.log`) ; scène à plusieurs pas ajoutée à `l200_controle.py`.
- **Puissance** prévue à 100 matchs (essai rejoué, demi-largeur de l'intervalle) : C1 9,7 % ± 1,5 (seuil 5) ; C2 84 % ± 17 (seuil 50), le plus exposé à « incertain » ; C3 70 % ± 11 et strict 63 % ± 14 (seuil 20) ; C4 30 % ± 8 (seuil 60).
- **Base connue** : 4,15 sorties par match [3,84 ; 4,47] au `L101` (200 matchs) ; 3,67 et 4,42 dans les deux essais d'ici, autres graines et définitions. Le chiffre de la série se compare à 4,15, dont les départs par lecture de passe sont déjà exclus.
- **Sens du biais** : l'ombre arrêtée perd du temps, donc les renoncements sont gonflés, et avec eux C1 et C3.
- **Second passage : SÉRIE POSSIBLE** (sonde sha256 `a6796a2161146fe7`, moteur `91ae86f3`). Peu de cas pour C2 : 5 à 6 battus attendus sur 100 matchs.
- **Portée** : C1 à C4 disent si les décisions changent, dans quels sens, de combien l'attaquant devance et si Decisions pèse. Ils ne disent **pas** si la scène demandée se verra : à l'essai, 0,05 ballon perdu de justesse par match à 55, soit un match sur 20 environ, et plus de la moitié de C1 vient des sorties hardies. Ce nombre par match est donné au propriétaire à côté du verdict, sans nouveau seuil.
- Graines 2 800 à 2 899 libres (`ATT-02a` en avait réservé une partie pour une extension jamais jouée) ; 100 matchs = 9 affiches différentes. Commande avec `PYTHONHASHSEED=0`, délai 40 min.

## Résultat de M1 (26/12/2026, graines 2 800 à 2 899, PC, 18 processus, 16 min, `L200-m1.log`) : quatre critères tenus, scène demandée très rare

| Critère, k = 0,13 | Résultat | Seuil | Lecture |
|---|---|---|---|
| **C1** sorties changées, à 55 | 15,9 % [13,8 ; 18,3] | 5 % au moins | tenu |
| **C2** battus de 0,3 s ou moins | 78,5 % [68,4 ; 86,6] | 50 % au moins | tenu |
| **C3** renoncements parmi les erreurs | 86,3 % [81,5 ; 90,6] ; strict 81,3 % [73,8 ; 87,0] | 20 % au moins | tenu |
| **C4** erreurs à 85 / à 40 | 39,6 % [31,7 ; 46,7] | 60 % au plus | tenu |

Par match, sur 3,69 vrais départs (4,15 au `L101`, autres graines ; exclus : caprice 0,30, déjà dehors 0,28) :

| Decisions | battu | dont de justesse | renonce à tort | dont ballon à l'attaquant | hardi, gagné |
|---|---|---|---|---|---|
| 40 | 0,049 | 0,036 | 0,233 | 0,158 | 0,408 |
| 55 | 0,032 | 0,025 | 0,200 | 0,138 | 0,357 |
| 70 | 0,015 | 0,013 | 0,159 | 0,112 | 0,285 |
| 85 | 0,003 | 0,003 | 0,109 | 0,079 | 0,182 |

- **Limite annoncée avant la série, confirmée** : la scène demandée (devancé de justesse) n'arriverait qu'environ un match sur 40 à 55. L'erreur donne surtout des renoncements (un match sur 5) et des sorties plus hardies mais gagnées (un match sur 3). La marge de Rushing Out absorbe l'erreur.
- k = 0,22, donné à côté : 0,072 de justesse par match. Ne sert pas à choisir.

### Avis de Fred après M1 (26/12/2026, niveau 3) : ne pas coder maintenant, validé par le propriétaire (DEC-298)

- **Son erreur, dite par lui** : M1 vérifiait que les décisions changent, pas que la scène se voit. Les quatre critères autorisent le code, ils n'y obligent pas.
- **Raison** : scène demandée presque invisible (un match sur 40), sorties hardies gagnées que rien ne distingue, et un gardien qui reste à tort un match sur 5, donc une part du progrès du `L101` peut-être rendue. Monter k reste exclu.
- **D'où la scène doit venir** : du face-à-face avec un attaquant qui a le ballon, `L100a1` (engagement, plongeon dans les pieds), puis `L100a2` (contact, penalty). À trancher au contrat du `L100a1` : profite-t-il du moment où le ballon quitte le pied pendant une conduite ? Fréquence non mesurée.
- **Ordre proposé par Fred** : `L100a1`, `L100a2`, puis `L200` avant la porte 3 ; M1 gardée, à rejouer si le moteur a changé.
- **Correction de Claude, vérifiée** : le `L100a2` est rangé après la calibration depuis le 09/12/2026 (`L136`, `docs/PLAN_V2.md`, tableau) et attend le `L65`. L'avancer demande une dérogation écrite du propriétaire (règle 3). Position de Claude : `L100a1`, puis reprise du `L200` avant la porte 3 ; l'avance de la faute se demande à part.
- k = 0,13 n'est pas validé.

## Rejeu de M1 dans le cloud (27/12/2026), écrit avant la série

Le moteur a changé depuis M1 (`L201`, `L100a1`) ; `gardien.race`, que lit la sonde, n'a pas changé. La sonde `l200_sonde.py` est celle de M1, à l'octet près (`a6796a2161146fe7`) ; `l200_rejeu.py` ne fait que répartir les matchs et comparer les empreintes avec et sans sonde sur 8 matchs.

- **Série** : 100 matchs, graines 2 800 à 2 899, k = 0,13, GitHub.
- **Critères C1 à C4 et leur lecture : inchangés.** Tous tenus : k est soumis au propriétaire, avec les nombres par match ci-dessous ; un manqué : pas de code, dette ; un incertain sans manqué : au propriétaire.
- **Donné avec le verdict, sans seuil** : à 55, par match, battus de justesse, renoncements à tort et sorties hardies, à côté de ceux de M1 (0,025, 0,200 et 0,357). M1 et ce rejeu ne viennent pas de la même machine : leur écart ne prouve rien sur le moteur.
- **Neutralité** : moins de 8 empreintes égales sur 8, série nulle.
- **Contrôle de sonde (27/12/2026) : SÉRIE POSSIBLE**, avec trois précisions, écrites avant l'envoi :
  - « battu » et « perdu » veulent dire **devancé** : le gardien peut maintenant plonger ensuite dans les pieds (`L100a1`), ce que la sonde ne simule pas ;
  - l'origine « relâché » contient maintenant les ballons repoussés ou relâchés par un plongeon ; C1 se lit avec la répartition par origine ;
  - les graines 2 800 et 2 801 ont servi à l'essai technique de la répartition (2 empreintes égales sur 2), critères déjà figés.
- **Avant de lire C1 à C4** : 8 empreintes égales sur 8 ; graines 2 800 et 2 801 identiques entre GitHub et le poste ; environ 3,7 vrais départs par match attendus (4,04 au `L101` rejoué sur ce moteur, moins 0,30 caprice), un écart net se diagnostique d'abord.

### Résultat du rejeu (27/12/2026, `L200-m1-cloud.log`) : quatre critères tenus, k à soumettre au propriétaire

Contrôles d'abord : 8 empreintes égales sur 8 ; graines 2 800 et 2 801 identiques entre GitHub et le poste ; 3,63 vrais départs par match (3,7 attendus).

| Critère, k = 0,13 | Résultat | Seuil | Lecture |
|---|---|---|---|
| **C1** sorties changées, à 55 | 14,9 % [12,8 ; 17,3] | 5 % au moins | tenu |
| **C2** battus de 0,3 s ou moins | 79,6 % [67,8 ; 88,2] | 50 % au moins | tenu |
| **C3** renoncements parmi les erreurs | 83,6 % [77,0 ; 88,9] ; strict 76,8 % [67,1 ; 84,2] | 20 % au moins | tenu |
| **C4** erreurs à 85 / à 40 | 39,0 % [31,9 ; 45,4] | 60 % au plus | tenu |

Par match, à 40 / 55 / 85 : devancé de justesse 0,042 / 0,030 / 0,003 ; renonce à tort 0,220 / 0,190 / 0,104 ; sortie hardie, premier 0,361 / 0,315 / 0,160. La scène demandée reste très rare (environ un match sur 33 à 55), comme annoncé.

À savoir : « vrais départs lus en intervention » 0,24 par match (0,02 dans M1) ; ce compteur additionne des instants, pas des départs : 24 instants dans 4 matchs sur 100. Au pire (24 ballons retirés du numérateur de C1 et ajoutés à son dénominateur), C1 vaudrait environ 7,8 %, encore au-dessus de 5 % ; effet sur C2, C3 et C4 non borné. La décision n'en dépend pas.

### Clôture sans code (27/12/2026, DEC-306)

- **Décision du propriétaire** : « classe le L200 en dette et lance le L100b » (écrit dans la session d'origine, vérifié dans sa transcription). Position de Claude ici : valider k = 0,13, effet discret ; la session d'origine conseillait la dette.
- **Dette D-112** : le gardien juge presque sans erreur s'il touchera le ballon le premier, quel que soit son niveau.
- **À la reprise** : la règle, la sonde et les critères de retrait de cette fiche restent valables ; M1 est à rejouer si le moteur a changé ; k reste à valider par le propriétaire ; monter k pour voir la scène reste exclu (DEC-298).

## Après le code (200 matchs, contre le `L101`)

Retrait si : ballons B gardés en baisse établie de plus de 10 points ; sorties perdues d'au moins 1 m dont la borne haute dépasse 0,6 par match (1,21 avant le `L101`, 0,13 après) ; demi-tours plus nombreux que la moitié des départs à tort ; batterie hors bande confirmée au rejeu.

## Hors périmètre

Faute du gardien (`21c2`, à rouvrir par le propriétaire), carton rouge (`L86`, après la calibration), plongeon dans les pieds (`L100a1`) : la fin de la scène demandée n'apparaîtra pas avec ce ticket.

## Estimation

| Poste | Durée |
|---|---|
| Analyse et sonde M1 | 40 min |
| Développement | 30 min |
| Tests | 30 min |
| Intégration, lecture et clôture | 50 min |
| **Total** | **2 h 30** |

**Réel** : environ 50 min le 27/12/2026 (rejeu, lecture, dette et clôture), pour 1 h 30 sans développement ni tests ; la préparation et la première M1 du 26/12 n'ont pas été relevées. Machine : 100 matchs sur GitHub, environ 30 min.

Confiance : moyenne (M1 peut arrêter le ticket après 40 min). Temps machine à part : M1 environ 20 min, série de 200 matchs par moteur environ 1 h, banc et écran 35 min, suite 8 min.

## Acceptance criteria

- [x] Attribut validé (Decisions) ; constante k = 0,13 **non validée**, donc aucun code
- [x] M1 tenue, critères figés avant, sur les deux moteurs (PC le 26/12, cloud le 27/12/2026)
- [x] Sans objet, aucun code (DEC-306) : erreur tirée une fois par ballon, dans les deux sens, qui fond à l'approche (scènes)
- [x] Sans objet, aucun code : série de 200 matchs : aucune condition de retrait
- [x] Sans objet, aucun fichier de `v2engine/`, `scripts/` ou `tests/` modifié : déterminisme à graine fixée ; suite complète passée ; contrôle « 99 contre 11 »

## Comments

- 27/12/2026 : rejeu de M1 dans le cloud (contrôle de sonde : SÉRIE POSSIBLE), quatre critères tenus ; DEC-306, dette D-112.
- 27/12/2026, passage 1 : expert APPROVED_WITH_RESERVATIONS. A1 (rédaction : unité de k dans la DEC-306) corrigée ; A2 (24 instants) et A3 (le porteur proposé ne traite pas le jugement de la course) facultatives, reportées ici et dans la fiche `L106`.
- 27/12/2026, passage 2 : expert APPROVED ; QC VALIDÉ (remarque : la borne de C1 à 14,0 % oubliait le numérateur ; corrigée, 7,8 % au pire).
- 27/12/2026, passage 3 : expert APPROVED, clôture VALIDÉ. À la reprise, compter les ballons touchés par une intervention plutôt que les instants.
