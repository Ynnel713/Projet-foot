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
- 18/12/2026, Claude (audit de la feuille de route, lot 2, DEC-141) : **décision au lancement.** 100 paires donnent environ 17 % de puissance pour l'effet visé (− 0,34 but ; écart-type de la différence environ 3,4 buts, `docs/POOL_01_PROTOCOLE.md`, réserve A1 acceptée le 17/12/2026) ; il en faudrait environ 800 pour 80 %. Au lancement, le propriétaire tranche : environ 800 paires (en tranches), ou 100 paires publiées avec leur intervalle de confiance, sans verdict binaire (option (b) du protocole, viser les face-à-face, reste ouverte). Le calcul de puissance est écrit avant la série, sur l'écart-type recalculé. Estimation inchangée (3 h).
