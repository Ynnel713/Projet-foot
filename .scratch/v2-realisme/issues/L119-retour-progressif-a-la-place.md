# L119: Retour progressif à la place, point tenu converti (P4, modèle d'abord)

**Origine :** `L112` (P4 : le cycle immobile, retour, immobile fait 74 % des arrêts), `L112b` (même cycle en possession), `L115` (P4 ; point tenu du `L98` tranché comme rustine : point fixe qui avance par sauts de 1 m).

**What to build :**
1. **Modèle, avant le code, posé avec celui du `L105`** : une seule loi de retour à la place pour les deux équipes, allure selon l'écart (au lieu de « immobile sous la tolérance, puis retour jusqu'à 1 m ») ; le décalage personnel à la place (point tenu du `L98`) suivi en continu, sans bande morte de `ARRIVAL_M` ni `HOLD_MEMORY_S` ; un seul calcul du moment du départ (urgence `L108b`, bascule `L105`) et la répartition de Work Rate entre allure et moment. Teamwork reste lu une fois (`L114`).
2. Correction selon le modèle validé.

**Ressemblance :** `L98c`, version 2 (le point tenu converti seul en glissement continu : changements de sens latéral + 5,8 %, au-delà de la borne) ; ici la conversion se fait avec la réécriture de la tolérance.

**Blocked by :** `L118a` (`L118b`, s'il est créé, passe après la porte A, décision du propriétaire du 10/12/2026). **Bloque :** `L120`, `L119b` (smoke test des P-fixes), puis `L105`.

**Recalage après le `L116` (point 0 de la roadmap, 10/12/2026, sonde 100 matchs, PC)** : le `L116` absorbe la part « tirage de l'erreur de Positioning » des sauts de place (5,07 → 0,50 par minute ; sauts de cible de plus de 1 m en défense, toutes causes, environ 29,8 → 25,8 par minute, − 13 %) et une partie des arrêts (défense, replacement : 9,88 → **8,57** par minute, − 13 % ; possession, tenir sa place : 10,88 → **10,86**, inchangé). **Base recalée** : défense replacement 8,57, possession tenir 10,86 ; l'objectif « − 30 % » se lit sur cette base (au plus 6,0 et 7,6). **Nouveau** : « tenir sa place → se replacer » 3,66 → **3,94** par minute (+ 8 %) et arrêts « arrivé à sa cible » 2,83 → 1,90 (A2 de l'expert du `L116`) : une place qui glisse sort plus souvent de la tolérance de Teamwork ; c'est le mécanisme de ce ticket (loi de retour selon l'écart au lieu du seuil), à suivre dans ses critères. La hauteur de ligne devient la première cause de saut de place (6,87 par minute, 26,6 % des sauts au lieu de 23,1 %), ce qui concerne le `L120`.

**Status:** à faire

## Estimation

**Réestimation avant la chaîne (10/12/2026, décision du propriétaire)** : **6 h 50**, en deux étapes, chacune avec sa clôture (**étape modèle** et **étape correction** ; l'identifiant `L119b` est désormais celui du smoke test des P-fixes, roadmap « portes » du 10/12/2026) : modèle **1 h 55** = travail 35 min (posé avec celui du `L105`, point à surveiller de l'expert du `L115` ; le modèle du départ est rédigé une fois pour les deux tickets, sa part `L105` est comptée au `L105`) + clôture 80 ; correction **4 h 55** = travail 3 h 35 (développement 60 min, tests 35, mesures et lecture 50, profil Teamwork et Work Rate 30, seconde version probable 40, la version 2 du `L98c` ayant fait monter les oscillations) + clôture 80. Correction au-delà de 4 h, examinée pour découpage : non, un seul mécanisme (retour à la place et point tenu, même référence mobile), seconde version comprise. Règle : travail + **80 min par clôture** (intégration × 1,5 du registre, environ 30 min, plus la clôture expert + QC, environ 50 min ; réel des `L113` et `L114` : 100 et 65 min). Contrat compris : classification et critère d'arrêt relus, modèle soumis au propriétaire, critères déclarés au comparateur (`--criteres`) avant la série.

Estimation initiale : modèle 1 h ; correction 3 h 30. Confiance : faible. Temps machine à part : sonde et banc avant/après, profil Teamwork et Work Rate, suite complète.

## Acceptance criteria

- **Classification** : systémique (modèle d'abord ; diagnostic déjà fait aux `L112` et `L112b`).
- **Critère d'arrêt** : charge par poste hors bande (critère déclaré), ou écart Teamwork 99 / 11 réduit de plus de moitié : arrêt, retour au modèle.
- [ ] Arrêts par minute en baisse d'au moins 30 % sur la base recalée après le `L116` (défense replacement 8,57 → au plus 6,0 ; possession tenir 10,86 → au plus 7,6 ; base initiale du `L112` : 9,99 et 10,84)
- [ ] « Tenir sa place → se replacer » (3,94 par minute après le `L116`) pas en hausse ; coulissement sur 5 s 0,25 → au moins 0,30
- [ ] Point tenu (`Bloc._hold`, `HOLD_MEMORY_S`) retiré ; changements de sens latéral pas en hausse au-delà de 5 %
- [ ] Hors-jeu, ligne, compacité, buts et xG en transition dans le bruit ; écarts 99 / 11 de Teamwork et de Work Rate rapportés, sens conservé
- [ ] Tests de scène ; déterminisme ; suite complète

## Comments
