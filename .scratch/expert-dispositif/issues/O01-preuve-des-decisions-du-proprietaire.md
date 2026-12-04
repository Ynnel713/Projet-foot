# O01: Preuve des décisions du propriétaire

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** outillage du contrôle qualité.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `O01` ») :

- **`expert-dispositif/08`** (priorité non renseignée, non estimé ; sans effet sur le jeu (mesure, outil ou structure)) : Preuve des décisions du propriétaire pour le contrôle qualité. Fichier : `.scratch/expert-dispositif/issues/08-preuve-des-decisions-du-proprietaire.md`.
  - What to build : 1. Écrire la règle dans `docs/agents/validation-tickets.md` et dans la consigne du sous-agent `controle-qualite` : une décision ou une acceptation du propriétaire est recevable si le ticket cite la question posée et ses mots exacts, avec la date ; le QC n'a pas à en exiger d'autre preuve, il vérifie la forme (question, mots, date, objet précis). 2. Examiner (proposition au propriétaire, sans coder sans son accord) un support plus robuste : par exemple, un fichier de décisions append-only alimenté par un mécanisme que la session ne peut pas forger. Préciser ce qui est possible dans une session cloud, et ce qui ne l'est pas. 3. Banc : un cas de test du QC (contenu fourni) avec une acceptation citée dans la bonne forme, et un cas sans les mots du propriétaire.

**Changements de comportement du moteur :** 0. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** aucun lot ouvert (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** aucun lot.

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `expert-dispositif/08` | non estimé (compté 2 h) |
| **Lot** (somme, moins 20 min par ticket fusionné) | **2 h** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

