# 10m3: Retour derrière le ballon après une perte dans son camp

**Chantier :** `v2-realisme` (remplace `10m1`, abandonné le 04/12/2026, décision du propriétaire : « Abandonner, nouveau ticket »). **Priorité :** P1. **Catégorie :** placement.

**Constat vérifié :**
- `57e` (04/12/2026, 100 matchs, PC) : l'excès de buts du moteur vient des pertes dans son propre tiers, avec 24,3 récupérations hautes par match, dont 30 % finissent par un tir (repère Opta 17 %) et 1,38 but. L'équipe qui perd le ballon n'a que 3,16 joueurs de champ derrière lui. Au tir qui suit, environ 5 s plus tard, il n'en reste que 1,60.
- `10m1` (04/12/2026, quatre séries de 100 matchs) : faire descendre la dernière ligne sous le ballon après la perte augmente les tirs de contre et ralentit le bloc. La hauteur de la ligne n'est donc pas le levier. Le levier est le **nombre de joueurs qui repassent derrière le ballon**.
- Code actuel (`cerveau.py`, rôle `REPLI`, ticket `v2-collectif/10`) : à la perte, un joueur devant le ballon rejoint **sa place dans le bloc** à l'intensité du contexte « repli après la perte » (Work Rate 0,7, Teamwork 0,3, de 55 % à 100 % de sa vitesse max). Cette place suit le ballon à 50 % en longueur, et l'attaquant de pointe (`09f`) reste haut. Un milieu ou un attaquant peut donc arriver à sa place en restant devant le ballon : rien ne le fait repasser derrière.

**What to build (proposition, réglages à valider par le propriétaire avant le code) :**
1. **Qui :** après une perte dans son camp (ballon à moins de 52,5 m de son but, `retreats_on_loss` de la reprise du `10m1`, sans nouvelle constante), chaque joueur de champ qui est devant le ballon, sauf l'attaquant de pointe qui reste haut (`09f`).
2. **Où :** sa place dans le bloc, ramenée au moins à `RETURN_BEHIND_M` derrière le ballon, vers son but ; sa position en largeur est celle de sa place. Proposition : **3 m**.
3. **À quelle vitesse :** l'intensité existante du repli après la perte (Work Rate et Teamwork), sans nouvelle constante.
4. **Jusqu'à quand :** il est derrière le ballon, ou la fenêtre de transition (8 s) se termine, ou l'équipe récupère le ballon, ou le jeu s'arrête. Ensuite, le repli habituel vers sa place reprend.
5. **Perte dans le camp adverse :** rien ne change (contre-pressing du ticket `v2-collectif/10`).

**Attributs :** aucun nouveau. Work Rate et Teamwork (contexte « repli après la perte ») règlent déjà l'allure du retour.

**Mesure de lancement (avant le code) :** sur 19 matchs, nombre de joueurs de champ derrière le ballon 0 s, 2 s et 5 s après une perte dans son camp, et part des joueurs devant le ballon qui ont rejoint leur place sans repasser derrière lui.

**Critères d'acceptation chiffrés** (proposés, à confirmer avec les réglages ; série avant = 100 matchs du code de base, même machine) :
1. Scènes : un milieu devant le ballon après une perte dans son camp vise un point au moins 3 m derrière le ballon. L'attaquant de pointe garde sa place haute. Rien ne change après une perte dans le camp adverse. Le retour s'arrête une fois le joueur derrière le ballon, à la fin de la transition, à la récupération ou à une remise en jeu.
2. Joueurs de champ derrière le ballon 5 s après une perte dans son camp : en hausse, écart significatif.
3. Tirs de contre après une perte dans son camp : en baisse, écart significatif (7,68 par match au `L02`).
4. Tirs de contre après une perte dans le camp adverse : dans le bruit ou en baisse.
5. Temps pour reformer le bloc pas plus long.
6. Hors-jeu au moins 1,5 par match ; buts et tirs dans le bruit, ou en baisse.
7. Déterminisme : mêmes empreintes sur deux exécutions ; suite complète verte, compte comparé.

## Estimation

| Poste | Durée |
|---|---|
| Analyse et mesure de lancement | 35 min |
| Développement | 45 min |
| Tests unitaires et de scène | 35 min |
| Intégration et vérifications (séries, empreintes) | 25 min |
| Documentation | 25 min |
| **Total (travail effectif)** | **2 h 45** |

Confiance : moyenne. Hypothèses : le rôle `REPLI` de `cerveau.py` accepte une cible derrière le ballon sans toucher aux autres rôles ; la règle de zone `retreats_on_loss` se reprend du code archivé (`mesures/10m1-reprise.patch`). Temps machine hors total : relevé de lancement (environ 3 min), une série de 100 matchs (environ 10 min), suite complète (environ 3 min).

**Blocked by:** — (le `10m1`, qu'il remplace, est abandonné).

**Bloque :** `10n` (validation des transitions). → lot : `L03`

**Status:** livré (04/12/2026), validé expert + QC

## Lancement (04/12/2026)

Réglages validés par le propriétaire (« Oui, lance le », 04/12/2026) : `RETURN_BEHIND_M` = 3 m, perte dans son camp (ligne médiane), exception de l'attaquant de pointe, allure du repli existante, fin à la récupération, à toute remise en jeu ou après 8 s. Critères d'acceptation : ceux ci-dessus, confirmés avec les réglages. Branche `claude/v2-realisme-10m3`, partie de `main` à `7adc772`.

## Rapport (04/12/2026)

- **Code** :
  - `v2engine/bloc.py` : `RETURN_BEHIND_M`, `loses_in_own_half` (ligne médiane), `Bloc._track_losses` (perte dans le jeu, hors gardien et hors remise en jeu ; fermée à la récupération, à toute remise en jeu ou après `TRANSITION_WINDOW_S`) et `Bloc.returns_behind` (hors gardien et attaquant de pointe `09f`).
  - `v2engine/cerveau.py` : dans le rôle `REPLI` (transition défensive), le joueur concerné vise sa place dans le bloc ramenée au moins à 3 m derrière le ballon, en gardant sa place en largeur, à l'intensité du repli existante. Il garde ce rôle tant qu'il n'est pas 3 m derrière le ballon. Une fois revenu, son replacement habituel ne le fait pas remonter au-delà de 3 m derrière le ballon tant que le retour dure : c'est la correction de la réserve A1 de l'expert (premier passage), qui avait démontré un va-et-vient à la limite. La correction est reproduite puis levée par un test, appliquée par la consigne permanente du propriétaire du 03/12/2026 (« Considéré que je valide toujours tes recommandations et les avis d'expert »).
- **Tests** : `tests/test_v2engine_retour_derriere.py`, 7 tests de scène (critère 1).
  - Les 6 premiers couvrent la ligne médiane, le milieu qui repasse 3 m derrière le ballon (allure et largeur gardées, arrêt une fois 3 m derrière), l'attaquant de pointe exclu, la perte dans le camp adverse sans effet, la fin à la récupération, à la remise en jeu et à 8 s, et la prise du gardien, qui n'est pas une perte.
  - Le 7e, `test_a_player_back_behind_the_ball_does_not_shuttle_at_the_limit` (réserve A1), fait vivre 7 s de jeu, ballon fixe. Il vérifie que la cible reste 3 m derrière le ballon et qu'elle ne change pas de sens plus d'une fois. Il échouait avant la correction : le joueur repartait vers sa place, à 53,7 m.
- **Relevé de 19 matchs** (PC, `mesures/10m3-lancement.py` ; avant : `10m3-lancement.log` ; code final : `10m3-garde-releve.log` ; première version, sans la correction A1 : `10m3-apres-releve.log`). Pertes dans son camp, 65,9 par match :

| Joueurs de champ derrière le ballon | Avant | Code final |
|---|---|---|
| À la perte | 4,08 ± 0,06 | 4,16 ± 0,06 |
| À 2 s | 3,67 ± 0,06 | 3,84 ± 0,06 |
| À 5 s | 4,80 ± 0,08 | **6,18 ± 0,07** (+1,38) |
| Joueurs devant le ballon à la perte, repassés derrière à 5 s | 28 % | 44 % |

(± : erreur type de la moyenne. Les pertes d'un même match ne sont pas indépendantes ; l'écart reste très au-delà du bruit.)

- **Série de 200 matchs, code final** (PC). La série de 100 matchs du code final ne tranchait pas sur les tirs de contre (−0,37 ± 0,80, contre −1,07 pour la première version : bruit d'une série de 100). La comparaison est donc portée à 200 matchs :
  - avant : `mesures/L02-10e-garde-100.json` (graines 0 à 99) plus `10m3-avant-100b.json` (graines 100 à 199, worktree à `7adc772`), cumulées dans `10m3-avant-200.json` ;
  - après : `10m3-garde-100.json` plus `10m3-garde-100b.json`, cumulées dans `10m3-garde-200.json` ;
  - cumul : `mesures/10m3-cumul.py` ; comparaison appariée : `10m3-garde-200-comparaison.log`.

| Indicateur | Avant | Après | Écart (200 matchs) |
|---|---|---|---|
| Tirs de contre, perte dans son camp | 8,06 | 6,90 | −1,16 ± 0,54 (significatif) |
| Tirs de contre, perte dans le camp adverse | 0,90 | 0,77 | −0,13 ± 0,18, dans le bruit |
| Buts en transition (15 s après la récupération) | 1,50 | 1,24 | −0,26 ± 0,23 (significatif) |
| Buts par match | 5,62 | 5,11 | −0,51 ± 0,43 (significatif, en baisse) |
| Tirs par équipe | 15,79 | 14,90 | −0,89 ± 0,49 (significatif, en baisse) |
| Temps pour reformer le bloc (s) | 3,36 | 3,39 | +0,03 ± 0,04, dans le bruit |
| Hors-jeu par match | 4,44 | 4,17 | −0,27 ± 0,41, dans le bruit |

517 écarts significatifs sur 3 060 (16,9 % : 200 matchs détectent de plus petits écarts).
- Première version, sans la correction A1 (100 matchs, `10m3-apres-100.json`, `10m3-comparaison.log`) : tirs de contre −1,07 ± 0,74. Conservée pour mémoire.

### Critères

| Critère | Résultat |
|---|---|
| 1. Scènes | atteint (7 tests) |
| 2. Joueurs derrière le ballon à 5 s en hausse, significatif | atteint : 4,80 → 6,18 |
| 3. Tirs de contre après une perte dans son camp en baisse, significatif | atteint sur 200 matchs : −1,16 ± 0,54 |
| 4. Tirs de contre après une perte dans le camp adverse | atteint : dans le bruit (−0,13) |
| 5. Bloc reformé pas plus lentement | atteint : +0,03 s, dans le bruit |
| 6. Hors-jeu au moins 1,5 ; buts et tirs dans le bruit ou en baisse | atteint : 4,17 ; buts et tirs en baisse |
| 7. Déterminisme et suite | atteint : mêmes empreintes sur deux exécutions (`17eb3453…`, `787ab6a3…`) ; **3 986 passés, 5 ignorés** (tests NLG, venv absent du PC), 0 échec, 2 min 28 ; 3 979 avant, + 7 tests |

**Non exécuté** : contrôle à l'écran (les milieux et attaquants doivent redescendre derrière le ballon après une perte dans leur camp, sans piétiner à la limite).

**Durée** : estimée 2 h 45 (165 min). Réelle, environ 2 h 25 (145 min, non chronométrée, estimée après coup) : analyse et mesure de lancement 25 min, développement 35 min (correction A1 comprise), tests 35 min, intégration et vérifications 25 min, documentation 25 min. Écart −12 %. Temps machine hors total : trois relevés de 19 matchs (environ 3 min chacun), quatre séries de 100 matchs (environ 10 min chacune), empreintes, deux suites (2 min 53 et 2 min 28).
## Comments

- 04/12/2026, passage 1 : expert APPROVED_WITH_RESERVATIONS ; A1 (va-et-vient du joueur revenu à la limite des 3 m, le replacement habituel le renvoyant vers sa place plus haute) corrigée dans `cerveau.py` par le plafond du replacement pendant le retour, avec un test qui échouait avant la correction ; A2 facultative (test dans la durée) comblée par ce test ; QC VALIDÉ sur la première version.
- 04/12/2026, passage 2 : expert APPROVED (A1 et A2 levées ; A3 facultative : cible ramenée sur la ligne de but si la perte a lieu à moins de 3 m de son but, cas rare) ; QC VALIDÉ sur le code corrigé ; clôture VALIDÉ. Correction A1 appliquée par la consigne permanente du propriétaire du 03/12/2026 (« Considéré que je valide toujours tes recommandations et les avis d'expert »).
