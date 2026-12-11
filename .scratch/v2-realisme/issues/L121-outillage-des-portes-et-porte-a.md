# L121: Outillage des portes, puis porte A (cœur collectif, bascule comprise)

**Origine :** `L115` (garde-fous, décision du propriétaire du 10/12/2026 : 3 portes avant la calibration, 10 métriques communes et au plus 5 du thème, 100 matchs, alerte rejouée ; « L105 AVANT la Porte A »).

**What to build :**
1. **Outillage** : `docs/agents/portes.md` (métriques et seuils de chaque porte, écrits avant la série, bande de garde, graines 0 à 99 ; rejeu 100 à 199) ; un script qui lit le banc et la sonde `L112b` et rend le tableau de la porte (vert, alerte, rouge), en s'appuyant sur le comparateur assaini (`L115a`, critères déclarés = métriques de la porte). Si possible, banc et sonde en une seule série.
2. **Porte A** : tronc commun (changements de rôle, allers-retours en 2 s, arrêts, cibles ≥ 10 m/s, joueurs figés, coulissement sur 5 s, compacité autour du ballon, distances entre lignes, pressings suivis d'une récupération en 5 s, couverture du presseur) et thème A (buts et xG en transition, buts sur second ballon, ballons libres disputés, hors-jeu, charge par poste). Rapport de porte = tableau de bord (une table ajoutée à `docs/INDICATEURS_V2.md`).

3. **Mesures reprises du `L107`** (absorbé le 10/12/2026, roadmap « portes ») : dimensions du bloc (longueur, largeur, écart entre lignes) en défense et en possession, contre le repère réel 31-46 x 35-48 m ; corrélation entre le déplacement latéral du ballon et celui du bloc (s'ajoute au coulissement sur 5 s) ; **temps de bascule à la transition et sa dispersion dans l'équipe** (garde-fou A5 du `L105` : signal commun, délais dispersés) ; joueurs figés (déjà au tronc commun). Repères réels sourcés ou « non trouvé ».
4. **Base mesurée** (note du propriétaire du 10/12/2026, à appliquer en y arrivant) : la porte A mesure la **base réelle de `main`** (après fusion des tickets du thème A), pas une pointe de branche. **Trace conservée** (A4 de l'expert, roadmap « portes ») : révision de `main`, sorties brutes du banc et de la sonde et tableau de la porte A gardés et cités dans `portes.md`, comme ceux des portes suivantes : la porte D (`L124`) vérifie qu'aucune métrique n'a glissé depuis sa porte.
5. **Outillage réutilisable** : le script et `portes.md` servent tels quels aux portes B, C et D (`L122`, `L123`, `L124`) ; chaque porte n'ajoute que sa liste de métriques de thème.

**Règle :** une métrique est rouge si l'écart est significatif **et** hors de sa bande ; une alerte seule est rejouée sur les graines 100 à 199, puis le propriétaire tranche. Aucun lot du thème suivant ne démarre sans porte verte.

**Joueurs figés (contrat de la porte A, décision du propriétaire du 11/12/2026, ticket `L119d`)** : métrique de la sonde du bloc dans sa définition du `L119d` (immobile plus de 1 s après le départ de sa place ; l'ancienne comptait 80 % de démarrages normaux). **Base = état après le `L119`** : 14,1 figés par match (100 matchs, graines 0 à 99, PC, `mesures/L119d-bloc-100.log` ; DC 3,81), régression de + 75 % sur le moteur d'avant le `L119` documentée et acceptée comme réserve du `L119` (« + 78 % de figés réels sur DC, causés par la loi proportionnelle L119, acceptés comme prix des gains validés »). La porte A mesure si le bloc est en état d'avancer, pas le coût du `L119` : elle ne se lit pas contre le moteur d'avant le `L119` sur ce critère. Dégradation visible à la porte A (couverture, placement des DC) -> diagnostic ciblé de la loi du `L119`, pas de rustine. `portes.md` reprendra cette ligne.

**Écarts du `L105` (contrat de la porte A, décision du propriétaire du 11/12/2026, réserve A1 de l'expert du `L105`, acceptée comme réserve et non comme « dans le bruit »)** : cinq indicateurs du banc significatifs après contrôle des fausses découvertes au `L105` (graines 0 à 99, PC, `mesures/L105-comparaison.log`), lus **un par un**, en paire avant / après (`16bdc2d` contre `L105`) sur les graines 100 à 199. Sens attendu pour les cinq : **aucun effet** (le `L105` ne change que le moment où un joueur qui se replace juge son retour urgent). Seuil : vert si l'écart rejoué n'est pas significatif à 95 % **ou** est de sens opposé ; rouge si le même sens se confirme à 95 %.
1. **Face-à-face du gardien par match** (`gardien : face-à-face par match`) : 56,5 -> 61,5 (+ 5,05 ± 2,4, + 9 %). **Priorité** : un changement de la décision de retour des joueurs de champ ne devrait pas toucher le gardien. Rouge -> **diagnostic ciblé, pas de patch** (hypothèse de l'expert : part des replacements passés « urgents », sprint gardé jusqu'à `ARRIVAL_M` qui retarde le passage au marquage ou à la couverture ; vérifier aussi s'il s'agit d'entrées répétées dans l'état plutôt que de vraies occasions : tirs en face-à-face + 0,19 ± 1).
2. **Rôle « repli » après une attaque de la surface** (`attaque de la surface, rôle qui suit : repli (part)`) : − 1,15 point (± 0,53).
3. **Hauteur du bloc sans ballon après la 90e** (`rendement par tranche de 15 min : 90 et plus : hauteur du bloc sans ballon (m)`) : − 1,46 ± 0,72 m (sur le match : − 0,16 ± 0,21, dans le bruit).
4. **Passes de plus de 30 m du gardien libre, Vision 65 et plus** (`joueur libre, Vision 65 et plus, gardien : passes de plus de 30 m (part des passes)`) : + 14,4 points (± 5,3), sous-groupe de 11 matchs.
5. **Contrôles ratés, Stamina 0-40, minutes 0-15** (`rendement par tranche de 15 min : Stamina 0-40 : 0-15 : contrôles ratés pour 100 passes visées`) : + 8,7 (± 4,0), sous-groupe de 11 matchs.
S'ajoute la **part des replacements jugés urgents** avant / après (sonde du bloc, à ajouter avant la porte A, A3 de l'expert du `L105`), lecture directe de l'effet du changement.

**Blocked by :** `L105`, `L115a`. **Bloque :** lots du thème B (duels et technique), `L122` (porte B), qui réutilise cet outillage ; `L118b`, s'il est créé (décision du propriétaire du 10/12/2026 : la porte A mesure les changements de rôle, `L118b` se mesure contre elle).

**Status:** découpé (11/12/2026) en `L121a` (outillage) et `L121b` (porte A jouée) ; contrat de la porte A dans `docs/agents/portes.md` (validé par le propriétaire le 11/12/2026, avec deux corrections bloquantes : charge MDC et MC contre la base d'après le `L117`, seuil absolu de 0,05 par match pour les buts sur second ballon)

## Estimation

**Roadmap « portes » (10/12/2026)** : **5 h 55** = outillage 4 h 00 (3 h 40 de la réestimation ci-dessous, plus 20 min de travail pour les mesures reprises du `L107`, dans l'outillage) + porte A 1 h 55 (travail 1 h 15 + **clôture allégée 40 min**, mesure seule, décision du propriétaire du 10/12/2026 ; l'outillage garde sa clôture complète).

**Réestimation avant la chaîne (10/12/2026, décision du propriétaire)** : **6 h 15**, en deux tickets (`L121a` outillage, `L121b` porte A), chacun avec sa clôture : outillage **3 h 40** = travail 2 h 20 (`docs/agents/portes.md` 30 min, script du tableau de porte 50, tests 30, lecture conjointe des critères déclarés 20, mise à jour de `CLAUDE.md` 10 ; l'intégration est dans la clôture) + clôture 80 ; porte A **2 h 35** = travail 1 h 15 (lecture 30 min, rejeu éventuel sur les graines 100 à 199 30, rapport 15) + clôture 80. Règle : travail + **80 min par clôture** (intégration × 1,5 du registre, environ 30 min, plus la clôture expert + QC, environ 50 min ; réel des `L113` et `L114` : 100 et 65 min). Contrat compris : classification et critère d'arrêt relus, modèle soumis au propriétaire, critères déclarés au comparateur (`--criteres`) avant la série.

Estimation initiale : outillage 2 h 30 ; porte A 45 min de lecture et de rapport. Confiance : moyenne. Temps machine à part : 100 matchs, banc et sonde (environ 30 min), 30 min de plus en cas de rejeu.

## Acceptance criteria

- **Classification** : local (outillage).
- **Critère d'arrêt** : une métrique du tronc commun impossible à produire sans toucher au moteur : retour au propriétaire (pas d'instrumentation moteur dans ce ticket).
- [ ] **CONDITION DE CLÔTURE** (décision du propriétaire du 10/12/2026) : `docs/agents/portes.md` existe et est commité, seuils et bandes posés avant la série. `CLAUDE.md` (section « Méthode », puce « Portes ») y renvoie depuis le `L115` alors qu'il n'existe pas encore : sans ce fichier, le ticket ne peut pas être clôturé, quel que soit le verdict de la porte.
- [ ] Script du tableau de porte testé
- [ ] Lecture conjointe des critères déclarés de la porte (cohérence de signe entre postes ou Holm dans la famille) avant toute alerte : testés un par un à 95 %, ils donnent environ un faux positif par comparaison (A1 de l'expert, `L115a`)
- [ ] `CLAUDE.md`, puce « Portes » : le renvoi à `docs/agents/portes.md` mis à jour une fois le fichier créé (A1 de l'expert, `L115`)
- [ ] Mesures reprises du `L107` dans le tableau de la porte A (dimensions du bloc contre le repère réel, corrélation latérale, dispersion de la bascule, joueurs figés)
- [ ] Porte A jouée sur la base réelle de `main` (100 matchs, PC), tableau rendu, verdict au propriétaire
- [ ] **Teamwork, double comptage avec Work Rate (réserves du `L119` acceptées le 11/12/2026)** : relire ensemble l'effet de Teamwork sur la distance (+ 1,2 km par joueur entre 99 et 11, contre + 1,5 km pour Work Rate) et sur l'allure de fermeture d'une ligne de passe lue (A2 de l'expert du `L119`). Si un double comptage est confirmé : diagnostic ciblé, **pas d'ajustement d'allure**
- [ ] Points du `L119` à surveiller : arrêts défense replacement 5,98 pour un plafond de 6,0 (à rejouer sur les graines 100 à 199 si la porte le signale) ; part au-dessus de 19,8 et 25 km/h en légère hausse ; chevauchements corrigés + 2,7 %
- [ ] **Hauteur de ligne (`L120`, clos sans correction le 11/12/2026)** : sauts francs de la ligne sans ballon (`scripts/sonde_hauteur_ligne.py`, 14,6 par minute, dont 9,48 à la passe : terme de pression qui retombe à 0) et retournements en profondeur de la dernière ligne (6,35 par joueur et par minute) lus dans le tableau de la porte ; deux corrections essayées au `L120` (receveur pendant la passe) ont échoué : chaque réaction de la ligne à une passe coûte des retournements, et l'avancer au départ de la passe fait monter grosses occasions et face-à-face (+ 6,5 et + 7,7 %)

## Comments
