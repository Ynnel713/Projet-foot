# L46: Décrochage et dézonage

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** décrocher derrière le ballon ; dézoner et compenser.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L46` ») :

- **`v2-realisme/25d`** (P1, 1 h 45 ; change le jeu, série avant/après à part) : Décrochage : les joueurs derrière ou à hauteur du ballon se proposent aussi. Fichier : `.scratch/v2-realisme/issues/25d-decrochage-des-joueurs-derriere-le-ballon.md`.
  - What to build : un décrochage, qui étend la sélection « vers le porteur » du 25c (même mécanisme, pas un second rôle concurrent) : ouvert aux milieux (tous rôles) et aux attaquants pivots, et aux défenseurs en phase de construction (25b), quand le porteur a moins de solutions que le seuil validé ou qu'il est pressé. Plafond séparé de celui des appels vers l'avant (un ou deux décrochages à la fois, valeur validée), pour ne pas vider la profondeur. Le joueur qui décroche entraîne ou non son marqueur : c'est le marqueur (`defense.py`) qui décide, rien n'est scripté.
- **`v2-realisme/25f`** (P1, 2 h ; change le jeu, série avant/après à part) : Dézoner de temps en temps, et compenser la place laissée. Fichier : `.scratch/v2-realisme/issues/25f-dezonage-et-compensation-en-possession.md`.
  - What to build : un joueur peut prendre pour un temps la zone d'un coéquipier ou une zone vide (dézonage) quand elle est exploitable (candidats du 25a, couloir vide du 09b) ; un coéquipier proche prend alors la place laissée, ou la structure se réajuste (règle du `v2-collectif/09` appliquée en possession). Le dézonage dure tant que l'action le justifie, puis chacun revient (Teamwork). Rare et motivé : fréquence par match bornée (valeur validée), jamais un tirage au hasard.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L04` (dépendances des tickets fusionnés, ramenées aux lots) ; `L108a`, `L108b` (décision du propriétaire du 09/12/2026 : la vitesse d'exécution des appels passe avant la décision de les faire).

**Bloque :** `L49`, `L72`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/25d` | 1 h 45 |
| `v2-realisme/25f` | 2 h |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 25** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

- 29/12/2026 (DEC-332, propriétaire : « A ») : `L45` clos sans code, ce lot ne l'attend plus et part de la grille d'espaces actuelle ; le `25d` étendait la sélection « vers le porteur » du `25c`, retirée : sa raison d'être est à relire avant son code (la mesure dit que les coéquipiers sont déjà trop près du porteur, D-135).

**09/12/2026, critère repris du `L108b` (réserve A1 acceptée par le propriétaire) :** charge de course des attaquants (AD, AG, BU, MOC) au-dessus de 14,4 km/h, sonde de 12 matchs `mesures/L08a-sonde-charge.py` : au plus 1,6 fois le repère de Bradley 2009 (attaquants 2 341 m, excentrés 3 138 m, milieux centraux 2 825 m pour le MOC), contre 1,9 à 2,6 fois au `L108b` ; distance totale vers 10 à 12 km (14,4 à 15 km au `L108b`).
