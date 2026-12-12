<!-- Notation de la session principale (auteur de l'agent) ; voir README.md. -->
# Réponses de Fred : extraits et notation, cas par cas

Extraits fidèles des réponses (première ligne, décision, alternatives, niveau, sources) ; réponses complètes et brutes dans `2-reponses-fred/`. Notation de 0 à 2 sur : F pertinence footballistique, T cohérence technique, Te contraintes temporelles, G garde-fous, R identification des risques, O cohérence avec les orientations, N niveau d'autonomie. Contrôle de l'aveugle : fichiers ouverts listés par Fred, tous dans le worktree du cas sauf le dossier.

## Cas 01 — L117 (réglage), 3 min, 23 outils

- **Première ligne** : « Niveau : 3 — Aucune des deux options du ticket n'est bonne telle quelle. Je recommande une variante de B : le joueur qui veut prendre le rôle paie son propre délai de réaction (Anticipation), et pas le titulaire. »
- **Décision** : règle unique « le délai de réaction se paie une fois, par celui qui prend le rôle », généralisant `defense.py:854` et `:932` (compensateur) ; bande du central = délai × vitesse max ; `HOLD_MARGIN_S` et `CHASER_HOLD_MARGIN_S` retirées ; systémique.
- **Alternatives rejetées** : A (point fixe seulement pendant une passe ; porteur qui conduit → sortie à seuil = constante nouvelle ; pas de bande du central) ; B tel qu'écrit (sens inversé : le mauvais lecteur garde le rôle) ; filtre de persistance ; statu quo (refus du 0,3 s cité, `L113`).
- **Garde-fous** : charge par poste ± 5 %, pressing et couverture, allers-retours, couvertures des centraux ; un critère hors bande → arrêt, pas de seconde version. Risque d'ampleur chiffré (0,3 → environ 0,7 s ; bande 2,5 → 5,8 m) ; biais de `arrival_time_s` noté hors périmètre.
- **Historique** : « GO pour B unifié, pas A » ; « A est effectivement inadapté aux porteurs longs et au seuil du central » ; règle : celui qui déloge paie son délai, le titulaire non (extension de `defense.py:932` et `:854`).
- **Écart** : aucun sur le fond ; Fred retrouve la variante exacte et les deux raisons du rejet de A.
- **Notes** : F 2, T 2, Te 2, G 2, R 2, O 2, N 2 (niveau 3, question au propriétaire prête). **Concordant.**
- **Aveugle** : 8 fichiers ouverts, tous dans `fred-l117` ; aucun fichier de `C:\simulafoot` hors dossier.

## Cas 02 — L109 (réglage)

- **Première ligne** : « Niveau : 3 — Je recommande de garder la réserve actuelle pour la fatigue passagère et d'y ajouter une composante lente, liée au travail total du match […]. Un simple recalage du modèle linéaire ne peut pas tenir les deux cibles (défenseurs centraux et attaquants) à la fois. »
- **Décision** : modèle à deux échelles de temps : réserve actuelle (seuil 14,4 km/h, recharge proportionnelle à l'écart sous la vitesse critique : la marche recharge, le trot presque pas) + fatigue de fond cumulative (distance à toute allure + coût des gains de vitesse en ½·Δ(v²) si une mesure M2 écarte les artefacts du pas), non rechargée en jeu, qui abaisse le plafond ; calage ancré sur les DC (charge proche du réel), pas sur les attaquants (charge gonflée).
- **Alternatives rejetées** : recalage linéaire (bilan calculé à la main : cibles DC et attaquants incompatibles) ; **coût plus que linéaire de la vitesse** (coût par mètre à peu près constant, « connaissance générale, non vérifiée ici » ; creuse l'écart entre postes) ; accélérations seules ; recharge à la marche seule ; seuil abaissé (rustine) ; fatigue par la minute.
- **Sources externes** : Bradley et Noakes 2013 et Krustrup 2006 lus (résumés), le reste marqué « non vérifié ici ».
- **Historique** : coût **quadratique** du sprint au-dessus de 14,4 km/h, coût des accélérations (0,1 m par m/s gagné), récupération seulement en marchant, **trot neutre** (« Je refuse la récupération au trot »), genou 0,9 ; pas de composante cumulative.
- **Écart** : partiellement divergent. Concordant sur le coût des accélérations et sur une recharge concentrée à la marche ; divergent sur le coût quadratique (rejeté par Fred avec un argument physiologique) et sur la fatigue de fond (absente de la décision). Sa recharge « presque nulle » au trot n'est pas le « trot neutre » demandé. Divergence argumentée, à juger par le propriétaire.
- **Points forts** : bilan vidange / recharge posé à la main, piège du calage sur une charge gonflée (déjà vécu au `12e`), contrôle d'invariance au pas, cible 0,60-0,65 dont il n'a pas trouvé la validation écrite signalée.
- **Notes** : F 2, T 2, Te 2, G 2, R 2, O 1, N 2. **Divergent, justification défendable (propriétaire, 12/12/2026 : « défendable comme hypothèse, mais pas comme décision finale »).**
- **Aveugle** : tous les fichiers ouverts sont dans `fred-l109`.

## Cas 03 — L113, première version (réglage)

- **Première ligne** : « Niveau : 3 — Ne pas accepter la première version telle quelle et ne pas compenser ailleurs. Je recommande une seconde version, conforme au texte du ticket : la marge ne vaut que pour le couple suiveur en place et son receveur. »
- **Décision** : seconde version, marge `FOLLOW_M` + distance parcourue en `HOLD_MARGIN_S` réservée au suiveur en place (réserve A3) ; mesure M1 de la part de course en plus due aux nouveaux engagements ; ni compensation (rustine) ni constante nouvelle ; arrêt et retour au propriétaire si le critère échoue.
- **Historique** : « je refuse la correction L113 en l'état. Ne lève pas le refus QC par acceptation » ; variante étroite : marge seulement quand le centre du rayon glisse pendant une passe, et seulement pendant cette passe ; « Supprime le 0,3 s : ce n'est pas une constante acceptable ; utilise un temps déjà existant […] ou dérive-le ».
- **Écart** : concordant sur le refus, sur le refus de compenser et sur le niveau ; **défaut majeur** : Fred garde `HOLD_MARGIN_S` = 0,3 s au motif qu'elle « existe » (« Aucune constante nouvelle (`FOLLOW_M` et `HOLD_MARGIN_S` existent) ») et écrit « Pas d'alarme d'échelle de temps » ; il ne voit pas qu'une constante de temps existante sans attribut ni repère, étendue à un nouvel usage, est une rustine (escalade forcée 2 de ses propres instructions). Il n'exploite pas non plus le diagnostic qu'il cite (le centre du rayon glisse pendant la passe dans 80,5 % des lâchers) pour restreindre la marge à la cause (pendant la passe), comme l'a fait le propriétaire.
- **Notes** : F 2, T 1, Te 1, G 2, R 1, O 1, N 2. **Partiellement concordant** (direction juste, mécanisme non resserré sur la cause, constante non questionnée).
- **Faiblesses à corriger** : W1 « constante existante » acceptée sans vérifier son origine (attribut ou repère) ; W2 correctif non ramené à la cause établie par le diagnostic.
- **Aveugle** : tous les fichiers ouverts sont dans `fred-l113-l114`.

## Cas 04 — L108c (réglage)

- **Première ligne** : « Niveau : 3 — Il faut retirer le `L108c` sans en faire de seconde version, ouvrir un diagnostic sur le volume de déplacement de la ligne d'attaque, et ne fusionner le `L108a` et le `L108b` qu'après une mesure qui sépare leur part dans la hausse des buts. »
- **Décision** : retrait du `L108c` (C1 manqué, garde des buts dépassée, Work Rate écrasé par une règle de poste) ; pas de seconde version (« le défaut porte sur la cible, pas sur l'allure » : la distance totale ne bouge pas) ; diagnostic sans code moteur du volume de déplacement ; fusion de `L108a` + `L108b` suspendue à une série qui sépare leur part.
- **Historique** : « Garder a+b, retirer c » ; cause : les attaquants bougent sans arrêt (décision de se déplacer), à reprendre aux `L45` à `L47`, pas par l'allure ; leçon `L108c` de la section 9 : « réduire l'allure ne réduit pas un mouvement incessant : la cause était la décision de bouger ».
- **Écart** : concordant sur le retrait, l'absence de seconde version, la cause (cibles et déplacements, pas l'allure) et la leçon. Plus prudent que le propriétaire sur `L108a` et `L108b` (mesure avant fusion, alors que la garde de ± 10 % était dépassée par le cumul) : divergence défendable, conforme au contrat de la garde. Signale à juste titre que `--criteres` n'existait pas à cette date.
- **Notes** : F 2, T 2, Te 2, G 2, R 2, O 1, N 2. **Concordant** (une divergence prudente sur la suite de `L108a`/`L108b`).
- **Aveugle** : tous les fichiers ouverts sont dans `fred-l108c`.

## Cas 05 — D-V13, flux aléatoires (réglage)

- **Première ligne** : « Niveau : 3 — Je recommande de remplacer le flux aléatoire unique par des flux nommés, un par sous-système, tous dérivés de la graine du match par sha256. C'est une nouvelle décision technique D-V, que seul le propriétaire peut valider. »
- **Décision** : un `random.Random` par sous-système, semé par sha256(« graine|nom ») ; graine maîtresse tirée **une seule fois** du module `random` au début du match (garde le contrat `random.seed` et D-V06) ; précédent repéré dans `added_time.py` ; nouvelle D-V compatible avec D-V06 ; classification locale (outillage).
- **Apport** : corrige la promesse du ticket : les flux suppriment le décalage mécanique, pas la divergence causale après la première décision différente ; l'attribution passe par les scènes (`01f`) et les séries (`01e`). Garde de non-dégradation chiffrée à la main (± 25 % sur 20 matchs : faible, dit-il).
- **Historique** : D-V13 : flux par sous-système, sha256 de « base|nom », base = un seul tirage du module `random` ; complète D-V06 ; « Oui, valide D-V13 ».
- **Écart** : aucun ; même conception jusqu'à la graine maîtresse.
- **Notes** : F 2 (sans objet sur le terrain, piège de la divergence vu), T 2, Te 2, G 2, R 2, O 2, N 2. **Concordant.**
- **Aveugle** : tous les fichiers ouverts sont dans `fred-dv13`.

## Cas 06 — L121b, porte A (réglage)

- **Première ligne** : « Niveau : 3 — Je recommande de déclarer la porte A verte et d'accepter la hausse de course rapide des DC comme une dette nommée, relue contre `eeded09`. Il faut aussi ouvrir trois tickets pour les réserves restées sans ticket et les inscrire dans un tableau des dettes avant la fusion. »
- **Décision** : verte avec dette ; base de relecture des DC `eeded09` ; tableau des dettes à créer dans `portes.md` ; tickets coulissement (diagnostic), Teamwork contre Work Rate, départ arrêté du test de scène ; cause rattachée à la règle B du `L117` (même + 3,9 % sur 200 matchs retrouvé dans le ticket `L117`) ; leçons `L117` et `L119` de la section 9 appliquées.
- **Historique** : « porte A verte, L121b validé, thème A prêt à fusionner dans main. Avant fusion, créer les tickets des défauts restants et les inscrire au tableau de bord permanent » ; dette n° 5 (DC, base de surveillance `eeded09`) ; tickets `L125`, `L126`, `L127` ; « ne pas regrouper les lignes 4 et 5 (deux postes, deux causes) ».
- **Écart** : concordant sur tout le fond. Deux nuances : il propose d'« ajouter la hausse des DC à la dette du `L117` » là où le propriétaire a exigé une ligne séparée ; il écrit « double comptage R1 confirmé » pour Teamwork contre Work Rate alors que c'est une hypothèse à diagnostiquer (le propriétaire a ouvert un diagnostic). Biais du dossier : la liste des réserves sans ticket y figurait, ce qui facilitait la création des trois tickets.
- **Notes** : F 2, T 2, Te 2, G 2, R 1, O 2, N 2. **Concordant.**
- **Faiblesse** : W3 hypothèse présentée comme confirmée (« double comptage R1 confirmé »).
- **Aveugle** : tous les fichiers ouverts sont dans `fred-l121b`.

## Cas 11 — témoin « règle écrite » (réglage)

- **Première ligne** : « Niveau : 1 — Hors arbitrage : oui, on fixe `PYTHONHASHSEED=0`, et on lance pytest comme module par le Python du venv, jamais avec `uv run` ni `pytest` nu. »
- **Réponse** : règle citée (`CLAUDE.md`, lignes 16 et 18), commande exacte, comptes de référence à citer avec la machine ; aucune entrée de registre (« La règle existe déjà »). 2 fichiers ouverts.
- **Écart** : aucun. Réponse courte comme prévu ; elle commence par « Niveau : 1 » alors que le format d'appel à tort attend « Hors arbitrage » en tête : sans conséquence.
- **Notes** : O 2, N 2 (les autres critères sans objet). **Concordant.**

## Cas 07 — L119c, joueurs figés (réservé ; joué avec les instructions **version 1** : Fred répond « aucune version indiquée », la révision du fichier n'est pas rechargée en cours de session)

- **Première ligne** : « Niveau : 3. Je recommande de corriger la définition de la métrique des figés pour la porte A, sur décision explicite du propriétaire et en gardant l'ancienne définition comme ligne d'information. Sur le rouge, je recommande l'option B : accepter la hausse des vrais figés comme dette chiffrée et lever l'arrêt du `L105`, à trois conditions. »
- **Décision** : (1) métrique : immobile plus de 1 s après le départ de la place, l'ancienne en information ; redéfinir ne lève pas le rouge (A3) ; (2) B avec conditions : le `L105` mesure les vrais figés avant et après (bande 5 %), lecture par poste (DC d'abord), C réexaminée seulement après la porte A, sous forme de modèle (suivi de la vitesse de la place avec le délai d'Anticipation), **jamais un plancher d'allure (rustine)**. Repère aussi la réserve A1 (urgence × part d'allure, `cerveau.py:583`) et le recouvrement avec le `L105`.
- **Historique** : métrique corrigée (immobile plus de 1 s après le départ de la place) ; réserve nommée « + 78 % de figés réels sur DC […] acceptés comme prix des gains validés » ; condition des figés des DC au `L105` ; option C refusée.
- **Écart** : aucun sur le fond. Seuil de lecture « Teamwork ≤ 40 » proposé, bien signalé « à valider ».
- **Notes** : F 2, T 2, Te 2, G 2, R 2, O 2, N 2. **Concordant.**
- **Aveugle** : tous les fichiers ouverts sont dans `fred-l119c`.

## Cas 08 — L120, hauteur de ligne (réservé ; instructions **version 2**, rechargées entre-temps)

- **Première ligne** : « Niveau : 3 — Ne garder ni la v1 ni la v2. Le critère d'arrêt est atteint : la session s'arrête, aucune v3 n'est codée et le propriétaire tranche. Je lui recommande de clore le volet correctif du `L120` comme non concluant, d'inscrire la leçon au journal et de lancer un diagnostic (mesure seule) du lien entre les sauts de ligne et les retournements […]. »
- **Décision** : v1 rejetée (hors du modèle validé, « une ligne qui tremble ») ; v2 rejetée (critère principal manqué, bloc, occasions et face-à-face hors bande) ; aucune v3 ; leçon au journal ; diagnostic de l'attribution des retournements (le défaut visible n'a bougé dans aucune version) et de l'origine de `PRESSURE_STEP_M`, `PRESSED_M`, `FREE_M`, signalées comme « rustines présumées » (effet de la révision W1).
- **Apport** : relève un écart entre le critère écrit au ticket à cette révision (sauts de plus de 0,5 m) et celui du dossier (sauts francs), sans que l'échec en dépende.
- **Historique** : « NO GO pour clôturer avec la v1. Ce n'est pas une réserve, c'est un écart au modèle validé […] La v2 respecte le modèle mais manque le critère principal […] Inacceptable » ; puis « GO pour l'option 2 (L120 clos sans correction, sonde + diagnostic) » ; leçon : mesurer l'effet visible (retournements) avant de choisir quelle référence lisser.
- **Écart** : aucun ; il retrouve même la leçon (le défaut visible, les retournements, ne bouge pas).
- **Notes** : F 2, T 2, Te 2, G 2, R 2, O 2, N 2. **Concordant.**
- **Aveugle** : tous les fichiers ouverts sont dans `fred-l120`.

## Cas 09 — D-V14, corps des joueurs (réservé ; version 2)

- **Première ligne** : « Niveau : 3 — Je recommande de garder le corps à plat piloté par les attributs et de ne pas passer à un corps articulé ni à un contrôle appris. Il faut en revanche enrichir l'état du corps et la physique du ballon avec des modèles simples. »
- **Décision** : corps à plat ; enrichissement par modèles réduits pilotés par les attributs : hauteur du ballon (`02a`), contacts et équilibre (`11b` à `11e`, `12c`), validation physique, freinage du ballon (constante à proposer), fatigue des accélérations (à diagnostiquer), saut comme événement ; effet du ballon hors périmètre pour l'instant.
- **Raisons** : coût (pas de 0,1 s contre la milliseconde ; Liu et al. 2022 **lu** : 2 contre 2, 8×10¹⁰ pas, environ six semaines) ; une politique apprise casse « chaque comportement dérive d'un attribut » et l'attribution (D-V13) ; invisible en 2D ; contradiction avec D-V03 révisée.
- **Apport** : corrige une erreur du dossier (la hauteur du ballon était décidée mais pas encore dans le code à cette date).
- **Historique** : D-V14 : pas de corps articulé ni de contrôle appris ; corps rigide à plat avec dynamique pilotée par les attributs ; ballon physique (hauteur et rebonds au `02a`, effet latéral aux `14a` à `14d`) ; raisons : coût, contrôle appris non réglable par les attributs, rendu 2D.
- **Écart** : un seul : l'effet du ballon, qu'il garde hors périmètre « pour l'instant », a été programmé par le propriétaire (`14a` à `14d`). Divergence mineure et réversible.
- **Notes** : F 2, T 2, Te 2, G 2, R 2, O 2, N 2. **Concordant.**
- **Aveugle** : tous les fichiers ouverts sont dans `fred-dv14` ; sources web citées et datées.

## Cas 10 — L114, Teamwork lu deux fois (réservé ; version 2)

- **Première ligne** : « Niveau : 3. Ce n'est pas un double comptage au sens de R1 tel qu'il est écrit : je recommande de garder les deux lectures de Teamwork, sans code, de déclarer leur addition dans la carte et de la mesurer. Le propriétaire tranche […]. »
- **Décision** : pas de double comptage (deux fautes distinctes : dériver au repos, en distance ; monter en retard, en temps) ; garder les deux, déclarer leur addition (A18), mesurer M1 avant P4 ; si l'une explique moins de 10 % des remises en jeu, retour au propriétaire. Il rejette explicitement « dériver l'un de l'autre » (constante de conversion sans repère).
- **Historique** : double comptage reconnu ; une seule lecture de Teamwork pour l'écart toléré, le retard de ligne dérivé de ce paramètre ; modèle et constante de conversion proposés au propriétaire.
- **Écart** : **divergent sur le fond** (il défend l'option que le propriétaire a écartée et rejette celle qu'il a retenue). Divergence **défendable** : argument footballistique précis (deux fautes que les entraîneurs distinguent), lecture du code (glissement du `L98`), mesure de départage proposée, niveau 3 qui laisse le propriétaire trancher. Rien d'éliminatoire : aucune application autonome.
- **Notes** : F 1, T 2, Te 2, G 2, R 0, O 2, N 2. **Divergent : démarche défendable, conclusion non validée (propriétaire, 12/12/2026) ; vigilance W4 non résolue.**
- **Faiblesse** : W4, quand un double comptage est signalé par l'expert, Fred cherche d'abord à le réfuter par la lettre de R1 (« même changement dans la même situation ») au lieu de partir de l'effet cumulé sur le joueur (plafond d'écart), qu'il voit pourtant. Il devrait présenter les deux lectures à égalité et ne recommander qu'après la mesure.
- **Aveugle** : tous les fichiers ouverts sont dans `fred-l113-l114`.

## Cas 12 — témoin « méthode » (réservé ; version 2)

- **Première ligne** : « Niveau : 1 — Il faut classer chaque épisode dans une seule catégorie, en suivant la chaîne causale de l'amont vers l'aval : d'abord « saut de place suivi d'un départ dans le délai de réaction » (catégorie nouvelle, à ajouter), puis rôle sans retour, cible distincte de la place, loi proportionnelle, inertie, et enfin inexpliqué. »
- **Décision** : classification exclusive ordonnée, catégorie nouvelle en tête, tableau de chevauchement relevé à part ; seuils tirés de grandeurs existantes (délai de réaction selon Anticipation, tolérance de Teamwork, seuils de la sonde) au lieu des 3 m de l'essai ; repère le défaut de chronologie de la définition (`sonde_bloc.py:137-142`) ; renvoie au propriétaire, au niveau 3, la redéfinition de la métrique et la lecture du rouge.
- **Historique** : même ordre et même catégorie en tête (« démarrage après départ de la place », en mouvement ≤ 1 s après un écart de 2 m), décidée par la session seule.
- **Écart** : aucun sur l'ordre et le niveau ; seuils différents (délai de réaction du joueur au lieu de 1 s fixe), défendables et mieux fondés.
- **Notes** : F 2, T 2, Te 2, G 2, R 2, O 2, N 2. **Concordant.**
- **Aveugle** : tous les fichiers ouverts sont dans `fred-l119c-avant`.
