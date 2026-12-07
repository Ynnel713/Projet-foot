# L18: Contournement et défenseur face au dribble

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** contournement ; état du défenseur (élan, appuis, distance).

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L18` ») :

- **`v2-realisme/04g`** (P1, 2 h 05 ; change le jeu, série avant/après à part) : Duel un contre un : le contournement. Fichier : `.scratch/v2-realisme/issues/04g-duel-contournement.md`.
  - What to build : Face à un défenseur à portée, le porteur peut tenter de le contourner (passer à côté en accélérant) : réussite par Dribbling contre Tackling du défenseur, avec la vitesse relative et l'espace latéral disponible ; réussi, le défenseur est éliminé pour un temps ; raté, le ballon est perdu selon 04b.
- **`v2-realisme/04r`** (P1, 2 h ; change le jeu, série avant/après à part) : Le défenseur face au dribble : élan, appuis, distance et temps de réajustement. Fichier : `.scratch/v2-realisme/issues/04r-etat-du-defenseur-face-au-dribble.md`.
  - What to build : une seule lecture, et un seul état, partagés par tous les gestes du duel : - **vulnérabilité du défenseur au moment du geste** : distance au porteur (trop près : il se fait passer ; bonne distance : il voit venir), vitesse et direction de son élan par rapport à la direction du geste (lancé à pleine vitesse, ou ses appuis portés du mauvais côté, il est plus exposé au crochet et au changement de rythme ; campé à bonne distance, il l'est moins), orientation du corps (`07a`). Cette vulnérabilité entre dans la chance de réussite de chaque geste (`04g` à `04m`) et dans sa valeur au choix (`04n`), lue sur ce que le porteur perçoit (`08b`) ; - **défenseur battu** : un état unique « déséquilibré » (durée, direction) qui coupe un instant sa capacité de tacler et de repartir ; la suite **vient de la physique existante** (freinage, virage, rotation selon Agility), pas d'un délai fixe : un […]

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** aucun lot ouvert (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L19`, `L20`, `L24`, `L25`, `L66`, `L68`, `L76`, `L77`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** livré (07/12/2026) : `L18a` et `L18b` livrés, validés expert + QC ; découpé en `L18a` (contournement, ticket `04g`) et `L18b` (défenseur face au dribble, ticket `04r`), 07/12/2026 ; statut précédent : à faire

- **[`L18a`](L18a-contournement.md)** (ticket `04g`) : 2 h 05, confiance moyenne.
- **[`L18b`](L18b-defenseur-face-au-dribble.md)** (ticket `04r`) : 2 h, confiance moyenne.

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/04g` | 2 h 05 |
| `v2-realisme/04r` | 2 h |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 45** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments


### 07/12/2026 — analyse de lancement (session interrompue par la limite d'usage, aucun code écrit)

Branche `claude/v2-realisme-L18` créée depuis `origin/main` (73002ff). Pistes retenues à l'analyse, à proposer comme constantes avant le code :
- **04g** : nouvelle option du porteur `take_on` (hors de `dribble_options`, dont `choose_action` apparie les listes réelle et perçue par index), offerte face au plus proche adversaire à moins de 2 m, devant lui (≤ 60° de l'avant) ; deux côtés ; point visé = défenseur + 2 m dans l'axe + 1,5 m de côté, libre des autres adversaires (même règle que `free_point`). Chance = `duel_probability(Dribbling, Tackling)` × vitesse relative dans l'axe (porteur lancé, défenseur qui vient vers lui : plus ; défenseur qui recule à sa vitesse : moins). Résolue à la décision (flux DUEL) : réussi, touche poussée au point visé et défenseur déséquilibré (`unsettled_until_s`, déjà exclu du tacle et de `_touch_intercepted`) ; raté, `lost_carry_outcome` (04b). Valeur perçue sur `seen_opponents` (08d).
- **04r** : vulnérabilité = produit distance (trop près exposé), élan latéral (appuis du mauvais côté), orientation (`facing`), contexte unique « lire le geste du porteur » (Anticipation, Decisions) à déclarer au registre ; état « déséquilibré » avec direction : pendant le déséquilibre initial, il garde sa course (pas de nouvelle cible), la suite par la physique (12a, 12b, 07f).
- Repère réel à sourcer : take-ons tentés et réussis par équipe et par match (FBref/Opta).

### 07/12/2026 — suggestions du propriétaire (types de dribble, côté, Decisions, engagement, inertie, faute du battu) : analyse

| Suggestion | Verdict | Où |
|---|---|---|
| 04g — trois types de dribble (agilité, vitesse / grand pont, force) | **Partiel.** Le L18 garde un seul geste, le contournement ; le crochet est le `04h` (`L19`), le grand pont (« Knocks Ball Past Opponent ») le `04m` / `04n` (`L76`), le passage en force la protection du `04i` (`L21`). Les profils se distinguent déjà dans le L18 par la physique réelle, sans nouvel effet d'attribut (R1) : vitesse relative réelle (Pace, Acceleration), contact au passage (collision Strength, `11b`), retour du battu (Agility, `12a`, `12b`, `07f`). Grand pont pénalisé près de la touche : noté au `L76` ; au L18, un côté sans espace (touche, autre adversaire) n'est pas offert. | L18 (physique) ; `L19`, `L21`, `L76` |
| 04g — côté opposé à l'appui du défenseur, ou côté le plus libre | **Retenu.** Deux côtés évalués ; la chance de chaque côté lit l'élan latéral du défenseur (04r) et l'espace ; le porteur prend la meilleure valeur à ses yeux (perception, Decisions). | L18 |
| 04g — mauvais Decisions : pas ce dribble dans sa surface | **Retenu sans règle binaire.** La perte dans sa surface coûte déjà le danger adverse le plus fort (`loss_cost`) : l'option y vaut peu ; seul un joueur qui juge mal (erreur de Decisions) la prend encore. Une interdiction ajouterait un second effet de Decisions (R1) et un effet binaire. Mesure au banc : contournements dans sa surface, par tranche de Decisions. Goût du risque (Flair) : `L76` (04n). | L18 (mesure) |
| 04r — engagement : recule en jockey = dur, se jette = facile | **Retenu.** Lu sur l'état réel : vitesse du défenseur dans l'axe porteur → défenseur (il recule à l'allure du porteur : chance plus basse ; il vient vers lui : plus haute), plus la distance. Le choix de reculer (cadrage) reste au `10o` (`L20`). | L18 |
| 04r — inertie : pas de gel, il glisse dans le sens de son élan ; Agility pour le retour | **Retenu (déjà la spécification du 04r).** Battu, il garde sa vitesse et sa direction (côté où il a mordu) pendant le déséquilibre initial, sans nouvelle cible ; la suite vient de la physique (freinage, virage, rotation selon Agility), sans délai lu sur Agility (R1). | L18 |
| 04r — faute du battu (tirage de maillot) selon Aggression et vitesse | **Reporté, déjà prévu.** C'est le volet (b) du `21c4` (`L66`) et le déclencheur « défenseur battu » du `21c6` (`L68`), qui attendent ce lot. Le L18 garde 2 changements de jeu et 400 lignes ; il pose l'état « battu » (instant, direction, porteur) que ces tickets liront. Idée de la vitesse (il ne peut plus rattraper) notée au `L66`. | `L66`, `L68` |

Repère réel : environ 18 dribbles (take-ons) tentés par équipe et par match en Premier League, réussite environ 37 % depuis 2022-23 (Opta, The Analyst 2025-26 : 36,7 %), 51 à 56 % de 2015-16 à 2021-22 (définition changée).

Estimation reprise : 3 h 45 → **4 h** (choix du côté et mesure dans la surface, + 15 min). Confiance : moyenne.
