# Registre des décisions de Simulafoot

Mémoire des décisions de conception : celles que l'agent `fred` recommande pendant les tickets, et l'index de celles déjà prises ailleurs. Créé le 12/12/2026 (chantier `.scratch/agent-fred/`, ticket `01`).

Ce registre **ne remplace pas** les sources existantes : il les référence. Une décision structurante du moteur V2 reste une D-V de `docs/TRD_V2.md` ; une décision d'architecture reste un ADR de `docs/adr/`. Hiérarchie des sources : `.claude/agents/fred.md`, section « Hiérarchie des sources ».

## Sources de décisions existantes (index)

| Source | Contenu |
|---|---|
| `docs/TRD_V2.md`, « Décisions techniques » | D-V01 à D-V14 : décisions structurantes de la V2, avec la citation du propriétaire |
| `docs/adr/` | ADR 0001 (cerveau du joueur), ADR 0002 (attributs multidimensionnels) |
| `docs/CARTE_ATTRIBUTS_V2.md` | rayon de chaque attribut ; règles R1 à R6 (anti double comptage) |
| `CLAUDE.md`, « Méthode » | diagnostic avant correctif systémique, règle d'or, contrat d'acceptation, portes, fusion selon la classification (10/12/2026) |
| `docs/agents/portes.md` | règle commune des portes, contrats, tableau des dettes acceptées |
| `docs/agents/revision-feuille-de-route.md`, section 9 | leçons des tickets retirés et des correctifs annulés |
| `.scratch/<chantier>/issues/` | décisions de ticket : `Grep` « décision du propriétaire » |

## Statuts

| Statut | Sens | Qui le pose |
|---|---|---|
| `proposée` | recommandation de Fred au niveau 3, en attente du propriétaire | session principale, à la réponse de Fred |
| `autorisée (N1)` | décision autonome de niveau 1, appliquée | session principale |
| `conditionnelle en cours` | décision de niveau 2 appliquée, critère d'arrêt pas encore lu | session principale |
| `conditionnelle tenue` | critère d'arrêt tenu **et** ticket clos expert + QC | session principale, à la clôture |
| `validée par le propriétaire` | décision du propriétaire, **avec sa citation mot pour mot et sa date** ; sans citation, ce statut est interdit | session principale, à la réponse du propriétaire |
| `rejetée` | refusée par le propriétaire, ou critère d'arrêt échoué (avec la mesure) | session principale |
| `remplacée par DEC-NNN` | une décision plus récente la remplace ; l'ancienne entrée reste, jamais effacée | session principale |

## Règles d'écriture

- Fred **propose** l'entrée (rubrique 13 de sa réponse) ; la **session principale** l'écrit ici, à la suite, avec le prochain numéro libre. Fred n'écrit jamais dans ce fichier.
- Une recommandation n'est jamais inscrite comme décision validée. Un critère d'arrêt échoué fait passer l'entrée à `rejetée`, avec la mesure.
- Un changement de statut modifie la ligne **Statut** et ajoute une ligne à **Historique** (date, nouveau statut, cause ou citation) ; le reste de l'entrée ne change pas.
- Une décision qui en contredit une autre (entrée, D-V, ADR) le dit dans **Contexte** et, si elle est validée, l'ancienne passe à `remplacée par`.
- Court : une à trois lignes par champ ; le détail reste dans le ticket.
- Les décisions de niveau 1 et 2 d'un ticket sont aussi listées dans le fichier ticket (section « Décisions de Fred », que l'expert lit et examine comme toute décision) et au rapport de fin de ticket.

## Format d'une entrée

```
### DEC-NNN — <titre court>

- **Ticket** : `<chantier>/<id>`
- **Date** : JJ/MM/AAAA
- **Question** : <la question posée, une phrase>
- **Contexte** : <ce qui l'a fait naître ; décisions antérieures liées>
- **Décision** : <la décision retenue>
- **Justification** : <football, physique et temps, technique, système>
- **Alternatives** : <options écartées et pourquoi>
- **Risques** : <ce qui peut mal tourner>
- **Garde-fous** : <protections ; critère d'arrêt chiffré pour un niveau 2>
- **Tests** : <tests, scènes, séries associés>
- **Systèmes concernés** : <modules de `v2engine/`, métriques de porte>
- **Niveau** : <1 | 2 | 3> (Fred) ; confiance <élevée | moyenne | faible>
- **Statut** : <statut>
- **Historique** : JJ/MM/AAAA, <statut>, <cause ou citation du propriétaire>
```

## Décisions

Aucune entrée pour l'instant. Amorçage prévu au ticket `.scratch/agent-fred/issues/03-amorcage-du-registre.md`.
