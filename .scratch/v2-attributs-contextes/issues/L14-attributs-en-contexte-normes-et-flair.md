# L14: Attributs en contexte : normes et Flair

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** mise aux normes documentaire ; Flair, goût du risque du porteur.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L14` ») :

- **`v2-attributs-contextes/07`** (P2, 1 h 30 ; sans effet sur le jeu (mesure, outil ou structure)) : Mise aux normes des tickets à venir : contexte et poids dans chaque ligne « Attributs ». Fichier : `.scratch/v2-attributs-contextes/issues/07-mise-aux-normes-des-tickets-a-venir.md`.
  - What to build : reprendre la ligne « Attributs » des tickets ouverts pour y indiquer le contexte et les poids proposés (à valider à l'ouverture de chaque ticket), selon l'audit du 17/11/2026 : - défense, `v2-realisme/10a` à `10j` (aujourd'hui « aucun » sur neuf tickets) : Positioning, Anticipation, Marking, Concentration, Decisions, Teamwork ; - occupation et styles, `v2-realisme/09a` à `09f`, `13a` à `13i` : Work Rate (attaquant qui reste haut), Teamwork (adhésion à la consigne), Flair (dézoner) ; - jeu aérien, `v2-realisme/15b` à `15d` : Jumping Reach dans tout le jeu aérien (duel, tête offensive, dégagement, contre), Anticipation (moment du saut), Bravery ; - sans ballon, `v2-realisme/25c` à `25e` : Work Rate (volume des courses de soutien), Decisions (moment) ; - dribbles et duels, `v2-realisme/04e` à `04j` : Balance, Agility, Acceleration (porteur), Anticipation, Positioning (défenseur), Flair […]
- **`v2-attributs-contextes/05`** (P2, 1 h 55 ; change le jeu, série avant/après à part) : Flair : goût du risque dans la décision du porteur. Fichier : `.scratch/v2-attributs-contextes/issues/05-flair-gout-du-risque.md`.
  - What to build : contexte « goût du risque » : Flair majore la valeur perçue des options risquées à fort gain (passe clé, dribble tenté face à un adversaire, frappe lointaine) dans la perception du porteur, sans toucher la valeur factuelle ni l'erreur de perception de Decisions (temps du cerveau distincts, ADR 0001). À articuler avec `v2-collectif/19` (profils et tendances) et `v2-realisme/25f` (dézonage).

**Changements de comportement du moteur :** 1. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** aucun lot ouvert (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L16`, `L76`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** livré (07/12/2026), validé expert + QC (réserves A2, A3 acceptées par le propriétaire) ; statut précédent : implémenté (07/12/2026)

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-attributs-contextes/07` | 1 h 30 |
| `v2-attributs-contextes/05` | 1 h 55 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 05** |

Confiance : élevée. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Lancement (07/12/2026)

Estimation reprise au lancement : 3 h 05 inchangée (07 : 1 h 30 ; 05 : 1 h 55), confiance moyenne. Temps machine hors
total : deux séries de 100 matchs (environ 10 min chacune) et un banc de profils Flair (environ 10 min).

**Choix (constantes proposées par Claude, validées par délégation du propriétaire : « Considéré que je valide toujours
tes recommandations », 03/12/2026) :**
- contexte « goût du risque » (décision) : Flair 0,8 ; Technique 0,2 (`contextes.GOUT_DU_RISQUE`) ;
- effet (`decision.risk_appetite`) : la valeur PERÇUE des options risquées à fort gain est majorée de 99 → + 0,15,
  55 → 0, 11 → − 0,15 fois la meilleure valeur réelle (linéaire, bornée ; même échelle que l'erreur de perception de
  Decisions) ; options risquées : contournement, crochet, tir hors de la surface (pas de la tête), passe hors centre qui
  fait gagner 15 m vers le but (seuil de la passe clé de la Vision) ; valeur réelle, meilleur choix factuel, erreur de
  Decisions et réussite des gestes inchangés ; aucun tirage nouveau (à note neutre, décision identique) ;
- Flair reste dans la liste de transition du test de rayon (un seul contexte du registre : la talonnade lit Flair seul,
  hors registre) ; son ticket de branchement devient `v2-attributs-contextes/08`, second contexte proposé : « dézonage »
  (`v2-realisme/13d`, `25f`). Écart au critère du ticket 05 (« entrée retirée ») assumé : il faut deux contextes.

**Critères chiffrés (posés avant la série « après ») :**
1. Scène reproductible (porteur face à un défenseur, soutien court) : part des choix risqués croissante de Flair 11 à
   99, jamais 0 ni 1, écart d'au moins 5 points (mesuré : 11 % à 11, 17 % à 55, 24 % à 99).
2. 100 matchs avant/après (PC, mêmes graines) : buts, tirs, passes réussies dans le bruit (IC 95 % de l'écart contenant 0
   ou écart sous 5 %) ; contournements et crochets par équipe : hausse attendue faible (note moyenne du contexte ≈ 60,
   majoration moyenne ≈ + 0,02), au plus + 15 %.
3. Banc de profils Flair 99 / 11 (50 matchs appariés) : gestes du duel et tirs hors surface plus nombreux au profil 99,
   écart au meilleur choix plus grand au profil 99, buts dans le bruit (plafond d'écart de la carte : pas de fourchette
   réelle connue pour Flair, aucun écart de buts significatif attendu).
4. Suite complète ; déterminisme (deux exécutions, mêmes empreintes).

## Résultats (07/12/2026, PC)

**Ticket 05, goût du risque** (`v2engine/contextes.py`, `v2engine/decision.py` : `risk_appetite`, `is_risky_option`,
`choose_action` ; 49 lignes de code moteur) :
- scène (porteur face à un défenseur à 1,5 m, soutien court ; 400 tirages) : choix risqués 11 % à Flair et Technique
  11, 17 % à 55, 24 % à 99 (critère 1 tenu) ;
- 100 matchs avant (`L14-avant-100.json`, worktree de `91c0e37`) / après (`L14-apres-100.json`), mêmes graines
  (`L14-comparaison.log`) : buts 5,58 → 5,43 (- 0,15 ± 0,62), tirs par équipe 18,23 → 17,97 (- 0,26 ± 0,82), passes
  réussies 85,00 → 85,02 % (bruit) ; contournements par équipe 7,51 → 8,39 (+ 11,7 %, IC de l'écart [0,28 ; 1,48],
  significatif), crochets 9,83 → 11,14 (+ 13,4 %, IC [0,55 ; 2,08], significatif) : estimations centrales sous le
  plafond de + 15 % (critère 2 tenu sur l'estimation centrale ; bornes hautes des IC vers + 20 %) ; xG neutre et après
  frappe dans le bruit ;
- effet de bord (réserve A3 de l'expert) : part des contournements réussis + 3,7 points, significatif
  (`L14-comparaison.log`), alors qu'elle dépasse déjà le repère réel (réserve A1 du `L18b`) : à reprendre au recalage
  `L76` puis `L80` avec le volume des gestes du duel ;
- profils Flair 99 / 11, 100 matchs appariés (`L14-profil-flair-ecarts.json`, script `L14-profil-ecarts.py` ; le banc
  `bench_series --profil` ne garde pas l'écart apparié par indicateur, `L14-profil-flair-100.json`) : gestes du duel
  24,6 / 13,7 par équipe (+ 10,9, IC [8,7 ; 13,2]), tirs hors surface 8,9 / 5,9 (+ 3,0, IC [0,7 ; 5,3]), passes
  610 / 650 (- 40, significatif : le porteur audacieux tente au lieu de passer), passes réussies, pertes en conduite,
  buts sur tir (- 0,36, IC [- 1,07 ; 0,35]) dans le bruit ; écart au meilleur choix + 0,004 (IC [- 0,001 ; 0,010]) :
  dans le sens attendu, non significatif (réserve A2 de l'expert : la majoration ne vaut que ± 0,15 de la meilleure
  valeur, sous l'erreur de Decisions de 0,36 à 55, et les options risquées prises en plus sont souvent proches de la
  meilleure) ;
- coup franc : la majoration s'applique aussi au tir direct sur coup franc (un tireur audacieux frappe plus souvent) ;
  commentaire du code corrigé (anomalie A4 de l'expert), à reprendre au `v2-realisme/16e` ;
- banc de profils : relevé ajouté au `measure_v2.profile_tally` (« gestes du duel », « tirs hors surface ») ;
- déterminisme : un match (clubs 0 et 1, graine 20260923) joué deux fois, même empreinte (`a7def0bda123ec97`, 0-2,
  2 365 décisions) ;
- suite complète (PC, en parallèle, 4 min 21) : 4 241 passés, 5 ignorés (tests NLG, venv absent du PC).

**Ticket 07, mise aux normes** : ligne « Attributs » réécrite (contextes et poids proposés, à valider à l'ouverture,
ancienne ligne citée) pour les 25 tickets encore ouverts de la liste : `v2-realisme/10b3`, `10c2`, `10h`, `10i`, `10j`,
`13b` à `13g`, `13i`, `15c2` à `15c4`, `15d`, `25c` à `25e`, `04i`, `20b`, `16d` à `16f`, `v2-collectif/21`. Les autres
(`10a` à `10g` hors `10b3`, `10c2`, `10d2` déclassé ; `09a` à `09f`, `13a`, `13h`, `15b`, `15b1`, `15b2`, `15c`, `15c1`,
`04e` à `04h`, `04j`) sont livrés ou clos : sans objet. Chaque attribut non spécialiste proposé figure dans au moins deux
contextes proposés ou existants, ou est justifié (capacité physique R5, modulateur commun R3).

## Acceptance criteria

- [x] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [x] Une série avant/après par changement de comportement du moteur, sur la même machine
- [x] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [x] Suite complète passée, compte comparé à l'attendu
- [x] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`) : 2 h 45 pour 3 h 05 estimées
  (- 11 %), non chronométrée, estimée d'après l'horodatage

## Comments

- **07/12/2026, passage 1 (`/valider-ticket-simulafoot`)** : expert REJECTED (QC non lancé). A1 [bloquant] : section
  « Résultats » de ce fichier corrompue à l'écriture (accents graves pris pour des échappements PowerShell, octets de
  contrôle, empreinte de déterminisme tronquée) : réécrite en UTF-8 propre, empreinte `a7def0bda123ec97` rétablie.
  A2 [réserve] : écart au meilleur choix non démontré au banc de profils (+ 0,004, IC [- 0,001 ; 0,010]). A3 [réserve] :
  réussite des contournements + 3,7 points (déjà au-dessus du repère, réserve A1 du `L18b`) et bornes hautes des IC du
  volume vers + 20 % : consigné dans « Résultats », suivi au recalage `L76` puis `L80`. A4 [facultatif] : coup franc
  non exclu : commentaire du code corrigé, comportement gardé (tir direct plus fréquent chez le tireur audacieux), à
  reprendre au `16e`. A5 [facultatif] : ligne Technique de la carte complétée. A6 [facultatif] : non traité (à note
  neutre, la majoration est nulle et aucun tirage n'est ajouté : la décision est identique par construction).
  Réserves A2 et A3 acceptées par délégation du propriétaire : « Considéré que je valide toujours tes recommandations et
  les avis d'expert ainsi que les commit et push si les conditions le permettent donc ne me sollicite pas » (03/12/2026).
- **07/12/2026, passage 2** : expert APPROVED_WITH_RESERVATIONS (A2, A3 ; facultatifs A6 neutralité testée par la
  majoration nulle, A7 ligne de commentaire longue, non traités) ; QC VALIDÉ ; clôture VALIDÉ. Réserves A2 et A3
  acceptées par le propriétaire dans la conversation de clôture : « J'accepte A2 et A3 » (07/12/2026).
- **07/12/2026, passage 3** : la liste revue du passage 2 comprenait le suivi documentaire (`docs/`, `.scratch/`),
  mis à jour après la clôture : empreinte recalculée sur les 7 fichiers de code seuls, code inchangé ; expert
  APPROVED_WITH_RESERVATIONS (A2, A3 maintenues, acceptées) ; QC VALIDÉ (passage 2, code identique) ; clôture VALIDÉ.

