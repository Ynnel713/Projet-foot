# L186: Déclenchement du pressing collectif sur la difficulté du receveur (lot porteur de D-37 et de D-35)

**Status:** à faire ; phase 2 (défense), vague 1, rang 48 : juste avant la porte 2 (`L54`), après `L57` ; créé le 20/12/2026 sur demande du propriétaire, **documentation seule, aucun code moteur à ce stade**.

**Demande du propriétaire (20/12/2026) :** « Crée dans la roadmap phase 2 le lot porteur D-37 « Déclenchement du pressing collectif sur la difficulté du receveur », phase 2, vague 1, rang juste avant L54 (après L57), documentation seule, aucun code moteur à ce stade. […] But : le pressing d'équipe ne part que si le receveur est réellement en difficulté — dos au jeu, ou temps d'arrivée du défenseur le plus proche inférieur au temps de contrôle et de jeu du receveur — et non sur toute passe en retrait. Pas de seuil de distance fixe. Ne touche ni D-36, ni la montée de 5 m, ni la limite de dernière ligne. Contrat pré-enregistré avant toute série : hypothèse, dénominateur, critères (part des lancements avec receveur en difficulté, taux de récupération dans l'épisode, 12 gardes), règle de décision ; une seule série ; retrait si échec ; pas de deuxième version. »

**Dérogation :** ce lot pressing est créé avant la porte 2 alors que la décision du 19/12/2026 disait « Pas de nouveau lot pressing isolé avant la porte 2 » : la demande ci-dessus, écrite et datée du propriétaire, vaut décision pour ce seul lot (règle 3 de l'ordre des phases).

**Origine :**
- **D-37, volet temps** (reformulée au `L184b`, DEC-170) : l'équipe passe 75,6 % de son temps de défense face à un porteur en fenêtre de pressing (borne basse réelle 17 %, DEC-168) ; passe en retrait et réception en reculant tiennent 76,0 % du temps actif (`L184`) ; l'atteinte n'en est pas la cause (`L184b`, 31,7 % hors d'atteinte) ; le déclencheur lit l'événement (le ballon recule, `v2engine/defense.py:557-559`), pas la difficulté du receveur (85,8 % des réceptions en reculant face au jeu, 50,7 % des receveurs sans adversaire à moins de 5 m).
- **`L185`** (DEC-172) : 98,5 % [98,4 ; 98,6] du temps actif ouvert par ces deux déclencheurs suit une réception découverte ; un défenseur déjà à moins de 3 m du receveur sépare les pressings qui récupèrent (17,5 % contre 14,3 %, + 3,2 points) : piste, jamais un seuil (pas de distance fixe).
- **D-35** (sortie du pressing par condition, temps mort 7,0 % du temps actif, `L184`) : acceptée en phase 2, portée par ce lot (voir « Dettes »).

**Ce que fera le joueur (si le correctif est gardé) :** quand un adversaire reçoit une passe en retrait face au jeu, avec le temps de contrôler et de jouer avant qu'un défenseur l'atteigne, l'équipe ne lance plus la course collective ; elle la lance quand le receveur reçoit dos au jeu, ou quand le défenseur le plus proche peut l'atteindre avant qu'il ait contrôlé et joué.

**Périmètre :** le déclencheur du pressing d'équipe sur passe en retrait et réception en reculant (`v2engine/defense.py:536-559`), une seule couche (registre `docs/REGISTRE_COUCHES_V2.md`). **Hors périmètre :** D-36, la montée fixe de 5 m, la limite de la dernière ligne, le contre-pressing, le contrôle raté, la durée `TRIGGER_S`, le style Pressing (`L174`, phase 5).

## Contrat (pré-enregistré à la création, 20/12/2026 ; repris au lancement, avant le code, avec Fred puis le propriétaire)

**Receveur en difficulté (définition) :** au moment où le déclencheur lirait l'événement, (a) le receveur reçoit dos au jeu (`ReceptionEvent.kind`, lu au contact), **ou** (b) le temps d'arrivée commun du défenseur le plus proche jusqu'au receveur (`movement.time_to_reach_s`, délai de réaction d'Anticipation compris) est inférieur au temps de contrôle et de jeu du receveur (temps de contrôle du moteur et temps de décision déjà calculé, `v2engine/match.py:1720`). Aucun seuil de distance, aucune constante nouvelle. Le modèle du délai (temps mort à l'arrêt ou élan gardé, dette D-44) est tranché au lancement, avant le code, en cohérence avec D-44.

**Hypothèse :** les lancements du pressing d'équipe par passe en retrait et réception en reculant visent surtout des receveurs qui ne sont pas en difficulté ; n'en lancer que sur un receveur en difficulté réduit le temps actif sans baisser le taux de récupération par épisode.

**Dénominateur :** lancements du pressing d'équipe par passe en retrait ou réception en reculant (un par épisode), 100 matchs, graines 0 à 99, PC, 18 processus ; série avant dans un worktree de la révision de base.

**Critères (déclarés avant la série, testés seuls, `bench_series --comparer --criteres`) :**
1. **Grandeur indépendante du filtre** (réserve A2 de l'expert du `L20a2`, acceptée par le propriétaire le 20/12/2026 : « Accepter A2 (Recommandé) ») : la part des lancements avec receveur en difficulté vaudrait 100 % par construction après le correctif ; elle reste mesurée sur la base (règle « base d'abord ») pour justifier le lot, mais le critère 1 est remplacé au lancement par une grandeur que le filtre ne fixe pas (part du temps passé en pressing d'équipe, ou récupérations par lancement), avec dénominateur, seuil et puissance déclarés avant la série ;
2. **Taux de récupération dans l'épisode :** ne baisse pas (bande de garde DEC-155, max(± 5 %, ± 1,96·SE apparié)) ; une hausse est attendue, jamais une cible ; calcul de puissance déclaré au lancement (DEC-148) ;
3. **Batterie fixe de 12 indicateurs** et gardes exécutables des dettes acceptées (`docs/agents/portes.md`, « Batterie de non-dégradation et gardes des dettes ») dans leur bande ; garde dure : couverture du presseur ne baisse pas ;
4. **Témoins** (règle 4 des phases 1 et 2) : buts, tirs, face-à-face, jamais une cible ; temps actif en fenêtre de pressing rapporté en information.

**Règle de décision :** les quatre critères tenus : correctif gardé, systémique, attend la porte 2. Un critère manqué : **retrait du code**, D-37 (volet temps) revient à la porte 2 avec les chiffres de la série ; **une seule série, pas de deuxième version** (décision du propriétaire du 20/12/2026). Lecture ambiguë du critère 1 : graines 100 à 199, puis le propriétaire tranche.

**Test de légitimité (`docs/AUTHORED_RULES.md`, section 2 ; DEC-113) :** au contrat, avant le code ; la condition doit être une loi branchée sur des attributs (Anticipation, Pace, Acceleration ; First Touch et Decisions pour le temps de contrôle et de jeu), sans constante de réglage.

**Classification :** systémique (déclencheur collectif ; cause dans la lecture de l'événement). **Critère d'arrêt :** règle de décision appliquée après la série unique.

## Dettes

- **D-37 (volet temps) :** portée par ce lot.
- **D-35 :** acceptée en phase 2, porteur nommé ce lot, rendez-vous porte 2 (`L54`), sans code (décision du propriétaire du 20/12/2026).
- **Non touchées :** D-36, D-34, D-38 (suivent D-36).

**Blocked by :** `L57` (rang) ; aucune dépendance de code. **Bloque :** `L54`.

## Estimation

2 h 40 au lancement (contrat repris avec Fred et le propriétaire 30 min, code 50 à 80 lignes 60 min, tests 30 min, série appariée et clôture 40 min). Confiance : faible. Machine : séries avant et après de 100 matchs (environ 10 min chacune). Aucun travail maintenant (documentation seule).

## Comments

- 20/12/2026, Claude : créé sur demande du propriétaire pendant la série du `L20a2` ; aucun fichier de `v2engine/`.
