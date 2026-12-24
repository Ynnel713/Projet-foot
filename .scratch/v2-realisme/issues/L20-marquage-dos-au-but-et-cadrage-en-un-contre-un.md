# L20: Marquage dos au but et cadrage en un contre un

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** coller, gêner le retournement ou passer devant ; reculer, orienter, sortir fort.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L20` ») :

- **`v2-realisme/10l`** (P1, 2 h 05 ; change le jeu, série avant/après à part) : Marqueur au contact du receveur dos au but : coller, gêner le retournement ou passer devant. Fichier : `.scratch/v2-realisme/issues/10l-marqueur-colle-au-receveur-dos-au-but.md`.
  - What to build : quand une passe part vers l'attaquant qu'il marque, le défenseur choisit entre trois conduites : 1. **coller dans son dos** : au contact à l'arrivée du ballon, ce qui force une réception dos au jeu et ouvre la protection (04i) ; 2. **passer devant** : tenter l'interception (anticipation existante, `v2-cerveau-joueurs/04`) ; s'il arrive en retard, il est éliminé par le retournement (04o) ; 3. **rester à distance**, entre l'attaquant et son but, pour le contenir sans risquer d'être éliminé. Le choix dépend de ce qu'il perçoit (08b) : distance et vitesse de la passe, zone (plus près de son but, plus prudent), couverture derrière lui. Rien n'est scripté.
- **`v2-realisme/10o`** (P1, 2 h ; change le jeu, série avant/après à part) : Cadrage en un contre un : reculer, orienter le porteur vers l'extérieur, attendre le soutien. Fichier : `.scratch/v2-realisme/issues/10o-cadrage-et-temporisation-en-un-contre-un.md`.
  - What to build : - **Fermer l'intérieur** : hors ligne de passe ou de tir plus dangereuse à fermer, le presseur se place côté axe et but, de façon à pousser le porteur vers la touche ou la zone la moins dangereuse (même monnaie que `danger.py`) ; pied faible du porteur : volet fait seulement quand `v2-attributs-restants/04a` est livré. - **Temporiser** : porteur lancé face à lui, sans soutien défensif à portée, le presseur recule en gardant sa distance d'arrêt (pas de duel), jusqu'à l'arrivée d'un partenaire ou jusqu'à une zone où le danger impose d'engager (surface, dernier défenseur : urgence du `11h`). - **Sortir fort** : porteur qui reçoit dos au jeu ou contrôle mal (ballon loin du pied, `04e`, `26a`), le presseur engage tout de suite (lien `10l`). - **Ne pas plonger** : le tacle sur une feinte ou un geste reste réglé par le « choix défensif » (`v2-attributs-contextes/04a`) et la lecture du `04r` ; […]

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L18` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L21`, `L24`, `L26`, `L54`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** découpé (19/12/2026) en `L20a` (marquage du receveur dos au but, ancien `10l`) puis `L20b` (cadrage en un contre un, ancien `10o`), décision du propriétaire du 19/12/2026 : « GO découpage L20a puis L20b, lancer L20a »

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/10l` | 2 h 05 |
| `v2-realisme/10o` | 2 h |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 45** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

