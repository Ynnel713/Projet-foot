# L72: Surcharges et profils individuels

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** surcharges et espaces libres ; profils et tendances.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L72` ») :

- **`v2-collectif/17`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Surcharges, espaces libres et déséquilibres. Fichier : `.scratch/v2-collectif/issues/17-surcharges.md`.
  - What to build : Détecter les zones où l'équipe a un avantage numérique ou qualitatif, puis chercher à attirer l'adversaire pour exploiter l'espace libéré ailleurs : créer un deux-contre-un, isoler un dribbleur, libérer un partenaire.
- **`v2-collectif/19`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Profils et tendances individuelles. Fichier : `.scratch/v2-collectif/issues/19-profils-et-tendances.md`.
  - What to build : Deux joueurs au même poste avec le même rôle ne jouent pas de la même manière : les attributs modifient aussi les actions envisagées, les espaces repérés et les solutions préférées. Un joueur à grande Vision reconnaît plus d'occasions. Intègre les tendances de la base (Preferred Moves) comme des penchants, jamais comme des ordres : ce ticket porte les lignes « porteur » du catalogue `.scratch/v2-attributs-restants/issues/05-catalogue-gestes-preferes.md` (58 valeurs), une seule implémentation par ligne. Reprend le ticket cerveau 05 (Flair : options risquées) et la partie « avec ballon » du ticket cerveau 06 (Teamwork : donner au partenaire mieux placé).

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L46`, `L47` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L73`, `L75`, `L80`, `L83`, `L84` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire ; **reporté après la calibration** — décision du propriétaire du 17/12/2026 (DEC-082) ; **remis en phase 4** (propriétaire, 28/12/2026, DEC-321)

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-collectif/17` | non estimé (compté 2 h) |
| `v2-collectif/19` | non estimé (compté 2 h) |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 40** |

Confiance : faible. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments
- 28/12/2026 (DEC-321, demande du propriétaire : « Bref le coeur du football, le jeu, les combinaisons, les passes, le chantier le plus important ») : circuits de passe : une seule passe d'avance aujourd'hui, troisième homme seulement en construction sous pressing ; créatif reconnaissable : même place, même rôle, Vision et Passing 85 contre 60, écart d'au moins 15 % à établir sur les passes dangereuses vues et réussies (seuil à valider au lancement).
