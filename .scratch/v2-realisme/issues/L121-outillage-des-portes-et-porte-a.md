# L121: Outillage des portes, puis porte A (cœur collectif, bascule comprise)

**Origine :** `L115` (garde-fous, décision du propriétaire du 10/12/2026 : 3 portes avant la calibration, 10 métriques communes et au plus 5 du thème, 100 matchs, alerte rejouée ; « L105 AVANT la Porte A »).

**What to build :**
1. **Outillage** : `docs/agents/portes.md` (métriques et seuils de chaque porte, écrits avant la série, bande de garde, graines 0 à 99 ; rejeu 100 à 199) ; un script qui lit le banc et la sonde `L112b` et rend le tableau de la porte (vert, alerte, rouge), en s'appuyant sur le comparateur assaini (`L115a`, critères déclarés = métriques de la porte). Si possible, banc et sonde en une seule série.
2. **Porte A** : tronc commun (changements de rôle, allers-retours en 2 s, arrêts, cibles ≥ 10 m/s, joueurs figés, coulissement sur 5 s, compacité autour du ballon, distances entre lignes, pressings suivis d'une récupération en 5 s, couverture du presseur) et thème A (buts et xG en transition, buts sur second ballon, ballons libres disputés, hors-jeu, charge par poste). Rapport de porte = tableau de bord (une table ajoutée à `docs/INDICATEURS_V2.md`).

**Règle :** une métrique est rouge si l'écart est significatif **et** hors de sa bande ; une alerte seule est rejouée sur les graines 100 à 199, puis le propriétaire tranche. Aucun lot du thème suivant ne démarre sans porte verte.

**Blocked by :** `L105`, `L115a`. **Bloque :** lots du thème B (duels et technique).

**Status:** à faire

## Estimation

**Réestimation avant la chaîne (10/12/2026, décision du propriétaire)** : **6 h 15**, en deux tickets (`L121a` outillage, `L121b` porte A), chacun avec sa clôture : outillage **3 h 40** = travail 2 h 20 (`docs/agents/portes.md` 30 min, script du tableau de porte 50, tests 30, lecture conjointe des critères déclarés 20, mise à jour de `CLAUDE.md` 10 ; l'intégration est dans la clôture) + clôture 80 ; porte A **2 h 35** = travail 1 h 15 (lecture 30 min, rejeu éventuel sur les graines 100 à 199 30, rapport 15) + clôture 80. Règle : travail + **80 min par clôture** (intégration × 1,5 du registre, environ 30 min, plus la clôture expert + QC, environ 50 min ; réel des `L113` et `L114` : 100 et 65 min). Contrat compris : classification et critère d'arrêt relus, modèle soumis au propriétaire, critères déclarés au comparateur (`--criteres`) avant la série.

Estimation initiale : outillage 2 h 30 ; porte A 45 min de lecture et de rapport. Confiance : moyenne. Temps machine à part : 100 matchs, banc et sonde (environ 30 min), 30 min de plus en cas de rejeu.

## Acceptance criteria

- **Classification** : local (outillage).
- **Critère d'arrêt** : une métrique du tronc commun impossible à produire sans toucher au moteur : retour au propriétaire (pas d'instrumentation moteur dans ce ticket).
- [ ] **CONDITION DE CLÔTURE** (décision du propriétaire du 10/12/2026) : `docs/agents/portes.md` existe et est commité, seuils et bandes posés avant la série. `CLAUDE.md` (section « Méthode », puce « Portes ») y renvoie depuis le `L115` alors qu'il n'existe pas encore : sans ce fichier, le ticket ne peut pas être clôturé, quel que soit le verdict de la porte.
- [ ] Script du tableau de porte testé
- [ ] Lecture conjointe des critères déclarés de la porte (cohérence de signe entre postes ou Holm dans la famille) avant toute alerte : testés un par un à 95 %, ils donnent environ un faux positif par comparaison (A1 de l'expert, `L115a`)
- [ ] `CLAUDE.md`, puce « Portes » : le renvoi à `docs/agents/portes.md` mis à jour une fois le fichier créé (A1 de l'expert, `L115`)
- [ ] Porte A jouée (100 matchs, PC), tableau rendu, verdict au propriétaire

## Comments
