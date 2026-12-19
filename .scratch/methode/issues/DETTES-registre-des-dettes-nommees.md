# DETTES: Registre des dettes nommées

**Status:** livré (17/12/2026), validé expert + QC ; section « Outillage et méthode », rangé juste après CON-01 ; créé par la revue de la feuille de route, partie 3 (DEC-102).

**Document :** `docs/DETTES.md`.

**What to build :** Registre unique des dettes (identifiant, origine, mesure, cible, bande, lot porteur, statut, seuil CAL-01), 15 dettes au départ. Document créé à la revue (partie 3) ; le lot le rapproche du tableau des dettes de `docs/agents/portes.md`.

**Classification :** mesure seule (aucun code moteur). **Critère d'arrêt :** document relu et accepté par le propriétaire.

**Blocked by :** aucun.

## Estimation

**2 h** (décision du propriétaire du 17/12/2026). Confiance : moyenne.

## Acceptance criteria

- [x] Quinze dettes vérifiées à leur source (mesure, lot porteur)
- [x] Rapprochement avec les dettes n° 1 à 21 de `docs/agents/portes.md` écrit
- [x] Aucune dette corrigée

## Comments

- 17/12/2026, Claude : créé à la revue de la feuille de route, partie 3 (DEC-102).
- 17/12/2026, Claude : lot lancé (« lance dettes ») ; estimation 2 h, confiance moyenne. Quinze dettes vérifiées à leur source (section « Vérification à la source » de `docs/DETTES.md`) : chiffres conformes ; lot porteur fermé pour D-09, D-10, D-12 (`L51` clos le 16/12/2026), remplacé par la porte qui relit la dette ; D-11 : relecture à la porte D ajoutée. Rapprochement avec les dettes n° 1 à 21 de `docs/agents/portes.md` écrit (table) : n° 1, 2, 3, 10, 11 = D-11, D-09, D-10, D-06, D-07 ; écarts relevés, non corrigés dans `portes.md` : n° 17 et 18 (lots porteurs `L150` et `L149` reportés après la calibration, DEC-082), n° 21 (`L51` clos), n° 15 (marge du gardien, constante de réglage non inscrite au registre). Aucune dette corrigée, aucun code moteur. Critère d'arrêt : relecture et acceptation du propriétaire.
- 17/12/2026, propriétaire : « Accepté » (registre relu et accepté, critère d'arrêt atteint) ; écarts n° 15, 17, 18 et 21 de `portes.md` laissés aux tickets de porte qui relisent chaque dette (`L106`, `L142`, `L54`), comme proposé par défaut ; `portes.md` non modifié.
- 17/12/2026, clôture, passage 1 : expert **APPROVED** (sondage des sources D-06 à D-11, n° 15, 17, 18, 21 conforme) ; QC **VALIDÉ** ; décision de clôture **VALIDÉ**. Facultatif A1 de l'expert : le fichier parent du `L51` porte encore « à faire » alors que `L51a` à `L51c` sont livrés (à aligner hors de ce ticket). Points mineurs du QC : la porte 1 pour D-10 est proposée par ce registre, absente de la relecture de `portes.md` n° 3 ; D-12 reste à chiffrer. À surveiller : `ABANDON_LEAD_S` (n° 15) à inscrire ou retirer par `L106`.
- 17/12/2026, durée : estimée 2 h, réelle 1 h (− 50 %) : registre déjà rédigé à la revue, sources toutes retrouvées sans recherche longue, clôture en un passage.
