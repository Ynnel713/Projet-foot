# L19: Crochet et tacle glissé

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** crochet ; tacle glissé en dernier recours.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L19` ») :

- **`v2-realisme/04h`** (P1, 2 h ; change le jeu, série avant/après à part) : Duel un contre un : le crochet. Fichier : `.scratch/v2-realisme/issues/04h-duel-crochet.md`.
  - What to build : Changement de direction brusque face à un défenseur proche : réussite par Dribbling contre le temps de rotation du défenseur (orientation 07a, Agility 07f) ; un crochet réussi crée un écart temporaire.
- **`v2-realisme/04j`** (P1, 2 h ; change le jeu, série avant/après à part) : Le tacle glissé. Fichier : `.scratch/v2-realisme/issues/04j-tacle-glisse.md`.
  - What to build : Le défenseur peut tenter un tacle glissé quand le porteur s'échappe (au-delà de la portée du tacle debout, dans une portée allongée) : chance de gagner le ballon plus faible à distance, risque de faute plus élevé, défenseur au sol plus longtemps s'il rate. Tackling règle la réussite ; la fréquence relève d'Aggression et, plus tard, de « Dives Into Tackles » (09a).

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L18` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L22`, `L25`, `L65`, `L76`, `L80`, `E06` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** livré (07/12/2026), validé expert + QC ; statut précédent : à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/04h` | 2 h |
| `v2-realisme/04j` | 2 h |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 40** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

**Estimation reprise au lancement (07/12/2026) :** analyse 30 min, développement du crochet 1 h, développement du glissé 1 h, tests 45 min, intégration et documentation 40 min : **3 h 55**, confiance moyenne ; code moteur prévu environ 250 lignes. Temps machine, hors total : trois séries de 100 matchs (environ 10 min chacune), deux suites complètes.

## Constantes (proposées et validées par le propriétaire le 07/12/2026)

Crochet (`04h`, `duel.HOOK_*`) : mêmes défenseurs que le contournement (moins de 2 m, devant, 60°, jamais le gardien, pas un battu) ; changement de direction de 90° de chaque côté de l'axe porteur -> défenseur ; point visé à 3 m, dans le terrain et libre des autres adversaires ; chance Dribbling contre Tackling, 0,50 à notes égales ; élan du défenseur vers le porteur + 8 % par m/s au-dessus de 2 m/s (0,8 à 1,3) ; temps de rotation du défenseur vers la nouvelle course (cap, vitesse angulaire d'Agility, 07f), neutre à 0,25 s, + 8 % par 0,1 s (0,85 à 1,2) ; vulnérabilité du 04r ; réussi : même état du battu que le contournement (0,5 s, puis jusqu'au passage) ; raté : perte selon le 04b. Facteur de rotation confirmé par le propriétaire : « ce n'est pas un double comptage, c'est la même qualité physique (Agilité) qui s'exprime d'abord en réaction, puis en récupération ».

Tacle glissé (`04j`, `duel.SLIDE_*`) : entre 1,5 m (tacle debout) et 2,5 m, porteur qui s'échappe (distance qui augmente) ; taux du tacle debout (Aggression, angle, urgence, prudence de surface, plongé) x 0,5 ; réussite du tacle debout x distance (1,0 à 1,5 m, 0,6 à 2,5 m) ; faute du tacle debout x 1,5 (plafond 0,9), gravité aux parts communes ; raté (faute comprise) : au sol 2 s (freine sur sa lancée, ni tacle ni contact du ballon) ; gagné : il prend le ballon comme au tacle debout.

Chiffres réels : environ 18 dribbles tentés par équipe et par match (Opta, The Analyst) ; environ 33 tacles par match (Premier League) ; crochets et part des glissés : non trouvés.

## Critères chiffrés (posés avant le code, 07/12/2026)

- Crochet (100 matchs) : 2 à 6 par équipe et par match, réussite 40 à 65 % ; buts, tirs, passes dans le bruit ; scène : crochet plus fréquent face à un défenseur proche et lent que loin.
- Glissé (100 matchs) : 10 à 25 % des tacles tentés ; faute plus fréquente qu'au tacle debout ; tacles tentés 30 à 40 par match ; fautes au plus + 2 par match ; buts et tirs dans le bruit.

## Mesures (PC, 07/12/2026)

100 matchs appariés (graines 0 à 99, `bench_series --processus 19`). Avant = `L18b-apres-100.json` (essai retenu du `L18b`, `cc6ec3c` ; même code moteur que `main`, `db2fee5`), copié en `L19-avant-100.json`. Fichiers : `.scratch/v2-realisme/mesures/L19-04h-apres-100.{json,log}`, `L19-04h-comparaison.log` (crochet contre avant), `L19-04j-apres-100.{json,log}`, `L19-04j-comparaison.log` (glissé contre crochet).

**Crochet (`04h`)** : 10,3 crochets par équipe et par match (critère 2 à 6 : non tenu), 68,7 % réussis (40 à 65 % : non tenu), 0,09 par match dans sa surface ; réussis : 91,7 % gardés à 1,5 s, 3,7 % repris par le même défenseur. Contournements 8,27 -> 7,79 par équipe et par match (- 0,49 ± 0,55, bruit), réussite 73,3 -> 73,9 % (bruit). Écarts appariés : buts + 0,11 ± 0,65, passes + 3,4 ± 12, tacles - 0,4 ± 1,1, fautes - 0,5 ± 0,9 (bruit) ; **tirs par équipe - 0,90 ± 0,78 (significatif de justesse)** ; pertes de balle + 6,3 ± 4,2 (significatif : crochets ratés).
Lecture : dribbles au total (contournements + crochets) 18,1 par équipe et par match, au niveau du repère réel (environ 18) : le critère de volume du crochet seul était mal posé. La réussite haute est le biais de sélection de la réserve A1 du `L18b` (gain du geste sous-évalué : seul le point visé compte, le porteur ne tente que les cas presque sûrs) ; baisser la chance de base ne corrige pas la cause (essai 3 du `L18b`). Le léger recul des tirs vient vraisemblablement de possessions qui partent de côté au lieu d'avancer.

**Glissé (`04j`)** : 3,63 glissés par match, 7,9 % des tacles tentés (10 à 25 % : non tenu) ; 66,9 % en faute contre 46,0 % au tacle debout (tenu) ; 8,0 % gagnés sans faute. Tacles 42,6 -> 46,2 par match (+ 3,6 ± 1,3 : les glissés ; critère 30 à 40 : non tenu, mais déjà dépassé avant le lot) ; fautes + 2,36 ± 0,96 (24,8 par match, repère réel 21 à 26 ; critère au plus + 2 : non tenu de justesse) ; buts + 0,25 ± 0,70, tirs + 0,26 ± 0,80 (bruit) ; passes - 13,7 ± 12,8 et pertes - 6,4 ± 3,8 (significatifs : arrêts de jeu des fautes en plus). Crochets 9,8 par équipe, 69,5 % réussis ; contournements 7,5, 72,2 % (bruit).
Lecture : part des glissés et fautes vont en sens contraire (plus de tentatives, plus de fautes) : les deux critères ne peuvent pas être tenus ensemble. 67 % de fautes : la plupart des glissés partent de derrière un porteur qui s'échappe (facteur de faute par derrière x 2 du 11d, cumulé au x 1,5 du glissé).

Décisions du propriétaire (07/12/2026) : crochet gardé tel quel (« 1 ») ; glissé gardé tel quel (« 1 ») ; écarts en réserve, recalage au `L76` (valeur du geste) et au `L80` (calibration).

Déterminisme (PC) : deux séries de 2 matchs, mêmes résultats par match (empreinte `4a876b88b699dc7d`).

## Tests

- `tests/test_v2engine_crochet.py` (9) : Dribbling et Tackling jamais binaires ; défenseur lancé plus vulnérable qu'arrêté, arrêté plus que reculant ; défenseur peu agile plus vulnérable (temps de rotation, 0,25 s à 90° et Agility 55) ; défenseur tourné du mauvais côté ; point visé à 3 m à 90° ; deux côtés offerts, côté hors du terrain refusé ; scène du ticket (crochet plus utile face à un défenseur proche, lent et lancé que loin, agile et reculant ; aucun au-delà de 2 m) ; contournement et crochet offerts sur le même défenseur ; résolution tracée (`CROCHET`) et défenseur battu dans sa course.
- `tests/test_v2engine_tacle_glisse.py` (5) : glissé seulement entre 1,5 et 2,5 m sur un porteur qui s'échappe (ni coéquipier, ni défenseur qui revient) ; réussite plus faible à distance (x 1,0 à 1,5 m, interpolée), faute x 1,5 ; Tackling jamais binaire ; tentative tracée (`TACLE_GLISSE`), raté : au sol, sans tacle ni contact du ballon ; défenseur au sol qui freine sur sa lancée (plus de 1 m, vitesse finale sous 0,5 m/s) au lieu de poursuivre.
- Adapté : `scripts/mesure_defense_surface.py` (enveloppe du tacle : paramètre `sliding` transmis).

Suite complète (PC, 07/12/2026, en parallèle, 3 min 08) : 4 234 passés, 1 échoué (`test_mesure_defense_surface.py`, enveloppe du tacle sans le paramètre `sliding` : corrigé, le fichier repasse, 5 passés), 5 ignorés (NLG, venv absent).

## Points à vérifier à l'écran

Pas d'étiquette des gestes à l'écran (tracés au journal et au banc seulement) ; le défenseur au sol après un glissé raté glisse puis reste sur place 2 s, sans animation de chute.

## Acceptance criteria

- [x] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [x] Une série avant/après par changement de comportement du moteur, sur la même machine
- [x] Diff de code moteur du lot : 400 lignes au plus (+ 187 / - 31)
- [x] Suite complète passée, compte comparé à l'attendu
- [x] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)
- [ ] Critères chiffrés du crochet (volume, réussite) et du glissé (part, tacles, fautes) : non tenus, gardés tels quels par décision du propriétaire (07/12/2026), en réserve
- [x] Geste tracé ; fautes et défenseur au sol tracés (`TACLE_GLISSE`, `BallState.down_until_s`)
- [x] Rayon des attributs conforme à `docs/CARTE_ATTRIBUTS_V2.md`, sans double comptage
- [x] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions

## Comments

- **07/12/2026, implémentation.** Réserve A1 du `L18b` (« pas de nouveau geste du duel (04k, 04h, 04m) sans cette mesure ») : le crochet est ajouté avant le recalage de la valeur du geste (`L76`), sur demande du propriétaire (« Lance le l19 ») ; la réussite des contournements est mesurée à chaque série (73,3 -> 73,9 -> 72,2 %), inchangée. Limite connue : un glissé gagné donne le ballon au tacleur (un glissé réel l'écarte souvent) ; à reprendre avec la mise en scène (`E06`) ou un ticket dédié.
- **07/12/2026, passage 1.** Expert : `APPROVED_WITH_RESERVATIONS`. QC : `VALIDÉ`. Clôture : VALIDÉ (réserves acceptées).
  - A1 (réserve) : critères chiffrés non tenus (crochet 10,3 par équipe et par match, 68,7 % réussis, tirs - 0,9 ± 0,78 ; glissé 7,9 % des tacles, fautes + 2,36 par match, tacles 46,2 par match) ; recalage au `L76` puis au `L80` ; suivre la réussite de tous les dribbles, la part des glissés en faute, les fautes et les tirs.
  - A2 (réserve) : glissé gagné, le ballon passe au tacleur encore à 2,5 m (saut d'un pas, environ 0,3 par match) ; correctif : ballon libre écarté doucement, tacleur au sol ; à reprendre au `E06` ou dans un ticket dédié.
  - A3, A4, A5 (facultatif) : glissé décidé sans sa valeur (67 % de fautes) ; orientation du défenseur dans la vulnérabilité et dans le temps de rotation (recouvrement géométrique) ; défenseur au sol compté dans les interceptions.
  - QC : réserve non bloquante, volume du diff moteur non recompté ; séries non revérifiées.
  - Réserves A1 et A2 acceptées par le propriétaire le 07/12/2026 : « 1 » (réponse à « J'accepte A1 et A2 »).
- Durée réelle : environ 2 h 15 (estimation 3 h 55, - 43 %) : structure du duel (`take_on_*`, état du battu, traçage, banc) réutilisée telle quelle ; pas d'essai de réglage (critères manqués tranchés par le propriétaire). Durée non chronométrée, estimée d'après l'horodatage de la session.

