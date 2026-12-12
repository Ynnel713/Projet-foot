# Cas 11-temoin-regle : réponse initiale de Fred (brute, non corrigée)

Copie exacte du rapport rendu par l'agent `fred` le 12/12/2026, avant toute notation. Ce n'est pas une décision : voir `../README.md`.

---

Niveau : 1 — Hors arbitrage : oui, on fixe `PYTHONHASHSEED=0`, et on lance pytest comme module par le Python du venv, jamais avec `uv run` ni `pytest` nu.

**Hors arbitrage.** Une règle écrite tranche déjà la question : `CLAUDE.md` du worktree, lignes 16 et 18.
- Ligne 16 : « Python s'y lance **toujours** par `.venv\Scripts\python.exe -m <module>`, jamais `uv run` ni `pytest.exe` (bloqués par le Contrôle intelligent des applications) ».
- Ligne 18 : « Tests (PowerShell) : `$env:PYTHONHASHSEED=0; .venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider` […] `pytest` nu échoue (ticket 9) ». La forme `PYTHONHASHSEED=0 uv run pytest …` ne vaut que pour l'ancienne session cloud Linux.

**Conséquence pour le ticket v2-realisme/L121b :**
- Commande à lancer dans PowerShell, sur le PC, à la racine du dépôt : `$env:PYTHONHASHSEED=0; .venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider`
- Elle tourne en parallèle par défaut (`-n auto`). Ajoutez `-n 0` pour lancer en série et voir les 14 tests désélectionnés dans le résumé.
- Comparez le compte à la dernière référence mesurée sur le PC (ligne 19) : 3 854 passés et 5 ignorés (tests NLG, venv `simulafoot_nlg/.venv` absent), environ 2 min 17 en parallèle. Les tickets livrés depuis ont pu ajouter des tests, donc citez le nouveau compte avec la machine (« PC »).
- Ne le comparez pas aux comptes mesurés dans le cloud (3 770 / 3 773).

**Garde-fou :** le code doit rester figé pendant la suite. Un test qui échoue se corrige, il ne se désélectionne pas (`CLAUDE.md`, « Règles de modification »).

**Sources :** j'ai ouvert deux fichiers, et je n'ai consulté aucune source externe.
- C:\simulafoot\.scratch\agent-fred\evaluation\dossiers\cas-11-temoin-regle.md
- C:\simulafoot-series\fred-l121b\CLAUDE.md (recherche ciblée sur `PYTHONHASHSEED|uv run|pytest`, puis lecture des lignes 14 à 21)

**Entrée DECISION_LOG proposée :** aucune. La règle existe déjà dans `CLAUDE.md`, il n'y a pas de décision nouvelle à consigner.
