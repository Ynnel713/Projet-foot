# PER-01: Couche perception : spécification et audit

**Status:** livré (17/12/2026), validé expert + QC ; section « Outillage et méthode » ; créé par la revue de la feuille de route, partie 2 (DEC-091).

**Document :** `docs/PERCEPTION.md`.

**What to build :** Spécification de ce que chaque joueur perçoit (objets, délai, précision, champ) et audit en lecture seule des comportements de défense collective : chaque variable lue classée `perçu direct`, `perçu avec délai`, `variable d'équipe non perçue` ou `omniscient`.

**Classification :** mesure seule (aucun code moteur). **Critère d'arrêt :** à poser au lancement, avant la série.

**Blocked by :** aucun.

## Estimation

**4 h** (décision du propriétaire du 17/12/2026). Confiance : moyenne. Temps machine à part.

## Acceptance criteria

- [x] Les quatre sections de `docs/PERCEPTION.md` remplies avec formules, fichiers et lignes
- [x] `.scratch/v2-realisme/mesures/per-01-audit.md` : un tableau par comportement (bloc, ligne, pressing, couverture, marquage, retour à sa place, repli)
- [x] Exemples L51b, L53b, L135 tranchés
- [x] Question de la ligne de hors-jeu (variable d'équipe ou regard) posée au propriétaire
- [x] Aucun correctif ; aucun fichier de `v2engine/` modifié

## Comments

- 17/12/2026, Claude : créé à la revue de la feuille de route, partie 2 (DEC-091).
- 17/12/2026, Claude : lot lancé (« lance per-01 ») ; estimation 4 h, confiance moyenne, sans série. Critère d'arrêt posé au lancement : sept comportements audités, exemples `L51b`, `L53b`, `L135` tranchés, question de la ligne posée au propriétaire, document relu et accepté. Audit par lecture du code (aucune sonde) : `.scratch/v2-realisme/mesures/per-01-audit.md` ; `docs/PERCEPTION.md` sections 1 à 4 remplies, section 6 (dettes portées) ajoutée. Omniscients relevés : rôles sur le point de réception exact pendant une passe adverse, lecture de passe sur la cible visée, vitesse atteignable de l'attaquant, joueurs dans le dos sans test de champ ; dettes D-20 à D-24 (juste-à-temps, DEC-108). Question de la ligne : avis de Fred niveau 3, option A (consigne à la voix, Teamwork), soumise au propriétaire.
- 17/12/2026, propriétaire : « À la voix, comme Fred » (option A, DEC-114) ; hauteur de ligne reclassée « perçu avec délai, canal voix, Teamwork » dans le document et l'audit.
- 17/12/2026, propriétaire : « Accepté, lance la clôture » (document et audit relus et acceptés, critère d'arrêt atteint).
- 17/12/2026, clôture, passage 1 : expert **APPROVED** (références de l'audit contrôlées par échantillon, exactes ; DEC-114 sans couche ni lecture d'attribut nouvelle) ; QC **VALIDÉ** ; décision de clôture **VALIDÉ**. Facultatifs de l'expert, non appliqués (ils rouvriraient la revue), à reprendre à la prochaine mise à jour : A1, la ligne « Places » de la section 1 de `docs/PERCEPTION.md` dit encore « variables d'équipe » pour la ligne de hors-jeu (canal voix, DEC-114) ; A2, la mention « connu (consigne de l'entraîneur) » de l'audit est hors des quatre classes. À surveiller : critères d'arrêt de DEC-114 au visionnage et à la porte 1 ; D-23 au lancement de `L54` ; D-17 et D-19 avec D-22.
- 17/12/2026, durée : estimée 4 h, réelle 2 h 15 (− 44 %) : audit par lecture du code, sans sonde (le document l'autorisait) ; modules de perception déjà bien commentés ; avis de Fred en parallèle de la rédaction ; clôture en un passage.
