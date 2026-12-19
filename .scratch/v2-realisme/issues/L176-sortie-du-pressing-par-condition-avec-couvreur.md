# L176: Sortie du pressing par condition, avec couvreur (lot conditionnel)

**Status:** **retiré** (19/12/2026), par sa règle de retrait : couvreur du `L173` retiré le 19/12/2026 (décision du propriétaire « Retirer le couvreur », DEC-157) ; D-35 redevient un symptôme de D-36 (porteur `L182`, DEC-158), D-19a revient à `PER-01`. Ancien statut : à faire, **conditionnel** (18/12/2026) : ne démarre que si `L175` (base d'engagement) et `L173` (couvreur du presseur) sont activés par la porte 1 (`L142`) et livrés ; retiré si l'un des deux est retiré, sans ligne orpheline ; phase 2 (défense), avant la porte 2 (`L54`) ; créé par l'audit de la feuille de route du 18/12/2026, lot 5 (chaîne Pressing), sur décision écrite du propriétaire du 18/12/2026 (« L176 — « Sortie du pressing par condition, avec couvreur » (phase 2, 2 h 30, conditionnel, Attend : L175, L173) ») : dérogation à DEC-108 point 1 (règle 3 du `L136`), valable pour ce seul ticket (DEC-149). Seul ticket conditionnel de son lot porteur (D-35 ; DEC-108 point 2).

**Origine :** D-35 (`docs/DETTES.md`) ; `L08c` (DEC-074) et `L170` (DEC-126) : la sortie du pressing d'équipe par condition tient ses critères de pressing mais desserre le bloc et découvre le presseur dans la moitié adverse ; deux essais retirés, même signature que le `L08d` (D-36). Leçon écrite : aucune quatrième règle de sortie avant que le rôle couvreur existe. Chaîne Pressing (DEC-149, ordre corrigé par la réponse du propriétaire à la réserve A3) : couvreur (`L173`) → base (`L175`) → **sortie par condition (`L176`)** → style (`L174`). Dette D-19a (`TRIGGER_S`, 5 s fixes).

**Ce que fera le joueur :** le pressing d'équipe ne dure plus 5 s fixes : un joueur lâche l'adversaire qu'il n'atteint plus avant la passe, et tous se replacent à l'arrêt de jeu ; derrière le presseur, le couvreur (`L173`) reste en place, et le bloc ne se desserre plus quand les suiveurs lâchent.

**What to build :** rejouer, sans la réécrire, la règle de sortie du `L08c` (DEC-074 : temps d'arrivée au porteur, distance au ballon, densité adverse ; texte dans `scripts/sonde_courses_pressing.py`, mode contrefactuel) complétée par la partie (a) de DEC-122 (fin de l'épisode à l'arrêt de jeu, `L170`), sur la base de `L175` et avec le couvreur de `L173` ; `TRIGGER_S` retiré si la signature change.
- **Palier d'entrée sans code moteur**, comme au `L170` : la règle rejouée dans le mode contrefactuel de la sonde, 100 matchs, graines 0 à 99, PC ; le code moteur seulement si la signature change au palier.
- **Prérequis mesuré avant le palier** : critère de `L173` atteint, couverture du presseur dans la moitié adverse au niveau du témoin de la moitié propre (même mesure, même série, ± 5 %) ; 85 % reste un repère indicatif (décision du propriétaire du 18/12/2026, question 3 : « Prérequis = couverture en haut au niveau de la moitié propre (critère de L173, même mesure, ±5 %) ; 85 % reste un repère indicatif. »). Repères à ne pas confondre : 0,604 est la couverture **toutes moitiés** (série avant du `L170`) ; en moitié adverse, la base est de 0,32 à 0,45 (défense placée 0,334 ; 0,235 était la valeur **avec** la règle du `L170`, retirée) ; le témoin de la moitié propre, où le rôle existe, est d'environ 0,78, sous 85 %. Si le prérequis n'est pas atteint après `L173`, ce lot ne démarre pas et le constat revient au propriétaire.
- **Test de légitimité au contrat, avant le code** (DEC-144, DEC-148) : chaque terme de la condition de sortie est classé (loi, constante physique sourcée, constante de réglage) ; une constante de réglage sans attribut ni repère réel fait refuser le ticket (DEC-113).

**Interdits :** aucune quatrième règle de sortie (leçon des `L08c`, `L170`, `L08d`) : la règle rejouée est celle du `L08c` complétée de (a), rien d'autre ; aucune durée fixe de remplacement ; aucun seuil (D-17, D-19).

**Règle de décision (binding, DEC-108 point 3), déclarée avant la série :**
- **Signature changée** : le bloc ne se desserre plus (compacité autour du ballon dans ± 5 %, strates du `L170` définies par un état identique dans les deux séries, DEC-127) et le presseur reste couvert au niveau du prérequis (témoin de la moitié propre, ± 5 %) et la durée médiane des épisodes va vers 4–6 s, queue (9e décile) de 10–12 s au plus (critère déplacé de `L175`, réserve A2, réponse du propriétaire du 18/12/2026 : « Témoin L175, critère L176 (Recommandé) ») → D-35 close ; la durée fixe de 5 s (`TRIGGER_S`, D-19a) devient une loi ; code gardé.
- **Signature inchangée** (même desserrement qu'aux `L08c` et `L170`) : D-36 mal résolue par `L173` → code retiré, re-diagnostic de D-36 ; pas de quatrième règle.
- **Ambigu** (intervalles à 95 % qui chevauchent la bande) : rejeu sur les graines 100 à 199, puis propriétaire.

**Critères :** ceux du `L170`, rejoués sur la nouvelle base : contre-pressings au-delà de 10 s (cible C3 ≤ 5 %), durée des épisodes de pressing d'équipe (médiane 4–6 s, queue ≤ 10–12 s ; base 8,3 s en moyenne, `L171`), compacité et couverture dans ± 5 % y compris dans les strates sans pressing, défense préventive (`09g`) dans ± 5 % ; calcul de puissance déclaré avant la série (DEC-148 point 3). Témoins obligatoires (règle 4 du `L136`) : buts, tirs, face-à-face, jamais une cible.

**Classification :** systémique (cause : durée fixe du pressing d'équipe ; effets sur la compacité, la couverture et les sorties). Attend la porte 2 (`L54`). **Critère d'arrêt :** règle de décision appliquée (signature changée : code gardé ; inchangée : retrait et re-diagnostic) ; sinon retour au propriétaire.

**Retrait :** si `L175` ou `L173` est retiré à `L142`, ce lot est retiré (ligne retirée du tableau) ; D-35 redevient un symptôme de D-36, statuée avec elle à `L142` ; D-19a revient à `PER-01`.

**Blocked by :** `L175`, `L173`. **Bloque :** porte 2 (`L54`) ; `L174` (style, phase 5).

## Estimation

2 h 30 de travail effectif : analyse et contrat 20 min, palier sans code et code 40 min, tests 30 min, série et lecture 40 min, clôture 20 min. Confiance : moyenne (la règle existe et se rejoue ; dépend de `L173`). Machine à part : palier de 100 matchs (environ 15 min) puis séries avant et après de 100 matchs appariés (environ 25 min, PC, 18 processus).

## Comments

- 18/12/2026, Claude : créé par l'audit de la feuille de route, lot 5, chaîne Pressing (DEC-149).
- 19/12/2026, Claude (porte 1, DEC-154) : option (b) retenue, D-36 option B : conditions remplies côté porte (`L173` et `L175` activés) ; démarre après leur livraison ; reste retiré si l'un des deux est retiré.
