# L140b: Rustine R9 `pass_anchor` (marge pendant le vol de la passe, L113) : diagnostic, puis retrait ou réécriture

**Status:** à faire (14/12/2026) ; phase 0, ordre 8 (`L136`), deuxième des trois tickets du `L140` découpé, après le `L140a`.

**Origine :** `L140`, découpé au lancement sur décision du propriétaire du 14/12/2026 (« GO, découpe et lance le L140a »). R9 de l'audit du `L115` : `v2engine/defense.py`, `pass_anchor` : pendant le vol d'une passe, le suiveur en place garde son receveur tant qu'il reste à `FOLLOW_M` du point de réception du premier instant de la passe (marge posée au `L113` contre les lâchers au rayon : 80 % des lâchers au `L112b`).

**Classification :** systémique. **Critère d'arrêt :** si le retrait dégrade la porte A hors de sa bande avec écart significatif, ou déplace le défaut ailleurs (leçon `L111`), arrêt et retour au propriétaire.

**What to build :** diagnostic sans code (la cause existe-t-elle encore, et où) ; proposition au propriétaire (retrait, réécriture à la cause, ou maintien motivé) ; correctif choisi, série avant/après (100 matchs, PC) et gardes de la porte A.

**Blocked by :** `L140a`. **Bloque :** `L141`.

## Estimation

| Poste | Durée |
|---|---|
| Diagnostic | 40 min |
| Correctif et tests | 40 min |
| Rapport | 20 min |
| Clôture | 1 h 20 |
| **Total** | **3 h** |

Confiance : faible. Temps machine à part : une paire de séries de 100 matchs (environ 20 min, PC), porte A, suite complète.

## Acceptance criteria

- [ ] Diagnostic : cause d'origine présente ou non, couche de la cause, poids en match
- [ ] Proposition au propriétaire, décision datée citée
- [ ] Correctif choisi, série avant/après, porte A dans sa bande, aucun report du défaut ; témoins de la règle 4 lus
- [ ] Déterminisme à graine fixée ; suite complète passée

## Comments
- 14/12/2026, création par découpage du `L140`.
