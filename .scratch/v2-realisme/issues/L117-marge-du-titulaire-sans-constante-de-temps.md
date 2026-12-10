# L117: Marge du titulaire sans constante de temps (0,3 s remplacé)

**Origine :** `L115`, condition (b) du GO du propriétaire (10/12/2026) : « la marge 0,3 s lue à 7 endroits (6 défense + 1 chasseur) : remplacer par le principe L113 (marge = glissement pendant le vol) ou par une valeur dérivée d'attribut. Pas de nouvelle constante. Ticket court dédié. »

**Constat :** `HOLD_MARGIN_S` = 0,3 s (`defense.py:154`), lue pour le presseur, la couverture et la zone (`_keep`, `:593`), le central qui couvre (`:687`), la bande du central (`:838`) et la compensation (`:928`) ; `CHASER_HOLD_MARGIN_S` = 0,3 s (`cerveau.py:57`, chasseur de ballon libre, copie). Ajoutées chacune après une revue qui voyait un rôle « changer de main puis revenir » ; ni attribut, ni repère. Le propriétaire a refusé 0,3 s au `L113` (« pas une constante acceptable »).

**What to build :** une seule règle pour les 7 lectures, sans constante nouvelle, choisie sur mesure parmi :
- **A (recommandée), principe du `L113`** : le titulaire est comparé aux autres sur le point où le rôle lui a été donné (point d'ancrage) tant que ce point glisse ; la marge est le glissement du point lui-même ;
- **B** : marge = délai de réaction du titulaire (`reaction_delay_s`, Anticipation, 0,4 à 1,0 s).
Hors périmètre : le changement de porteur (`L118a`, diagnostic ; `L118b` s'il est créé).

**Blocked by :** `L116` (livré le 10/12/2026). **Bloque :** `L118a`.

**Recalage après le `L116` (point 0 de la roadmap, 10/12/2026)** : le `L116` ne touche pas les attributions (changements de rôle − 0,4 %, rôle quitté en défense 8,38 → 8,32 par minute, presseur et couverture inchangés) : hypothèse et critères inchangés. Base de mesure = sonde après `L116` (`.scratch/v2-realisme/mesures/L116-apres-sonde-analyse.log`). La hausse « tenir sa place → se replacer » (3,66 → 3,94 par minute, + 8 %, A2 de l'expert du `L116`) vient de la tolérance de Teamwork face à une place qui glisse : elle relève du `L119`, pas de la marge du titulaire ; ici, lecture de garde seulement.

**Status:** à faire

## Estimation

| Poste | Durée |
|---|---|
| Analyse (7 lectures) et choix A/B | 30 min |
| Développement | 40 min |
| Tests de scène | 30 min |
| Mesures et lecture | 45 min |
| Intégration | 20 min |
| **Total** | **2 h 45** |

**Réestimation avant la chaîne (10/12/2026, décision du propriétaire)** : **4 h 15** = travail 2 h 55 (analyse des 7 lectures et choix A/B soumis au propriétaire 45 min, développement 45, tests 35, mesures et lecture 50) + 1 clôture 80 min. Au-delà de 4 h, examiné pour découpage : non, un seul mécanisme (une règle pour les 7 lectures). Règle : travail + **80 min par clôture** (intégration × 1,5 du registre, environ 30 min, plus la clôture expert + QC, environ 50 min ; réel des `L113` et `L114` : 100 et 65 min). Contrat compris : classification et critère d'arrêt relus, modèle soumis au propriétaire, critères déclarés au comparateur (`--criteres`) avant la série.

Confiance : moyenne. Temps machine à part : sonde et banc avant/après (environ 30 min par état, PC), suite complète.

## Acceptance criteria

- **Classification** : **systémique** (décision du propriétaire du 10/12/2026) : cause systémique (attributions défensives sans mémoire, cause de fond au `L118`), donc attend la porte A, quel que soit le nombre de fichiers touchés (une règle commune remplace 7 lectures).
- **Critère d'arrêt** : **charge par poste** (course au-dessus de 19,8 km/h, km ; critères déclarés du comparateur) hors de la bande de garde, ou pressing et couverture dégradés : arrêt (la première version du `L113`, à marge plus large, a fait monter la charge de 3 à 4 %).
- [ ] `HOLD_MARGIN_S` et `CHASER_HOLD_MARGIN_S` retirées ; aucune constante nouvelle
- [ ] Allers-retours de presseur, couverture et chasseur dans les 2 s : pas en hausse (sonde `L112b`)
- [ ] Charge, pressing, couverture, ballons libres dans le bruit ; tests de scène ; déterminisme ; suite complète

## Comments
