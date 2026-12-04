# AM-08 — Recherche intelligente — 1 h 15 (moyenne)

**Status:** fusionné dans `E08` (04/12/2026, `.scratch/ecran-avant-match/issues/E08-ecran-avant-match-recherche-et-recette.md`, décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)) ; statut précédent : à faire
**Blocked by:** 07 → lots : `E07`

Chantier : `.scratch/ecran-avant-match/spec.md`.

- **Objectif** : trouver une équipe en quelques lettres, accents ignorés.
- **En clair** : aucun changement du moteur.
- **Tâches** :
  - `SearchField` en tête de modale (icône loupe, bouton effacer ; Échap vide le champ avant de fermer la modale).
  - Filtre instantané (`useDeferredValue`, 305 équipes au plus) : chaque mot de la recherche doit être le début d'un mot du
    nom normalisé, ou les initiales du nom correspondent (« psg »).
  - Table d'alias (**à valider par le propriétaire**) : PSG, OM, OL, Barça, Man Utd, Inter…
  - Recherche non vide : porte sur tout l'onglet actif (groupe ignoré, rail atténué), chaque tuile affiche son groupe ;
    tri : noms commençant par la recherche, puis les autres.
  - Aucun résultat : message et bouton « Effacer la recherche » ; nombre de résultats annoncé (`aria-live="polite"`).
- **Critères** : « atletico », « Atlético » et « ATLETICO » donnent les mêmes résultats ; « psg » trouve le Paris
  Saint-Germain ; filtrage < 16 ms par frappe (mesuré).
- **Tests** : `node --test` de la correspondance (accents, initiales, alias, plusieurs mots).
- **Estimation** : analyse 10 min, développement 35 min, tests 20 min, vérifications 10 min ; total 1 h 15 (moyenne).
