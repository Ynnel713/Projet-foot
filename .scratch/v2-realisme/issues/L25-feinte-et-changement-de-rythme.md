# L25: Feinte et changement de rythme

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** feinte de frappe ou de passe ; démarrage-arrêt.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L25` ») :

- **`v2-realisme/04k`** (P2, 2 h 20 ; change le jeu, série avant/après à part) : Duel un contre un : la feinte de frappe ou de passe. Fichier : `.scratch/v2-realisme/issues/04k-feinte-de-frappe-ou-de-passe.md`.
  - What to build : face à un défenseur proche qui couvre l'axe de tir ou une ligne de passe, le porteur peut esquisser une frappe ou une passe. Le défenseur y croit ou non : s'il mord, il se fige ou se décale (contre, jambe tendue) pendant un court instant, que le porteur exploite en conduite (04g, 04h) ; s'il n'y croit pas, le porteur a perdu un temps et le défenseur se rapproche. Le défenseur juge la feinte sur ce qu'il perçoit (mémoire de perception, `08b`). Geste tracé et affiché.
- **`v2-realisme/04l`** (P2, 2 h ; change le jeu, série avant/après à part) : Duel un contre un : le changement de rythme (démarrage-arrêt). Fichier : `.scratch/v2-realisme/issues/04l-changement-de-rythme.md`.
  - What to build : face à un défenseur qui l'accompagne de côté ou de face, le porteur peut freiner presque à l'arrêt puis repartir aussitôt. Le défenseur, lancé, freine plus tard ou repart moins vite : l'écart obtenu dépend du freinage et de la relance des deux joueurs (capacités physiques réelles, R5) et de la lecture du défenseur. Variante : le porteur s'arrête et repart dans une autre direction (lien avec 04h, sans recompter le crochet). Geste tracé et affiché.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L18`, `L19` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L36`, `L76`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/04k` | 2 h 20 |
| `v2-realisme/04l` | 2 h |
| **Lot** (somme, moins 20 min par ticket fusionné) | **4 h** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

- 28/12/2026, DEC-316 : porteur de **D-110** (l'attaquant ne prévoit pas le plongeon du gardien et ne peut pas choisir de le dribbler), reçue du `L100e` (loi codée puis retirée) ; périmètre élargi au gardien. À faire après le `L27` et le `L21`, qui changent la base. Ordre : base remesurée ; prévision jugée par un **taux**, la part des conduites jouées jugées sans contact qui sont suivies d'un plongeon (dénominateur déclaré avant la série ; `L100e` : 21 sur 537, 3,9 %, puis 43 sur 890, 4,8 %, dégradation non établie), hausse établie : manqué ; les mêmes cas par match sont rapportés sans verdict, car ils montent dès que la loi fait choisir plus de conduites jugées sûres ; valeur attendue de chaque critère calculée avant la série ; écarts de la sonde du `L100e` à examiner (262 valeurs sur 28 830). `L100e-loi2-retiree.patch` est un document, pas un point de départ. Rendez-vous : porte 4 (`L144`).
