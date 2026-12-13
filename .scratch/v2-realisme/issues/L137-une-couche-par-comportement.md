# L137: Une seule couche par comportement : registre et test automatique (outillage, aucun code moteur)

**Status:** livré (13/12/2026), validé expert + QC ; phase 0, ordre 1 (`L136`).

**Origine :** `L136` (garde-fou « une seule couche par comportement »), décision du propriétaire du 13/12/2026. Leçons `L98c` (« le défaut venait de l'empilement des couches ») et `L115` (rustines posées couche par couche).

**Classification :** systémique (méthode) ; outillage seul, aucun fichier de `v2engine/` modifié. **Critère d'arrêt :** si le test ne peut pas être écrit sans toucher `v2engine/`, arrêt et retour au propriétaire.

**What to build :**
1. **Registre** (`docs/REGISTRE_COUCHES_V2.md`) : pour chaque comportement du joueur (revenir à sa place, tenir sa place, presser, marquer, couvrir, compenser, se replier, appeler, soutenir, porter le ballon, passer, tirer, duel, gardien), la **seule** fonction qui le décide, son allure et sa cible ; ticket d'origine ; attributs lus. Point de départ : inventaires du `L112` et du `L112b`.
2. **Test automatique** (`tests/`) : relève, par lecture du code (analyse statique) ou par traçage d'une scène, les fonctions qui modifient la cible, l'allure ou la vitesse visée d'un joueur ; échoue si une fonction absente du registre en modifie une pour un comportement déjà inscrit.
3. Règle d'usage : tout ticket qui change un comportement met le registre à jour ; l'expert vérifie le registre (refus automatique, `.claude/agents/expert.md`).

**Blocked by :** — **Bloque :** porte 0 (`L141`).

## Estimation

Analyse 1 h ; registre 1 h ; test 1 h 30 ; intégration et clôture 1 h 20. **Total 4 h 50**, confiance faible (forme du test à choisir : statique ou par trace). Au-dessus de 4 h : découpage à examiner au lancement (registre, puis test).

**Révisée au lancement (13/12/2026)** : analyse 0 h 50 ; registre 1 h ; test 1 h 15 ; intégration et clôture 1 h 20. **Total 4 h 25**, confiance moyenne (forme retenue : analyse statique). Pas de découpage : le test lit le registre, les deux forment un seul mécanisme. Temps machine, hors total : suite complète environ 2 min 30 (PC, en parallèle).

## Acceptance criteria

Posés au lancement, avant le code :
- [x] `docs/REGISTRE_COUCHES_V2.md` existe et inscrit les quatorze comportements du ticket (section 2 avec déplacement, section 5 sans déplacement), chacun avec sa couche, sa loi de cible, sa loi d'allure, ses tickets d'origine et ses attributs lus ; tous les rôles que le code pose y sont.
- [x] Le test `tests/test_registre_couches_v2.py` passe sur le code de `main` et échoue, sur des scènes synthétiques, dans les quatre cas visés : seconde couche pour un rôle inscrit (construction directe, puis branche `if role == …`), modification sans rôle hors ajustements transversaux, rôle nouveau, réaffectation d'un champ de cible.
- [x] Le test détecte aussi un registre périmé (couche qui ne pose plus rien, nom cité disparu).
- [x] Aucun fichier de `v2engine/` dans le diff (critère d'arrêt).
- [x] Suite complète passée, compte comparé à l'attendu (PC).
- Classification : systémique (méthode), outillage seul. Critère d'arrêt : test impossible sans toucher `v2engine/` (non atteint).

## Comments

### Rapport (13/12/2026, outillage seul, aucun code moteur)

**Registre** (`docs/REGISTRE_COUCHES_V2.md`, relu sur `bf503b4`) : règle (section 1) ; vingt rôles avec déplacement, chacun avec ses seules couches autorisées, sa loi de cible, sa loi d'allure, ses tickets et ses attributs (section 2) ; trois ajustements transversaux autorisés pour tous les rôles, seulement quand ils modifient une consigne déjà décidée : l'hésitation (`cerveau.think`), battu ou au sol (`match._step_player`), l'évitement (`evitement.avoid_teammates`) (section 3) ; deux sites sans rôle lisible résolus par leur action, le presseur sans attribution (section 4) ; passer, tirer et duel (section 5, sans déplacement) ; cinq constats (section 6) ; deux sites écartés, des cibles de passe (section 7).

**Test** (`tests/test_registre_couches_v2.py`, 15 tests après la réserve A1, 2 s) : analyse statique de `v2engine/`. Les « consignes de déplacement » sont trouvées seules : toute classe de données qui porte `target` et `intensity` (aujourd'hui `Intention`, `Assignment`, `Avoidance`). Le test relève 53 sites : constructions, alias `partial`, `dataclasses.replace` qui touche à la cible, à l'allure ou à la vitesse de cible, réaffectations. Le rôle se lit au premier argument, ou dans la branche `if role == …` qui entoure le site. Les cinq cas d'échec de la section 1 du registre sont testés, quatre d'entre eux sur des scènes synthétiques.

**Constats à la création** (section 6, aucun correctif) : (1) marquer et couvrir prennent leur cible dans `DefensiveRoles.update` et leur allure dans `cerveau.decide`, le presseur reçoit les deux de `update` : une couche par dimension, conforme ; (2) **compenser et tenir une zone de la surface courent à pleine allure, sans loi ni attribut** : une loi absente, à signaler à l'audit 2 (`L139`) ; (3) revenir à sa place a deux couches, dans deux contextes disjoints (ballon mort dans `think`, jeu dans `decide`) ; (4) le gardien passe par les branches de champ pour ses gestes ; (5) le double comptage de Teamwork relevé au `L112b` est déjà tranché (`L128`).

**Limites** : le test voit qui pose une consigne, et combien de fois, pas les fonctions qui calculent la cible en amont (`Bloc.replacement`, `press_point`…). Une seconde correction glissée dans une loi déjà inscrite ne se voit qu'à la revue : c'est le rôle des colonnes « Cible » et « Allure », vérifiées par l'expert. L'exécution (`movement.step`) et le choix de l'intention précédente (tête tournée, perte pas encore perçue) restent hors du test, inscrits pour mémoire.

*Passage 1 de la clôture (13/12/2026)* : expert APPROVED_WITH_RESERVATIONS (`L137-expert-1.md`), QC VALIDÉ (observation non bloquante : compte attendu de `CLAUDE.md` périmé).
- A1 (réserve) : le test vérifiait fonction par fonction ; une seconde branche ajoutée dans `cerveau.decide`, inscrite pour 17 rôles, passait inaperçue. **Décision du propriétaire (13/12/2026) : « Option (a), applique le correctif ».** Appliqué : section 8 du registre (nombre de sites et actions par couche et par rôle), comparée à l'égalité ; section 4 résolue par égalité des actions, et non plus par inclusion ; scène synthétique d'une seconde branche « presser » dans un `decide` inscrit, qui échoue.
- A2 (facultatif) : appliqué ; scènes synthétiques du registre périmé (sections 2, 3, 4 et 7) et d'un nom disparu.
- A3 (facultatif) : appliqué ; réaffectation annotée, `setattr` et `object.__setattr__` relevés et testés ; limite « allure sous un autre nom » écrite à la section 1 du registre.

*Passage 2 de la clôture (13/12/2026)* : expert APPROVED (`L137-expert-2.md`), QC VALIDÉ, clôture journalisée VALIDÉ (base `bf503b4`). Suite PC : 4 450 passés, 5 ignorés (NLG), 0 échec ; test du ticket : 15 passés.
- Amélioration facultative non appliquée : une rustine écrite dans les arguments d'un site existant (allure multipliée, cible conditionnelle) reste invisible au test ; inscrire la fonction d'allure de chaque site la rendrait visible. Limite écrite en section 1 du registre.
- Points à surveiller (expert) : allure de `COMPENSATION` et `ZONE_SURFACE` au `L139` ; une seule loi d'allure du marquage (`follow_intensity`) ; à chaque ticket de comportement, le diff de la section 8 se lit comme la liste des branches ajoutées ou retirées.
- Durée réelle : environ 3 h 50 pour 4 h 25 estimées (− 13 %) : analyse 45 min, registre 50, test 60, correctif A1 35, clôture et documentation 40. Temps machine à part : trois suites complètes, environ 11 min.

*Passage 3 (13/12/2026, de forme)* : le verrou de commit exige `CLAUDE.md` parmi les fichiers revus (ligne « Garde-fous », puis ligne « Attendu » avec le compte PC du 13/12/2026) ; expert APPROVED (`L137-expert-3.md`), clôture journalisée VALIDÉ sur `tests/test_registre_couches_v2.py` et `CLAUDE.md`.
