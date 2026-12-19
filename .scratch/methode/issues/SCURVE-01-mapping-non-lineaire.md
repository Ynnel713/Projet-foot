# SCURVE-01: Mapping non linéaire attribut → effet (conditionnel)

> **Ne démarre que sur décision du propriétaire après lecture d'ATT-01c (ou des résultats d'ATT-01 et d'ATT-01b). Si activé, doit être livré AVANT L80 (calibration).**

**Status:** conditionnel, non activé, non démarré (créé le 18/12/2026, DEC-125) ; section « Outillage et méthode » ; non démarrable (colonne « Démarrable » du tableau alignée le 18/12/2026 : « Non — décision propriétaire », DEC-136).

**Remplacé (19/12/2026, DEC-150) :** remplacé par SCURVE-01-DIAG (`L177`) + 4 lots par famille (`L178` mental, `L179` technique, `L180` physique, `L181` gardien) ; SCURVE-01 (mapping global) reste non activé ; ne pas l'activer. Différence : la transformation retenue est une sigmoïde sur le percentile de chaque attribut, appliquée une fois à l'entrée, famille par famille, après un diagnostic de cause, et non un mapping global de la note brute.

**Condition d'activation :** décision du propriétaire, jamais automatique, après lecture d'ATT-01c (70 contre 80 conclu « invisible ») ou des résultats d'ATT-01 (20 contre 80) et d'ATT-01b (60 contre 85).

**What to build (si activé) :** choisir la forme sur données (S-curve centrée sur la moyenne et l'écart-type de DIST-01 ; saturante en 1 − exp(−k·x) ; asymétrique à pente forte en haut ; jamais par défaut), implémenter, mesurer sur 100 matchs, refaire l'audit ATT-01 sur le nouveau mapping. Toute constante de forme est proposée au propriétaire avant d'être codée ; registre des couches à mettre à jour.

**Classification :** à poser à l'activation (systémique attendu : tous les comportements lus par attribut). **Critère d'arrêt :** à poser à l'activation.

**Blocked by :** `DIST-01`, `ATT-01c`, décision du propriétaire.

## Estimation

**Conditionnelle, non comptée dans le total tant que non activé :** 3 h + 15 h de reprise de la calibration. Confiance : faible. Au tableau : « Non — décision propriétaire », 0 h (inchangé le 19/12/2026, DEC-150).

## Comments

- 19/12/2026, Claude : remplacé par `L177` (SCURVE-01-DIAG) et les lots par famille `L178` à `L181` (audit de la feuille de route, lot 6, DEC-150) ; reste non activé, à ne pas activer.
- 19/12/2026, Claude : `L177` clos sur la table de faisabilité, sans série ; `L178` à `L181` retirés (DEC-152) : la sigmoïde sur le percentile est inadéquate sous la garde du haut ; SCURVE-01 reste non activé, à ne pas activer.
