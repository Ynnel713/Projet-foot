# L152: Faute au tacle liée à l'issue du duel

**Status:** à faire (15/12/2026) ; phase 2 (défense), ajouté à la fin, avant la porte `L54` (règle 2) ; correctif moteur.

**Origine :** `L146` (diagnostic, livré le 15/12/2026) : la faute est tirée sans lien avec l'issue du tacle (duel.py:365-369) ; à Aggression égale, un tacle qui prend le ballon est sifflé autant qu'un tacle raté ; 8,55 tacles gagnés annulés par match sur 16,92 ; 46,5 % des tacles en faute. Décision du propriétaire du 15/12/2026 sur Q-L146 : « (a) Lier faute et issue (Recommandé) » (DEC-046).

**Ce que verra le spectateur :** un tacle qui touche le ballon en premier sera rarement sifflé ; un tacle raté, qui fauche le joueur, le sera plus souvent ; à agressivité égale, un bon tacleur commettra un peu moins de fautes qu'un mauvais ; le nombre total de fautes de tacle reste le même.

**What to build :**
- Dans `duel.resolve_tackle` seul (une couche, aucun multiplicateur ailleurs) : la chance de faute dépend de l'issue du tirage de réussite, plus faible si le tacle gagne, plus forte s'il rate, à chance moyenne de faute par tacle inchangée.
- L'écart de risque entre tacle gagnant et tacle raté est une **constante produit** : proposée chiffrée au propriétaire (avec l'avis de Fred et un repère) avant d'être codée.
- Le Tackling agit alors indirectement sur la faute (la règle du ticket 30 du 04/11/2026 est levée pour ce correctif, décision du propriétaire du 15/12/2026) ; registre des couches, carte des attributs (R1 relue sur l'effet cumulé) et test « attribut 99 contre 11 » mis à jour.

**Critères (à déclarer au contrat, avant la série ; sonde du `L146` rejouée, graines 0 à 99, PC) :**
- Part de faute parmi les tacles dont le tirage gagne nettement sous celle des tirages ratés, à base égale (tiers d'Aggression), IC disjoints.
- Garde de non-dégradation : fautes de tacle par match dans une bande de ± 5 % autour de la référence (20,1 au `L146`), jamais une cible.
- **Témoins** (règle 4, lus, jamais visés) : buts, tirs, face-à-face, coups francs et penalties.

**Test de légitimité au contrat, avant tout code (audit de la feuille de route du 18/12/2026, lot 3, DEC-144 ; `docs/AUTHORED_RULES.md`, section 2 ; DEC-113) :** l'« écart de risque entre tacle gagnant et tacle raté » est classé au contrat dans un des types du registre (`docs/REGISTRE_CONSTANTES.md`) : **loi** (`paramètre de loi` : il règle la forme d'une loi continue branchée sur les attributs ; le contrat dit s'il s'applique à l'issue tout ou rien du tirage ou à sa marge continue), **constante physique sourcée** (repère réel : part des tacles sifflés selon qu'ils touchent le ballon ou non), ou **constante de réglage** (rustine candidate). Sa validation par le propriétaire (constante produit) ne suffit pas à le légitimer (DEC-113). Seuil ou constante de réglage sans attribut ni repère réel : **le ticket est refusé**. Constante retenue : inscrite au registre `CON-01` avec son type, sa justification et son test d'ablation, dans le même ticket.

**Interdit :** recaler `_FOUL_BASELINE` ou viser un nombre de fautes (base et nombre de tentatives renvoyés au `L80`) ; seuil sans attribut ni repère.

**Classification :** local (une fonction, une couche ; cause unique : la faute tirée sans lien avec l'issue). **Critère d'arrêt :** à poser au contrat ; échec du critère principal ou garde hors bande : arrêt et retour au propriétaire (avis de Fred d'abord).

**Blocked by :** porte 1 (`L142`) ; `L146`. **Bloque :** `L54`.

## Estimation

Contrat et proposition de la constante 40 min ; développement 40 ; tests (unitaires, registre, carte, test 99 contre 11) 50 ; série avant/après, sonde et rapport 45 ; clôture complète 80. **Total 4 h 15**, confiance moyenne. Légèrement au-dessus du seuil indicatif de 4 h : non découpé (une seule fonction, un seul mécanisme). Temps machine, hors total : séries avant/après (2 × 10 min), sonde (environ 25 min), suite complète (environ 7 min).

## Comments
- 15/12/2026, création (session du `L146`) sur décision du propriétaire : « (a) Lier faute et issue (Recommandé) ».
