Ticket : v2-realisme/L121a
Empreinte : e51fdfbf58999c714fa7be8b20894c0ff8030975a203a490be47db5f36a2ede2
Verdict : APPROVED
Résumé : Les deux défauts du passage 1 sont corrigés et testés : la ligne 4 de la porte A lit désormais le seul camp défense au numérateur comme au dénominateur, et la part des urgents ne compte que les replacements sans ballon ; le reste de l'outillage est inchangé et reste conforme au contrat.

## Identification
- **Périmètre examiné** : le diff du passage 2 (`C:\Users\olivi\AppData\Local\Temp\claude\s\918383094427\scratchpad\L121a-diff-2.patch`), qui couvre :
  - `CLAUDE.md` (puce « Portes ») ;
  - `docs/agents/portes.md`, `scripts/porte.py` et `tests/test_porte.py` (nouveaux) ;
  - `scripts/sonde_bloc.py` et `tests/test_sondes_bloc_relances.py`.
- **Moteur** : aucun fichier de `v2engine/` dans le diff. La classification « local (outillage) » tient.
- **Lu en appui** :
  - le ticket `L121a` et son commentaire du passage 1 ;
  - le rapport du passage 1 (`C:\simulafoot\.scratch\v2-realisme\mesures\L121a-expert-1.md`), lu comme historique ;
  - `scripts/sonde_trace_sans_ballon.py`, aux lignes 72, 452-468, 571-598 et 701-728 (définition des camps, cumul de `secondes`, format des clés de `inv discontinuités`) ;
  - `scripts/sonde_bloc.py`, aux lignes 90-113.
- **Tests** : PC Windows, 4 426 passés, 5 ignorés (NLG), soit les 4 424 du passage 1 plus les 2 tests ajoutés. Le compte est cohérent.

## Analyse du réalisme
C'est un ticket d'outillage, sans effet sur le football simulé. Ce qui compte, c'est que le tableau soit fidèle au contrat, puisque la porte A conditionne le thème B.
- **Ligne 4** : la définition est maintenant homogène. Le numérateur compte les discontinuités de cible à 10 m/s ou plus du camp défense. Le dénominateur est le temps du même camp, joueurs de champ seulement, dans les deux cas. La valeur redevient comparable aux relevés antérieurs, lus par camp et par rôle. L'écart relatif ne dépend plus de la part de possession.
- **Part des urgents** : elle ne compte plus que les situations sans ballon, avec le même tuple `WITHOUT_BALL` que la sonde des traces. La mesure n'est donc plus diluée par les décisions prises en possession, qui ne sont jamais urgentes par construction. Elle se lit directement comme l'effet du `L105`.
- **Déterminisme** : la sonde ne fait que lire `threat_reads` avec `.get`. Elle ne fait aucun tirage et n'écrit rien dans le moteur, et le test d'empreinte du moteur inchangé passe.

## Vérifications
Les vérifications ci-dessous sont faites par lecture du code ; aucune exécution n'était nécessaire.

- **A1, ligne 4** :
  - `porte._discontinuities` filtre `k.startswith("défense|") and k.endswith("|10")` et divise par `m["secondes"] / 60`.
  - Dans la sonde des traces, les clés valent `f"{camp}|{role}|{level:g}"` (ligne 728). Le camp vaut « défense » si `intention.situation in WITHOUT_BALL` (ligne 457).
  - `player_s`, la valeur de `secondes`, n'est incrémenté que pour `camp == "défense"` (lignes 463-467), sur les mêmes joueurs de champ (ligne 452).
  - Les paliers sont 2, 5 et 10 (ligne 74). Le suffixe `|10` ne peut donc pas se confondre avec un autre palier.
  - Calcul posé pour le test `test_line_4_reads_the_defending_side_only` : (6 + 2) / (120 / 60) = 4,0. La clé `possession|…|10` (40) et le palier 5 (50) sont bien exclus.
  - La ligne 4 de `portes.md` est mise à jour dans le même sens. La correction intervient avant toute série de la porte, donc sans toucher une définition gelée après coup.
- **A2, part des urgents** : `sonde_bloc.py:107` filtre sur `REPLACEMENT` et `situation in WITHOUT_BALL`, et `WITHOUT_BALL` est identique à celui de la sonde des traces. Le test synthétique (une décision en `DEFENSE_PLACEE`, une en `POSSESSION_INSTALLEE`) vérifie que seule la première est comptée. Le test sur un vrai match de 8 min garde `0 < urgentes < décisions`.
- **A3, libellé** : la mesure s'appelle maintenant « part du temps de décision », dans la docstring, la clé d'analyse et `portes.md`.
- **Non-régression du reste** : rien n'a changé depuis le passage 1, qui avait vérifié :
  - Holm, les verdicts et le seuil absolu de la ligne 12 ;
  - les exceptions `L117` (MC, MDC) et `L119d` (figés) ;
  - l'appariement par graine ;
  - la famille de 25 tests plus 2 lignes info.

  Le test de contrat (`test_gate_a_contract_matches_portes_md`) passe.
- **Limite** : la valeur de la ligne 4 sur les relevés réels n'a pas été recalculée ici. Elle le sera à l'essai à blanc puis à la porte, au `L121b`. Cela ne conditionne pas la justesse de la définition.

## Anomalies
A1 [FACULTATIF] — `porte._discontinuities` divise par `m["secondes"]` sans garde contre zéro, alors que `_rate` en a une.
- **Conséquence** : nulle sur un match de 90 min. Le risque n'existe que pour un relevé tronqué.
- **Correctif possible** : renvoyer `None` si `secondes` vaut 0. La graine serait alors exclue de l'appariement, comme les autres valeurs absentes.

## Recommandation finale
Approbation. Le défaut bloquant du passage 1 est corrigé de la façon recommandée, avec un test qui le verrouille. La réserve A2 est corrigée elle aussi, et le libellé A3 est ajusté. Aucune action n'est obligatoire avant validation.

À surveiller au `L121b` :
- refaire l'essai à blanc de la ligne 4 avec la nouvelle définition : sa valeur absolue baisse par rapport à l'essai du passage 1, qui comptait aussi le camp en possession ;
- rejouer sur les graines 100 à 199 la course rapide des DC (+ 5,8 % contre `50b077c`), comme prévu ;
- passer la sonde du bloc modifiée sur `16bdc2d`, dans un worktree, pour obtenir la part des urgents « avant ».

Fichiers clés :
- C:\simulafoot\scripts\porte.py
- C:\simulafoot\scripts\sonde_bloc.py
- C:\simulafoot\scripts\sonde_trace_sans_ballon.py
- C:\simulafoot\docs\agents\portes.md
- C:\simulafoot\tests\test_porte.py
- C:\simulafoot\tests\test_sondes_bloc_relances.py
