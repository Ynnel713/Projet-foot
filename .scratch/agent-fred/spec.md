# Chantier agent-fred : Fred, agent d'arbitrage et de décision

**Origine :** demande du propriétaire du 12/12/2026 (mission « Création de Fred »), étude de conception présentée le même jour, validée par le propriétaire : « Oui vas y » (12/12/2026), avec les six arbitrages recommandés (A1 à A6 ci-dessous).

## But

Un sous-agent Claude Code permanent, **Fred**, conseiller et arbitre de conception de Simulafoot : il répond aux questions de conception rencontrées pendant un ticket (football, physiologie, temps, technique, architecture, système), prend position, propose garde-fous et critère d'arrêt, et indique son niveau d'autonomie. Il ne valide jamais un ticket : l'expert et le contrôle qualité restent les deux seuls verdicts de clôture.

Priorité : la qualité des décisions, pas le taux d'automatisation (« je préfère que Fred me sollicite pour 20 % des questions difficiles plutôt qu'il prenne de mauvaises décisions sur 100 % des questions »).

## Conception validée (12/12/2026)

- **Un seul fichier d'agent** : `.claude/agents/fred.md` ; outils Read, Grep, Glob, WebSearch, WebFetch ; ni écriture ni Bash ; modèle `inherit`. Pas de skill, de hook ni de script nouveau.
- **Mesures** : Fred les demande (`DEMANDE DE MESURE`), la session principale les exécute.
- **Niveaux** : 1 autonome (sans effet sur le jeu), 2 conditionnel (critère d'arrêt mesurable, sinon niveau 3), 3 propriétaire ; escalades forcées écrites dans `fred.md`.
- **Mémoire** : `docs/DECISION_LOG.md`, registre et index (les D-V du TRD V2 et les ADR restent où ils sont) ; Fred propose les entrées, la session principale les écrit ; « validée par le propriétaire » seulement avec sa citation datée.
- **Workflow** : dossier de question préparé par la session principale ; décisions de Fred listées au rapport de fin de ticket ; le dossier de l'expert les cite comme décisions à examiner, jamais comme autorité.

## Arbitrages du propriétaire (12/12/2026, « Oui vas y »)

- **A1** : toute constante produit reste au propriétaire ; Fred prépare la proposition (fondement, ordre de grandeur, calibrage).
- **A2** : hiérarchie documentaire : décision du propriétaire citée et datée > `CLAUDE.md` > D-V et ADR > `CARTE_ATTRIBUTS_V2.md` et `portes.md` > ticket et `PLAN_V2.md` > `INDICATEURS_V2.md` > recommandations non validées ; le code dit ce qui existe, pas ce qui est voulu.
- **A3** : accès web de Fred (WebSearch, WebFetch), sources citées, « lu » distingué de « connaissance générale non vérifiée ».
- **A4** : décisions de niveau 1 appliquées sans prévenir, listées au rapport de fin de ticket.
- **A5** : question de niveau 3 en plein ticket : le ticket s'arrête et le propriétaire est sollicité (pas de saut au ticket suivant).
- **A6** : `simulafoot-architect` laissé tel quel, hors périmètre.

## Tickets

- `01` : agent, registre, intégration (F1 à F3 de l'étude).
- `02` : évaluation à l'aveugle sur 10 arbitrages historiques, révision des instructions, rejeu des cas réservés (F4 à F6).
- `03` : amorçage du registre (15 à 20 décisions récentes) (F7).

Fred n'est **opérationnel** qu'après le `02` (seuils d'acceptation du `02` atteints) ; avant, il n'est pas appelé en ticket réel.

## Clôture du chantier (12/12/2026)

Chantier **clos** le 12/12/2026 : tickets `01`, `02` et `03` livrés, validés expert + QC, fusionnés dans `main` (`454b01e` pour le `03`). Choix du propriétaire : « Clore, essai continu ». Ce qui reste n'est plus un ticket du chantier, mais une règle suivie dans les tickets du moteur :
- restriction transitoire du niveau 2 (`CLAUDE.md`) : une décision soumise sur trois (DEC-001, `L128`) ; le compte se tient dans `docs/DECISION_LOG.md` (DEC-020) et la réévaluation se fait dans le ticket qui produit la troisième ;
- point de vigilance W4 (double comptage réfuté par la lettre de R1) : consigne de relecture de `CLAUDE.md`, sans ticket ;
- registre : DEC-001 à DEC-020, plus aucune « à confirmer » (DEC-015 confirmée le 12/12/2026 : « Je confirme DEC-015 ») ; DEC-001 validée avec réserves (dettes n° 10 et 11), DEC-011 remplacée par DEC-001 pour la distance d0, les autres validées par le propriétaire.
