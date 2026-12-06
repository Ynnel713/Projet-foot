# 05: Défenseurs centraux : rôles des trois styles et défenseur de zone

**Chantier :** `v2-styles-joueurs`. **Priorité :** P1 (1 346 DC dans la base, aujourd'hui tous identiques). **Catégorie :** comportement.

**Status:** livré (06/12/2026), validé expert + QC

**Catalogue redéfini par le propriétaire le 05/12/2026** (19 styles, qui est le joueur et non une consigne d'équipe, `spec.md`) : ce ticket est mis à jour en conséquence.

**Découpé le 06/12/2026 après le passage 1 de clôture (refusé), sur décision du propriétaire (« On decoupe ») :** ce
ticket livre les rôles des trois styles de central et le comportement du défenseur de zone (réserve A5 corrigée). Le
stoppeur passe au ticket [`05b`](05b-stoppeur-suivi-continu.md), le libéro relanceur au ticket
[`05c`](05c-libero-relanceur-conduite-et-passe-verticale.md) ; leurs essais de code sont gardés en patch
(`mesures/05b-essai-stoppeur.patch`, `mesures/05c-essai-libero.patch`) et leurs mesures repris dans ces tickets.

**En clair :** les trois styles de central ont désormais leur propre rôle dans le moteur (stoppeur, défenseur de zone,
libéro relanceur), placés comme le défenseur central. Le défenseur de zone, bien placé et attentif plutôt que combatif,
tient sa zone et la ligne au lieu de suivre l'attaquant qui décroche (il le laisse au milieu), comble en premier la
place d'un partenaire sorti et couvre la profondeur en priorité. Stoppeur et libéro relanceur jouent encore comme le
défenseur central par défaut jusqu'aux tickets 05b et 05c.

**What to build :**
1. Rôles dédiés des trois styles (`roles.STYLE_ROLE`), placés comme le défenseur central (`bloc`), sans effet sur le jeu
   tant qu'aucun comportement ne les lit.
2. Défenseur de zone : tient sa zone et la ligne, ne sort pas sur l'attaquant qui décroche (le laisse au milieu), sauf
   si personne d'autre ne peut marquer un attaquant dangereux (réserve A5) ; désigné en priorité pour compenser et pour
   couvrir la profondeur (`bloc`, ticket `v2-realisme/10c`).

**Anti double comptage :** le style ne change ni la distance de marquage (Marking), ni la vitesse (Pace).

## Acceptance criteria
- [ ] Série avant/après de 100 matchs ; buts et tirs dans le bruit ou écart expliqué
- [ ] Défenseur de zone : sorties hors de la ligne en marquage moins fréquentes (seuil chiffré ci-dessous)
- [ ] Rôles seuls neutres (mêmes empreintes que `main`)
- [ ] Déterminisme, suite complète, diff moteur ≤ 400 lignes
- Critères déplacés par le découpage : distance de suivi du stoppeur et banc apparié des charnières au `05b`, conduites
  et passes verticales du libéro au `05c`.

## Estimation
Analyse 45 min, développement 1 h 45, tests 45 min, vérifications 30 min. **Total 3 h 45.** Confiance moyenne. Temps machine : quatre séries de 100 matchs (≈ 40 min), une à la fois.

**Blocked by :** 02.

## Critères chiffrés (posés le 06/12/2026, avant les séries « après »)

Relevé par style de central (`releve_dc`, 38 matchs de 90 min, PC, graine 20260923 + i) et série de 100 matchs
(`bench_series --processus 19`) ; série « avant » : `02-apres2-100.json` (même moteur que `main` 0288d8b, aucun commit
moteur depuis le ticket 02, même PC).
- défenseur de zone : sorties de ligne en marquage par 90 min ≤ 27,3 (avant 34,1, − 20 %) ;
- buts et tirs dans le bruit, ou écart expliqué ;
- rôles seuls : empreintes identiques à `main`.
Critères du stoppeur, du libéro relanceur et du banc apparié des charnières : déplacés aux tickets `05b` et `05c` par
le découpage (posés le même jour, inchangés).

## Résultats (06/12/2026, PC, après découpage)

**Réalisation** (aucun fichier protégé, aucune constante nouvelle ; diff moteur 48 lignes ajoutées, 12 retirées) :
- `roles.py` : trois rôles dédiés, `stoppeur`, `défenseur de zone`, `libéro relanceur` (`STYLE_ROLE`), regroupés dans
  `CENTRE_BACK_ROLES` ; l'intensité de leur style s'applique désormais (`style_plays_its_role`). `bloc.py` : mêmes places
  que le défenseur central ; l'écartement de construction des centraux (8 m) n'est pas modulé par l'intensité (forme
  collective). Rôles seuls, sans comportement : trois matchs de 15 min, empreintes identiques à `main` (`559d4aaf…`,
  `ddd483af…`, `66f54731…`).
- Défenseur de zone (`defense._holds_his_line`, `_rank`, `bloc` 10c) : ne prend pas un marquage qui le sort de sa ligne
  (`line_exit`), même couvert, ni un suivi du pressing collectif ; exception (réserve A5 du passage 1) : si aucun
  autre défenseur libre ne peut marquer un attaquant dangereux (25 m), il le marque. Premier des centraux pour
  compenser (`_rank` : milieu défensif, défenseur de zone, autre central, latéral opposé) ; couvre la profondeur en
  priorité dans la dernière ligne.
- Stoppeur et libéro relanceur : rôle seulement, jeu du défenseur central par défaut (tickets `05b`, `05c`).

**Défenseur de zone — atteint.** Relevé (`05-releve-zone-seule.json`) : sorties en marquage **34,1 -> 15,4** par 90 min
(− 55 %, critère − 20 %), avance moyenne au plus loin de chaque sortie 8,3 -> 5,5 m, temps à plus de 10 m devant le
partenaire le plus reculé 0,18 -> 0,03 min par 90. Les autres centraux ne changent pas dans le bruit du relevé
(stoppeur 33,8 -> 35,0, libéro 34,9 -> 35,6 sorties par 90).

**Série de 100 matchs** (`05-zone-seule-100.json` contre `02-apres2-100.json`) : buts + 0,22 par match [− 0,37 ; + 0,81],
tirs par équipe + 0,38 [− 0,22 ; + 0,97], part des tirs cadrés − 0,0002 [− 0,021 ; + 0,021] : dans le bruit. Buts de
l'adversaire dans les 15 s d'une perte dans son tiers défensif + 0,19 [− 0,008 ; + 0,39] : n'est plus significatif
depuis la réserve A5 (+ 0,22 [+ 0,005 ; + 0,44] au passage 1), à surveiller. 183 indicateurs sur 3 316 ont un écart
significatif (5,5 %, attendu par hasard environ 5 %) ; effet émergent notable : appels dans le dos + 4,5 par match
[+ 1,7 ; + 7,3] et appels + 10,7 par match [+ 1,4 ; + 19,9] : l'attaquant qui décroche n'est plus suivi par le
défenseur de zone et reste libre de repartir en appel (explication plausible, non démontrée).

**Tests :** 7 cas (`test_v2engine_styles_centraux.py` : ligne tenue face au central par défaut et au stoppeur, marquage
dans sa ligne, rang de compensation, couverture de la profondeur, réserve A5), 2 adaptés (`test_v2engine_roles.py` :
rôles des trois styles, aucun rôle orphelin). Suite : **4 133 passés, 5 ignorés** (PC, en parallèle, 3 min 44 ; tests
NLG ignorés, venv absent). Déterminisme : trois matchs de 15 min, deux exécutions, mêmes empreintes (`353b5cd9…`,
`ddd483af…`, `0b010422…`).

**Durée :** estimée 3 h 45 pour les trois styles, réévaluée à 4 h 30 après le premier essai du stoppeur ; réelle environ
5 h 15 (analyse 50 min, développement 1 h 30, tests 50 min, mesures, diagnostics, découpage et rapports 2 h 05), + 40 %.
Cause : critères du stoppeur et du libéro non atteints au passage 1, découpage en 05b et 05c (création des tickets,
retrait du code, réserve A5, nouvelle série). Temps machine hors total : sept séries de 100 matchs ou équivalent
(environ 2 h 20), sept relevés de 38 matchs (environ 30 min), banc apparié (11 min), trois suites complètes (environ
10 min).

## Comments

- 06/12/2026, passage 1 (trois styles) : expert REJECTED, QC REFUSÉ ; clôture REFUSÉ. A1 (bloquant) : critère du stoppeur
  non atteint (avance moyenne 7,3 m pour ≥ 10,4) ; cause probable A4 : suivi sans hystérésis. A2 (bloquant) : libéro
  + 7 % pour + 15 %, conduites inchangées. A3 (bloquant) : banc apparié sans différence (+ 0,05 [− 0,35 ; + 0,45]).
  A5 (réserve) : le défenseur de zone peut laisser un attaquant libre dans les 25 m quand personne d'autre n'est libre.
  A6, A7 facultatifs. QC : même constat, plus la réserve sur les constantes validées par délégation générale.
- 06/12/2026, découpage décidé par le propriétaire (« On decoupe ») : ce ticket garde les rôles et le défenseur de zone,
  A5 corrigée (`test_the_zone_defender_marks_a_dangerous_striker_nobody_else_can_mark`) ; stoppeur (A1, A3, A4) au
  `05b`, libéro (A2) au `05c` ; leurs constantes (`STOPPER_FOLLOW_M`, `LIBERO_*`) retirées du code, à reproposer dans
  ces tickets.
- 06/12/2026, passage 2 (périmètre découpé) : expert APPROVED, QC VALIDÉ ; clôture VALIDÉ. Aucune anomalie bloquante.
  A1 (facultatif) : pas d'hystérésis au seuil de ligne du défenseur de zone (`_holds_his_line`), va-et-vient possible
  du marquage autour de 10 m, à regarder à l'écran. A2 (facultatif) : buts après une perte dans le tiers défensif
  + 0,19 [− 0,008 ; + 0,39], à suivre dans la série du `05b`. QC : mêmes réserves non bloquantes, plus les appels dans
  le dos (+ 4,5 par match) consignés comme effet émergent.
