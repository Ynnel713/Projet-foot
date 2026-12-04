# AM-06 — Coquille de la modale de sélection — 1 h 30 (moyenne)

**Status:** fusionné dans `E07` (04/12/2026, `.scratch/ecran-avant-match/issues/E07-ecran-avant-match-modale.md`, décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)) ; statut précédent : à faire
**Blocked by:** 03

Chantier : `.scratch/ecran-avant-match/spec.md`.

- **Objectif** : la fenêtre de choix d'équipe, accessible et animée, avant son contenu.
- **En clair** : aucun changement du moteur.
- **Tâches** :
  - `TeamPickerDialog` sur l'élément natif `<dialog>` + `showModal()` (Échap, fond inerte, premier plan) ; entrée et
    sortie framer-motion (opacité, translation de 16 px, 280 ms).
  - Mobile : plein écran ; à partir de 640 px : `max-w-5xl h-[85vh] rounded-3xl border border-white/10 bg-bg/95` ; fond
    `bg-black/60 backdrop-blur-sm`, clic sur le fond = fermeture.
  - Squelette : en-tête (titre, bouton fermer de 44 px), zone d'onglets, corps `grid sm:grid-cols-[200px_1fr]`.
  - `aria-labelledby` : « Choisir l'équipe à domicile » ou « … à l'extérieur ».
  - Focus : champ de recherche à l'ouverture ; retour sur le bouton « Changer d'équipe » d'origine à la fermeture ;
    défilement de la page bloqué.
- **Critères** : Échap, clic sur le fond et bouton fermer ferment ; le focus ne sort pas vers la page ; retour du focus
  vérifié au clavier ; aucune animation sous `prefers-reduced-motion`.
- **Tests** : build, lint ; parcours clavier complet ; lecture de l'arbre d'accessibilité (rôle `dialog`, nom).
- **Estimation** : analyse 15 min, développement 45 min, tests 15 min, vérifications 15 min ; total 1 h 30 (moyenne).

## Comments
- 03/12/2026 (clôture d'AM-04) : « Changer d'équipe » ouvre déjà l'état `picker` de `useMatchSetup` (`openPicker`,
  `closePicker`, `choose`) ; la modale le lit ici. Vérifier ensuite l'animation de changement d'équipe des cartes et le
  rendu sous `prefers-reduced-motion` (non vérifiables en AM-04).
