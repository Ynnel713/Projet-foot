# E07: Écran avant-match : modale

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** coquille ; onglets, groupes, mini-cartes.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `E07` ») :

- **`ecran-avant-match/06`** (priorité non renseignée, non estimé ; sans effet sur le jeu (mesure, outil ou structure)) : 06-coquille-de-la-modale. Fichier : `.scratch/ecran-avant-match/issues/06-coquille-de-la-modale.md`.
  - What to build : 
- **`ecran-avant-match/07`** (priorité non renseignée, non estimé ; sans effet sur le jeu (mesure, outil ou structure)) : onglets, groupes, grille de mini-cartes — 2 h (moyenne). Fichier : `.scratch/ecran-avant-match/issues/07-contenu-de-la-modale.md`.
  - What to build : 

**Changements de comportement du moteur :** 0. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** aucun lot ouvert (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `E08`.

**Status:** livré (23/12/2026), validé expert + QC

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `ecran-avant-match/06` | non estimé (compté 2 h) |
| `ecran-avant-match/07` | non estimé (compté 2 h) |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 40** |

Confiance : moyenne. **Estimation reprise au lancement (23/12/2026) : 1 h 30** (analyse 15 min, développement 35 min, tests 10 min,
vérifications et clôture 30 min), confiance moyenne ; hypothèses : état de la modale, thème et logo déjà livrés (`AM-03`, `AM-04`),
aucun changement de l'API. Temps machine à part : suite complète, environ 7 min.

**Classification :** local (interface seule, aucun fichier de `v2engine/`, `api/` ou `src/`). **Critère d'arrêt :** si la modale exige un
changement de l'API ou du moteur, arrêt et retour au propriétaire.

## Acceptance criteria

Posés avant le code (23/12/2026). Aucun changement de comportement du moteur : pas de série avant/après.

- [x] C1. Échap, clic sur le fond et bouton fermer (44 px) ferment ; le focus revient sur le bouton « Changer d'équipe » d'origine, des deux côtés
- [x] C2. Rôle `dialog` nommé « Choisir l'équipe à domicile » ou « Choisir l'équipe à l'extérieur » ; page inerte derrière ; à l'ouverture, focus sur la tuile de l'équipe actuelle (le champ de recherche n'arrive qu'à l'`E08`)
- [x] C3. 2 onglets, 9 groupes de clubs, 6 groupes de sélections ; 214 clubs et 91 sélections atteignables, aucun doublon ; Angleterre en deux sous-titres (20 et 24)
- [x] C4. Onglet et groupe ouverts par défaut = ceux de l'équipe actuelle ; équipe actuelle marquée `aria-current` ; adversaire grisé, mention « Adversaire », impossible à choisir (clic et Entrée)
- [x] C5. Une seule tuile atteinte par Tab ; flèches, Origine et Fin dans la grille ; flèches gauche et droite dans les onglets ; Entrée choisit et ferme
- [x] C6. « Autres clubs » (40) : seule la grille défile, en-tête et rail fixes ; aucun défilement horizontal de la page à 375 et 1280 px
- [x] C7. Aucune animation sous `prefers-reduced-motion`
- [x] C8. `/v2` ouvre le nouvel écran (paramètre `apercu` et ancien écran retirés) ; un match se lance avec l'équipe choisie ; `getPersoClubs` n'est plus appelé par cet écran ; l'erreur de lancement s'efface au changement d'équipe
- [x] C9. `npm test`, `npm run build` et `npm run lint` (0 erreur, 5 avertissements au plus) passent ; suite complète Python : compte égal à celui du `L57b` (4 698 passés, 5 ignorés, PC)
- [x] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

### 23/12/2026 — implémentation

- **Livré** : `ui/src/components/match/setup/picker/` (`TeamPickerDialog`, `PickerTabs`, `GroupRail`, `TeamGrid`, `TeamTile`),
  `ui/src/utils/teamPicker.js` (rangement et navigation clavier, 4 tests). `/v2` ouvre l'écran face-à-face ; paramètre `apercu`,
  ancien écran à deux menus déroulants et appel de `getPersoClubs` retirés (décision du propriétaire du 03/12/2026, `AM-04`).
- **Défaut trouvé et corrigé en vérifiant** : Échap peut fermer un `<dialog>` sans que la page puisse le retarder (événement `cancel`
  non annulable, mesuré) ; rouvrir pendant l'animation de sortie reprenait alors la modale fermée, invisible. Échap est pris au
  clavier et chaque ouverture crée une modale neuve (`picker.opening`).
- **Ajout hors liste, nécessaire** : « Changer d'équipe » est désactivé pendant « Préparation… », sinon l'affiche pouvait changer
  alors que le match déjà lancé démarrait avec les anciennes équipes.
- **Écarts aux fiches** : focus d'ouverture sur la tuile de l'équipe actuelle (le champ de recherche arrive à l'`E08`) ; adversaire en
  `aria-disabled` et non `disabled`, pour que les flèches le traversent ; à 640-767 px, groupes en pastilles (rail à partir de 768 px,
  comme le demande `AM-07`).
- **Mesures au navigateur (PC, Chromium intégré, API réelle)** :
  - C1 : Échap (deux fois de suite), clic sur le fond et bouton fermer ; focus revenu sur le bouton d'origine à chaque fois ; clavier
    essayé sur les deux côtés ; fermeture en 283 à 325 ms.
  - C2 : `dialog` modal, noms « Choisir l'équipe à domicile » et « … à l'extérieur », focus sur l'équipe actuelle ; bouton de 44 px.
  - C3 : 305 tuiles, 305 équipes distinctes ; clubs 44 (20 et 24), 18, 18, 20, 18, 20, 18, 18, 40 ; sélections 41, 9, 20, 12, 7, 2.
  - C4 et C5 : Entrée sur l'adversaire sans effet ; une seule tuile à `tabindex=0` dans chacun des 15 groupes ; flèches, Origine, Fin,
    onglets et Entrée essayés avec de vraies touches ; Tab reste dans la modale.
  - C6 : « Autres clubs » : la grille défile (contenu 941 px, zone 571 px), en-tête et rail immobiles ; largeur de page 1280 et 375 px.
  - C7 : préférence simulée en remplaçant `matchMedia` avant le premier rendu de la modale : opacité 1 à 60 ms, aucune translation,
    fermeture en 6 ms ; survol des tuiles et apparition des logos : jetons `--am-*-ms`, à 0 par la règle CSS existante, **non vérifiée
    à l'écran** (la préférence du système n'a pas été changée).
  - C8 : France - KAA Gent choisi dans la modale, lancé et joué ; erreur de lancement provoquée puis effacée par le tirage et par la
    modale ; 0 appel à `/api/clubs`.
- **Tests (PC)** : UI 134 passés ; lint 0 erreur, 5 avertissements ; build OK ; suite Python 4 698 passés, 5 ignorés (6 min 28).
- **Vu en passant, hors périmètre, noté pour l'`E08`** : écran de match, drapeau d'une sélection remplacé par des caractères illisibles
  dans l'écusson du score ; logo de Tottenham (bleu nuit) presque invisible sur le fond sombre ; clubs sans logo en écusson neutre.

### 23/12/2026 — clôture (passage 1)

- **Expert** : `APPROVED`, aucune réserve. Facultatif : A1, sous `prefers-reduced-motion` la carte garde un fondu de 0,2 s au changement
  d'équipe (hérité d'`AM-04`), renvoyé à l'`E08` ; A2, interface retouchée pendant la suite Python, sans effet (la suite ne lit que
  `pitchGeometry.json`), à éviter.
- **QC** : `VALIDÉ`. Non bloquant : tuiles encore cliquables pendant les 280 ms de sortie ; durée 0,28 recopiée du jeton CSS. Notés à l'`E08`.
- **Décision de clôture** : VALIDÉ.
- **Durée** : estimée 90 min, réelle environ 25 min (analyse 5, développement 5, tests et essais au navigateur 8, clôture 7 ; estimation
  sur l'horloge) ; machine : suite 6 min 28. Écart de - 72 % : fondations déjà livrées, une seule boucle de correction, revues au premier passage.
