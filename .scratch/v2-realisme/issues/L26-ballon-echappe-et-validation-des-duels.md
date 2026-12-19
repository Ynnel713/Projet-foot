# L26: Ballon échappé et validation des duels

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** ballon échappé après un contact perdu ; validation dos au but, protection, duels (mesure).

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L26` ») :

- **`v2-realisme/11n`** (P1, 1 h 50 ; change le jeu, série avant/après à part) : Le porteur qui perd un contact peut perdre le contrôle du ballon (Balance). Fichier : `.scratch/v2-realisme/issues/11n-ballon-echappe-apres-contact.md`.
  - What to build : Un porteur qui perd un contact franc peut voir le ballon lui échapper (ballon libre près de lui, poussé dans le sens du contact), avec une probabilité qui baisse avec sa Balance. Dans `match._unsettle` ou à côté, sans toucher aux fichiers protégés. Le duel d'épaule (11c) et le tacle gardent leurs propres règles : vérifier la règle anti double comptage (`docs/CARTE_ATTRIBUTS_V2.md`, Balance déjà lue par 12c).
- **`v2-realisme/04q`** (P1, 1 h 55 ; sans effet sur le jeu (mesure, outil ou structure)) : Validation : jeu dos au but, protection et duels selon le profil. Fichier : `.scratch/v2-realisme/issues/04q-validation-dos-au-but-protection-duels.md`.
  - What to build : banc seulement, moteur inchangé. 1. **Indicateurs** (`scripts/v2_indicators.py`, définis dans `docs/INDICATEURS_V2.md`) : pour chaque réception dos au jeu sous contact, l'issue (remise ou déviation, retournement, protection puis passe, ouverture longue, perte, faute subie) et la durée de possession ; pertes sans contact réel (adversaire à moins de 1 m sans collision, tacle ni duel dans la fenêtre) ; part des retournements tentés quand le défenseur est collé ; issue des duels (gain net, contré, perte, faute) ; ballon gardé selon le nombre d'adversaires à moins de 2 m. 2. **Profils** (banc de profils existant) : pivot (Strength, First Touch, Teamwork hauts), joueur technique léger (Technique, Agility, First Touch hauts, Strength basse), défenseur dur (Marking, Aggression, Strength hauts), joueur vif (Agility, Acceleration, Anticipation hauts), comparés à un profil moyen. 3. **Pièges […]

**Changements de comportement du moteur :** 1. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L20`, `L21`, `L22`, `L23`, `L24` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** retiré (17/12/2026) — décision du propriétaire du 17/12/2026, remplacé par CAL-01 / VIS-01 / SCE-01 / ATT-01 (CAL-01 (dérive des volumes) ; DEC-098) ; statut précédent : à faire ; **reporté après la calibration** — décision du propriétaire du 17/12/2026 (DEC-082)

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/11n` | 1 h 50 |
| `v2-realisme/04q` | 1 h 55 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 25** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

