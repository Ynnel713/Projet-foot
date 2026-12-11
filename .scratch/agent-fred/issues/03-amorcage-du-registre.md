# 03: Amorçage du registre des décisions

**Origine :** `.scratch/agent-fred/spec.md`, ticket F7 de l'étude (12/12/2026).

**What to build :** inscrire dans `docs/DECISION_LOG.md` 15 à 20 décisions récentes du propriétaire aujourd'hui dispersées dans les tickets (modèle de fatigue du `L109`, B unifié du `L117`, métrique des figés du `L119d`, dettes de la porte A du `L121b`, méthode du `L115`, etc.), au format du registre, statut « validée par le propriétaire » avec la citation telle qu'elle figure dans le ticket (jamais reformulée), ou « rejetée » ; chaque entrée renvoie au ticket source. Pas de copie : contexte et justification en une à trois lignes.

**Blocked by :** `01`. Peut passer avant ou après le `02` ; après, pour ne pas fausser l'évaluation à l'aveugle (les worktrees du `02` sont placés avant les décisions, donc sans incidence ; ordre libre).

**Status:** à faire

## Estimation

**1 h 40** = travail 1 h (relevé 30 min, rédaction 30 min) + clôture allégée 40 min. Confiance : élevée.

## Acceptance criteria

- **Classification** : local (documentation).
- **Critère d'arrêt** : une décision dont la citation du propriétaire est introuvable dans le ticket : inscrite « à confirmer », jamais « validée ».
- [ ] 15 à 20 entrées, chacune avec son ticket source et sa citation
- [ ] Aucune décision contradictoire avec une D-V ou un ADR sans la ligne « remplace » ou « contradiction signalée »

## Comments
