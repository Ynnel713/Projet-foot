# L29: Physique du ballon : effet, rotation, validation

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** enroulé ; rotation et rebond ; validation (mesure).

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L29` ») :

- **`v2-realisme/14b`** (P2, 2 h ; change le jeu, série avant/après à part) : Effet latéral du ballon (enroulé). Fichier : `.scratch/v2-realisme/issues/14b-effet-lateral.md`.
  - What to build : Un ballon frappé avec effet garde une accélération latérale proportionnelle à sa vitesse, décroissante dans le temps ; la frappe choisit l'effet (tickets de geste : `v2-attributs-restants/10a`, `11`).
- **`v2-realisme/14c`** (P2, 1 h 45 ; change le jeu, série avant/après à part) : Rotation et rebond. Fichier : `.scratch/v2-realisme/issues/14c-rotation-et-rebond.md`.
  - What to build : La rotation (avant ou arrière) modifie la vitesse horizontale au rebond (gain ou perte bornés).
- **`v2-realisme/14d`** (P2, 1 h 15 ; sans effet sur le jeu (mesure, outil ou structure)) : Validation de la physique du ballon. Fichier : `.scratch/v2-realisme/issues/14d-validation-du-ballon.md`.
  - What to build : Indicateurs : distance et durée des passes par type, vitesse d'arrivée, écarts latéraux des ballons enroulés. Rapport sur 50 matchs.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** aucun lot ouvert (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L36`, `L61`, `L62`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** livré (07/12/2026), validé expert + QC ; statut précédent : à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/14b` | 2 h |
| `v2-realisme/14c` | 1 h 45 |
| `v2-realisme/14d` | 1 h 15 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **4 h 20** |

Confiance : moyenne. Lot au-delà de 4 h (seuil de `CLAUDE.md`) : découpage à examiner au lancement, et obligatoire si le diff de code moteur dépasse 400 lignes. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Lancement (07/12/2026)

**Estimation reprise :** analyse 30 min, développement 1 h 30, tests 1 h, intégration et vérifications 45 min, soit **3 h 45** (confiance moyenne), sous le seuil de 4 h : pas de découpage. Temps machine à part : deux séries de 100 matchs, un relevé de 50 matchs, la suite complète.

**Constat au lancement :** aucun geste ne choisit encore d'effet (centres variés : `L39` ; finitions : `L84` ; coups de pied arrêtés : `L61`, `L62`). Le lot livre la physique et ne la branche que sur un geste : les frappes aériennes du pied, avec du rétro.

**Constantes** (proposées au lancement, acceptées par la consigne d'enchaînement autonome du propriétaire du 03/12/2026 : « Considéré que je valide toujours tes recommandations ») :
- portance de Magnus `C_L = min(0,30 ; S)`, `S = r·ω / v` (Asai et al. 2007 ; Goff & Carré 2009), en vol seulement ;
- usure de la rotation : constante de temps de 5 s (valeur mesurée non trouvée, constante produit) ;
- vitesse horizontale gardée au premier rebond `0,85 + 0,25 × r·ω / vh`, bornée à [0,70 ; 0,95] (sens d'après Cross 2002 ; valeurs non trouvées, constantes produit) ;
- rétro des frappes aériennes du pied (passes, relances longues, centres, remises en l'air ; pas la tête) : 6 tr/s ;
- portance verticale du rétro non modélisée : la frappe aérienne est réglée pour retomber sur le point tiré (`L38a`).

**Critères chiffrés posés avant le code :** scène 14b, coup franc à 25 m/s et 9 tr/s : écart latéral de 2 à 4 m sur 20 m ; scène 14c : distance après le rebond rétro < à plat < lift ; série de 100 matchs : passes réussies à ± 1 point, buts dans le bruit ; relevé de 50 matchs publié.

## Réalisé

- `v2engine/effet.py` (nouveau) : enroulé (vitesse tournée sans perte de norme), usure de la rotation, vitesse gardée au rebond.
- `BallState.side_spin`, `top_spin`, `spin_by` ; `match._step_free` : enroulé en vol, rebond selon la rotation. L'effet ne vit que pendant le premier vol et tant que le joueur qui l'a donné est le dernier à avoir touché le ballon (`_spin_live`) ; effacé au ballon posé (`_ground`).
- `hauteur.step_height(..., first_keep)` : vitesse gardée au premier rebond du pas (0,85 par défaut, inchangé).
- Lecture des joueurs (ajout du 24/11/2026 au `14b`) : ils prévoient depuis la vitesse qu'ils voient ; une courbe qui tourne tard se rattrape avec le temps de réaction restant, sans constante de « surprise ». Sans effet aujourd'hui (aucune frappe enroulée).
- `scripts/mesure_ballon.py` (14d) : trajets du ballon libre par type (distance, durée, vitesses, écart latéral, premier rebond).
- Tests : `tests/test_v2engine_effet.py` (11), `tests/test_mesure_ballon.py` (1) ; espion de `step_height` de `tests/test_v2_hauteur_tirs.py` adapté à la nouvelle signature.

## Mesures (PC)

**Scènes :** coup franc à 25 m/s et 9 tr/s : 2,96 m d'écart sur 20 m ; dans le moteur, distance après rebond rétro < à plat < lift.

**Série appariée de 100 matchs** (avant : `main` 7730907, copie `C:\simulafoot-series\L29-avant` ; après : le lot) — `mesures/L29-avant-100.json`, `L29-apres-100.json`, `L29-comparaison.txt` :

| Indicateur | Avant | Après |
|---|---|---|
| Buts par match | 5,41 | 5,17 (écart − 0,24 ± 0,39, non significatif) |
| Passes réussies | 84,87 % | 84,88 % |
| Passes par match | 1 346 | 1 338 |
| Longs ballons du gardien gardés, en jeu | 36,4 % | 39,0 % (bruit) |

137 écarts « significatifs » sur environ 3 300 lignes (4 %) : le niveau attendu du hasard à 95 %. Effet faible attendu : sonde de 20 min, 68 ballons aériens avec rétro, aucun n'a rebondi avant d'être repris (le receveur attend le ballon au point de chute depuis le `L38a`) ; le rétro ne joue que sur les ballons aériens que personne n'atteint.

**Relevé de 50 matchs (14d)** — `mesures/L29-ballon-50.json` et `.log` :

| Type | Par match | Distance moy. / p90 (m) | Durée moy. (s) | Vitesse départ / arrivée (m/s) | Écart latéral max |
|---|---|---|---|---|---|
| Passe au sol | 1 251 | 11,5 / 19,5 | 1,15 | 11,9 / 7,8 | 0 |
| Passe aérienne | 28,7 | 33,4 / 49,2 | 2,67 | 18,0 / 9,0 | 0 |
| Tir | 28,5 | 12,6 / 21,2 | 0,47 | 30,0 / 25,4 | 0 |
| Autre (dévié, raté, renvoi) | 67,9 | 7,2 / 17,9 | 1,76 | 5,9 / 2,8 | 2,45 m |

Premier rebond des passes aériennes : 165 sur 50 matchs, vitesse gardée 0,807 en moyenne (0,725 à 0,832, un pas de freinage compris), contre 0,85 avant le lot. Écart latéral nul hors déviations : aucun ballon enroulé en jeu, comme prévu. Constat hors périmètre : environ 1 250 passes au sol par match (réel : environ 900 pour les deux équipes), au niveau de l'avant (1 346 passes au `L38a`) ; à suivre au `L38b` (calibration de la passe).

**Déterminisme :** empreinte de 2 × 20 min `a4c5d4df321352fb`, identique sur deux exécutions (PC) ; identique aussi à `main` sur ces 40 minutes (aucun rebond de ballon avec rétro).

**Suite complète (PC, en parallèle) :** 4 177 passés, 5 ignorés (tests NLG), 3 min 34 ; + 12 tests.

**Diff du code moteur :** environ 110 lignes (nouveau module compris), sous 400.

**Durée :** estimée 3 h 45 (225 min), réelle environ 2 h 30 (150 min, non chronométrée, estimée après coup) : − 33 %. Cause : aucun geste ne choisit encore l'enroulé, donc ni visée corrigée de la courbe ni lecture du gardien à écrire ; outils de série et de mesure réutilisés.

**Suite logique :** `L38b` (remesure des tables de la passe), puis `L39` (centres variés : premier geste qui choisira l'enroulé, avec la visée corrigée de la courbe).

## Acceptance criteria

- [x] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [x] Une série avant/après par changement de comportement du moteur, sur la même machine (enroulé : sans effet sur le jeu, aucun geste ne le choisit ; rétro : série ci-dessus)
- [x] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [x] Suite complète passée, compte comparé à l'attendu
- [x] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments


- **07/12/2026, passage 1** : expert APPROVED (sans réserve) ; QC VALIDÉ ; clôture VALIDÉ (empreinte 6f5260ba…). Améliorations facultatives de l'expert, non traitées : A1 docstrings de `effet.py` qui renvoient à `match._step_free` au lieu de `_step_loose_ball` ; A2 rétro « du pied » aussi donné aux remises longues et relances lancées à la main (rebond seulement, négligeable) ; A3 écart latéral de 2,45 m de la catégorie « autre » dû à un changement de direction non coupé par `mesure_ballon`. Points à surveiller au `L39` : lecture d'une trajectoire courbe par les joueurs et le gardien (annoncée, non testée), visée corrigée de la courbe, portance verticale du rétro. Réserves non bloquantes du QC : rétro quasi neutre en match ; test de `mesure_ballon` de fumée.
