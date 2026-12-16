# L51: Défense centrale : sauts de place et profondeur tenue

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** sauts de la place de référence ; couverture de la profondeur pendant la passe.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L51` ») :

- **`v2-realisme/10b3`** (P2, 1 h 50 ; change le jeu, série avant/après à part) : Sauts de la place de référence d'un défenseur central d'un tick à l'autre. Fichier : `.scratch/v2-realisme/issues/10b3-sauts-de-la-place-de-reference.md`.
  - What to build : 1. Mesure : histogramme des écarts de `Bloc.reference` d'un central d'un tick à l'autre, porteur inchangé, ballon porté ; part des sauts de plus de 2 m ; cause (hauteur de ligne, écarts entre lignes, forme). 2. Si le saut est confirmé : lisser la place de référence utilisée pour les décisions défensives (proposition au propriétaire avant le code, sans constante nouvelle si possible). 3. Relancer `verif10b2.py` : les allers-retours de la couverture ne dépassent pas 13,8 par match (repère du 10b2) et baissent si le lissage est retenu.
- **`v2-realisme/10c2`** (P2, 1 h 50 ; change le jeu, série avant/après à part) : Couverture de la profondeur tenue pendant la passe, stable et efficace. Fichier : `.scratch/v2-realisme/issues/10c2-couverture-de-la-profondeur-tenue.md`.
  - What to build : 1. Garder le couvreur désigné pendant le vol du ballon ou quand il est libre, si la dernière possession était adverse, jusqu'au contrôle suivant ; la condition du hors-jeu a été jugée au départ de la passe. 2. Mesurer `MatchTrace.depth_covers` : nombre de changements par match et durée médiane d'un épisode. Sous environ 1 s, ajouter une hystérésis (maintien minimal, ou changement de couvreur seulement au-delà d'un écart de largeur), à proposer au propriétaire. 3. Recalibrer `DEPTH_DROP_M` face à la tolérance du Teamwork, ou assouplir la condition « personne au-delà de la ligne » : reculer seulement jusqu'au niveau de l'attaquant le plus avancé. Valeurs à proposer au propriétaire, mesure du hors-jeu obligatoire.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** aucun lot ouvert (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L54`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/10b3` | 1 h 50 |
| `v2-realisme/10c2` | 1 h 50 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 20** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments
- 13/12/2026, `L135` (DEC-031, propriétaire : « Oui aux trois ») : **mesure d'entrée du cas sans ballon**. Rôle `replacement`, 10 matchs, PC, `main` `779bd50` : la place change de sens 16,46 fois par minute de rôle (fenêtres de 0,5 s), 13,58 sans le retard de ligne, contre 7,42 pour le ballon ; termes responsables : hauteur de ligne sans ballon 36 % (pression sur le porteur, attaquant le plus avancé, vitesse de la dernière ligne), retard de ligne 35 %, cerveau 16 %, ballon 9 %. Sonde réutilisable : `mesures/L135-termes-de-la-place.py` (lecture `mesures/L135-lecture.log`). Rejoint la dette n° 3.
- 16/12/2026, `L141` (porte 0, DEC-059) : **dette n° 21** suivie ici : allers-retours en 2 s, défense replacement (ligne 2 de la porte A) + 5,0 % [+ 3,8 ; + 6,3] sur la phase 0 (200 graines, PC, `b0d3924` → `df572f6`) ; la mesure d'entrée lit cette ligne et attribue l'écart (clignotement du suivi revenu au `L140b`, place, `L156`) ; seuil à la porte 1 : + 5 % au plus contre `df572f6`, significatif après Holm = retour au propriétaire. Constat de la dette n° 3 au `L141` : retournements en profondeur de la dernière ligne 6,34 (porte A, `eeded09`) → 8,81 (`b0d3924`) → 8,88 (`df572f6`) par joueur et par minute, hausse antérieure à la phase 0, à attribuer aussi (`mesures/L141-ligne.log`).
- 16/12/2026, expert du `L141` (point à surveiller n° 2) : les retournements en profondeur de la dernière ligne (+ 40 % depuis la porte A) n'ont ni ticket ni seuil : le `L51` leur donne une ligne de garde explicite dans son contrat (référence `df572f6`, 8,88 par joueur et par minute, `mesures/L141-cand-ligne-100.json`), à reprendre à la porte 1 (`L142`).
- 16/12/2026, Claude : lot ouvert ; diagnostic `L51a` créé en tête (`L51a-diagnostic-allers-retours-ligne-et-couverture.md`, contrat DEC-060) ; correctifs `L51b` à `L51d` créés selon ses causes.
- 16/12/2026, Claude : diagnostic `L51a` fait (implémenté, en attente de clôture) : `L51b` (référence de la ligne pendant la passe) et `L51c` (plafond de l'attaquant le plus avancé) créés ; pas de `L51d` (le `L128` rend visible une oscillation antérieure de la place) ; dette n° 21 : Q1 ambiguë (0,5 s : aucune cause dans la place ; 0,1 s : hauteur de ligne et ballon), relue à la livraison du `L51b`.
