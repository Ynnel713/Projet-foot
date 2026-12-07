# L66: Fautes de contact au duel

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** charge dans le dos ; tenir ; contact irrégulier à la protection.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L66` ») :

- **`v2-realisme/21c3`** (P1, 1 h 25 ; change le jeu, série avant/après à part) : Charge dans le dos du porteur. Fichier : `.scratch/v2-realisme/issues/21c3-charge-dans-le-dos.md`.
  - What to build : Défenseur au contact derrière le porteur (angle d'approche du 11d) : charge dans le dos possible, fréquence par Aggression (inchangée), discernement par Decisions (même logique que le 11h, pas de nouvelle courbe), prudence de surface du 21c1. Avantage et coup de sifflet comme `match._foul`. Le volet aérien (sauter dans le dos) va au 21c7.
- **`v2-realisme/21c4`** (P1, 1 h 35 ; change le jeu, série avant/après à part) : Tenir un adversaire (maillot, bras). Fichier : `.scratch/v2-realisme/issues/21c4-tenir-un-adversaire.md`.
  - What to build : Tirage de maillot ou bras retenu : (a) au marquage, quand l'attaquant marqué démarre ou fait un appel dans le dos de son défenseur (y compris dans la surface sur coup de pied arrêté) ; (b) par le défenseur battu sur un contournement. Prudence de surface du 21c1. Volet (a) faisable dès le 21c1 ; volet (b) attend le 04g.
- **`v2-realisme/21c5`** (P1, 1 h ; change le jeu, série avant/après à part) : Contact irrégulier à la protection du ballon. Fichier : `.scratch/v2-realisme/issues/21c5-contact-irregulier-protection-du-ballon.md`.
  - What to build : Faute du défenseur qui pousse le porteur qui protège son ballon (04i), sur le modèle de la charge du 11c ; prudence de surface du 21c1.

**Changements de comportement du moteur :** 3. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L18`, `L21` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L68`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/21c3` | 1 h 25 |
| `v2-realisme/21c4` | 1 h 35 |
| `v2-realisme/21c5` | 1 h |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 20** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments


**Note du 07/12/2026 (analyse du L18, suggestion du propriétaire) :** faute du défenseur battu après un contournement (volet b) plus probable quand il ne peut plus rattraper le porteur (vitesse) ; à lire sur l état « battu » posé au `L18`.
