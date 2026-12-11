# L121b: Porte A jouée (cœur collectif, bascule comprise)

**Origine :** découpage du `L121` (décision du propriétaire du 11/12/2026).

**What to build :** jouer la porte A selon `docs/agents/portes.md` (contrat validé le 11/12/2026) : candidat `eeded09` (pointe de `claude/v2-realisme-L105`), référence `main` `50b077c`, exceptions (figés : `L119d` ; charge MDC et MC : `L117`), graines 0 à 99, PC ; tableau rendu ; rejeu des alertes et des écarts du `L105` sur les graines 100 à 199 (face-à-face du gardien d'abord) ; lecture seule rapportée ; verdict au propriétaire.

**Blocked by :** `L121a`. **Bloque :** fusion du thème A dans `main` (sur GO), lots du thème B, `L122`, `L118b` s'il est créé.

**Status:** à faire

## Estimation

**1 h 55** = travail 1 h 15 (lecture 30 min, rejeu 30, rapport 15) + clôture allégée 40 (mesure seule). Temps machine à part : environ 1 h 30 (traces et suivi du candidat, rejeu banc et bloc sur 100 à 199 avant et après le `L105`, sauts de ligne).

## Acceptance criteria

- **Classification** : mesure seule (aucun fichier de `v2engine/`).
- **Critère d'arrêt** : une ligne rouge après rejeu : retour au propriétaire, aucun lot du thème B ; face-à-face du gardien rouge -> diagnostic ciblé, pas de patch.
- [ ] Tableau de la porte A (25 tests), lecture seule et écarts du `L105` rapportés
- [ ] Alertes et rouges rejoués sur les graines 100 à 199
- [ ] Trace conservée dans `portes.md` (révisions, relevés, tableau)
- [ ] Verdict au propriétaire

## Comments
