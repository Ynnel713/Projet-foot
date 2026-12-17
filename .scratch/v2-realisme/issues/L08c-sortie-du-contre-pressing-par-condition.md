# L08c: Sortie du contre-pressing par condition, sans délai fixe

**Lot :** découpage du `L08` (décision du propriétaire du 09/12/2026). Reprend une part du ticket `v2-realisme/13b`.

**Constat (09/12/2026) :** le contre-pressing dure un délai fixe (`defense.TRIGGER_S`, 5 s) ; il ne s'arrête pas parce que les joueurs n'arrivent plus à temps.

**What to build :** le délai est remplacé par une condition de sortie : temps d'arrivée au porteur (qui contient déjà l'énergie depuis le `L08a` : l'énergie n'est pas lue une seconde fois), distance au ballon, densité adverse autour du porteur. Le style Pressing pèse sur cette condition (`L08b`).

**Constantes produit :** à proposer au propriétaire avant le code.

**Blocked by :** `L08a` (livré), `L163` (DEC-075, 17/12/2026).

**Bloque :** `L08b` (DEC-073, 17/12/2026), `L12`, `L13`, `L80`, `L81`.

**Status:** suspendu (17/12/2026) jusqu'au `L163` (DEC-075) ; phase 1, lot L08b-d ; systémique (DEC-074), fusion après la porte 1 (`L142`)

## Estimation

2 h 30 de travail effectif (analyse 30 min, développement 60 min, tests 35 min, intégration 25 min). Confiance : faible. Temps machine à part : une série de 100 matchs avant/après.

## Acceptance criteria

- [ ] Condition de sortie proposée et validée avant le code, sans seuil de minute
- [ ] Durée du contre-pressing qui baisse avec la fatigue (tranches de 15 min), récupérations en 5 s et buts dans le bruit
- [ ] Déterminisme, suite complète, durée réelle relevée

## Comments

**17/12/2026, avis de Fred (niveau 3) et décision du propriétaire (DEC-074) :** la durée fixe disparaît ; à chaque changement de porteur, chaque suiveur engagé (tirage Teamwork existant, un par épisode) garde son receveur s'il arrive à son point de marquage côté ballon avant le ballon (temps d'arrivée, énergie incluse, contre temps de vol de la passe), sinon il lâche et se replie jusqu'au porteur suivant ; fin de l'épisode quand personne ne gagne sa course ou à la récupération ; tous les pressings d'équipe ; aucune constante, aucun tirage, aucun attribut nouveau ; le style viendra au `L08b`. Décision du propriétaire : « GO conditionnel — règle de Fred adoptée, DEC-074. Conditions : · Sonde 10 matchs avant code ; si presque personne ne gagne sa course → retour, pas de code. · Critère principal stratifié par rôle/fatigue (attaquants vs défenseurs) : le critère brut fin vs début est confondu par L08a (défenseurs frais à 0,98). Les défenseurs restent témoins. · Buts, tirs, face-à-face, récupérations rapides : témoins/dashboard, pas critère d’arrêt sur volume avant L80. · Arrêt sur comportement : durée des épisodes, lâcher, courses gagnées ; pas de plafond 5 s, aucune constante ni attribut nouveau. · Style Pressing branché plus tard au L08b (DEC-073), pas ici. Fusion après porte 1. »

**Critères révisés (17/12/2026, conditions du propriétaire, posés avant le code ; les critères de la section ci-dessus sont remplacés) :**
- C0 (sonde d'entrée, 10 matchs, moteur actuel) : part des courses gagnées par les suiveurs engagés aux changements de porteur ; presque nulle -> retour au propriétaire, pas de code.
- C1 (principal, stratifié) : chez les attaquants et milieux qui suivent un pressing, la part des courses gagnées et la durée de leur engagement baissent avec la fatigue (vitesse atteignable rapportée à la pointe, tranches) ; défenseurs en témoins.
- C2 (lâcher) : aucun suiveur engagé ne garde un receveur qu'il ne peut plus atteindre avant le ballon, au changement de porteur (test et sonde).
- C3 (durée des épisodes) : distribution mesurée avant/après, sans plafond ; épisodes longs (porteur qui garde le ballon) relevés et rapportés.
- Témoins (tableau, pas critère d'arrêt) : buts, tirs, face-à-face, récupérations en moins de 5 s (variante collective).
- Classification : systémique ; critère d'arrêt : C1 ou C2 manqué -> arrêt et retour au propriétaire, sans seconde version.

**17/12/2026, sonde d'entrée (C0), moteur actuel, 10 matchs, PC** (`scripts/sonde_courses_pressing.py`, lecture seule ; `.scratch/v2-realisme/mesures/L08c-sonde-entree-10.log` et `.json`) : courses gagnées 8,8 % [8,5 ; 9,0] (n = 49 084) ; receveur déjà suivi 15,1 %, nouveau 5,7 % ; contre-pressing 14,3 %, déclencheurs 8,2 % ; par distance du suiveur à son point : 0-1 m 73,0 %, 1-3 m 53,4 %, 3-6 m 20,9 %, plus de 6 m 0,1 % (76 % des courses) ; vol médian de la passe 1,47 s ; aucun gradient de fatigue (attaquants : moins de 0,90 de la pointe 12,3 %, 0,98 ou plus 11,2 % ; minutes 0-15 12,2 %, 75-90 10,6 %) ; épisodes : la règle aurait fini 47,4 % des contre-pressings au premier changement de porteur (durée médiane 3,10 s contre 3,70 s). Condition de retour atteinte ; cause : `defense.arrival_time_s` compte un départ arrêté (τ ajouté même à distance nulle et pour un joueur lancé). Avis de Fred (niveau 3) et décision du propriétaire (DEC-075) : « GO, pause du L08c et correction du temps d'arrivée d'abord » ; `L08c` suspendu, `TRIGGER_S` gardé, `L163` créé devant lui.
