# L35b: Gardien : sortie engagée et course vers le point de contact

**Origine :** lot `L35` (06/12/2026), sonde `.scratch/v2-realisme/mesures/L35-sonde-sorties.py` et changement 4 rejeté. **Priorité :** P1 (le gardien perd la plupart des sorties serrées). **Catégorie :** décision et mouvement.

**Constat mesuré (06/12/2026, PC, 38 matchs, code du `03m`) :** sur 135 sorties accordées par la course (toutes sur ballon en mouvement), celles où le gardien a moins de 1 s d'avance au point de contact (82) ne lui rendent le ballon que 5 fois (l'adversaire 45 fois, 10 buts encaissés dans les 15 s) ; avec 1 s ou plus (53), 25 fois. Exiger 0,5 s de plus au contact (changement 4 du `L35`) a fait chuter les sorties disputées gagnées de 14 % à 7 % : l'avance au contact se recalcule à chaque instant, et un gardien déjà sorti fait demi-tour dès qu'elle passe sous le seuil. Autre cause probable : en sortie, il court vers `loose_ball_target` (près du ballon), pas vers son point de contact.

**What to build :**
- **Sortie engagée** : une fois sorti, le gardien n'abandonne que si l'adversaire touchera clairement le ballon avant lui (seuil de renoncement distinct du seuil de sortie, hystérésis), pas à chaque fluctuation de l'avance.
- **Course vers le point de contact** (`gardien.contact`) plutôt que vers `loose_ball_target`, en sortie.
- Puis, seulement ensuite, essayer une marge au contact plus grande (série à part).

**Mesurer :** sorties disputées gagnées, ballon à 3 s à l'adversaire, tir adverse dans les 5 s, demi-tours en sortie (indicateur à créer), sorties par match.

**Blocked by :** `L35`.

**Status:** livré (06/12/2026), validé expert + QC

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 20 min |
| Développement | 40 min |
| Tests | 30 min |
| Intégration et vérifications | 30 min |
| **Total (travail effectif)** | **2 h** |

Confiance : moyenne. Temps machine hors total : deux séries de 100 matchs (≈ 19 min chacune sur le PC), sonde (≈ 4 min), suite complète (≈ 3 min).

## Acceptance criteria

- [x] Critères chiffrés posés avant le code (section « Lancement »)
- [x] Scène : sortie engagée qui ne fait pas demi-tour sur une fluctuation de l'avance (`tests/test_v2engine_gardien_sortie_engagee.py`)
- [x] Série : sorties disputées gagnées + 9,1 points (significatif), demi-tours 29,1 % → 3,7 % (changement 1, livré) ; course vers le point de contact mesurée et retirée (changement 2)
- [x] Déterminisme : trois matchs de 15 min calculés deux fois, mêmes empreintes (`L35b-empreintes.py`, `L35b-empreintes.txt`, PC ; identiques à celles du `L35` : aucune sortie engagée ne change ces trois extraits) ; suite complète : 4 143 passés, 5 ignorés (NLG), PC, en parallèle, 3 min 03 (4 137 + 6 cas ajoutés)

**Durée réelle :** environ 1 h 45 de travail effectif (analyse 20 min, développement 35 min, tests 20 min, intégration, mesures et documentation 30 min) contre 2 h estimées, − 13 % ; durée non chronométrée, estimée après coup. Temps machine hors total : trois séries de 100 matchs (18 min chacune, figées dans des worktrees), une suite complète (3 min 03), empreintes (≈ 2 min). 6 cas de test ajoutés.

**Diff de code moteur :** `gardien.py` + 18 / − 5, `cerveau.py` + 7 / − 1, `ball_state.py` + 3.

## Comments

### Lancement (06/12/2026, PC)

Demande du propriétaire : « Lance le l35b ». Branche `claude/v2-realisme-L35b`, partie de `main` (`bed3ab4`, lot `L35` fusionné). Estimation reprise : 2 h (inchangée), confiance moyenne ; temps machine : trois séries de 100 matchs (avant, changement 1, changement 2), ≈ 20 min chacune à `--processus 19`, suite complète ≈ 3 min. La marge au contact plus grande reste hors de ce ticket (série à part, après celui-ci).

Constante nouvelle : `ABANDON_LEAD_S` 0,3 s (ordre de grandeur d'un temps de réaction ; chiffres réels non trouvés), proposée par Claude, acceptée par délégation (03/12/2026).

Indicateur nouveau (banc) : « gardien : demi-tours en sortie » : passage de `sortie` à « placement, ballon libre laissé » (le ballon est encore libre à sa portée, il y renonce), par match et en part des sorties. Remarque : les sorties se comptent par épisodes d'état `sortie` ; une sortie interrompue puis reprise en comptait deux, et donc deux sorties disputées. Moins de demi-tours peut faire baisser « sorties par match » sans que le gardien sorte moins souvent.

**Changement 1 : sortie engagée (hystérésis).** Une fois sorti (course accordée), le gardien est inscrit dans `BallState.keeper_rushes`. Tant qu'il y est, `gardien.race(..., engaged=True)` ne demande plus sa marge de sortie : il ne renonce que si un adversaire de champ touche le ballon plus de `ABANDON_LEAD_S` avant lui, chacun à son point de contact, ou si le point visé sort de sa portée (distance maximale de sortie plus `WHIM_EXTRA_M`). Il en est retiré quand il renonce ou quand le ballon n'est plus libre à sa portée.

**Changement 2 : course vers le point de contact.** En sortie, le gardien vise son point de contact (`gardien.contact`, porté par `Race.keeper_point`) au lieu de `loose_ball_target`.

Critères (posés avant les séries, 100 matchs appariés, PC ; changement 1 : avant = `L35b-avant-100.json` ; changement 2 : avant = série du changement 1) :
- demi-tours en sortie (part des sorties) : en baisse (changement 1) ;
- sorties disputées gagnées (part) : hausse d'au moins 3 points (sur le ticket, contre l'avant) ;
- ballons avec sortie, ballon à 3 s à l'adversaire (part) : en baisse ;
- ballons avec sortie, tir adverse dans les 5 s (part) : en baisse ou dans le bruit ;
- sorties réussies (part) : sans baisse significative ;
- buts, tirs, passes par match : dans le bruit ou expliqués.

### Résultats (06/12/2026, PC, 100 matchs appariés par série, `--processus 19`)

Relevés : `.scratch/v2-realisme/mesures/L35b-avant-100.json` (`main`, `bed3ab4`, avec l'indicateur des demi-tours, worktree), `L35b-c1-apres-100.json` (changement 1, worktree figé), `L35b-c2-apres-100.json` (changement 2) ; comparaisons `L35b-*-comparaison.txt`. Durée machine : 18 min par série.

**Changement 1 (sortie engagée)** (avant → après, écart apparié) :
- demi-tours en sortie, part des sorties : 29,1 % → 3,7 % (− 27,5 points, IC [− 33,9 ; − 21,0], significatif) ; par match 1,16 → 0,15 ;
- sorties disputées gagnées : 16,8 % → 26,2 % (+ 9,1 points apparié, IC [+ 3,4 ; + 14,7], significatif ; critère + 3 points **tenu**) ;
- sorties réussies : 17,5 % → 27,6 % (+ 10,5 points, significatif) ;
- ballon à 3 s à l'adversaire : 17,7 % → 13,9 % (− 3,1 points, IC [− 6,9 ; + 0,6], dans le bruit, dans le sens attendu) ;
- tir adverse dans les 5 s : 16,4 % → 15,7 % (− 1,9 point, bruit) ;
- sorties par match 3,99 → 4,10 (bruit) : le gardien ne sort pas plus souvent, il va au bout ; sorties hors de sa surface − 3,2 points (significatif) ;
- buts − 0,11, tirs par équipe + 0,17, passes + 0,2 (bruit). Critères tenus.

**Changement 2 (course vers le point de contact), avant = changement 1 : rejeté.** Sorties disputées gagnées 26,2 % → 20,9 % (− 3,7 points apparié, IC [− 9,9 ; + 2,5]) ; ballon à 3 s à l'adversaire + 3,1 points ; tir adverse dans les 5 s + 1,7 point ; sorties réussies − 1,1 point ; buts + 0,15 ; tous dans le bruit, mais tous dans le mauvais sens. Sur le ticket entier (avant → changement 2), le gain des sorties disputées gagnées n'est plus significatif (+ 5,4 points, IC [− 1,7 ; + 12,4]) et le ballon à l'adversaire revient à son niveau d'avant ; le changement 1 seul fait mieux. Hypothèse, non vérifiée : le point de contact est le premier point de la trajectoire qu'il atteint juste à temps, à pleine vitesse. Il y arrive donc sans marge et décélère à l'arrivée (loi d'arrivée de `movement.step`), alors que `loose_ball_target`, plus près du ballon, le fait courir à pleine vitesse jusqu'au contact. Décision (06/12/2026, sur les mesures) : code et test du changement 2 retirés ; le code livré est celui de la série `L35b-c1-apres-100.json`. Suite possible : viser le point de contact avec une vitesse d'arrivée non nulle (`target_velocity` du ballon), à mesurer à part.

#### Clôture (06/12/2026)

- Expert (passage 1) : APPROVED. Contrôle qualité : VALIDÉ. Décision de clôture : VALIDÉ.
- Facultatif (non bloquant) : A1 raison « trop loin de son but » affichée au lieu de « coupe la trajectoire » quand un gardien engagé renonce sur la distance alors qu'un adversaire le coupe (trace seulement) ; A2 empreintes de déterminisme sans sortie engagée (prendre un extrait plus long pour ce sous-système). QC : baisse du ballon à l'adversaire non significative.
- À surveiller (expert) : à l'essai d'une marge au contact plus grande, « ballon à 3 s à l'adversaire » et « tir adverse dans les 5 s » sur les ballons avec sortie.
