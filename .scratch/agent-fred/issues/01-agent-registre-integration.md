# 01: Fred : agent, registre des décisions, intégration au workflow

**Origine :** `.scratch/agent-fred/spec.md` (conception validée par le propriétaire le 12/12/2026, « Oui vas y »), tickets F1 à F3 de l'étude.

**What to build :**
1. `.claude/agents/fred.md` : rôle, limites, outils (Read, Grep, Glob, WebSearch, WebFetch), carte des sources, hiérarchie documentaire (A2), méthode de recherche ciblée, niveaux d'autonomie et escalades forcées, protocole de demande de mesure, format de réponse (complet et court), entrée DECISION_LOG proposée, cas d'appel à tort.
2. `docs/DECISION_LOG.md` : format d'une entrée (13 champs), statuts (proposée, autorisée N1, conditionnelle en cours, conditionnelle tenue, validée par le propriétaire, rejetée, remplacée), règles d'écriture, index des sources de décisions existantes (D-V, ADR, R1 à R5, `portes.md`, leçons, tickets).
3. Intégration : `CLAUDE.md` (sous-agents : quand appeler Fred, dossier de question, niveaux, rapport de fin de ticket ; Fred en évaluation jusqu'au `02`) ; `docs/agents/validation-tickets.md` (Fred hors de la table de clôture, décisions citées à l'expert comme décisions à examiner).

**Blocked by :** aucun. **Débloque :** `02`, `03`.

**Status:** livré (12/12/2026), validé expert + QC

## Estimation

**3 h 25** = travail 2 h 45 (`fred.md` 1 h 30, `DECISION_LOG.md` 45 min, intégration 30 min) + clôture allégée 40 min (aucun fichier de `v2engine/`). Confiance : moyenne. Hypothèses : pas de test automatisé (fichiers d'instructions) ; agent chargé seulement au démarrage d'une session, donc son premier appel réel est au `02`. Temps machine : aucun (ni suite ni série : aucun code Python touché).

## Acceptance criteria

- **Classification** : local (outillage et documentation, aucun fichier de `v2engine/`, aucun effet sur le moteur).
- **Critère d'arrêt** : une exigence de la conception validée impossible à tenir sans infrastructure nouvelle (skill, hook, script) : retour au propriétaire.
- [x] `fred.md` : en-tête valide (name, description, tools sans écriture ni Bash, model) ; les 11 rubriques du format demandé ; niveaux 1 à 3 avec les escalades forcées tirées de `CLAUDE.md`, `portes.md` et de la méthode (constante produit, rustine, contradiction, fichier protégé, porte, réserve, retrait de ticket, double comptage, vérification impossible) ; interdits (valider, modifier, volumes avant `L80`, validation inventée)
- [x] `fred.md` ne cite que des chemins qui existent dans le dépôt
- [x] `DECISION_LOG.md` : 13 champs, 7 statuts, règle de la citation du propriétaire, index des sources existantes
- [x] `CLAUDE.md` et `validation-tickets.md` : Fred conseil seulement, jamais dans la table de clôture ; dossier de l'expert inchangé dans sa forme
- [x] Aucun fichier du dispositif de validation modifié (`expert.md`, `controle-qualite.md`, skills, `cloture.py`, `.claude/qc/`)

## Comments

- **12/12/2026, clôture allégée** (aucun fichier de `v2engine/`) : expert **APPROVED** (empreinte `f425e1db`, une remarque facultative A1 : formulation du dossier de l'expert dans le registre, corrigée dans `docs/DECISION_LOG.md`) ; QC **VALIDÉ** (non bloquant : 13 rubriques numérotées pour 11 demandées, soit les 11 plus « Sources » et « Entrée DECISION_LOG ») ; clôture **VALIDÉ**. À surveiller au `02` (expert) : une « fréquence de calcul sans effet visible » classée au niveau 1 alors qu'elle a un effet mesurable ; application réelle de « dans le doute, le niveau supérieur ».
- **Durée réelle** : environ 1 h 15 (fred.md 40 min, registre 15 min, intégration 10 min, contrôles 10 min) + clôture 15 min, contre 2 h 45 + 40 min estimées (− 55 %) : rédaction d'un seul tenant après l'étude de conception, qui avait déjà rassemblé les sources ; aucun passage de revue en plus.
