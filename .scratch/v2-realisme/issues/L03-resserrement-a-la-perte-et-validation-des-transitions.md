# L03: Resserrement à la perte et validation des transitions

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** resserrement en largeur à la perte ; validation des transitions (mesure).

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L03` ») :

- **`v2-realisme/10m2`** (P1, 1 h 05 ; change le jeu, série avant/après à part) : Resserrement du bloc en largeur à la perte. Fichier : `.scratch/v2-realisme/issues/10m2-resserrement-en-largeur-a-la-perte.md`.
  - What to build : À la perte, la place de référence du bloc se resserre vers l'axe, avec la même part que le coulissement de 10e, jusqu'à la défense placée où 10e prend le relais sans saut de cible. La part de resserrement est un paramètre d'équipe, lisible plus tard par le style (13c, 13j).
- **`v2-realisme/10n`** (P1, 1 h 40 ; sans effet sur le jeu (mesure, outil ou structure)) : Validation des transitions offensives et défensives. Fichier : `.scratch/v2-realisme/issues/10n-validation-des-transitions.md`.
  - What to build : Banc seulement, moteur inchangé. Les nouvelles mesures sont définies dans `docs/INDICATEURS_V2.md` et ajoutées à `scripts/v2_indicators.py` : 1. durée réelle du contre-pressing, du moment de la perte à la récupération, à l'abandon ou au repli, et part des contre-pressings qui récupèrent en moins de 5 s ; 2. joueurs projetés au-delà du ballon 3 s et 6 s après une récupération ; 3. buts, tirs et grosses occasions concédés dans les 15 s d'une perte, par zone de perte.

**Changements de comportement du moteur :** 1. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L02` (dépendances des tickets fusionnés, ramenées aux lots) ; `v2-realisme/10m3` (retour derrière le ballon après une perte dans son camp), pour le `10n` seulement : la validation des transitions vient après lui. Le `10m1` est abandonné (04/12/2026, décision du propriétaire) : le `10m2` ne l'attend plus.

**Bloque :** `L80`, `L81`, `E01` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/10m2` | 1 h 05 |
| `v2-realisme/10n` | 1 h 40 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **2 h 25** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

