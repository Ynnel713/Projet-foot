# L150: Place côté but après une perte : qui revient derrière le ballon, et pourquoi (diagnostic)

**Status:** à faire (14/12/2026) ; phase 2 (défense), ajouté à la fin, avant le `L54` (règle 2) ; diagnostic, aucun code moteur ; **reporté après la calibration** — décision du propriétaire du 17/12/2026 (DEC-082) ; **avancé en phase 4** (propriétaire, 28/12/2026 : « oui aux cinq points », DEC-323 ; dettes D-89 et D-118)

**Dette portée :** D-89 (24/12/2026, DEC-268) : tir adverse dans les 10 s d'une perte à 35 m ou moins de son but, bien plus fréquent qu'au réel (`docs/DETTES.md`) ; à la porte 3, le propriétaire dit s'il avance ce ticket.

**Origine :** `L140c` (retrait de la rustine R10, `RETURN_BEHIND_M` du `10m3`), décision du propriétaire du 14/12/2026 : « GO, retire R10 », sur l'avis de Fred (niveau 3). Sans R10, après une perte dans son camp, il y a 0,84 joueur de moins derrière le ballon 5 s plus tard (5,46 → 4,63) et l'adversaire tire 14 % plus souvent dans les 15 s (buts dans le bruit) ; les ailiers et milieux offensifs sprintent nettement moins (course au-dessus de 19,8 km/h AD − 9,5 %, sprints AD − 12 %) : R10 imposait le retour à tout joueur devant le ballon, sans lecture de la menace (100 matchs, PC).

**Questions (couche de la cause à établir, Fred) :**
1. la place visée dans le bloc en transition défensive (`bloc.Bloc.target`) reste-t-elle devant le ballon quand celui-ci est dans son camp, et à quelle fréquence, par poste ;
2. ou le joueur doit-il décider lui-même de revenir côté but selon la menace sur sa zone ou sur son adversaire direct (lecture du danger) ; quels joueurs reviennent dans le jeu réel (repères), lesquels contre-pressent ou restent en appui ;
3. quels attributs, sans en ajouter un à l'allure du repli (Work Rate, Anticipation déjà lus ; règle R1, `docs/CARTE_ATTRIBUTS_V2.md`), et quelle part des sprints retirés la correction propre doit reprendre.

Voisins, non rouverts : `L105` (moment de la bascule de toute l'équipe), `L108b` (allure du repli, urgence), `L138b` (allure du repli, Teamwork) ; chantier charge (la charge est un effet, pas la cause).

**What to build :** sonde hors moteur (sans code moteur) répondant aux questions 1 à 3 ; proposition de correction à la cause soumise au propriétaire (avis de Fred d'abord), toute constante nouvelle proposée avant le code.

**Interdit :** distance, marge ou exception posée sur le symptôme (règle « Aucune rustine ») ; cible de volume (buts, tirs) avant `L80`.

**Classification :** diagnostic (mesure seule) ; le correctif éventuel sera classé à son contrat (systémique attendu). **Critère d'arrêt :** à poser au contrat, avant la série.

**Blocked by :** porte 1 (`L142`). **Bloque :** `L54`.

## Estimation

Contrat 20 min ; sonde 1 h ; lecture et rapport 45 min ; clôture allégée 40 min. **Total 2 h 45**, confiance faible. Temps machine, hors total : sonde des transitions et banc, 100 matchs (environ 40 min, PC).

## Comments
- 14/12/2026, création (session du `L140c`) sur décision du propriétaire : « GO, retire R10 ».
