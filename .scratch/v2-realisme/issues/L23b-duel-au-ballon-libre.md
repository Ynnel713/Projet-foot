# L23b: Duel au ballon libre au sol

**Status:** à faire

**Origine :** découpage du lot `L23` au lancement, décision du propriétaire du 20/12/2026 : « Oui au découpage en trois tickets, dans l'ordre L23a → L23b → L23c, chacun avec une seule série avant/après. » Phase 2 (défense), rang du lot `L23` ; deuxième des trois. Reprend `v2-realisme/11t` (`.scratch/v2-realisme/issues/11t-ballon-dispute-au-sol.md`, fusionné dans `L23`).

**Blocked by :** `L23a` (portée du tacle, utilisée par le duel).

**Ce que fera le joueur :** quand deux adversaires arrivent ensemble sur un ballon libre au sol, un duel se joue au lieu que le premier arrivé le prenne d'office : gain net (puis First Touch comme aujourd'hui), ballon contré entre les deux (il repart libre, déviation au contact du `05d`), ou faute (règle du tacle selon l'angle et la vitesse, `11d`, prudence de surface, `21c1`). Les chances dépendent de l'avance à l'arrivée, de l'élan, de l'équilibre, puis de Strength et de l'engagement.

## Conditions du propriétaire (20/12/2026), avant tout code

« L23b : la « fenêtre courte » du duel est une loi (temps d'arrivée, élan, Strength, Aggression), pas une durée fixe ; écrire l'indicateur qui mesure l'effet attendu (DEC-185) avant la série. »

## Contrat à écrire au lancement, avant le code

- Base mesurée d'abord (ballons libres au sol disputés par deux adversaires, fréquence et issues actuelles), sonde validée (DEC-185, DEC-187).
- « Fenêtre » du duel : loi continue des temps d'arrivée, de l'élan, de Strength et d'Aggression ; aucune durée fixe ; test de légitimité de `docs/AUTHORED_RULES.md` et scènes S1 à Sn avant le code ; R1 (`docs/CARTE_ATTRIBUTS_V2.md`) : aucune seconde lecture d'un attribut déjà lu par le tacle (`11d`) ou le contrôle.
- Effet attendu à l'écran et indicateur qui le mesure, en une ligne (DEC-187), écrits avant la série.
- Garde de non-dégradation (batterie de `docs/agents/portes.md`, bande DEC-155) ; buts, tirs et face-à-face en témoins (règle 4).
- Classification (local ou systémique) et critère d'arrêt au contrat.

## Acceptance criteria

- [ ] Contrat, test de légitimité, scènes et indicateur écrits avant le code
- [ ] Une série avant/après (100 matchs, PC), retrait si échec
- [ ] Registre `CON-01` et registre des couches mis à jour
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée

## Estimation

Analyse et base 40 min ; contrat, scènes, indicateur 40 min ; code et tests 50 min ; série, lecture et rapport 30 min ; total **2 h 40**. Confiance : moyenne. Hausse de 20 min sur le `11t` (2 h 20) : indicateur DEC-187 et scènes avant le code. Machine (hors total) : base, une série avant/après, suite complète.

## Comments
