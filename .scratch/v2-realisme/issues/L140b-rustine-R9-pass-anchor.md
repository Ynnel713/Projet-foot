# L140b: Rustine R9 `pass_anchor` (marge pendant le vol de la passe, L113) : diagnostic, puis retrait ou réécriture

**Status:** livré (14/12/2026), validé expert + QC ; phase 0, ordre 8 (`L136`), deuxième des trois tickets du `L140` découpé, après le `L140a`.

**Origine :** `L140`, découpé au lancement sur décision du propriétaire du 14/12/2026 (« GO, découpe et lance le L140a »). R9 de l'audit du `L115` : `v2engine/defense.py`, `pass_anchor` : pendant le vol d'une passe, le suiveur en place garde son receveur tant qu'il reste à `FOLLOW_M` du point de réception du premier instant de la passe (marge posée au `L113` contre les lâchers au rayon : 80 % des lâchers au `L112b`).

**Classification :** systémique. **Critère d'arrêt :** si le retrait dégrade la porte A hors de sa bande avec écart significatif, ou déplace le défaut ailleurs (leçon `L111`), arrêt et retour au propriétaire. Lu comme au `L140a` (règle « Aucune rustine ») : le retour du défaut d'origine n'arrête pas le ticket ; la ligne rouge de la porte A (ballons libres disputés, effet du défaut d'origine) a été soumise au propriétaire et acceptée le 14/12/2026.

**What to build :** diagnostic sans code (la cause existe-t-elle encore, et où) ; proposition au propriétaire (retrait, réécriture à la cause, ou maintien motivé) ; correctif choisi, série avant/après (100 matchs, PC) et gardes de la porte A.

**Blocked by :** `L140a`. **Bloque :** `L141`.

## Estimation

| Poste | Durée |
|---|---|
| Diagnostic | 40 min |
| Correctif et tests | 40 min |
| Rapport | 20 min |
| Clôture | 1 h 20 |
| **Total** | **3 h** |

Confiance : faible. Temps machine à part : une paire de séries de 100 matchs (environ 20 min, PC), porte A, suite complète.

## Acceptance criteria

- [x] Diagnostic : cause d'origine présente ou non, couche de la cause, poids en match
- [x] Proposition au propriétaire, décision datée citée
- [x] Correctif choisi, série avant/après, porte A dans sa bande, aucun report du défaut ; témoins de la règle 4 lus (porte A : 24 vertes, ligne 13 rouge acceptée par le propriétaire le 14/12/2026 comme effet du défaut d'origine)
- [x] Déterminisme à graine fixée ; suite complète passée

## Comments
- 14/12/2026, création par découpage du `L140`.
- 14/12/2026, lancement sur décision du propriétaire (« GO, lance le L140b »). Branche `claude/v2-realisme-L140b`, créée depuis `main` à `9353cc5` (règle des branches) ; le `L140a` (livré, `257f7c9`, sur sa branche) n'est pas dans cette base : ses changements touchent `decision.py`, pas le suivi du pressing. Règle applicable : « Aucune rustine » (`CLAUDE.md` de la branche du `L140a`, décision du propriétaire du 14/12/2026), critère d'arrêt lu comme au `L140a` : le retour du défaut d'origine (le suiveur qui lâche puis reprend son receveur pendant la passe) n'arrête pas le ticket ; une incohérence nouvelle l'arrête.

### Diagnostic : lecture du code (14/12/2026, base `9353cc5`)

**R9 (`DefensiveRoles.pass_anchor`, `v2engine/defense.py`).** Pendant un pressing d'équipe, les partenaires qui suivent (tirage de Teamwork) prennent en marquage un receveur à `FOLLOW_M` = 15 m ou moins du porteur ; pendant une passe en vol, le centre du rayon est le point de réception, recalculé à chaque tick (`receiving_point`), qui glisse. Défaut d'origine (`L112b`, `L113`) : le suiveur lâchait son receveur quand le centre glissait de quelques décimètres, puis le reprenait (70,5 % des lâchers au rayon dans une marge de 2,5 m ; 80,5 % des lâchers avec un centre qui glisse ou saute). R9 (variante étroite décidée par le propriétaire, 10/12/2026) : le suiveur en place garde son receveur s'il reste à `FOLLOW_M` du point de réception du premier tick de la passe. Effet mesuré au `L113` : changements de rôle dus au suivi 2,02 → 1,69 par joueur et par minute (− 16 %), allers-retours 0,75 → 0,58 (− 23 %) ; ballons libres disputés − 6 % (accepté).

**Cause, à confirmer :** le suivi n'a pas d'engagement : à chaque tick, la décision de suivre est reprise sur un seuil de distance, sans mémoire ni temps de réaction ; R9 répare ce défaut pendant le seul vol de la passe (le receveur qui sort du rayon ballon au pied n'est pas traité, `L115`). Le `L118a` a clos S1 (changement de porteur) et laissé ouverte la piste « va-et-vient des attributions sans événement du ballon (suivi du pressing, marquage) ». Couche de la cause : la décision de suivre (`DefensiveRoles.update`, fin), pas la géométrie du rayon. R9 n'a ni attribut ni constante, mais elle agit là où le défaut se voit (le lâcher pendant la passe) : rustine au sens de `CLAUDE.md` (marge posée sur le symptôme).

### Mesure : critères déclarés avant la série (14/12/2026)

Sonde hors dépôt `.scratch/v2-realisme/mesures/L140b-sans-r9.py` : `scripts.sonde_trace_sans_ballon` et `scripts.bench_series`, 100 matchs, graines 0 à 99, PC, R9 neutralisée en mémoire (`pass_anchor` toujours None). Références (moteur de `main` = moteur du `L133`, `git diff df42ca3 9353cc5 -- v2engine` vide) : trace `mesures/L130-main-trace-100.json` (sonde corrigée au `L130`), banc `mesures/L133-apres-100.json`.

| Critère | Lecture |
|---|---|
| N1 : changements de rôle dus au suivi du pressing (cause « attribution : suivi du pressing d'équipe », par joueur et par minute), référence contre sans R9 | hausse d'au moins 10 % : R9 porte encore un effet ; moins de 5 % : R9 sans effet mesurable aujourd'hui |
| N2 : allers-retours en 2 s dus au suivi, marquage (rôle quitté, allers-retours) | témoins du même défaut, lus sans seuil |
| N3 : charge (distance au-dessus de 19,8 km/h, km par poste), pressings suivis d'une récupération en 5 s, couverture du presseur | témoins de non-dégradation (critères bloquants du `L113`), lus sans seuil au diagnostic |
| N4 : texture (ballons libres disputés, contacts francs, passes réussies) | témoin de l'effet accepté au `L113` (− 6 % de ballons libres disputés), lu sans seuil |
| Témoins de la règle 4 (buts, tirs par équipe, face-à-face) | lus, sans seuil |

### Diagnostic : mesure (14/12/2026, 100 matchs, graines 0 à 99, PC)

Relevés : `mesures/L140b-sans-r9-trace-100.log` (sonde de trace, R9 neutralisée), `mesures/L140b-reference-trace-100.log` (analyse rejouée de `L130-main-trace-100.json` : son journal d'origine s'arrêtait sur une erreur d'encodage à l'affichage), `mesures/L140b-sans-r9-100.log` (banc), `mesures/L140b-diag-comparaison.log` (`bench_series --comparer L133-apres-100.json L140b-sans-r9-100.json --criteres "buts par match ; contacts francs par match ; contre-pressings, par match"`).

| Critère | Référence (avec R9) | Sans R9 | Lecture |
|---|---|---|---|
| N1 : changements de rôle dus au suivi du pressing (par joueur et par minute) | 1,67 | 2,00 | **+ 20 %** : R9 porte encore son effet (seuil 10 %) ; retour au niveau d'avant le `L113` (2,02) |
| N2 : allers-retours en 2 s dus au suivi (par minute) | 0,57 | 0,75 | + 32 % (avant le `L113` : 0,75) |
| N2 : défense, marquage : rôle quitté / allers-retours (par minute) | 28,35 / 6,29 | 29,89 / 7,01 | en hausse |
| N2 : presseur et couverture (invariants de la sonde) | — | — | identiques à 1 % près |
| N3 : distance au-dessus de 19,8 km/h par poste | — | — | aucun écart significatif (AD − 22 ± 36 m, AG + 24 ± 38, MDC + 4 ± 26) |
| N3 : pressings suivis d'une récupération en 5 s ; couverture du presseur | — | — | + 0,3 ± 0,3 point (significatif brut, pas après contrôle) ; − 0,00 ± 0,4 point |
| N4 : ballons libres disputés par match | — | — | **+ 33,7 ± 6,5 (+ 6,7 %, significatif)** : l'effet accepté au `L113` (− 6 %) s'inverse |
| N4 : désignations de chasseur par match | — | — | **+ 40,9 ± 8 (significatif)** |
| N4 : contacts francs par match ; passes réussies | — | — | − 9,7 ± 12 (critère déclaré, non significatif) ; − 0,2 ± 0,25 point |
| Règle 4 : buts par match ; tirs par équipe ; tirs en face-à-face | — | — | − 0,05 ± 0,71 (critère déclaré) ; + 0,03 ± 0,63 ; + 0,37 ± 0,91 : dans le bruit |
| Pressings d'équipe ; contre-pressings ; buts en transition | — | — | + 7,6 ± 10 ; + 2,0 ± 3,7 (critère déclaré) ; + 0,23 ± 0,38 : non significatifs |

Après contrôle des fausses découvertes, seuls deux indicateurs du banc bougent : les ballons libres disputés et les désignations de chasseur (le même fait).

**Lecture.** R9 fait encore exactement ce qu'elle faisait au `L113` : sans elle, le clignotement du suivi revient à son niveau d'avant (2,00 contre 2,02 ; 0,75 contre 0,75) et l'effet de texture s'inverse (ballons libres disputés + 6,7 %, contre − 6 % à l'introduction). Rien d'autre ne bouge : charge, pressing et couverture intacts, témoins de la règle 4 dans le bruit. Le retrait ne crée pas d'incohérence nouvelle ; il rend le défaut d'origine (le suiveur lâche puis reprend son receveur quand le point de réception glisse).

### Avis de Fred (14/12/2026, niveau 3 : la question part au propriétaire)

Option A recommandée : retirer R9, défaut d'origine rendu ; créer un diagnostic sans code moteur, « engagement des attributions défensives sans événement du ballon (suivi du pressing et marquage ensemble) », rangé en fin de phase 2 (défense, porte `L54`), règle 2. B rejetée (mécanisme nouveau avec constante à fonder ; cause partagée avec le marquage, qui clignote aussi sans R9 : rôle quitté 28,35 → 29,89, allers-retours 6,29 → 7,01 par minute ; relève de la phase 2). C exclue (rustine). Ballons libres disputés + 6,7 % : témoin de texture, probablement un sous-produit du clignotement, pas un défaut en soi. Critère d'arrêt proposé pour la série après retrait : N1 au plus 2,12 (niveau d'avant le `L113` + 5 %) ; après contrôle des fausses découvertes, aucun indicateur significatif autre que ballons libres disputés et désignations de chasseur ; porte A dans sa bande. Niveau 3 (retrait d'une rustine, ticket ouvert dans une autre phase, réglage accepté au `L113`). Confiance élevée sur le retrait, moyenne sur la cause et le rangement.

### Retrait (14/12/2026, décision du propriétaire : « GO, retire R9 et crée le diagnostic »)

**Correctif** (`v2engine/defense.py`, 25 lignes retirées, aucune ajoutée) : champs `pass_anchor` et `following` retirés ; l'ancrage, les suiveurs du tick précédent (`kept`) et l'ensemble `beyond` retirés de `DefensiveRoles.update` ; un receveur n'est suivi qu'à `FOLLOW_M` du centre courant (porteur, ou point de réception de la passe), pendant la passe comme ballon contrôlé. Tests (`tests/test_v2engine_defense.py`) : `test_the_follower_keeps_his_receiver_while_the_reception_point_glides` devient `test_the_follower_reads_the_current_reception_point_during_a_pass` (le suiveur lâche le receveur que le glissement met au-delà de `FOLLOW_M`) ; les deux autres tests du `L113` gardent leurs assertions (docstrings relues). Diagnostic `L149` créé (phase 2, avant le `L54`) ; `L136`, `docs/PLAN_V2.md`, `docs/REGISTRE_COUCHES_V2.md` (ligne « Marquer ») et `docs/DECISION_LOG.md` (DEC-041) à jour.

**Équivalence et déterminisme** (PC) : banc après le retrait (`mesures/L140b-apres-100.json`, 100 matchs, graines 0 à 99) et banc de la sonde sans R9 (`L140b-sans-r9-100.json`) : **4 021 indicateurs sur 4 021 identiques match par match**. Le retrait est donc exactement la neutralisation mesurée au diagnostic, et deux exécutions donnent les mêmes résultats ; la trace sans R9 (`L140b-sans-r9-trace-100.json`) vaut trace après.

**Porte A** (`mesures/L140b-porte-a.log` ; références `L133-apres-100`, `L130-main-trace-100`, `L133-apres-suivi-100`, `L133-apres-bloc-100`, info `L117-apres-100` ; candidats `L140b-apres-100`, `L140b-sans-r9-trace-100`, `L140b-apres-suivi-100`, `L140b-apres-bloc-100`) : **24 vertes, 1 rouge, 0 alerte**, 2 lignes info.
- **Ligne 13, ballons libres disputés par match : 465,8 → 499,6 (+ 7,2 %, p = 1,7e-24), ROUGE** (bande de 5 %, deux sens). C'est l'effet de texture du défaut d'origine, l'inverse de celui accepté au `L113` (− 6 %), seul indicateur avec les désignations de chasseur à bouger après contrôle des fausses découvertes. Le critère d'arrêt (« porte A dans sa bande ») n'est pas tenu à la lettre : **arrêt et retour au propriétaire**.
- Ligne 1, changements de rôle par match : + 2,1 % (significatif, dans la bande) ; ligne 2, allers-retours en défense replacement : + 4,5 % (significatif, dans la bande).
- Ligne 11, buts en transition : + 11,8 % (p = 0,24, non significatif ; déjà + 7,7 % au `L140a`), à relire à la porte 0.
- Critère N1 de Fred : changements de rôle dus au suivi 2,00 (≤ 2,12) : tenu.

**Décision du propriétaire sur la ligne rouge** (14/12/2026) : « oui, j'accepte la ligne rouge, passe à la clôture ». La ligne 13 de la porte A (ballons libres disputés + 7,2 %) est acceptée comme effet du défaut d'origine, jusqu'à la correction propre (`L149`) ; le ticket reprend.

**Tests** : suite complète (PC, en parallèle, 5 min 47) : **4 469 passés, 5 ignorés** (tests NLG), `mesures/L140b-suite.txt`. Premier passage : 1 échec, `test_every_attribute_announced_with_effect_changes_a_scene[Stamina]` (aucune divergence entre Stamina 11 et 99 sur 10 graines de mini-match de 120 s : l'effet de Stamina, rare, passe par l'énergie et le retrait déplace la trajectoire chaotique des graines). Première divergence relevée : graine 11, pas 646 (en 180 s : graine 5). Scène portée à 20 graines (`tests/test_v2engine_garde_attributs.py`, même précédent que `v2-realisme/11b` et `09j` dans le commentaire du plan) ; Stamina agit toujours, rien d'autre n'est changé.

**Témoins de la règle 4** : buts par match − 0,05 ± 0,71 ; tirs par équipe + 0,03 ± 0,63 ; tirs en face-à-face + 0,37 ± 0,91 : dans le bruit.

**Durée** : environ 2 h 50 de travail effectif pour 3 h estimées (− 6 %) : diagnostic 45 min, retrait, tests et diagnostic `L149` 50 min, rapport et décisions 25 min, clôture estimée 50 min. Temps machine à part : diagnostic (trace 29 min, banc 20 min), après (banc 20, suivi 32, bloc 20 min), suite complète deux fois 6 min, recherche de la divergence de Stamina 4 min.

### Clôture (14/12/2026, `/valider-ticket-simulafoot`)

- Expert : APPROVED (empreinte `17050d52…`), aucune action obligatoire. A1 facultatif : docstring du troisième test du `L113` (`test_a_receiver_beyond_the_radius_does_not_stop_the_others_being_followed`), à simplifier au `L149`. Points à surveiller : buts en transition (+ 7,7 % au `L140a`, + 11,8 % ici, non significatifs) à relire à la porte 0 sur la base cumulée des deux tickets ; le `L149` corrige l'engagement à la cause (mémoire ou temps de réaction appuyé sur un attribut, pas une marge de distance).
- QC : VALIDÉ (réserve non bloquante : buts en transition à relire à la porte 0), journalisé.
- Décision de clôture journalisée : VALIDÉ (expert APPROVED ; QC VALIDÉ ; base `9353cc5`, empreinte `17050d52…`). Classification systémique : fusion dans `main` après la porte 0 (`L141`), sur GO du propriétaire.
