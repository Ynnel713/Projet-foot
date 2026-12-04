# AM-09 — Bouton « Aléatoire » dans le filtre actif — 45 min (élevée)

**Status:** fusionné dans `E08` (04/12/2026, `.scratch/ecran-avant-match/issues/E08-ecran-avant-match-recherche-et-recette.md`, décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)) ; statut précédent : à faire
**Blocked by:** 07 → lots : `E07`

Chantier : `.scratch/ecran-avant-match/spec.md`.

- **Objectif** : piocher une équipe au hasard dans ce qui est affiché (ex. groupe Espagne : un club espagnol).
- **En clair** : aucun changement du moteur.
- **Tâches** :
  - Vivier = équipes affichées (groupe actif, ou résultats de recherche), sans l'adversaire ni l'équipe actuelle ;
    bouton désactivé si le vivier est vide.
  - Effet « roulette » : surlignage qui parcourt 8 tuiles du vivier en 500 ms, puis choix et fermeture ; choix immédiat
    sous `prefers-reduced-motion`.
  - Bouton dans l'en-tête de la modale, icône `Dices`, libellé « Aléatoire » (ou « Aléatoire · Espagne »).
- **Critères** : sur 1 000 tirages (test), toujours dans le vivier, jamais l'adversaire ; vivier d'une seule équipe :
  cette équipe.
- **Tests** : `node --test` (générateur injecté) ; essai à l'écran.
- **Estimation** : analyse 5 min, développement 20 min, tests 10 min, vérifications 10 min ; total 45 min (élevée).
