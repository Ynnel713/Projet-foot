# L187: Gêne = temps d'arrivée

**Status:** découpé le 26/12/2026 (DEC-290) : [`L187a`](L187a-gene-temps-d-arrivee-mesure.md) (mesure seule, positive) puis [`L187b`](L187b-gene-temps-d-arrivee-code.md) (code essayé puis retiré, DEC-293 ; D-48 portée par le `L21`) ; cette fiche garde le cadrage d'origine

**Origine :** lot créé le 20/12/2026 par décision du propriétaire (DEC-200), suite du `L23b` (DEC-199, dette D-48) : « Crée un lot systémique « gêne = temps d'arrivée » (numéro libre), porteur de la dette « la gêne ignore la vitesse d'approche », phase 3 (ou après L54 — rang selon le classeur), vague 1. Contenu : une seule définition de la gêne (distance → temps d'arrivée), scènes de test, test de légitimité avant code, aucun seuil fixe. Il ne démarre pas avant la porte 2 verte. » Phase 3, rangé en fin de phase avant sa porte `L106` (règle 2 de l'ordre unique des phases), vague 1.

**Classification :** systémique (une mesure partagée par plusieurs couches : contrôle, délai de réception, erreur de passe, décisions, remises en jeu, perception) ; fusion après la porte de sa phase.

**Blocked by :** porte 2 (`L54a`) verte, `L196`, `L54b2a`, `L54b2b`, lots D-88 et D-87 (DEC-272), `L54c` (DEC-268) ; `L164c` (même grandeur, phase 3, DEC-253, 23/12/2026 ; `L164c2` fait le 25/12/2026, `L164d`, cible en mouvement, le 26/12/2026 : `movement.time_to_meet_s` donne le temps pour rejoindre un joueur en mouvement).

**Dettes portées :** D-48 et D-43 (`docs/DETTES.md`) ; D-43 ajoutée le 21/12/2026 (`L23c`, DEC-202, décision du propriétaire : « L187 porte D-43 et D-48 »), avec sa contrainte : toute réduction du rayon de tacle se fait en un seul lot avec la distance d'arrêt du presseur et la zone du tacle glissé ; relit aussi la part « duel non tranché » de D-49 (grappes : 11 782 épisodes de 1 s et plus sur 13 249 sans duel tracé au `L23c`).

**Ajoutées à la porte 2 (24/12/2026, DEC-265, propriétaire) :** D-49, part du presseur, du couvreur et du duel non tranché (« L187, puis porte 3 (Recommandé) ») : ce lot rejoue la sonde des grappes (`l23c_sonde_melees.py`) contre `L54a2-cand-grappes-100.json` (7,61 %) ; D-46 (temporiser), lecture seule, hypothèse écrite avant, dépassement sur une fenêtre fixe.

**Dette D-82 (DEC-256, DEC-257, 24/12/2026) :** ce lot la porte, avec rendez-vous **bloquant** à la porte 3 (`L106`). Mesure : pressings suivis d'une récupération en 5 s, référence porte 1 (0,2075) sans exception. Effet attendu : un presseur qui arrive vite gêne plus tôt le porteur. Le chiffre n'est jamais réglé pour lui-même (règle d'or) ; s'il ne remonte pas, le propriétaire tranche à la porte 3. Relue au `L164c2` : 0,156 (− 25 % contre la porte 1) ; au `L164d` : 0,159 (− 23 %). **Étape 1 (M2, DEC-287)** : moteur d'avant le `L164c2`, graines 0 à 99, lecteurs admis par l'ancienne loi et refusés par la loi B, part qui coupe réellement et distance au contact ; dans les deux moteurs, récupérations après pressing par cause (lecteur, autre passe, tacle, contrôle raté, reste). Au moins 7 récupérations par match expliquées (la moitié de 14) : cause établie, question de la portée du lecteur au propriétaire ; sinon, cause non établie.

**Ce que fera le joueur :** un défenseur qui fonce sur le joueur en train de contrôler, passer ou décider le gêne davantage qu'un défenseur planté à la même distance, parce qu'il peut l'atteindre plus tôt ; la gêne se lit au temps qu'il faut à l'adversaire pour arriver (élan, Pace, Acceleration, délai de réaction), et non plus à sa seule distance.

## État du moteur (lu le 20/12/2026, `L23b`)

- Gêne commune : `possession.pressure` (`possession.py:150-155`, 1 − d / `PRESSURE_RADIUS_M`, adversaire le plus proche), lue dans 5 fichiers (`possession`, `decision`, `cerveau`, `restart`, `scan`), y compris par le délai de réception (`possession.py:512`), ce qui crée une circularité si la gêne est définie par le délai du receveur.
- Gêne du tir : loi propre en distance (`shooting.shot_pressure`, `shooting.py:146-161`, rayon selon la distance au but, défenseur dans le dos, repères chiffrés du ticket 28a).
- `match` ne lit que le rayon `PRESSURE_RADIUS_M`, pour le journal des décisions (`match.py:1271-1273`).
- Mesure du `L23b` (100 matchs, PC) : sur un ballon au sol disputé, contraste de K selon l'élan de l'adversaire, toutes avances confondues, − 0,3 pt [− 0,9 ; + 0,5] (muet), contrôle positif + 3,5 pt [+ 2,7 ; + 4,4] ; 52,5 % des victoires de l'adversaire passent par un contrôle raté.

## Conditions (avant tout code)

- **Étape 1, diagnostic** (DEC-108 : issues négatif, positif, ambigu écrites avant la série) : mesure des deux gênes (commune et du tir) ; contraste selon la vitesse d'approche stratifié par t_B ; puissance déclarée avant la série (réserve A2 du `L23b`, leçon de la section 9) ; sonde validée (DEC-185, DEC-187) ; puis question « tir inclus ou non dans la loi unique » au propriétaire (réserve A1 du `L23b`).
- **Une seule définition de la gêne** (distance → temps d'arrivée), lue partout où la gêne commune est lue ; jamais un correctif par fichier, jamais une seconde mesure à côté de l'ancienne (registre des couches).
- Loi du temps d'arrivée existante (DEC-076, DEC-188 : `arrival_time_s` + délai de réaction), aucune loi nouvelle du délai (D-44 reste portée par `L164`) ; la circularité avec le délai de réception est résolue au contrat, avant le code.
- Scènes de test S1 à Sn et test de légitimité (`docs/AUTHORED_RULES.md`) avant le code ; aucun seuil fixe ; R1 (`docs/CARTE_ATTRIBUTS_V2.md`) : Pace, Acceleration et le délai de réaction ne sont pas relus ailleurs pour le même effet.
- Effet attendu à l'écran et indicateur qui le mesure, en une ligne (DEC-187), écrits avant la série ; batterie de non-dégradation et bande DEC-155 ; buts, tirs et face-à-face en témoins.
- Une seule série avant/après ; retrait si échec ; pas de variante.
- **Condition d'instrument (DEC-202) :** journal des tacles debout tentés (manqués compris), absent de la trace au `L23c`, avant toute lecture de « peu de tacles tentés ».

## Acceptance criteria

- [ ] Étape 1 (diagnostic) avec ses trois issues, sa puissance et sa sonde validée, avant tout code
- [ ] Question du tir posée au propriétaire, réponse citée
- [ ] Contrat, scènes, test de légitimité et indicateur écrits avant le code
- [ ] Une seule définition de la gêne dans le moteur ; registre des couches mis à jour
- [ ] Une série avant/après (100 matchs, PC), retrait si échec
- [ ] Suite complète passée, compte comparé à l'attendu ; durée réelle relevée

## Estimation

Diagnostic (sonde des deux gênes, puissance, série, lecture) 1 h 30 ; contrat, scènes, test de légitimité 1 h ; code et tests 1 h 30 ; série, lecture et rapport 45 min ; total **4 h 45**. Confiance : faible (circularité avec le délai de réception à résoudre ; périmètre du tir selon la réponse du propriétaire). Au-delà de 4 h : examen du découpage au lancement (diagnostic puis loi). Machine (hors total) : diagnostic, une série avant/après, suite complète.

## Comments
