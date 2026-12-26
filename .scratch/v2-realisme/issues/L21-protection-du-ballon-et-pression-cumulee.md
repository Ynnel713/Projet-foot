# L21: Protection du ballon et pression cumulée

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** protection dos au défenseur ; second adversaire au contact.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L21` ») :

- **`v2-realisme/04i`** (P1, 2 h ; change le jeu, série avant/après à part) : Duel : protection du ballon dos au défenseur. Fichier : `.scratch/v2-realisme/issues/04i-duel-protection-du-ballon.md`.
  - What to build : Porteur au contact et dos au défenseur (type de réception du 07c ou orientation) : il peut protéger le ballon (rester entre le défenseur et le ballon) ; le défenseur ne peut tacler qu'en contournant ou en faisant faute. Strength règle la tenue du contact.
- **`v2-realisme/04p`** (P1, 1 h 55 ; change le jeu, série avant/après à part) : Pression cumulée : un deuxième adversaire au contact. Fichier : `.scratch/v2-realisme/issues/04p-pression-cumulee-deuxieme-adversaire.md`.
  - What to build : `possession.pressure` reste entre 0 et 1 (douze appelants dans cinq modules le supposent : `restart.py`, `scan.py`, `decision.py`, `cerveau.py`, `possession.py`). Une **seconde composante**, « adversaires supplémentaires » (chaque adversaire au-delà du plus proche, dans le rayon, ajoute une part décroissante, bornée), est lue **seulement** par le risque de perte en conduite, la protection (04i), le retournement (`decision.rotation_keep_probability`) et la faute subie ; le scan, les coups de pied arrêtés et la vitesse de conduite n'en tiennent pas compte. Elle relève le risque de perte en conduite, pendant la protection (04i) et pendant le retournement, ainsi que la chance de faute subie (deux défenseurs qui serrent). La décision lit la même gêne : le porteur pris à deux lâche plus tôt le ballon (passe, remise) au lieu de forcer.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L17`, `L20` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L24`, `L26`, `L66`, `L76`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Dette portée :** D-84 (a), porteur obligé de changer de direction par son adversaire, effet à l'écran sans mesure validée (`docs/DETTES.md`, `ECRAN-01`). Rendez-vous : porte 4 (`L144`). **D-43** (rayon du tacle debout sans source), confiée le 26/12/2026 (DEC-292) : au lancement, chercher d'abord la distance de départ d'un tacle debout ou la durée du pas d'appel ; trouvée, rayon, distance d'arrêt du presseur et zone du tacle glissé en un seul lot, à part des deux changements du lot ; sinon, retour au propriétaire à la porte 4. **D-48** (la gêne ignore l'élan de l'adversaire), confiée le 26/12/2026 (DEC-293), à traiter avant le volet `04p`, qui lit la même gêne : diagnostic sans code d'abord (part de la hausse des face-à-face due aux lecteurs du porteur ; critères et quatre moteurs à DEC-293 ; **à écrire ici avant la série : calcul de puissance**, car 200 graines ne tranchent qu'au-dessus d'environ 78 % ou sous environ 22 % ; lire aussi l'origine des face-à-face, perte en conduite, perte sur passe ou autre, et la piste du receveur qui joue plus vite ; code retiré du `L187b` : `.scratch/v2-realisme/mesures/L187b-code-retire.patch`), puis une seule loi au propriétaire si la cause est nommée. **D-49**, part « duel non tranché », avec D-43.

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/04i` | 2 h |
| `v2-realisme/04p` | 1 h 55 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 35** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] D-84 (a) : au lancement, avant toute série, choisir un défaut connu et visible à l'image, puis vérifier que la sonde le retrouve (DEC-185) ; si oui, mesure rapportée avant/après et statut de la dette écrit dans `docs/DETTES.md` ; sinon, retour au propriétaire à la porte 4, sans report automatique
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

