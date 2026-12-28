# L58: Gardien dans les airs et validation du jeu aérien

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** sorties sur centres, capter ou boxer ; validation (mesure).

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L58` ») :

- **`v2-attributs-restants/03a`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Gardien dans les airs : sorties sur centres, capter ou boxer. Fichier : `.scratch/v2-attributs-restants/issues/03a-gardien-dans-les-airs.md`.
  - What to build : sorties sur centres (Command of Area décide, Aerial Reach + Taille règlent la portée, dans la tranche « mains » de `v2-hauteur-ballon/03`), capter ou boxer (Punching, tendance), effet sur le placement des défenseurs (Communication).
- **`v2-realisme/15f`** (P2, 1 h 15 ; sans effet sur le jeu (mesure, outil ou structure)) : Validation du jeu aérien. Fichier : `.scratch/v2-realisme/issues/15f-validation-du-jeu-aerien.md`.
  - What to build : Indicateurs : duels aériens par match et par poste, gagnés selon l'écart de taille et de Jumping Reach, têtes cadrées, seconds ballons. Rapport sur 50 matchs.

**Périmètre complété le 27/12/2026** (demande du propriétaire : « Ya til un ticket prévu sur les sorties aérienne d'un gardien sur les ballons en l'air, centres etc? Le timing de la sortie, blocage de la balle, dégagement aux points, déviations, anticipation ou pas, tout doit être pris en compte pour des gardiens réalistes » ; DEC-307). Lu dans le code le 27/12/2026, moteur `8868a8da` :

| Ce que fait le gardien | Prévu avant | Aujourd'hui dans le moteur |
|---|---|---|
| Décider de sortir sur un centre (Command of Area) | oui | pas de décision propre au centre ; la course générale s'applique (`gardien.race`, Rushing Out, `L101`) ; fréquence sur centre non mesurée depuis le `L101` |
| Portée en l'air (Aerial Reach, taille) | oui | Aerial Reach pas branché ; la portée des mains lit déjà la taille et Jumping Reach (`portee.player_ceiling_m`) |
| Capter ou dégager des poings (Punching, tendance) | oui | prise à la main par le contrôle ordinaire ; poings absents |
| Parler à sa défense (Communication) | oui | absent |
| **Moment de la sortie et du saut, donc sorties manquées** | **ajouté** | le tirage du timing (`match._draw_timing`, `L55c`) exclut le gardien dans sa surface |
| **Dévier du bout des doigts** un ballon qu'il ne peut ni capter ni boxer | **ajouté** | absent sur un centre |
| **Lutte en l'air avec l'attaquant** | **ajouté** | `duel_aerien.rival` et `duel_aerien.under` rendent `None` si `portee.uses_hands` |
| **Anticiper ou non le centre** (Anticipation) | **à préciser** | sur un centre, Anticipation ne règle que le délai avant de juger la passe adverse (`gardien.has_read_pass`) ; elle sert aussi au côté du plongeon sur tir (`shooting.keeper_lean_right`) |

À trancher au lancement, pas avant : l'attribut de chaque ligne et le double comptage (Fred), puis les constantes (propriétaire). Une seule décision de sortie : Command of Area se branche dans `gardien.race`, ou la remplace sur les centres, jamais à côté. Base à mesurer d'abord : sorties et prises du gardien sur centre avec le moteur du moment. La faute du gardien en sortie aérienne (`21c7`) n'est pas dans ce lot : question posée à part au propriétaire.

**Dettes reçues (28/12/2026, DEC-317 et DEC-318)** : D-78 (ballon laissé descendre et perdu), D-81 (remise de la tête presque toujours réussie), D-123 (contre à hauteur de tête : jambe d'un mètre, 26,8 % de têtes contrées contre 10,2 au réel). La tête au but (D-122) passe avant ce lot.

**Première partie proposée, « arrêt du gardien sur tir » (28/12/2026, DEC-319, dette D-125 ; rangement en attente de la réponse du propriétaire)**. Demandes du propriétaire, mot pour mot :

- « Pense aux diversités des têtes, qui partent en hauteur, tête piquée avec rebond ou pas, croisée, décroisée, cadrée, non cadrée, poteau, barre, claquette gardien qui met en corner, gardien qui bloque, qui repousse, etc tout doit être possible »
- « D'ailleurs les réactions des gardiens par rapport aux rebond sont particulières dans la réalité, c'est piegeux et certains se font surprendre »
- « Les poteaux, barres, rebonds, le fait que le gardien soit surpris (repousse plutôt que bloque par exemple) doivent avoir des fréquences réaliste »
- « Inclu également les arrêts du pied du gardien car parfois c'est la meilleure solution, pareil toujours a fréquence réaliste »

Après le `L32` (puissance de frappe) et la reprise de la tête. Principe, critères F1 à F7 et scène du rebond : DEC-319. À corriger aussi, la prise des mains : captés 56,6 % des arrêts [54,5 ; 58,7] sur le moteur actuel (`L100c-comparaison.log`, 300 matchs, cloud), 54 % au plus au réel des mains seules. Repères : `../../v2-realisme/mesures/L56-arrets-du-pied.log`, `L56-frequences-reel.log`. L'estimation du lot (environ 8 h) est à refaire au découpage.

**Changements de comportement du moteur :** plusieurs depuis le 27/12/2026 (1 à l'origine). Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L37`, `L39`, `L55`, `L56`, `L57` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** la porte 4 (`L144`), `L78`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire ; **phase 4, avant la porte 4** (`L144`) — décision du propriétaire du 27/12/2026 (« oui, complète le L58 et remets-le avant la calibration », DEC-307), qui lève pour ce lot le report du 17/12/2026 (DEC-082)

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-attributs-restants/03a` | non estimé (compté 2 h) |
| `v2-realisme/15f` | 1 h 15 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **2 h 55** |

**Révisée le 27/12/2026** (périmètre complété) : environ **8 h** au lieu de 2 h 55, confiance faible ; au-delà de 4 h, découpage à annoncer au lancement, par exemple : sortie, moment et portée (3 h 30) ; capter, boxer, dévier et lutte avec l'attaquant (3 h 15) ; validation du jeu aérien (1 h 15). Communication à ranger au découpage. Aucun ticket enfant créé avant la reprise (DEC-108).

Confiance : faible. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

