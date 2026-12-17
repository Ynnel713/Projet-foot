# POOL-01: Regroupement statistique des effets de staging

**Status:** à faire (17/12/2026) ; section « Outillage et méthode » ; créé par la revue de la feuille de route, partie 2 (DEC-096).

**Document :** `docs/POOL_01_PROTOCOLE.md`.

**What to build :** 100 paires appariées par graine (1 à 100), staging contre main d'avant la fusion (`6b61a2b`), machine seule, même nombre de processus, tests appariés, Benjamini-Hochberg à 5 %.

**Classification :** mesure seule (aucun code moteur). **Critère d'arrêt :** à poser au lancement, avant la série.

**Blocked by :** `L142` (porte 1 verte, staging fusionné dans main sur GO du propriétaire).

## Estimation

**3 h** (décision du propriétaire du 17/12/2026). Confiance : moyenne. Temps machine à part.

## Acceptance criteria

- [ ] `.scratch/v2-realisme/mesures/pool-01.md` avec IC 95 %, p et significativité
- [ ] Durée par match relevée des deux côtés
- [ ] Extension à 200 paires seulement sur décision du propriétaire

## Comments

- 17/12/2026, Claude : créé à la revue de la feuille de route, partie 2 (DEC-096).
