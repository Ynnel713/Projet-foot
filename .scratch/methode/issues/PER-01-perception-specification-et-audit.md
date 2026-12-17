# PER-01: Couche perception : spécification et audit

**Status:** à faire (17/12/2026) ; section « Outillage et méthode » ; créé par la revue de la feuille de route, partie 2 (DEC-091).

**Document :** `docs/PERCEPTION.md`.

**What to build :** Spécification de ce que chaque joueur perçoit (objets, délai, précision, champ) et audit en lecture seule des comportements de défense collective : chaque variable lue classée `perçu direct`, `perçu avec délai`, `variable d'équipe non perçue` ou `omniscient`.

**Classification :** mesure seule (aucun code moteur). **Critère d'arrêt :** à poser au lancement, avant la série.

**Blocked by :** aucun.

## Estimation

**4 h** (décision du propriétaire du 17/12/2026). Confiance : moyenne. Temps machine à part.

## Acceptance criteria

- [ ] Les quatre sections de `docs/PERCEPTION.md` remplies avec formules, fichiers et lignes
- [ ] `.scratch/v2-realisme/mesures/per-01-audit.md` : un tableau par comportement (bloc, ligne, pressing, couverture, marquage, retour à sa place, repli)
- [ ] Exemples L51b, L53b, L135 tranchés
- [ ] Question de la ligne de hors-jeu (variable d'équipe ou regard) posée au propriétaire
- [ ] Aucun correctif ; aucun fichier de `v2engine/` modifié

## Comments

- 17/12/2026, Claude : créé à la revue de la feuille de route, partie 2 (DEC-091).
