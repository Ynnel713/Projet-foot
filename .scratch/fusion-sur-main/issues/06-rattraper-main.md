# 06: Rattraper `main` (acceleration-v2, xdist, poste PC)

**Créé le 01/12/2026** (décision du propriétaire : « Oui, lance le 06 », après la livraison du lot 05).

**What to build:** fusionner `origin/main` (`3c88834`) dans `claude/fusion-sur-main` : 9 commits depuis la base commune `6be093c`, soit `acceleration-v2/01a`, `01b`, `01b2` et `01c` (briques et calculs du moteur V2 plus rapides, résultat annoncé identique ; suite pytest parallèle avec pytest-xdist), `projet/xdist-par-defaut`, `projet/poste-pc` et deux fiches de fusion. Conflits relevés par `git merge-tree` : `v2engine/match.py` (une expression, la priorité du joueur sur le ballon : recherche du gardien sorti rendue paresseuse par `acceleration-v2/01b` côté `main`, priorité du premier retenu sur ballon aérien `15a2` côté branche), `CLAUDE.md`, `docs/agents/poste-pc.md` (ajouté des deux côtés), `docs/agents/suivi-estimations.md`, `.claude/qc/journal.jsonl` (registre en ajout seul : les deux suites d'entrées gardées).

**Blocked by:** 05 (livré).

**Bloque :** la fusion finale dans `main`, sur demande du propriétaire.

**Estimation** (01/12/2026) : analyse 15 min, fusion et résolution des conflits 35 min, tests 15 min, intégration et vérifications 25 min (empreintes avant / après, documentation) ; total 1 h 30 ; confiance moyenne (le conflit de code est petit ; les documents `CLAUDE.md` et `poste-pc.md` ont évolué des deux côtés). Temps machine à part (PC) : empreintes de 2 matchs avant et après la fusion (quelques minutes), suite complète (en parallèle depuis `acceleration-v2/01c`, à mesurer). Pas de série de 50 matchs si les empreintes sont identiques (accélération à résultat identique).

**Status:** livré (01/12/2026), validé expert + QC

## Acceptance criteria

- [x] `origin/main` fusionné ; conflit de `match.py` résolu en gardant les deux intentions (recherche paresseuse du gardien sorti et priorité du premier retenu sur ballon aérien) ; documents fusionnés sans perte (décisions des deux côtés)
- [x] Résultat identique : empreintes des matchs 0 et 1 (90 min, PC) identiques avant et après la fusion (`c83754a9407f7b38`, `b4f81c2a6d852d69`, les mêmes qu'au `05e`) ; pas de série
- [x] Suite complète au compte attendu (compte de la branche plus les tests venus de `main`) ; `CLAUDE.md` à jour (commande, compte attendu) — 3 854 passés, 5 ignorés (NLG), soit 3 828 + 26 tests venus de `main`

## Résultats (01/12/2026)

- Fusion de `origin/main` (`3c88834`) sans commit intermédiaire ; 9 commits repris (accélération du moteur V2 `acceleration-v2/01a`, `01b`, `01b2`, suite pytest parallèle `01c` et `projet/xdist-par-defaut`, `projet/poste-pc`, deux fiches de fusion).
- Conflits : `v2engine/match.py` (priorité sur le ballon : recherche du gardien sorti seulement pour le désigné sur ballon libre, de `main`, et priorité du premier retenu sur ballon aérien, de la branche ; même ordre d'évaluation, sans effet de bord) ; `CLAUDE.md` (texte de la branche, poste PC, avec la suite parallèle de `main` : `-n auto`, `-n 0` pour la série, désélectionnés non affichés en parallèle ; compte attendu mis à jour) ; `docs/agents/poste-pc.md` (version de la branche, décision du 01/12/2026 qui remplace le « renfort du cloud » de `main`, déjà résumé dans sa partie « Pour mémoire » avec la vérification du 30/11/2026) ; `docs/agents/suivi-estimations.md` et `.claude/qc/journal.jsonl` (ajouts des deux côtés gardés ; journal reconstitué à l'octet : lignes de la branche puis les 12 lignes ajoutées sur `main`).
- Réserve A1 de l'expert (passage 1) corrigée : la règle de `projet/poste-pc` venue de `main` dans « Estimer la durée d'un ticket » de `CLAUDE.md` (« demander au propriétaire si son PC est disponible […] ; sinon, ou sans réponse, tout se fait dans le cloud ») est retirée : elle contredit la décision du 01/12/2026 (développement sur le PC, plus en session cloud).
- Empreintes (PC) : matchs 0 et 1 (90 min) avant la fusion (`05e`, même code du moteur que `6bf676f`) et après, deux exécutions : identiques (`c83754a9407f7b38`, `b4f81c2a6d852d69`). L'accélération ne change pas le jeu de la branche.
- Suite complète (PC, en parallèle, 2 min 17) : 3 854 passés, 0 échec, 5 ignorés (NLG) ; 3 828 avant la fusion, + 26 tests venus de `main` (15 fonctions, dont paramétrées).
- Durée : estimée 1 h 30 ; réelle environ 1 h 05, non chronométrée (analyse 15, fusion et conflits 25, tests 5, intégration et vérifications 20) ; écart − 28 %. Temps machine à part : empreintes 2 × 2 matchs, suite 2,3 min.

## Comments

- 01/12/2026, passage 1 : expert APPROVED_WITH_RESERVATIONS (empreinte `32fac31a…`) ; QC VALIDÉ. A1 (réserve) : règle « PC disponible, sinon cloud » venue de `main` dans `CLAUDE.md`, contraire à la décision du 01/12/2026 — corrigée (ligne retirée). A2 (facultatif) : fichiers non suivis de la racine, à ne pas indexer.
- 01/12/2026, passage 2 : périmètre de l'empreinte sans `.claude/qc/journal.jsonl` (il reçoit chaque verdict) ; expert APPROVED (empreinte `298254ec…`) ; QC VALIDÉ (passage 2, `CLAUDE.md`) ; clôture VALIDÉ.
  - À surveiller (expert) : à la fusion finale dans `main`, `CLAUDE.md` et `docs/agents/poste-pc.md` ne doivent pas réintroduire le mode « renfort du cloud » comme règle en vigueur.
