# E08: Écran avant-match : recherche et recette

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** recherche ; aléatoire ; finitions.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `E08` ») :

- **`ecran-avant-match/08`** (priorité non renseignée, non estimé ; sans effet sur le jeu (mesure, outil ou structure)) : 08-recherche-intelligente. Fichier : `.scratch/ecran-avant-match/issues/08-recherche-intelligente.md`.
  - What to build : 
- **`ecran-avant-match/09`** (priorité non renseignée, non estimé ; sans effet sur le jeu (mesure, outil ou structure)) : 09-aleatoire-dans-le-filtre. Fichier : `.scratch/ecran-avant-match/issues/09-aleatoire-dans-le-filtre.md`.
  - What to build : 
- **`ecran-avant-match/10`** (priorité non renseignée, non estimé ; sans effet sur le jeu (mesure, outil ou structure)) : 10-finitions-et-recette. Fichier : `.scratch/ecran-avant-match/issues/10-finitions-et-recette.md`.
  - What to build : 

**Changements de comportement du moteur :** 0. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `E07` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** aucun lot.

**Status:** livré (24/12/2026), validé expert + QC

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `ecran-avant-match/08` | non estimé (compté 2 h) |
| `ecran-avant-match/09` | non estimé (compté 2 h) |
| `ecran-avant-match/10` | non estimé (compté 2 h) |
| **Lot** (somme, moins 20 min par ticket fusionné) | **5 h 20** |

Confiance : moyenne. Lot au-delà de 4 h (seuil de `CLAUDE.md`) : découpage à examiner au lancement, et obligatoire si le diff de code moteur dépasse 400 lignes. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

**Estimation reprise au lancement (24/12/2026) : 2 h** (analyse 15 min, développement 50 min, tests 20 min, vérifications et clôture
35 min), confiance moyenne ; hypothèse : fondations livrées par l'`E07`, aucun changement de l'API. Sous le seuil de 4 h : pas de
découpage. Machine à part : suite complète, environ 7 min.

**Classification :** local (interface seule, aucun fichier de `v2engine/`, `api/` ou `src/`). **Critère d'arrêt :** si la recherche ou les
drapeaux exigent un changement de l'API ou du moteur, arrêt et retour au propriétaire.

**Décisions du propriétaire (24/12/2026, avant le code) :** raccourcis de recherche : « Surnoms et noms français (Recommandé) » ; logos
sombres (question posée pour l'écran avant-match) : « Fin liseré clair, tous les logos (Recommandé) » (1 px, blanc à 35 %).

Liste de raccourcis validée, telle que proposée : surnoms Barça, Man Utd, Spurs, Wolves, BVB, Gladbach ; noms français Rennes, Cologne,
Mayence, Francfort, Fribourg, Hambourg, Brême, Bruges, Gand, Malines, Courtrai, Anvers, Louvain, Séville, Valence, La Corogne, Naples,
Turin, Rome, Florence, Venise, Gênes, Bologne, Lisbonne, Athènes, Copenhague, Bâle, Salzbourg, Saint-Pétersbourg ; sélections USA, RDC,
Tchéquie, Hollande.

## Acceptance criteria

C1 à C8 viennent des fiches `AM-08` à `AM-10`, écrites avant le code ; C9 à C11, des remarques de l'`E07`. Numérotés ici après le code.
Aucun changement de comportement du moteur : pas de série avant/après.

- [x] C1. « atletico », « Atlético », « ATLETICO » : mêmes résultats ; « psg » donne le Paris Saint-Germain
- [x] C2. Filtrage en moins de 16 ms par frappe, mesuré
- [x] C3. Recherche sur tout l'onglet, groupes atténués, groupe écrit sur chaque tuile, noms commençant par la recherche d'abord ; aucun résultat : message et bouton « Effacer la recherche » ; nombre annoncé (`aria-live`) ; Échap vide le champ avant de fermer
- [x] C4. 1 000 tirages : toujours dans le vivier affiché, jamais l'adversaire ni l'équipe actuelle ; vivier d'une équipe : cette équipe ; vivier vide : bouton désactivé
- [x] C5. Tirage : 8 tuiles éclairées en 500 ms, puis choix et fermeture ; immédiat sous `prefers-reduced-motion`
- [x] C6. Cibles d'au moins 44 px et aucun défilement horizontal de la page à 375, 768, 1280 et 1920 px
- [x] C7. Cas vus à l'écran : club sans logo, sans kit, couleurs proches, nom long, sélection contre sélection, premier chargement lent
- [x] C8. Un match lancé depuis l'écran arrive au rejeu
- [x] C9. Écran de match : drapeau et nom lisibles pour une sélection
- [x] C10. Logo de Tottenham lisible ; même règle pour tous les logos
- [x] C11. Plus de fondu de carte sous `prefers-reduced-motion` ; clic sur une tuile pendant la fermeture sans effet
- [x] C12. `npm test`, build et lint (0 erreur, 5 avertissements au plus) passent ; suite Python complète conforme à l'attendu (PC)
- [x] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`) : 35 min pour 120 estimées (− 71 % : fondations
  de l'`E07` réutilisées, essais à l'écran scriptés)

## Comments

- 23/12/2026 (`E07`) : à reprendre à la recette (`AM-10`) : sur l'écran de match, une sélection affiche des caractères illisibles à la
  place du drapeau (écusson du score et de la composition, `ClubCrest` et `ClubBadge` reçoivent le nom avec son emoji) ; logo de
  Tottenham presque invisible sur fond sombre. À l'arrivée du champ de recherche (`AM-08`) : lui donner le focus d'ouverture, et Échap
  vide d'abord le champ (Échap est pris par `onKeyDown` de `TeamPickerDialog`).
- 23/12/2026 (clôture de l'`E07`, remarques facultatives) : fondu de 0,2 s de `TeamCard` à couper sous `prefers-reduced-motion`
  (`useReducedMotion`) ; essai avec la préférence du système réellement activée ; tuiles à rendre inertes pendant la sortie de la modale.

### 24/12/2026 — implémentation

- **Livré** : `SearchField.jsx` ; recherche dans `teamSearch.js` (nom, initiales, raccourcis) ; tirage dans `teamDraw.js` ; `TeamPickerDialog`,
  `TeamGrid`, `TeamTile`, `GroupRail` adaptés ; liseré `am-logo-edge` ; drapeau dans `ClubBadge` et nom sans emoji (`teamLabel`) à
  l'écran de match (score, compositions, statistiques, bandeaux, hors-jeu).
- **Raccourcis** : un nom de ville donne tous les clubs de la ville dont le nom affiché ne la dit pas en français (« Rome » : AS Roma et
  Lazio ; « Lisbonne » : Benfica, Sporting, Casa Pia). La liste validée citait les mots, pas ce rattachement.
- **Ajouts hors fiche** : flèche bas du champ vers les résultats (13 Tab sinon, relevé à l'essai) ; choisir un groupe efface la recherche ;
  au doigt, le focus d'ouverture reste sur la tuile de l'équipe actuelle, pour que le clavier de l'écran ne cache pas la grille.
- **Mesures (PC, Edge sans fenêtre, vraies touches, API réelle)** : filtre seul 0,009 ms ; frappe jusqu'à la grille affichée 1,9 à
  13,1 ms (30 frappes, version compilée ; logos chargés ensuite) ; 6 tirages, 8 tuiles chacun, dernière éclairée à 505-536 ms et toujours
  l'équipe retenue ; tirage sous mouvement réduit (préférence émulée par le navigateur) 30 ms ; Échap ou saisie pendant le tirage :
  aucun choix ; aucune erreur de console. France - Espagne lancé, rejeu démarré en 3,1 s ; match non regardé jusqu'à la fin.
- **Tests (PC, avant la revue)** : UI 144 passés (134 avant) ; lint 0 erreur, 5 avertissements ; build OK. Suite Python complète après report sur `09f7090a` : 4 810 passés, 5 ignorés
  (`-n 18`, 6 min 33), conforme à l'attendu.
- **Travail en parallèle de la porte 2 (`L54a`, autre session)** : code écrit dans une copie séparée, sans commit, reporté ensuite sur la
  branche à jour (propriétaire : « si ça risque de créer des conflits on ne fait pas »).
- **Logos manquants** : 58 clubs (24 de Championship, 34 « Autres clubs ») complétés depuis un pack fourni par le propriétaire (TCM27) ;
  214 clubs sur 214 affichent leur logo, contrôlé dans la modale. Le pack est réservé à l'usage personnel et le dépôt est public :
  propriétaire, 24/12/2026, « Garder sur le PC ». Ces 58 fichiers sont donc hors du dépôt (`.git/info/exclude`) ; ailleurs que sur ce
  PC, ces clubs gardent l'écusson de remplacement.

### 24/12/2026 — clôture, passage 1

- Expert `APPROVED_WITH_RESERVATIONS`, cinq points, tous corrigés (aucune réserve soumise à acceptation) ; contrôle qualité non lancé.
- **A1 (FOND), liseré absent de l'écran de match** : corrigé dans `ClubBadge` (score, compositions et fiche d'équipe). Le rond passe au cadre
  pour que le liseré suive la forme du logo ; un premier essai, liseré posé sur le rond, éclaircissait tout le disque. Vu à l'écran :
  Tottenham - FC Barcelona et France - Espagne. Extension de la règle validée pour l'avant-match, signalée au propriétaire.
- **A2 (FOND), « Barcelone » sans résultat** : oubli de la liste proposée au propriétaire. Ajoutés : Barcelone (deux clubs), Augsbourg, Parme,
  Côme, Groningue, La Haye, Nimègue, Le Pirée ; huit assertions.
- **A3 (RÉDACTION)** : commentaire de `teamSearch.js` précisé, liste validée recopiée ci-dessus.
- **A4, A5 (facultatifs)** : nom sans emoji dans le message d'échec de composition (`useMatchSetup.js`) ; ligne de commentaire repliée.
- **Tests après correction (PC)** : UI 145 passés ; lint 0 erreur, 5 avertissements ; build OK ; suite Python : 4 810 passés, 5 ignorés (`-n 18`, 6 min 14).
- **Vu en passant, hors périmètre** : à 375 px de large, les boutons de vitesse de l'écran de match recouvrent une partie du score (mise en
  page du bandeau, non modifiée ici ; vérifiée sur ordinateur en fenêtre étroite, pas sur un téléphone).

### 24/12/2026 — clôture, passage 2

- Expert `APPROVED_WITH_RESERVATIONS`, une seule réserve. **A1 (RÉDACTION)** : portée du liseré absente de `docs/DESIGN.md` ; corrigée aux deux
  lignes citées, vérifiée par l'expert au passage 3. Le rapport du passage 1 lui avait été fourni tronqué (erreur d'extraction, corrigée
  ensuite) : il a refait l'examen complet sur le code.
- **A2 (facultatif)**, « Istanbul », « Glasgow », « Bergame » sans résultat : non fait, hors de la liste validée.
- Score en partie recouvert à 375 px : noté dans la fiche `E09` (écran de match).

### 24/12/2026 — clôture, passage 3

- Expert `APPROVED` (aucune réserve) ; contrôle qualité `VALIDÉ` ; clôture VALIDÉ.
- **C6, résultat consigné à la demande du contrôle qualité** : à 375, 768, 1280 et 1920 px, aucune cible sous 44 px, aucun débordement
  horizontal (`essai2`, Edge). **C7** : club sans logo et sans kit (Racing Club), couleurs proches, nom long, sélections (drapeaux chargés
  en 267 ms), premier chargement ralenti de 3 s, tous vus sur captures.
- **Remarques non bloquantes, non corrigées** (le code revu reste figé) : la dernière assertion de `teamDraw.test.js` vérifie « équipe
  actuelle égale à l'adversaire », pas « hors du vivier » comme le dit son commentaire ; aucun test automatique ne couvre la modale
  elle-même (Échap, annulation du tirage, clic pendant la fermeture), vérifiée par les essais à l'écran.
