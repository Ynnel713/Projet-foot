# L54: Validation de la défense

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** défense collective, niveaux et profils, métriques de match (mesures).

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L54` ») :

- **`v2-realisme/10j`** (P1, 2 h 05 ; sans effet sur le jeu (mesure, outil ou structure)) : Validation de la défense collective. Fichier : `.scratch/v2-realisme/issues/10j-validation-de-la-defense.md`.
  - What to build : Ajouter : sorties des centraux hors zone, attaquants libres dans la surface, axe devant la surface occupé, largeur selon le côté du ballon. Rapport sur 50 matchs.
- **`v2-realisme/40`** (P2, 1 h 50 ; sans effet sur le jeu (mesure, outil ou structure)) : Validation de la défense : niveaux et profils de défenseurs. Fichier : `.scratch/v2-realisme/issues/40-validation-de-la-defense-niveaux-et-profils.md`.
  - What to build : une validation sans réglage : - **Niveaux** : même poste, défenseur haut contre bas (Positioning, Anticipation, Marking, Tackling, Decisions, Composure, chacun seul puis ensemble), en scènes fixes et en série : erreurs de placement (écart à sa place, `bloc.positioning_error_m`), passes et appels lus (`anticipation.pass_readers`, `08e`), duels un contre un perdus, embarqué par un leurre (`25e` si livré), fautes et leur zone, relances réussies et pertes sous pression. - **Profils** (définis par des notes, pas par des étiquettes) : central relanceur (Passing, First Touch, Composure, Vision hautes, Pace moyenne), stoppeur (Aggression, Strength, Tackling hautes), défenseur de couverture (Positioning, Anticipation, Pace hautes), latéral défensif : chacun doit montrer sa signature (relances qui cassent une ligne ; duels tôt et fautes ; interventions en second rideau ; cadrage sur l'ailier, […]
- **`v2-realisme/41`** (P2, 1 h 30 ; sans effet sur le jeu (mesure, outil ou structure)) : Métriques défensives de match : fautes, hors-jeux, relances, buts concédés. Fichier : `.scratch/v2-realisme/issues/41-metriques-defensives-de-match.md`.
  - What to build : un rapport de match défensif, sans réglage, par équipe sur 50 matchs : fautes (total, milieu de terrain contre zone dangereuse, dans la surface), cartons (quand `v2-attributs-restants/09a` est livré) ; hors-jeux sifflés et situations limites (attaquant à moins de 0,5 m de la ligne au départ de la passe) ; réussite des passes des défenseurs, pertes dans son tiers et leurs suites (tir concédé dans les 10 s) ; buts concédés par origine (contre, passe dans le dos, coup de pied arrêté, un contre un, `19e`). Chaque métrique a sa définition dans `docs/INDICATEURS_V2.md` et son repère réel (sourcé ou « non trouvé ») ; un écart devient un ticket séparé.

**Changements de comportement du moteur :** 0. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L02`, `L20`, `L23`, `L51`, `L52`, `L53`, `L96`, `L98` (dépendances des tickets fusionnés, ramenées aux lots). Audit du 18/12/2026 (DEC-134) : la porte attend tous les lots ouverts de la phase 2, soit `L20`, `L23`, `L52`, `L55`, `L57`, `L65`, `L93`, `L99`, `L152`, `L164` (colonne « Attend » du tableau). Audit du 18/12/2026, lot 2 (DEC-140) : `L173` (couvreur du presseur dans la moitié adverse, conditionnel ; retiré si `L142` tranche D-36 sans ce rôle, et la porte ne l'attend plus). Audit du 18/12/2026, lot 5 (DEC-149, chaîne Pressing) : `L175` (loi d'engagement continue du pressing, conditionnel) et `L176` (sortie du pressing par condition, avec couvreur, conditionnel) ; chacun retiré à `L142` selon la question pressing, et la porte ne l'attend plus. Audit du 19/12/2026, lot 6 (DEC-150, visibilité des attributs) : `L178`, `L179`, `L180`, `L181` (sigmoïde sur le percentile, par famille, conditionnels) ; tous retirés le 19/12/2026 (DEC-152), la porte ne les attend plus. Clôture du `L173` (19/12/2026) : `L173` et `L176` retirés (DEC-157), la porte ne les attend plus ; `L182` (diagnostic de la couverture du presseur dans le pressing haut, DEC-158) ajouté. Clôture du `L183b` (19/12/2026, DEC-167, réserve A1 de l'expert, option a du propriétaire) : `L184`, puis le lot de hauteur de ligne « ballon couvert » (porteur de D-36, créé à la reprise après `L184`, diagnostic sans code d'abord). Clôture du `L184` (19/12/2026, DEC-169) : `L184b` (déclencheurs sur porteur : atteinte du receveur, porteur du volet temps de D-37) ; le temps mort (D-35, 7,0 % du temps actif) est remesuré après `L184b` et décidé à la porte. Clôture du `L184b` (19/12/2026, DEC-170) : 2b non créée. Création du lot « ballon couvert » (19/12/2026, DEC-171) : **`L185`** (porteur de D-36 et du volet temps de D-37 ; diagnostic, mesure seule, puis correctif conditionnel) ; la porte l'attend. Clôture du `L185` (19/12/2026, DEC-172) : clos en mesure seule, étape 2 non créée ; la porte ne l'attend plus ; D-36 et D-37 (volet temps) jugées à la porte avec ses chiffres.

**Bloque :** `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire ; **porte 2** de l'ordre unique (`L136`, 13/12/2026) : contrat écrit dans `docs/agents/portes.md` et validé par le propriétaire avant sa série ; buts, tirs et face-à-face en témoins (règle 4 du `L136`) ; s'ils ne baissent pas, diagnostic avant d'ouvrir la phase 3.

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/10j` | 2 h 05 |
| `v2-realisme/40` | 1 h 50 |
| `v2-realisme/41` | 1 h 30 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **4 h 45** |

Confiance : élevée. Lot au-delà de 4 h (seuil de `CLAUDE.md`) : découpage à examiner au lancement, et obligatoire si le diff de code moteur dépasse 400 lignes. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

### Visionnage du propriétaire (09/12/2026)

Volet géométrie collective ajouté (proposition « L106 » du document d'analyse) : la validation reprend les mesures du `L98` (distance à sa place du bloc, joueurs figés, délai et dispersion de la bascule, suivi latéral du bloc), en plus des comportements défensifs individuels.

Relevé du `L53a` (16/12/2026, DEC-064) : au départ des passes adverses en profondeur, 27,0 % des défenseurs qui laissent un attaquant en jeu sous la ligne le font en le marquant (397 cas sur 40 matchs, `mesures/L53a-diag-40.log`) ; à lire avec le marquage de la phase 2.
- 19/12/2026, Claude (porte 1 verte, DEC-154) : le contrat de la porte 2 définit un instrument de l'alignement en profondeur de la dernière ligne et le joue aussi sur le candidat de la porte 1 comme référence ; il relit les dettes n° 4, 17, 18 et 22 (D-41) contre le candidat de la porte 1 (`L142-cand-*`) : DC au-dessus de 19,8 km/h hors + 5 % ou retournements de la dernière ligne hors + 5 % : diagnostic des sorties du central avant la phase 3 ; garde des hors-jeu 3 à 5 par match (D-08).
- 19/12/2026, Claude (DEC-162) : `L175` retiré par sa règle (2 à 4 joueurs pressent déjà ensemble, part réellement engagée 32,1 %) : plus attendu ; la porte relit D-37 (volet temps) et D-35, portées par le lot de phase 2 « cycle de vie du pressing d'équipe » créé à la reprise, après celui de D-36.
- 19/12/2026, Claude (DEC-163) : la porte attend aussi `L183` (bloc trop loin derrière le pressing, porteur de D-36, en tête de la phase 2) et `L184` (cycle de vie du pressing d'équipe, porteur de D-37 et D-35, après `L183`).
- 19/12/2026, Claude (DEC-165) : `L183` (diagnostic) a créé son correctif `L183b` (référence du bloc pendant le pressing d'équipe, en hauteur et en coulissement, systémique) : la porte attend `L183b`, puis `L184`.
- 19/12/2026, Claude (GO du propriétaire au lancement de `L183b`) : « attendre » se lit « validés expert + QC sur la branche de staging », pas « fusionnés dans `main` » : le candidat de la porte 2 est la pointe de `claude/v2-realisme-staging`, qui porte `L183b` puis `L184` ; `L183b` (systémique) fusionne dans `main` après la porte verte ; la porte n'est pas un prérequis d'exécution de `L183b` (pas de cycle). D-36 reste ouverte jusqu'à la porte 2 (DEC-167 : `L183b` clos sans correctif).
- 19/12/2026, Claude (réserve A1 de l'expert à la clôture du `L183b`, réponse du propriétaire du 19/12/2026 : « a. La porte 2 (L54) attend le diagnostic « ballon couvert ». ») : **la porte attend aussi le lot de hauteur de ligne « ballon couvert »** (porteur de D-36), créé à la reprise après `L184`, commençant par un diagnostic sans code ; ajouté à « Blocked by ».
- 19/12/2026, Claude (DEC-167) : `L183b` clos en mesure seule, partie correctif retirée sans code moteur ; dans la chaîne pressing, la porte attend `L184`, puis le lot « ballon couvert » (réserve A1, option a du propriétaire, voir ci-dessus) ; D-36 requalifiée (« la défense ne monte pas derrière le pressing parce que l'attaquant le plus avancé fixe sa hauteur »), porteur « à nommer — cas restant » (lot de hauteur de ligne « ballon couvert », diagnostic d'abord, avant la porte 2), rendez-vous à la porte.
- 19/12/2026, Claude (DEC-170) : `L184b` clos en mesure seule (issue « négatif », 2b non créée) ; dans la chaîne pressing, la porte attend le lot « ballon couvert », qui porte aussi le volet temps de D-37 (hypothèse « ballon découvert » écrite avant sa série) ; si son issue est négative, D-37 (volet temps) est jugée à la porte : dette acceptée ou non.
