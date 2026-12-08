# L42: Joueur libre : diagnostic et correction

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** options évidentes ignorées (diagnostic) ; voir et valoriser le joueur libre.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L42` ») :

- **`v2-realisme/30a`** (P1, 2 h 30 ; sans effet sur le jeu (mesure, outil ou structure)) : Options offensives évidentes ignorées par le porteur : diagnostic. Fichier : `.scratch/v2-realisme/issues/30a-options-offensives-ignorees-diagnostic.md`.
  - What to build : 1. Définition d'une **option offensive évidente**, mesurée sur le monde réel du pas (pas sur la perception) : coéquipier de champ « libre » au sens existant du bloc (`bloc.FREE_M`, 9 m, lu par l'API publique de `bloc` : une seule définition de « libre » dans le moteur), plus près du but adverse que le porteur ou dans un couloir extérieur (`09a`), ligne de passe au sol ouverte (`pass_success_probability` au-dessus du seuil `OPEN_LANE_PROBABILITY` existant), hors-jeu exclu. 2. À chaque décision du porteur où une telle option existe et n'est pas jouée, sa cause : hors portée de Vision ; relance longue en l'air envisagée (zone de construction, 15a) mais moins bien notée ; passe clé non repérée au tirage ; hors du champ de vision ou oubliée (08) ; envisagée mais moins bien notée (écart de valeur rapporté) ; choix perturbé par l'erreur de Decisions. 3. Ce qui est joué à la place : passe en […]
- **`v2-realisme/30b`** (P1, 2 h 15 ; change le jeu, série avant/après à part) : Voir et valoriser le joueur libre. Fichier : `.scratch/v2-realisme/issues/30b-voir-et-valoriser-le-joueur-libre.md`.
  - What to build : 

**Changements de comportement du moteur :** 1. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** aucun lot ouvert (dépendances des tickets fusionnés, ramenées aux lots) ; `30b` est « à coordonner » avec `v2-collectif/22a` (calibration, lot 1) : dépendance souple, non bloquante.

**Bloque :** `L43`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** livré (08/12/2026 : `L42a` et `L42b` livrés, validés expert + QC ; cibles restantes reportées au `L43`) ; découpé (08/12/2026, accord du propriétaire : « Oui, lance L42a ») en `L42a` (diagnostic, `L42a-diagnostic-du-joueur-libre.md`) et `L42b` (correction, `L42b-voir-et-valoriser-le-joueur-libre.md`) ; statut précédent : à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/30a` | 2 h 30 |
| `v2-realisme/30b` | 2 h 15 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **4 h 25** |

Confiance : moyenne. Lot au-delà de 4 h (seuil de `CLAUDE.md`) : découpage à examiner au lancement, et obligatoire si le diff de code moteur dépasse 400 lignes. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Découpage (08/12/2026)

Lot estimé à 4 h 25 (au-delà de 4 h) : découpé au lancement, accord du propriétaire (« Oui, lance L42a », 08/12/2026).
- **`L42a`** : diagnostic (ticket `30a`), sans effet sur le jeu : `L42a-diagnostic-du-joueur-libre.md`.
- **`L42b`** : correction (ticket `30b`, `L42b-voir-et-valoriser-le-joueur-libre.md`), change le jeu, une série avant/après par changement. Ses constantes (portée et repérage, poids de l'espace devant le receveur, saturation) sont chiffrées par le `L42a` et proposées avant le code.

## Comments

Rapport du `L42a` : `L42a-diagnostic-du-joueur-libre.md`.
