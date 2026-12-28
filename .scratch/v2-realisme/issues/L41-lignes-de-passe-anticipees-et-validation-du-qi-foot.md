# L41: Lignes de passe anticipées et validation du QI foot

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** lignes qui vont se fermer ou s'ouvrir ; style reconnaissable (mesure).

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L41` ») :

- **`v2-realisme/33`** (P1, 2 h 05 ; change le jeu, série avant/après à part) : Lignes de passe qui vont se fermer ou s'ouvrir : anticiper la réaction adverse. Fichier : `.scratch/v2-realisme/issues/33-lignes-de-passe-qui-vont-se-fermer-ou-s-ouvrir.md`.
  - What to build : dans l'évaluation des passes, le porteur prolonge l'élan des adversaires qu'il perçoit, avec la même part que pour la conduite (`anticipation_share`, Anticipation, sans courbe nouvelle) : un défenseur lancé vers la ligne la ferme, un défenseur qui sort sur le porteur libère celui qu'il marquait (sa ligne s'ouvre). Le porteur décide sur ce qu'il perçoit et prolonge, jamais sur le futur exact ni sur les tirages à venir (pas de « surhomme omniscient ») ; l'exécution reste physique (`pass_readers`). Lien : troisième homme (`v2-collectif/15b1`, livré), lecture du pressing (`v2-collectif/15b3`), renversement quand un pressing s'emballe d'un côté (`v2-collectif/15d`).
- **`v2-realisme/35`** (P2, 1 h 45 ; sans effet sur le jeu (mesure, outil ou structure)) : Validation du QI foot : un style reconnaissable, pas une note qui gonfle. Fichier : `.scratch/v2-realisme/issues/35-validation-du-qi-foot.md`.
  - What to build : une validation par profils, sans réglage : deux joueurs au même poste, l'un haut et l'autre bas en Vision, Decisions, Anticipation et Composure (puis chaque note seule), sur des scènes fixes et en série : - part de meilleur choix factuel (journal des décisions, `v2-collectif/33`), passes coupées, pertes gratuites, passes vers l'avant réussies, recyclages, gestes risqués tentés ; - timing : passes en profondeur jouées au départ de l'appel, scans avant réception, orientation ouverte avant la passe (quand les tickets correspondants sont livrés) ; - **pas de surhomme** : le haut profil se trompe encore parfois, ne lit jamais un adversaire hors de sa perception, et ne voit pas les tirages à venir (tests de garde) ; - **pas de note unique** : chaque note seule a un effet distinct et borné ; l'effet total se répartit entre lecture, timing, choix et exécution, aucun attribut ne porte tout le […]

**Changements de comportement du moteur :** 1. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L11`, `L40` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** retiré (17/12/2026) — décision du propriétaire du 17/12/2026, remplacé par CAL-01 / VIS-01 / SCE-01 / ATT-01 (CAL-01 et VIS-01, en partie ; DEC-098) ; statut précédent : à faire ; **reporté après la calibration** — décision du propriétaire du 17/12/2026 (DEC-082) ; **28/12/2026 (DEC-321)** : fiche `33` seule reprise en phase 4, après le `L21` et avant le recalage du risque de passe ; double emploi avec Anticipation à vérifier au lancement ; la fiche `35` reste retirée (propriétaire : « oui, comme Fred sur les trois rangements »)

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/33` | 2 h 05 |
| `v2-realisme/35` | 1 h 45 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 30** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

