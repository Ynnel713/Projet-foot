# Roadmap « portes » : note de synthèse (10/12/2026)

Demande du propriétaire du 10/12/2026 : cinq corrections avant de poursuivre la chaîne. Elles portent sur `L117` et au-delà, et sur la table. Aucun code moteur. Branche `claude/roadmap-gates`, partie de `449b311` (`L116` clos). Pas de fusion dans `main` sans GO.

## Point 0 : ce que le `L116` change pour la suite

Verdict du `L116` : expert `APPROVED`, QC `VALIDÉ`. Mesures sur 100 matchs, graines 0 à 99, PC, lues dans `.scratch/v2-realisme/mesures/L116-*-sonde-analyse.log`.

| Lecture | Avant | Après | Conséquence |
|---|---|---|---|
| Sauts de place dus au tirage de l'erreur de Positioning (par minute) | 5,07 | 0,50 | P3 absorbe cette part des sauts du `L112`. Les sauts de cible en défense, toutes causes, passent d'environ 29,8 à 25,8 par minute (− 13 %). |
| Arrêts, défense, replacement / possession, tenir sa place (par minute) | 9,88 / 10,88 | 8,57 / 10,86 | Base du `L119` recalée. L'objectif de − 30 % se lit maintenant sur 8,57 et 10,86, soit au plus 6,0 et 7,6. |
| « Tenir sa place → se replacer » (par minute) | 3,66 | 3,94 | Effet nouveau d'une place qui glisse (A2 de l'expert). Il relève du `L119` (tolérance de Teamwork) et en devient un critère (pas de hausse). |
| Changements de rôle (par match) ; « ballon : tenu » et « ballon : passe » (par minute) | 15 614 ; 4,47 et 3,76 | 15 554 ; 4,45 et 3,72 | Rien d'absorbé. Hypothèses du `L117` et du `L118a` inchangées, base de mesure mise à jour. |
| Hauteur de ligne : part des sauts de place | 23,1 % (6,88 par minute) | 26,6 % (6,87 par minute) | Valeur inchangée, mais elle devient la première cause de saut. Le `L120` reste déclenché par sa mesure après le `L119`. |

Ce qui change concrètement :

- **`L117`** : rien sur le fond. La hausse « tenir → se replacer » est renvoyée au `L119`.
- **`L118a`** : hypothèse inchangée. Base de mesure = sonde après le `L116`.
- **`L119`** : base des arrêts recalée, et un critère ajouté (« tenir sa place → se replacer » pas en hausse).
- **Smoke test `L119b`** : le saut dû au tirage (au plus 1 par minute) entre dans son périmètre comme acquis à ne pas perdre.

## Ajouté, retiré, fusionné

**Ajoutés :**

- `L118a`, diagnostic seul (ex-`L118`, renommé) : 3 h 25.
- `L118b`, correction, conditionnelle : 4 h 55 (la demande disait environ 6 h ; 4 h 55 est la réestimation du 10/12 selon la règle, seconde version comprise). Ligne de la table seulement. Son fichier ticket n'est créé que si le `L118a` le déclenche.
- `L119b`, smoke test des P-fixes : 9 métriques, 100 matchs, arrêt si rouge (rouge = significatif après correction de Holm sur les 9, et hors de 5 % ; réserve A1 de l'expert), avant le `L105`. 1 h 50, ou 30 min s'il est clos avec le `L119`.
- `L122`, porte B : 1 h 50.
- `L123`, porte C : 1 h 50.
- `L124`, porte D, avec instantané de référence figé : 2 h 10.

**Retiré :** `L107`, absorbé par le `L121`. Ses quatre mesures passent dans la porte A, soit 20 min de travail en plus au `L121`. Les 2 h de la table sont récupérées.

**Dépendances revues :**

- `L105` attend le `L119` et le `L119b`. Si le `L120` est déclenché, il passe avant, sans dépendance dure.
- `L119` attend le `L118a`, et le `L118b` s'il est créé.
- `L80` attend le `L124`.
- Le découpage interne du `L119` devient « étape modèle » et « étape correction », pour libérer le nom `L119b`.

**Table :** colonnes « P », « Thème » et « Porte » ajoutées.

- « P » : `L117` P1, `L120` P2, `L119` P4, `L118a` et `L118b` S1. Le `L116` P3 est livré.
- « Thème » et « Porte » sont renseignés pour les lots de la chaîne et ceux nommés par le propriétaire. Ils restent vides ailleurs.

## Nouveau total

- **Table** : 392 h 55 → **399 h 50** (+ 6 h 55). 117 lots, 202 tickets.
- **Chaîne `L117` à `L124`** :
  - **40 h 30** si tous les conditionnels se déclenchent, **au-delà du seuil de 40 h**, de peu ;
  - **34 h 30** sans les conditionnels ;
  - **43 h 30** au pire.
  - Détail : `docs/agents/suivi-estimations.md`, section « Réestimations avant lancement ».
- **Coupe proposée** : `L118b` après la porte A. La chaîne passe à 35 h 35, conditionnels compris.
- **Ce que coûtent les portes** : elles ne sont pas gratuites. Leur travail est quasi nul, 30 min chacune, car l'outillage du `L121` est réutilisé. Mais chaque clôture coûte 80 min, soit 70 % du coût des quatre tickets de mesure. Une clôture allégée pour les tickets de mesure seule serait une décision de méthode, qui revient au propriétaire.

## Point ouvert, non appliqué

La règle « aucun lot du thème suivant ne démarre sans porte verte » ferait attendre au `L49` et au `L50` (thème C) la porte B. Cette dépendance n'est pas inscrite dans leur colonne « Attend ». Elle est à confirmer par le propriétaire.

## Arbitrage de l'expert sur les portes B, C et D

Le sous-agent `expert` a été consulté le 10/12/2026, à part, hors clôture. Son avis est consultatif et **n'est pas appliqué** : la décision revient au propriétaire.

**A et L119b ne suffisent pas avant le `L80`.**
- Le smoke test ne voit ni le `L105` ni les lots postérieurs, et la porte A ne voit que le thème A.
- Entre A et `L80`, il reste environ 60 lots de moteur. Plusieurs d'entre eux touchent les métriques du thème A :
  - `L23` (plafond d'engagement) : compacité, couverture ;
  - `L20` : marquage ;
  - `L50` (allure continue) : joueurs figés, arrêts.
- Chaque lot se compare à sa propre série « avant ». Une dérive par petits pas, chacun dans la bande, ne se voit que contre une référence fixe.

**Recommandation, porte par porte**

| Porte | Avis | Coût |
|---|---|---|
| **D (`L124`)** | Garder, c'est la seule indispensable : point zéro de la calibration. Elle reprend en plus les métriques du thème C, pour environ 10 min. | 2 h 20 |
| **B (`L122`)** | Garder, c'est la meilleure coupure pour isoler un coupable. Deux défauts sont relevés, voir ci-dessous. | 1 h 50 |
| **C (`L123`)** | Supprimer et fusionner dans D. Elle refait la mesure de clôture du `L50`, qui porte déjà la validation de la physique (`12g`) et les trajectoires réelles (`27c`). À la place, la clôture du `L50` lit aussi le tronc commun contre l'instantané de A. | 0 |

Défauts relevés sur la porte B :
- Son « Blocked by » omet `L26` (validation des duels) et `L77` (validation de la technique). Il faut les ajouter, ou réduire ses métriques de thème à 2 ou 3 que ces lots ne couvrent pas. La liste actuelle est celle donnée par le propriétaire : non modifiée.
- Le point ouvert sur `L49` et `L50` reste à trancher.

**Coûts comparés**

| Option | Coût |
|---|---|
| Actuelle | 5 h 50 |
| **Recommandée** | **4 h 10** (− 1 h 40) |
| Recommandée avec une clôture allégée pour les tickets de mesure seule | environ 2 h 50 |
| B et C combinées après le `L50` | à écarter : elle casse la règle des portes pour `L49` et `L50` |
| D seule, avec le tronc commun lu contre A à chaque lot | 2 h 20 plus environ 5 min par lot, et un instantané figé dès A |

La clôture allégée s'appliquerait sans fichier `v2engine/` dans le diff : le QC vérifie le diff vide et les critères déclarés, l'expert lit le tableau. Elle durerait environ 40 min au lieu de 80. C'est une décision de méthode.

**Si `L123` est retiré** : ajouter une leçon à la section 9 de `docs/agents/revision-feuille-de-route.md` : une porte qui refait le lot de validation de son thème ne couvre aucun risque de plus.

## Clôture

- **Passage 1** : expert `APPROVED_WITH_RESERVATIONS`, QC `VALIDÉ`.
  - Réserve A1 de l'expert : le `L119b` sans correction de multiplicité aurait donné environ 15 % de faux arrêts. **Corrigée** par la règle de Holm sur les 9 métriques, plus la bande de 5 %.
  - Facultatifs corrigés : A3, repères lus sur la série de base ; A4, trace de la porte A conservée pour le `L124` ; A2, renvoi du `L117` à `L118a`.
  - Laissé : le renvoi à `L118` dans `CLAUDE.md` (règle du propriétaire, à mettre à jour avec son accord).
  - QC, remarques prises en compte : écart de `L118b` (4 h 55 au lieu d'environ 6 h) signalé, mention « Cas courts » du registre précisée. L'en-tête de comptes de `PLAN_V2.md` n'est pas touché, la table Excel fait foi.
- **Passage 2** : expert `APPROVED_WITH_RESERVATIONS`, QC `VALIDÉ`.
  - Réserve A1 bis : la règle du `L119b` n'était pas exécutable avec les outils actuels. Le comparateur teste chaque critère seul, sans Holm, et la sonde n'a pas de mode de comparaison.
  - **Corrigée** : la méthode est écrite dans le ticket. Le p des métriques du banc se lit sur l'intervalle de confiance, le p des métriques de la sonde vient d'un test apparié par match, et la correction de Holm s'applique à la main.
  - Risque de coût : + 20 min de travail si le script d'appariement n'existe pas encore (2 h 10 au lieu de 1 h 50). Ce risque n'est pas compté dans les totaux.
- **Passage 3** : expert `APPROVED`, QC `VALIDÉ`. Points facultatifs pour l'exécution du `L119b` :
  - calculer aussi les 3 p du banc à partir des JSON, avec le même script d'appariement, car l'affichage n'a que 2 chiffres significatifs ;
  - `--criteres` ne s'applique qu'aux 3 métriques du banc ;
  - `CLAUDE.md` cite encore `L118`.
