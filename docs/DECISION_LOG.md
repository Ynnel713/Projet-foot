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

Amorçage des décisions historiques prévu au ticket `.scratch/agent-fred/issues/03-amorcage-du-registre.md`.

### DEC-001 — Distance de la loi de retour sans Teamwork

- **Ticket** : `v2-realisme/L128`
- **Date** : 12/12/2026
- **Question** : sans Teamwork, quelle grandeur existante fixe la distance d0 de la loi de retour, part = min(1, écart / d0) ?
- **Contexte** : le `L126` a confirmé un double comptage Teamwork / Work Rate sur l'allure de retour à sa place (à distance égale, Teamwork + 42 à + 363 % sous 9 m, Work Rate + 36 à + 56 %). Option 3 choisie par le propriétaire le 12/12/2026 : « GO pour L128, option 3 — mais contrat écrit avant code ». Elle modifie la loi du `L119` (validée par le propriétaire le 11/12/2026). Le `line_lag_s` (`L114`) reste inchangé.
- **Décision** : d0 = `ARRIVAL_M` (1 m, `bloc.py`) pour la garde, tenir sa place et le replacement. `return_time_s` devient (d − ARRIVAL_M) / v. L'étiquette `holds_place` reste inchangée, pour la continuité de la ligne 3b de la porte. Les sondes sont alignées sur `bloc.return_share`.
- **Justification** : les grandeurs existantes sans attribut donnent toutes environ 1 m. Le décrochage passe à la montée en vitesse (Acceleration, environ 1,2 s), plus le double filtre. Près de la place, l'allure ne dépend plus que de Work Rate. La loi n'a pas de seuil, donc pas de cycle arrêt-départ (`L98c`).
- **Alternatives** :
  - sans part, la loi d'arrivée seule : Agility règlerait l'approche (R3) ;
  - distance de freinage : Work Rate inversé près de la place, Agility lue deux fois ;
  - Positioning ou Anticipation : nouvel effet d'attribut (R1) ;
  - distance fixe de 4 à 5 m : constante produit, gardée en repli.
- **Risques** : distance et trot en hausse, estimés à + 4 à + 7 % par joueur (non mesuré), peut-être hors de la garde de ± 5 %. Allers-retours en 2 s en hausse.
- **Garde-fous** :
  - décomposition du `L126` rejouée : Teamwork dans ± 5 % dans chaque tranche, Work Rate positif, IC95 par match ;
  - porte A sans rouge contre `d35176f` ;
  - km et course intense dans ± 5 %.
  - Échec d'un garde-fou : arrêt, retour au propriétaire (distance fixe ou option 1).
- **Tests** :
  - unitaires : part indépendante de Teamwork, `return_time_s`, sens de Work Rate ;
  - scène : place qui glisse ;
  - séries : profils Teamwork et Work Rate (100 matchs chacun) ; série de porte avant/après (100 matchs).
- **Systèmes concernés** :
  - `v2engine/bloc.py`, `v2engine/defense.py` (`retreat_urgent`, par `return_time_s`) ;
  - sondes `sonde_bloc`, `sonde_figes` ;
  - porte A, lignes 2, 3a, 3b, 5, 6, 7, 8 et charge.
- **Niveau** : 2 (Fred) ; confiance moyenne (faible sur la garde de distance)
- **Statut** : validée par le propriétaire (avec réserves : dettes n° 10 et 11 de `docs/agents/portes.md`)
- **Historique** :
  - 12/12/2026, proposée au propriétaire avant application (restriction transitoire, première décision de niveau 2) ;
  - 12/12/2026, conditionnelle en cours, accord du propriétaire : « GO pour appliquer le contrat et la décision de Fred (ralentissement à 1 m) ».
  - 12/12/2026, rejetée : critère d'arrêt échoué. Le double comptage est levé (Teamwork dans ± 2 % à distance égale), mais la porte A a un rouge (3b, arrêts en possession + 9,0 %) et les km par joueur montent de + 5,8 % (IC95 + 5,0 à + 6,5 %), hors de la garde de ± 5 %. Retour au propriétaire (`L128`, Comments).
  - 12/12/2026, validée par le propriétaire, option (c) : « GO (c), avec les 5 conditions écrites dans le ticket avant commit » ; « Oui, ces 5 » ; les deux échecs deviennent les dettes n° 10 (volume, renvoyé à `L80`) et n° 11 (arrêts en possession, diagnostic `L129` avant la fusion).
