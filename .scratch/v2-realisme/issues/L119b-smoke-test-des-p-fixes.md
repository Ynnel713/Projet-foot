# L119b: Smoke test des P-fixes (thème A, avant le `L105`)

**Origine :** roadmap « portes » (décision du propriétaire du 10/12/2026, point 5) : vérifier d'un coup, avant le `L105`, que les correctifs P (`L116` P3, `L117` P1, `L119` P4, `L120` P2 s'il est déclenché, `L118b` S1 s'il est créé) n'ont rien cassé ensemble. **Ce n'est pas une porte complète** : pas de rejeu, pas de thème, pas de tableau de bord ; 8 à 10 métriques, une seule série.

**What to build :** une mesure, moteur inchangé. 100 matchs, graines 0 à 99, PC, sonde `L112b` et banc, comparés à la **base d'avant les P-fixes** (état après le `L116`, sonde `.scratch/v2-realisme/mesures/L116-apres-sonde-analyse.log` et banc `L116-apres-100.json` ; si le `L116` est fusionné entre-temps, même état) ; critères déclarés au comparateur (`--criteres`) avant la série :

| Métrique | Base (après `L116`, PC) | Rouge si |
|---|---|---|
| Sauts de place (cible de plus de 1 m en un pas, même rôle), toutes causes | environ 25,8 par minute (défense) | hausse significative |
| dont tirage de l'erreur de Positioning | 0,50 par minute | au-delà de 1 par minute (acquis du `L116`) |
| Arrêts (défense replacement ; possession tenir sa place) | 8,57 ; 10,86 par minute | hausse significative |
| Allers-retours en 2 s (défense replacement) | 2,50 par minute | hausse significative |
| Changements de rôle | 15 554 par match | hausse de plus de 5 % |
| Joueurs figés | à lire sur la série de base (après `L116`), pas sur la série « après » (41 par match au `L98`) | hausse significative |
| Coulissement sur 5 s | à lire sur la série de base (après `L116`) (0,25 au `L112`) | baisse significative |
| Compacité autour du ballon | 11,95 m | significatif et hors de ± 5 % |
| Course rapide (au-dessus de 19,8 km/h) de l'ailier gauche et du meneur (AG, MOC) | banc `L116-apres-100` | significatif et hors de ± 5 % (réserve A2 du `L114`) |

**Règle de décision (réserve A1 de l'expert, roadmap « portes ») :** neuf métriques testées ensemble donnent environ 15 % de faux rouges à 95 % chacune. Une métrique n'est rouge que si son écart est **significatif après correction de Holm dans la famille des 9** (même comparateur, `--criteres` avec les 9 métriques) **et**, pour celles dont la ligne dit « hausse » ou « baisse significative », supérieur à 5 % de la base dans le mauvais sens. **Exécution** (réserve A1 bis de l'expert : le comparateur teste les critères déclarés seuls à 95 %, sans Holm, et la sonde n'a pas de mode avant/après) : pour les 3 métriques du banc, p se déduit de l'intervalle affiché par `--comparer`, z = écart / (demi-largeur / 1,96), comme `bench_series.p_value` ; pour les 6 métriques de la sonde, test apparié par match (graines 0 à 99, même approximation normale) sur les deux relevés JSON de la sonde, par un petit script d'analyse hors moteur (environ 20 min de plus, à compter si l'outillage du `L121` ne le fournit pas encore) ; Holm s'applique ensuite à la main sur les 9 valeurs de p. Le rapport montre les 9 valeurs de p, leur rang de Holm et la bande de 5 %. Pas de rejeu (ce n'est pas une porte) ; une métrique significative sans correction mais pas après est rapportée comme alerte, sans arrêt.

**Règle d'arrêt :** une métrique rouge : **arrêt**, le `L105` ne démarre pas ; retour au propriétaire avec le ticket P qui en est la cause probable. Vert : le `L105` démarre.

**Blocked by :** `L119` (et `L120` s'il est déclenché ; `L118b` passe après la porte A, décision du propriétaire du 10/12/2026). **Bloque :** `L105`.

**Status:** livré (11/12/2026), validé expert + QC (verdict de la mesure : **rouge**, joueurs figés, cause `L119` ; `L105` arrêté ; décision du propriétaire du 11/12/2026 : « GO pour le diagnostic des figés, puis clôture du L119b », diagnostic `L119c` créé)

**Base recalée au lancement (11/12/2026, décision du propriétaire : « GO pour L119b avec cette base (moteur L116 rejoué avec les sondes et le banc d'aujourd'hui, graines 0–99, comparé à l'état actuel) »)** : la base est le **moteur du `L116`** (`50b077c`, fusion dans `main` ; `v2engine` identique à `449b311`), rejoué avec les outils d'aujourd'hui (sonde des traces du `L118a`, sonde du bloc, sonde de suivi, banc), graines 0 à 99, PC ; les valeurs de base du tableau ci-dessus (mesurées avec la sonde d'avant le `L118a`) ne servent plus, les seuils se lisent sur cette série. État comparé : moteur actuel (`L119`, `9256208` ; le `L120` n'a rien changé au moteur). Réutilisés, même moteur et mêmes outils : banc de base `L116-apres-100.json`, banc actuel `L119-apres-100.json`, suivi actuel `L119-apres-suivi-100.json`. Familles : 10 tests appariés (les arrêts comptent deux tests) plus le tirage en seuil absolu ; script `mesures/L119b-appariement.py` (hors moteur). **Coulissement** : même définition qu'au `L119` (`sonde_suivi_place`, fenêtres de 5 s, toutes) ; un vert dira « pas de dégradation depuis le `L116` », pas « les joueurs suivent leur place » (place 0,39, joueur 0,25 au `L119`) : le sujet reste ouvert dans les deux cas ; rouge : diagnostic ciblé sur le retard des joueurs derrière leur place, sans retouche de la place.

## Estimation

**30 min de travail** (critères déclarés et base lus 10 min, lecture des deux sorties 15, rapport 5 ; + 20 min si le script d'appariement de la sonde n'existe pas encore, soit 1 h 30 ; la série elle-même est du temps machine, environ 40 min pour sonde et banc) + **1 clôture allégée 40 min** (ticket de mesure seule, décision du propriétaire du 10/12/2026) = **1 h 10** (1 h 30 avec le script d'appariement). Règle : travail + **80 min par clôture** (intégration × 1,5 du registre, environ 30 min, plus la clôture expert + QC, environ 50 min). Alternative proposée au propriétaire : clore ce smoke test avec la clôture de l'étape correction du `L119` (même série « après »), possible seulement si le `L120` n'est pas déclenché : 30 min, sans clôture propre. Confiance : élevée.

## Acceptance criteria

- **Classification** : local (mesure seule, aucun code moteur).
- **Critère d'arrêt** : une métrique du tableau rouge : arrêt de la chaîne avant le `L105`.
- [x] Critères déclarés avant la série (tableau du ticket, script d'appariement écrit et essayé à vide avant les séries) ; base citée avec sa machine (moteur `L116`, PC)
- [x] 100 matchs, graines 0 à 99, PC ; tableau rempli (valeur, écart, intervalle, vert ou rouge) : `mesures/L119b-tableau.log`
- [x] Verdict au propriétaire (rouge, 11/12/2026) ; `v2engine/` hors diff

## Comments

### Résultat (11/12/2026, PC, graines 0 à 99)

Tableau complet : `mesures/L119b-tableau.log` (script `mesures/L119b-appariement.py` ; relevés `L119b-base-*`, `L119b-apres-*`). 10 tests appariés, Holm à 0,05, bande de 5 %.

| Métrique | Base (moteur `L116`) | État actuel (`L119`) | Écart | p | Verdict |
|---|---|---|---|---|---|
| Sauts de place, par minute | 25,84 | 21,67 | − 16,1 % | < 1e-15 | vert (baisse) |
| dont tirage de l'erreur de Positioning (seuil absolu 1) | 0,503 | 0,409 | | | vert |
| Arrêts, défense replacement | 8,59 | 5,99 | − 30,3 % | < 1e-15 | vert (baisse voulue, `L119`) |
| Arrêts, possession tenir sa place | 10,84 | 5,02 | − 53,7 % | < 1e-15 | vert (baisse voulue) |
| Allers-retours en 2 s, défense replacement | 2,51 | 2,43 | − 3,3 % | 0,0006 | vert |
| Changements de rôle par match | 15 550 | 15 060 | − 3,2 % | 4e-9 | vert |
| **Joueurs figés par match** | **46,3** | **75,7** | **+ 63,4 %** | **8e-28** | **ROUGE** (significatif après Holm, au-delà de + 5 %) |
| Coulissement sur 5 s (joueur) | 0,250 | 0,249 | − 0,2 % | 0,69 | vert |
| Compacité autour du ballon (m) | 11,95 | 11,81 | − 1,2 % | 0,002 | vert (dans ± 5 %) |
| Course rapide AG (m) | 1 846 | 1 868 | + 1,1 % | 0,30 | vert |
| Course rapide MOC (m) | 1 522 | 1 565 | + 2,8 % | 0,033 | vert |

**Attribution du rouge** (série de plus, moteur `3c6913c`, après `L117` et `L118a`, avant `L119`, `mesures/L119b-l118a-bloc-100.log`) : figés 46,3 (`L116`) -> 43,3 (`L117`, − 3,0, p = 0,035) -> 75,7 (`L119`, + 32,4, p = 5e-39). **Cause : `L119`** (retour progressif à la place). Hausse sur tous les postes et les deux rôles (DC tenir sa place 6,29 -> 9,82 ; DC replacement 5,88 -> 9,09 ; LB replacement 3,75 -> 6,24). Définition de la sonde du bloc : moins de 1 m/s pendant 3 s alors que la distance à sa place grandit de plus de 5 m. Mécanisme non diagnostiqué (aucun code moteur dans ce ticket).

**Relevés et reproductibilité** (réserve A1 de l'expert, passage 1) : relevés JSON par match dans `.scratch/v2-realisme/mesures/`, **non commités** (taille : 28 à 431 Mo) : `L119b-base-trace-100.json`, `L119b-apres-trace-100.json`, `L119b-base-bloc-100.json`, `L119b-apres-bloc-100.json`, `L119b-l118a-bloc-100.json`, `L119b-base-suivi-100.json` ; plus les séries reprises `L119-apres-suivi-100.json`, `L116-apres-100.json`, `L119-apres-100.json`. Tableau : `.venv\Scripts\python.exe .scratch\v2-realisme\mesures\L119b-appariement.py` avec, dans l'ordre, base et après de la trace, du bloc, du suivi (base `L119b-base-suivi-100.json`, après `L119-apres-suivi-100.json`), du banc (`L116-apres-100.json`, `L119-apres-100.json`). Attribution (p = 0,035 et 5,3e-39) : `mesures/L119b-attribution.log`, avec sa commande. Le `L119c` reprend ces relevés comme base (même machine).

**Règle d'arrêt appliquée** : un rouge, le `L105` ne démarre pas ; retour au propriétaire. **Coulissement** : vert (0,250 -> 0,249), ce qui veut dire « pas de dégradation depuis le `L116` », pas « les joueurs suivent leur place » (place 0,39, joueur 0,25 au `L119`) : le sujet reste ouvert.

**Passage 1 (11/12/2026)** : expert APPROVED_WITH_RESERVATIONS (A1 réserve : relevés JSON par match non retrouvés et p de l'attribution sans log ; A2 facultatif : chronologie du script non vérifiable) ; A1 corrigée sans attendre (relevés versés dans `mesures/`, non commités, `L119b-attribution.log` avec sa commande, paragraphe « Relevés et reproductibilité »).

**Passage 2 (11/12/2026)** : expert APPROVED (A1 levée ; à surveiller : garder les relevés jusqu'à la clôture du `L119c`, hypothèse prioritaire « écart sous la tolérance de Teamwork -> vitesse réduite pendant que la place dérive », tout correctif garde les gains du `L119` dans la même famille de tests) ; QC VALIDÉ (remarques non bloquantes : tirage en seuil absolu sans p, mécanisme renvoyé au `L119c`, coulissement vert limité à « pas de dégradation ») ; clôture VALIDÉ. Durée réelle 1 h 55 pour 1 h 30 estimées (+ 28 %).
