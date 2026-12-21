# L152: Faute au tacle liée à l'issue du duel

**Status:** livré (21/12/2026), validé expert + QC ; phase 2 (défense), ajouté à la fin, avant la porte `L54` (règle 2) ; correctif moteur.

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

## Contrat (21/12/2026, écrit avant toute série et tout code)

**Décision de conception** (DEC-206, Fred niveau 3, validée par le propriétaire le 21/12/2026 : « Trois fois moins (Recommandé) » ; plafond « Garder, inscrire en dette (Recommandé) » ; Strength « Accepter (Recommandé) ») : dans `duel.resolve_tackle` seul, faute = min(`TACKLE_FOUL_MAX`, chance brute × k), chance brute = Aggression × approche × glissé avant plafond, k = k_g si le tirage de réussite gagne, k_r sinon (même tirage, aucun tirage ni lecture d'attribut ajouté) ; ρ = k_g / k_r = 1/3 ; k_r = 1 / (1 − (1 − ρ)·s_w) = 1,402 et k_g = 0,467, avec s_w = 0,430 (réussite moyenne pondérée par la chance brute, mesure M1 sur `L146-faute-100.json`, 4 314 tacles ; remesuré sur la base « avant » : 0,441, voir l'amendement en commentaire). La moyenne se conserve sur la population des tacles, pas tacle par tacle (sinon Tackling n'agirait pas sur la faute, contraire à DEC-046).

**Test de légitimité** (DEC-113, DEC-144) : ρ est un `paramètre de loi` (forme de la loi entre ρ = 1, loi actuelle, et ρ = 0, aucune faute sur un tacle gagné) ; sens sourcé (loi 12 de l'IFAB : toucher le ballon d'abord ne rend pas le tacle régulier ; Tscholl et al. 2007, Br J Sports Med 41 suppl. 1 : tacles où le ballon est joué d'abord moins sanctionnés, p < 0,01) ; valeur sans source chiffrée, à calibrer (CAL-01). s_w : normalisation dérivée de ρ, recalculée au `L80` avec la base. Ablation : ρ = 1 redonne le défaut du `L146` ; ρ = 0 contredit la loi 12. Inscription au registre `CON-01` dans ce ticket.

**Effets acceptés** : Tackling agit indirectement sur la faute (99 contre 11, Strength 55, de face : environ 2,3 fois moins de fautes à Aggression égale) ; Strength du porteur augmente indirectement les fautes subies (il fait rater plus de tacles), sans nouvelle lecture d'attribut. Plafond 0,90 sans source gardé : dette D-53 (masse écrêtée 5,4 %, fautes attendues − 2,7 %, M1).

**Classification :** local (cause unique : la faute tirée sans lien avec l'issue ; une fonction, une couche).

**Critères (graines 0 à 99, PC ; base « avant » remesurée sur le PC à la révision de départ, DEC-155 ; sonde `L152-sonde-faute.py`, copie de celle du `L146` avec l'import de `scripts.processus` en premier) :**
- **C1 (principal)** : dans chacun des trois tiers d'Aggression (tiers de la base de faute), part de faute des tirages gagnants sous celle des tirages ratés, IC à 95 % disjoints (rééchantillonnage des matchs). Contrôle de l'instrument sur `L146-faute-100.json` : C1 en échec dans les trois tiers (attendu).
- **C2 (mise en œuvre)** : rapport observé (fautes / chance brute) des gagnants sur celui des ratés, tacles sous le plafond, dans 1/3 ± 0,07. Contrôle sur le `L146` : 1,089 (attendu ≈ 1).
- **C3 (garde, jamais une cible)** : fautes de tacle par match dans max(± 5 %, ± 1,96·SE de la différence appariée par graine) de la valeur « avant ». Attendu par M1 : − 2,7 %.
- **Banc** : `bench_series --comparer` avec `--criteres "fautes par match;tacles gagnés par match"` (déclarés avant la série) ; batterie des 12 indicateurs (`docs/agents/portes.md`) rapportée.
- **Témoins** (règle 4, lus, jamais visés) : buts, tirs, face-à-face, coups francs, penalties, récupérations effectives par tacle, rapport des fautes par derrière et de face (debout ; L146 : 1,80).
- **Tests unitaires** : facteur k_g / k_r selon l'issue (tirage piloté), plafond appliqué une seule fois, Tackling 99 sous Tackling 11 en chance de faute attendue à Aggression égale ; registre des couches, carte des attributs et test « attribut 99 contre 11 » mis à jour.

**Critère d'arrêt :** échec de C1, de C2 ou de C3 : arrêt et retour au propriétaire (avis de Fred d'abord), sans seconde version.

## Résultats (21/12/2026, PC, graines 0 à 99, base `f7bf4354`)

**Code** : `v2engine/duel.py` seul : `_tackle_chances` (réussite et faute brute), `tackle_probabilities` inchangée en sortie (faute avant l'issue, plafonnée), `tackle_foul_given_outcome` (nouvelle, facteur selon l'issue, plafond une fois), `resolve_tackle` (faute lue sur l'issue du même tirage, deux tirages comme avant) ; constantes `TACKLE_FOUL_OUTCOME_RATIO` 1/3, `TACKLE_FOUL_WEIGHTED_SUCCESS` 0,441, facteurs dérivés 0,472 et 1,416.

**Sonde** (`L152-avant-sonde-100.json` / `L152-apres-sonde-100.json`, analyses `L152-*-sonde-analyse.log`) :
- **C1 tenu** : faute | gagné contre faute | raté, tiers d'Aggression bas 12,0 % [9,0 ; 15,2] contre 40,7 % [37,8 ; 43,5] ; milieu 23,3 % [19,7 ; 26,9] contre 69,5 % [66,3 ; 72,6] ; haut 32,2 % [28,8 ; 35,7] contre 81,4 % [78,6 ; 84,0] (avant : 27,2 / 25,2 ; 46,7 / 49,9 ; 67,0 / 66,2, IC recouvrants).
- **C2 tenu** : rapport observé 0,330 (cible 1/3 ± 0,07 ; avant 1,043).
- **C3 tenu** : fautes de tacle 21,29 → 21,54 par match, + 1,2 %, bande ± 5,0 % (max(5 %, 1,96·SE apparié)). Écart à la prévision (− 4,0 %) : les tacles tentés montent (44,95 → 46,34, + 3,1 %, dans la bande), le défenseur gardant le ballon plus souvent.
- Témoins : gains annulés par la faute 9,52 → 4,57 par match ; récupérations effectives par tacle 0,202 → 0,304 ; rapport des fautes par derrière / de face (debout) 1,898 → 1,705 (repère Tscholl 2007 : environ 1,7, non visé).

**Banc** (`L152-avant-100.json` / `L152-apres-100.json`, `L152-comparaison.log`, critères déclarés « fautes par match ; tacles gagnés par match ») : fautes par match + 0,39 [− 0,63 ; + 1,41] (+ 1,6 %, non significatif) ; tacles gagnés (sans faute) par match 9,08 → 14,08, + 5,00 [+ 4,31 ; + 5,69] (+ 55 %, effet attendu du correctif). Bilan : 3 918 indicateurs, 14 significatifs après contrôle des fausses découvertes.
- **Batterie des 12 indicateurs** : toutes dans leur bande (compacité − 0,0 %, distance défense-milieu + 0,1 %, hauteur du bloc + 0,9 %, pressings suivis d'une récupération + 1,9 %, couverture du presseur − 0,4 %, défense préventive − 0,7 %, tirs adverses dans les 15 s d'une perte + 3,1 % (bande 8,7 %), hors-jeu + 10,0 % (bande 14,2 %), sprint + 0,3 %, buts − 6,7 % (bande 9,4 %), tirs par équipe − 1,1 %, face-à-face − 2,2 %).
- **Témoins (règle 4)** : buts 6,26 → 5,84 par match (− 6,7 %, dans la bande) ; tirs par équipe − 1,1 % ; face-à-face − 2,2 % ; coups francs + 4,8 % (bande 5,2 %) ; penalties sur tacle 0,54 → 0,36 par match (− 33 %), **hors de sa bande** (− 33 % contre ± 29,6 %), effectif faible (54 contre 36 sur 100 matchs), non significatif après contrôle des fausses découvertes au banc (penalties − 0,14 par match [− 0,26 ; − 0,015]), dans le sens du réel (environ 0,3 par match) ; lu, jamais visé ; à relire à la porte 2.

**Déterminisme** : deux exécutions indépendantes du même code (banc et sonde, enveloppe neutre) : buts et tacles identiques match par match, 100 sur 100, avant comme après.

**Tests** : `tests/test_v2engine_faute_issue_tacle.py` (nouveau, 6 tests : rapport et moyenne pondérée, facteur selon l'issue et plafond unique, tirages pilotés, aucun tirage ajouté, Tackling 99 sous Tackling 11 à Aggression égale, rapport 1/3 sur 6 000 tirages) ; adaptés à la règle nouvelle : `test_v2engine_tacle_approche.py` (fautes de face et par derrière : attendu calculé selon l'issue, 0,29 et 0,68), `test_v2engine_tacle_contre.py` (même gagnant, faute lue selon l'issue).

**Suite complète** (PC, en parallèle, 18 processus) : 4 553 passés, 5 ignorés, 1 échec attendu (`test_gardes_dettes.py::test_current_series_matches_the_engine` : série périmée après le changement de `v2engine/`) ; série « après » enregistrée au registre `docs/agents/gardes-dettes.json` (empreinte `1c80f055…`), gardes rejouées : 7 passés ; total **4 554 passés, 5 ignorés** (4 548 + 6 nouveaux). Batterie officielle (`scripts.porte batterie`, `L152-batterie.log`) : 12 vertes, 0 alerte.

**Test « attribut 99 contre 11 »** (`tests/test_attribut_99_contre_11.py`) : aucune modification requise : aucune lecture d'attribut nouvelle, et son rejeu exclut les chances de réussite des gestes (docstring) ; l'effet de Tackling sur la faute est couvert par le test unitaire `test_good_tackler_fouls_less_at_equal_aggression` ; la suite le passe.

**Documentation** : carte des attributs (Tackling, Aggression, Strength), registre des couches (duel), registre des constantes (deux lignes, `paramètre de loi`), DEC-206 et son amendement, dette D-53.

## Estimation

Contrat et proposition de la constante 40 min ; développement 40 ; tests (unitaires, registre, carte, test 99 contre 11) 50 ; série avant/après, sonde et rapport 45 ; clôture complète 80. **Total 4 h 15**, confiance moyenne. Légèrement au-dessus du seuil indicatif de 4 h : non découpé (une seule fonction, un seul mécanisme). Temps machine, hors total : séries avant/après (2 × 10 min), sonde (environ 25 min), suite complète (environ 7 min).

**Temps réel** (21/12/2026) : contrat, avis de Fred, M1 et décisions 35 min ; développement 20 ; tests et documentation 35 ; séries, sonde et rapport 30 ; clôture 30. **Total 2 h 30** contre 4 h 15 estimées (− 41 %). Cause : sonde reprise du `L146` (critères ajoutés en 40 lignes), code limité à une fonction, rédaction faite pendant les séries, clôture en deux passages courts (réserves de rédaction seulement). Temps machine, hors total : sondes 2 × 12 min, bancs 2 × 13 min, suites 2 × 6 min.

## Comments
- 15/12/2026, création (session du `L146`) sur décision du propriétaire : « (a) Lier faute et issue (Recommandé) ».
- 21/12/2026, lancement : avis de Fred (niveau 3), mesure M1 (s_w = 0,430 ; écrêtement 5,4 % à ρ = 1/3), décisions du propriétaire (DEC-206), dette D-53, contrat écrit avant la série.
- 21/12/2026, amendement avant la série « après » et avant le code (application de DEC-206, s_w « mesuré ») : base « avant » remesurée sur le PC à `f7bf4354` (`L152-avant-sonde-100.json`, 100 matchs) : 44,95 tacles et 21,29 fautes de tacle par match (L146 : 43,14 et 20,08) ; s_w = 0,441 sur cette base (0,430 au L146) ; valeurs retenues : k_r = 1 / (1 − (2/3)·0,441) = 1,416, k_g = 0,472. Prévision (même calcul que M1) : faute | gagné 0,240, faute | raté 0,605, gains annulés 4,46 par match sur 18,60 (9,52 avant), masse écrêtée 5,5 %, fautes de tacle − 4,0 % (garde C3 : max(± 5 %, ± 1,96·SE), proche du bord). Instrument sur la base : C1 en échec dans les trois tiers, C2 = 1,043 (attendu ≈ 1).
- 21/12/2026, clôture, passage 1 : expert APPROVED_WITH_RESERVATIONS (A1 RÉDACTION : type de `TACKLE_FOUL_WEIGHTED_SUCCESS` au registre, corrigé en « normalisation dérivée » ; A2 RÉDACTION : penalties hors de leur bande à écrire, corrigé, et facteur raté harmonisé à 1,416 ; A3 facultatif : test 99 contre 11 sans modification requise, écrit) ; QC VALIDÉ (réserves de rédaction : test 99 contre 11, penalties, citation de DEC-206 dans le code, déjà présente au commentaire des constantes).
- 21/12/2026, clôture, passage 2 : expert APPROVED (A1, A2 et A3 vérifiés) ; QC VALIDÉ ; décision de clôture VALIDÉ (`cloture.py decision`). Points à surveiller (expert) : s_w à recalculer au `L80` (périmé par les lots qui touchent la réussite du tacle, `L187`), penalties à la porte 2, part de faute des tacles gagnés (24,5 %) avec la base au `L80`, dette D-53. Classification locale : fusion dans `main` sur GO du propriétaire.
- 21/12/2026, report seul sur `main` (GO du propriétaire : « GO pour reporter le L152 seul sur main (cherry-pick du commit 4d51b038) et relancer la série de 100 matchs sur main avant toute fusion ») : branche `claude/v2-realisme-L152-main` depuis `d58e17ed`, code reporté sans conflit (identique au code revu), conflits documentaires seuls, résolus en gardant `main` et en ajoutant les seules entrées du `L152`. Mesures sur `main` (PC, graines 0 à 99) : base `main` = `L142-cand-banc-100.json` (même empreinte de moteur `58d10bcc…`) et sonde `L152-main-avant-sonde-100.json` (46,64 tacles, 21,65 fautes de tacle par match, s_w 0,438) ; après : C1 tenu (faute | gagné 14,2 / 22,0 / 30,9 % contre faute | raté 38,8 / 67,0 / 81,1 %, IC disjoints), C2 tenu (0,342), C3 tenu (21,65 → 20,72, − 4,3 %, bande ± 5 %) ; gains annulés 4,61 par match ; tacles gagnés + 4,94 [+ 4,19 ; + 5,69] ; fautes par match − 1,11 [− 2,10 ; − 0,12] ; penalties sur tacle + 0,19 [− 0,01 ; + 0,39]. Batterie (`L152-main-batterie.log`) : 11 vertes, 1 alerte : hors-jeu − 11,8 % (4,66 → 4,11, bande ± 10,9 %) ; rejeu sur les graines 100 à 199 (`L152-main-batterie-g100-199.log`) : 0 alerte, hors-jeu + 7,5 % (bande ± 12,7 %). Décision du propriétaire (21/12/2026) : « Bruit, on continue (Recommandé) ». Registre des gardes : série courante `L152-main-apres-100.json` (empreinte `fc348501…`). Suite (PC, copie de `main` + `L152`, 18 processus) : 4 542 passés, 5 ignorés.
