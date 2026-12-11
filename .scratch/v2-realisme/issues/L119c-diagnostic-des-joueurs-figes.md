# L119c: Diagnostic des joueurs figés après le `L119` (thème A, avant le `L105`)

**Origine :** smoke test `L119b` (11/12/2026) : joueurs figés par match 46,3 (moteur `L116`) -> 75,7 (moteur `L119`), + 63 %, p = 8e-28, seul rouge des 9 métriques ; attribution par une série intermédiaire (moteur `3c6913c`, après `L117`) : 43,3 -> 75,7, cause `L119` (retour progressif à la place, `return_share` = min(1, écart / tolérance de Teamwork)). Décision du propriétaire du 11/12/2026 : « GO pour le diagnostic des figés, puis clôture du L119b ».

**What to build :** un diagnostic, **moteur inchangé** (aucun fichier de `v2engine/` dans le diff). Sonde (extension de `scripts/sonde_bloc.py` ou sonde dédiée) qui relève, pour chaque épisode figé (moins de 1 m/s pendant 3 s alors que la distance à sa place grandit de plus de 5 m, définition de la sonde du bloc), au début, au milieu et à la fin de l'épisode : écart réel du joueur à sa place (place de la sonde) ; cible visée par le moteur et distance cible-place ; part d'allure demandée par la loi du `L119` (`return_share`) et allure de retour (`replacement_intensity`) ; vitesse visée contre vitesse réelle ; rôle et action du cerveau ; situation (possession, défense, transition). But : dire quel mécanisme produit les figés (loi proportionnelle au démarrage, cible distincte de la place, rôle qui ne demande pas de retour, accélération, autre), par poste et par rôle, et si ce mécanisme explique aussi le retard des joueurs derrière leur place (coulissement 0,25 contre 0,39 pour la place, sujet laissé ouvert au `L119b`).

Moteur actuel (`L119`), graines 0 à 99, PC ; comparaison au moteur `3c6913c` (avant `L119`) sur les mêmes graines pour les épisodes figés communs aux deux moteurs.

**Blocked by :** `L119b` (rouge). **Bloque :** `L105` (règle d'arrêt du `L119b` : le `L105` ne démarre pas tant que le rouge n'est pas expliqué et tranché par le propriétaire). Un correctif éventuel du `L119` est un changement **systémique** (cause : loi de retour) : ticket à part, décidé par le propriétaire après ce diagnostic, et qui attend la porte A (`L121`).

**Status:** livré (11/12/2026), validé expert + QC (diagnostic : 80 % des figés sont un artefact de la définition ; vrais figés 8,4 -> 14,9 par match, + 4 à + 6 dus à la loi du `L119` ; coulissement écarté ; décisions du propriétaire attendues : définition de la métrique, puis B ou C sur le rouge)

## Estimation

**1 h 20 de travail** (sonde et test 45 min, lecture et rapport 35 min) + **1 clôture allégée 40 min** (mesure seule) = **2 h**. Temps machine à part : deux séries de sonde de 100 matchs, environ 15 min chacune. Confiance : moyenne (le mécanisme peut demander une seconde lecture).

## Acceptance criteria

- **Classification** : systémique (le symptôme vient d'une loi de déplacement et touche figés et coulissement) ; ticket de diagnostic, aucun code moteur.
- **Critère d'arrêt** : les épisodes figés du moteur `L119` sont attribués à un ou plusieurs mécanismes nommés, couvrant au moins 80 % des épisodes, ou le reste est déclaré inexpliqué ; aucune correction dans ce ticket.
- [x] Sonde et test de la sonde ; `v2engine/` hors diff
- [x] 100 matchs, graines 0 à 99, PC, moteurs `L119` et `3c6913c` ; tableau par mécanisme, poste et rôle
- [x] Lien avec le coulissement (retard joueur / place) établi ou écarté, chiffres à l'appui (écarté)
- [x] Verdict au propriétaire avec les options de correction (sans les coder)

## Méthode fixée avant la série (11/12/2026)

Sonde `scripts/sonde_figes.py` (hérite de `scripts.sonde_bloc.Probe` : mêmes enveloppes, même place `Bloc.reference`, même définition du joueur figé ; contrôle : autant d'épisodes que de figés de la sonde du bloc, test `tests/test_sonde_figes.py`). En plus des enveloppes de la sonde du bloc : `match.avoid_teammates` et `match.step` enveloppés en lecture (allure après évitement, vitesse rendue par le pas). Moteur inchangé (empreinte identique, test).

Essai de 2 matchs (graines 0 et 1, moteur `L119`) avant de fixer l'ordre : dans la plupart des épisodes, le joueur était immobile à sa place (écart médian 0,6 m), sa place saute (3 m ou plus en 0,5 s dans 83 % des cas), et il est déjà en mouvement au relevé suivant ; le pas et l'évitement rendent la vitesse demandée (3,7 m/s demandés, 3,7 après évitement). D'où une première catégorie, ajoutée avant la série :

1. **démarrage après départ de la place** : en mouvement (1 m/s ou plus) au plus 1 s (`REACT_S`) après que sa place s'est écartée de 2 m (`LEAVE_M`) depuis le début de l'immobilité ; sous-type saut de place (3 m ou plus en 0,5 s, `JUMP_M`) ou glissement ;
2. sinon, sur les relevés de l'attente : **rôle sans retour** (action autre que tenir sa place ou se replacer, à l'instant compté) ;
3. **cible distincte de la place** : à moins de 2 m (`NEAR_M`) de sa cible en médiane, la place ailleurs ; sous-type ligne de passe, erreur de Positioning (au moins la moitié de l'écart cible-place), autre ;
4. **loi proportionnelle** : cible à 2 m ou plus, vitesse visée médiane sous 1,5 m/s (`SLOW_MPS`) ;
5. **inertie** : vitesse visée atteinte non.

Lien avec le coulissement : fenêtres de 2 s de l'équipe qui défend où le ballon se déplace de 5 m ou plus en largeur ; déplacement du joueur et de sa place dans le sens du ballon, rapporté à celui du ballon, par action et part d'allure (min(1, écart à la cible / tolérance de Teamwork)) au début de la fenêtre.

Séries : 100 matchs, graines 0 à 99, PC, moteur `L119` (branche) et moteur `3c6913c` (copie de travail `C:\simulafoot-series\L119c-base`, sonde copiée, empreinte du fichier identique) ; appariement par match des épisodes par mécanisme (les matchs divergent d'un moteur à l'autre : les épisodes communs au même instant ne sont pas appariables un à un, on apparie les comptes par match).

## Résultat (11/12/2026, PC, graines 0 à 99)

Relevés : `mesures/L119c-apres-100.json` (moteur `L119`, 14 Mo) et `mesures/L119c-base-100.json` (moteur `3c6913c`, 8 Mo), logs `L119c-apres-100.log`, `L119c-base-100.log` ; tableau et appariement : `L119c-comparaison.log` (`.venv\Scripts\python.exe -m scripts.sonde_figes --analyse .scratch\v2-realisme\mesures\L119c-apres-100.json --base .scratch\v2-realisme\mesures\L119c-base-100.json`). Contrôle : 75,7 et 43,3 figés par match, les chiffres du `L119b` (mêmes graines, même machine) ; total apparié + 32,43 ± 4,87, celui de l'attribution du `L119b`.

| Mécanisme (épisodes par match) | `3c6913c` | `L119` | Écart apparié |
|---|---|---|---|
| Démarrage après départ de la place | 34,89 | 60,79 | + 25,90 ± 4,07 |
| Rôle sans retour | 4,68 | 5,25 | + 0,57 ± 0,70 |
| Cible distincte de la place | 3,00 | 4,94 | + 1,94 ± 0,61 |
| Inertie | 0,72 | 3,12 | + 2,40 ± 0,61 |
| Loi proportionnelle | 0,00 | 1,62 | + 1,62 ± 0,51 |
| **Total** | **43,29** | **75,72** | **+ 32,43 ± 4,87** |

Critère d'arrêt atteint : 100 % des épisodes attribués à un mécanisme nommé (aucun inexpliqué).

1. **80 % des figés ne sont pas des joueurs figés** (80,3 % au moteur `L119`, 80,6 % avant) : immobile à sa place (écart médian 0,4 m), le joueur voit sa place partir (saut de 3 m ou plus en 0,5 s dans 89 % des cas : changement de situation perçue, transition défensive surtout) et il est en mouvement au relevé suivant (attente médiane 0,5 s ; 3,9 m/s demandés, que l'évitement et le pas rendent). La définition de la sonde du bloc compte l'immobilité d'avant le départ de la place : c'est un artefact de mesure, présent dans les deux moteurs. Il fait **80 % de la hausse** (+ 25,9 sur + 32,4).
2. **Pourquoi plus de ces démarrages avec le `L119`** : hypothèse de la fenêtre plus longue (suivi lent sous 1 m/s) **réfutée** (`L119c-exposition.py`, 20 matchs par moteur, `L119c-exposition.log`) : immobile depuis 3 s ou plus 322 contre 313 min-joueur par match, à l'arrêt net dans les deux cas (vitesse médiane 0, 81 % et 84 % sous 0,2 m/s) ; sauts de place 10 259 contre 10 212 par match. Ce qui change : la part des sauts qui tombent sur un joueur immobile depuis 3 s, 1,2 % contre 0,8 % (118,9 contre 78,3 par match). La raison de cette coïncidence (quels joueurs sont arrêtés quand leur place saute) n'est pas établie ; sans effet sur le jeu, le joueur démarrant dans la seconde dans les deux moteurs.
3. **Vrais figés** (hors démarrage, `L119c-vrais-figes.log`) : 8,40 -> 14,93 par match, + 6,53 ± 1,47 (p = 3,6e-18), environ 0,7 par joueur et par match. Dont, dus à la loi du `L119` : loi proportionnelle + 1,62 (cible à 2,5 m, 1,28 m/s demandés, attente 2,5 s) et inertie + 2,40 (vitesse visée médiane 1,83 m/s contre 3,62 avant : demande réduite par la loi, au-dessus du seuil de 1,5 m/s) ; cible distincte de la place + 1,94 (erreur de Positioning surtout : la place sans erreur est ailleurs ; mais au moteur `L119` ces épisodes ont 1,1 m/s demandés à 1,19 m de la cible, contre 8,37 m/s à 0,01 m avant : le joueur suit lentement une cible qui bouge, signature de la loi ; une partie de ce + 1,94 vient donc d'elle, réserve A2 de l'expert). Part due à la loi : **+ 4 à + 6 vrais figés par match** ; rôle sans retour + 0,57 (non significatif).
4. **Coulissement : lien écarté.** Déplacement en largeur rapporté au ballon (ballon déplacé de 5 m ou plus en 2 s), tous joueurs : joueur 0,141 contre 0,144 avant, place 0,385 contre 0,385. Le retard derrière la place existe autant avant le `L119` et même à pleine allure (« se replacer », part = 1 : 0,133 contre 0,134) ; il ne vient pas des figés. Par groupe, les sens divergent : « tenir sa place », part < 1 : 0,112 contre 0,099 avant ; « se replacer », part < 1 : 0,076 contre 0,127 avant (réserve A1 de l'expert). Les groupes ne se comparent pas d'un moteur à l'autre (effet de composition : la loi change qui est sous sa tolérance ; « se replacer, part < 1 » compte 117 789 relevés contre 591 196 avant) ; seul l'agrégat se lit. La loi ralentit donc bien en largeur ceux qui reviennent de près, mais sans effet sur le coulissement de l'équipe. Sujet du coulissement rendu à la porte A, avec cette précision.
5. Par poste (moteur `L119`) : DC 22,7 % des épisodes en démarrages, puis MC et LB (11,3 % chacun) ; les vrais figés se concentrent sur DC (rôle sans retour 2,3 %, cible distincte 2,1 %).

**Deux décisions distinctes pour le propriétaire (non codées)** (réserve A3 de l'expert : redéfinir une métrique après un rouge ne lève pas ce rouge) :

1. **Définition de la métrique** (outillage, indépendante du rouge) : ne compter figé que le joueur qui reste sous 1 m/s plus de 1 s après que sa place s'est écartée. Ticket local sur `scripts/sonde_bloc.py` ; la porte A fige ses métriques : le changement s'appliquerait à la porte A seulement sur décision explicite. Avec elle, le rouge **demeure** : 8,4 -> 14,9 par match, + 78 % (0,7 par joueur et par match).
2. **Décision sur le rouge** (vrais figés) :
   - B : accepter la hausse (+ 4 à + 6 vrais figés par match dus à la loi) comme le prix du retour progressif, et lever l'arrêt du `L105` ;
   - C : retoucher la loi du `L119` (plancher d'allure quand l'écart à la place grandit vite, par exemple) : systémique, après la porte A (`L121`), contre ses gains (arrêts − 30 % et − 54 %).

## Comments

**Passage 1 (11/12/2026)** : expert APPROVED_WITH_RESERVATIONS (`mesures/L119c-expert-1.md`). A1 réserve : groupe « se replacer, part < 1 » (0,127 -> 0,076) omis au point 4 ; A2 réserve : part due à la loi sous-estimée (cible distincte à 1,1 m/s, + 4 à + 6) ; A3 réserve : option A présentée comme levant le rouge alors qu'elle redéfinit une métrique de porte. Les trois corrigées dans le texte sans attendre (points 3 et 4, options séparées en deux décisions) ; aucun code modifié.

**Passage 2 (11/12/2026)** : expert APPROVED (`mesures/L119c-expert-2.md`, A1 à A3 levées, aucune anomalie) ; QC VALIDÉ (réserve de forme non bloquante : le ticket ne dit pas que le test de la sonde fixe aussi les seuils ; il les fixe, `tests/test_sonde_figes.py`) ; clôture `cloture.py decision` VALIDÉ. À surveiller à la porte A (expert) : pourquoi les sauts de place tombent plus souvent sur un joueur arrêté (1,2 % contre 0,8 %) ; vrais figés concentrés sur les DC.

**Durée** : estimée 2 h (1 h 20 + clôture allégée 40 min) ; réelle environ 1 h 10 de travail (sonde, essai et test 35 min, lecture, exposition et rapport 20 min, clôture en deux passages 15 min), − 42 %. Cause : sonde héritée de celle du bloc, mécanisme net dès l'essai de 2 matchs, clôture sans demande de vérification. Temps machine à part : environ 50 min (deux séries de 100 matchs à 20 min, exposition 2 × 3 min, suite complète 3 min 36).
