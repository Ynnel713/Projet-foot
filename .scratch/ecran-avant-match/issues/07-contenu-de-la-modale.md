# AM-07 — Contenu de la modale : onglets, groupes, grille de mini-cartes — 2 h (moyenne)

**Status:** fusionné dans `E07` (04/12/2026, `.scratch/ecran-avant-match/issues/E07-ecran-avant-match-modale.md`, décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)) ; statut précédent : à faire
**Blocked by:** 06, 01, 02b

Chantier : `.scratch/ecran-avant-match/spec.md`.

- **Objectif** : choisir une équipe par type et par groupe.
- **En clair** : aucun changement du moteur.
- **Tâches** :
  - `PickerTabs` : CLUBS et SÉLECTIONS, `role="tablist"`, flèches gauche et droite ; onglet ouvert par défaut = type de
    l'équipe actuelle.
  - `GroupRail` : à partir de 768 px, rail vertical de 200 px ; mobile : pastilles défilant horizontalement ; groupe par
    défaut = celui de l'équipe actuelle ; ordre de la spec.
  - `TeamGrid` : `grid grid-cols-[repeat(auto-fill,minmax(112px,1fr))] gap-3`, sous-titres Premier League et
    Championship pour l'Angleterre.
  - `TeamTile` : `rounded-2xl border border-white/5 bg-surface-2 p-3 flex flex-col items-center gap-2` ; survol :
    `-translate-y-0.5 bg-surface-3`, bordure à la couleur du club ; logo de 56 px `loading="lazy"` ; nom sur deux lignes
    au plus.
  - Équipe actuelle : `aria-current`, bordure pleine ; équipe adverse : grisée, désactivée, mention « Adversaire ».
  - Clic ou Entrée : choisit et ferme.
  - Clavier : une seule tuile atteinte par Tab (tabindex itinérant), flèches dans la grille, Origine et Fin.
- **Critères** : 9 groupes de clubs et 6 de sélections affichés ; aucune équipe en double ; la grille des 40 « Autres
  clubs » défile seule (en-tête et rail fixes) ; parcours complet au clavier.
- **Tests** : `node --test` de la navigation (index suivant selon le nombre de colonnes) ; build, lint ; captures à 375 et
  1280 px.
- **Estimation** : analyse 15 min, développement 1 h 05, tests 20 min, vérifications 20 min ; total 2 h (moyenne).

## Comments
- 03/12/2026 (clôture d'AM-04) : à la fin de ce ticket, le nouvel écran peut devenir celui de `/v2` (retirer le
  paramètre `apercu` de `V2Match.jsx`, décision du propriétaire du 03/12/2026) si AM-05 et AM-06 sont livrés.
- 03/12/2026 (clôture d'AM-05) : remarque A1 de l'expert à reprendre ici : l'aperçu reçoit l'état `error` de
  `V2Match.jsx`, partagé avec l'ancien écran ; séparer l'erreur de lancement de l'erreur de chargement, l'effacer au
  changement d'équipe, et ne plus appeler `getPersoClubs` quand le nouvel écran devient celui par défaut. Contrôles
  visuels restants : état « Réessayer », liseré de survol du bouton principal, `prefers-reduced-motion`.
