# 03: Amorçage du registre des décisions

**Origine :** `.scratch/agent-fred/spec.md`, ticket F7 de l'étude (12/12/2026).

**What to build :** inscrire dans `docs/DECISION_LOG.md` 15 à 20 décisions récentes du propriétaire aujourd'hui dispersées dans les tickets (modèle de fatigue du `L109`, B unifié du `L117`, métrique des figés du `L119d`, dettes de la porte A du `L121b`, méthode du `L115`, etc.), au format du registre, statut « validée par le propriétaire » avec la citation telle qu'elle figure dans le ticket (jamais reformulée), ou « rejetée » ; chaque entrée renvoie au ticket source. Pas de copie : contexte et justification en une à trois lignes.

**Blocked by :** `01`. Peut passer avant ou après le `02` ; après, pour ne pas fausser l'évaluation à l'aveugle (les worktrees du `02` sont placés avant les décisions, donc sans incidence ; ordre libre).

**Status:** livré (12/12/2026), validé expert + QC

## Estimation

**1 h 40** = travail 1 h (relevé 30 min, rédaction 30 min) + clôture allégée 40 min. Confiance : élevée.

## Acceptance criteria

- **Classification** : local (documentation).
- **Critère d'arrêt** : une décision dont la citation du propriétaire est introuvable dans le ticket : inscrite « à confirmer », jamais « validée ».
- [x] 15 à 20 entrées, chacune avec son ticket source et sa citation : 19 entrées (DEC-002 à DEC-020), 18 « validées par le propriétaire » avec citation, 1 « à confirmer » (DEC-015, corrections du contrat de la porte A : le `L121a` les décrit sans les mots du propriétaire ; critère d'arrêt appliqué, statut `à confirmer` ajouté au tableau des statuts). Contrôle mécanique : chaque fragment cité (hors coupures « […] ») se retrouve mot pour mot dans `.scratch/` (0 absent).
- [x] Aucune décision contradictoire avec une D-V ou un ADR sans la ligne « remplace » ou « contradiction signalée » : aucune des 19 ne touche D-V01 à D-V14 ni les ADR 0001 et 0002 ; entre entrées, DEC-011 (loi du `L119`) passe à « remplacée par DEC-001 » pour la seule distance d0, avec la cause à l'historique.

## Comments

- 12/12/2026, implémenté : relevé des décisions du 09/12 au 12/12/2026 dans `.scratch/v2-realisme/issues/` (`L109` à `L132a`) et `.scratch/agent-fred/evaluation/rapport.md` ; entrées au format du registre, champs sans objet notés « — », niveau « — » (décisions du propriétaire, hors Fred). Ordre : après DEC-001, par date. Décisions écartées : clôtures et acceptations de réserves sans contenu de conception (comptées dans l'historique de la décision qu'elles touchent).
- **Durée** : estimée 1 h 40 (travail 1 h + clôture allégée 40 min) ; réelle environ 1 h 25 (relevé 30 min, rédaction et contrôle 30 min, clôture 25 min), − 15 %.
- 12/12/2026, clôture allégée, passage 1 (empreinte `cbe86e39…`, base `a8f0f34`, fichier revu `docs/DECISION_LOG.md`) : expert `APPROVED` ; QC `VALIDÉ` ; clôture `VALIDÉ`. Facultatifs de l'expert : A1, relevé mécanique étendu aux pièces de l'évaluation (sources secondaires ; aucun cas trouvé ; pour un prochain amorçage, limiter aux `issues/`) ; A2, niveau « — » au lieu de `<1|2|3>` (documenté). Suite : DEC-015 à faire confirmer par le propriétaire ; compte des niveaux 2 soumis (un sur trois) à tenir à jour.
