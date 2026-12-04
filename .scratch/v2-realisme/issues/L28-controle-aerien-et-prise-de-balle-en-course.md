# L28: Contrôle aérien et prise de balle en course

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** pied, cuisse, poitrine ; contrôler sans casser son élan.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L28` ») :

- **`v2-realisme/37`** (P1, 2 h 05 ; change le jeu, série avant/après à part) : Contrôle d'un ballon aérien : pied, cuisse, poitrine. Fichier : `.scratch/v2-realisme/issues/37-controle-du-ballon-aerien.md`.
  - What to build : la **hauteur de contact** (`z_contact` : pied levé, cuisse, poitrine ; tête déjà au `15c1`) et la **vitesse de descente** (ballon qui retombe d'un long ballon, rebond haut) deviennent un **terme de la difficulté du contrôle du `26a`**, pas un tirage distinct : le contrôle aérien a la même issue continue (distance et direction du ballon après contact, le raté restant la queue de la distribution). Technique compense la difficulté **une seule fois par réception**, dans le calcul du `26a` (la gêne aérienne s'ajoute à la gêne du ballon dur avant cette compensation, jamais une seconde compensation). Seul ajout propre à ce ticket : un court délai avant de jouer selon la hauteur (poitrine plus lent que le pied). Sous pression (Composure, R3) comme aujourd'hui. Si le `26a` intègre déjà la hauteur à sa livraison, ce ticket se réduit à vérifier les scènes et au délai selon la hauteur.
- **`v2-realisme/38`** (P1, 1 h 50 ; change le jeu, série avant/après à part) : Prise de balle en course : contrôler sans casser son élan. Fichier : `.scratch/v2-realisme/issues/38-prise-de-balle-en-course.md`.
  - What to build : un receveur lancé (au-delà d'un seuil de vitesse, le même que le `07a` si possible) qui oriente son contrôle dans le sens de sa course (`36`) **garde une part de sa vitesse** : la touche pousse le ballon devant lui (`04e`) et il enchaîne en conduite, sans phase au pas. La course est un **terme de la difficulté du `26a`** (écart entre la vitesse du ballon et celle du receveur), pas un tirage distinct : l'issue reste continue, la touche trop longue étant la queue de la distribution (ballon libre, `04f`). Technique compense cette difficulté une seule fois par réception, dans le calcul du `26a`. La part de vitesse gardée découle de la distance de la touche obtenue (touche courte devant lui : il garde son élan ; touche longue : il doit la rattraper), sans courbe d'attribut propre. Un receveur arrêté ou dont la course ne va pas vers la direction choisie : inchangé.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L17`, `L27` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L77`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/37` | 2 h 05 |
| `v2-realisme/38` | 1 h 50 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 35** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

