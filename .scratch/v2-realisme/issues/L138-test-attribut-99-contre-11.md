# L138: Test automatique « attribut 99 contre 11 » contre la carte des attributs (outillage, aucun code moteur)

**Status:** livré (13/12/2026), validé expert + QC ; phase 0, ordre 2 (`L136`).

**Origine :** `L136` (garde-fou anti double comptage automatique), décision du propriétaire du 13/12/2026. Leçon `L126` : le double comptage Teamwork / Work Rate n'a été vu qu'à la porte A, par une mesure ponctuelle.

**Classification :** systémique (méthode) ; outillage seul. **Critère d'arrêt :** modification de `v2engine/` nécessaire : arrêt.

**What to build :**
1. Pour chaque attribut V2, des scènes fixes déterministes (graine fixée) où seul cet attribut passe de 11 à 99 ; relevé des effets (allure, cible, délai, réussite, choix) par fonction publique.
2. Table des effets déclarés tirée de `docs/CARTE_ATTRIBUTS_V2.md` (colonne d'état : où l'attribut est branché).
3. Test : échoue si un attribut change un effet non déclaré dans la carte, ou si deux attributs déclarés pour des effets distincts changent le même effet dans la même scène (R1).
4. Rapport de première exécution : écarts trouvés, chacun proposé au propriétaire (déclarer, corriger dans un ticket de la phase 0, ou accepter avec décision citée).

**Blocked by :** — **Bloque :** porte 0 (`L141`).

## Estimation

Analyse 1 h ; scènes et test 2 h ; lecture des écarts 45 min ; clôture 1 h. **Total 4 h 45**, confiance faible. Découpage à examiner au lancement (attributs physiques et mentaux d'abord, techniques ensuite).

## Estimation révisée (13/12/2026, au lancement)

Analyse 1 h ; partie statique 1 h ; rejeu contrefactuel et cas négatifs 2 h ; lecture des écarts 45 min ; clôture 1 h 15. **Total 6 h**, confiance faible (méthode du rejeu nouvelle). Hors total : suite complète (environ 4 min). Découpage examiné (au-delà de 4 h) : **un seul ticket**, décision du propriétaire du 13/12/2026 : « Un seul ».

## Acceptance criteria (posés avant le code, 13/12/2026)

- [x] Partie statique : toute lecture d'attribut de `v2engine/` (façade, champ dédié, contexte) rattachée à une déclaration de la carte (colonne État ou ligne du contexte) ; échec sinon.
- [x] Partie rejeu : instants figés d'un match réel (graine fixée), `cerveau.think` et fonctions de résolution rejoués à 11 puis à 99 ; échec sur toute paire d'attributs qui change la même grandeur hors contexte commun ou cumul inscrit.
- [x] Cas négatifs : ancienne loi du `L126` (Teamwork dans `return_share`) détectée ; lecture hors module déclaré détectée ; paire d'un contexte exemptée, et signalée si l'un des deux est lu directement.
- [x] Déterminisme : deux rejeux du même pas identiques au bit près.
- [x] Couverture : au plus 3 attributs physiques ou mentaux annoncés sans aucun effet au rejeu.
- [x] Durée du fichier de test : moins de 90 s en série.
- [x] Aucun fichier de `v2engine/` modifié ; chaque écart soumis au propriétaire (déclarer, corriger dans un ticket de la phase 0, accepter avec décision citée).
- Classification : systémique (méthode), outillage seul. Critère d'arrêt : modification de `v2engine/` nécessaire, ou un des critères d'arrêt (a) à (d) de DEC-029.

## Décisions de Fred

- Niveau 1 (appliquée) : méthode du test, DEC-029 (lecture statique du « où », rejeu contrefactuel d'un seul pas, cas négatifs, critères d'arrêt (a) à (d)).
- Niveau 3 : découpage ; tranché par le propriétaire le 13/12/2026 : « Un seul ».
- Niveau 1 (appliquées, session précédente ; consignées d'après les commentaires du test, l'échange avec Fred n'étant plus relisible ; réserve A1 de l'expert, acceptée par le propriétaire le 13/12/2026 : « Consigner (Recommandé) ») : (1) règle R5 de Pace (`changed_fields`) : une part d'allure qui baisse quand seul Pace monte, ou une vitesse de cible dont la part de la vitesse maximale ne change pas, n'est pas un effet ; une part qui monte en est un ; (2) sonde de l'allure (`pace_follows_target`) : quand un attribut déplace la cible et change l'allure, l'allure qui redevient celle du profil bas une fois le joueur décalé du déplacement de sa cible ne suit que l'écart à la cible (conséquence, pas second calcul) ; (3) règle de la paire (`confirmed`) : une paire ne fait échouer que si chacun des deux attributs, seul à 99 depuis 11/11, change la grandeur ; une interaction conditionnelle est une information sans échec. Ces trois filtres réduisent ce que le test détecte, sans effet sur le moteur.
- Niveau 3 : suite des écarts de la première exécution, DEC-030 ; tranchée par le propriétaire le 13/12/2026, écart par écart (quatre questions, chacune avec l'effet à l'écran, l'avis de Fred et le risque s'il se trompe) : lectures hors module « Compléter (Recommandé) » ; paires voulues « Table dans la carte (Recommandé) » ; sang-froid « Vérifier R3 (Recommandé) » ; défenseur qui monte avec sa ligne « Oui, distinctes (Recommandé) ».

## Comments

### Rapport de première exécution (13/12/2026, PC)

Test complet en série : 77 s ; 3 échecs (les écarts ci-dessous), cas négatifs, déterminisme et couverture verts.

**Lectures hors des modules cités dans la colonne État (8)** : Flair et Vision dans `joueur_libre` (diagnostic du lot `L42a`, sans effet sur le jeu) ; Off the Ball et Work Rate dans `attaque_surface.select_box_attackers` (31d, 43d) ; Off the Ball dans `cerveau.decide` (appel en arc, 09i) ; Pace dans `cerveau.decide` (vitesse du rendez-vous avec sa touche, R5) et dans `scan.scan_rate_per_s` (08c, R5). Suite : **déclarées** dans la colonne État.

**Paires au rejeu de `cerveau.think` (5 confirmées)** : Anticipation + Work Rate (allure de se replacer : Anticipation décide s'il faut sprinter, Work Rate fixe l'allure de chaque mode, `L108b`) ; Off the Ball + Teamwork (cible de se démarquer : retard de l'ancre, puis espace choisi) ; Pace + Positioning (hauteur de ligne, justesse) ; Positioning + Rushing Out (hauteur voulue du gardien, justesse) ; Positioning + Teamwork (justesse de la place, retard à la suivre quand elle bouge ; ligne de la carte périmée depuis le `L128`, réécrite). Suite : **déclarées** dans la table « Paires déclarées » de la carte, par (paire, grandeur). Paires conditionnelles (information) : Anticipation + Work Rate, Pace + Teamwork, expliquées par le mécanisme.

**Paires sur une sortie de résolution (8)** : Composure + Decisions, Long Shots, Passing (modulateur R3, test sous pression) : **le test vérifie R3** au lieu de les déclarer ; Dribbling + Pace (`receiver_space_danger`, A14, R5), Jumping Reach + Taille (`effective_height_m`, puis `win_probability`, vue à la deuxième exécution), Jumping Reach + Strength et Strength + Taille (`win_probability`, 15b1), Pace + Vision (`scan_rate_per_s`, A15) : **déclarées**.

**Corrections du moteur** : aucune. **Acceptations provisoires** : aucune.

**Affinages du test** (DEC-030) : paires indexées par (paire, grandeur) ; table de la carte lue par le test (ligne inutile ou sans date : échec) ; contrôle R3 de Composure sur les sorties où il forme une paire (un calcul du seul facteur, `possession.composure_factor`, n'est pas une paire) ; trois cas négatifs ajoutés. Après : 14 tests verts, 58 s en série.

**Points pour la suite (sans ticket créé ici)** : commentaire « de la même façon » de `bloc.py:47-48` à reprendre au prochain ticket qui touche `bloc.py` ; trois tirages d'Off the Ball sur un même appel dans le dos (16, 23, 09i), témoin à lire à la porte de la phase 4 ; ligne d'équipe faible et hors-jeu, témoin à la porte `L54`.

### Clôture (13/12/2026)

- Passage 1 : expert APPROVED_WITH_RESERVATIONS ; QC VALIDÉ. Réserves : A1 (trois filtres de méthode attribués à Fred non consignés) ; A2 (cas négatif L126 vérifié à une étape intermédiaire). Facultatives : A3 (paires conditionnelles non affichées), A4 (limites de la docstring, import inutile). Réserves soumises une par une au propriétaire : A1 « Consigner (Recommandé) », A2 « Corriger (Recommandé) » ; appliquées, A4 aussi.
- Passage 2 : expert APPROVED ; QC VALIDÉ ; clôture journalisée VALIDÉ (« expert APPROVED, QC VALIDÉ »). A3 facultative non traitée.
- Points à surveiller (expert) : une paire déclarée qui disparaît aux 20 instants après un ticket moteur, ou hors du PC, fait échouer le test sans défaut réel : vérifier que la paire existe toujours dans le moteur avant de retirer sa ligne de la carte. Témoins renvoyés : ligne d'équipe faible et hors-jeu à `L54` ; trois tirages d'Off the Ball à la porte de la phase 4 ; commentaire `bloc.py:47-48`.
- Tests : PC, suite complète en parallèle, 4 464 passés, 5 ignorés (4 min 14) ; fichier seul en série, 14 passés en 61 s.

- 13/12/2026, `L134` : le test « frontières de la décision » échoue avec le `L134` et, sur `main`, aux graines de scène 6, 7 et 8 (mêmes familles de paires) ; il ne passait que par l'échantillon de la graine 5. Pendant du point de vigilance de l'expert à la clôture (une paire déclarée qui sort des 20 instants) : ici une paire non déclarée qui y entre. Suite : `L138a` (échantillon fixé par une règle, classement des paires), DEC-033.
### Durée

Estimée 6 h (révisée au lancement). Réelle : environ 1 h 10 d'horloge vérifiable (fusion du `L137` à 11 h 16, test écrit à 11 h 44 par la session précédente, clôture à 12 h 25 dans la reprise : lecture des écarts, avis de Fred, quatre questions au propriétaire, carte, affinages, deux passages de clôture) ; l'analyse et la méthode avec Fred (DEC-029) ont pu commencer avant la fusion du `L137`, non chronométrées. Écart d'environ − 80 %, au-delà de 30 % : l'estimation supposait une méthode à concevoir et à mettre au point par essais (« confiance faible ») ; la méthode était tranchée d'avance (DEC-029), le test a été écrit d'un seul jet, et la lecture des écarts n'a demandé aucune correction du moteur. Temps machine à part : environ 10 min (une suite complète, quatre exécutions du fichier).
