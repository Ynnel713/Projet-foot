# L54b2b: Coulissement, hésitation, marqueurs en retard (mesure seule)

**Status:** livré (24/12/2026), validé expert + QC

**Origine :** découpage du `L54b2` (DEC-271, 24/12/2026 ; propriétaire : « Deux tickets (Recommandé) »). Phase 2, après `L54b2a` ; la phase 3 l'attend.

**En quoi il consiste :** rien ne change dans le jeu. On cherche pourquoi les joueurs suivent moins le glissement de leur place d'un côté à l'autre, et si un joueur qui hésite et repart en arrière se voit à l'écran.

**Dettes portées :** D-09, D-39 (largeur, ballon dans un couloir, en défense placée ; `scripts/sonde_cote_faible.py`), D-84 (b), D-73.

**Conception (Fred, DEC-267, niveau 2 ; reprise du `L54b2`)**
- **D-09** : étendre `mesures/L125-decomposition.py`. Repère réel d'abord (suivi joueur / ballon sur Metrica et SkillCorner). Suivi du joueur = mouvement de la place moins variation de son retard ; pondération commune aux deux moteurs (`236986c` et courant) par déplacement du ballon (8-12, 12-20, 20 m et plus), côté et retard initial ; strates : même rôle, rôle changé, autre rôle. Côté faible en lecture principale, puissance déclarée avant la série. Se lit avec l'issue de D-86 (a) (`L54b2a`) : même cause ou non. Suites : écart pondéré vers la place contenant 0 et sous la moitié de l'écart brut, DEC de redéfinition proposée ; excluant 0 et valant la moitié ou plus, correctif inscrit à la dette, ticket à la reprise seulement ; sinon, propriétaire à la porte 3.
- **D-84 (b)** : reprendre `mesures/L135-virages-joueur.py`. Un seul demi-tour : 1 m ou plus dans la seconde avant, 1 m ou plus dans la seconde après, plus de 90° (seuils à soumettre au propriétaire au lancement). Cas positif : match 0, moteur `a8f0f345`, Denis Zakaria, 9:20 à 9:55, 6 demi-tours au moins sur 8 ; même fenêtre après le `L133` : 2 selon le `L135` ; vingt cas au hasard, 16 visibles au moins. Valider sur le total, puis ventiler contre la part au hasard. Un échec : aucune retouche, propriétaire à la porte 3.
- **D-73** : sonde du `L192` rejouée telle quelle (`scripts/diagnostic_attaquants_libres.py`), base 28,6 % avant le `L195`.

**Ajouts du `L54b2a` (DEC-272, propriétaire, 24/12/2026)**
- **D-39, largeur ballon dans l'axe** : quatre défenseurs sur 28,1 m contre 23,0 au réel (ballon à 25-40 m), alors que la largeur est juste en moyenne (27,5 contre 27,2) : la vraie ligne se resserre quand le ballon est dans l'axe, la nôtre non. Lire la largeur selon la place du ballon, à composition égale (ballon dans l'axe : 48 % des instants au moteur, 16 % au réel), nommer le porteur.
- **D-09, témoin en profondeur** : ballon à 40-70 m, « il rejoint sa place, elle descend » porte 1,21 m ; joueurs plus lents que les vrais (35,6 % contre 45,4 % du recul fait à 1 et 2 s). Pas de quatrième diagnostic de hauteur.
- **À la clôture** : créer le lot D-88 « écart entre centraux sans ballon ».

**Règles de lecture (Fred, niveau 3 ; propriétaire, 24/12/2026 ; DEC-273), écrites avant toute série**

Vu avant ces règles, donc à savoir : les largeurs du `L54b1` (toutes situations) et un essai de la sonde (6 matchs de 15 min, 1 à 3 vrais matchs), qui donnait environ trois fois plus de demi-tours qu'au réel.

1. **D-09, contre le réel** (« Le vrai match décide (Recommandé) »). Suivi = mètres du joueur en largeur / mètres du ballon, fenêtres de 5 s, ballon déplacé de 8 m ou plus, par déplacement (8-12, 12-20, 20 m et plus) et côté, poids du réel. Côté faible : le joueur part du côté opposé à celui où le ballon finit. Lecture principale : côté faible, SkillCorner ; Metrica (22 joueurs suivis) en contrôle.
   - Intervalle entier dans ± 20 % : D-09 devient une garde de non-régression, sans correctif, même si le recul depuis la porte 1 est réel.
   - Entier sous − 20 % : D-09 reste ouverte ; la décomposition contre la porte 1 dit d'où vient le retard.
   - Entier au-dessus de + 20 % : D-09 close dans son sens, l'écart passe à D-39.
   - Non tranché, ou Metrica de sens contraire : les issues de DEC-267 sur le rattrapage à cases égales s'appliquent ; ambiguës aussi : propriétaire, porte 3.
   - Moins de 30 cas dans une case : case écartée ; moins de la moitié du réel couverte : pas de lecture.
2. **D-39, largeur** (« Juger le sens (Recommandé) »). Équipe entière, ballon à 25-40 m, défense placée (réel : phases build_up, create, finish), positions réelles estimées comprises. Défaut retenu si les trois intervalles excluent 0 : la vraie équipe s'étire de l'axe (10 m ou moins) au couloir (plus de 20,16 m), la nôtre se tasse, et la nôtre est plus étroite que la vraie en couloir. Close si la nôtre s'étire aussi sans être plus étroite. Sinon : propriétaire. Même lecture toutes situations, et Metrica en contrôle : sens contraire, non tranché. Rapportés sans décider : 40-70 m, demi-couloir, quatre ou cinq défenseurs, ancien seuil de 35 m.
   - Cause : partage exact du `L54b2a` appliqué à la **variation** axe -> couloir, règle du tiers (DEC-271) ; elle reste candidate jusqu'à l'essai à blanc du lot.
   - Porteur (« Un seul ticket (Recommandé) ») : si la place dans la forme est nommée, un seul lot avec D-88, avant le gardien, deux essais à blanc séparés (centraux, 0,75 m, inchangé ; puis côté faible, en fonction continue). Sinon D-39 garde son lot. Pas de nouveau diagnostic de D-39 (DEC-256).
3. **D-84 (b), demi-tours** (« 1 m, 1 s, 90° (Recommandé) »). 1 m ou plus en ligne droite dans la seconde avant, 1 m ou plus dans la seconde après, plus de 90° ; instants séparés d'1 s au plus : un seul cas, daté au plus lent. Lecture principale : positions lissées sur 0,5 s, des deux côtés.
   - Validation : (i) Zakaria, match 0, moteur `a8f0f345`, 9:20-9:55 : demi-tours connus du `L131`, datés sur la trajectoire à 565, 568,5, 571,6, 574,5, 584, 587,5, 589,5 et 592 s ; 6 au moins à 1 s près, 2 en trop au plus ; (ii) 20 cas au hasard mêlés à 20 moments non retenus, relus sans étiquette : 16 visibles au moins, 4 au plus parmi les non retenus. Un critère manqué : aucune retouche, propriétaire à la porte 3.
   - Total par joueur et par 90 min de ballon en jeu, à camp et distance au ballon (10 m, 25 m) égaux : entier au-dessus de + 20 %, même sens sur Metrica : défaut réel, dette avec porteur, sans ticket ; dans ± 20 % ou au-dessous de − 20 % : close ; sinon propriétaire, porte 3.
   - Cause nommée (rôle changé, place retournée dans la seconde avant) : demi-tours en plus de la cadence sans cet événement, un tiers au moins de l'excès au réel en borne basse, et devant l'autre.
4. **D-73** : sonde du `L192` telle quelle, graines 0 à 99, appariées à `L192-moteur-100.json` ; bande = max(5 % de la base, 1,96·SE). Dans la bande ou en baisse : base actualisée. Hausse hors bande : rejeu sur 100 à 199, puis garde du lot D-87. Dans tous les cas, témoin du lot D-87 ; aucun ticket. La base date du moteur `51dee47e` : l'écart n'est pas attribuable au seul `L195`.

**Précisions après le contrôle de la sonde (24/12/2026, avant toute série ; règles plus strictes, aucune adoucie ; écrites après deux essais de la sonde et les chiffres du contrôle, dont l'ordre des causes des demi-tours : rôle changé devant)**
- **Positions réelles** : la caméra garde plutôt les joueurs qui suivent le ballon. D-09 se lit donc deux fois, joueurs à l'image aux deux bouts, puis positions estimées comprises ; une issue ne vaut que si les deux la donnent.
- **Metrica « de sens contraire »** : signe de l'écart central (2 matchs, pas d'intervalle utile). Il ne sert qu'à un écart signalé ; un accord dans ± 20 % ne demande pas de signe.
- **Cause des demi-tours** : par case de camp et de distance au ballon, au temps du réel, l'autre événement tenu égal ; « devant l'autre » = intervalle de la différence au-dessus de 0. La lecture à l'autre événement libre est rapportée.
- **Ligne 6 de la porte 2** : relevée à part, arrêts de jeu compris comme elle ; la lecture principale les exclut. Contrôle : 0,2538 et côté faible 0,2254 à 0,0005 près.
- **Puissance** (essai de 6 matchs de 15 min et 3 vrais, en 1/√n) : D-09 contre le réel, environ ± 3 points sur l'écart relatif ; contre la porte 1, environ ± 0,002 pour un effet attendu de 0,007 à 0,010 ; demi-tours, moins de ± 10 % ; D-73, erreur type du `L192` 0,4 point par série, donc 0,55 point au plus sur la différence, bande 1,4 point.

**Classification :** mesure seule. **Critère d'arrêt :** ceux de chaque règle ci-dessus ; une sonde qui ne retrouve pas ses chiffres connus (ligne 6) ou une empreinte changée arrête la lecture.

**Blocked by :** `L54b2a`. **Bloque :** phase 3.

## Estimation

2 h au découpage. **Au lancement (24/12/2026)** : analyse et règles 35 min, sonde 45 min, tests 20 min, lecture et vérifications 25 min, clôture 30 min, total **2 h 35**, confiance moyenne ; hypothèse : lecteurs du `L54b2a` réutilisés. Machine : trois séries de 100 matchs et le suivi réel, environ 45 min.

## Acceptance criteria

- [x] D-09 : repère réel, décomposition contre la porte 1, issue écrite dans `docs/DETTES.md`
- [x] D-39 : largeur lue en défense placée, comparée au réel, défaut retenu et cause nommée
- [x] D-84 (b) : sonde validée sur la scène et à la relecture sans étiquette, statut écrit dans `docs/DETTES.md`
- [x] D-73 remesurée, base actualisée
- [x] Déterminisme, suite complète, durée réelle relevée

## Décisions de Fred

- DEC-273 (niveau 3, validée par le propriétaire) : règles de lecture. Fred a corrigé une affirmation de Claude : la largeur de la forme n'est pas fixe, elle rétrécit quand le ballon va sur le côté.
- DEC-274 (niveau 3, validée par le propriétaire) : porteur des demi-tours, retard côté fort, contrat du `L197`.
- Niveau 1, appliqué : demi-tours en plus relus par camp et par distance au ballon sur les 100 matchs, sans nouvelle série.

## Comments

**Contrôle de sonde, passage 1 (24/12/2026) : À CORRIGER**, cinq points, corrigés avant toute série.
1. Ligne 6 de la porte 2 : la sonde vidait ses fenêtres à chaque arrêt de jeu, l'ancienne non. Relevée à part (`LineSix`), égale à l'ancienne par un test.
2. Suivi réel : seuls les joueurs à l'image comptaient. Second relevé avec les positions estimées ; une issue ne vaut que si les deux la donnent.
3. Cause des demi-tours : numérateur et excès n'avaient pas les mêmes poids, ce qui inversait l'ordre des causes sur l'essai. Même poids, autre événement tenu égal, intervalle de l'avance.
4. Puissance et appariement de D-73 à écrire : faits.
5. « Metrica de sens contraire » à définir : signe de l'écart central.
**Passage 2 (24/12/2026) : À CORRIGER**, un point : la ligne 6 traversait aussi les buts. Corrigé ; graine 4 sur 15 min : 6 450 cas, 0,24188 et 0,21723, égal à l'ancienne sonde ; le contrôleur n'exigeait pas de troisième passage à cette condition.

**Défaut de sonde trouvé après la première série (contrôle qualité de la clôture, 24/12/2026)**, donc après lecture des résultats et après DEC-274. Écrit avant le rejeu.
- Après un arrêt, tant que personne n'avait le ballon, la sonde classait les vingt joueurs « en attaque » (environ 1,3 % du temps) ; le relevé réel, lui, ne compte rien à ce moment. Corrigé : rien n'est relevé tant qu'aucune équipe n'a le ballon. Seuls les demi-tours sont touchés ; glissement, largeurs, places et ligne 6 inchangés.
- Deux lectures rendues plus strictes, sans effet sur les issues déjà lues : la largeur ne se clôt que si la vraie équipe s'étire aussi ; le rattrapage n'est pas lu quand moins de la moitié des cas sont couverts. **Aucun seuil ne change.**
- Séries du moteur et de la porte 1 rejouées ; premières séries gardées (`mesures/L54b2b-passage-1-*`). Si le rejeu change une issue ou la cause nommée, retour au propriétaire, DEC-274 reposant dessus.
- Contrôle de sonde, passage 3 : sonde bonne, à lancer une fois ces lignes écrites et les premières séries gardées.

**Validation de la sonde (DEC-185)**
- Demi-tours, Zakaria (`mesures/L54b2b-scene.log`) : 6 sur 8, 1 en trop, positions brutes et lissées : tenu, juste au seuil ; rejouée sur la sonde corrigée, identique.
- Demi-tours, relecture sans étiquette (`mesures/L54b2b-aveugle.log`, `.png`) : 20 visibles sur 20 relevés, 0 sur 20 non retenus. Relecture faite par Claude sur des trajets dessinés, réponses écrites avant d'ouvrir la clé ; pas un regard du propriétaire sur le match. Les 20 moments non retenus sont tirés à 3 s au moins de tout demi-tour relevé, joueur en mouvement (1 à 9 m par seconde pendant quatre secondes) : la relecture vérifie les cas relevés, pas les demi-tours manqués ; la scène de Zakaria en manque 2 sur 8.
- Neutralité : empreintes de la série égales au `L54b2a` (100 sur 100), et de la série D-73 aussi (100 sur 100) ; retards et trous du `L54b2a` retrouvés à l'identique (100 sur 100).
- Places : 2 871 816 recalculées, écart 0,0 m avec celles du moteur.
- Ligne 6 : 0,2539 et côté faible 0,2252, pour 0,2538 et 0,2254 à 0,0005 près.

## Résultats (24/12/2026, PC)

100 matchs (graines 0 à 99), 100 sur le moteur de la porte 1, 20 matchs SkillCorner, 2 Metrica. Les deux séries du moteur jouées deux fois (avant et après la correction de la sonde) : empreintes, glissement, ligne 6, largeurs identiques 100 sur 100 ; relevé réel rejoué, identique. Relevés : `mesures/L54b2b-lecture.log`, `L54b2b-marqueurs.log`, `L54b2b-demi-tours-par-case.log`.

1. **D-09, côté faible : ordre de grandeur, garde de non-régression.** Nos joueurs suivent 0,28 du déplacement du ballon contre 0,32 au réel (- 14,6 % [- 17,6 ; - 11,8]) à l'image, 0,30 (- 8,0 % [- 10,7 ; - 5,3]) positions estimées comprises ; Metrica + 7,8 % [- 2,4 ; 19,9].
   - Recul depuis la porte 1, à cases égales : - 0,018 [- 0,020 ; - 0,016], réel mais petit, dans le rattrapage (- 0,018) et non dans la place (- 0,000). Nul quand le joueur se replace seulement (+ 0,000), - 0,024 quand il change de rôle, - 0,030 quand il en tient un autre.
   - L'écart change de signe avec le trajet du ballon : + 10 % à 8-12 m, - 10 % à 12-20 m, - 18 % à 20 m et plus (cases de `L54b2b-lecture.log`, sans intervalle) : la garde du `L197` se jouera sur les longs déplacements.
   - Témoin en profondeur (`L54b2a`) : inchangé, pas de nouvelle lecture.
2. **D-09, côté fort (rapporté, la règle ne le décidait pas) : écart signalé.** 0,17 contre 0,26 (- 34,4 % [- 36,8 ; - 32,0]) et 0,25 (- 31,1 % [- 33,3 ; - 28,8]) ; Metrica - 26,7 % [- 36,8 ; - 12,8], non tranché mais de même sens. La place y bouge plus (0,36 à 0,40) que les vrais joueurs.
3. **D-39 : défaut retenu.** Ballon à 25-40 m, défense placée, de l'axe au couloir : notre équipe se tasse de 2,92 m [2,76 ; 3,07], la vraie s'étire de 5,35 m [4,53 ; 6,07] ; en couloir, 31,5 m contre 35,7 (- 4,16 m [- 4,76 ; - 3,59]). Même sens toutes situations, joueurs à l'image seulement, à 40-70 m et sur Metrica (31,8 puis 36,2 m).
   - **Cause nommée : la place dans la forme**, 139,1 % [134,9 ; 144,5] des 8,27 m de tassement en trop. Par convention (DEC-271), elle porte seule la valeur réelle ; la course vers la place (- 1,97 m) et le marquage (- 1,37 m) jouent en sens inverse. Elle reste candidate jusqu'à l'essai à blanc.
   - Dans l'axe, l'écart change de sens avec la distance : trop large de 4,1 m à 25-40 m, trop étroite de 1,4 m à 40-70 m. Seul le défaut en couloir a le même sens partout.
4. **D-84 (b) : défaut réel.** 754 demi-tours par joueur et par 90 min de ballon en jeu contre 220 (+ 242 % [229 ; 256]) ; Metrica 729 contre 110. Les deux camps, toutes les distances ; déjà 742 à la porte 1. (Première série, avant la correction de la sonde : 746, 718 et 734 ; les deux choix du propriétaire ont été faits sur ces chiffres, aucune issue ne change.)
   - **Cause nommée : rôle changé**, 38,1 % de l'excès [37,4 ; 38,9], devant place retournée, 33,8 % [33,2 ; 34,5] (avance 23,0 [19,5 ; 26,5]), autre événement tenu égal. Positions brutes : même cause. Autre événement laissé libre : même cause en positions lissées, avance non établie en positions brutes.
   - **Ajouté après la série, sans décider** : ce total mêle deux défauts. À 10 m ou moins du ballon, le rôle (72 % de l'excès en défense, 93 % en attaque) ; à plus de 25 m, la place qui repart en arrière (41 et 45 %). Une passe peut déclencher les deux ; environ 28 % de l'excès n'est attribué à aucun.
5. **D-73 : base actualisée.** Marqueur à 5 m ou plus dans 28,2 % des instants marqués [27,5 ; 28,9] contre 28,6 % ; écart apparié - 0,40 point [- 1,06 ; 0,27], bande 1,43. Non attribuable au seul `L195`.

**Limites** : une source réelle principale, deux matchs de contrôle ; positions réelles estimées hors de l'image ; lissage des fournisseurs inconnu, qui peut effacer de vrais demi-tours (l'écart tient avec un moteur lissé sur 1 s : 578 à 861 contre 80 à 474, essai du contrôleur sur un match de 15 min du moteur et un match SkillCorner, relevé non conservé) ; au pas de 0,2 s de Metrica, le lissage porte sur 0,6 s et non 0,5 ; règle de largeur écrite après avoir vu les moyennes du `L54b1` ; positions inchangées, l'effet d'une correction en jeu reste à éprouver.

**Suites (DEC-274, propriétaire, 24/12/2026 : « Au début de l'attaque (Recommandé) », « Le même lot que les demi-tours (Recommandé) »)** : `L197` (D-88 et D-39) avant la phase 3, puis lot « cible du marqueur » (D-87) ; lot « aller au bout de sa course » (D-84 (b), D-09 côté fort) en tête de la phase 4, à créer à la reprise.

**Clôture, passage 1 (24/12/2026)**
- Expert : `APPROVED_WITH_RESERVATIONS`, aucune réserve de fond. A1 (tirage des 20 moments non retenus) et A2 (ligne D-84 contradictoire), de rédaction : corrigées. A3 et A4, facultatives : faites.
- Contrôle qualité : `REFUSÉ`. Camp faux tant qu'aucune équipe n'a le ballon, et aucun test sur les arrêts ni sur le camp : corrigés, séries rejouées. Règle de largeur, couverture du rattrapage, seuil de 30 cas : corrigés ou testés. Restent sans test propre : lecteurs des fichiers réels, situation majoritaire.

**Clôture, passage 2 (24/12/2026)** : expert `APPROVED`, aucune réserve ; contrôle qualité `VALIDÉ`. Facultatif, noté : relecture sans étiquette non régénérée sur la sonde corrigée (détection inchangée) ; pour toute comparaison future, partir de 754 demi-tours (porte 1 : 742), jamais de 746 ou 734.

**Tests** : 84 dans `tests/test_sonde_coulissement.py` ; suite complète 4 982 passés, 5 ignorés (NLG) (PC, 6 min 21). Aucun fichier de `v2engine/`.

**Durée réelle** : environ 2 h pour 2 h 35 estimées (- 23 %) : lecteurs du `L54b2a` réutilisés, gain repris en partie par trois défauts de sonde ; estimé sur l'horloge. Machine : environ 2 h (cinq séries 1 h 36, deux suites 13 min, essais).
